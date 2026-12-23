/**
 * Unit tests for Ask question matching in demo mode.
 * Run with `npm test`. Ask must answer only prepared questions (`exact`),
 * offer the best `closest` candidate at or above `CLOSEST_MIN`, and return
 * `none` otherwise — never presenting another question's answer as exact.
 */
import assert from "node:assert/strict";
import { test } from "node:test";
import type { Answer } from "../src/data";
import { CLOSEST_MIN, matchQuestion, normalize } from "../src/lib/askMatch";

function fixture(id: string, q: string): Answer {
  return {
    id,
    q,
    a: `Prepared answer for ${id}.`,
    status: "answered",
    uncertain: false,
    evidence: [],
  };
}

const KEYS = fixture("keys", "Where did I put my keys?");
const LAMP = fixture("lamp", "Where did I leave the lamp?");
const LAMP_SCREWS = fixture("lamp-screws", "Did I leave the brass lamp screws on the bench?");
const KITCHEN = fixture("kitchen", "What is it on the kitchen counter today?");
const FIXTURES: Answer[] = [KEYS, LAMP, LAMP_SCREWS, KITCHEN];

test("normalize: lowercases, strips punctuation, and collapses whitespace", () => {
  assert.equal(normalize("  Where did I put my KEYS?? "), "where did i put my keys");
  assert.equal(normalize("??? ... !!!"), "");
});

test("exact match: ignores case, punctuation, and surrounding whitespace", () => {
  assert.deepEqual(matchQuestion("Where did I put my KEYS??", FIXTURES), {
    kind: "exact",
    answer: KEYS,
  });
  assert.deepEqual(matchQuestion("  where, did I put my keys?!  ", FIXTURES), {
    kind: "exact",
    answer: KEYS,
  });
});

test("closest match: reworded question returns closest with exact overlap, never exact", () => {
  const partial = matchQuestion("Where did I put my house keys?", FIXTURES);
  assert.deepEqual(partial, {
    kind: "closest",
    answer: KEYS,
    overlap: 2 / 3,
  });

  // Even when every content word matches (overlap === 1), different wording is never exact.
  const fullOverlap = matchQuestion("Did I put my keys today?", FIXTURES);
  assert.deepEqual(fullOverlap, {
    kind: "closest",
    answer: KEYS,
    overlap: 1,
  });
});

test("threshold: just below CLOSEST_MIN returns none; exactly CLOSEST_MIN returns closest", () => {
  assert.equal(CLOSEST_MIN, 0.5);
  const switchQ = fixture("switch", "Did I check the lamp cord switch?");

  // 4 of 9 unique content words match (~0.444 < 0.5).
  assert.deepEqual(
    matchQuestion("Did I check the lamp cord switch box near the front door hallway?", [switchQ]),
    { kind: "none" },
  );

  // 4 of 8 unique content words match (0.5 === CLOSEST_MIN).
  assert.deepEqual(
    matchQuestion("Did I check the lamp cord switch box near the front door?", [switchQ]),
    { kind: "closest", answer: switchQ, overlap: 0.5 },
  );

  // 1 of 2 unique content words match (0.5 === CLOSEST_MIN).
  assert.deepEqual(matchQuestion("Where are my car keys?", [KEYS]), {
    kind: "closest",
    answer: KEYS,
    overlap: 0.5,
  });
});

test("stopwords and single-character queries return none", () => {
  // KITCHEN contains "what", "is", "it", and "today", so this fails if stopwords leak through.
  assert.deepEqual(matchQuestion("what is it", FIXTURES), { kind: "none" });
  assert.deepEqual(matchQuestion("Where did I have it today?", FIXTURES), { kind: "none" });
  assert.deepEqual(matchQuestion("x y z", [fixture("letters", "Did I pack x y z cables?")]), {
    kind: "none",
  });
});

test("empty, whitespace, and punctuation-only queries return none", () => {
  assert.deepEqual(matchQuestion("", FIXTURES), { kind: "none" });
  assert.deepEqual(matchQuestion("   \t\n  ", FIXTURES), { kind: "none" });
  assert.deepEqual(matchQuestion("??? ... !!! —", FIXTURES), { kind: "none" });
});

test("candidate selection: highest overlap wins regardless of order", () => {
  // Query content words: leave, brass, lamp, upstairs (4).
  // LAMP matches 2/4 (0.5, qualifies); LAMP_SCREWS matches 3/4 (0.75, wins).
  const query = "Did I leave the brass lamp upstairs?";

  assert.deepEqual(matchQuestion(query, [LAMP, LAMP_SCREWS, KEYS]), {
    kind: "closest",
    answer: LAMP_SCREWS,
    overlap: 0.75,
  });
  assert.deepEqual(matchQuestion(query, [KEYS, LAMP_SCREWS, LAMP]), {
    kind: "closest",
    answer: LAMP_SCREWS,
    overlap: 0.75,
  });
});

test("repeated content words in query do not inflate overlap", () => {
  // Unique content words: keys, wallet, phone -> 1/3 < 0.5.
  assert.deepEqual(matchQuestion("keys keys keys wallet phone", [KEYS]), {
    kind: "none",
  });
});

test("empty answer list returns none", () => {
  assert.deepEqual(matchQuestion("Where did I put my keys?", []), {
    kind: "none",
  });
});
