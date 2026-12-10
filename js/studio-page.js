(function () {
  const api = window.ChemVisionAPI;
  if (!api || !api.requireAuth()) return;

  const $ = (id) => document.getElementById(id);

  // ── element colours (vivid CPK) ───────────────────────────────────────────
  const ELEMENT = {
    hydrogen:   { label: "Hydrogen",   symbol: "H",  color: 0xf2f6fa, hex: "#e8f0f2", radius: 0.30, vdw: 0.64 },
    carbon:     { label: "Carbon",     symbol: "C",  color: 0x1e252d, hex: "#1e252d", radius: 0.48, vdw: 0.94 },
    oxygen:     { label: "Oxygen",     symbol: "O",  color: 0xd61a1a, hex: "#d61a1a", radius: 0.48, vdw: 0.88 },
    nitrogen:   { label: "Nitrogen",   symbol: "N",  color: 0x2563eb, hex: "#2563eb", radius: 0.46, vdw: 0.90 },
    chlorine:   { label: "Chlorine",   symbol: "Cl", color: 0x16a34a, hex: "#16a34a", radius: 0.52, vdw: 1.00 },
    sodium:     { label: "Sodium",     symbol: "Na", color: 0x7c4dff, hex: "#7c4dff", radius: 0.52, vdw: 1.10 },
    sulfur:     { label: "Sulfur",     symbol: "S",  color: 0xeab308, hex: "#eab308", radius: 0.50, vdw: 1.02 },
    fluorine:   { label: "Fluorine",   symbol: "F",  color: 0x4ade80, hex: "#4ade80", radius: 0.44, vdw: 0.84 },
    bromine:    { label: "Bromine",    symbol: "Br", color: 0x9e2a1c, hex: "#9e2a1c", radius: 0.54, vdw: 1.06 },
    phosphorus: { label: "Phosphorus", symbol: "P",  color: 0xea580c, hex: "#ea580c", radius: 0.50, vdw: 1.02 },
    iodine:     { label: "Iodine",     symbol: "I",  color: 0x7e22ce, hex: "#7e22ce", radius: 0.56, vdw: 1.12 },
  };

  // ── state ─────────────────────────────────────────────────────────────────
  let currentMolData = null;
  let searchTimer    = null;
  let threeState     = null;   // { renderer, scene, camera, root, … }
  let atomLabels     = [];
  let activeStyle    = "ball_stick";

  // ── identity ──────────────────────────────────────────────────────────────
  async function loadIdentity() {
    try {
      const user = await api.profile();
      api.saveSession({ user });
      $("topName").textContent   = user.full_name;
      $("topField").textContent  = user.field_of_study || "Chemistry";
      $("topAvatar").textContent = api.initials(user.full_name);
    } catch (_) {}
  }

  // ── toast ─────────────────────────────────────────────────────────────────
  let toastTimer;
  function showToast(msg) {
    $("toastText").textContent = msg;
    const t = $("toast");
    t.classList.add("show");
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => t.classList.remove("show"), 2600);
  }

  // ── search ────────────────────────────────────────────────────────────────
  $("molSearch").addEventListener("input", (e) => {
    clearTimeout(searchTimer);
    if (!e.target.value.trim()) {
      $("searchResults").innerHTML = "";
      return;
    }
    searchTimer = setTimeout(() => doSearch(e.target.value.trim()), 450);
  });

  $("molSearch").addEventListener("keydown", (e) => {
    if (e.key === "Enter") {
      clearTimeout(searchTimer);
      doSearch($("molSearch").value.trim());
    }
  });

  $("searchBtn").addEventListener("click", () => {
    clearTimeout(searchTimer);
    doSearch($("molSearch").value.trim());
  });

  async function doSearch(q) {
    if (!q) return;
    $("searchBtn").disabled = true;
    $("searchResults").innerHTML = `<div class="search-loading">Searching…</div>`;
    try {
      const results = await api.searchMolecules(q);
      renderSearchResults(results);
    } catch (err) {
      $("searchResults").innerHTML =
        `<div class="search-error">${api.escapeHtml(err.message)}</div>`;
    } finally {
      $("searchBtn").disabled = false;
    }
  }

  function renderSearchResults(results) {
    if (!results || results.length === 0) {
      $("searchResults").innerHTML =
        `<div class="search-error">No molecules found. Try a different name or SMILES.</div>`;
      return;
    }
    $("searchResults").innerHTML = results
      .map(
        (r, i) => `
        <div class="search-result-item" data-idx="${i}">
          <div class="result-name">${api.escapeHtml(r.name || r.smiles)}</div>
          <div class="result-meta">${api.escapeHtml(r.formula || "")}${r.molecular_weight ? " · " + parseFloat(r.molecular_weight).toFixed(2) + " g/mol" : ""} · ${api.escapeHtml(r.source || "")}</div>
        </div>`
      )
      .join("");

    $("searchResults").querySelectorAll(".search-result-item").forEach((el) => {
      el.addEventListener("click", () => {
        const r = results[parseInt(el.dataset.idx)];
        $("searchResults").innerHTML = "";
        validateAndLoad(r.smiles, r.name, r.source, r.identifiers);
      });
    });
  }

  // ── validate SMILES directly ──────────────────────────────────────────────
  async function validateAndLoad(smiles, name, sourceOverride, identifiersOverride) {
    try {
      const mol = await api.validateMolecule({ query: smiles, name: name || null });
      loadMolecule({
        ...mol,
        source: sourceOverride || mol.source || "RDKit",
        identifiers: identifiersOverride || mol.identifiers || {},
      });
    } catch (err) {
      showToast("Invalid SMILES: " + err.message);
    }
  }

  // ── load molecule into panel + 3D ─────────────────────────────────────────
  function loadMolecule(data) {
    currentMolData = data;

    // fill info panel
    $("molName").textContent   = data.name    || data.smiles || "Molecule";
    $("molFormula").textContent = data.formula || "—";
    $("molMW").textContent     = data.molecular_weight
      ? parseFloat(data.molecular_weight).toFixed(3) + " g/mol"
      : "—";

    const vizData  = data.visualization_data || {};
    const allAtoms = [
      ...((vizData.molecules?.reactants || []).flatMap((m) => m.atoms || [])),
      ...((vizData.molecules?.products  || []).flatMap((m) => m.atoms || [])),
    ];
    const allBonds = [
      ...((vizData.molecules?.reactants || []).flatMap((m) => m.bonds || [])),
      ...((vizData.molecules?.products  || []).flatMap((m) => m.bonds || [])),
    ];

    // For a single molecule, atoms/bonds may be directly on the object
    const atoms = data.atoms || allAtoms;
    const bonds = data.bonds || allBonds;

    $("molAtoms").textContent  = atoms.length || "—";
    $("molBonds").textContent  = bonds.length || "—";
    $("molSource").textContent = data.source || "Search";
    $("molSmiles").textContent = data.smiles || "—";

    const props = data.properties || {};
    if ($("molExactMass")) $("molExactMass").textContent = props.exact_mass != null ? `${Number(props.exact_mass).toFixed(3)} Da` : "—";
    if ($("molRings")) $("molRings").textContent = props.ring_count != null ? String(props.ring_count) : "—";
    if ($("molHBond")) $("molHBond").textContent = (props.hbd_count != null && props.hba_count != null) ? `${props.hbd_count} / ${props.hba_count}` : "—";
    if ($("molRotBonds")) $("molRotBonds").textContent = props.rotatable_bonds != null ? String(props.rotatable_bonds) : "—";

    const firstMol = (vizData.molecules?.reactants || [])[0] || {};
    const wrap2d = $("mol2DWrap");
    const svg2d = $("mol2DSvg");
    if (wrap2d && svg2d) {
      if (firstMol.svg_2d) {
        svg2d.innerHTML = firstMol.svg_2d;
        wrap2d.style.display = "block";
      } else {
        svg2d.innerHTML = "";
        wrap2d.style.display = "none";
      }
    }

    $("molInfo").classList.remove("hidden");
    const legend = $("molLegend");
    if (legend) {
      const seen = new Map();
      list(atoms).forEach((atom) => {
        const el = atom.element || "unknown";
        if (!seen.has(el)) {
          const meta = ELEMENT[el] || { label: el, hex: "#8fb3b6" };
          seen.set(el, meta);
        }
      });
      if (seen.size) {
        legend.innerHTML = Array.from(seen.values())
          .map((m) => `<span class="legend-item"><span class="legend-dot" style="background:${m.hex};border:1px solid color-mix(in srgb,var(--ink) 32%,transparent)"></span>${api.escapeHtml(m.label || m.symbol || "")}</span>`)
          .join("");
      }
      legend.style.display = "flex";
    }
    $("vpEmpty").style.display   = "none";

    // render 3D
    renderScene({ atoms, bonds });
  }

  // ── Three.js scene ────────────────────────────────────────────────────────
  function list(v) { return Array.isArray(v) ? v.filter(Boolean) : []; }

  function renderScene({ atoms, bonds }) {
    if (threeState) {
      threeState.dispose();
      threeState = null;
    }
    if (!list(atoms).length) {
      const canvas = $("molCanvas");
      if (canvas) canvas.style.display = "none";
      $("vpEmpty").style.display = "flex";
      $("vpEmpty").querySelector("p").textContent = "No 3D data available";
      $("vpEmpty").querySelector("span").textContent = "Choose a molecule with a supported 3D structure to view it here.";
      return;
    }
    if (!window.THREE) {
      $("vpEmpty").style.display = "flex";
      $("vpEmpty").querySelector("p").textContent = "Three.js not loaded";
      return;
    }
    const THREE = window.THREE;
    const studio = window.ChemVisionThreeStudio;
    const canvasWrap = $("canvasWrap");

    // Replace canvas
    const oldCanvas = $("molCanvas");
    const canvas    = oldCanvas.cloneNode(false);
    canvas.style.display = "block";
    oldCanvas.replaceWith(canvas);

    const scene    = new THREE.Scene();
    const w        = canvasWrap.clientWidth  || 600;
    const h        = canvasWrap.clientHeight || 500;
    const camera   = new THREE.PerspectiveCamera(35, w / h, 0.1, 200);

    let renderer;
    try {
      renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true });
    } catch (_error) {
      $("vpEmpty").style.display = "flex";
      $("vpEmpty").querySelector("p").textContent = "3D graphics are unavailable";
      $("vpEmpty").querySelector("span").textContent = "This browser could not create a WebGL canvas.";
      return;
    }
    if (studio) studio.applyStudioRenderer(THREE, renderer);
    else renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
    renderer.setSize(w, h, false);

    const envBundle = studio ? studio.createStudioEnvMap(THREE, renderer) : { envMap: null, dispose() {} };
    if (envBundle.envMap) scene.environment = envBundle.envMap;
    if (studio) studio.addStudioLights(THREE, scene);
    else {
      scene.add(new THREE.AmbientLight(0xffffff, 0.6));
      const key = new THREE.DirectionalLight(0xffffff, 0.9);
      key.position.set(-4, 6, 8);
      scene.add(key);
    }

    const root = new THREE.Group();
    scene.add(root);

    // build glossy PBR atoms
    const byId      = new Map();
    const radiiById = new Map();
    const atomMeshes = [];
    const bondMeshes = [];
    atomLabels = [];
    const sphereGeo = new THREE.SphereGeometry(1, 64, 48);
    list(atoms).forEach((atom) => {
      const meta = ELEMENT[atom.element] || { symbol: atom.element || "?", color: 0x8fb3b6, radius: 0.42, vdw: 0.88 };
      const mat = studio
        ? studio.createAtomMaterial(THREE, meta.color, envBundle.envMap)
        : new THREE.MeshPhongMaterial({ color: meta.color, specular: 0xffffff, shininess: 120 });
      const mesh = new THREE.Mesh(sphereGeo, mat);
      mesh.scale.setScalar(meta.radius);
      mesh.position.fromArray(atom.position || [0, 0, 0]);
      mesh.userData = { baseRadius: meta.radius, vdwRadius: meta.vdw || meta.radius * 2.0 };
      byId.set(atom.id, mesh.position.clone());
      radiiById.set(atom.id, meta.radius);
      atomMeshes.push(mesh);
      root.add(mesh);

      const label = studio ? studio.createCrispLabelSprite(THREE, renderer, meta.symbol || "?") : null;
      if (label) {
        label.position.copy(mesh.position).add(new THREE.Vector3(0, meta.radius + 0.22, 0));
        root.add(label);
        atomLabels.push(label);
      }
    });

    // build satin clearcoat bonds
    const bondGeo = new THREE.CylinderGeometry(1, 1, 1, 28, 1, true);
    const bondMat = studio
      ? studio.createBondMaterial(THREE, envBundle.envMap, { color: 0x9aaab6 })
      : new THREE.MeshPhongMaterial({ color: 0x9aaab6, specular: 0xffffff, shininess: 100 });
    const up      = new THREE.Vector3(0, 1, 0);
    const viewZ   = new THREE.Vector3(0, 0, 1);
    list(bonds).forEach((bond) => {
      const a = byId.get(bond.from);
      const b = byId.get(bond.to);
      if (!a || !b) return;
      const dir = new THREE.Vector3().subVectors(b, a);
      if (dir.length() < 0.001) return;
      dir.normalize();
      const start = a.clone().addScaledVector(dir, (radiiById.get(bond.from) || 0.4) * 0.65);
      const end = b.clone().addScaledVector(dir, -(radiiById.get(bond.to) || 0.4) * 0.65);
      const bondVector = new THREE.Vector3().subVectors(end, start);
      const length = bondVector.length();
      if (length < 0.05) return;
      let perpendicular = new THREE.Vector3().crossVectors(dir, viewZ);
      if (perpendicular.lengthSq() < 0.02) perpendicular.crossVectors(dir, up);
      if (perpendicular.lengthSq() < 0.001) perpendicular.set(1, 0, 0);
      perpendicular.normalize();
      const order = Number(bond.order) || 1;
      const count = order >= 2.5 ? 3 : order >= 1.5 ? 2 : 1;
      const spacing = count === 3 ? 0.145 : 0.175;
      const offsets = count === 1 ? [0] : count === 2 ? [-spacing / 2, spacing / 2] : [-spacing, 0, spacing];
      offsets.forEach((offset) => {
        const cyl = new THREE.Mesh(bondGeo, bondMat);
        const radius = count === 1 ? 0.072 : count === 2 ? 0.048 : 0.038;
        cyl.scale.set(radius, length, radius);
        cyl.position.copy(start).add(end).multiplyScalar(0.5).addScaledVector(perpendicular, offset);
        cyl.quaternion.setFromUnitVectors(up, bondVector.clone().normalize());
        bondMeshes.push(cyl);
        root.add(cyl);
      });
    });

    function applyStyle(mode) {
      activeStyle = mode;
      const pill = $("vpModePill");
      const btn = $("vpStyle");
      if (mode === "space_filling") {
        if (pill) pill.textContent = "SPACE-FILLING";
        if (btn) btn.textContent = "Space-Filling";
        atomMeshes.forEach((m) => m.scale.setScalar(m.userData.vdwRadius));
        bondMeshes.forEach((b) => { b.visible = false; });
      } else if (mode === "stick") {
        if (pill) pill.textContent = "STICK MODEL";
        if (btn) btn.textContent = "Stick";
        atomMeshes.forEach((m) => m.scale.setScalar(0.14));
        bondMeshes.forEach((b) => { b.visible = true; });
      } else {
        if (pill) pill.textContent = "BALL & STICK";
        if (btn) btn.textContent = "Ball & Stick";
        atomMeshes.forEach((m) => m.scale.setScalar(m.userData.baseRadius));
        bondMeshes.forEach((b) => { b.visible = true; });
      }
    }
    applyStyle(activeStyle);

    const bounds = new THREE.Box3().setFromObject(root);
    const center = bounds.getCenter(new THREE.Vector3());
    root.position.sub(center);
    const sphere = bounds.getBoundingSphere(new THREE.Sphere());
    const fitDistance = Math.max(6, sphere.radius / Math.sin(THREE.MathUtils.degToRad(35 / 2)) * 1.12);
    const minZoom = Math.max(4, fitDistance * 0.48);
    const maxZoom = Math.max(36, fitDistance * 2.4, bounds.getSize(new THREE.Vector3()).length() * 2.5);
    camera.position.set(0, 0, fitDistance);
    camera.far = maxZoom * 5;
    camera.updateProjectionMatrix();

    // interaction
    let tx = 0.1, ty = 0.4, cx = 0.1, cy = 0.4;
    let dragging = false, lx = 0, ly = 0, zoom = fitDistance;

    canvas.addEventListener("pointerdown", (e) => {
      dragging = true; lx = e.clientX; ly = e.clientY;
      canvas.setPointerCapture(e.pointerId);
    });
    canvas.addEventListener("pointermove", (e) => {
      if (!dragging) return;
      ty += (e.clientX - lx) * 0.006;
      tx  = Math.max(-1.2, Math.min(1.2, tx + (e.clientY - ly) * 0.005));
      lx = e.clientX; ly = e.clientY;
    });
    ["pointerup", "pointercancel"].forEach((n) =>
      canvas.addEventListener(n, () => (dragging = false))
    );
    canvas.addEventListener("wheel", (e) => {
      e.preventDefault();
      zoom = Math.max(minZoom, Math.min(maxZoom, zoom + e.deltaY * 0.015));
    }, { passive: false });

    // toolbar
    $("vpReset").onclick = () => { tx = 0.1; ty = 0.4; zoom = fitDistance; };
    $("vpFit").onclick   = () => { zoom = fitDistance; };
    const labelsBtn = $("vpLabels");
    if (labelsBtn) labelsBtn.onclick = () => {
      const visible = labelsBtn.getAttribute("aria-pressed") !== "true";
      labelsBtn.setAttribute("aria-pressed", String(visible));
      labelsBtn.textContent = visible ? "Labels on" : "Labels off";
      atomLabels.forEach((label) => { label.visible = visible; });
    };
    const styleBtn = $("vpStyle");
    if (styleBtn) {
      const modes = ["ball_stick", "space_filling", "stick"];
      styleBtn.onclick = () => {
        applyStyle(modes[(modes.indexOf(activeStyle) + 1) % modes.length]);
      };
    }
    const snapBtn = $("vpSnapshot");
    if (snapBtn) {
      snapBtn.onclick = () => {
        const slug = (currentMolData && (currentMolData.formula || currentMolData.name) || "molecule")
          .toLowerCase()
          .replace(/[^a-z0-9]+/g, "_");
        if (studio) studio.exportCanvasPng(renderer, scene, camera, `chemvision_studio_${slug}.png`);
      };
    }
    $("vpFull").onclick  = () =>
      !document.fullscreenElement
        ? canvasWrap.requestFullscreen?.()
        : document.exitFullscreen?.();

    function resize() {
      const nw = canvasWrap.clientWidth;
      const nh = canvasWrap.clientHeight;
      if (!nw || !nh) return;
      renderer.setSize(nw, nh, false);
      camera.aspect = nw / nh;
      camera.updateProjectionMatrix();
    }
    const onFullscreen = () => setTimeout(resize, 50);
    window.addEventListener("resize", resize);
    document.addEventListener("fullscreenchange", onFullscreen);
    resize();

    let rafId;
    function loop() {
      rafId = requestAnimationFrame(loop);
      cx += (tx - cx) * 0.08;
      cy += (ty - cy) * 0.08;
      camera.position.z += (zoom - camera.position.z) * 0.12;
      root.rotation.set(cx, cy, 0);
      renderer.render(scene, camera);
    }
    loop();

    threeState = {
      dispose() {
        cancelAnimationFrame(rafId);
        window.removeEventListener("resize", resize);
        document.removeEventListener("fullscreenchange", onFullscreen);
        if (envBundle && typeof envBundle.dispose === "function") envBundle.dispose();
        renderer.dispose();
        scene.traverse((obj) => {
          if (obj.geometry) obj.geometry.dispose();
          if (obj.material) {
            const materials = Array.isArray(obj.material) ? obj.material : [obj.material];
            materials.forEach((material) => {
              if (material.map) material.map.dispose();
              material.dispose();
            });
          }
        });
      },
    };
  }

  // ── save molecule ─────────────────────────────────────────────────────────
  $("saveBtn").addEventListener("click", async () => {
    if (!currentMolData || !currentMolData.smiles) return;
    $("saveBtn").disabled    = true;
    $("saveBtn").textContent = "Saving…";
    try {
      await api.saveMolecule({
        name:        currentMolData.name || currentMolData.smiles,
        smiles:      currentMolData.smiles,
        source:      currentMolData.source || "Studio",
        identifiers: currentMolData.identifiers || {},
      });
      showToast("Molecule saved to your collection");
      loadSaved();
    } catch (err) {
      showToast("Save failed: " + err.message);
    } finally {
      $("saveBtn").disabled    = false;
      $("saveBtn").textContent = "Save Molecule";
    }
  });

  // ── copy SMILES ───────────────────────────────────────────────────────────
  $("copyBtn").addEventListener("click", () => {
    if (!currentMolData?.smiles) return;
    navigator.clipboard?.writeText(currentMolData.smiles).then(() => {
      showToast("SMILES copied to clipboard");
    }).catch(() => {
      showToast("SMILES: " + currentMolData.smiles);
    });
  });

  // ── load saved molecules ──────────────────────────────────────────────────
  async function loadSaved() {
    const list = $("savedList");
    try {
      const saved = await api.savedMolecules();
      if (!saved.length) {
        list.innerHTML = `<p style="font-size:13px;color:var(--muted);padding:8px 4px">No saved molecules yet.</p>`;
        return;
      }
      list.innerHTML = saved
        .map(
          (m) => `
          <div class="saved-item" data-smiles="${api.escapeHtml(m.smiles)}" data-name="${api.escapeHtml(m.name)}">
            <span class="saved-dot"></span>
            <div class="saved-item-text">
              <div class="saved-item-name">${api.escapeHtml(m.name)}</div>
              <div class="saved-item-meta">${api.escapeHtml(m.formula || m.smiles)}</div>
            </div>
          </div>`
        )
        .join("");
      list.querySelectorAll(".saved-item").forEach((el) => {
        el.addEventListener("click", () =>
          validateAndLoad(el.dataset.smiles, el.dataset.name)
        );
      });
    } catch (_) {
      list.innerHTML = `<p style="font-size:13px;color:var(--muted);padding:8px 4px">Could not load saved molecules.</p>`;
    }
  }

  // ── exit ──────────────────────────────────────────────────────────────────
  document.querySelectorAll(".exit").forEach((el) => {
    el.addEventListener("click", (e) => { e.preventDefault(); api.logout(); });
  });

  // ── init ──────────────────────────────────────────────────────────────────
  loadIdentity();
  loadSaved();
})();
