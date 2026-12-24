import assert from "node:assert/strict";
import { test } from "node:test";
import { captureLevel, formatSpan, isInsidePause } from "../src/lib/time";

test("formatSpan rounds minutes across hour boundaries", () => {
  assert.equal(formatSpan(3569), "59 min");
  assert.equal(formatSpan(3570), "1 h 0 min");
  assert.equal(formatSpan(3599), "1 h 0 min");
  assert.equal(formatSpan(7169), "1 h 59 min");
  assert.equal(formatSpan(7170), "2 h 0 min");
  assert.equal(formatSpan(7199), "2 h 0 min");
});

test("formatSpan preserves ordinary duration labels", () => {
  assert.equal(formatSpan(0), "0 min");
  assert.equal(formatSpan(90), "2 min");
  assert.equal(formatSpan(3600), "1 h 0 min");
  assert.equal(formatSpan(5400), "1 h 30 min");
});

test("captureLevel changes at the 2, 4 and 7 hour thresholds", () => {
  assert.equal(captureLevel(0), 1);
  assert.equal(captureLevel(1.999), 1);
  assert.equal(captureLevel(2), 2);
  assert.equal(captureLevel(3.999), 2);
  assert.equal(captureLevel(4), 3);
  assert.equal(captureLevel(6.999), 3);
  assert.equal(captureLevel(7), 4);
});

test("isInsidePause includes the start and excludes the end", () => {
  const pauses = [{ start_ms: 1000, end_ms: 2000 }];
  assert.equal(isInsidePause(999, pauses), false);
  assert.equal(isInsidePause(1000, pauses), true);
  assert.equal(isInsidePause(1999, pauses), true);
  assert.equal(isInsidePause(2000, pauses), false);
});

test("isInsidePause handles no pauses and an open ended pause", () => {
  assert.equal(isInsidePause(1000, []), false);
  const pauses = [
    { start_ms: 1000, end_ms: 2000 },
    { start_ms: 3000, end_ms: null },
  ];
  assert.equal(isInsidePause(2999, pauses), false);
  assert.equal(isInsidePause(3000, pauses), true);
  assert.equal(isInsidePause(4000, pauses), true);
});
