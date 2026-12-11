(function () {
  const isLocalHost =
    window.location.protocol === "file:" ||
    window.location.hostname === "localhost" ||
    window.location.hostname === "127.0.0.1" ||
    window.location.hostname === "[::1]" ||
    window.location.hostname === "::1";

  function normalizeBase(url) {
    return String(url || "").trim().replace(/\/+$/, "");
  }

  let resolvedApiBase = normalizeBase(
    localStorage.getItem("chemvision_api_base") ||
      window.CHEMVISION_API_BASE ||
      (isLocalHost ? "http://127.0.0.1:8000" : window.location.origin)
  );
  let verifiedLocalBase = !isLocalHost;
  let resolvingPromise = null;

  async function probeChemVisionHealth(baseUrl) {
    const clean = normalizeBase(baseUrl);
    if (!clean) return false;
    const ctrl = new AbortController();
    const timer = window.setTimeout(() => ctrl.abort(), 2000);
    try {
      const res = await fetch(`${clean}/health`, {
        method: "GET",
        signal: ctrl.signal,
        cache: "no-store",
      });
      if (!res.ok) return false;
      const body = await res.json().catch(() => null);
      // ChemVision AI /health returns {"status": "ok", "database": "available"}
      return Boolean(body && body.status === "ok" && body.database === "available");
    } catch (_) {
      return false;
    } finally {
      window.clearTimeout(timer);
    }
  }

  function localApiCandidates() {
    const list = [];
    const add = (u) => {
      const c = normalizeBase(u);
      if (c && !list.includes(c)) list.push(c);
    };
    if (window.CHEMVISION_API_BASE) add(window.CHEMVISION_API_BASE);
    const stored = localStorage.getItem("chemvision_api_base");
    if (stored) add(stored);
    if (window.location.protocol !== "file:") add(window.location.origin);
    add("http://127.0.0.1:8000");
    add("http://127.0.0.1:8001");
    add("http://localhost:8000");
    add("http://localhost:8001");
    return list;
  }

  async function ensureApiBase(forceReprobe = false) {
    if (!isLocalHost) return resolvedApiBase;
    if (verifiedLocalBase && !forceReprobe) return resolvedApiBase;
    if (resolvingPromise && !forceReprobe) return resolvingPromise;

    resolvingPromise = (async () => {
      const candidates = localApiCandidates();
      for (const candidate of candidates) {
        if (await probeChemVisionHealth(candidate)) {
          resolvedApiBase = candidate;
          verifiedLocalBase = true;
          const stored = normalizeBase(localStorage.getItem("chemvision_api_base"));
          if (stored && stored !== candidate) {
            localStorage.removeItem("chemvision_api_base");
          }
          resolvingPromise = null;
          return resolvedApiBase;
        }
      }
      resolvingPromise = null;
      return resolvedApiBase;
    })();
    return resolvingPromise;
  }

  const TOKEN_KEY = "chemvision_token";
  const USER_KEY = "chemvision_user";

  function token() {
    return localStorage.getItem(TOKEN_KEY);
  }

  function saveSession(data) {
    if (data && data.access_token) {
      localStorage.setItem(TOKEN_KEY, data.access_token);
    }
    if (data && data.user) {
      localStorage.setItem(USER_KEY, JSON.stringify(data.user));
    }
  }

  function clearSession() {
    localStorage.removeItem(TOKEN_KEY);
    localStorage.removeItem(USER_KEY);
  }

  function cachedUser() {
    try {
      return JSON.parse(localStorage.getItem(USER_KEY) || "null");
    } catch (_error) {
      return null;
    }
  }

  async function request(path, options = {}) {
    const base = await ensureApiBase(false);
    const headers = new Headers(options.headers || {});
    const body = options.body;
    if (body && !(body instanceof FormData) && !headers.has("Content-Type")) {
      headers.set("Content-Type", "application/json");
    }
    if (token()) {
      headers.set("Authorization", `Bearer ${token()}`);
    }

    const timeoutMs = options.timeoutMs || 45000;
    const executeFetch = async (targetBase) => {
      const controller = new AbortController();
      const timer = window.setTimeout(() => controller.abort(), timeoutMs);
      try {
        return await fetch(`${targetBase}${path}`, {
          ...options,
          headers,
          signal: options.signal || controller.signal,
        });
      } finally {
        window.clearTimeout(timeoutMs ? timer : null);
      }
    };

    let response;
    try {
      response = await executeFetch(base);
    } catch (error) {
      if (error && error.name === "AbortError") {
        throw new Error("Request timed out while waiting for the ChemVision backend.");
      }
      if (isLocalHost) {
        const retryBase = await ensureApiBase(true);
        if (retryBase && retryBase !== base) {
          try {
            response = await executeFetch(retryBase);
          } catch (_) {
            response = null;
          }
        }
      }
      if (!response) {
        // Network error — backend is not reachable
        throw new Error(
          "Cannot reach the ChemVision backend. Make sure FastAPI is running on port 8000 or 8001."
        );
      }
    }

    // If a local auth/API endpoint hits a 404 (e.g. another app running on port 8000), re-probe once.
    if (response.status === 404 && isLocalHost && path.startsWith("/api/")) {
      const retryBase = await ensureApiBase(true);
      if (retryBase && retryBase !== base) {
        try {
          response = await executeFetch(retryBase);
        } catch (_) {}
      }
    }

    const text = await response.text();
    let data = null;
    try {
      data = text ? JSON.parse(text) : null;
    } catch (_parseError) {
      data = null;
    }

    if (!response.ok) {
      if (response.status === 401) {
        clearSession();
        const detail = data && data.detail;
        throw new Error(detail || "Authentication failed. Please sign in again.");
      }
      if (response.status === 403) {
        const detail = data && data.detail;
        throw new Error(detail || "Access denied.");
      }
      if (response.status === 404 && path.startsWith("/api/auth/")) {
        throw new Error(
          "ChemVision AI backend was not found on port 8000 or 8001 (another service may be using port 8000). Start ChemVision FastAPI and retry."
        );
      }
      if (response.status === 409) {
        const detail = data && data.detail;
        throw new Error(detail || "Conflict: resource already exists.");
      }
      if (response.status === 422) {
        // Pydantic validation error
        const detail = data && data.detail;
        if (Array.isArray(detail)) {
          const msgs = detail.map((e) => {
            const loc = e.loc && e.loc.slice(1).join(" → ");
            return loc ? `${loc}: ${e.msg}` : e.msg;
          });
          throw new Error("Validation error: " + msgs.join("; "));
        }
        throw new Error(detail || "Validation error.");
      }
      if (response.status >= 500) {
        const detail = data && data.detail;
        throw new Error("Server error: " + (detail || `HTTP ${response.status}`));
      }
      const detail = data && data.detail;
      throw new Error(
        Array.isArray(detail) ? detail[0].msg : detail || `Request failed (HTTP ${response.status}).`
      );
    }
    return data;
  }

  function requireAuth() {
    if (!token()) {
      window.location.href = "signup.html";
      return false;
    }
    return true;
  }

  function initials(name) {
    return (name || "CV")
      .replace(/^Dr\.?\s*/i, "")
      .trim()
      .split(/\s+/)
      .filter(Boolean)
      .map((part) => part[0])
      .join("")
      .slice(0, 2)
      .toUpperCase() || "CV";
  }

  function escapeHtml(value) {
    return String(value || "")
      .replaceAll("&", "&amp;")
      .replaceAll("<", "&lt;")
      .replaceAll(">", "&gt;")
      .replaceAll('"', "&quot;")
      .replaceAll("'", "&#039;");
  }

  function formatEquation(value) {
    return escapeHtml(value || "Equation unavailable")
      .replaceAll("-&gt;", "→")
      .replace(/\b([A-Z][a-z]?)(\d+)/g, "$1<sub>$2</sub>")
      .replace(/\bH(\d+)/g, "H<sub>$1</sub>")
      .replace(/\bO(\d+)/g, "O<sub>$1</sub>")
      .replace(/\bC(\d+)/g, "C<sub>$1</sub>")
      .replace(/\bN(\d+)/g, "N<sub>$1</sub>");
  }

  window.ChemVisionAPI = {
    get API_BASE() {
      return resolvedApiBase;
    },
    ensureApiBase,
    token,
    saveSession,
    clearSession,
    cachedUser,
    request,
    requireAuth,
    initials,
    escapeHtml,
    formatEquation,
    signup: (payload) =>
      request("/api/auth/signup", { method: "POST", body: JSON.stringify(payload) }),
    login: (payload) =>
      request("/api/auth/login", { method: "POST", body: JSON.stringify(payload) }),
    profile: () => request("/api/profile"),
    updateProfile: (payload) =>
      request("/api/profile", { method: "PUT", body: JSON.stringify(payload) }),
    reactions: () => request("/api/reactions"),
    reaction: (id) => request(`/api/reactions/${id}`),
    reanalyzeReaction: (id, equation) =>
      request(`/api/reactions/${id}/reanalyze`, {
        method: "POST",
        body: JSON.stringify({ equation }),
      }),
    reactionExamples: (difficulty = null) =>
      request(`/api/reaction/examples${difficulty ? `?difficulty=${encodeURIComponent(difficulty)}` : ""}`),
    reactionExample: (reactionId) =>
      request(`/api/reaction/examples/${encodeURIComponent(reactionId)}`),
    analyzeReaction: (payload) =>
      request("/api/reaction/analyze", { method: "POST", body: JSON.stringify(payload) }),
    validateReaction: (payload) =>
      request("/api/reaction/validate", { method: "POST", body: JSON.stringify(payload) }),
    visualizeReaction: (payload) =>
      request("/api/reaction/visualize", { method: "POST", body: JSON.stringify(payload) }),
    visionUpload: (file) => {
      const form = new FormData();
      form.append("file", file);
      return request("/api/vision/upload", { method: "POST", body: form, timeoutMs: 150000 });
    },
    visionRecognize: (file, saveHistory = true) => {
      const form = new FormData();
      form.append("file", file);
      return request(`/api/vision/recognize?save_history=${saveHistory ? "true" : "false"}`, {
        method: "POST",
        body: form,
        timeoutMs: 150000,
      });
    },
    visionSamples: () => request("/api/vision/samples"),
    visionSampleBlob: async (sampleId) => {
      const base = await ensureApiBase(false);
      let res = await fetch(`${base}/api/vision/samples/${encodeURIComponent(sampleId)}`);
      if (res.status === 404 && isLocalHost) {
        const retryBase = await ensureApiBase(true);
        if (retryBase && retryBase !== base) {
          res = await fetch(`${retryBase}/api/vision/samples/${encodeURIComponent(sampleId)}`);
        }
      }
      if (!res.ok) throw new Error("Sample image unavailable.");
      return res.blob();
    },
    modelsStatus: () => request("/api/models/status"),
    profileProgress: () => request("/api/profile/progress"),
    validateMolecule: (payload) =>
      request("/api/studio/validate", { method: "POST", body: JSON.stringify(payload) }),
    searchMolecules: (q) => request(`/api/studio/search?q=${encodeURIComponent(q)}`),
    saveMolecule: (payload) =>
      request("/api/studio/molecules", { method: "POST", body: JSON.stringify(payload) }),
    savedMolecules: () => request("/api/studio/molecules"),
    flashcards: (params = {}) => {
      const query = new URLSearchParams();
      Object.entries(params).forEach(([key, value]) => {
        if (value) query.set(key, value);
      });
      return request(`/api/flashcards${query.toString() ? "?" + query.toString() : ""}`);
    },
    reviewFlashcard: (id, payload) =>
      request(`/api/flashcards/${id}/review`, { method: "POST", body: JSON.stringify(payload) }),
    quizQuestions: (params = {}) => {
      const query = new URLSearchParams();
      Object.entries(params).forEach(([key, value]) => {
        if (value) query.set(key, value);
      });
      return request(`/api/quizzes/questions${query.toString() ? "?" + query.toString() : ""}`);
    },
    submitQuiz: (payload) =>
      request("/api/quizzes/submit", { method: "POST", body: JSON.stringify(payload) }),
    quizAttempts: () => request("/api/quizzes/attempts"),
    uploadReaction: (file) => {
      const form = new FormData();
      form.append("file", file);
      return request("/api/reactions/upload", { method: "POST", body: form, timeoutMs: 150000 });
    },
    logout: () => {
      clearSession();
      window.location.href = "home.html";
    },
  };
})();
