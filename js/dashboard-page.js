(function () {
  const api = window.ChemVisionAPI;
  if (!api || !api.requireAuth()) return;

  const $  = (sel) => document.querySelector(sel);
  const $$ = (sel) => document.querySelectorAll(sel);

  const reactionsWrap = $(".reactions");
  const demoGrid      = document.getElementById("demoExamplesGrid");
  const dz            = document.getElementById("dz");
  const input         = document.getElementById("fileInput");

  let allExamples = [];
  let activeDifficulty = "easy";

  function greeting() {
    const h = new Date().getHours();
    if (h < 12) return "Good morning";
    if (h < 17) return "Good afternoon";
    return "Good evening";
  }

  function setIdentity(user) {
    if (!user) return;
    const firstName = (user.full_name || "there").split(/\s+/)[0];
    const title  = $(".greeting h1");
    const name   = $(".identity .who b");
    const field  = $(".identity .who span");
    const avatar = $(".avatar");
    if (title)  title.textContent  = `${greeting()}, ${firstName}`;
    if (name)   name.textContent   = user.full_name;
    if (field)  field.textContent  = user.field_of_study || "Chemistry";
    if (avatar) avatar.textContent = api.initials(user.full_name);
    const topAvatar = document.getElementById("topAvatar");
    if (topAvatar) topAvatar.textContent = api.initials(user.full_name);
  }

  function updateStatCards(reactions, progress) {
    const cards = $$(".stat-card b");
    if (cards[0]) cards[0].textContent = reactions.length;
    if (cards[1] && progress) {
      const reviewed = progress.flashcards_reviewed || 0;
      cards[1].textContent = reviewed > 0 ? reviewed + " cards" : "—";
    }
  }

  function renderModelMetrics(ms) {
    const classifier = ms.reaction_classifier?.complete_test_evaluation || {};
    const detector = ms.diagram_detector?.test_metrics || {};
    const percent = (value) => Number.isFinite(Number(value))
      ? `${(Number(value) * 100).toFixed(2)}%`
      : "—";
    const classifierEl = document.getElementById("classifierMetrics");
    const detectorEl = document.getElementById("detectorMetrics");
    if (classifierEl) {
      classifierEl.innerHTML = [
        ["Accuracy", classifier.top1_accuracy],
        ["Macro precision", classifier.macro_precision],
        ["Macro recall", classifier.macro_recall],
        ["Macro F1", classifier.macro_f1],
      ].map(([label, value]) => `<div><b>${percent(value)}</b><span>${label}</span></div>`).join("");
    }
    if (detectorEl) {
      detectorEl.innerHTML = [
        ["Micro precision", detector.micro_precision],
        ["Micro recall", detector.micro_recall],
        ["Micro F1", detector.micro_f1],
      ].map(([label, value]) => `<div><b>${percent(value)}</b><span>${label}</span></div>`).join("");
    }
  }

  function renderDemoExamples(difficulty) {
    if (!demoGrid) return;
    const filtered = allExamples.filter((ex) => ex.difficulty === difficulty);
    if (!filtered.length) {
      demoGrid.innerHTML = `<article class="demo-card"><h4>No ${api.escapeHtml(difficulty)} examples available.</h4></article>`;
      return;
    }

    demoGrid.innerHTML = filtered
      .map((ex) => {
        const reagents = (ex.reagents || []).join(", ") || "Reactants only";
        const conds    = (ex.conditions || []).slice(0, 3).join(", ") || "Standard";
        return `
          <article class="demo-card" data-rxn-id="${api.escapeHtml(ex.reaction_id)}">
            <div class="demo-top">
              <span class="demo-badge ${api.escapeHtml(ex.difficulty)}">${api.escapeHtml(ex.difficulty)}</span>
              <span class="demo-cat">${api.escapeHtml(ex.reaction_type)}</span>
            </div>
            <h4>${api.escapeHtml(ex.reaction_name)}</h4>
            <p class="demo-eqn">${api.formatEquation(ex.equation)}</p>
            <div class="demo-meta">
              <div><b>Reactants:</b> ${api.escapeHtml((ex.reactants || []).join(" + "))}</div>
              <div><b>Products:</b> ${api.escapeHtml((ex.products || []).join(" + "))}</div>
              <div><b>Reagents &amp; Conditions:</b> ${api.escapeHtml(reagents)} · ${api.escapeHtml(conds)}</div>
            </div>
            <div class="demo-actions">
              <button class="demo-btn" type="button" data-visualize-id="${api.escapeHtml(ex.reaction_id)}">
                Visualize in 3D →
              </button>
            </div>
          </article>`;
      })
      .join("");

    demoGrid.querySelectorAll("[data-visualize-id]").forEach((btn) => {
      btn.addEventListener("click", async () => {
        const reactionId = btn.dataset.visualizeId;
        btn.disabled = true;
        btn.textContent = "Generating 3D…";
        try {
          const res = await api.analyzeReaction({ reaction_id: reactionId, save_history: true });
          if (res && res.id != null) {
            window.location.href = `visualizer.html?id=${encodeURIComponent(res.id)}`;
          } else {
            window.location.href = `visualizer.html?example=${encodeURIComponent(reactionId)}`;
          }
        } catch (_err) {
          window.location.href = `visualizer.html?example=${encodeURIComponent(reactionId)}`;
        }
      });
    });
  }

  function renderReactions(reactions) {
    if (!reactionsWrap) return;
    if (!reactions.length) {
      reactionsWrap.innerHTML = `
        <article class="rcard">
          <span class="tag">READY</span>
          <h4>No reactions yet</h4>
          <p class="eqn">Upload an image, enter an equation, or pick an Easy / Medium / Hard demo above.</p>
          <hr>
          <div class="yield-row">
            <div><span class="lbl">STATUS</span><span class="val">0</span></div>
          </div>
        </article>`;
      return;
    }
    reactionsWrap.innerHTML = reactions
      .slice(0, 6)
      .map((r) => `
        <article class="rcard" data-id="${r.id}" tabindex="0" role="button">
          <span class="tag">${api.escapeHtml((r.difficulty ? r.difficulty.toUpperCase() + " · " : "") + (r.reaction_type || "REACTION"))}</span>
          <h4>${api.escapeHtml(r.reaction_name)}</h4>
          <p class="eqn">${api.formatEquation(r.equation)}</p>
          <hr>
          <div class="yield-row">
            <div>
              <span class="lbl">${r.requires_verification ? "NEEDS REVIEW" : (r.prediction_source || "VERIFIED")}</span>
              <span class="val">${r.ocr_confidence == null ? "RDKit 3D" : Math.round(r.ocr_confidence * 100) + "%"}</span>
            </div>
            <div class="go"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12h14M13 6l6 6-6 6"/></svg></div>
          </div>
        </article>`)
      .join("");

    reactionsWrap.querySelectorAll(".rcard[data-id]").forEach((card) => {
      const open = () => (window.location.href = `visualizer.html?id=${card.dataset.id}`);
      card.addEventListener("click", open);
      card.addEventListener("keydown", (e) => {
        if (e.key === "Enter" || e.key === " ") open();
      });
    });
  }

  function setDropzone(message, busy = false) {
    if (!dz) return;
    const title = dz.querySelector("b");
    const sub   = dz.querySelector("span");
    if (title) title.textContent = message;
    if (sub)   sub.textContent   = busy
      ? "Running EasyOCR + Hybrid Resolver + RDKit 3D…"
      : "PNG, JPG or WEBP · up to 8 MB";
  }

  async function loadDashboard() {
    try {
      const [user, reactions] = await Promise.all([api.profile(), api.reactions()]);
      api.saveSession({ user });
      setIdentity(user);
      renderReactions(reactions);

      api.profileProgress().then((progress) => {
        updateStatCards(reactions, progress);
      }).catch(() => {
        updateStatCards(reactions, null);
      });

      api.reactionExamples().then((res) => {
        allExamples = res.examples || [];
        renderDemoExamples(activeDifficulty);
      }).catch(() => {
        if (demoGrid) demoGrid.innerHTML = `<article class="demo-card"><h4>Could not load curated reaction examples.</h4></article>`;
      });

      api.modelsStatus().then((ms) => {
        renderModelMetrics(ms);
        const sumEl = document.getElementById("modelStatusSummary");
        const detEl = document.getElementById("modelStatusDetail");
        if (sumEl) {
          const ocrOk = ms.easyocr && ms.easyocr.installed ? "EasyOCR ready" : "EasyOCR offline";
          const rdkitOk = ms.rdkit && ms.rdkit.installed ? `RDKit ${ms.rdkit.version}` : "RDKit missing";
          sumEl.textContent = `${ocrOk} · ${rdkitOk}`;
        }
        if (detEl && ms.reaction_classifier) {
          const evalStats = ms.reaction_classifier.complete_test_evaluation || {};
          detEl.textContent = `ML Classifier: experimental (${evalStats.correct ?? 1}/${evalStats.total_images ?? 54} test); Curated KB active`;
        }
      }).catch(() => {});
    } catch (error) {
      renderReactions([]);
      setDropzone(error.message);
    }
  }

  // Difficulty tabs
  document.querySelectorAll(".diff-tab").forEach((tab) => {
    tab.addEventListener("click", () => {
      document.querySelectorAll(".diff-tab").forEach((t) => t.classList.remove("active"));
      tab.classList.add("active");
      activeDifficulty = tab.dataset.diff || "easy";
      renderDemoExamples(activeDifficulty);
    });
  });

  // Direct text / SMILES analysis
  const textForm = document.getElementById("textAnalyzeForm");
  const textInput = document.getElementById("textReactionInput");
  const textBtn = document.getElementById("textAnalyzeBtn");
  const textStatus = document.getElementById("textAnalyzeStatus");

  if (textForm && textInput) {
    textForm.addEventListener("submit", async (e) => {
      e.preventDefault();
      const raw = textInput.value.trim();
      if (!raw) return;
      if (textBtn) { textBtn.disabled = true; textBtn.textContent = "Analyzing…"; }
      if (textStatus) { textStatus.classList.remove("err"); textStatus.textContent = "Resolving reaction and generating RDKit 3D conformers…"; }
      try {
        const isSmiles = raw.includes(">>");
        const res = await api.analyzeReaction(
          isSmiles ? { smiles: raw, save_history: true } : { equation: raw, save_history: true }
        );
        if (!res.success || res.prediction_source === "UNSUPPORTED_REACTION") {
          if (textStatus) {
            textStatus.classList.add("err");
            textStatus.textContent = res.explanation || "Unsupported reaction. Pick an Easy/Medium/Hard example below or enter a balanced SMILES reaction (A.B>>C).";
          }
          return;
        }
        if (res.id != null) {
          window.location.href = `visualizer.html?id=${encodeURIComponent(res.id)}`;
        } else if (res.reaction_id) {
          window.location.href = `visualizer.html?example=${encodeURIComponent(res.reaction_id)}`;
        }
      } catch (err) {
        if (textStatus) {
          textStatus.classList.add("err");
          textStatus.textContent = err.message;
        }
      } finally {
        if (textBtn) { textBtn.disabled = false; textBtn.textContent = "Analyze & Visualize"; }
      }
    });
  }

  // Image upload
  let isUploading = false;
  async function upload(file) {
    if (!file || isUploading) return;
    isUploading = true;
    setDropzone(`Analyzing ${file.name}…`, true);
    try {
      const reaction = await api.uploadReaction(file);
      if (!reaction || reaction.id == null) {
        throw new Error("The upload was saved, but the server did not return a reaction ID.");
      }
      setDropzone("Analysis complete. Opening the visualizer…", true);
      window.location.assign(`visualizer.html?id=${encodeURIComponent(reaction.id)}`);
    } catch (error) {
      setDropzone(error.message);
    } finally {
      isUploading = false;
      if (input) input.value = "";
    }
  }

  if (input) input.addEventListener("change", () => upload(input.files?.[0]));
  if (dz) {
    dz.addEventListener("drop", (e) => {
      const file = e.dataTransfer?.files?.[0];
      if (file) upload(file);
    });
  }

  // One-click sample image demo buttons
  document.querySelectorAll("[data-sample-id]").forEach((btn) => {
    btn.addEventListener("click", async () => {
      const sampleId = btn.dataset.sampleId;
      if (!sampleId) return;
      btn.disabled = true;
      setDropzone(`Loading sample image (${sampleId.replaceAll("_", " ")})…`, true);
      try {
        const blob = await api.visionSampleBlob(sampleId);
        const file = new File([blob], `${sampleId}_sample.png`, { type: "image/png" });
        await upload(file);
      } catch (err) {
        setDropzone(err.message);
      } finally {
        btn.disabled = false;
      }
    });
  });

  $$(".exit").forEach((link) => {
    link.addEventListener("click", (e) => {
      e.preventDefault();
      api.logout();
    });
  });

  loadDashboard();
})();
