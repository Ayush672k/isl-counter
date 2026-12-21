/* demo.js - ISL counter one-screen UI */
(function () {
  "use strict";

  const TIMEOUT_MS = 5000;
  const ANIM_MS = 3000;
  const FRAMES = 32;

  const state = {
    turnId: 0,
    health: null,
    lastGloss: null,
    pending: [],
    currentFrames: null,
    animRaf: null,
    animStart: 0,
    animPaused: false,
    animPausedAt: 0,
    animPauseStart: 0,
    reducedMotion: window.matchMedia("(prefers-reduced-motion: reduce)").matches,
    lastAskCaption: null,
    lastAskStatus: null,
    lastAskText: null,
    selectedTake: null,
  };

  const $ = (id) => document.getElementById(id);

  function setStatus(msg) {
    const el = $("statusRegion");
    if (el) el.textContent = msg;
  }

  function newTurn() {
    state.turnId += 1;
    // abort pending
    for (const c of state.pending) {
      try { c.abort(); } catch (e) {}
    }
    state.pending = [];
    // clear prediction
    state.currentFrames = null;
    cancelAnim();
    return state.turnId;
  }

  function cancelAnim() {
    if (state.animRaf) {
      cancelAnimationFrame(state.animRaf);
      state.animRaf = null;
    }
  }

  async function fetchJson(url, opts) {
    const ctrl = new AbortController();
    state.pending.push(ctrl);
    const t = setTimeout(() => ctrl.abort(), TIMEOUT_MS);
    try {
      const res = await fetch(url, Object.assign({}, opts || {}, { signal: ctrl.signal }));
      clearTimeout(t);
      const ct = res.headers.get("content-type") || "";
      let data = null;
      try { data = await res.json(); } catch (e) { data = null; }
      return { ok: res.ok, status: res.status, data, ct };
    } catch (e) {
      clearTimeout(t);
      return { ok: false, status: 0, data: null, error: String(e) };
    } finally {
      state.pending = state.pending.filter((c) => c !== ctrl);
    }
  }

  function textOrNotMeasured(v) {
    if (v === null || v === undefined) return "not measured";
    return String(v);
  }

  // ---------- Health ----------
  async function loadHealth() {
    const r = await fetchJson("/api/health");
    if (!r.ok || !r.data) {
      setStatus("Health unavailable");
      return;
    }
    state.health = r.data;
    renderHealth(r.data);
  }

  function renderHealth(h) {
    $("readyBadge").textContent = h.ready ? "ready" : "degraded";
    $("supportedMeta").textContent = "Supported: " + (Array.isArray(h.supported) ? h.supported.join(", ") : "—") + " (" + (Array.isArray(h.supported) ? h.supported.length : 0) + "/12)";
    // chips
    const chips = $("chips");
    chips.textContent = "";
    const prompts = Array.isArray(h.prompts) ? h.prompts : [];
    for (const p of prompts) {
      const b = document.createElement("button");
      b.type = "button";
      b.className = "chip";
      b.textContent = p.text || p.id || "";
      b.addEventListener("click", () => {
        $("clerkInput").value = p.text || "";
        sendAsk();
      });
      chips.appendChild(b);
    }
    // trainable names: supported list already; typed-only note
    // disable replay if not ready
    const ready = !!h.ready;
    $("replayABtn").disabled = !ready || !h.example_id;
    $("faultBtn").disabled = !ready;
    $("retryBtn").disabled = !ready;
    $("tryAnotherBtn").disabled = !ready;
    if (!ready) {
      setStatus("Degraded: replay disabled; captions/typed replies still work.");
      const w = Array.isArray(h.warnings) ? h.warnings.join("; ") : "";
      if (w) setStatus("Degraded: " + w);
    }
    // takes list hidden initially
    renderTakes(h.takes || []);
  }

  function renderTakes(takes) {
    const box = $("takesButtons");
    box.textContent = "";
    for (const t of takes) {
      const b = document.createElement("button");
      b.type = "button";
      b.textContent = t.take_id + (t.kind === "fault" ? " (fault)" : "");
      b.addEventListener("click", () => {
        state.selectedTake = t.take_id;
        replayTake(t.take_id);
      });
      box.appendChild(b);
    }
  }

  // ---------- Ask ----------
  async function sendAsk() {
    const text = ($("clerkInput").value || "").trim();
    if (!text) { setStatus("Type a question first."); return; }
    const turn = newTurn();
    state.lastAskText = text;
    state.lastAskCaption = null;
    state.lastAskStatus = null;
    $("preview").textContent = "Sending…";
    $("matchTag").textContent = "";
    $("confirmBtn").disabled = true;
    const body = JSON.stringify({ turn_id: turn, text: text });
    const r = await fetchJson("/api/ask", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: body,
    });
    if (turn !== state.turnId) return; // stale
    if (!r.ok || !r.data) {
      $("preview").textContent = "Replay unavailable — retry or type";
      setStatus("Network error");
      return;
    }
    const d = r.data;
    if (d.turn_id !== turn) return; // mismatched
    state.lastAskStatus = d.status;
    if (d.status === "candidate") {
      state.lastAskCaption = d.caption || text;
      $("preview").textContent = "Matched: " + (d.caption || "");
      $("matchTag").textContent = d.reason === "clip_missing" ? "Caption only · no approved video" : (d.reason || "");
    } else {
      state.lastAskCaption = text;
      $("preview").textContent = "Not recognized — will use typed text";
      $("matchTag").textContent = "Typed, not recognized";
    }
    $("confirmBtn").disabled = false;
    // clip handling
    handleClip(d.clip_url);
  }

  function handleClip(clipUrl) {
    const video = $("clipVideo");
    const status = $("clipStatus");
    // reset
    video.hidden = true;
    video.removeAttribute("src");
    status.textContent = "Caption only · no approved video";
    if (!clipUrl) return;
    // try play
    video.src = clipUrl;
    video.hidden = false;
    const onErr = () => {
      video.hidden = true;
      video.removeAttribute("src");
      status.textContent = "Caption only · no approved video";
      setStatus("Video playback failed; caption kept.");
    };
    video.onerror = onErr;
    video.load();
    video.play().catch(onErr);
    status.textContent = "Video available";
  }

  // Confirm caption to student side
  $("confirmBtn").addEventListener("click", () => {
    const caption = state.lastAskCaption;
    if (!caption) return;
    const turn = newTurn();
    $("studentCaption").textContent = caption;
    setStatus("Caption shown to student: " + caption);
    // reset prediction display
    $("glossQuestion").textContent = "Gloss: —";
    $("sourceGloss").textContent = "Source gloss: —";
    $("marginLine").textContent = "Margin: —";
    $("confirmGlossBtn").disabled = true;
    state.lastGloss = null;
  });

  // ---------- Replay ----------
  function drawFrame(ctx, frame, w, h) {
    ctx.clearRect(0, 0, w, h);
    // frame: [slot0, slot1]
    const colors = ["#4f8cff", "#ff9f43"];
    for (let s = 0; s < 2; s++) {
      const slot = frame ? frame[s] : null;
      if (!slot) continue;
      ctx.fillStyle = colors[s];
      ctx.strokeStyle = colors[s];
      for (let k = 0; k < slot.length; k++) {
        const pt = slot[k];
        if (!pt) continue;
        const x = pt[0] * w;
        const y = pt[1] * h;
        ctx.beginPath();
        ctx.arc(x, y, 2, 0, Math.PI * 2);
        ctx.fill();
      }
      // connect a few lines for hand shape
      ctx.beginPath();
      for (let k = 0; k < slot.length; k++) {
        const pt = slot[k];
        if (!pt) continue;
        const x = pt[0] * w;
        const y = pt[1] * h;
        if (k === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
      }
      ctx.stroke();
    }
  }

  function renderStaticFrame(frames) {
    const canvas = $("handCanvas");
    const ctx = canvas.getContext("2d");
    if (!frames || !frames.length) {
      ctx.clearRect(0, 0, canvas.width, canvas.height);
      return;
    }
    const mid = Math.floor(frames.length / 2);
    drawFrame(ctx, frames[mid], canvas.width, canvas.height);
    if (state.reducedMotion) {
      $("staticFrame").hidden = false;
      $("staticFrame").textContent = "Static frame (reduced motion) shown.";
    }
  }

  function startAnim(frames, turn) {
    cancelAnim();
    const canvas = $("handCanvas");
    const ctx = canvas.getContext("2d");
    if (state.reducedMotion) {
      renderStaticFrame(frames);
      return;
    }
    state.animPaused = false;
    state.animStart = performance.now();
    const step = (now) => {
      if (turn !== state.turnId) return;
      if (state.animPaused) {
        state.animRaf = requestAnimationFrame(step);
        return;
      }
      const elapsed = now - state.animStart;
      const idx = Math.min(FRAMES - 1, Math.floor((elapsed / ANIM_MS) * FRAMES));
      if (frames && frames[idx]) {
        drawFrame(ctx, frames[idx], canvas.width, canvas.height);
      }
      if (elapsed < ANIM_MS) {
        state.animRaf = requestAnimationFrame(step);
      } else {
        state.animRaf = null;
      }
    };
    state.animRaf = requestAnimationFrame(step);
  }

  async function replayTake(takeId) {
    if (!state.health || !state.health.ready) {
      setStatus("Replay disabled (degraded).");
      return;
    }
    const turn = newTurn();
    state.selectedTake = takeId;
    setStatus("Replaying " + takeId + "…");
    // clear prediction
    $("glossQuestion").textContent = "Gloss: —";
    $("sourceGloss").textContent = "Source gloss: —";
    $("marginLine").textContent = "Margin: —";
    $("confirmGlossBtn").disabled = true;
    // fetch take and sign together
    const [takeRes, signRes] = await Promise.all([
      fetchJson("/api/take/" + encodeURIComponent(takeId)),
      fetchJson("/api/sign", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ turn_id: turn, take_id: takeId }),
      }),
    ]);
    if (turn !== state.turnId) return;
    // take frames
    if (takeRes.ok && takeRes.data && Array.isArray(takeRes.data.frames)) {
      state.currentFrames = takeRes.data.frames;
      $("pauseBtn").disabled = false;
      $("replayBtn").disabled = false;
      startAnim(state.currentFrames, turn);
    } else {
      state.currentFrames = null;
      const canvas = $("handCanvas");
      const ctx = canvas.getContext("2d");
      ctx.clearRect(0, 0, canvas.width, canvas.height);
      const sf = $("staticFrame");
      if (sf) { sf.hidden = true; sf.textContent = ""; }
      setStatus("Replay unavailable — retry or type");
    }
    // sign result
    if (!signRes.ok || !signRes.data) {
      setStatus("Replay unavailable — retry or type");
      return;
    }
    const d = signRes.data;
    if (d.turn_id !== turn) return;
    if (d.status === "candidate") {
      const gloss = d.label_id || "";
      $("glossQuestion").textContent = "Gloss: " + gloss + "?";
      state.lastGloss = gloss;
      // margin only on accepts
      $("marginLine").textContent = "Margin: " + textOrNotMeasured(d.score);
      $("confirmGlossBtn").disabled = false;
    } else {
      $("glossQuestion").textContent = "Gloss: unsure";
      $("marginLine").textContent = "Margin: —";
      state.lastGloss = null;
      $("confirmGlossBtn").disabled = true;
    }
    // reveal source_gloss separately
    if (d.source_gloss !== null && d.source_gloss !== undefined) {
      $("sourceGloss").textContent = "Source gloss: " + d.source_gloss;
    } else {
      $("sourceGloss").textContent = "Source gloss: —";
    }
    if (d.status === "unsure") {
      setStatus("Unsure — try again or type");
    } else {
      setStatus("Candidate: " + (d.label_id || ""));
    }
  }

  $("replayABtn").addEventListener("click", () => {
    if (!state.health || !state.health.example_id) {
      setStatus("No example take available.");
      return;
    }
    replayTake(state.health.example_id);
  });

  $("faultBtn").addEventListener("click", () => {
    replayTake("fault-no-hands");
  });

  $("tryAnotherBtn").addEventListener("click", () => {
    $("takesList").hidden = !$("takesList").hidden;
  });

  $("pauseBtn").addEventListener("click", () => {
    if (state.animPaused) {
      // resume
      state.animPaused = false;
      state.animStart += (performance.now() - state.animPauseStart);
      $("pauseBtn").textContent = "Pause";
    } else {
      // pause
      state.animPaused = true;
      state.animPauseStart = performance.now();
      $("pauseBtn").textContent = "Resume";
    }
  });

  $("replayBtn").addEventListener("click", () => {
    if (state.currentFrames) {
      const turn = state.turnId;
      startAnim(state.currentFrames, turn);
    }
  });

  $("confirmGlossBtn").addEventListener("click", () => {
    if (!state.lastGloss) return;
    $("studentCaption").textContent = state.lastGloss;
    setStatus("Gloss copied to clerk: " + state.lastGloss);
    // tag? none
  });

  // ---------- Recovery retry ----------
  $("retryBtn").addEventListener("click", () => {
    $("takesList").hidden = false;
    setStatus("Take list opened. Pick a take, or type a recovery question.");
  });

  // ---------- Reset ----------
  $("resetBtn").addEventListener("click", () => {
    newTurn();
    // clear conversation/media/inputs/prediction/last gloss
    $("clerkInput").value = "";
    $("preview").textContent = "No matched wording yet.";
    $("matchTag").textContent = "";
    $("confirmBtn").disabled = true;
    $("studentCaption").textContent = "—";
    $("clipVideo").hidden = true;
    $("clipVideo").removeAttribute("src");
    $("clipStatus").textContent = "Caption only · no approved video";
    $("glossQuestion").textContent = "Gloss: —";
    $("sourceGloss").textContent = "Source gloss: —";
    $("marginLine").textContent = "Margin: —";
    $("confirmGlossBtn").disabled = true;
    const canvas = $("handCanvas");
    const ctx = canvas.getContext("2d");
    ctx.clearRect(0, 0, canvas.width, canvas.height);
    $("pauseBtn").disabled = true;
    $("replayBtn").disabled = true;
    $("takesList").hidden = true;
    state.lastGloss = null;
    state.currentFrames = null;
    state.lastAskCaption = null;
    state.lastAskStatus = null;
    state.lastAskText = null;
    state.selectedTake = null;
    setStatus("Reset. Evidence remains.");
  });

  // ---------- Evidence ----------
  async function loadResults() {
    const r = await fetchJson("/api/results");
    const body = $("evidenceBody");
    if (!r.ok || !r.data) {
      $("evWarn").textContent = "not measured";
      return;
    }
    const d = r.data;
    $("evCorrect").textContent = (d.correct === null || d.correct === undefined) ? "not measured" : (d.correct + "/" + textOrNotMeasured(d.known_n));
    $("evUnsure").textContent = textOrNotMeasured(d.unsure_n);
    $("evF1").textContent = textOrNotMeasured(d.macro_f1);
    const ua = d.unknown_accepted;
    const ut = d.unknown_n;
    $("evUnknown").textContent = (ua === null || ua === undefined) ? "not measured" : (ua + "/" + textOrNotMeasured(ut));
    $("evNs").textContent = "train " + textOrNotMeasured(d.train_n) + " / dev " + textOrNotMeasured(d.dev_n) + " / known " + textOrNotMeasured(d.known_n);
    // user partitions are fixed split definitions (results schema has no per-user list)
    $("evUsers").textContent = "train 001–009 · dev 010–012 · comparison 013–015 (sealed)";
    $("evThresh").textContent = "similarity_min=" + textOrNotMeasured(d.similarity_min) + ", margin_min=" + textOrNotMeasured(d.margin_min);
    $("evP95").textContent = textOrNotMeasured(d.p95_ms);
    $("evBuild").textContent = textOrNotMeasured(d.build_id);
    const w = Array.isArray(d.warnings) ? d.warnings.join("; ") : "";
    $("evWarn").textContent = w || "—";
    $("evSource").textContent = (d.source || "ISL500") + " / " + (d.split || "historical comparison");
    // dev label
    $("evDev").textContent = "dev (used to pick thresholds a,b): threshold-fitting split only; not the comparison headline";
  }

  $("expandEvidenceBtn").addEventListener("click", () => {
    // toggle expand (already visible); just reload results
    loadResults();
    setStatus("Evidence refreshed.");
  });

  // ---------- Init ----------
  (async function init() {
    // trainable names
    const names = ["YES","NO","WAIT","HELP","WHICH","TOMORROW","WHY","THANK_YOU","TODAY","WHERE"];
    const nl = $("namesList");
    if (nl) {
      nl.textContent = "";
      for (const n of names) {
        const sp = document.createElement("span");
        sp.textContent = n;
        nl.appendChild(sp);
      }
      const t1 = document.createElement("span");
      t1.textContent = "DOCUMENT (typed-only)";
      t1.className = "typed";
      nl.appendChild(t1);
      const t2 = document.createElement("span");
      t2.textContent = "HOW_LONG (typed-only)";
      t2.className = "typed";
      nl.appendChild(t2);
    }
    await loadHealth();
    await loadResults();
    setStatus("Ready.");
  })();
})();
