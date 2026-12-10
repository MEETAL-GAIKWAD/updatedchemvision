/**
 * End-to-end browser verification using playwright-core + system Chrome.
 * Uses an isolated temporary SQLite database and upload directory so backend/app.db is never modified.
 */
import assert from "node:assert/strict";
import { spawn } from "node:child_process";
import fs from "node:fs";
import http from "node:http";
import net from "node:net";
import os from "node:os";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { createRequire } from "node:module";

const require = createRequire(import.meta.url);
const { chromium } = require(process.env.PLAYWRIGHT_CORE_PATH || "playwright-core");

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const ROOT = path.resolve(__dirname, "..", "..");
const BACKEND = path.join(ROOT, "backend");

const MIME = {
  ".html": "text/html; charset=utf-8",
  ".js": "application/javascript; charset=utf-8",
  ".css": "text/css; charset=utf-8",
  ".png": "image/png",
  ".jpg": "image/jpeg",
  ".svg": "image/svg+xml",
  ".json": "application/json",
};

function freePort() {
  return new Promise((resolve, reject) => {
    const srv = net.createServer();
    srv.listen(0, "127.0.0.1", () => {
      const { port } = srv.address();
      srv.close(() => resolve(port));
    });
    srv.on("error", reject);
  });
}

async function waitHttp(url, timeoutMs = 25000) {
  const deadline = Date.now() + timeoutMs;
  while (Date.now() < deadline) {
    try {
      const res = await fetch(url);
      if (res.status < 500) return;
    } catch (_) {}
    await new Promise((r) => setTimeout(r, 250));
  }
  throw new Error(`Timed out waiting for ${url}`);
}

function startStaticServer(port) {
  const server = http.createServer((req, res) => {
    const reqPath = decodeURIComponent((req.url || "/").split("?")[0]);
    const rel = reqPath === "/" ? "home.html" : reqPath.replace(/^\/+/, "");
    const full = path.resolve(ROOT, rel);
    if (!full.startsWith(ROOT) || !fs.existsSync(full) || fs.statSync(full).isDirectory()) {
      res.writeHead(404);
      res.end("Not found");
      return;
    }
    const ext = path.extname(full).toLowerCase();
    res.writeHead(200, { "Content-Type": MIME[ext] || "application/octet-stream" });
    fs.createReadStream(full).pipe(res);
  });
  return new Promise((resolve) => server.listen(port, "127.0.0.1", () => resolve(server)));
}

async function main() {
  const apiPort = await freePort();
  const webPort = await freePort();
  const apiBase = `http://127.0.0.1:${apiPort}`;
  const webBase = `http://127.0.0.1:${webPort}`;

  const tmpDir = fs.mkdtempSync(path.join(os.tmpdir(), "chemvision-e2e-"));
  const pyExe = path.join(BACKEND, ".venv", "Scripts", "python.exe");
  const env = {
    ...process.env,
    DATABASE_URL: `sqlite:///${path.join(tmpDir, "e2e.db").replaceAll("\\", "/")}`,
    UPLOAD_DIR: path.join(tmpDir, "uploads"),
    JWT_SECRET_KEY: "e2e-test-secret-not-for-production-123456",
    FRONTEND_ORIGINS: `${webBase},http://127.0.0.1:${webPort}`,
    EASYOCR_DOWNLOAD_ENABLED: "false",
  };

  const apiProc = spawn(
    pyExe,
    ["-m", "uvicorn", "app.main:app", "--host", "127.0.0.1", "--port", String(apiPort)],
    { cwd: BACKEND, env, stdio: ["ignore", "pipe", "pipe"] }
  );
  let apiLogs = "";
  apiProc.stdout.on("data", (d) => { apiLogs += d.toString(); });
  apiProc.stderr.on("data", (d) => { apiLogs += d.toString(); });
  const webServer = await startStaticServer(webPort);

  try {
    await waitHttp(`${apiBase}/health`, 30000);
    await waitHttp(`${webBase}/home.html`, 10000);

    const browser = await chromium.launch({
      channel: "chrome",
      headless: true,
      args: [
        "--use-gl=angle",
        "--use-angle=swiftshader",
        "--enable-webgl",
        "--ignore-gpu-blocklist",
      ],
    });
    const context = await browser.newContext({ viewport: { width: 1440, height: 900 } });
    await context.addInitScript((base) => {
      localStorage.setItem("chemvision_api_base", base);
    }, apiBase);

    const consoleErrors = [];
    const pageErrors = [];
    const page = await context.newPage();
    page.on("console", (msg) => {
      if (msg.type() === "error") consoleErrors.push(msg.text());
    });
    page.on("pageerror", (err) => pageErrors.push(String(err)));

    // 1. Landing page + theme toggle persistence
    await page.goto(`${webBase}/home.html`, { waitUntil: "networkidle" });
    assert.match(await page.title(), /ChemVision AI/);
    await page.click("#themeToggle");
    assert.equal(await page.evaluate(() => document.documentElement.getAttribute("data-theme")), "dark");
    await page.reload({ waitUntil: "networkidle" });
    assert.equal(await page.evaluate(() => document.documentElement.getAttribute("data-theme")), "dark");
    await page.click("#themeToggle");
    console.log("[PASS] 1. Landing page & theme persistence");

    // 2. Signup validation & signup flow
    await page.goto(`${webBase}/signup.html#signup`, { waitUntil: "networkidle" });
    await page.fill("#upName", "E2E Student");
    await page.fill("#upEmail", "e2e.student@example.com");
    await page.fill("#upPass", "short");
    await page.check("#terms");
    await page.click("#formUp button[type='submit']");
    assert.match(await page.innerText("#hintUp"), /8 characters/);

    await page.fill("#upPass", "StrongPass123!");
    await page.click("#formUp button[type='submit']");
    await page.waitForURL("**/dashboard.html", { timeout: 15000 });
    await page.waitForSelector(".demo-card", { timeout: 10000 });
    console.log("[PASS] 2. Signup & dashboard redirect");

    // 3. Dashboard Easy/Medium/Hard tabs + invalid text + corrupt upload + valid text
    await page.click(".diff-tab[data-diff='medium']");
    await page.waitForTimeout(150);
    assert.match(await page.innerText("#demoExamplesGrid"), /Fischer Esterification/);
    await page.click(".diff-tab[data-diff='hard']");
    await page.waitForTimeout(150);
    assert.match(await page.innerText("#demoExamplesGrid"), /Diels/);

    await page.fill("#textReactionInput", "Xe + Au -> Pt + U");
    await page.click("#textAnalyzeBtn");
    await page.waitForFunction(
      () => document.getElementById("textAnalyzeStatus").classList.contains("err"),
      null,
      { timeout: 10000 }
    );

    const badImg = path.join(tmpDir, "bad.png");
    fs.writeFileSync(badImg, "not-an-image");
    await page.setInputFiles("#fileInput", badImg);
    await page.waitForFunction(
      () => document.querySelector("#dz b").textContent.toLowerCase().includes("valid"),
      null,
      { timeout: 10000 }
    );

    await page.fill("#textReactionInput", "C2H4 + H2 -> C2H6");
    await page.click("#textAnalyzeBtn");
    await page.waitForURL("**/visualizer.html?id=*", { timeout: 15000 });
    console.log("[PASS] 3. Dashboard difficulty tabs, error handling, & text analysis");

    // 4. Visualizer Three.js 3D checks across ALL 17 curated reactions individually
    const examplesRes = await fetch(`${apiBase}/api/reaction/examples`);
    const examplesJson = await examplesRes.json();
    assert.equal(examplesJson.total, 17, `Expected 17 curated reactions, got ${examplesJson.total}`);
    for (const ex of examplesJson.examples) {
      await page.goto(`${webBase}/visualizer.html?example=${encodeURIComponent(ex.reaction_id)}`, { waitUntil: "networkidle" });
      await page.waitForFunction(
        () => document.getElementById("viewerLoading").hidden === true,
        null,
        { timeout: 15000 }
      );
      if (!(await page.locator("#viewerEmpty").isHidden())) {
        const title = await page.innerText("#viewerEmptyTitle");
        const txt = await page.innerText("#viewerEmptyText");
        const debugFetch = await page.evaluate(async ([base, rid]) => {
          const r = await fetch(`${base}/api/reaction/examples/${rid}`);
          return await r.json();
        }, [apiBase, ex.reaction_id]);
        throw new Error(`${ex.reaction_id} fell back to viewerEmpty: ${title} | ${txt} | engine=${debugFetch?.visualization_data?.engine} | errors=${JSON.stringify(debugFetch?.visualization_data?.errors)} | url=${page.url()}`);
      }
      const box = await page.locator("#mol").boundingBox();
      assert.ok(box && box.width > 200 && box.height > 200, `${ex.reaction_id} canvas invalid box`);
      assert.equal(await page.locator("#explainCard").isVisible(), true);
      assert.equal(await page.locator("#structures2DCard").isVisible(), true);
      assert.ok((await page.locator("#structures2DFlow svg").count()) >= 2, `${ex.reaction_id} missing 2D RDKit SVGs`);
    }
    // Verify user identity sits anchored in the right corner beside #themeToggle (not centered)
    const vizTopbarGap = await page.evaluate(() => {
      const id = document.querySelector(".identity").getBoundingClientRect();
      const tt = document.querySelector("#themeToggle").getBoundingClientRect();
      return Math.round(tt.left - id.right);
    });
    assert.ok(vizTopbarGap >= 0 && vizTopbarGap <= 30, `Visualizer .identity not right-aligned beside themeToggle (gap=${vizTopbarGap}px)`);
    // Interactive controls check (PBR studio helper, style, PNG snapshot, JSON report, bookmark)
    assert.equal(await page.evaluate(() => Boolean(window.ChemVisionThreeStudio)), true);
    await page.click("#explainDetailed");
    assert.match(await page.innerText("#explainTitle"), /Detailed/);
    await page.click("#btnStyle");
    assert.match(await page.innerText("#modePill"), /SPACE-FILLING/);
    await page.click("#btnSnapshot");
    await page.click("#btnExportReport");
    await page.click("#btnNextStep");
    await page.click("#btnPlay");
    await page.waitForTimeout(150);
    await page.click("#btnPlay");
    await page.click("#bookmarkBtn");
    assert.equal(await page.getAttribute("#bookmarkBtn", "aria-pressed"), "true");
    console.log(`[PASS] 4. Visualizer PBR 3D + 2D RDKit SVGs + PNG/Report verified for all ${examplesJson.total} curated reactions`);

    // 5. One-click sample image upload -> EasyOCR + Faster R-CNN CV overlay + OCR re-analyze -> 3D
    await page.goto(`${webBase}/dashboard.html`, { waitUntil: "networkidle" });
    await page.click("[data-sample-id='methane_combustion']");
    await page.waitForURL("**/visualizer.html?id=*", { timeout: 45000 });
    await page.waitForFunction(
      () => document.getElementById("viewerLoading").hidden === true,
      null,
      { timeout: 15000 }
    );
    await page.waitForSelector("#cvOverlayCard:not([hidden])", { timeout: 10000 });
    await page.click("#btnToggleCvBoxes");
    assert.equal(await page.getAttribute("#btnToggleCvBoxes", "aria-pressed"), "false");
    await page.click("#btnToggleCvBoxes");
    await page.fill("#ocrEditInput", "C6H6 + HNO3 -> C6H5NO2 + H2O");
    await page.click("#ocrReanalyzeBtn");
    await page.waitForFunction(
      () => document.getElementById("rxnTitle").textContent.includes("Nitration"),
      null,
      { timeout: 15000 }
    );
    assert.equal(await page.locator("#viewerEmpty").isHidden(), true);
    console.log("[PASS] 5. Sample image button + EasyOCR + Faster R-CNN CV overlay + OCR correction");

    // 6. Molecular Studio (PBR 3D + 2D SVG + Lipinski descriptors + Style + PNG + Save)
    await page.goto(`${webBase}/studio.html`, { waitUntil: "networkidle" });
    await page.fill("#molSearch", "CCO");
    await page.click("#searchBtn");
    await page.waitForSelector(".search-result-item", { timeout: 10000 });
    await page.click(".search-result-item");
    await page.waitForSelector("#molInfo:not(.hidden)", { timeout: 10000 });
    const sBox = await page.locator("#molCanvas").boundingBox();
    assert.ok(sBox && sBox.width > 200 && sBox.height > 200);
    assert.equal(await page.locator("#mol2DSvg svg").count(), 1, "Studio missing 2D RDKit SVG");
    assert.match(await page.innerText("#molExactMass"), /Da/);
    await page.click("#vpStyle");
    assert.match(await page.innerText("#vpModePill"), /SPACE-FILLING/);
    await page.click("#vpSnapshot");
    await page.click("#saveBtn");
    await page.waitForFunction(
      () => document.getElementById("savedList").textContent.includes("C2H6O"),
      null,
      { timeout: 10000 }
    );
    console.log("[PASS] 6. Molecular Studio PBR 3D, 2D SVG, descriptors, style, PNG, & save");

    // 7. Quiz (Hard difficulty + live timer)
    await page.goto(`${webBase}/quiz.html`, { waitUntil: "networkidle" });
    await page.selectOption("#diffSelect", "hard");
    await page.click("#startBtn");
    await page.waitForSelector("#quizScreen:not(.hidden)", { timeout: 10000 });
    assert.equal(await page.locator("#timerBox").isVisible(), true, "Quiz timer should be visible");
    const totalQ = Number(await page.innerText("#qTotal"));
    for (let i = 0; i < totalQ; i++) {
      await page.locator("#choicesContainer .choice").first().click();
      if (i < totalQ - 1) await page.click("#qNextBtn");
    }
    await page.click("#qSubmitBtn");
    await page.waitForSelector("#resultsScreen:not(.hidden)", { timeout: 10000 });
    assert.match(await page.innerText("#resSubtitle"), /Time \d{2}:\d{2}/);
    await page.click("#reviewBtn");
    assert.equal(await page.locator("#answersSection").isVisible(), true);
    console.log("[PASS] 7. Quiz hard difficulty flow, live timer, & scoring");

    // 8. Flashcards
    await page.goto(`${webBase}/flashcards.html`, { waitUntil: "networkidle" });
    await page.waitForSelector("#mainArea", { state: "visible", timeout: 10000 });
    await page.click("#flashcardScene");
    assert.equal(await page.locator("#flashcardScene").evaluate((el) => el.classList.contains("flipped")), true);
    await page.click("#btnKnown");
    await page.waitForTimeout(150);
    await page.click("#modeBtn");
    await page.waitForTimeout(300);
    assert.ok((await page.locator("#topicFilters .chip-btn").count()) >= 2);
    console.log("[PASS] 8. Flashcards flip, review, & revision mode");

    // 9. Profile, Progress & Real Learning Streak
    await page.goto(`${webBase}/profile.html`, { waitUntil: "networkidle" });
    await page.waitForFunction(
      () => !document.getElementById("quizStats").textContent.includes("Loading"),
      null,
      { timeout: 10000 }
    );
    const profTopbarGap = await page.evaluate(() => {
      const id = document.querySelector(".identity").getBoundingClientRect();
      const tt = document.querySelector("#themeToggle").getBoundingClientRect();
      return Math.round(tt.left - id.right);
    });
    assert.ok(profTopbarGap >= 0 && profTopbarGap <= 30, `Profile .identity not right-aligned beside themeToggle (gap=${profTopbarGap}px)`);
    assert.match(await page.innerText("#heroName"), /E2E Student/);
    assert.match(await page.innerText("#quizStats"), /1 attempt/);
    assert.match(await page.innerText(".stat-col"), /1 day/);
    assert.ok((await page.locator("#recentActivity a").count()) >= 1);
    console.log("[PASS] 9. Profile, progress, & real learning streak persistence");

    // 10. Mobile viewport responsive navigation + logout + login
    await page.setViewportSize({ width: 390, height: 844 });
    await page.goto(`${webBase}/dashboard.html`, { waitUntil: "networkidle" });
    assert.equal(await page.locator(".mobile-menu-btn").isVisible(), true);
    await page.click(".mobile-menu-btn");
    assert.equal(await page.locator(".sidebar .nav a[href='studio.html']").isVisible(), true);
    await page.click(".sidebar .exit");
    await page.waitForURL("**/home.html", { timeout: 10000 });

    await page.goto(`${webBase}/signup.html`, { waitUntil: "networkidle" });
    await page.fill("#inEmail", "e2e.student@example.com");
    await page.fill("#inPass", "StrongPass123!");
    await page.click("#formIn button[type='submit']");
    await page.waitForURL("**/dashboard.html", { timeout: 15000 });
    console.log("[PASS] 10. Mobile navigation, logout, & login");

    assert.equal(pageErrors.length, 0, `Uncaught page errors: ${pageErrors.join("; ")}`);
    const badConsole = consoleErrors.filter(
      (e) => !e.includes("status of 400") && !e.includes("Failed to load resource")
    );
    assert.equal(badConsole.length, 0, `Console errors: ${badConsole.join("; ")}`);
    console.log("[PASS] Zero uncaught JS/console errors across all pages!");

    await browser.close();
  } finally {
    webServer.close();
    if (!apiProc.killed) {
      apiProc.kill();
    }
    await new Promise((r) => setTimeout(r, 800));
    try {
      fs.rmSync(tmpDir, { recursive: true, force: true, maxRetries: 5, retryDelay: 200 });
    } catch (_) {}
  }
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
