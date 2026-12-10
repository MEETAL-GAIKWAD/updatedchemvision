/**
 * ChemVision AI — Shared Glossy PBR Three.js Studio Helper (r128 compatible)
 *
 * Uses a dark laboratory light-tent dome with focused white softboxes so:
 *  - Every element keeps its rich, unmistakable CPK base color (no white/pastel washout)
 *  - Clearcoat spheres catch crisp, gleaming studio specular highlights
 *  - Bonds remain sleek satin silver-slate with clear contrast against C, O, N, and H
 */
(function () {
  function applyStudioRenderer(THREE, renderer) {
    renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
    if (THREE.ACESFilmicToneMapping !== undefined) {
      renderer.toneMapping = THREE.ACESFilmicToneMapping;
      renderer.toneMappingExposure = 0.98;
    }
    if (THREE.sRGBEncoding !== undefined && "outputEncoding" in renderer) {
      renderer.outputEncoding = THREE.sRGBEncoding;
    }
  }

  function createStudioEnvMap(THREE, renderer) {
    try {
      const canvas = document.createElement("canvas");
      canvas.width = 512;
      canvas.height = 256;
      const ctx = canvas.getContext("2d");
      if (!ctx) return { envMap: null, dispose() {} };

      // Dark product-photography studio tent so saturated CPK colors stay rich and vivid
      const grad = ctx.createLinearGradient(0, 0, 0, 256);
      grad.addColorStop(0.0, "#1c2832");
      grad.addColorStop(0.35, "#111920");
      grad.addColorStop(0.65, "#0b1116");
      grad.addColorStop(1.0, "#070b0e");
      ctx.fillStyle = grad;
      ctx.fillRect(0, 0, 512, 256);

      // Focused overhead & side studio softboxes for crisp glossy clearcoat specular gleams
      const drawSoftbox = (x, y, w, h, color) => {
        const g = ctx.createRadialGradient(
          x + w / 2, y + h / 2, Math.min(w, h) * 0.1,
          x + w / 2, y + h / 2, Math.max(w, h) * 0.58
        );
        g.addColorStop(0.0, color);
        g.addColorStop(0.6, color);
        g.addColorStop(1.0, "rgba(0,0,0,0)");
        ctx.fillStyle = g;
        ctx.fillRect(x - 16, y - 16, w + 32, h + 32);
      };

      drawSoftbox(88, 22, 118, 34, "rgba(255, 255, 255, 0.96)");
      drawSoftbox(336, 44, 86, 26, "rgba(220, 242, 255, 0.72)");
      drawSoftbox(214, 152, 92, 18, "rgba(64, 224, 178, 0.34)");

      const tex = new THREE.CanvasTexture(canvas);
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
        return {
          envMap: rt.texture,
          dispose() {
            rt.dispose();
          },
        };
      }
      return {
        envMap: tex,
        dispose() {
          tex.dispose();
        },
      };
    } catch (_) {
      return { envMap: null, dispose() {} };
    }
  }

  function addStudioLights(THREE, scene) {
    // Balanced 3-point + hemisphere studio rig: crisp shading gradient, never overexposed
    const hemi = new THREE.HemisphereLight(0xf2f7ff, 0x16222a, 0.42);
    scene.add(hemi);

    const key = new THREE.DirectionalLight(0xffffff, 0.96);
    key.position.set(-5, 7.5, 9);
    scene.add(key);

    const fill = new THREE.DirectionalLight(0xd4ebff, 0.30);
    fill.position.set(7, 1.5, 5);
    scene.add(fill);

    const rim = new THREE.DirectionalLight(0x40e0b2, 0.34);
    rim.position.set(4.5, -3.5, -7.5);
    scene.add(rim);
  }

  function createAtomMaterial(THREE, colorHex, envMap, opts) {
    const cfg = opts || {};
    const isLight =
      colorHex === 0xf2f6fa ||
      colorHex === 0xf5f7f8 ||
      colorHex === 0xeef3f5 ||
      colorHex === 0xffffff;
    const isDark = colorHex === 0x1e252d || colorHex === 0x223847 || colorHex === 0x234457 || colorHex === 0x343a40;

    if (typeof THREE.MeshPhysicalMaterial === "function") {
      return new THREE.MeshPhysicalMaterial({
        color: colorHex,
        roughness: isLight ? 0.24 : isDark ? 0.22 : 0.26,
        metalness: isDark ? 0.14 : 0.02,
        clearcoat: 1.0,
        clearcoatRoughness: 0.06,
        reflectivity: 0.90,
        envMap: envMap || null,
        envMapIntensity: isLight ? 0.55 : isDark ? 0.92 : 0.58,
        emissive: cfg.emissive !== undefined ? cfg.emissive : 0x000000,
        emissiveIntensity: cfg.emissiveIntensity !== undefined ? cfg.emissiveIntensity : 0,
        transparent: Boolean(cfg.transparent),
        opacity: cfg.opacity !== undefined ? cfg.opacity : 1,
      });
    }
    return new THREE.MeshPhongMaterial({
      color: colorHex,
      specular: 0xffffff,
      shininess: 130,
      emissive: cfg.emissive !== undefined ? cfg.emissive : 0x000000,
      emissiveIntensity: cfg.emissiveIntensity !== undefined ? cfg.emissiveIntensity : 0,
      transparent: Boolean(cfg.transparent),
      opacity: cfg.opacity !== undefined ? cfg.opacity : 1,
    });
  }

  function createBondMaterial(THREE, envMap, opts) {
    const cfg = opts || {};
    if (typeof THREE.MeshPhysicalMaterial === "function") {
      return new THREE.MeshPhysicalMaterial({
        color: cfg.color !== undefined ? cfg.color : 0x9aaab6,
        roughness: 0.28,
        metalness: 0.30,
        clearcoat: 0.65,
        clearcoatRoughness: 0.12,
        reflectivity: 0.85,
        envMap: envMap || null,
        envMapIntensity: 0.72,
        emissive: cfg.emissive !== undefined ? cfg.emissive : 0x000000,
        emissiveIntensity: cfg.emissiveIntensity !== undefined ? cfg.emissiveIntensity : 0,
        transparent: Boolean(cfg.transparent),
        opacity: cfg.opacity !== undefined ? cfg.opacity : 1,
      });
    }
    return new THREE.MeshPhongMaterial({
      color: cfg.color !== undefined ? cfg.color : 0x9aaab6,
      specular: 0xffffff,
      shininess: 100,
      transparent: Boolean(cfg.transparent),
      opacity: cfg.opacity !== undefined ? cfg.opacity : 1,
    });
  }

  function createCrispLabelSprite(THREE, renderer, text, opts) {
    const cfg = opts || {};
    const labelCanvas = document.createElement("canvas");
    const isCaption = Boolean(cfg.caption);
    labelCanvas.width = isCaption ? 512 : 256;
    labelCanvas.height = isCaption ? 128 : 160;
    const ctx = labelCanvas.getContext("2d");
    if (!ctx) return null;

    if (isCaption) {
      ctx.fillStyle = "rgba(8, 22, 26, 0.86)";
      ctx.strokeStyle = cfg.borderColor || "rgba(0, 196, 143, 0.55)";
      ctx.lineWidth = 4;
      ctx.beginPath();
      if (ctx.roundRect) ctx.roundRect(10, 16, 492, 96, 28);
      else ctx.rect(10, 16, 492, 96);
      ctx.fill();
      ctx.stroke();

      const txt = String(text || "");
      let fontSize = 40;
      ctx.font = `700 ${fontSize}px Inter, Arial, sans-serif`;
      while (fontSize > 24 && ctx.measureText(txt).width > 448) {
        fontSize -= 2;
        ctx.font = `700 ${fontSize}px Inter, Arial, sans-serif`;
      }
      ctx.fillStyle = "#ecfbf6";
      ctx.textAlign = "center";
      ctx.textBaseline = "middle";
      ctx.fillText(txt, 256, 65, 452);
    } else {
      ctx.fillStyle = "rgba(10, 20, 26, 0.84)";
      ctx.strokeStyle = "rgba(255, 255, 255, 0.34)";
      ctx.lineWidth = 5;
      ctx.beginPath();
      if (ctx.roundRect) ctx.roundRect(24, 18, 208, 124, 34);
      else ctx.rect(24, 18, 208, 124);
      ctx.fill();
      ctx.stroke();

      ctx.fillStyle = "#f7fcfb";
      ctx.font = "800 80px Inter, Arial, sans-serif";
      ctx.textAlign = "center";
      ctx.textBaseline = "middle";
      ctx.fillText(text || "?", 128, 82);
    }

    const tex = new THREE.CanvasTexture(labelCanvas);
    if (THREE.sRGBEncoding !== undefined && "encoding" in tex) {
      tex.encoding = THREE.sRGBEncoding;
    } else if (THREE.SRGBColorSpace) {
      tex.colorSpace = THREE.SRGBColorSpace;
    }
    if (renderer && renderer.capabilities && typeof renderer.capabilities.getMaxAnisotropy === "function") {
      tex.anisotropy = Math.min(8, renderer.capabilities.getMaxAnisotropy());
    }

    const sprite = new THREE.Sprite(
      new THREE.SpriteMaterial({
        map: tex,
        transparent: true,
        depthTest: false,
        sizeAttenuation: true,
      })
    );
    if (isCaption) {
      const len = String(text || "").length;
      sprite.scale.set(Math.min(2.6, Math.max(1.35, len * 0.16 + 0.65)), 0.44, 1);
      sprite.renderOrder = 11;
    } else {
      const len = String(text || "").length;
      sprite.scale.set(len > 2 ? 0.66 : len > 1 ? 0.56 : 0.42, 0.30, 1);
      sprite.renderOrder = 10;
    }
    return sprite;
  }

  function exportCanvasPng(renderer, scene, camera, filename) {
    if (!renderer || !scene || !camera) return false;
    renderer.render(scene, camera);
    const dataUrl = renderer.domElement.toDataURL("image/png");
    const link = document.createElement("a");
    link.href = dataUrl;
    link.download = filename || "chemvision-3d-molecule.png";
    document.body.appendChild(link);
    link.click();
    link.remove();
    return true;
  }

  window.ChemVisionThreeStudio = {
    applyStudioRenderer,
    createStudioEnvMap,
    addStudioLights,
    createAtomMaterial,
    createBondMaterial,
    createCrispLabelSprite,
    exportCanvasPng,
  };
})();
