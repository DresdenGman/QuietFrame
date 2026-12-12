'use strict';

const $ = (selector) => document.querySelector(selector);
const RESULT_TEXT = {
  playing: 'Speaking',
  chosen: 'Speaking',
  stopped: 'Stopped.',
  repeat: 'Same plate read again; ignored.',
  rejected: 'Not a known plate.',
  rejected_quiet: 'Not a known plate.',
  speech_error: 'The voice failed; the tour stopped.',
};

function plateName(title) {
  return title ? title.charAt(0) + title.slice(1).toLowerCase() : '';
}

function showState(reply) {
  if (reply.plate) {
    $('#now').textContent = `${RESULT_TEXT[reply.result] || 'Speaking'}: ${plateName(reply.title)}.`;
  } else {
    $('#now').textContent = RESULT_TEXT[reply.result] || 'Nothing playing.';
  }
  $('#speech').textContent = reply.speech === 'none'
    ? 'QUIETFRAME_TTS is none, so the service speaks nothing aloud. Set it to pyttsx3 or edge to hear the tour.'
    : `Voice: ${reply.speech}.`;
}

async function post(path, body) {
  const response = await fetch(path, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: body ? JSON.stringify(body) : undefined,
  });
  const data = await response.json().catch(() => ({}));
  if (!response.ok) throw new Error(data.detail || `HTTP ${response.status}`);
  return data;
}

async function refreshHistory() {
  const response = await fetch('/api/tactile/events?limit=20');
  const events = response.ok ? await response.json() : [];
  const list = $('#history');
  list.replaceChildren();
  if (!events.length) {
    const empty = document.createElement('li');
    empty.className = 'empty';
    empty.textContent = 'No tags yet';
    list.append(empty);
    return;
  }
  for (const event of events) {
    const item = document.createElement('li');
    const time = new Date(event.timestamp).toLocaleTimeString();
    const what = event.plate || (event.action.startsWith('rejected') ? 'unknown tag' : 'no plate playing');
    item.textContent = `${time} · ${what} · ${event.action}`;
    list.append(item);
  }
}

async function init() {
  const response = await fetch('/api/tactile/plates');
  if (!response.ok) {
    $('#now').textContent = 'The plate bundle did not load.';
    return;
  }
  const data = await response.json();
  for (const plate of data.plates) {
    const option = document.createElement('option');
    option.value = plate.id;
    option.textContent = `${plateName(plate.title)}${plate.kind === 'tile' ? ' (tile)' : ''}`;
    $('#plate').append(option);
  }
  $('#now').textContent = 'Nothing playing.';
  $('#play').addEventListener('click', async () => {
    try {
      showState(await post('/api/tactile/tag', { plate: $('#plate').value }));
    } catch (error) {
      $('#now').textContent = `Could not start: ${error.message}`;
    }
    refreshHistory();
  });
  $('#stop').addEventListener('click', async () => {
    try {
      showState(await post('/api/tactile/stop'));
    } catch (error) {
      $('#now').textContent = `Could not stop: ${error.message}`;
    }
    refreshHistory();
  });
  $('#refresh').addEventListener('click', refreshHistory);
  refreshHistory();
}

init();
