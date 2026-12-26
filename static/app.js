'use strict';

const $ = (selector) => document.querySelector(selector);

const el = {
  result: $('#result'),
  resultLabel: $('#result-label'),
  resultTitle: $('#result-title'),
  resultDetail: $('#result-detail'),
  meter: $('#result-meter'),
  meterFill: $('#meter-fill'),
  meterGate: $('#meter-gate'),
  meterText: $('#meter-text'),
  statusDot: $('#status-dot'),
  statusText: $('#status-text'),
  mode: $('#mode'),
  gate: $('#gate'),
  version: $('#version'),
  history: $('#history'),
  clearHistory: $('#clear-history'),
  fileInput: $('#frame-file'),
  preview: $('#preview'),
  still: $('#still'),
  snap: $('#snap'),
  observations: $('#observations'),
  cameraButton: $('#use-camera'),
  speakToggle: $('#speak-toggle'),
};

const LEVEL_TITLE = { urgent: 'Needs attention now', navigation: 'Navigation', status: 'Status' };
const LEVEL_SHORT = { urgent: 'URGENT', navigation: 'NAV', status: 'STATUS' };
const KIND_NAME = { traffic_light: 'traffic light', obstacle: 'obstacle', crosswalk: 'crosswalk' };
const NOTE = {
  actionable: 'Passed the confidence gate and repeat suppression, so it was issued as guidance.',
  prompt: 'Spoken as a prompt only. The system does not make crossing decisions.',
  withheld: 'The system did not turn this result into an instruction.',
  suppressed: 'The same guidance was issued within the cooldown, so it is not repeated.',
};
const SPEAK_KEY = 'quietframe.speak';

let minConfidence = 0.7;
let guidanceLocale = 'zh-CN';
const SPEECH_LANG = { 'zh-CN': 'zh-CN', en: 'en-US' };
let cameraStream = null;
let stillUrl = '';
let healthTimer = null;
let busy = false;

// ---------- rendering ----------

function renderResult({ level = 'neutral', label, title, detail, confidence, suppressed = false, lang = 'en' }) {
  el.result.className = `result ${level}${suppressed ? ' suppressed' : ''}`;
  el.resultLabel.textContent = label;
  el.resultTitle.textContent = title;
  // Guidance text is in the service's locale; screen readers need to know.
  el.resultTitle.lang = lang;
  el.resultDetail.textContent = detail;
  renderMeter(confidence);
}

function renderMeter(confidence) {
  if (typeof confidence !== 'number' || Number.isNaN(confidence)) {
    el.meter.hidden = true;
    return;
  }
  const pass = confidence >= minConfidence;
  el.meter.hidden = false;
  el.meterFill.style.width = `${Math.round(confidence * 100)}%`;
  el.meterFill.classList.toggle('pass', pass);
  el.meterGate.style.left = `${minConfidence * 100}%`;
  el.meterText.textContent = `Confidence ${confidence.toFixed(2)} ${pass ? '≥' : '<'} gate ${minConfidence.toFixed(2)}${pass ? '' : ' — reported as uncertain only'}`;
}

function showGuidance(guidance, confidence) {
  let note = NOTE.withheld;
  if (guidance.suppressed) note = NOTE.suppressed;
  else if (guidance.actionable) note = NOTE.actionable;
  else if (guidance.level === 'urgent') note = NOTE.prompt;
  // The short message is what is spoken; the longer explanation is shown, not spoken.
  const detail = guidance.detail && !guidance.suppressed ? `${guidance.detail} — ${note}` : note;
  renderResult({
    level: guidance.level,
    label: guidance.suppressed ? 'Repeat suppressed' : (LEVEL_TITLE[guidance.level] || 'Status'),
    title: guidance.message,
    detail,
    confidence,
    suppressed: guidance.suppressed,
    lang: guidanceLocale,
  });
}

function showError(title, detail) {
  renderResult({ label: 'No guidance', title, detail });
}

function formatTime(iso) {
  const date = new Date(iso);
  return Number.isNaN(date.getTime())
    ? ''
    : date.toLocaleTimeString('en-GB', { hour12: false });
}

function historyItem(event) {
  const item = document.createElement('li');
  const time = document.createElement('span');
  time.className = 'time';
  time.textContent = formatTime(event.timestamp);
  const level = document.createElement('span');
  level.className = `lvl ${event.level}`;
  level.textContent = LEVEL_SHORT[event.level] || event.level;
  const text = document.createElement('span');
  text.lang = guidanceLocale;
  const kind = KIND_NAME[event.kind] || event.kind;
  text.textContent = `${event.message} (${kind} · ${Number(event.confidence).toFixed(2)})`;
  item.append(time, level, text);
  return item;
}

function setEmptyHistory() {
  const empty = document.createElement('li');
  empty.className = 'empty';
  empty.textContent = 'No guidance events yet';
  el.history.replaceChildren(empty);
}

function addHistory(event) {
  if (!event) return;
  el.history.querySelector('.empty')?.remove();
  el.history.prepend(historyItem(event));
  while (el.history.children.length > 100) el.history.lastElementChild.remove();
}

function renderObservations(observations) {
  el.observations.replaceChildren();
  if (!Array.isArray(observations) || observations.length === 0) {
    el.observations.hidden = true;
    return;
  }
  for (const observation of observations) {
    const item = document.createElement('li');
    const kind = KIND_NAME[observation.kind] || observation.kind;
    const extra = observation.light_state ? ` · ${observation.light_state}` : '';
    item.textContent = `${kind}${extra} · confidence ${Number(observation.confidence).toFixed(2)}`;
    el.observations.append(item);
  }
  el.observations.hidden = false;
}

// ---------- network ----------

async function api(path, options = {}) {
  const response = await fetch(path, options);
  const payload = response.status === 204 ? null : await response.json().catch(() => ({}));
  if (!response.ok) {
    const detail = typeof payload?.detail === 'string' ? payload.detail : `Request rejected (HTTP ${response.status})`;
    const error = new Error(detail);
    error.status = response.status;
    throw error;
  }
  return payload;
}

function setStatus(state, text) {
  el.statusDot.dataset.state = state;
  el.statusText.textContent = text;
}

async function checkHealth() {
  try {
    const health = await api('/api/health');
    minConfidence = typeof health.min_confidence === 'number' ? health.min_confidence : minConfidence;
    if (typeof health.locale === 'string' && SPEECH_LANG[health.locale]) guidanceLocale = health.locale;
    setStatus('ok', 'Ready');
    el.mode.textContent = `${String(health.mode).toUpperCase()} MODE`;
    el.gate.textContent = `Gate ${minConfidence.toFixed(2)}`;
    el.mode.hidden = false;
    el.gate.hidden = false;
    el.version.textContent = health.version ? `v${health.version}` : '';
    if (healthTimer) {
      clearInterval(healthTimer);
      healthTimer = null;
      loadHistory();
    }
    return true;
  } catch {
    setStatus('offline', 'Service not reachable — run python main.py in a terminal. Retrying…');
    if (!healthTimer) healthTimer = setInterval(checkHealth, 5000);
    return false;
  }
}

async function loadHistory() {
  try {
    const events = await api('/api/events?limit=100');
    if (!events.length) return setEmptyHistory();
    el.history.replaceChildren(...events.map(historyItem));
  } catch {
    // History is a convenience; the page still works without it.
  }
}

// Buttons are marked with aria-disabled, because the browser takes the focus
// away from a disabled button and does not give it back.
function setBusy(value) {
  busy = value;
  document.querySelectorAll('main button').forEach((button) => { button.setAttribute('aria-disabled', String(busy)); });
  el.result.setAttribute('aria-busy', String(busy));
}

// aria-disabled does not stop clicks, so drop them before any button's own handler.
$('main').addEventListener('click', (event) => {
  if (!busy || !event.target.closest('button')) return;
  event.preventDefault();
  event.stopPropagation();
}, true);

function speakIfEnabled(guidance) {
  if (!el.speakToggle.checked || guidance.suppressed || !guidance.message || !window.speechSynthesis) return;
  try {
    window.speechSynthesis.cancel();
    const utterance = new SpeechSynthesisUtterance(guidance.message);
    utterance.lang = SPEECH_LANG[guidanceLocale] || 'zh-CN';
    window.speechSynthesis.speak(utterance);
  } catch {
    // Browser speech is optional. The text result remains on the page.
  }
}

function handleGuidance(guidance, confidence) {
  showGuidance(guidance, confidence);
  addHistory(guidance.event);
  speakIfEnabled(guidance);
}

// ---------- scenarios ----------

const scenes = [...document.querySelectorAll('.scene')];

async function runScene(button) {
  stopCamera();
  renderObservations([]);
  scenes.forEach((scene) => scene.classList.toggle('active', scene === button));
  const payload = JSON.parse(button.dataset.payload);
  setBusy(true);
  try {
    const guidance = await api('/api/observations', {
      method: 'POST',
      headers: { 'content-type': 'application/json' },
      body: JSON.stringify(payload),
    });
    handleGuidance(guidance, payload.confidence);
  } catch (error) {
    if (error.status) showError('Request rejected', error.message);
    else { showError('Service unavailable', 'Check that the service is running.'); checkHealth(); }
  } finally {
    setBusy(false);
  }
}

scenes.forEach((button) => button.addEventListener('click', () => runScene(button)));

document.addEventListener('keydown', (event) => {
  if (event.altKey || event.ctrlKey || event.metaKey) return;
  if (event.target instanceof HTMLElement && event.target.closest('input, textarea, select, [contenteditable]')) return;
  const scene = scenes.find((item) => item.dataset.key === event.key);
  if (scene && !busy) {
    event.preventDefault();
    scene.focus();
    runScene(scene);
  }
});

el.clearHistory.addEventListener('click', async () => {
  try {
    await api('/api/events', { method: 'DELETE' });
    setEmptyHistory();
    renderResult({ label: 'History cleared', title: 'Pick a scene', detail: 'Event history and repeat-suppression timers were reset.' });
  } catch {
    showError('Could not clear history', 'Check that the service is running.');
  }
});

// ---------- camera and still images ----------

function rememberStill(blob) {
  if (stillUrl) URL.revokeObjectURL(stillUrl);
  stillUrl = URL.createObjectURL(blob);
  el.still.src = stillUrl;
  el.still.hidden = false;
  el.preview.hidden = true;
}

function stopCamera() {
  if (!cameraStream) return;
  cameraStream.getTracks().forEach((track) => track.stop());
  cameraStream = null;
  el.preview.srcObject = null;
  el.preview.hidden = true;
  el.cameraButton.textContent = 'Capture one camera frame';
}

async function analyzeBlob(blob) {
  // A second press while the camera frame was being encoded also ends up here.
  if (busy) return;
  if (blob.size > 5_000_000) {
    showError('Image too large', 'Choose a JPEG, PNG or WebP image under 5 MB.');
    return;
  }
  scenes.forEach((scene) => scene.classList.remove('active'));
  setBusy(true);
  try {
    const payload = await api('/api/vision/frame', {
      method: 'POST',
      headers: { 'content-type': blob.type || 'image/jpeg' },
      body: blob,
    });
    const best = Array.isArray(payload.observations) && payload.observations.length
      ? Math.max(...payload.observations.map((item) => Number(item.confidence) || 0))
      : undefined;
    handleGuidance(payload, payload.event ? payload.event.confidence : best);
    renderObservations(payload.observations);
  } catch (error) {
    if (error.status) showError('No guidance produced', error.message);
    else showError('Service unavailable', 'Check that the service is running.');
  } finally {
    setBusy(false);
  }
}

el.cameraButton.addEventListener('click', async () => {
  if (!cameraStream) {
    if (!navigator.mediaDevices?.getUserMedia) {
      showError('This browser has no camera interface', 'Choose an image to continue.');
      return;
    }
    try {
      cameraStream = await navigator.mediaDevices.getUserMedia({ video: { facingMode: 'environment' }, audio: false });
    } catch {
      try {
        cameraStream = await navigator.mediaDevices.getUserMedia({ video: true, audio: false });
      } catch {
        showError('Camera permission was not granted', 'Choose an image to continue.');
        return;
      }
    }
    el.preview.srcObject = cameraStream;
    el.preview.hidden = false;
    el.still.hidden = true;
    el.cameraButton.textContent = 'Analyse the current view';
    return;
  }
  const width = el.preview.videoWidth || 640;
  const height = el.preview.videoHeight || 480;
  el.snap.width = width;
  el.snap.height = height;
  el.snap.getContext('2d').drawImage(el.preview, 0, 0, width, height);
  const blob = await new Promise((resolve) => el.snap.toBlob(resolve, 'image/jpeg', 0.92));
  stopCamera();
  if (!blob) {
    showError('No frame captured', 'Try again, or choose an image.');
    return;
  }
  rememberStill(blob);
  await analyzeBlob(blob);
});

$('#choose-image').addEventListener('click', () => el.fileInput.click());
el.fileInput.addEventListener('change', () => {
  const file = el.fileInput.files && el.fileInput.files[0];
  el.fileInput.value = '';
  if (!file) return;
  stopCamera();
  rememberStill(file);
  analyzeBlob(file);
});

// Release the camera when the tab is hidden or closed.
document.addEventListener('visibilitychange', () => { if (document.hidden) stopCamera(); });
window.addEventListener('pagehide', stopCamera);

// ---------- preferences and start-up ----------

try {
  el.speakToggle.checked = localStorage.getItem(SPEAK_KEY) === '1';
  el.speakToggle.addEventListener('change', () => {
    localStorage.setItem(SPEAK_KEY, el.speakToggle.checked ? '1' : '0');
  });
} catch {
  // Storage may be unavailable (private mode); the toggle still works for this visit.
}

checkHealth().then((ok) => { if (ok) loadHistory(); });
