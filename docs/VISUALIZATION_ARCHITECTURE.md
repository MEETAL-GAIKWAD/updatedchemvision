# ChemVision AI — 3D Visualization Architecture

## 1. Backend RDKit Pipeline (`backend/chemistry/molecular_3d.py` & `backend/app/services/molecule_service.py`)

For every reactant and product SMILES:
1. **Parsing & Canonicalization**: `Chem.MolFromSmiles` + `Chem.MolToSmiles(mol, canonical=True)`.
2. **Explicit Hydrogens**: `Chem.AddHs(mol)` so C–H, O–H, and N–H geometries are rendered accurately.
3. **3D Conformer Embedding**: `AllChem.ETKDGv3()` (`randomSeed=0xC0FFEE`), with `useRandomCoords=True` fallback if needed. Failed embeddings raise `ValueError` rather than fabricating coordinates.
4. **Force-Field Geometry Optimization**: Runs `AllChem.MMFFOptimizeMolecule(..., maxIters=250)` when MMFF94 parameters cover all atoms, else `AllChem.UFFOptimizeMolecule(..., maxIters=250)`.
5. **Ionic / Multi-Fragment Separation**: `_separate_ionic_fragments()` detects disconnected fragments (e.g. `[Na+].[Cl-]`, `[Na+].[OH-]`) and spaces them cleanly (`2.6 Å`) while emitting `ionic_interactions` pairs (`IONIC`).
6. **Origin Centering, 2D Coords & RDKit 2D SVGs**: Centers 3D conformers at `(0, 0, 0)`, computes 2D depiction coordinates (`rdDepictor.Compute2DCoords`), and renders clean publication-style skeletal 2D SVG structures (`smiles_to_2d_svg` via `rdMolDraw2D.MolDraw2DSVG`, transparent background, crisp dark-ink stroke) included as `svg_2d` in every `molecule_to_3d_record()` payload.
7. **Bond Transformation Analysis (`bond_analyzer.py`)**: Computes broken bonds, formed bonds, bond-order changes, participating atoms, and 4-stage educational mechanism steps.

## 2. Frontend Studio-Lit PBR Three.js Renderer (`js/three-studio.js`, `visualizer.html`, `js/visualizer-page.js`, `studio.html`, `js/studio-page.js`, `home.html`, `signup.html`)

- **Shared PBR Lighting & Environment Module (`js/three-studio.js` → `window.ChemVisionThreeStudio`)**:
  - **Renderer Setup (`applyStudioRenderer`)**: Three.js `r128` `WebGLRenderer` (`antialias: true`, `preserveDrawingBuffer: true` for PNG export) configured with `THREE.ACESFilmicToneMapping`, `toneMappingExposure: 0.98`, `THREE.sRGBEncoding`, and crisp `Math.min(window.devicePixelRatio, 2)`.
  - **Procedural Dark Studio Softbox Reflection (`createStudioEnvMap`)**: Builds a dark product-photography studio tent with focused overhead/side white softboxes and a subtle teal lower rim via `THREE.PMREMGenerator`, preserving vivid, saturated CPK element colors (zero pastel washout) while giving clearcoat spheres sharp specular gleams with zero external HDR downloads.
  - **4-Light Studio Rig (`addStudioLights`)**: Balanced hemisphere fill, warm-white key directional light, cool-sky fill directional light, and emerald-teal rim light.
  - **Glossy Clearcoat Materials (`createAtomMaterial`, `createBondMaterial`)**: `THREE.MeshPhysicalMaterial` with `clearcoat: 1.0`, `clearcoatRoughness: 0.06`, tuned roughness/metalness, and shared `envMap` reflections paired with satin metallic-slate bond rods (`#9aaab6`).
  - **High-Resolution Geometry, Crisp Labels & Formula Captions**: Smooth `SphereGeometry(1, 64, 48)` atom spheres, `CylinderGeometry(..., 28)` bond rods, high-DPI `256×160` element badges, and auto-sized molecule name/formula captions (`createCrispLabelSprite`).
  - **PNG Snapshot Export (`exportCanvasPng`)**: Composites the WebGL canvas onto a themed high-res canvas and downloads clean PNG snapshots from both the Reaction Visualizer (`#btnSnapshot`) and Molecular Studio (`#vpSnapshot`).
- **CPK Atom Spheres, Stoichiometry & Multi-Order Bonds**:
  - Vivid high-contrast CPK colors (obsidian graphite C `#1e252d`, crimson red O `#d61a1a`, pearl white H `#f2f6fa`, royal blue N `#2563eb`, emerald Cl `#16a34a`, golden S `#eab308`, violet Na `#7c4dff`, plus F, Br, P, I) and covalent/vdW radii.
  - Camera-plane parallel separation for double (`=`) and triple (`≡`) bonds so `O=C=O`, `O=O`, `C=C`, and `N≡N` always display unmistakable parallel rods; dashed cyan lines (`THREE.LineDashedMaterial`) for ionic pairs (`Na⁺···Cl⁻`).
  - Renders stoichiometric molecule multiplicity (up to 3 copies, e.g., `CH4 + 2 O2 → CO2 + 2 H2O`) with bounding-box-aware side-by-side horizontal layouts for single-side steps, dual-side columns for full/transition views, and dynamic per-stage auto-fit camera framing (`computeFitForVisible`) keeping all molecules clear of top/bottom HUD overlays.
  - Zero-bond ionic species (`NaCl`, `Br⁻`, `OH⁻`) are explicitly supported (`atoms.length > 0`).
- **Interactive Controls & Companion Views**:
  - Left-drag rotate, right-drag / Shift-drag pan, scroll zoom, Reset, Fit, Fullscreen, Labels on/off, PNG Snapshot, and JSON Analysis Report export (`#btnExportReport`).
  - Molecular style switcher in both Visualizer and Molecular Studio: **Ball & Stick**, **Space-Filling (vdW)**, **Stick**.
  - **RDKit 2D Skeletal Structures**: Rendered alongside the 3D scene in `visualizer.html` (`#structures2DCard` reactant → product flow) and `studio.html` (`#mol2DWrap` 2D depiction card alongside full cheminformatics descriptors: Exact Mass, Rings, HBD/HBA, Rotatable Bonds).
  - **Faster R-CNN Region Overlay (`visualizer.html`)**: For uploaded reaction images, `#cvOverlayCard` / `#cvOverlayCanvas` draws localized `structure` (emerald) and `text` (amber) bounding boxes directly over the authenticated image with an interactive Show/Hide toggle (`#btnToggleCvBoxes`), clearly labeled as region localization only (not SMILES extraction).
  - **Atom Click Inspector**: Raycasting highlights the selected atom with a 3D halo ring and shows element, charge, molecule role, reactive-center status, and `[x, y, z]` Å coordinates.
  - **Reactive Bond Highlighting & Pulse**: Colors broken bonds (red), formed bonds (emerald), and bond-order changes (amber) with a subtle sinusoidal emissive pulse during reaction transition stages.
  - **Synced 4-Stage Animation**: Play, Pause, Restart, Prev Step, Next Step, timeline scrubber, and `0.5× / 1× / 1.5× / 2×` speed multiplier. Explicitly notes that stage interpolation is educational and not a quantum trajectory.
- **Resource Lifecycle**: `renderMoleculeScene()` invokes `_sceneCleanup()` to cancel previous `requestAnimationFrame` loops, remove window/fullscreen listeners, and dispose geometries, materials, textures, PMREM `envBundle` render targets, and WebGL contexts before creating a new scene (e.g., on OCR re-analysis).
