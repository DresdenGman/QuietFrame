import assert from "node:assert/strict";
import { test } from "node:test";
import { DAY_MS, MIN_MARK_FRACTION, markPosition } from "../src/lib/timeline-marks";

const midnight = Date.parse("2026-04-18T00:00:00-07:00");
const at = (hours: number, minutes = 0, seconds = 0) => midnight + ((hours * 60 + minutes) * 60 + seconds) * 1000;
const close = (actual: number, expected: number) => assert.ok(Math.abs(actual - expected) < 1e-9, `${actual} != ${expected}`);

test("a short utterance gets the 0.4% minimum width at its start time", () => {
  const mark = markPosition(at(12, 19, 30), at(12, 19, 32), midnight);
  close(mark.left, ((12 * 60 + 19.5) / 1440) * 100);
  close(mark.width, MIN_MARK_FRACTION * 100);
  // Ends well before the 12:30 pause.
  assert.ok(mark.left + mark.width < ((12 * 60 + 30) / 1440) * 100);
});

test("a long utterance keeps its real width", () => {
  const mark = markPosition(at(9), at(10, 30), midnight);
  close(mark.left, (9 / 24) * 100);
  close(mark.width, (1.5 / 24) * 100);
});

test("an utterance ending at midnight stays inside the bar", () => {
  const mark = markPosition(midnight + DAY_MS - 2000, midnight + DAY_MS, midnight);
  close(mark.width, MIN_MARK_FRACTION * 100);
  close(mark.left + mark.width, 100);

  const crossing = markPosition(at(23, 30), midnight + DAY_MS + 3_600_000, midnight);
  close(crossing.left, (23.5 / 24) * 100);
  close(crossing.left + crossing.width, 100);
});
