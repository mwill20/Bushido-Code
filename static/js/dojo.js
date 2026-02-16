const FEEDBACK_STATES = {
  IDLE: "IDLE",
  GRADING: "GRADING",
  PASS: "PASS",
  FAIL: "FAIL",
  ERROR: "ERROR",
};

function setFeedback(element, state, message) {
  if (!element) return;
  element.dataset.state = state;
  element.className = `feedback feedback-${state.toLowerCase()}`;
  element.textContent = message || state;
}

async function postJson(url, payload) {
  const response = await fetch(url, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });

  let data = {};
  try {
    data = await response.json();
  } catch (_err) {
    data = {};
  }

  if (!response.ok) {
    const message = data.message || `Request failed (${response.status})`;
    throw new Error(message);
  }

  return data;
}

window.openInVSCode = async function openInVSCode(filepath) {
  const target = document.getElementById("feedback-panel") || document.getElementById("randori-feedback");
  setFeedback(target, FEEDBACK_STATES.GRADING, "Opening in VS Code...");
  try {
    const result = await postJson("/open-in-vscode", { filepath });
    setFeedback(target, FEEDBACK_STATES.PASS, result.message || "File opened.");
  } catch (error) {
    setFeedback(target, FEEDBACK_STATES.ERROR, error.message);
  }
};

window.evaluateRep = async function evaluateRep(repId) {
  const panel = document.getElementById("feedback-panel");
  setFeedback(panel, FEEDBACK_STATES.GRADING, "GRADING...");

  try {
    const result = await postJson(`/rep/${repId}/evaluate`, {});
    const state = (result.state || "ERROR").toUpperCase();
    if (state === FEEDBACK_STATES.PASS) {
      setFeedback(panel, FEEDBACK_STATES.PASS, result.message || "PASS");
    } else if (state === FEEDBACK_STATES.FAIL || state === "INCOMPLETE" || state === "TIMEOUT") {
      setFeedback(panel, FEEDBACK_STATES.FAIL, result.message || state);
    } else {
      setFeedback(panel, FEEDBACK_STATES.ERROR, result.message || "ERROR");
    }
  } catch (error) {
    setFeedback(panel, FEEDBACK_STATES.ERROR, error.message);
  }
};

window.selfAssess = async function selfAssess(repId, passed) {
  const panel = document.getElementById("feedback-panel");
  setFeedback(panel, FEEDBACK_STATES.GRADING, "Recording self-assessment...");
  try {
    const result = await postJson(`/rep/${repId}/self-assess`, { passed });
    setFeedback(panel, passed ? FEEDBACK_STATES.PASS : FEEDBACK_STATES.FAIL, result.message || "Recorded.");
  } catch (error) {
    setFeedback(panel, FEEDBACK_STATES.ERROR, error.message);
  }
};

window.submitRetro = async function submitRetro(kataId) {
  const panel = document.getElementById("retro-feedback");
  const code = document.getElementById("retro-code")?.value || "";
  setFeedback(panel, FEEDBACK_STATES.GRADING, "GRADING...");

  try {
    const result = await postJson(`/kata/${kataId}/retro`, { code });
    if (result.passed) {
      setFeedback(panel, FEEDBACK_STATES.PASS, result.message || "RETRO passed.");
      setTimeout(() => {
        window.location.href = `/kata/${kataId}`;
      }, 400);
    } else {
      setFeedback(panel, FEEDBACK_STATES.FAIL, result.message || "Memory incomplete. Try again.");
    }
  } catch (error) {
    setFeedback(panel, FEEDBACK_STATES.ERROR, error.message);
  }
};

window.startRandori = async function startRandori(event) {
  event.preventDefault();
  const panel = document.getElementById("randori-feedback");
  setFeedback(panel, FEEDBACK_STATES.GRADING, "Building session...");

  const form = document.getElementById("randori-form");
  const formData = new FormData(form);
  const beltsSelect = form.querySelector('select[name="belts"]');
  const selectedBelts = beltsSelect
    ? Array.from(beltsSelect.selectedOptions).map((opt) => opt.value)
    : [];
  const payload = {
    belt: selectedBelts[0] || "white",
    belts: selectedBelts,
    format: formData.get("format"),
    time_limit_seconds: Number(formData.get("time_limit_seconds") || 900),
  };

  try {
    const result = await postJson("/randori/start", payload);
    setFeedback(panel, FEEDBACK_STATES.PASS, "Session started.");
    window.location.href = result.redirect_url;
  } catch (error) {
    setFeedback(panel, FEEDBACK_STATES.ERROR, error.message);
  }
};

window.submitRandoriScore = async function submitRandoriScore(sessionId, repId, stars) {
  const panel = document.getElementById("randori-session-feedback");
  setFeedback(panel, FEEDBACK_STATES.GRADING, "Saving score...");
  try {
    const result = await postJson(`/randori/${sessionId}/score`, {
      rep_id: repId,
      stars,
      finished: false,
    });
    setFeedback(
      panel,
      FEEDBACK_STATES.PASS,
      result.finished
        ? (result.graduation_passed ? "Session complete. Graduation unlocked." : "Session complete.")
        : "Score recorded."
    );
    if (result.finished) {
      setTimeout(() => window.location.reload(), 300);
    } else {
      setTimeout(() => window.location.reload(), 200);
    }
  } catch (error) {
    setFeedback(panel, FEEDBACK_STATES.ERROR, error.message);
  }
};

window.submitMarkDone = async function submitMarkDone(event) {
  event.preventDefault();
  const form = event.target;
  const panel = form.querySelector(".mark-done-feedback");
  setFeedback(panel, FEEDBACK_STATES.GRADING, "Saving reflection...");

  const formData = new FormData(form);
  const payload = {
    session_type: String(formData.get("session_type") || ""),
    belt: String(formData.get("belt") || ""),
    kata: String(formData.get("kata") || ""),
    rep: String(formData.get("rep") || ""),
    outcome: String(formData.get("outcome") || ""),
    notes: String(formData.get("notes") || ""),
    next_action: String(formData.get("next_action") || ""),
  };

  try {
    const result = await postJson("/log/mark-done", payload);
    setFeedback(panel, FEEDBACK_STATES.PASS, result.message || "Practice log updated.");
    setTimeout(() => {
      window.location.href = "/log";
    }, 300);
  } catch (error) {
    setFeedback(panel, FEEDBACK_STATES.ERROR, error.message);
  }
};

function startTimerIfPresent() {
  const timerContainer = document.querySelector("[data-timer-seconds]");
  const timerEl = document.getElementById("randori-timer");
  if (!timerContainer || !timerEl) return;

  let remaining = Number(timerContainer.dataset.timerSeconds || 0);
  if (!Number.isFinite(remaining) || remaining <= 0) {
    timerEl.textContent = "00:00";
    return;
  }

  const tick = () => {
    const minutes = String(Math.floor(remaining / 60)).padStart(2, "0");
    const seconds = String(remaining % 60).padStart(2, "0");
    timerEl.textContent = `${minutes}:${seconds}`;
    if (remaining <= 0) return;
    remaining -= 1;
    window.setTimeout(tick, 1000);
  };

  tick();
}

document.addEventListener("DOMContentLoaded", () => {
  const feedback = document.getElementById("feedback-panel");
  if (feedback && !feedback.dataset.state) {
    setFeedback(feedback, FEEDBACK_STATES.IDLE, "IDLE");
  }
  startTimerIfPresent();
});
