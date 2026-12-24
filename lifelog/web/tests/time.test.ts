/**
 * Boundary cases for the pure helpers in src/lib/time.ts. Run with
 * `npm run test:unit`.
 */
import assert from "node:assert/strict";
import { test } from "node:test";
import { captureLevel, formatSpan, isInsidePause } from "../src/lib/time";

test("formatSpan: minutes carry into hours instead of reaching 60", () => {
  assert.equal(formatSpan(3569), "59 min");
  assert.equal(formatSpan(3570), "1 h 0 min");
  assert.equal(formatSpan(3599), "1 h 0 min");
  assert.equal(formatSpan(7199), "2 h 0 min");
});

test("formatSpan: values that were already correct are unchanged", () => {
  assert.equal(formatSpan(0), "0 min");
  assert.equal(formatSpan(90), "2 min");
  assert.equal(formatSpan(3600), "1 h 0 min");
  assert.equal(formatSpan(5400), "1 h 30 min");
});

test("captureLevel: 2, 4 and 7 hours each start the next level", () => {
  assert.equal(captureLevel(0), 1);
  assert.equal(captureLevel(1.99), 1);
  assert.equal(captureLevel(2), 2);
  assert.equal(captureLevel(3.99), 2);
  assert.equal(captureLevel(4), 3);
  assert.equal(captureLevel(6.99), 3);
  assert.equal(captureLevel(7), 4);
});

test("isInsidePause: start is inclusive, end is exclusive", () => {
  const pauses = [{ start_ms: 1000, end_ms: 2000 }];
  assert.equal(isInsidePause(999, pauses), false);
  assert.equal(isInsidePause(1000, pauses), true);
  assert.equal(isInsidePause(1999, pauses), true);
  assert.equal(isInsidePause(2000, pauses), false);
});

test("isInsidePause: a pause without an end stays open", () => {
  const pauses = [{ start_ms: 1000, end_ms: null }];
  assert.equal(isInsidePause(999, pauses), false);
  assert.equal(isInsidePause(1000, pauses), true);
  assert.equal(isInsidePause(Number.MAX_SAFE_INTEGER, pauses), true);
});
