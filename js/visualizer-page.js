/**
 * ChemVision AI — Interactive Three.js 3D Visualizer Controller
 *
 * Supports:
 *  - Saved DB reactions (?id=<reaction_db_id>)
 *  - Curated demo examples (?example=<reaction_id>)
 *  - Ionic & zero-bond species (NaCl, Br-, OH-, NaOH)
 *  - Atom click inspection (raycasting), bond highlighting, Ball&Stick/Space-Filling/Stick modes
 *  - Synced 4-stage reaction animation (Play, Pause, Restart, Prev Step, Next Step, Speed)
 *  - Beginner vs Detailed educational explanations & inline OCR equation correction
 */
(function () {
  const api = window.ChemVisionAPI;
  if (!api || !api.requireAuth()) return;

  const $ = (id) => document.getElementById(id);

  const ELEMENT = {
    hydrogen:   { label: "Hydrogen",   symbol: "H",  color: 0xf2f6fa, hex: "#e8f0f2", radius: 0.28, vdw: 0.62 },
    carbon:     { label: "Carbon",     symbol: "C",  color: 0x1e252d, hex: "#1e252d", radius: 0.46, vdw: 0.92 },
    oxygen:     { label: "Oxygen",     symbol: "O",  color: 0xd61a1a, hex: "#d61a1a", radius: 0.48, vdw: 0.86 },
    nitrogen:   { label: "Nitrogen",   symbol: "N",  color: 0x2563eb, hex: "#2563eb", radius: 0.46, vdw: 0.88 },
    chlorine:   { label: "Chlorine",   symbol: "Cl", color: 0x16a34a, hex: "#16a34a", radius: 0.50, vdw: 0.98 },
    sodium:     { label: "Sodium",     symbol: "Na", color: 0x7c4dff, hex: "#7c4dff", radius: 0.52, vdw: 1.08 },
    sulfur:     { label: "Sulfur",     symbol: "S",  color: 0xeab308, hex: "#eab308", radius: 0.50, vdw: 1.00 },
    fluorine:   { label: "Fluorine",   symbol: "F",  color: 0x4ade80, hex: "#4ade80", radius: 0.42, vdw: 0.82 },
    bromine:    { label: "Bromine",    symbol: "Br", color: 0x9e2a1c, hex: "#9e2a1c", radius: 0.54, vdw: 1.05 },
    phosphorus: { label: "Phosphorus", symbol: "P",  color: 0xea580c, hex: "#ea580c", radius: 0.50, vdw: 1.00 },
    iodine:     { label: "Iodine",     symbol: "I",  color: 0x7e22ce, hex: "#7e22ce", radius: 0.56, vdw: 1.10 },
  };

  function list(v) { return Array.isArray(v) ? v.filter(Boolean) : []; }

  function formatMw(mw) {
    if (!mw || mw === 0) return "—";
    return parseFloat(mw).toFixed(2) + " g/mol";
  }

  let _currentReaction = null;
  let _explainMode = "beginner";
  let _animState = null;
  let _sceneCleanup = null;
  let _exportSnapshot = null;
  let _showCvBoxes = true;
  let _cvOverlayImage = null;
  let _cvOverlayDetections = [];
  let _activeStyle = "ball_stick"; // ball_stick | space_filling | stick
  let _highlightBonds = true;
  let _labelsVisible = true;
  let activeSourcePreviewUrl = null;

  const BOOKMARKS_KEY = "chemvision_bookmarks";
  function getBookmarks() {
    try {
      const parsed = JSON.parse(localStorage.getItem(BOOKMARKS_KEY) || "[]");
      return Array.isArray(parsed) ? parsed : [];
    } catch (_) {
      return [];
    }
  }
  function reactionBookmarkKey(reaction) {
    if (!reaction) return null;
    return reaction.id != null ? `id:${reaction.id}` : (reaction.reaction_id ? `ex:${reaction.reaction_id}` : null);
  }
  function syncBookmarkButton(reaction) {
    const btn = $("bookmarkBtn");
    if (!btn) return;
    const key = reactionBookmarkKey(reaction);
    const active = Boolean(key && getBookmarks().includes(key));
    btn.classList.toggle("active", active);
    btn.setAttribute("aria-pressed", String(active));
    btn.title = active ? "Saved in bookmarks (click to remove)" : "Bookmark reaction";
  }

  function setLoading(show) {
    const el = $("viewerLoading");
    if (el) el.hidden = !show;
  }

  function setIdentity(user) {
    if (!user) return;
    const name   = document.querySelector(".identity .who b");
    const field  = document.querySelector(".identity .who span");
    const avatar = document.querySelector(".avatar");
    if (name)   name.textContent   = user.full_name;
    if (field)  field.textContent  = user.field_of_study || "Chemistry";
    if (avatar) avatar.textContent = api.initials(user.full_name);
  }

  function atomRows(visualizationData, bondChanges) {
    const counts = {};
    const participating = new Set(
      list(bondChanges && bondChanges.participating_atoms).map((a) => (a.element || "").toUpperCase())
    );
    const groups = visualizationData && visualizationData.molecules;
    [...list(groups && groups.reactants), ...list(groups && groups.products)].forEach((mol) => {
      list(mol.atoms).forEach((atom) => {
        const key = atom.element || "unknown";
        counts[key] = (counts[key] || 0) + 1;
      });
    });
    return Object.entries(counts).map(([element, count]) => {
      const meta = ELEMENT[element] || { label: element, symbol: element, hex: "#8fb3b6" };
      const isReactive = participating.has(meta.symbol.toUpperCase());
      return {
        el: meta.label,
        symbol: meta.symbol,
        count,
        role: isReactive ? "Reactive center" : "Structural atom",
        hex: meta.hex,
      };
    });
  }

  function renderExplanations(explanations) {
    const card = $("explainCard");
    const grid = $("explainGrid");
    const title = $("explainTitle");
    if (!card || !grid) return;

    const current = explanations && (explanations[_explainMode] || explanations.beginner || explanations.detailed);
    if (!current) {
      card.hidden = true;
      return;
    }
    card.hidden = false;
    if (title) title.textContent = current.title || "Educational Reaction Walkthrough";

    const rows = [
      { k: "1. Reactants", v: current.what_are_reactants },
      { k: "2. Products", v: current.what_are_products },
      { k: "3. Reagents", v: current.purpose_of_reagents },
      { k: "4. Catalyst", v: current.purpose_of_catalyst },
      { k: "5. Conditions", v: current.why_conditions_needed },
      { k: "6. Bond Changes", v: current.which_bonds_change },
      { k: "7. Reaction Steps", v: Array.isArray(current.step_by_step) ? current.step_by_step.join(" ") : current.step_by_step },
      { k: "8. Final Result", v: current.final_result },
    ];
    grid.innerHTML = rows
      .map((r) => `<div class="explain-item"><b>${api.escapeHtml(r.k)}</b><span>${api.escapeHtml(r.v || "—")}</span></div>`)
      .join("");
  }

  function reactionToPageData(reaction) {
    const vizData = reaction.visualization_data || { molecules: { reactants: [], products: [] } };
    const meta    = vizData.metadata || {};
    const vizMols = vizData.molecules || {};
    const rMols   = list(vizMols.reactants);
    const pMols   = list(vizMols.products);

    const bondChanges = reaction.bond_changes || vizData.bond_changes || {};
    const predSource  = reaction.prediction_source || meta.prediction_source || (reaction.requires_verification ? "UNSUPPORTED_INPUT" : "CURATED_LIBRARY_MATCH");
    const difficulty  = reaction.difficulty || meta.difficulty || null;
    const condDetail  = meta.conditions_detail || {};
    const mlAux       = reaction.ml_auxiliary || meta.ml_auxiliary || {};
    const explanations = reaction.explanations || meta.explanations || null;

    const compounds = [
      ...rMols.map((m) => ({
        name: m.name || "Unknown",
        formula: m.formula || "—",
        weight: formatMw(m.molecular_weight),
        smiles: m.smiles || "",
        coeff: m.coefficient != null ? m.coefficient : 1,
        role: "Reactant",
      })),
      ...pMols.map((m) => ({
        name: m.name || "Unknown",
        formula: m.formula || "—",
        weight: formatMw(m.molecular_weight),
        smiles: m.smiles || "",
        coeff: m.coefficient != null ? m.coefficient : 1,
        role: "Product",
      })),
    ];

    if (!compounds.length) {
      list(reaction.reactants).forEach((n) => compounds.push({ name: n, formula: n, weight: "—", coeff: 1, role: "Reactant" }));
      list(reaction.products).forEach((n) => compounds.push({ name: n, formula: n, weight: "—", coeff: 1, role: "Product" }));
    }

    const reactantNames = rMols.length
      ? rMols.map((m) => (m.coefficient > 1 ? `${m.coefficient} ${m.name}` : m.name))
      : list(reaction.reactants);
    const productNames = pMols.length
      ? pMols.map((m) => (m.coefficient > 1 ? `${m.coefficient} ${m.name}` : m.name))
      : list(reaction.products);

    const rawCondTags = Array.isArray(reaction.conditions)
      ? reaction.conditions
      : list(condDetail.conditions);
    const tags = [
      ...rawCondTags,
      ...(reaction.catalyst ? [reaction.catalyst] : []),
      ...list(condDetail.solvents),
    ].filter((v, idx, arr) => v && arr.indexOf(v) === idx);

    const mechSteps = list(reaction.mechanism_steps).length
      ? list(reaction.mechanism_steps)
      : list(vizData.mechanism_steps);

    const steps = mechSteps.length
      ? mechSteps.map((s) => ({ title: s.title || s.stage || "Step", text: s.description || "" }))
      : reactantNames.length
      ? [
          { title: "Reactants", text: reactantNames.join(" + ") + " enter the reaction." },
          { title: "Transition", text: reaction.summary || "Reactive bonds begin to reorganize." },
          { title: "Formation", text: "New product bonds form under: " + (rawCondTags.join(", ") || "standard conditions") + "." },
          { title: "Products", text: (productNames.join(" + ") || "Products") + " are formed." },
        ]
      : [
          { title: "Upload saved", text: "The image has been saved for review." },
          { title: "Review needed", text: reaction.summary || "Use the OCR equation editor below to correct and re-analyze." },
        ];

    const mlNote = mlAux.top_reaction
      ? `${mlAux.top_reaction} (${Math.round((mlAux.confidence || 0) * 100)}%, ${mlAux.validation_status || "experimental"})`
      : "Not invoked / experimental";
    const detRegions = mlAux.diagram_regions || {};
    const detNote = detRegions.executed
      ? `${detRegions.structure_count || 0} structure, ${detRegions.text_count || 0} text region(s)`
      : "Not run";

    renderExplanations(explanations);
    render2DStructures(rMols, pMols);
    renderCvOverlay(reaction.image_path, mlAux.diagram_regions || {});

    const ocrBox = $("ocrCorrectionBox");
    const ocrInput = $("ocrEditInput");
    if (ocrBox && ocrInput) {
      if (reaction.id && (reaction.requires_verification || reaction.extracted_text || predSource === "UNSUPPORTED_INPUT" || predSource === "UNSUPPORTED_REACTION")) {
        ocrBox.hidden = false;
        ocrInput.value = reaction.extracted_text || reaction.equation || "";
      } else {
        ocrBox.hidden = true;
      }
    }

    return {
      title: reaction.reaction_name || "Reaction Workspace",
      difficulty,
      equationHTML: api.formatEquation(reaction.equation),
      reactantLine: reactantNames.join(" + ") || "Not identified",
      productLine: productNames.join(" + ") || "Not identified",
      chip: (reaction.reaction_type || "Reaction") + (reaction.requires_verification ? " · NEEDS REVIEW" : ""),
      summary: reaction.summary || "No summary available.",
      mechanism: reaction.mechanism || "No mechanism available until verified.",
      tags,
      stats: [
        { k: "Prediction source", v: predSource, sm: true },
        { k: "Reaction class", v: reaction.reaction_type || "Unknown", sm: true },
        { k: "Catalyst", v: reaction.catalyst || "None listed", sm: true },
        {
          k: "OCR / Model conf.",
          v: reaction.ocr_confidence != null
            ? `OCR ${Math.round(reaction.ocr_confidence * 100)}%`
            : (mlAux.confidence != null ? `ML ${Math.round(mlAux.confidence * 100)}%` : "Curated"),
          sm: true,
        },
      ],
      details: [
        { k: "Prediction source", v: predSource },
        { k: "Difficulty", v: difficulty ? difficulty.toUpperCase() : "—" },
        { k: "Reaction category", v: reaction.reaction_type || "Unknown" },
        { k: "Reagents", v: list(condDetail.reagents).join(", ") || "See reactants" },
        { k: "Catalyst", v: reaction.catalyst || "None listed" },
        { k: "Solvents", v: list(condDetail.solvents).join(", ") || "Not specified" },
        { k: "Temperature", v: reaction.temperature || "Not specified" },
        { k: "Conditions", v: rawCondTags.join(", ") || "Not specified" },
        { k: "ML Auxiliary", v: mlNote },
        { k: "Diagram regions", v: detNote },
        { k: "Extracted text", v: reaction.extracted_text || "Direct selection / SMILES" },
      ],
      compounds,
      atoms: atomRows(vizData, bondChanges),
      bondChanges,
      safety: {
        title: "Handling note",
        text: reaction.safety_notes || "Use standard laboratory safety practices.",
      },
      steps,
    };
  }

  function render2DStructures(rMols, pMols) {
    const card = $("structures2DCard");
    const flow = $("structures2DFlow");
    if (!card || !flow) return;
    const hasSvg = [...rMols, ...pMols].some((m) => m && m.svg_2d);
    if (!hasSvg) {
      card.hidden = true;
      flow.innerHTML = "";
      return;
    }
    const tile = (m, role) => `
      <div class="struct2d-tile">
        <div class="struct2d-svg">${m.svg_2d || "<span>2D unavailable</span>"}</div>
        <b>${api.escapeHtml((m.coefficient > 1 ? m.coefficient + " × " : "") + (m.name || m.formula || "Species"))}</b>
        <small>${api.escapeHtml(role)} · ${api.escapeHtml(m.formula || "")}</small>
      </div>`;
    const rHtml = rMols.map((m) => tile(m, "Reactant")).join(`<span class="struct2d-arrow">+</span>`);
    const pHtml = pMols.map((m) => tile(m, "Product")).join(`<span class="struct2d-arrow">+</span>`);
    flow.innerHTML = `${rHtml}<span class="struct2d-arrow">→</span>${pHtml}`;
    card.hidden = false;
  }

  function drawCvOverlayCanvas() {
    const canvas = $("cvOverlayCanvas");
    if (!canvas || !_cvOverlayImage) return;
    const ctx = canvas.getContext("2d");
    if (!ctx) return;
    const w = _cvOverlayImage.naturalWidth || 1;
    const h = _cvOverlayImage.naturalHeight || 1;
    const maxW = 760;
    const scale = w > maxW ? maxW / w : 1;
    canvas.width = Math.round(w * scale);
    canvas.height = Math.round(h * scale);
    ctx.clearRect(0, 0, canvas.width, canvas.height);
    ctx.drawImage(_cvOverlayImage, 0, 0, canvas.width, canvas.height);

    if (!_showCvBoxes || !_cvOverlayDetections.length) return;
    _cvOverlayDetections.forEach((det) => {
      const box = det.bbox_xyxy;
      if (!Array.isArray(box) || box.length !== 4) return;
      const [x1, y1, x2, y2] = box.map((v) => v * scale);
      const isStruct = det.category === "structure";
      const stroke = isStruct ? "#00a37a" : "#e59400";
      ctx.strokeStyle = stroke;
      ctx.lineWidth = 2.5;
      ctx.strokeRect(x1, y1, Math.max(2, x2 - x1), Math.max(2, y2 - y1));
      const label = `${det.category || "region"} ${Math.round((det.confidence || 0) * 100)}%`;
      ctx.font = "700 12px Inter, Arial, sans-serif";
      const tw = ctx.measureText(label).width + 10;
      const ly = Math.max(18, y1);
      ctx.fillStyle = stroke;
      ctx.fillRect(x1, ly - 18, tw, 18);
      ctx.fillStyle = "#ffffff";
      ctx.fillText(label, x1 + 5, ly - 5);
    });
  }

  function renderCvOverlay(imagePath, diagramRegions) {
    const card = $("cvOverlayCard");
    const summary = $("cvOverlaySummary");
    if (!card) return;
    if (!imagePath) {
      card.hidden = true;
      _cvOverlayImage = null;
      _cvOverlayDetections = [];
      return;
    }
    const dets = list(diagramRegions && diagramRegions.detections);
    _cvOverlayDetections = dets;
    if (summary) {
      summary.textContent = diagramRegions && diagramRegions.executed
        ? `Detected ${diagramRegions.structure_count || 0} structure and ${diagramRegions.text_count || 0} text region(s). Region localization only; does not transcribe SMILES.`
        : "Uploaded source image (Faster R-CNN detector did not report regions above threshold).";
    }
    fetch(new URL(imagePath, api.API_BASE || window.location.origin).href, {
      headers: { Authorization: `Bearer ${api.token()}` },
    })
      .then((res) => {
        if (!res.ok) throw new Error("Image unavailable");
        return res.blob();
      })
      .then((blob) => {
        const url = URL.createObjectURL(blob);
        const img = new Image();
        img.onload = () => {
          _cvOverlayImage = img;
          card.hidden = false;
          drawCvOverlayCanvas();
          URL.revokeObjectURL(url);
        };
        img.onerror = () => {
          card.hidden = true;
          URL.revokeObjectURL(url);
        };
        img.src = url;
      })
      .catch(() => {
        card.hidden = true;
      });
  }

  function updateLegend(molecules) {
    const legend = $("atomLegend");
    if (!legend) return;
    const seen = new Map();
    molecules.forEach((mol) => {
      list(mol.atoms).forEach((atom) => {
        const el = atom.element || "unknown";
        if (!seen.has(el)) {
          const meta = ELEMENT[el] || { label: el, hex: "#8fb3b6" };
          seen.set(el, meta);
        }
      });
    });
    if (!seen.size) return;
    legend.innerHTML = Array.from(seen.values())
      .map((m) => `<span><i style="background:${m.hex};border:1px solid color-mix(in srgb,var(--ink) 32%,transparent)"></i>${api.escapeHtml(m.label)}</span>`)
      .join("");
  }

  async function loadReaction() {
    setLoading(true);
    try {
      const user = await api.profile();
      setIdentity(user);

      const params = new URLSearchParams(window.location.search);
      const exampleId = params.get("example");
      let id = params.get("id");

      let reaction;
      if (exampleId) {
        reaction = await api.reactionExample(exampleId);
      } else {
        if (!id) {
          const reactions = await api.reactions();
          id = reactions[0] && reactions[0].id;
        }
        if (!id) {
          // Load first curated easy example if the user hasn't uploaded anything yet
          const ex = await api.reactionExamples("easy");
          if (ex.examples && ex.examples.length) {
            reaction = await api.reactionExample(ex.examples[0].reaction_id);
          } else {
            throw new Error("Select a reaction from the dashboard to visualize.");
          }
        } else {
          reaction = await api.reaction(id);
        }
      }

      _currentReaction = reaction;
      syncBookmarkButton(reaction);
      window.renderReaction(reactionToPageData(reaction));

      const liveTag = $("liveTag");
      if (liveTag) {
        liveTag.className = "live on";
        const src = reaction.prediction_source || (reaction.visualization_data && reaction.visualization_data.metadata && reaction.visualization_data.metadata.prediction_source) || "HYBRID";
        liveTag.innerHTML = `<i></i>${reaction.requires_verification ? "Needs review" : src}`;
      }

      renderMoleculeScene(reaction.visualization_data, reaction.image_path, reaction.bond_changes || (reaction.visualization_data && reaction.visualization_data.bond_changes));
    } catch (error) {
      setLoading(false);
      const summary = $("infoSummary");
      if (summary) summary.textContent = error.message;
      const eqnTop = $("rxnEqnTop");
      if (eqnTop) eqnTop.textContent = error.message;
      showViewerEmpty(null, "Could not load reaction", error.message);
    }
  }

  function showViewerEmpty(imagePath, title, message) {
    setLoading(false);
    const canvas = $("mol");
    const panel = $("viewerEmpty");
    const image = $("sourcePreview");
    const modePill = $("modePill");
    if (canvas) canvas.style.display = "none";
    if (panel) panel.hidden = false;
    if (modePill) modePill.textContent = "SOURCE IMAGE";
    if ($("viewerEmptyTitle")) $("viewerEmptyTitle").textContent = title;
    if ($("viewerEmptyText")) $("viewerEmptyText").textContent = message;
    if (!image) return;
    if (imagePath) {
      image.hidden = false;
      image.alt = "Uploaded reaction image for review";
      fetch(new URL(imagePath, api.API_BASE || window.location.origin).href, {
        headers: { Authorization: `Bearer ${api.token()}` },
      })
        .then((response) => {
          if (!response.ok) throw new Error("Image unavailable");
          return response.blob();
        })
        .then((blob) => {
          if (!image.isConnected) return;
          if (activeSourcePreviewUrl) URL.revokeObjectURL(activeSourcePreviewUrl);
          activeSourcePreviewUrl = URL.createObjectURL(blob);
          image.src = activeSourcePreviewUrl;
        })
        .catch(() => {
          image.hidden = true;
          image.removeAttribute("src");
        });
    } else {
      image.removeAttribute("src");
      image.hidden = true;
    }
  }

  function renderMoleculeScene(visualizationData, imagePath, bondChanges) {
    setLoading(false);
    if (typeof _sceneCleanup === "function") {
      _sceneCleanup();
      _sceneCleanup = null;
    }
    const oldCanvas = $("mol");
    if (!oldCanvas) return;
    if (!window.THREE) {
      showViewerEmpty(imagePath, "3D renderer could not load", "Three.js library failed to load. Check network access and reload.");
      return;
    }

    const data = visualizationData || { molecules: { reactants: [], products: [] } };
    const reactants = list(data.molecules && data.molecules.reactants);
    const products = list(data.molecules && data.molecules.products);
    const allMolecules = [...reactants, ...products];

    // IMPORTANT: Ionic species (e.g. NaCl, Br-) have 0 covalent bonds; allow any molecule with >=1 atom.
    const hasIncompleteModel = data.engine === "unavailable";
    const hasCompleteModel = allMolecules.length > 0 && allMolecules.every((mol) => list(mol.atoms).length > 0);

    if (hasIncompleteModel || !hasCompleteModel) {
      showViewerEmpty(
        imagePath,
        "No verified 3D structure is available",
        "ChemVision draws 3D structures only when RDKit generates coordinates for every reactant and product. Review or edit the equation below."
      );
      return;
    }

    updateLegend(allMolecules);

    const canvas = oldCanvas.cloneNode(false);
    oldCanvas.replaceWith(canvas);
    canvas.style.display = "block";
    const emptyPanel = $("viewerEmpty");
    if (emptyPanel) emptyPanel.hidden = true;
    if ($("atomInspector")) $("atomInspector").hidden = true;

    const THREE = window.THREE;
    const studio = window.ChemVisionThreeStudio;
    const scene = new THREE.Scene();
    const camera = new THREE.PerspectiveCamera(35, 1, 0.1, 300);

    let renderer;
    try {
      renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true });
    } catch (_error) {
      showViewerEmpty(imagePath, "3D graphics are unavailable", "WebGL could not be initialized in this browser.");
      return;
    }
    if (studio) studio.applyStudioRenderer(THREE, renderer);
    else renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));

    const envBundle = studio ? studio.createStudioEnvMap(THREE, renderer) : { envMap: null, dispose() {} };
    if (envBundle.envMap) scene.environment = envBundle.envMap;
    if (studio) studio.addStudioLights(THREE, scene);
    else {
      scene.add(new THREE.AmbientLight(0xffffff, 0.60));
      const key = new THREE.DirectionalLight(0xffffff, 0.95);
      key.position.set(-4, 6, 8);
      scene.add(key);
      const rim = new THREE.DirectionalLight(0x5ff0c4, 0.45);
      rim.position.set(6, -3, -6);
      scene.add(rim);
    }

    const root = new THREE.Group();
    scene.add(root);

    const participatingElements = new Set(
      list(bondChanges && bondChanges.participating_atoms).map((a) => (a.element || "").toUpperCase())
    );
    const brokenBondsSet = new Set(
      list(bondChanges && bondChanges.broken_bonds).map((b) => [b.from_element, b.to_element].sort().join("-").toUpperCase())
    );
    const formedBondsSet = new Set(
      list(bondChanges && bondChanges.formed_bonds).map((b) => [b.from_element, b.to_element].sort().join("-").toUpperCase())
    );
    const changedOrderSet = new Set(
      list(bondChanges && bondChanges.changed_bond_orders).map((b) => [b.from_element, b.to_element].sort().join("-").toUpperCase())
    );

    const interactiveAtoms = [];
    const labelSprites = [];
    const atomMeshes = [];
    const bondRecords = [];

    // Selection halo ring
    const haloGeo = new THREE.RingGeometry(0.55, 0.72, 32);
    const haloMat = new THREE.MeshBasicMaterial({ color: 0x0de8ac, side: THREE.DoubleSide, transparent: true, opacity: 0.9 });
    const selectionHalo = new THREE.Mesh(haloGeo, haloMat);
    selectionHalo.visible = false;
    scene.add(selectionHalo);
    let selectedAtomMesh = null;

    function buildMolecule(molData, role) {
      const group = new THREE.Group();
      const atoms = list(molData.atoms);
      const byId = new Map();
      const elemById = new Map();
      const radiiById = new Map();
      const sphereGeo = new THREE.SphereGeometry(1, 64, 48);

      atoms.forEach((atom) => {
        const meta = ELEMENT[atom.element] || {
          label: atom.element || "Atom",
          symbol: atom.symbol || atom.element || "?",
          color: 0x8fb3b6,
          radius: 0.42,
          vdw: 0.85,
        };
        const isReactive = participatingElements.has((meta.symbol || "").toUpperCase());
        // Keep every element's true CPK color pure and unmistakable (no teal washout on C/O/H)
        const mat = studio
          ? studio.createAtomMaterial(THREE, meta.color, envBundle.envMap, {
              transparent: true,
              opacity: 1,
            })
          : new THREE.MeshPhongMaterial({
              color: meta.color,
              specular: 0xffffff,
              shininess: 120,
              transparent: true,
              opacity: 1,
            });
        const mesh = new THREE.Mesh(sphereGeo, mat);
        mesh.scale.setScalar(meta.radius);
        mesh.position.fromArray(atom.position || [0, 0, 0]);
        mesh.userData = {
          atom,
          meta,
          role,
          moleculeName: molData.name || molData.formula || "Molecule",
          moleculeFormula: molData.formula || "",
          isReactive,
          baseRadius: meta.radius,
          vdwRadius: meta.vdw || meta.radius * 2.0,
        };
        atomMeshes.push(mesh);
        interactiveAtoms.push(mesh);
        byId.set(atom.id, mesh.position.clone());
        elemById.set(atom.id, meta.symbol);
        radiiById.set(atom.id, meta.radius);
        group.add(mesh);

        // High-DPI crisp atom label sprite positioned cleanly above atom sphere
        const chargeTxt = atom.formal_charge > 0 ? "+" : atom.formal_charge < 0 ? "−" : "";
        const label = studio
          ? studio.createCrispLabelSprite(THREE, renderer, (meta.symbol || "?") + chargeTxt)
          : null;
        if (label) {
          label.position.copy(mesh.position).add(new THREE.Vector3(0, meta.radius + 0.24, 0));
          label.visible = _labelsVisible;
          group.add(label);
          labelSprites.push(label);
        }
      });

      const bondGeo = new THREE.CylinderGeometry(1, 1, 1, 28, 1, true);
      const up = new THREE.Vector3(0, 1, 0);
      const viewZ = new THREE.Vector3(0, 0, 1);
      list(molData.bonds).forEach((bond) => {
        const a = byId.get(bond.from);
        const b = byId.get(bond.to);
        if (!a || !b) return;
        const dir = new THREE.Vector3().subVectors(b, a);
        if (dir.length() < 0.001) return;
        dir.normalize();
        const start = a.clone().addScaledVector(dir, (radiiById.get(bond.from) || 0.4) * 0.65);
        const end = b.clone().addScaledVector(dir, -(radiiById.get(bond.to) || 0.4) * 0.65);
        const bondVector = new THREE.Vector3().subVectors(end, start);
        const bondLength = bondVector.length();
        if (bondLength < 0.05) return;

        // Split double/triple bonds in the camera-facing plane so O=C=O, O=O, C=C, N≡N are unmistakably parallel
        let perpendicular = new THREE.Vector3().crossVectors(dir, viewZ);
        if (perpendicular.lengthSq() < 0.02) perpendicular.crossVectors(dir, up);
        if (perpendicular.lengthSq() < 0.001) perpendicular.set(1, 0, 0);
        perpendicular.normalize();

        const eA = (elemById.get(bond.from) || "").toUpperCase();
        const eB = (elemById.get(bond.to) || "").toUpperCase();
        const pairKey = [eA, eB].sort().join("-");
        let changeType = "normal";
        if (changedOrderSet.has(pairKey)) changeType = "changed";
        else if (role === "Reactant" && brokenBondsSet.has(pairKey)) changeType = "broken";
        else if (role === "Product" && formedBondsSet.has(pairKey)) changeType = "formed";

        const order = Number(bond.order) || 1;
        const count = order >= 2.5 ? 3 : order >= 1.5 ? 2 : 1;
        const spacing = count === 3 ? 0.145 : 0.175;
        const offsets = count === 1 ? [0] : count === 2 ? [-spacing / 2, spacing / 2] : [-spacing, 0, spacing];

        offsets.forEach((offset) => {
          const mat = studio
            ? studio.createBondMaterial(THREE, envBundle.envMap, {
                color: 0x9aaab6,
                transparent: true,
                opacity: 1,
              })
            : new THREE.MeshPhongMaterial({
                color: 0x9aaab6,
                specular: 0xffffff,
                shininess: 100,
                emissive: 0x000000,
                emissiveIntensity: 0,
                transparent: true,
                opacity: 1,
              });
          const cyl = new THREE.Mesh(bondGeo, mat);
          const radius = count === 1 ? 0.072 : count === 2 ? 0.048 : 0.038;
          cyl.scale.set(radius, bondLength, radius);
          cyl.position.copy(start).add(end).multiplyScalar(0.5).addScaledVector(perpendicular, offset);
          cyl.quaternion.setFromUnitVectors(up, bondVector.clone().normalize());
          group.add(cyl);
          bondRecords.push({ mesh: cyl, mat, role, changeType });
        });
      });

      // Render subtle electrostatic dashed line for ionic pairs (e.g. Na+ ... Cl-)
      list(molData.ionic_interactions).forEach((pair) => {
        const a = byId.get(pair.from);
        const b = byId.get(pair.to);
        if (!a || !b) return;
        const lineGeo = new THREE.BufferGeometry().setFromPoints([a, b]);
        const lineMat = new THREE.LineDashedMaterial({
          color: 0x0de8ac,
          dashSize: 0.18,
          gapSize: 0.14,
          transparent: true,
          opacity: 0.75,
        });
        const line = new THREE.Line(lineGeo, lineMat);
        line.computeLineDistances();
        group.add(line);
      });

      // Center molecule locally around (0,0,0) and add crisp molecule name/formula badge below
      const localBox = new THREE.Box3().setFromObject(group);
      const localCenter = localBox.getCenter(new THREE.Vector3());
      group.children.forEach((child) => { child.position.sub(localCenter); });
      const centeredBox = new THREE.Box3().setFromObject(group);
      const centeredSize = centeredBox.getSize(new THREE.Vector3());

      if (studio) {
        const badgeText = molData.formula
          ? (molData.name && molData.name.length <= 16 ? `${molData.name} (${molData.formula})` : molData.formula)
          : (molData.name || "");
        if (badgeText) {
          const cap = studio.createCrispLabelSprite(THREE, renderer, badgeText, {
            caption: true,
            borderColor: role === "Reactant" ? "rgba(96, 165, 250, 0.58)" : "rgba(0, 196, 143, 0.62)",
          });
          if (cap) {
            cap.position.set(0, centeredBox.min.y - 0.52, 0);
            cap.visible = _labelsVisible;
            group.add(cap);
            labelSprites.push(cap);
          }
        }
      }

      group.userData.molWidth = Math.max(1.8, centeredSize.x);
      group.userData.molHeight = Math.max(1.6, centeredSize.y + 0.75);
      return group;
    }

    // Build molecules respecting stoichiometric multiplicity (capped at 3 copies for clarity)
    const reactantGroups = [];
    const productGroups = [];

    function expandStoichiometry(molList, role) {
      const built = [];
      molList.forEach((mol) => {
        const copies = Math.min(3, Math.max(1, Number(mol.coefficient) || 1));
        for (let c = 0; c < copies; c++) {
          const g = buildMolecule(mol, role);
          root.add(g);
          built.push(g);
        }
      });
      return built;
    }

    reactantGroups.push(...expandStoichiometry(reactants, "Reactant"));
    productGroups.push(...expandStoichiometry(products, "Product"));

    function layoutRow(groups, yCenter, gapX) {
      if (!groups.length) return { width: 0, height: 0 };
      const widths = groups.map((g) => g.userData.molWidth || 2.2);
      const totalW = widths.reduce((acc, w) => acc + w, 0) + gapX * Math.max(0, groups.length - 1);
      let cursor = -totalW / 2;
      let maxH = 0;
      groups.forEach((g, idx) => {
        const w = widths[idx];
        g.position.set(cursor + w / 2, yCenter, 0);
        cursor += w + gapX;
        maxH = Math.max(maxH, g.userData.molHeight || 2.0);
      });
      return { width: totalW, height: maxH };
    }

    function layoutColumn(groups, xCenter, gapY) {
      if (!groups.length) return { width: 0, height: 0 };
      const heights = groups.map((g) => g.userData.molHeight || 2.0);
      const totalH = heights.reduce((acc, h) => acc + h, 0) + gapY * Math.max(0, groups.length - 1);
      let cursor = totalH / 2;
      let maxW = 0;
      groups.forEach((g, idx) => {
        const h = heights[idx];
        g.position.set(xCenter, cursor - h / 2, 0);
        cursor -= h + gapY;
        maxW = Math.max(maxW, g.userData.molWidth || 2.2);
      });
      return { width: maxW, height: totalH };
    }

    function layoutDualSides(gapBetweenSides) {
      const rCol = layoutColumn(reactantGroups, 0, 0.95);
      const pCol = layoutColumn(productGroups, 0, 0.95);
      const halfSpan = (rCol.width + pCol.width) * 0.25 + gapBetweenSides * 0.5;
      const rX = -(rCol.width * 0.5 + gapBetweenSides * 0.5);
      const pX = +(pCol.width * 0.5 + gapBetweenSides * 0.5);
      const shiftX = -(rX + pX) * 0.5;
      reactantGroups.forEach((g) => { g.position.x = rX + shiftX; });
      productGroups.forEach((g) => { g.position.x = pX + shiftX; });
      return Math.max(2.6, halfSpan);
    }

    let fitDistance = 12;
    let minZoom = 4.5;
    let maxZoom = 48;
    let baseCamY = 0.55; // Slight upward camera offset shifts molecules cleanly below the top reaction-map banner

    function computeFitForVisible(immediate) {
      const box = new THREE.Box3();
      const visibleGroups = [...reactantGroups, ...productGroups].filter((g) => g.visible);
      if (!visibleGroups.length) return;
      visibleGroups.forEach((g) => box.expandByObject(g));
      if (box.isEmpty()) return;

      const size = box.getSize(new THREE.Vector3());
      const center = box.getCenter(new THREE.Vector3());
      const aspect = Math.max(0.7, (canvas.clientWidth || 720) / Math.max(1, canvas.clientHeight || 560));
      const vFovRad = THREE.MathUtils.degToRad(camera.fov);
      const hFovRad = 2 * Math.atan(Math.tan(vFovRad / 2) * aspect);

      // Account for top reaction-map banner (~110px) + bottom legend (~56px) so all molecules & captions stay 100% clear
      const paddedHeight = Math.max(2.6, size.y) * 1.88;
      const paddedWidth = Math.max(2.8, size.x) * 1.36;
      const distV = (paddedHeight / 2) / Math.tan(vFovRad / 2);
      const distH = (paddedWidth / 2) / Math.tan(hFovRad / 2);
      fitDistance = Math.max(7.6, Math.max(distV, distH) + size.z * 0.45);
      minZoom = Math.max(4.0, fitDistance * 0.42);
      maxZoom = Math.max(46, fitDistance * 2.5);
      baseCamY = center.y + fitDistance * 0.022;
      camera.far = maxZoom * 5;
      camera.updateProjectionMatrix();
      zoom = fitDistance;
      if (immediate) {
        camera.position.set(center.x, baseCamY, fitDistance);
      }
    }

    const SIDE_OFFSET = layoutDualSides(2.6);
    root.position.set(0, 0, 0);

    function applyMolecularStyle(styleMode) {
      _activeStyle = styleMode;
      const pill = $("modePill");
      const btn = $("btnStyle");
      if (styleMode === "space_filling") {
        if (pill) pill.textContent = "SPACE-FILLING";
        if (btn) btn.textContent = "Space-Filling";
        atomMeshes.forEach((m) => m.scale.setScalar(m.userData.vdwRadius));
        bondRecords.forEach((b) => { b.mesh.visible = false; });
      } else if (styleMode === "stick") {
        if (pill) pill.textContent = "STICK MODEL";
        if (btn) btn.textContent = "Stick";
        atomMeshes.forEach((m) => m.scale.setScalar(0.14));
        bondRecords.forEach((b) => { b.mesh.visible = true; });
      } else {
        if (pill) pill.textContent = "BALL & STICK";
        if (btn) btn.textContent = "Ball & Stick";
        atomMeshes.forEach((m) => m.scale.setScalar(m.userData.baseRadius));
        bondRecords.forEach((b) => { b.mesh.visible = true; });
      }
    }

    function updateBondHighlights(stageIdx) {
      bondRecords.forEach((b) => {
        if (!_highlightBonds || b.changeType === "normal") {
          b.mat.color.setHex(0x9aaab6);
          b.mat.emissive.setHex(0x000000);
          b.mat.emissiveIntensity = 0;
          return;
        }
        const activeTransition = stageIdx === 1 || stageIdx === 2 || initialFullReaction;
        if (!activeTransition) {
          b.mat.color.setHex(0x9aaab6);
          b.mat.emissive.setHex(0x000000);
          b.mat.emissiveIntensity = 0;
          return;
        }
        if (b.changeType === "broken") {
          b.mat.color.setHex(0xff5e5b);
          b.mat.emissive.setHex(0xff3b30);
          b.mat.emissiveIntensity = 0.46;
        } else if (b.changeType === "formed") {
          b.mat.color.setHex(0x00e09e);
          b.mat.emissive.setHex(0x00c48f);
          b.mat.emissiveIntensity = 0.46;
        } else if (b.changeType === "changed") {
          b.mat.color.setHex(0xf5a623);
          b.mat.emissive.setHex(0xe69100);
          b.mat.emissiveIntensity = 0.42;
        }
      });
    }

    // Camera interaction: left-drag rotate, right-drag / shift-drag pan, click raycast atom
    let tx = 0.10, ty = 0.22, cx = tx, cy = ty;
    let panX = 0, panY = 0, cPanX = 0, cPanY = 0;
    let dragging = false, panning = false, movedPx = 0, lx = 0, ly = 0;
    let zoom = fitDistance;
    computeFitForVisible(true);
    const raycaster = new THREE.Raycaster();
    const pointerNdc = new THREE.Vector2();

    canvas.addEventListener("contextmenu", (e) => e.preventDefault());
    canvas.addEventListener("pointerdown", (e) => {
      dragging = true;
      panning = e.button === 2 || e.shiftKey;
      movedPx = 0;
      lx = e.clientX;
      ly = e.clientY;
      canvas.setPointerCapture(e.pointerId);
    });
    canvas.addEventListener("pointermove", (e) => {
      if (!dragging) return;
      const dx = e.clientX - lx;
      const dy = e.clientY - ly;
      movedPx += Math.hypot(dx, dy);
      if (panning) {
        panX += dx * 0.012;
        panY -= dy * 0.012;
      } else {
        ty += dx * 0.006;
        tx = Math.max(-1.3, Math.min(1.3, tx + dy * 0.005));
      }
      lx = e.clientX;
      ly = e.clientY;
    });
    canvas.addEventListener("pointerup", (e) => {
      if (dragging && movedPx < 5) {
        const rect = canvas.getBoundingClientRect();
        pointerNdc.x = ((e.clientX - rect.left) / rect.width) * 2 - 1;
        pointerNdc.y = -((e.clientY - rect.top) / rect.height) * 2 + 1;
        raycaster.setFromCamera(pointerNdc, camera);
        const hits = raycaster.intersectObjects(interactiveAtoms, false);
        const visibleHit = hits.find((h) => {
          let obj = h.object;
          while (obj) {
            if (!obj.visible) return false;
            obj = obj.parent;
          }
          return true;
        });
        const inspector = $("atomInspector");
        if (visibleHit && inspector) {
          const ud = visibleHit.object.userData;
          selectedAtomMesh = visibleHit.object;
          selectionHalo.visible = true;
          const pos = ud.atom.position || [0, 0, 0];
          const chg = ud.atom.formal_charge ? ` (charge ${ud.atom.formal_charge > 0 ? "+" : ""}${ud.atom.formal_charge})` : "";
          $("atomInspectorTitle").textContent = `${ud.meta.label} (${ud.meta.symbol}${chg}) · ${ud.atom.id}`;
          $("atomInspectorDetail").textContent =
            `${ud.role}: ${ud.moleculeName} (${ud.moleculeFormula}) · ` +
            `${ud.isReactive ? "Participating reactive center" : "Structural atom"} · ` +
            `[${pos.join(", ")}] Å`;
          inspector.hidden = false;
        } else if (inspector) {
          selectedAtomMesh = null;
          selectionHalo.visible = false;
          inspector.hidden = true;
        }
      }
      dragging = false;
      panning = false;
    });
    ["pointercancel", "pointerleave"].forEach((n) => canvas.addEventListener(n, () => { dragging = false; panning = false; }));
    canvas.addEventListener("wheel", (e) => {
      e.preventDefault();
      zoom = Math.max(minZoom, Math.min(maxZoom, zoom + e.deltaY * 0.015));
    }, { passive: false });

    // Toolbar controls
    const btnReset = $("btnReset");
    const btnFit = $("btnFit");
    const btnFull = $("btnFull");
    const stageWrap = $("stageWrap");

    if (btnReset) btnReset.onclick = () => { tx = 0.10; ty = 0.22; panX = 0; panY = 0; computeFitForVisible(false); };
    if (btnFit) btnFit.onclick = () => { panX = 0; panY = 0; computeFitForVisible(false); };
    const btnLabels = $("btnLabels");
    if (btnLabels) {
      btnLabels.onclick = () => {
        _labelsVisible = !_labelsVisible;
        btnLabels.setAttribute("aria-pressed", String(_labelsVisible));
        btnLabels.textContent = _labelsVisible ? "Labels on" : "Labels off";
        labelSprites.forEach((sprite) => { sprite.visible = _labelsVisible; });
      };
    }
    const btnStyle = $("btnStyle");
    if (btnStyle) {
      const styles = ["ball_stick", "space_filling", "stick"];
      btnStyle.onclick = () => {
        const next = styles[(styles.indexOf(_activeStyle) + 1) % styles.length];
        applyMolecularStyle(next);
      };
    }
    const btnHighlight = $("btnHighlight");
    if (btnHighlight) {
      btnHighlight.onclick = () => {
        _highlightBonds = !_highlightBonds;
        btnHighlight.setAttribute("aria-pressed", String(_highlightBonds));
        btnHighlight.textContent = _highlightBonds ? "Bonds on" : "Bonds off";
        updateBondHighlights(animStage);
      };
    }
    if (btnFull && stageWrap) {
      btnFull.onclick = () =>
        !document.fullscreenElement
          ? stageWrap.requestFullscreen?.()
          : document.exitFullscreen?.();
    }

    // 4-stage animation aligned with Reactants -> Transition -> Formation -> Products
    let animPlaying = false;
    let animProgress = 0;
    let animStage = 0;
    let initialFullReaction = true;
    const STAGE_LABELS = ["Step 1: Reactants", "Step 2: Transition & Bond Change", "Step 3: Product Formation", "Step 4: Final Products"];

    function updateStagePill(text) {
      const el = $("stageStepPill");
      if (el) el.textContent = text;
    }

    function applyAnimStage(stage, progress) {
      const ease = (t) => (t < 0.5 ? 2 * t * t : -1 + (4 - 2 * t) * t);
      const p = Math.min(1, Math.max(0, ease(progress)));

      if (stage === 0) {
        // Side-by-side clean horizontal row for Reactants
        layoutRow(reactantGroups, 0, 1.35);
        reactantGroups.forEach((g) => { g.visible = true; });
        productGroups.forEach((g) => { g.visible = false; });
        updateStagePill(STAGE_LABELS[0]);
      } else if (stage === 1) {
        layoutDualSides(THREE.MathUtils.lerp(2.4, 1.2, p));
        reactantGroups.forEach((g) => { g.visible = true; });
        productGroups.forEach((g) => { g.visible = p > 0.35; });
        updateStagePill(STAGE_LABELS[1]);
      } else if (stage === 2) {
        layoutDualSides(THREE.MathUtils.lerp(1.2, 2.2, p));
        reactantGroups.forEach((g) => { g.visible = p < 0.55; });
        productGroups.forEach((g) => { g.visible = true; });
        if (p >= 0.55) layoutRow(productGroups, 0, 1.35);
        updateStagePill(STAGE_LABELS[2]);
      } else {
        // Side-by-side clean horizontal row for Final Products — centered and crystal-clear
        reactantGroups.forEach((g) => { g.visible = false; });
        layoutRow(productGroups, 0, 1.35);
        productGroups.forEach((g) => { g.visible = true; });
        updateStagePill(STAGE_LABELS[3]);
      }
      updateBondHighlights(stage);
      computeFitForVisible(false);
    }

    window.__setReactionStage = (stepIdx, totalSteps) => {
      animPlaying = false;
      initialFullReaction = false;
      const playIcon = $("playIcon");
      if (playIcon) playIcon.innerHTML = '<path d="M8 5v14l11-7z"/>';
      const mapped = totalSteps > 1 ? Math.round((stepIdx / (totalSteps - 1)) * 3) : 0;
      animStage = Math.max(0, Math.min(3, mapped));
      animProgress = 0.5;
      applyAnimStage(animStage, animProgress);
    };

    _animState = {
      play() {
        if (animPlaying) return;
        animPlaying = true;
        if (initialFullReaction) {
          initialFullReaction = false;
          animStage = 0;
          animProgress = 0;
          applyAnimStage(0, 0);
        }
        if (animStage >= 3 && animProgress >= 1) {
          animStage = 0;
          animProgress = 0;
          applyAnimStage(0, 0);
        }
      },
      pause() { animPlaying = false; },
      replay() {
        animPlaying = false;
        animStage = 0;
        animProgress = 0;
        initialFullReaction = false;
        applyAnimStage(0, 0);
        if (typeof window.__goToStep === "function") window.__goToStep(0, false);
      },
      isPlaying() { return animPlaying; },
    };

    updateBondHighlights(1);
    applyMolecularStyle(_activeStyle);
    updateStagePill("Reactants + Products");

    function resize() {
      const w = canvas.clientWidth;
      const h = canvas.clientHeight;
      if (!w || !h) return;
      renderer.setSize(w, h, false);
      camera.aspect = w / h;
      camera.updateProjectionMatrix();
      computeFitForVisible(false);
    }
    const onFullscreen = () => window.setTimeout(resize, 50);
    window.addEventListener("resize", resize);
    document.addEventListener("fullscreenchange", onFullscreen);
    resize();

    const BASE_ANIM_SPEED = 0.0055;
    let rafId = 0;
    let disposed = false;
    let pulseClock = 0;
    function loop() {
      if (disposed) return;
      rafId = requestAnimationFrame(loop);
      pulseClock += 0.055;

      if (animPlaying) {
        animProgress += BASE_ANIM_SPEED * (window.__animSpeed || 1);
        if (animProgress >= 1) {
          animProgress = 1;
          applyAnimStage(animStage, 1);
          if (typeof window.__goToStep === "function" && window.__stepCount > 1) {
            const uiStep = Math.round((animStage / 3) * (window.__stepCount - 1));
            window.__goToStep(uiStep, false);
          }
          animStage++;
          if (animStage > 3) {
            animStage = 3;
            animProgress = 1;
            animPlaying = false;
            const icon = $("playIcon");
            if (icon) icon.innerHTML = '<path d="M8 5v14l11-7z"/>';
          } else {
            animProgress = 0;
          }
        } else {
          applyAnimStage(animStage, animProgress);
        }
      }

      cx += (tx - cx) * 0.08;
      cy += (ty - cy) * 0.08;
      cPanX += (panX - cPanX) * 0.1;
      cPanY += (panY - cPanY) * 0.1;
      camera.position.x = -cPanX;
      camera.position.y += (baseCamY - cPanY - camera.position.y) * 0.12;
      camera.position.z += (zoom - camera.position.z) * 0.12;
      root.rotation.set(cx, cy, 0);

      if (selectedAtomMesh && selectionHalo.visible) {
        const wp = new THREE.Vector3();
        selectedAtomMesh.getWorldPosition(wp);
        selectionHalo.position.copy(wp);
        selectionHalo.lookAt(camera.position);
      }

      if (_highlightBonds && (animStage === 1 || animStage === 2 || initialFullReaction)) {
        const pulse = 0.42 + Math.sin(pulseClock) * 0.16;
        bondRecords.forEach((b) => {
          if (b.changeType !== "normal") b.mat.emissiveIntensity = pulse;
        });
      }

      renderer.render(scene, camera);
    }
    loop();

    _exportSnapshot = () => {
      const slug = (_currentReaction && (_currentReaction.reaction_id || _currentReaction.reaction_name) || "reaction")
        .toLowerCase()
        .replace(/[^a-z0-9]+/g, "_");
      if (studio) studio.exportCanvasPng(renderer, scene, camera, `chemvision_${slug}.png`);
    };

    _sceneCleanup = () => {
      disposed = true;
      _exportSnapshot = null;
      cancelAnimationFrame(rafId);
      window.removeEventListener("resize", resize);
      document.removeEventListener("fullscreenchange", onFullscreen);
      if (envBundle && typeof envBundle.dispose === "function") envBundle.dispose();
      scene.traverse((obj) => {
        if (obj.geometry) obj.geometry.dispose();
        if (obj.material) {
          const mats = Array.isArray(obj.material) ? obj.material : [obj.material];
          mats.forEach((m) => {
            if (m.map) m.map.dispose();
            m.dispose();
          });
        }
      });
      renderer.dispose();
    };
  }

  // Transport buttons
  const btnPlay = $("btnPlay");
  const btnBack = $("btnBack");
  const btnPrev = $("btnPrevStep");
  const btnNext = $("btnNextStep");
  const playIcon = $("playIcon");

  if (btnPlay) {
    btnPlay.addEventListener("click", () => {
      if (!_animState) return;
      if (_animState.isPlaying()) {
        _animState.pause();
        if (playIcon) playIcon.innerHTML = '<path d="M8 5v14l11-7z"/>';
      } else {
        _animState.play();
        if (playIcon) playIcon.innerHTML = '<path d="M7 5h4v14H7zM13 5h4v14h-4z"/>';
      }
    });
  }

  if (btnBack) {
    btnBack.addEventListener("click", () => {
      if (_animState) _animState.replay();
      if (playIcon) playIcon.innerHTML = '<path d="M8 5v14l11-7z"/>';
    });
  }

  if (btnPrev) {
    btnPrev.addEventListener("click", () => {
      if (typeof window.__goToStep === "function" && typeof window.__getStep === "function") {
        window.__goToStep(window.__getStep() - 1, true);
      }
    });
  }

  if (btnNext) {
    btnNext.addEventListener("click", () => {
      if (typeof window.__goToStep === "function" && typeof window.__getStep === "function") {
        window.__goToStep(window.__getStep() + 1, true);
      }
    });
  }

  // Beginner / Detailed explanation toggle
  const btnBeg = $("explainBeginner");
  const btnDet = $("explainDetailed");
  if (btnBeg && btnDet) {
    btnBeg.addEventListener("click", () => {
      _explainMode = "beginner";
      btnBeg.classList.add("active");
      btnDet.classList.remove("active");
      const ex = _currentReaction && (_currentReaction.explanations || (_currentReaction.visualization_data && _currentReaction.visualization_data.metadata && _currentReaction.visualization_data.metadata.explanations));
      renderExplanations(ex);
    });
    btnDet.addEventListener("click", () => {
      _explainMode = "detailed";
      btnDet.classList.add("active");
      btnBeg.classList.remove("active");
      const ex = _currentReaction && (_currentReaction.explanations || (_currentReaction.visualization_data && _currentReaction.visualization_data.metadata && _currentReaction.visualization_data.metadata.explanations));
      renderExplanations(ex);
    });
  }

  const btnSnapshot = $("btnSnapshot");
  if (btnSnapshot) {
    btnSnapshot.addEventListener("click", () => {
      if (typeof _exportSnapshot === "function") _exportSnapshot();
    });
  }

  const btnExportReport = $("btnExportReport");
  if (btnExportReport) {
    btnExportReport.addEventListener("click", () => {
      if (!_currentReaction) return;
      const payload = {
        reaction_id: _currentReaction.reaction_id || null,
        reaction_name: _currentReaction.reaction_name,
        difficulty: _currentReaction.difficulty,
        prediction_source: _currentReaction.prediction_source,
        equation: _currentReaction.equation,
        reaction_type: _currentReaction.reaction_type,
        reactants: _currentReaction.reactants,
        products: _currentReaction.products,
        conditions: _currentReaction.conditions,
        catalyst: _currentReaction.catalyst,
        temperature: _currentReaction.temperature,
        summary: _currentReaction.summary,
        mechanism: _currentReaction.mechanism,
        bond_changes: _currentReaction.bond_changes || (_currentReaction.visualization_data && _currentReaction.visualization_data.bond_changes),
        exported_at: new Date().toISOString(),
      };
      const blob = new Blob([JSON.stringify(payload, null, 2)], { type: "application/json" });
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = `chemvision_${(_currentReaction.reaction_id || "report").replace(/[^a-z0-9_]+/gi, "_")}.json`;
      document.body.appendChild(a);
      a.click();
      a.remove();
      URL.revokeObjectURL(url);
    });
  }

  const btnToggleCvBoxes = $("btnToggleCvBoxes");
  if (btnToggleCvBoxes) {
    btnToggleCvBoxes.addEventListener("click", () => {
      _showCvBoxes = !_showCvBoxes;
      btnToggleCvBoxes.setAttribute("aria-pressed", String(_showCvBoxes));
      btnToggleCvBoxes.textContent = _showCvBoxes ? "CV Boxes on" : "CV Boxes off";
      drawCvOverlayCanvas();
    });
  }

  const bookmarkBtn = $("bookmarkBtn");
  if (bookmarkBtn) {
    bookmarkBtn.addEventListener("click", () => {
      const key = reactionBookmarkKey(_currentReaction);
      if (!key) return;
      const listIds = getBookmarks();
      const idx = listIds.indexOf(key);
      if (idx >= 0) listIds.splice(idx, 1);
      else listIds.push(key);
      localStorage.setItem(BOOKMARKS_KEY, JSON.stringify(listIds));
      syncBookmarkButton(_currentReaction);
    });
  }

  // Editable OCR equation re-analysis
  const ocrBtn = $("ocrReanalyzeBtn");
  if (ocrBtn) {
    ocrBtn.addEventListener("click", async () => {
      const eq = ($("ocrEditInput")?.value || "").trim();
      if (!eq || !_currentReaction || !_currentReaction.id) return;
      ocrBtn.disabled = true;
      ocrBtn.textContent = "Analyzing…";
      try {
        const updated = typeof api.reanalyzeReaction === "function"
          ? await api.reanalyzeReaction(_currentReaction.id, eq)
          : await api.request(`/api/reactions/${_currentReaction.id}/reanalyze`, {
              method: "POST",
              body: JSON.stringify({ equation: eq }),
            });
        _currentReaction = updated;
        syncBookmarkButton(updated);
        window.renderReaction(reactionToPageData(updated));
        renderMoleculeScene(updated.visualization_data, updated.image_path, updated.visualization_data && updated.visualization_data.bond_changes);
      } catch (err) {
        const eqnTop = $("rxnEqnTop");
        if (eqnTop) eqnTop.textContent = err.message;
      } finally {
        ocrBtn.disabled = false;
        ocrBtn.textContent = "Re-analyze equation";
      }
    });
  }

  document.querySelectorAll(".exit").forEach((link) => {
    link.addEventListener("click", (e) => { e.preventDefault(); api.logout(); });
  });

  loadReaction();
})();
