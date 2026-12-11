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
  let _voiceMuted = false;
  let _narrator = null;
  let activeSourcePreviewUrl = null;

  const VOICE_ICON_ON =
    '<polygon points="11 5 6 9 2 9 2 15 6 15 11 19 11 5"/><path d="M15.54 8.46a5 5 0 010 7.07"/><path d="M19.07 4.93a10 10 0 010 14.14"/>';
  const VOICE_ICON_OFF =
    '<polygon points="11 5 6 9 2 9 2 15 6 15 11 19 11 5"/><line x1="23" y1="9" x2="17" y2="15"/><line x1="17" y1="9" x2="23" y2="15"/>';

  function syncVoiceButton() {
    const btn = $("btnVoice");
    const icon = $("voiceIcon");
    if (btn) {
      btn.setAttribute("aria-pressed", String(!_voiceMuted));
      btn.title = _voiceMuted ? "Unmute voice narration" : "Mute voice narration";
    }
    if (icon) icon.innerHTML = _voiceMuted ? VOICE_ICON_OFF : VOICE_ICON_ON;
  }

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

    // Dark scientific navy-black 3D environment with subtle atmospheric depth
    const STAGE_BG_HEX = 0x050811;
    scene.background = new THREE.Color(STAGE_BG_HEX);
    scene.fog = new THREE.FogExp2(STAGE_BG_HEX, 0.024);

    // High-contrast dark studio light-tent envMap for crisp glossy specular reflections on dark backdrop
    function createDarkStudioEnvMap() {
      try {
        const envCanvas = document.createElement("canvas");
        envCanvas.width = 512;
        envCanvas.height = 256;
        const ctx = envCanvas.getContext("2d");
        if (!ctx) return studio ? studio.createStudioEnvMap(THREE, renderer) : { envMap: null, dispose() {} };

        const grad = ctx.createLinearGradient(0, 0, 0, 256);
        grad.addColorStop(0.0, "#182840");
        grad.addColorStop(0.38, "#0b1424");
        grad.addColorStop(0.68, "#060b14");
        grad.addColorStop(1.0, "#04070e");
        ctx.fillStyle = grad;
        ctx.fillRect(0, 0, 512, 256);

        const drawSoftbox = (x, y, w, h, color) => {
          const g = ctx.createRadialGradient(
            x + w / 2, y + h / 2, Math.min(w, h) * 0.08,
            x + w / 2, y + h / 2, Math.max(w, h) * 0.56
          );
          g.addColorStop(0.0, color);
          g.addColorStop(0.55, color);
          g.addColorStop(1.0, "rgba(0,0,0,0)");
          ctx.fillStyle = g;
          ctx.fillRect(x - 16, y - 16, w + 32, h + 32);
        };

        drawSoftbox(76, 18, 132, 38, "rgba(255, 255, 255, 1.0)");
        drawSoftbox(324, 34, 96, 30, "rgba(218, 238, 255, 0.86)");
        drawSoftbox(204, 148, 128, 24, "rgba(72, 182, 255, 0.42)");
        drawSoftbox(42, 118, 72, 22, "rgba(180, 225, 255, 0.34)");

        const tex = new THREE.CanvasTexture(envCanvas);
        if (THREE.EquirectangularReflectionMapping !== undefined) {
          tex.mapping = THREE.EquirectangularReflectionMapping;
        }
        if (THREE.sRGBEncoding !== undefined && "encoding" in tex) {
          tex.encoding = THREE.sRGBEncoding;
        }
        if (typeof THREE.PMREMGenerator === "function") {
          const pmrem = new THREE.PMREMGenerator(renderer);
          pmrem.compileEquirectangularShader();
          const rt = pmrem.fromEquirectangular(tex);
          tex.dispose();
          pmrem.dispose();
          return { envMap: rt.texture, dispose() { rt.dispose(); } };
        }
        return { envMap: tex, dispose() { tex.dispose(); } };
      } catch (_) {
        return studio ? studio.createStudioEnvMap(THREE, renderer) : { envMap: null, dispose() {} };
      }
    }

    const envBundle = createDarkStudioEnvMap();
    if (envBundle.envMap) scene.environment = envBundle.envMap;

    // 4-point glossy studio lighting rig tuned for dark navy 3D stage depth & highlights
    scene.add(new THREE.HemisphereLight(0xeef6ff, 0x0b1526, 0.50));
    const keyLight = new THREE.DirectionalLight(0xffffff, 1.22);
    keyLight.position.set(-4.5, 8.2, 10.0);
    scene.add(keyLight);
    const fillLight = new THREE.DirectionalLight(0xc2dfff, 0.44);
    fillLight.position.set(7.5, 2.2, 6.2);
    scene.add(fillLight);
    const rimCool = new THREE.DirectionalLight(0x52c4ff, 0.54);
    rimCool.position.set(4.5, -2.5, -8.5);
    scene.add(rimCool);
    const rimBack = new THREE.DirectionalLight(0xe4f1ff, 0.38);
    rimBack.position.set(-5.2, 5.5, -7.8);
    scene.add(rimBack);

    const root = new THREE.Group();
    scene.add(root);

    // Procedural radial glow & reactive halo textures for polished spheres
    function createRadialTexture(stops) {
      const c = document.createElement("canvas");
      c.width = 256;
      c.height = 256;
      const ctx = c.getContext("2d");
      if (!ctx) return null;
      const g = ctx.createRadialGradient(128, 128, 0, 128, 128, 128);
      stops.forEach(([pos, col]) => g.addColorStop(pos, col));
      ctx.fillStyle = g;
      ctx.fillRect(0, 0, 256, 256);
      const tex = new THREE.CanvasTexture(c);
      if (THREE.sRGBEncoding !== undefined && "encoding" in tex) tex.encoding = THREE.sRGBEncoding;
      return tex;
    }

    const atomGlowTex = createRadialTexture([
      [0.0, "rgba(255, 255, 255, 0.92)"],
      [0.32, "rgba(255, 255, 255, 0.48)"],
      [0.64, "rgba(255, 255, 255, 0.14)"],
      [1.0, "rgba(255, 255, 255, 0.0)"],
    ]);
    const reactiveHaloTex = createRadialTexture([
      [0.0, "rgba(255, 255, 255, 0.34)"],
      [0.68, "rgba(255, 255, 255, 0.38)"],
      [0.86, "rgba(255, 255, 255, 0.44)"],
      [0.94, "rgba(255, 255, 255, 0.14)"],
      [1.0, "rgba(255, 255, 255, 0.0)"],
    ]);
    const floorGlowTex = createRadialTexture([
      [0.0, "rgba(28, 78, 138, 0.14)"],
      [0.48, "rgba(12, 38, 74, 0.06)"],
      [1.0, "rgba(5, 8, 17, 0.0)"],
    ]);

    function createInSphereAtomLabel(text) {
      const lblCanvas = document.createElement("canvas");
      lblCanvas.width = 256;
      lblCanvas.height = 176;
      const ctx = lblCanvas.getContext("2d");
      if (!ctx) return null;

      ctx.fillStyle = "rgba(9, 13, 22, 0.84)";
      ctx.strokeStyle = "rgba(255, 255, 255, 0.32)";
      ctx.lineWidth = 5;
      ctx.beginPath();
      if (ctx.roundRect) ctx.roundRect(28, 26, 200, 124, 34);
      else ctx.rect(28, 26, 200, 124);
      ctx.fill();
      ctx.stroke();

      const str = String(text || "?");
      const fontSize = str.length >= 3 ? 68 : str.length === 2 ? 78 : 88;
      ctx.fillStyle = "#ffffff";
      ctx.font = `800 ${fontSize}px Inter, Arial, sans-serif`;
      ctx.textAlign = "center";
      ctx.textBaseline = "middle";
      ctx.fillText(str, 128, 90);

      const tex = new THREE.CanvasTexture(lblCanvas);
      if (THREE.sRGBEncoding !== undefined && "encoding" in tex) tex.encoding = THREE.sRGBEncoding;
      if (renderer && renderer.capabilities && typeof renderer.capabilities.getMaxAnisotropy === "function") {
        tex.anisotropy = Math.min(8, renderer.capabilities.getMaxAnisotropy());
      }
      const sprite = new THREE.Sprite(
        new THREE.SpriteMaterial({
          map: tex,
          transparent: true,
          depthTest: true,
          depthWrite: false,
          sizeAttenuation: true,
        })
      );
      sprite.userData.labelLen = str.length;
      sprite.renderOrder = 12;
      return sprite;
    }

    function createPolishedAtomMaterial(colorHex) {
      const isLight =
        colorHex === 0xf2f6fa || colorHex === 0xf5f7f8 || colorHex === 0xeef3f5 || colorHex === 0xffffff;
      const isDark =
        colorHex === 0x1e252d || colorHex === 0x223847 || colorHex === 0x234457 || colorHex === 0x343a40;
      if (typeof THREE.MeshPhysicalMaterial === "function") {
        return new THREE.MeshPhysicalMaterial({
          color: colorHex,
          roughness: isLight ? 0.18 : isDark ? 0.17 : 0.20,
          metalness: isDark ? 0.18 : 0.04,
          clearcoat: 1.0,
          clearcoatRoughness: 0.045,
          reflectivity: 0.96,
          envMap: envBundle.envMap || null,
          envMapIntensity: isDark ? 1.32 : isLight ? 0.64 : 0.80,
          emissive: isDark ? 0x0b121c : 0x000000,
          emissiveIntensity: isDark ? 0.28 : 0,
          transparent: true,
          opacity: 1,
        });
      }
      return studio
        ? studio.createAtomMaterial(THREE, colorHex, envBundle.envMap, { transparent: true, opacity: 1 })
        : new THREE.MeshPhongMaterial({ color: colorHex, specular: 0xffffff, shininess: 140, transparent: true, opacity: 1 });
    }

    function buildPerspectiveGridFloor(floorY) {
      const floorGroup = new THREE.Group();
      floorGroup.position.set(0, floorY, 0);

      // Matte deep-navy floor plane
      const basePlane = new THREE.Mesh(
        new THREE.PlaneGeometry(140, 140),
        new THREE.MeshBasicMaterial({ color: 0x060b16, transparent: true, opacity: 0.94, depthWrite: true })
      );
      basePlane.rotation.x = -Math.PI / 2;
      basePlane.position.y = -0.025;
      floorGroup.add(basePlane);

      // Soft luminous blue reflection pool directly underneath the molecules
      if (floorGlowTex) {
        const glowPlane = new THREE.Mesh(
          new THREE.PlaneGeometry(24, 24),
          new THREE.MeshBasicMaterial({
            map: floorGlowTex,
            transparent: true,
            depthWrite: false,
            blending: THREE.AdditiveBlending,
          })
        );
        glowPlane.rotation.x = -Math.PI / 2;
        glowPlane.position.y = -0.01;
        floorGroup.add(glowPlane);
      }

      // Crisp thin glowing 3D perspective grid lines with smooth radial fade into dark navy horizon
      const halfSpan = 30;
      const step = 1.25;
      const segsPerLine = 20;
      const positions = [];
      const colors = [];
      const cMinor = new THREE.Color(0x132b46);
      const cMajor = new THREE.Color(0x1e446b);
      const cAxis = new THREE.Color(0x215778);
      const cBg = new THREE.Color(STAGE_BG_HEX);
      const cTmp = new THREE.Color();

      const pushFadedSegment = (x1, z1, x2, z2, baseCol) => {
        for (let s = 0; s < segsPerLine; s++) {
          const f0 = s / segsPerLine;
          const f1 = (s + 1) / segsPerLine;
          const ax = x1 + (x2 - x1) * f0;
          const az = z1 + (z2 - z1) * f0;
          const bx = x1 + (x2 - x1) * f1;
          const bz = z1 + (z2 - z1) * f1;
          const fadeA = Math.pow(Math.max(0, 1 - Math.hypot(ax, az) / halfSpan), 1.6);
          const fadeB = Math.pow(Math.max(0, 1 - Math.hypot(bx, bz) / halfSpan), 1.6);
          if (fadeA < 0.01 && fadeB < 0.01) continue;
          positions.push(ax, 0, az, bx, 0, bz);
          cTmp.copy(cBg).lerp(baseCol, fadeA);
          colors.push(cTmp.r, cTmp.g, cTmp.b);
          cTmp.copy(cBg).lerp(baseCol, fadeB);
          colors.push(cTmp.r, cTmp.g, cTmp.b);
        }
      };

      const count = Math.round(halfSpan / step);
      for (let i = -count; i <= count; i++) {
        const coord = i * step;
        const col = i === 0 ? cAxis : (i % 4 === 0 ? cMajor : cMinor);
        pushFadedSegment(-halfSpan, coord, halfSpan, coord, col);
        pushFadedSegment(coord, -halfSpan, coord, halfSpan, col);
      }

      const gridGeo = new THREE.BufferGeometry();
      gridGeo.setAttribute("position", new THREE.Float32BufferAttribute(positions, 3));
      gridGeo.setAttribute("color", new THREE.Float32BufferAttribute(colors, 3));
      const gridMat = new THREE.LineBasicMaterial({
        vertexColors: true,
        transparent: true,
        opacity: 0.44,
        blending: THREE.AdditiveBlending,
        depthWrite: false,
      });
      floorGroup.add(new THREE.LineSegments(gridGeo, gridMat));
      scene.add(floorGroup);
      return floorGroup;
    }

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

    // -------------------------------------------------------------------------
    // Dynamic Molecular Transformation Engine
    // Uses existing RDKit coordinates, CPK colors, bonds, and molecule captions
    // to smoothly break old bonds, move/rearrange atoms in 3D, and form new bonds.
    // -------------------------------------------------------------------------
    function clamp01(v) { return Math.max(0, Math.min(1, v)); }
    function smoothstep(edge0, edge1, x) {
      const t = clamp01((x - edge0) / Math.max(1e-6, edge1 - edge0));
      return t * t * (3 - 2 * t);
    }
    function smootherstep(edge0, edge1, x) {
      const t = clamp01((x - edge0) / Math.max(1e-6, edge1 - edge0));
      return t * t * t * (t * (t * 6 - 15) + 10);
    }
    function bondCylinderCount(order) {
      const o = Number(order) || 1;
      return o >= 2.5 ? 3 : o >= 1.5 ? 2 : 1;
    }
    function bondOffsetsForCount(count) {
      const spacing = count === 3 ? 0.145 : 0.175;
      return count === 1 ? [0] : count === 2 ? [-spacing / 2, spacing / 2] : [-spacing, 0, spacing];
    }
    function bondBaseRadiusForCount(count) {
      return count === 1 ? 0.072 : count === 2 ? 0.048 : 0.038;
    }

    function solveHungarian(costMatrix) {
      const n = costMatrix.length;
      if (n === 0) return [];
      const m = costMatrix[0].length;
      const dim = Math.max(n, m);
      const a = Array.from({ length: dim + 1 }, (_, i) =>
        Array.from({ length: dim + 1 }, (_, j) => {
          if (i === 0 || j === 0) return 0;
          if (i <= n && j <= m) return costMatrix[i - 1][j - 1];
          return 1e6;
        })
      );
      const u = new Array(dim + 1).fill(0);
      const v = new Array(dim + 1).fill(0);
      const p = new Array(dim + 1).fill(0);
      const way = new Array(dim + 1).fill(0);
      for (let i = 1; i <= dim; i++) {
        p[0] = i;
        let j0 = 0;
        const minv = new Array(dim + 1).fill(Infinity);
        const used = new Array(dim + 1).fill(false);
        do {
          used[j0] = true;
          const i0 = p[j0];
          let delta = Infinity;
          let j1 = 0;
          for (let j = 1; j <= dim; j++) {
            if (!used[j]) {
              const cur = a[i0][j] - u[i0] - v[j];
              if (cur < minv[j]) {
                minv[j] = cur;
                way[j] = j0;
              }
              if (minv[j] < delta) {
                delta = minv[j];
                j1 = j;
              }
            }
          }
          for (let j = 0; j <= dim; j++) {
            if (used[j]) {
              u[p[j]] += delta;
              v[j] -= delta;
            } else {
              minv[j] -= delta;
            }
          }
          j0 = j1;
        } while (p[j0] !== 0);
        do {
          const j1 = way[j0];
          p[j0] = p[j1];
          j0 = j1;
        } while (j0);
      }
      const res = new Array(n).fill(-1);
      for (let j = 1; j <= dim; j++) {
        if (p[j] >= 1 && p[j] <= n && j <= m) {
          res[p[j] - 1] = j - 1;
        }
      }
      return res;
    }

    function prepareReactionSide(molList, role) {
      const gapX = 1.35;
      const expanded = [];
      molList.forEach((molData) => {
        const copies = Math.min(3, Math.max(1, Number(molData.coefficient) || 1));
        const rawAtoms = list(molData.atoms);
        let minX = Infinity, maxX = -Infinity, minY = Infinity, maxY = -Infinity, minZ = Infinity, maxZ = -Infinity;
        rawAtoms.forEach((atom) => {
          const meta = ELEMENT[atom.element] || { radius: 0.42 };
          const r = meta.radius || 0.42;
          const pos = atom.position || [0, 0, 0];
          if (pos[0] - r < minX) minX = pos[0] - r;
          if (pos[0] + r > maxX) maxX = pos[0] + r;
          if (pos[1] - r < minY) minY = pos[1] - r;
          if (pos[1] + r > maxY) maxY = pos[1] + r;
          if (pos[2] - r < minZ) minZ = pos[2] - r;
          if (pos[2] + r > maxZ) maxZ = pos[2] + r;
        });
        if (!Number.isFinite(minX)) { minX = -0.5; maxX = 0.5; minY = -0.5; maxY = 0.5; minZ = -0.5; maxZ = 0.5; }
        const cx = (minX + maxX) * 0.5;
        const cy = (minY + maxY) * 0.5;
        const cz = (minZ + maxZ) * 0.5;
        const molWidth = Math.max(1.8, maxX - minX);
        const centeredMinY = minY - cy;
        const centeredMaxY = maxY - cy;
        const badgeText = molData.formula
          ? (molData.name && molData.name.length <= 16 ? `${molData.name} (${molData.formula})` : molData.formula)
          : (molData.name || "");
        for (let c = 0; c < copies; c++) {
          expanded.push({
            molData,
            role,
            localCenter: new THREE.Vector3(cx, cy, cz),
            molWidth,
            centeredMinY,
            centeredMaxY,
            badgeText,
            offsetX: 0,
          });
        }
      });

      const totalW = expanded.reduce((acc, m) => acc + m.molWidth, 0) + gapX * Math.max(0, expanded.length - 1);
      let cursor = -totalW * 0.5;
      expanded.forEach((m) => {
        m.offsetX = cursor + m.molWidth * 0.5;
        cursor += m.molWidth + gapX;
      });

      const atoms = [];
      const bonds = [];
      const ionicLines = [];
      const captions = [];
      const sideBox = new THREE.Box3();

      expanded.forEach((entry, molIdx) => {
        const byId = new Map();
        const molCenter = new THREE.Vector3(entry.offsetX, 0, 0);
        list(entry.molData.atoms).forEach((atom) => {
          const meta = ELEMENT[atom.element] || {
            label: atom.element || "Atom",
            symbol: atom.symbol || atom.element || "?",
            color: 0x8fb3b6,
            radius: 0.42,
            vdw: 0.85,
          };
          const raw = atom.position || [0, 0, 0];
          const pos = new THREE.Vector3(
            raw[0] - entry.localCenter.x + entry.offsetX,
            raw[1] - entry.localCenter.y,
            raw[2] - entry.localCenter.z
          );
          const idx = atoms.length;
          byId.set(atom.id, idx);
          atoms.push({
            idx,
            molIdx,
            role,
            atom,
            meta,
            symbol: (meta.symbol || atom.symbol || "?").toUpperCase(),
            displaySymbol: meta.symbol || atom.symbol || "?",
            moleculeName: entry.molData.name || entry.molData.formula || "Molecule",
            moleculeFormula: entry.molData.formula || "",
            pos,
            molCenter: molCenter.clone(),
            neighbors: [],
          });
          sideBox.expandByPoint(new THREE.Vector3(pos.x - meta.radius, pos.y - meta.radius, pos.z - meta.radius));
          sideBox.expandByPoint(new THREE.Vector3(pos.x + meta.radius, pos.y + meta.radius + 0.45, pos.z + meta.radius));
        });

        list(entry.molData.bonds).forEach((bond) => {
          const u = byId.get(bond.from);
          const v = byId.get(bond.to);
          if (u == null || v == null || u === v) return;
          const order = Number(bond.order) || 1;
          bonds.push({ u, v, order, role, molIdx });
          atoms[u].neighbors.push({ to: v, order });
          atoms[v].neighbors.push({ to: u, order });
        });

        list(entry.molData.ionic_interactions).forEach((pair) => {
          const u = byId.get(pair.from);
          const v = byId.get(pair.to);
          if (u == null || v == null || u === v) return;
          ionicLines.push({ u, v, role });
        });

        if (studio && entry.badgeText) {
          const cap = studio.createCrispLabelSprite(THREE, renderer, entry.badgeText, {
            caption: true,
            borderColor: role === "Reactant" ? "rgba(96, 165, 250, 0.58)" : "rgba(0, 196, 143, 0.62)",
          });
          if (cap) {
            const capY = entry.centeredMinY - 0.52;
            cap.position.set(entry.offsetX, capY, 0);
            cap.visible = _labelsVisible;
            root.add(cap);
            captions.push({ sprite: cap, role });
            labelSprites.push(cap);
            sideBox.expandByPoint(new THREE.Vector3(entry.offsetX - cap.scale.x * 0.5, capY - 0.24, 0));
            sideBox.expandByPoint(new THREE.Vector3(entry.offsetX + cap.scale.x * 0.5, capY + 0.24, 0));
          }
        }
      });

      return { atoms, bonds, ionicLines, captions, bounds: sideBox };
    }

    function matchReactionAtoms(rSide, pSide) {
      const rAtoms = rSide.atoms;
      const pAtoms = pSide.atoms;
      const pBondMap = new Map();
      pSide.bonds.forEach((b) => {
        pBondMap.set(`${b.u}:${b.v}`, b.order);
        pBondMap.set(`${b.v}:${b.u}`, b.order);
      });

      function neighborSig(atom, allAtoms) {
        const counts = {};
        atom.neighbors.forEach((n) => {
          const s = allAtoms[n.to].symbol;
          counts[s] = (counts[s] || 0) + 1;
        });
        return counts;
      }
      function sigMismatch(s1, s2) {
        let diff = 0;
        const keys = new Set([...Object.keys(s1), ...Object.keys(s2)]);
        keys.forEach((k) => { diff += Math.abs((s1[k] || 0) - (s2[k] || 0)); });
        return diff;
      }
      const rSigs = rAtoms.map((a) => neighborSig(a, rAtoms));
      const pSigs = pAtoms.map((a) => neighborSig(a, pAtoms));

      function scoreMapping(rToP) {
        let preservedWeight = 0;
        let orderBonus = 0;
        rSide.bonds.forEach((b) => {
          const pu = rToP[b.u];
          const pv = rToP[b.v];
          if (pu >= 0 && pv >= 0) {
            const po = pBondMap.get(`${pu}:${pv}`);
            if (po != null) {
              const isHeavy = rAtoms[b.u].symbol !== "H" && rAtoms[b.v].symbol !== "H";
              preservedWeight += isHeavy ? 1.15 : 1.0;
              if (Math.abs(po - b.order) < 0.25) orderBonus += 0.25;
            }
          }
        });
        let totalDistSq = 0;
        for (let i = 0; i < rAtoms.length; i++) {
          if (rToP[i] >= 0) totalDistSq += rAtoms[i].pos.distanceToSquared(pAtoms[rToP[i]].pos);
        }
        return { score: preservedWeight + orderBonus, totalDistSq };
      }

      function refine2Opt(rToP, heavyOnly) {
        const groups = new Map();
        rAtoms.forEach((a, i) => {
          if (heavyOnly && a.symbol === "H") return;
          if (rToP[i] < 0) return;
          if (!groups.has(a.symbol)) groups.set(a.symbol, []);
          groups.get(a.symbol).push(i);
        });
        let improved = true;
        let guard = 0;
        while (improved && guard++ < 40) {
          improved = false;
          let cur = scoreMapping(rToP);
          for (const idxs of groups.values()) {
            for (let a = 0; a < idxs.length; a++) {
              for (let b = a + 1; b < idxs.length; b++) {
                const i = idxs[a], j = idxs[b];
                const tmp = rToP[i];
                rToP[i] = rToP[j];
                rToP[j] = tmp;
                const next = scoreMapping(rToP);
                if (
                  next.score > cur.score + 1e-6 ||
                  (Math.abs(next.score - cur.score) <= 1e-6 && next.totalDistSq < cur.totalDistSq - 1e-4)
                ) {
                  cur = next;
                  improved = true;
                } else {
                  rToP[j] = rToP[i];
                  rToP[i] = tmp;
                }
              }
            }
          }
        }
      }

      function completeHeavy(rToP) {
        const usedP = new Set(rToP.filter((x) => x >= 0));
        const syms = new Set(rAtoms.filter((a) => a.symbol !== "H").map((a) => a.symbol));
        syms.forEach((sym) => {
          const rRem = [];
          const pRem = [];
          rAtoms.forEach((a, i) => { if (a.symbol === sym && rToP[i] < 0) rRem.push(i); });
          pAtoms.forEach((a, j) => { if (a.symbol === sym && !usedP.has(j)) pRem.push(j); });
          if (!rRem.length || !pRem.length) return;
          const cost = rRem.map((ri) =>
            pRem.map((pj) => {
              let c = 0.05 * rAtoms[ri].pos.distanceToSquared(pAtoms[pj].pos) + 1.5 * sigMismatch(rSigs[ri], pSigs[pj]);
              rAtoms[ri].neighbors.forEach((n) => {
                const mp = rToP[n.to];
                if (mp >= 0 && pBondMap.has(`${pj}:${mp}`)) c -= 8.0;
              });
              return c;
            })
          );
          const asgn = solveHungarian(cost);
          asgn.forEach((col, row) => {
            if (col >= 0 && col < pRem.length) {
              rToP[rRem[row]] = pRem[col];
              usedP.add(pRem[col]);
            }
          });
        });
      }

      function assignHydrogens(rToP) {
        const rHs = [];
        const pHs = [];
        rAtoms.forEach((a, i) => { if (a.symbol === "H") rHs.push(i); });
        pAtoms.forEach((a, j) => { if (a.symbol === "H") pHs.push(j); });
        if (!rHs.length || !pHs.length) return;
        const cost = rHs.map((ri) =>
          pHs.map((pj) => {
            let c = rAtoms[ri].pos.distanceToSquared(pAtoms[pj].pos);
            for (const n of rAtoms[ri].neighbors) {
              const mp = rToP[n.to];
              if (mp >= 0 && pBondMap.has(`${pj}:${mp}`)) {
                c -= 1000.0;
                break;
              }
            }
            return c;
          })
        );
        const asgn = solveHungarian(cost);
        asgn.forEach((col, row) => {
          if (col >= 0 && col < pHs.length) {
            rToP[rHs[row]] = pHs[col];
          }
        });
      }

      const candidates = [];
      {
        const m = new Array(rAtoms.length).fill(-1);
        completeHeavy(m);
        refine2Opt(m, true);
        assignHydrogens(m);
        refine2Opt(m, false);
        candidates.push(m);
      }

      const heavyR = rAtoms.map((a, i) => (a.symbol !== "H" ? i : -1)).filter((i) => i >= 0);
      if (heavyR.length >= 2 && heavyR.length <= 24) {
        const seedRs = [...heavyR]
          .sort((a, b) => rAtoms[b].neighbors.length - rAtoms[a].neighbors.length)
          .slice(0, 3);
        for (const sr of seedRs) {
          const sym = rAtoms[sr].symbol;
          const pMatches = pAtoms.map((a, j) => (a.symbol === sym ? j : -1)).filter((j) => j >= 0);
          for (const sp of pMatches) {
            const m = new Array(rAtoms.length).fill(-1);
            const usedP = new Set([sp]);
            m[sr] = sp;
            const queue = [sr];
            while (queue.length) {
              const curR = queue.shift();
              const curP = m[curR];
              const rHeavyN = rAtoms[curR].neighbors
                .map((n) => n.to)
                .filter((idx) => rAtoms[idx].symbol !== "H" && m[idx] < 0);
              const pHeavyN = pAtoms[curP].neighbors
                .map((n) => n.to)
                .filter((idx) => pAtoms[idx].symbol !== "H" && !usedP.has(idx));
              const bySym = new Set(rHeavyN.map((i) => rAtoms[i].symbol));
              bySym.forEach((nsym) => {
                const rr = rHeavyN.filter((i) => rAtoms[i].symbol === nsym);
                const pp = pHeavyN.filter((j) => pAtoms[j].symbol === nsym);
                if (!rr.length || !pp.length) return;
                const c = rr.map((ri) =>
                  pp.map((pj) => 0.05 * rAtoms[ri].pos.distanceToSquared(pAtoms[pj].pos) + sigMismatch(rSigs[ri], pSigs[pj]))
                );
                const asgn = solveHungarian(c);
                asgn.forEach((col, row) => {
                  if (col >= 0 && col < pp.length) {
                    m[rr[row]] = pp[col];
                    usedP.add(pp[col]);
                    queue.push(rr[row]);
                  }
                });
              });
            }
            completeHeavy(m);
            refine2Opt(m, true);
            assignHydrogens(m);
            refine2Opt(m, false);
            candidates.push(m);
          }
        }
      }

      let best = candidates[0];
      let bestScore = scoreMapping(best);
      for (let i = 1; i < candidates.length; i++) {
        const sc = scoreMapping(candidates[i]);
        if (
          sc.score > bestScore.score + 1e-6 ||
          (Math.abs(sc.score - bestScore.score) <= 1e-6 && sc.totalDistSq < bestScore.totalDistSq - 1e-4)
        ) {
          best = candidates[i];
          bestScore = sc;
        }
      }
      return best;
    }

    function fitComponentRotation(localStarts, localEnds, symbols) {
      const k = localStarts.length;
      const identity = new THREE.Quaternion();
      if (k < 2) return identity;

      const pickAxisPair = (preferHeavy) => {
        let i1 = -1, best1 = 1e-4;
        for (let i = 0; i < k; i++) {
          if (preferHeavy && symbols[i] === "H") continue;
          const sc = Math.min(localStarts[i].length(), localEnds[i].length());
          if (sc > best1) { best1 = sc; i1 = i; }
        }
        if (i1 < 0) return null;
        const e1s = localStarts[i1].clone().normalize();
        const e1e = localEnds[i1].clone().normalize();
        let i2 = -1, best2 = 1e-3;
        for (let i = 0; i < k; i++) {
          if (i === i1 || (preferHeavy && symbols[i] === "H")) continue;
          const c1 = new THREE.Vector3().crossVectors(e1s, localStarts[i]).length();
          const c2 = new THREE.Vector3().crossVectors(e1e, localEnds[i]).length();
          const sc = Math.min(c1, c2);
          if (sc > best2) { best2 = sc; i2 = i; }
        }
        return { i1, i2, e1s, e1e };
      };

      const pair = pickAxisPair(true) || pickAxisPair(false);
      if (!pair) return identity;
      if (pair.i2 < 0) {
        const dot = pair.e1s.dot(pair.e1e);
        if (dot > 0.9999) return identity;
        if (dot < -0.9999) {
          let axis = new THREE.Vector3(0, 0, 1).cross(pair.e1s);
          if (axis.lengthSq() < 0.001) axis = new THREE.Vector3(0, 1, 0).cross(pair.e1s);
          return new THREE.Quaternion().setFromAxisAngle(axis.normalize(), Math.PI);
        }
        return new THREE.Quaternion().setFromUnitVectors(pair.e1s, pair.e1e);
      }

      const e1s = pair.e1s;
      const e1e = pair.e1e;
      const e2s = localStarts[pair.i2].clone().addScaledVector(e1s, -localStarts[pair.i2].dot(e1s)).normalize();
      const e2e = localEnds[pair.i2].clone().addScaledVector(e1e, -localEnds[pair.i2].dot(e1e)).normalize();
      const e3s = new THREE.Vector3().crossVectors(e1s, e2s);
      const e3e = new THREE.Vector3().crossVectors(e1e, e2e);

      const mS = new THREE.Matrix4().makeBasis(e1s, e2s, e3s);
      const mE = new THREE.Matrix4().makeBasis(e1e, e2e, e3e);
      const rotMat = new THREE.Matrix4().multiplyMatrices(mE, mS.clone().transpose());
      return new THREE.Quaternion().setFromRotationMatrix(rotMat).normalize();
    }

    const rSide = prepareReactionSide(reactants, "Reactant");
    const pSide = prepareReactionSide(products, "Product");
    const rToP = matchReactionAtoms(rSide, pSide);
    const pToR = new Array(pSide.atoms.length).fill(-1);
    rToP.forEach((pIdx, rIdx) => { if (pIdx >= 0) pToR[pIdx] = rIdx; });

    // Build unified animated atoms (each matched reactant->product atom is a single persistent 3D sphere)
    const sphereGeo = new THREE.SphereGeometry(1, 64, 48);
    const unifiedAtoms = [];
    const rIdxToUnified = new Array(rSide.atoms.length).fill(-1);
    const pIdxToUnified = new Array(pSide.atoms.length).fill(-1);

    function createUnifiedAtom(rAtom, pAtom) {
      const ref = rAtom || pAtom;
      const meta = ref.meta;
      const isReactive = participatingElements.has(ref.symbol);
      const mat = createPolishedAtomMaterial(meta.color);
      const mesh = new THREE.Mesh(sphereGeo, mat);
      mesh.scale.setScalar(meta.radius);
      const startPos = rAtom ? rAtom.pos.clone() : pAtom.pos.clone();
      const endPos = pAtom ? pAtom.pos.clone() : rAtom.pos.clone();
      mesh.position.copy(startPos);
      mesh.userData = {
        atom: ref.atom,
        rAtomInfo: rAtom ? {
          atom: rAtom.atom,
          role: "Reactant",
          moleculeName: rAtom.moleculeName,
          moleculeFormula: rAtom.moleculeFormula,
        } : null,
        pAtomInfo: pAtom ? {
          atom: pAtom.atom,
          role: "Product",
          moleculeName: pAtom.moleculeName,
          moleculeFormula: pAtom.moleculeFormula,
        } : null,
        meta,
        role: rAtom ? "Reactant" : "Product",
        moleculeName: ref.moleculeName,
        moleculeFormula: ref.moleculeFormula,
        isReactive,
        baseRadius: meta.radius,
        vdwRadius: meta.vdw || meta.radius * 2.0,
      };
      root.add(mesh);
      atomMeshes.push(mesh);
      interactiveAtoms.push(mesh);

      // Soft ambient atom aura glow (tinted with CPK color; subtle cool slate for dark carbon)
      let auraSprite = null;
      if (atomGlowTex) {
        const isDarkCarbon = meta.color === 0x1e252d;
        const auraColor = isDarkCarbon ? 0x5c84b0 : meta.color;
        const auraMat = new THREE.SpriteMaterial({
          map: atomGlowTex,
          color: auraColor,
          transparent: true,
          opacity: isDarkCarbon ? 0.28 : 0.24,
          blending: THREE.AdditiveBlending,
          depthWrite: false,
        });
        auraSprite = new THREE.Sprite(auraMat);
        auraSprite.position.copy(startPos);
        auraSprite.scale.setScalar(meta.radius * 2.8);
        auraSprite.renderOrder = 1;
        root.add(auraSprite);
      }

      // Dynamic translucent reactive halo (red when breaking, emerald when forming, amber on order change)
      let reactiveHaloSprite = null;
      if (reactiveHaloTex) {
        const haloSpriteMat = new THREE.SpriteMaterial({
          map: reactiveHaloTex,
          color: 0xff3b30,
          transparent: true,
          opacity: 0,
          depthWrite: false,
        });
        reactiveHaloSprite = new THREE.Sprite(haloSpriteMat);
        reactiveHaloSprite.position.copy(startPos);
        reactiveHaloSprite.scale.setScalar(meta.radius * 3.15);
        reactiveHaloSprite.visible = false;
        reactiveHaloSprite.renderOrder = 2;
        root.add(reactiveHaloSprite);
      }

      // Readable atom symbol badge centered inside/on the front face of each atom sphere
      const rCharge = rAtom ? (rAtom.atom.formal_charge > 0 ? "+" : rAtom.atom.formal_charge < 0 ? "−" : "") : "";
      const pCharge = pAtom ? (pAtom.atom.formal_charge > 0 ? "+" : pAtom.atom.formal_charge < 0 ? "−" : "") : "";
      const rLabelText = (meta.symbol || "?") + rCharge;
      const pLabelText = (meta.symbol || "?") + pCharge;
      const label = createInSphereAtomLabel(rLabelText);
      let altLabel = null;
      if (label) {
        label.position.copy(startPos);
        label.visible = _labelsVisible;
        root.add(label);
        labelSprites.push(label);
      }
      if (rAtom && pAtom && rLabelText !== pLabelText) {
        altLabel = createInSphereAtomLabel(pLabelText);
        if (altLabel) {
          altLabel.position.copy(startPos);
          altLabel.visible = false;
          root.add(altLabel);
          labelSprites.push(altLabel);
        }
      }

      const uIdx = unifiedAtoms.length;
      const rec = {
        idx: uIdx,
        mesh,
        mat,
        auraSprite,
        reactiveHaloSprite,
        label,
        altLabel,
        meta,
        symbol: ref.symbol,
        rAtom,
        pAtom,
        kind: rAtom && pAtom ? "matched" : rAtom ? "reactant_only" : "product_only",
        hasBrokenBond: false,
        hasFormedBond: false,
        hasChangedBond: false,
        startPos,
        breakPos: startPos.clone(),
        approachPos: endPos.clone(),
        endPos,
        currentPos: startPos.clone(),
        currentOpacity: 1,
        compId: -1,
      };
      unifiedAtoms.push(rec);
      if (rAtom) rIdxToUnified[rAtom.idx] = uIdx;
      if (pAtom) pIdxToUnified[pAtom.idx] = uIdx;
      return rec;
    }

    rSide.atoms.forEach((rAtom, rIdx) => {
      const pIdx = rToP[rIdx];
      createUnifiedAtom(rAtom, pIdx >= 0 ? pSide.atoms[pIdx] : null);
    });
    pSide.atoms.forEach((pAtom, pIdx) => {
      if (pToR[pIdx] < 0) createUnifiedAtom(null, pAtom);
    });

    // Classify all chemical bonds: preserved (intact or order-changing), broken, and newly formed
    const pBondByPair = new Map();
    pSide.bonds.forEach((b) => {
      const uA = pIdxToUnified[b.u];
      const uB = pIdxToUnified[b.v];
      if (uA < 0 || uB < 0) return;
      const key = `${Math.min(uA, uB)}:${Math.max(uA, uB)}`;
      pBondByPair.set(key, { uA: Math.min(uA, uB), uB: Math.max(uA, uB), order: b.order });
    });

    const preservedAdj = Array.from({ length: unifiedAtoms.length }, () => []);
    const animatedBonds = [];
    const seenProductBondKeys = new Set();
    const brokenPartnerDirs = Array.from({ length: unifiedAtoms.length }, () => []);
    const formedPartnerDirs = Array.from({ length: unifiedAtoms.length }, () => []);

    const bondGeo = new THREE.CylinderGeometry(1, 1, 1, 28, 1, true);
    const upVec = new THREE.Vector3(0, 1, 0);
    const viewZVec = new THREE.Vector3(0, 0, 1);

    function createBondCylinders(count) {
      const cyls = [];
      for (let i = 0; i < count; i++) {
        const mat = studio
          ? studio.createBondMaterial(THREE, envBundle.envMap, { color: 0x9aaab6, transparent: true, opacity: 1 })
          : new THREE.MeshPhongMaterial({
              color: 0x9aaab6,
              specular: 0xffffff,
              shininess: 100,
              emissive: 0x000000,
              emissiveIntensity: 0,
              transparent: true,
              opacity: 1,
            });
        const mesh = new THREE.Mesh(bondGeo, mat);
        root.add(mesh);
        cyls.push({ mesh, mat });
        bondRecords.push({ mesh, mat, changeType: "normal" });
      }
      return cyls;
    }

    rSide.bonds.forEach((b) => {
      const uA = rIdxToUnified[b.u];
      const uB = rIdxToUnified[b.v];
      if (uA < 0 || uB < 0) return;
      const lo = Math.min(uA, uB);
      const hi = Math.max(uA, uB);
      const key = `${lo}:${hi}`;
      const rCount = bondCylinderCount(b.order);
      if (pBondByPair.has(key)) {
        seenProductBondKeys.add(key);
        preservedAdj[lo].push(hi);
        preservedAdj[hi].push(lo);
        const pOrder = pBondByPair.get(key).order;
        const pCount = bondCylinderCount(pOrder);
        const maxCount = Math.max(rCount, pCount);
        const cyls = createBondCylinders(maxCount);
        const isChanged = rCount !== pCount;
        cyls.forEach((c) => {
          const rec = bondRecords.find((br) => br.mesh === c.mesh);
          if (rec) rec.changeType = isChanged ? "changed" : "normal";
        });
        if (isChanged) {
          unifiedAtoms[lo].hasChangedBond = true;
          unifiedAtoms[hi].hasChangedBond = true;
        }
        animatedBonds.push({
          kind: isChanged ? "changed" : "preserved",
          uA: lo,
          uB: hi,
          rCount,
          pCount,
          cyls,
        });
      } else {
        const cyls = createBondCylinders(rCount);
        cyls.forEach((c) => {
          const rec = bondRecords.find((br) => br.mesh === c.mesh);
          if (rec) rec.changeType = "broken";
        });
        unifiedAtoms[lo].hasBrokenBond = true;
        unifiedAtoms[hi].hasBrokenBond = true;
        animatedBonds.push({
          kind: "broken",
          uA: lo,
          uB: hi,
          rCount,
          pCount: 0,
          cyls,
        });
        const dirAB = new THREE.Vector3().subVectors(unifiedAtoms[hi].startPos, unifiedAtoms[lo].startPos);
        if (dirAB.lengthSq() > 1e-6) {
          dirAB.normalize();
          brokenPartnerDirs[lo].push(dirAB.clone());
          brokenPartnerDirs[hi].push(dirAB.clone().negate());
        }
      }
    });

    pBondByPair.forEach((pb, key) => {
      if (seenProductBondKeys.has(key)) return;
      const pCount = bondCylinderCount(pb.order);
      const cyls = createBondCylinders(pCount);
      cyls.forEach((c) => {
        const rec = bondRecords.find((br) => br.mesh === c.mesh);
        if (rec) rec.changeType = "formed";
      });
      unifiedAtoms[pb.uA].hasFormedBond = true;
      unifiedAtoms[pb.uB].hasFormedBond = true;
      animatedBonds.push({
        kind: "formed",
        uA: pb.uA,
        uB: pb.uB,
        rCount: 0,
        pCount,
        cyls,
      });
      const dirAB = new THREE.Vector3().subVectors(unifiedAtoms[pb.uB].endPos, unifiedAtoms[pb.uA].endPos);
      if (dirAB.lengthSq() > 1e-6) {
        dirAB.normalize();
        formedPartnerDirs[pb.uA].push(dirAB.clone());
        formedPartnerDirs[pb.uB].push(dirAB.clone().negate());
      }
    });

    // Dynamic ionic dashed lines (e.g. Na+ ... OH- -> Na+ ... Cl-)
    const animatedIonicLines = [];
    function addIonicLine(uA, uB, kind) {
      const geo = new THREE.BufferGeometry().setFromPoints([
        unifiedAtoms[uA].startPos.clone(),
        unifiedAtoms[uB].startPos.clone(),
      ]);
      const mat = new THREE.LineDashedMaterial({
        color: 0x0de8ac,
        dashSize: 0.18,
        gapSize: 0.14,
        transparent: true,
        opacity: kind === "formed" ? 0 : 0.75,
      });
      const line = new THREE.Line(geo, mat);
      line.computeLineDistances();
      root.add(line);
      animatedIonicLines.push({ uA, uB, kind, line, mat, geo });
    }
    const pIonicSet = new Set();
    pSide.ionicLines.forEach((l) => {
      const uA = pIdxToUnified[l.u], uB = pIdxToUnified[l.v];
      if (uA >= 0 && uB >= 0) pIonicSet.add(`${Math.min(uA, uB)}:${Math.max(uA, uB)}`);
    });
    const rIonicSeen = new Set();
    rSide.ionicLines.forEach((l) => {
      const uA = rIdxToUnified[l.u], uB = rIdxToUnified[l.v];
      if (uA < 0 || uB < 0) return;
      const key = `${Math.min(uA, uB)}:${Math.max(uA, uB)}`;
      rIonicSeen.add(key);
      addIonicLine(Math.min(uA, uB), Math.max(uA, uB), pIonicSet.has(key) ? "preserved" : "broken");
    });
    pSide.ionicLines.forEach((l) => {
      const uA = pIdxToUnified[l.u], uB = pIdxToUnified[l.v];
      if (uA < 0 || uB < 0) return;
      const key = `${Math.min(uA, uB)}:${Math.max(uA, uB)}`;
      if (!rIonicSeen.has(key)) addIonicLine(Math.min(uA, uB), Math.max(uA, uB), "formed");
    });

    // Preserved connected components & smooth 3D trajectories (rigid slerp for intact fragments)
    const components = [];
    {
      const visited = new Array(unifiedAtoms.length).fill(false);
      for (let i = 0; i < unifiedAtoms.length; i++) {
        if (visited[i]) continue;
        const members = [];
        const stack = [i];
        visited[i] = true;
        while (stack.length) {
          const cur = stack.pop();
          members.push(cur);
          preservedAdj[cur].forEach((nb) => {
            if (!visited[nb]) { visited[nb] = true; stack.push(nb); }
          });
        }
        const compId = components.length;
        members.forEach((m) => { unifiedAtoms[m].compId = compId; });
        components.push({ id: compId, members });
      }
    }

    // Compute radial/partner separation offsets for breaking & forming phases
    unifiedAtoms.forEach((ua) => {
      const compSize = components[ua.compId].members.length;
      if (compSize === 1 && brokenPartnerDirs[ua.idx].length > 0 && ua.rAtom) {
        const fromCenter = new THREE.Vector3().subVectors(ua.startPos, ua.rAtom.molCenter);
        if (fromCenter.length() > 0.14) {
          ua.breakPos.copy(ua.startPos).addScaledVector(fromCenter.normalize(), 0.42);
        } else {
          const avgDir = new THREE.Vector3();
          brokenPartnerDirs[ua.idx].forEach((d) => avgDir.add(d));
          if (avgDir.length() > 0.25) {
            ua.breakPos.copy(ua.startPos).addScaledVector(avgDir.normalize(), -0.36);
          }
        }
      }
      if (compSize === 1 && formedPartnerDirs[ua.idx].length > 0 && ua.pAtom) {
        const fromCenter = new THREE.Vector3().subVectors(ua.endPos, ua.pAtom.molCenter);
        if (fromCenter.length() > 0.14) {
          ua.approachPos.copy(ua.endPos).addScaledVector(fromCenter.normalize(), 0.36);
        } else {
          const avgDir = new THREE.Vector3();
          formedPartnerDirs[ua.idx].forEach((d) => avgDir.add(d));
          if (avgDir.length() > 0.25) {
            ua.approachPos.copy(ua.endPos).addScaledVector(avgDir.normalize(), -0.32);
          }
        }
      }
    });

    // For multi-atom intact fragments that break/form external bonds, shift fragment centroid gently
    components.forEach((comp) => {
      if (comp.members.length >= 2) {
        const breakShift = new THREE.Vector3();
        let breakCount = 0;
        const formShift = new THREE.Vector3();
        let formCount = 0;
        comp.members.forEach((idx) => {
          brokenPartnerDirs[idx].forEach((d) => { breakShift.add(d); breakCount++; });
          formedPartnerDirs[idx].forEach((d) => { formShift.add(d); formCount++; });
        });
        if (breakCount > 0 && breakShift.length() > 0.15) {
          breakShift.normalize().multiplyScalar(-0.28);
          comp.members.forEach((idx) => unifiedAtoms[idx].breakPos.add(breakShift));
        }
        if (formCount > 0 && formShift.length() > 0.15) {
          formShift.normalize().multiplyScalar(-0.24);
          comp.members.forEach((idx) => unifiedAtoms[idx].approachPos.add(formShift));
        }
      }
    });

    // Compute per-component kinematics, non-colliding 3D flight arcs, and rigid slerp rotations
    const posDirComps = [];
    const negDirComps = [];
    components.forEach((comp) => {
      const n = comp.members.length;
      const rawStartC = new THREE.Vector3();
      const breakC = new THREE.Vector3();
      const approachC = new THREE.Vector3();
      const rawEndC = new THREE.Vector3();
      comp.members.forEach((idx) => {
        rawStartC.add(unifiedAtoms[idx].startPos);
        breakC.add(unifiedAtoms[idx].breakPos);
        approachC.add(unifiedAtoms[idx].approachPos);
        rawEndC.add(unifiedAtoms[idx].endPos);
      });
      rawStartC.divideScalar(n);
      breakC.divideScalar(n);
      approachC.divideScalar(n);
      rawEndC.divideScalar(n);

      comp.rawStartCenter = rawStartC;
      comp.breakCenter = breakC;
      comp.approachCenter = approachC;
      comp.rawEndCenter = rawEndC;
      comp.disp = new THREE.Vector3().subVectors(approachC, breakC);
      comp.dist = comp.disp.length();
      comp.arcOffset = new THREE.Vector3();

      if (comp.dist >= 0.25) {
        const sign = Math.abs(comp.disp.x) > 0.18 ? (comp.disp.x > 0 ? 1 : -1) : (comp.id % 2 === 0 ? 1 : -1);
        comp.dirSign = sign;
        if (sign > 0) posDirComps.push(comp);
        else negDirComps.push(comp);
      }

      if (n >= 2) {
        const rawLocalStart = comp.members.map((idx) => new THREE.Vector3().subVectors(unifiedAtoms[idx].startPos, rawStartC));
        const breakLocal = comp.members.map((idx) => new THREE.Vector3().subVectors(unifiedAtoms[idx].breakPos, breakC));
        const approachLocal = comp.members.map((idx) => new THREE.Vector3().subVectors(unifiedAtoms[idx].approachPos, approachC));
        const rawLocalEnd = comp.members.map((idx) => new THREE.Vector3().subVectors(unifiedAtoms[idx].endPos, rawEndC));
        const syms = comp.members.map((idx) => unifiedAtoms[idx].symbol);
        const qRel = fitComponentRotation(breakLocal, approachLocal, syms);
        const qInv = qRel.clone().invert();
        comp.qRel = qRel;
        comp.rawLocalStart = rawLocalStart;
        comp.breakLocal = breakLocal;
        comp.approachLocalInStart = approachLocal.map((v) => v.clone().applyQuaternion(qInv));
        comp.rawLocalEndInStart = rawLocalEnd.map((v) => v.clone().applyQuaternion(qInv));
      }
    });

    function assignGroupArcs(group, sign) {
      // Sort deterministically by start X then start Y so parallel-traveling atoms fan smoothly without tangling
      group.sort((a, b) => (a.breakCenter.x - b.breakCenter.x) || (a.breakCenter.y - b.breakCenter.y));
      const count = group.length;
      group.forEach((comp, rank) => {
        const slot = count > 1 ? (rank / (count - 1)) * 2 - 1 : 0; // [-1, +1]
        const ampY = Math.max(0.38, Math.min(1.18, comp.dist * 0.20));
        const ampZ = Math.max(0.24, Math.min(0.85, comp.dist * 0.15));
        const arcY = sign * ampY * (0.78 + 0.26 * slot);
        const zSign = rank % 2 === 0 ? 1 : -1;
        const arcZ = zSign * ampZ * (0.62 + 0.36 * Math.abs(slot));
        comp.arcOffset.set(0, arcY, arcZ);
      });
    }
    assignGroupArcs(posDirComps, 1);
    assignGroupArcs(negDirComps, -1);

    // Unified viewport framing covering reactant row, product row, and 3D transition arcs cleanly
    const stageBounds = new THREE.Box3();
    if (!rSide.bounds.isEmpty()) stageBounds.union(rSide.bounds);
    if (!pSide.bounds.isEmpty()) stageBounds.union(pSide.bounds);
    if (stageBounds.isEmpty()) {
      stageBounds.setFromCenterAndSize(new THREE.Vector3(0, 0, 0), new THREE.Vector3(4, 2.5, 2));
    }

    // Dark 3D perspective grid floor positioned cleanly underneath molecules & captions
    const floorY = Math.min(-1.85, stageBounds.min.y - 0.34);
    const floorGroup = buildPerspectiveGridFloor(floorY);

    let fitDistance = 12;
    let minZoom = 4.5;
    let maxZoom = 48;
    let baseCamY = 0.55; // Slight upward camera offset shifts molecules cleanly below the top reaction-map banner

    function computeFitForVisible(immediate) {
      const size = stageBounds.getSize(new THREE.Vector3());
      const center = stageBounds.getCenter(new THREE.Vector3());
      const aspect = Math.max(0.7, (canvas.clientWidth || 720) / Math.max(1, canvas.clientHeight || 560));
      const vFovRad = THREE.MathUtils.degToRad(camera.fov);
      const hFovRad = 2 * Math.atan(Math.tan(vFovRad / 2) * aspect);

      // Account for top reaction-map banner (~110px) + bottom legend (~56px) so all molecules & captions stay 100% clear
      const paddedHeight = Math.max(2.7, size.y) * 1.56;
      const paddedWidth = Math.max(2.8, size.x) * 1.24;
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

    root.position.set(0, 0, 0);

    function atomRadiusForStyle(ua) {
      if (_activeStyle === "space_filling") return ua.meta.vdw || ua.meta.radius * 2.0;
      if (_activeStyle === "stick") return 0.14;
      return ua.meta.radius;
    }

    function applyMolecularStyle(styleMode) {
      _activeStyle = styleMode;
      const pill = $("modePill");
      const btn = $("btnStyle");
      if (styleMode === "space_filling") {
        if (pill) pill.textContent = "SPACE-FILLING";
        if (btn) btn.textContent = "Space-Filling";
        atomMeshes.forEach((m) => m.scale.setScalar(m.userData.vdwRadius));
      } else if (styleMode === "stick") {
        if (pill) pill.textContent = "STICK MODEL";
        if (btn) btn.textContent = "Stick";
        atomMeshes.forEach((m) => m.scale.setScalar(0.14));
      } else {
        if (pill) pill.textContent = "BALL & STICK";
        if (btn) btn.textContent = "Ball & Stick";
        atomMeshes.forEach((m) => m.scale.setScalar(m.userData.baseRadius));
      }
      applyReactionProgress(reactionT, false);
    }

    // Reusable scratch vectors/quaternions for zero-GC 60fps animation updates
    const _vA = new THREE.Vector3();
    const _vB = new THREE.Vector3();
    const _vDir = new THREE.Vector3();
    const _vStart = new THREE.Vector3();
    const _vEnd = new THREE.Vector3();
    const _vMid = new THREE.Vector3();
    const _vPerp = new THREE.Vector3();
    const _vTmp1 = new THREE.Vector3();
    const _vTmp2 = new THREE.Vector3();
    const _vCenter = new THREE.Vector3();
    const _vLocalCam = new THREE.Vector3();
    const _vToCam = new THREE.Vector3();
    const _qId = new THREE.Quaternion();
    const _qCur = new THREE.Quaternion();
    const _cBase = new THREE.Color(0x9aaab6);
    const _cBroken = new THREE.Color(0xff5e5b);
    const _cFormed = new THREE.Color(0x00e09e);
    const _cChanged = new THREE.Color(0xf5a623);

    function syncInSphereAtomLabels() {
      root.updateMatrixWorld(false);
      _vLocalCam.copy(camera.position);
      root.worldToLocal(_vLocalCam);
      unifiedAtoms.forEach((ua) => {
        if (!ua.label) return;
        const curR = atomRadiusForStyle(ua);
        const h = _activeStyle === "stick"
          ? 0.21
          : _activeStyle === "space_filling"
          ? Math.min(0.42, Math.max(0.24, curR * 0.42))
          : Math.min(0.32, Math.max(0.20, curR * 0.64));
        const applySprite = (sp, visible) => {
          const len = (sp.userData && sp.userData.labelLen) || 1;
          const aspect = len >= 3 ? 1.75 : len === 2 ? 1.50 : 1.24;
          sp.scale.set(h * aspect, h, 1);
          _vToCam.subVectors(_vLocalCam, ua.currentPos);
          if (_vToCam.lengthSq() > 1e-6) _vToCam.normalize();
          else _vToCam.set(0, 0, 1);
          sp.position.copy(ua.currentPos).addScaledVector(_vToCam, curR + 0.085);
          sp.visible = visible;
          sp.material.opacity = ua.currentOpacity;
        };
        const showAtom = _labelsVisible && ua.currentOpacity > 0.015;
        if (ua.altLabel) {
          const showAlt = reactionT >= 0.5;
          applySprite(ua.label, showAtom && !showAlt);
          applySprite(ua.altLabel, showAtom && showAlt);
        } else {
          applySprite(ua.label, showAtom);
        }
      });
    }

    // -------------------------------------------------------------------------
    // Reaction-Specific 5-Phase Educational Narration & Synchronized Voice Engine
    // -------------------------------------------------------------------------
    const SPOKEN_ELEMENT = {
      H: "hydrogen", C: "carbon", O: "oxygen", N: "nitrogen", CL: "chlorine",
      NA: "sodium", S: "sulfur", F: "fluorine", BR: "bromine", P: "phosphorus",
      I: "iodine", K: "potassium", MG: "magnesium", CA: "calcium",
    };
    const SPOKEN_NUM = ["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven", "twelve"];
    const PHASE_BOUNDS = [
      [0.00, 0.18], // Phase 0: Reactants
      [0.18, 0.42], // Phase 1: Bond Breaking
      [0.42, 0.68], // Phase 2: Atom Rearrangement
      [0.68, 0.88], // Phase 3: Bond Formation
      [0.88, 1.00], // Phase 4: Final Products
    ];

    function spokenQty(n) {
      return n >= 0 && n < SPOKEN_NUM.length ? SPOKEN_NUM[n] : String(n);
    }
    function joinSpokenList(items) {
      if (!items.length) return "";
      if (items.length === 1) return items[0];
      if (items.length === 2) return `${items[0]} and ${items[1]}`;
      return `${items.slice(0, -1).join(", ")}, and ${items[items.length - 1]}`;
    }
    function cleanSpokenMolName(molData) {
      let name = String(molData.name || molData.formula || "molecule").trim();
      name = name.replace(/\s*\([^)]*\)\s*/g, " ").replace(/\s+/g, " ").trim();
      return name.toLowerCase();
    }
    function spokenMolSummary(molList) {
      const parts = [];
      let totalMols = 0;
      molList.forEach((m) => {
        const count = Math.min(3, Math.max(1, Number(m.coefficient) || 1));
        totalMols += count;
        const base = cleanSpokenMolName(m);
        if (count > 1) {
          parts.push(`${spokenQty(count)} ${base} molecules`);
        } else if (base.endsWith("ion")) {
          parts.push(`a ${base}`);
        } else {
          parts.push(base);
        }
      });
      return { text: joinSpokenList(parts), count: totalMols };
    }
    function spokenBondLabel(symA, symB, orderCount, qty) {
      const elA = SPOKEN_ELEMENT[symA] || symA.toLowerCase();
      const elB = SPOKEN_ELEMENT[symB] || symB.toLowerCase();
      const ord = orderCount >= 3 ? "triple" : orderCount === 2 ? "double" : "single";
      const pair = `${elA}-${elB}`;
      if (qty > 1) return `${spokenQty(qty)} ${pair} ${ord} bonds`;
      return `a ${pair} ${ord} bond`;
    }
    function summarizeBondGroupSpoken(bondsArr, useProductOrder) {
      const grouped = new Map();
      bondsArr.forEach((b) => {
        const sA = unifiedAtoms[b.uA].symbol;
        const sB = unifiedAtoms[b.uB].symbol;
        const ord = useProductOrder ? b.pCount : b.rCount;
        const pair = [sA, sB].sort();
        const key = `${pair[0]}:${pair[1]}:${ord}`;
        if (!grouped.has(key)) grouped.set(key, { sA: pair[0], sB: pair[1], ord, qty: 0 });
        grouped.get(key).qty += 1;
      });
      const groups = Array.from(grouped.values()).sort((a, b) => b.qty - a.qty).slice(0, 3);
      const totalShown = groups.reduce((acc, g) => acc + g.qty, 0);
      const phrases = groups.map((g) => spokenBondLabel(g.sA, g.sB, g.ord, g.qty));
      return { text: joinSpokenList(phrases), isPlural: totalShown !== 1 };
    }
    function cleanSpokenReactionType(rawType) {
      if (!rawType) return "reaction";
      return String(rawType)
        .replace(/\[4\+2\]/gi, "four plus two")
        .replace(/\(sn2\)/gi, "")
        .replace(/\bsn2\b/gi, "S N 2")
        .replace(/\//g, " and ")
        .replace(/\s+/g, " ")
        .trim()
        .toLowerCase();
    }

    function buildReactionNarrationScripts() {
      const rxn = _currentReaction || {};
      const rSum = spokenMolSummary(reactants);
      const pSum = spokenMolSummary(products);
      const rSummary = rSum.text || "the reactant molecules";
      const pSummary = pSum.text || "the final product molecules";

      const uniqueEls = [];
      const seenEl = new Set();
      unifiedAtoms.forEach((ua) => {
        if (!seenEl.has(ua.symbol)) {
          seenEl.add(ua.symbol);
          uniqueEls.push(SPOKEN_ELEMENT[ua.symbol] || ua.symbol.toLowerCase());
        }
      });
      const elSummary = joinSpokenList(uniqueEls.slice(0, 4));

      const brokenList = animatedBonds.filter((b) => b.kind === "broken");
      const formedList = animatedBonds.filter((b) => b.kind === "formed");
      const changedList = animatedBonds.filter((b) => b.kind === "changed");
      const intactList = animatedBonds.filter((b) => b.kind === "preserved");
      const reactantBondList = [...brokenList, ...changedList, ...intactList];

      // Phase 1 – Reactants
      const keyStartBonds = summarizeBondGroupSpoken(brokenList.length ? brokenList : reactantBondList, false);
      const phase1 = keyStartBonds.text
        ? `We start with ${rSummary}, made of ${elSummary} atoms connected by ${keyStartBonds.text}.`
        : `We start with ${rSummary}, made of ${elSummary} atoms poised to react.`;

      // Phase 2 – Bond Breaking
      let phase2;
      if (brokenList.length && changedList.length) {
        const bInfo = summarizeBondGroupSpoken(brokenList, false);
        const verb = bInfo.isPlural ? "stretch and break" : "stretches and breaks";
        phase2 = `Now ${bInfo.text} ${verb} while bond orders shift, allowing reactive atoms to separate.`;
      } else if (brokenList.length) {
        const bInfo = summarizeBondGroupSpoken(brokenList, false);
        phase2 = `Energy stretches and breaks ${bInfo.text}, separating the reactive atoms.`;
      } else if (changedList.length) {
        phase2 = `Existing double bonds weaken and reorganize as the reactive centers activate.`;
      } else {
        phase2 = `The reactant species loosen their initial arrangement as the reaction activates.`;
      }

      // Phase 3 – Atom Rearrangement
      const movingAtomComps = components.filter((c) => c.dist >= 0.25);
      const hasMultiFrag = movingAtomComps.some((c) => c.members.length >= 2);
      const movingEls = [];
      const seenMov = new Set();
      movingAtomComps.forEach((c) => {
        c.members.forEach((idx) => {
          const s = unifiedAtoms[idx].symbol;
          if (!seenMov.has(s)) {
            seenMov.add(s);
            movingEls.push(SPOKEN_ELEMENT[s] || s.toLowerCase());
          }
        });
      });
      const movElText = joinSpokenList(movingEls.slice(0, 3));
      const phase3 = hasMultiFrag
        ? `Next, the molecular fragments and reactive atoms glide and rotate in three dimensions into position for new connections.`
        : movElText
        ? `Now the freed ${movElText} atoms move and rearrange smoothly toward their new bonding partners.`
        : `Now the atoms move and rearrange smoothly in three dimensions toward their new positions.`;

      // Phase 4 – Bond Formation
      const hasFormedIonic = animatedIonicLines.some((l) => l.kind === "formed");
      let phase4;
      if (formedList.length && hasFormedIonic) {
        const fInfo = summarizeBondGroupSpoken(formedList, true);
        const verb = fInfo.isPlural ? "form" : "forms";
        phase4 = `Atoms come together as ${fInfo.text} ${verb}, while the ions pair electrostatically.`;
      } else if (formedList.length && changedList.length) {
        const fInfo = summarizeBondGroupSpoken(formedList, true);
        const verb = fInfo.isPlural ? "form" : "forms";
        phase4 = `New connections emerge as ${fInfo.text} ${verb} and the updated bond orders lock into place.`;
      } else if (formedList.length) {
        const fInfo = summarizeBondGroupSpoken(formedList, true);
        const verb = fInfo.isPlural ? "form" : "forms";
        phase4 = `As atoms reach their partners, ${fInfo.text} ${verb} to assemble the new structures.`;
      } else if (changedList.length) {
        phase4 = `The reorganized bonds strengthen and lock the atoms into their new bonding geometry.`;
      } else {
        phase4 = `The rearranged atoms settle together into their final bonded structures.`;
      }

      // Phase 5 – Final Products
      const rxnType = cleanSpokenReactionType(rxn.reaction_type);
      const finalPhrase = pSum.count === 1 ? "in its stable final structure" : "in their stable final structures";
      const phase5 = `The ${rxnType} is complete, producing ${pSummary} ${finalPhrase}.`;

      return [phase1, phase2, phase3, phase4, phase5];
    }

    function createNarrationController(scripts) {
      const synth = typeof window !== "undefined" && "speechSynthesis" in window ? window.speechSynthesis : null;
      let cachedVoice = null;
      let genId = 0;
      let speakTimer = null;
      let activePhase = -1;
      let utteranceStarted = false;
      let utteranceFinished = false;
      let startedAt = 0;
      let pausedState = false;

      function pickVoice() {
        if (!synth) return null;
        const voices = synth.getVoices ? synth.getVoices() : [];
        if (!voices || !voices.length) return null;
        const en = voices.filter((v) => v.lang && v.lang.toLowerCase().startsWith("en"));
        const pool = en.length ? en : voices;
        const preferred = [
          (v) => v.localService && /aria|jenny|guy|natural|samantha|zira|david/i.test(v.name),
          (v) => v.localService && /en-us/i.test(v.lang),
          (v) => /google us english|aria|jenny|samantha/i.test(v.name),
          (v) => /en-us|en-gb/i.test(v.lang),
        ];
        for (const test of preferred) {
          const hit = pool.find(test);
          if (hit) { cachedVoice = hit; return hit; }
        }
        cachedVoice = pool[0] || null;
        return cachedVoice;
      }

      const onVoicesChanged = () => { pickVoice(); };
      if (synth && typeof synth.addEventListener === "function") {
        synth.addEventListener("voiceschanged", onVoicesChanged);
      }
      pickVoice();

      function stop() {
        genId += 1;
        if (speakTimer) { clearTimeout(speakTimer); speakTimer = null; }
        activePhase = -1;
        utteranceStarted = false;
        utteranceFinished = false;
        startedAt = 0;
        pausedState = false;
        if (synth) {
          try { synth.cancel(); } catch (_) {}
        }
      }

      function speakPhase(phaseIdx, speed) {
        if (_voiceMuted || !synth || !scripts[phaseIdx]) return;
        const text = scripts[phaseIdx];
        genId += 1;
        const myGen = genId;
        if (speakTimer) { clearTimeout(speakTimer); speakTimer = null; }
        activePhase = phaseIdx;
        utteranceStarted = false;
        utteranceFinished = false;
        startedAt = 0;
        pausedState = false;
        try { synth.cancel(); } catch (_) {}

        speakTimer = window.setTimeout(() => {
          speakTimer = null;
          if (myGen !== genId || _voiceMuted || disposed) return;
          try {
            const u = new SpeechSynthesisUtterance(text);
            u.lang = "en-US";
            const v = cachedVoice || pickVoice();
            if (v) u.voice = v;
            u.rate = Math.max(0.75, Math.min(1.85, (speed || 1) * 1.04));
            u.pitch = 1.0;
            u.volume = 1.0;
            u.onstart = () => {
              if (myGen !== genId) return;
              utteranceStarted = true;
              startedAt = performance.now();
            };
            u.onend = () => {
              if (myGen !== genId) return;
              utteranceFinished = true;
            };
            u.onerror = () => {
              if (myGen !== genId) return;
              utteranceFinished = true;
            };
            synth.speak(u);
          } catch (_) {
            utteranceFinished = true;
          }
        }, 25);
      }

      function pause() {
        pausedState = true;
        if (speakTimer) { clearTimeout(speakTimer); speakTimer = null; }
        if (synth) {
          try {
            if (synth.speaking || (utteranceStarted && !utteranceFinished)) synth.pause();
          } catch (_) {}
        }
      }

      function resume(currentPhase, speed) {
        const wasPausedBefore = pausedState;
        pausedState = false;
        if (_voiceMuted || !synth) return;
        try {
          if (synth.paused || (wasPausedBefore && utteranceStarted && !utteranceFinished)) {
            synth.resume();
            return;
          }
        } catch (_) {}
        if (!synth.speaking && activePhase === currentPhase && !utteranceFinished) {
          speakPhase(currentPhase, speed);
        }
      }

      function isBusyForPhase(phaseIdx) {
        if (_voiceMuted || !synth || pausedState) return false;
        if (activePhase !== phaseIdx) return false;
        if (!utteranceStarted || utteranceFinished) return false;
        return performance.now() - startedAt < 6500;
      }

      function dispose() {
        stop();
        if (synth && typeof synth.removeEventListener === "function") {
          synth.removeEventListener("voiceschanged", onVoicesChanged);
        }
      }

      return {
        scripts,
        speakPhase,
        pause,
        resume,
        stop,
        isBusyForPhase,
        dispose,
        getState() {
          return { activePhase, utteranceStarted, utteranceFinished, muted: _voiceMuted, scripts };
        },
      };
    }

    const narrationScripts = buildReactionNarrationScripts();
    const narrator = createNarrationController(narrationScripts);
    _narrator = narrator;
    window.__chemvisionNarration = narrator;
    syncVoiceButton();

    function positionBondCylinder(cyl, posA, posB, rA, rB, perpOffset, baseRadius, radiusScale, lengthFrac, opacity) {
      if (_activeStyle === "space_filling" || opacity <= 0.015 || lengthFrac <= 0.015) {
        cyl.mesh.visible = false;
        cyl.mat.opacity = 0;
        return;
      }
      _vDir.subVectors(posB, posA);
      const rawDist = _vDir.length();
      if (rawDist < 0.05) {
        cyl.mesh.visible = false;
        return;
      }
      _vDir.multiplyScalar(1 / rawDist);
      const insetA = Math.min(rawDist * 0.35, rA * 0.65);
      const insetB = Math.min(rawDist * 0.35, rB * 0.65);
      _vStart.copy(posA).addScaledVector(_vDir, insetA);
      _vEnd.copy(posB).addScaledVector(_vDir, -insetB);
      const fullLen = _vStart.distanceTo(_vEnd);
      if (fullLen < 0.03) {
        cyl.mesh.visible = false;
        return;
      }
      const effLen = Math.max(0.02, fullLen * lengthFrac);
      _vPerp.crossVectors(_vDir, viewZVec);
      if (_vPerp.lengthSq() < 0.02) _vPerp.crossVectors(_vDir, upVec);
      if (_vPerp.lengthSq() < 0.001) _vPerp.set(1, 0, 0);
      _vPerp.normalize();

      _vMid.addVectors(_vStart, _vEnd).multiplyScalar(0.5).addScaledVector(_vPerp, perpOffset);
      const rad = Math.max(0.012, baseRadius * radiusScale);
      cyl.mesh.position.copy(_vMid);
      cyl.mesh.scale.set(rad, effLen, rad);
      cyl.mesh.quaternion.setFromUnitVectors(upVec, _vDir);
      cyl.mat.opacity = opacity;
      cyl.mesh.visible = true;
    }

    function setBondColorState(mat, highlightType, strength) {
      if (!_highlightBonds || highlightType === "normal" || strength <= 0.005) {
        mat.color.copy(_cBase);
        mat.emissive.setHex(0x000000);
        mat.emissiveIntensity = 0;
        return;
      }
      if (highlightType === "broken") {
        mat.color.copy(_cBase).lerp(_cBroken, strength);
        mat.emissive.setHex(0xff3b30);
        mat.emissiveIntensity = 0.52 * strength;
      } else if (highlightType === "formed") {
        mat.color.copy(_cBase).lerp(_cFormed, strength);
        mat.emissive.setHex(0x00c48f);
        mat.emissiveIntensity = 0.52 * strength;
      } else if (highlightType === "changed") {
        mat.color.copy(_cBase).lerp(_cChanged, strength);
        mat.emissive.setHex(0xe69100);
        mat.emissiveIntensity = 0.44 * strength;
      }
    }

    // Continuous reaction timeline state (t in [0, 1])
    let reactionT = 0;
    let targetT = null; // Smooth glide target when clicking steps / Prev / Next
    let animPlaying = false;
    let wasPaused = false;
    let animStage = 0;
    let lastUiStep = -1;
    let lastSpokenPhase = -1;
    let lastScrubDragMs = 0;
    const STAGE_LABELS = ["Step 1: Reactants", "Step 2: Transition & Bond Change", "Step 3: Product Formation", "Step 4: Final Products"];
    const STEP_TARGETS = [0.0, 0.32, 0.78, 1.0];

    function updateStagePill(text) {
      const el = $("stageStepPill");
      if (el) el.textContent = text;
    }

    function syncProgressBarDom(t, instant) {
      const fill = $("fill");
      const handle = $("handle");
      const pct = (clamp01(t) * 100).toFixed(2) + "%";
      if (fill) {
        fill.style.transition = instant ? "none" : "";
        fill.style.width = pct;
      }
      if (handle) {
        handle.style.transition = instant ? "none" : "";
        handle.style.left = pct;
      }
    }

    function narrationPhaseForT(t) {
      if (t < 0.18) return 0; // Phase 1: Reactants
      if (t < 0.42) return 1; // Phase 2: Bond Breaking
      if (t < 0.68) return 2; // Phase 3: Atom Rearrangement
      if (t < 0.88) return 3; // Phase 4: Bond Formation
      return 4;               // Phase 5: Final Products
    }

    function stageIndexForT(t) {
      if (t < 0.18) return 0;
      if (t < 0.68) return 1;
      if (t < 0.88) return 2;
      return 3;
    }

    function applyReactionProgress(t, syncUi) {
      reactionT = clamp01(t);
      const uBreak = smoothstep(0.18, 0.42, reactionT);
      const uMove = smootherstep(0.40, 0.70, reactionT);
      const uSettle = smoothstep(0.68, 0.88, reactionT);
      const arcWeight = 4 * uMove * (1 - uMove);

      const sBreak = clamp01((reactionT - 0.18) / 0.24);
      const sForm = clamp01((reactionT - 0.68) / 0.20);
      const breakGlow = Math.sin(clamp01((reactionT - 0.15) / 0.29) * Math.PI);
      const formGlow = Math.sin(clamp01((reactionT - 0.66) / 0.26) * Math.PI);
      const changeGlow = Math.sin(clamp01((reactionT - 0.18) / 0.72) * Math.PI);

      // 1. Update every atom position, opacity, soft aura glow, and reactive breaking/forming halos
      components.forEach((comp) => {
        if (comp.members.length === 1) {
          const ua = unifiedAtoms[comp.members[0]];
          _vTmp1.lerpVectors(ua.startPos, ua.breakPos, uBreak);
          _vTmp2.lerpVectors(ua.approachPos, ua.endPos, uSettle);
          ua.currentPos.lerpVectors(_vTmp1, _vTmp2, uMove).addScaledVector(comp.arcOffset, arcWeight);
        } else {
          _vTmp1.lerpVectors(comp.rawStartCenter, comp.breakCenter, uBreak);
          _vTmp2.lerpVectors(comp.approachCenter, comp.rawEndCenter, uSettle);
          _vCenter.lerpVectors(_vTmp1, _vTmp2, uMove).addScaledVector(comp.arcOffset, arcWeight);
          _qCur.copy(_qId).slerp(comp.qRel, uMove);
          comp.members.forEach((idx, k) => {
            const ua = unifiedAtoms[idx];
            _vTmp1.lerpVectors(comp.rawLocalStart[k], comp.breakLocal[k], uBreak);
            _vTmp2.lerpVectors(comp.approachLocalInStart[k], comp.rawLocalEndInStart[k], uSettle);
            ua.currentPos.lerpVectors(_vTmp1, _vTmp2, uMove).applyQuaternion(_qCur).add(_vCenter);
          });
        }
      });

      unifiedAtoms.forEach((ua) => {
        let opacity = 1;
        if (ua.kind === "reactant_only") opacity = 1 - smoothstep(0.22, 0.44, reactionT);
        else if (ua.kind === "product_only") opacity = smoothstep(0.64, 0.86, reactionT);
        ua.currentOpacity = opacity;
        ua.mesh.position.copy(ua.currentPos);
        ua.mat.opacity = opacity;
        ua.mesh.visible = opacity > 0.015;

        // Keep inspector metadata aligned with current reaction side
        const activeInfo = reactionT >= 0.5 && ua.mesh.userData.pAtomInfo
          ? ua.mesh.userData.pAtomInfo
          : (ua.mesh.userData.rAtomInfo || ua.mesh.userData.pAtomInfo);
        if (activeInfo) {
          ua.mesh.userData.atom = activeInfo.atom;
          ua.mesh.userData.role = activeInfo.role;
          ua.mesh.userData.moleculeName = activeInfo.moleculeName;
          ua.mesh.userData.moleculeFormula = activeInfo.moleculeFormula;
        }

        const curR = atomRadiusForStyle(ua);
        if (ua.auraSprite) {
          const isDarkCarbon = ua.meta.color === 0x1e252d;
          ua.auraSprite.position.copy(ua.currentPos);
          ua.auraSprite.scale.setScalar(curR * (_activeStyle === "stick" ? 3.4 : 2.85));
          ua.auraSprite.material.opacity = (isDarkCarbon ? 0.28 : 0.23) * opacity;
          ua.auraSprite.visible = opacity > 0.015;
        }
        if (ua.reactiveHaloSprite) {
          let haloStrength = 0;
          let haloHex = 0xff3b30;
          if (_highlightBonds) {
            if (ua.hasBrokenBond && breakGlow > 0.02) {
              haloStrength = breakGlow * 0.48;
              haloHex = 0xff3b30;
            } else if (ua.hasFormedBond && formGlow > 0.02) {
              haloStrength = formGlow * 0.46;
              haloHex = 0x10e89e;
            } else if (ua.hasChangedBond && changeGlow > 0.02) {
              haloStrength = changeGlow * 0.30;
              haloHex = 0xf5a623;
            }
          }
          const finalHaloOp = haloStrength * opacity;
          ua.reactiveHaloSprite.position.copy(ua.currentPos);
          ua.reactiveHaloSprite.scale.setScalar(curR * (2.65 + 0.25 * haloStrength));
          ua.reactiveHaloSprite.material.color.setHex(haloHex);
          ua.reactiveHaloSprite.material.opacity = finalHaloOp;
          ua.reactiveHaloSprite.visible = finalHaloOp > 0.015 && _activeStyle !== "stick";
        }
      });

      syncInSphereAtomLabels();

      // 2. Update every chemical bond dynamically (stretching/breaking, intact tracking, order change, growing/forming)
      animatedBonds.forEach((b) => {
        const atomA = unifiedAtoms[b.uA];
        const atomB = unifiedAtoms[b.uB];
        const pairOpacity = Math.min(atomA.currentOpacity, atomB.currentOpacity);
        const rA = atomRadiusForStyle(atomA);
        const rB = atomRadiusForStyle(atomB);

        if (b.kind === "broken") {
          const offsets = bondOffsetsForCount(b.rCount);
          const baseR = bondBaseRadiusForCount(b.rCount);
          const radiusScale = THREE.MathUtils.lerp(1.0, 0.22, sBreak * sBreak);
          const opacity = pairOpacity * (1.0 - smoothstep(0.36, 0.96, sBreak));
          b.cyls.forEach((cyl, i) => {
            setBondColorState(cyl.mat, "broken", breakGlow);
            positionBondCylinder(cyl, atomA.currentPos, atomB.currentPos, rA, rB, offsets[i], baseR, radiusScale, 1.0, opacity);
          });
        } else if (b.kind === "formed") {
          const offsets = bondOffsetsForCount(b.pCount);
          const baseR = bondBaseRadiusForCount(b.pCount);
          const grow = smoothstep(0.0, 0.88, sForm);
          const lengthFrac = THREE.MathUtils.lerp(0.10, 1.0, grow);
          const radiusScale = THREE.MathUtils.lerp(0.25, 1.0, grow);
          const opacity = pairOpacity * smoothstep(0.0, 0.65, sForm);
          b.cyls.forEach((cyl, i) => {
            setBondColorState(cyl.mat, "formed", formGlow);
            positionBondCylinder(cyl, atomA.currentPos, atomB.currentPos, rA, rB, offsets[i], baseR, radiusScale, lengthFrac, opacity);
          });
        } else if (b.kind === "preserved") {
          const offsets = bondOffsetsForCount(b.rCount);
          const baseR = bondBaseRadiusForCount(b.rCount);
          b.cyls.forEach((cyl, i) => {
            setBondColorState(cyl.mat, "normal", 0);
            positionBondCylinder(cyl, atomA.currentPos, atomB.currentPos, rA, rB, offsets[i], baseR, 1.0, 1.0, pairOpacity);
          });
        } else if (b.kind === "changed") {
          const minCount = Math.min(b.rCount, b.pCount);
          const rOffsets = bondOffsetsForCount(b.rCount);
          const pOffsets = bondOffsetsForCount(b.pCount);
          const rBaseR = bondBaseRadiusForCount(b.rCount);
          const pBaseR = bondBaseRadiusForCount(b.pCount);
          const uMorph = smoothstep(0.26, 0.78, reactionT);
          b.cyls.forEach((cyl, i) => {
            setBondColorState(cyl.mat, "changed", changeGlow);
            if (i < minCount) {
              const off = THREE.MathUtils.lerp(rOffsets[i], pOffsets[i], uMorph);
              const baseR = THREE.MathUtils.lerp(rBaseR, pBaseR, uMorph);
              positionBondCylinder(cyl, atomA.currentPos, atomB.currentPos, rA, rB, off, baseR, 1.0, 1.0, pairOpacity);
            } else if (b.rCount > b.pCount) {
              const radiusScale = THREE.MathUtils.lerp(1.0, 0.22, sBreak * sBreak);
              const opacity = pairOpacity * (1.0 - smoothstep(0.32, 0.94, sBreak));
              positionBondCylinder(cyl, atomA.currentPos, atomB.currentPos, rA, rB, rOffsets[i], rBaseR, radiusScale, 1.0, opacity);
            } else {
              const grow = smoothstep(0.0, 0.88, sForm);
              const lengthFrac = THREE.MathUtils.lerp(0.12, 1.0, grow);
              const radiusScale = THREE.MathUtils.lerp(0.25, 1.0, grow);
              const opacity = pairOpacity * smoothstep(0.0, 0.65, sForm);
              positionBondCylinder(cyl, atomA.currentPos, atomB.currentPos, rA, rB, pOffsets[i], pBaseR, radiusScale, lengthFrac, opacity);
            }
          });
        }
      });

      // 3. Update ionic electrostatic dashed lines
      animatedIonicLines.forEach((il) => {
        const atomA = unifiedAtoms[il.uA];
        const atomB = unifiedAtoms[il.uB];
        const posAttr = il.geo.attributes.position;
        posAttr.setXYZ(0, atomA.currentPos.x, atomA.currentPos.y, atomA.currentPos.z);
        posAttr.setXYZ(1, atomB.currentPos.x, atomB.currentPos.y, atomB.currentPos.z);
        posAttr.needsUpdate = true;
        il.line.computeLineDistances();
        let op = 0.75;
        if (il.kind === "broken") op = 0.75 * (1 - smoothstep(0.18, 0.42, reactionT));
        else if (il.kind === "formed") op = 0.75 * smoothstep(0.68, 0.88, reactionT);
        il.mat.opacity = op;
        il.line.visible = op > 0.02;
      });

      // 4. Preserve molecule name/formula captions directly underneath each molecule
      const rCaptionOpacity = 1 - smoothstep(0.30, 0.48, reactionT);
      const pCaptionOpacity = smoothstep(0.62, 0.78, reactionT);
      rSide.captions.forEach(({ sprite }) => {
        sprite.material.opacity = rCaptionOpacity;
        sprite.visible = _labelsVisible && rCaptionOpacity > 0.015;
      });
      pSide.captions.forEach(({ sprite }) => {
        sprite.material.opacity = pCaptionOpacity;
        sprite.visible = _labelsVisible && pCaptionOpacity > 0.015;
      });

      // 5. Update stage pill & optionally sync timeline progress / right-hand Steps panel
      animStage = stageIndexForT(reactionT);
      updateStagePill(STAGE_LABELS[animStage]);
      if (syncUi) {
        if (typeof window.__goToStep === "function" && window.__stepCount > 1) {
          const uiStep = Math.round((animStage / 3) * (window.__stepCount - 1));
          if (uiStep !== lastUiStep) {
            lastUiStep = uiStep;
            window.__goToStep(uiStep, false);
          }
        }
        syncProgressBarDom(reactionT, true);
      }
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

    // Smooth continuous timeline scrubbing when dragging the progress track
    const trackEl = $("track");
    let scrubbingTrack = false;
    let scrubMoved = false;
    let scrubStartX = 0;
    const scrubToClientX = (clientX) => {
      if (!trackEl) return;
      const r = trackEl.getBoundingClientRect();
      if (!r.width) return;
      const pct = clamp01((clientX - r.left) / r.width);
      animPlaying = false;
      wasPaused = false;
      targetT = null;
      lastSpokenPhase = -1;
      narrator.stop();
      const playIcon = $("playIcon");
      if (playIcon) playIcon.innerHTML = '<path d="M8 5v14l11-7z"/>';
      applyReactionProgress(pct, true);
    };
    const onTrackDown = (e) => {
      scrubbingTrack = true;
      scrubMoved = false;
      scrubStartX = e.clientX;
      if (trackEl.setPointerCapture) {
        try { trackEl.setPointerCapture(e.pointerId); } catch (_) {}
      }
      scrubToClientX(e.clientX);
    };
    const onTrackMove = (e) => {
      if (!scrubbingTrack) return;
      if (Math.abs(e.clientX - scrubStartX) > 3) scrubMoved = true;
      scrubToClientX(e.clientX);
    };
    const onTrackUp = () => {
      if (!scrubbingTrack) return;
      scrubbingTrack = false;
      lastScrubDragMs = performance.now();
    };
    if (trackEl) {
      trackEl.addEventListener("pointerdown", onTrackDown);
      trackEl.addEventListener("pointermove", onTrackMove);
      trackEl.addEventListener("pointerup", onTrackUp);
      trackEl.addEventListener("pointercancel", onTrackUp);
    }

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
        applyReactionProgress(reactionT, false);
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
        applyReactionProgress(reactionT, false);
      };
    }
    if (btnFull && stageWrap) {
      btnFull.onclick = () =>
        !document.fullscreenElement
          ? stageWrap.requestFullscreen?.()
          : document.exitFullscreen?.();
    }

    window.__setReactionStage = (stepIdx, totalSteps) => {
      // Ignore synthetic trailing click right after continuous drag-scrubbing
      if (performance.now() - lastScrubDragMs < 250) {
        syncProgressBarDom(reactionT, true);
        return;
      }
      animPlaying = false;
      wasPaused = false;
      lastSpokenPhase = -1;
      narrator.stop();
      const playIcon = $("playIcon");
      if (playIcon) playIcon.innerHTML = '<path d="M8 5v14l11-7z"/>';
      const mapped = totalSteps > 1 ? Math.round((stepIdx / (totalSteps - 1)) * 3) : 0;
      const clamped = Math.max(0, Math.min(3, mapped));
      lastUiStep = stepIdx;
      targetT = STEP_TARGETS[clamped];
      syncProgressBarDom(targetT, false);
    };

    _animState = {
      play() {
        if (animPlaying) return;
        targetT = null;
        if (reactionT >= 0.995) {
          lastUiStep = -1;
          lastSpokenPhase = -1;
          wasPaused = false;
          narrator.stop();
          applyReactionProgress(0, true);
        }
        animPlaying = true;
        const p = narrationPhaseForT(reactionT);
        if (wasPaused) {
          wasPaused = false;
          narrator.resume(p, window.__animSpeed || 1);
          if (p !== lastSpokenPhase) {
            lastSpokenPhase = p;
            narrator.speakPhase(p, window.__animSpeed || 1);
          }
        } else {
          lastSpokenPhase = p;
          narrator.speakPhase(p, window.__animSpeed || 1);
        }
      },
      pause() {
        animPlaying = false;
        wasPaused = true;
        targetT = null;
        narrator.pause();
      },
      replay() {
        animPlaying = false;
        wasPaused = false;
        targetT = null;
        lastUiStep = 0;
        lastSpokenPhase = -1;
        narrator.stop();
        applyReactionProgress(0, false);
        if (typeof window.__goToStep === "function") window.__goToStep(0, false);
        syncProgressBarDom(0, true);
      },
      speakCurrentPhase() {
        if (!animPlaying) return;
        const p = narrationPhaseForT(reactionT);
        lastSpokenPhase = p;
        narrator.speakPhase(p, window.__animSpeed || 1);
      },
      isPlaying() { return animPlaying; },
    };

    applyMolecularStyle(_activeStyle);
    applyReactionProgress(0, false);
    syncProgressBarDom(0, true);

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
    const onBeforeUnload = () => { narrator.stop(); };
    window.addEventListener("resize", resize);
    window.addEventListener("beforeunload", onBeforeUnload);
    document.addEventListener("fullscreenchange", onFullscreen);
    resize();

    const FULL_DURATION_SEC = 15.0; // Natural pacing synchronized with 5-phase teacher narration at 1x speed
    let rafId = 0;
    let disposed = false;
    let lastFrameMs = performance.now();
    function loop(nowMs) {
      if (disposed) return;
      rafId = requestAnimationFrame(loop);
      const now = typeof nowMs === "number" ? nowMs : performance.now();
      const dt = Math.min(0.12, Math.max(0.001, (now - lastFrameMs) / 1000));
      lastFrameMs = now;

      if (animPlaying) {
        const curPhase = narrationPhaseForT(reactionT);
        if (curPhase !== lastSpokenPhase) {
          lastSpokenPhase = curPhase;
          narrator.speakPhase(curPhase, window.__animSpeed || 1);
        }
        let nextT = reactionT + (dt / FULL_DURATION_SEC) * (window.__animSpeed || 1);
        // Keep phase transition locked cleanly to active spoken narration (never cuts off mid-sentence)
        if (curPhase < 4 && nextT >= PHASE_BOUNDS[curPhase][1] - 0.003 && narrator.isBusyForPhase(curPhase)) {
          nextT = Math.min(nextT, PHASE_BOUNDS[curPhase][1] - 0.003);
        }
        if (nextT >= 1) {
          if (lastSpokenPhase !== 4) {
            lastSpokenPhase = 4;
            narrator.speakPhase(4, window.__animSpeed || 1);
          }
          applyReactionProgress(1, true);
          animPlaying = false;
          wasPaused = false;
          const icon = $("playIcon");
          if (icon) icon.innerHTML = '<path d="M8 5v14l11-7z"/>';
        } else {
          applyReactionProgress(nextT, true);
        }
      } else if (targetT !== null) {
        const diff = targetT - reactionT;
        if (Math.abs(diff) < 0.003) {
          const finalT = targetT;
          targetT = null;
          applyReactionProgress(finalT, false);
          syncProgressBarDom(finalT, true);
        } else {
          const stepT = reactionT + diff * Math.min(1, dt * 8.5);
          applyReactionProgress(stepT, false);
          syncProgressBarDom(stepT, true);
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
      if (floorGroup) floorGroup.rotation.y = cy * 0.42;

      syncInSphereAtomLabels();

      if (selectedAtomMesh && selectionHalo.visible) {
        const wp = new THREE.Vector3();
        selectedAtomMesh.getWorldPosition(wp);
        selectionHalo.position.copy(wp);
        selectionHalo.lookAt(camera.position);
      }

      renderer.render(scene, camera);
    }
    loop(performance.now());

    _exportSnapshot = () => {
      const slug = (_currentReaction && (_currentReaction.reaction_id || _currentReaction.reaction_name) || "reaction")
        .toLowerCase()
        .replace(/[^a-z0-9]+/g, "_");
      if (studio) studio.exportCanvasPng(renderer, scene, camera, `chemvision_${slug}.png`);
    };

    _sceneCleanup = () => {
      disposed = true;
      _exportSnapshot = null;
      narrator.dispose();
      if (_narrator === narrator) _narrator = null;
      cancelAnimationFrame(rafId);
      window.removeEventListener("resize", resize);
      window.removeEventListener("beforeunload", onBeforeUnload);
      document.removeEventListener("fullscreenchange", onFullscreen);
      if (trackEl) {
        trackEl.removeEventListener("pointerdown", onTrackDown);
        trackEl.removeEventListener("pointermove", onTrackMove);
        trackEl.removeEventListener("pointerup", onTrackUp);
        trackEl.removeEventListener("pointercancel", onTrackUp);
      }
      if (envBundle && typeof envBundle.dispose === "function") envBundle.dispose();
      if (atomGlowTex) atomGlowTex.dispose();
      if (reactiveHaloTex) reactiveHaloTex.dispose();
      if (floorGlowTex) floorGlowTex.dispose();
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
  const btnVoice = $("btnVoice");
  const playIcon = $("playIcon");

  if (btnVoice) {
    syncVoiceButton();
    btnVoice.addEventListener("click", () => {
      _voiceMuted = !_voiceMuted;
      syncVoiceButton();
      if (_voiceMuted) {
        if (_narrator) _narrator.stop();
      } else if (_animState && _animState.isPlaying()) {
        _animState.speakCurrentPhase();
      }
    });
  }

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
