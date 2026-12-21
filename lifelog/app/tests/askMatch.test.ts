/**
 * Ask matching guards: the three match kinds (exact, closest, none) and the
 * overlap threshold that keeps a near miss from being shown as an answer.
 * Run with `npm test`.
 */
import assert from "node:assert/strict";
import { test } from "node:test";
import type { Answer } from "../src/data";
import { CLOSEST_MIN, matchQuestion } from "../src/lib/askMatch";

function answer(q: string): Answer {
  return { id: q, q, a: `Answer for: ${q}`, status: "answered", uncertain: false, evidence: [] };
}

test("exact match ignores case and punctuation", () => {
  const prepared = answer("Where did I put my keys?");
  const match = matchQuestion("WHERE did i put my KEYS??", [prepared]);
  assert.deepEqual(match, { kind: "exact", answer: prepared });
});

test("a reworded question with enough overlap is closest, never exact", () => {
  const prepared = answer("Where did I put my keys in the kitchen?");
  // Asked content words: see, keys, kitchen. The prepared question has
  // keys and kitchen, so the overlap is 2/3.
  const match = matchQuestion("When did I see the keys in the kitchen?", [prepared]);
  assert.equal(match.kind, "closest");
  if (match.kind === "closest") {
    assert.equal(match.answer, prepared);
    assert.equal(match.overlap, 2 / 3);
  }
});

test("overlap exactly at the threshold is closest", () => {
  const prepared = answer("Where are my keys?");
  // Asked content words: keys, kitchen. Only keys matches, so the overlap
  // is exactly 0.5.
  const match = matchQuestion("keys kitchen", [prepared]);
  assert.equal(match.kind, "closest");
  if (match.kind === "closest") {
    assert.equal(match.answer, prepared);
    assert.equal(match.overlap, CLOSEST_MIN);
  }
});

test("overlap just below the threshold is none", () => {
  const prepared = answer("Where are my keys and wallet?");
  // Asked content words: keys, wallet, glasses, charger, passport (5).
  // The prepared question has 2 of them, so the overlap is 0.4.
  const match = matchQuestion("keys wallet glasses charger passport", [prepared]);
  assert.deepEqual(match, { kind: "none" });
});

test("a query of only stopwords is none", () => {
  const prepared = [answer("Where are my keys?")];
  assert.deepEqual(matchQuestion("what is it", prepared), { kind: "none" });
});

test("empty, whitespace and punctuation-only queries are none", () => {
  const prepared = [answer("Where are my keys?")];
  for (const query of ["", "   ", "?!.,;"]) {
    assert.deepEqual(matchQuestion(query, prepared), { kind: "none" }, `query: ${JSON.stringify(query)}`);
  }
});

test("among several candidates the highest overlap wins", () => {
  const weak = answer("keys");
  const best = answer("keys kitchen");
  const other = answer("table");
  // Every candidate shares at least one word with the question, and `best`
  // shares two, so it wins regardless of its position in the list.
  const match = matchQuestion("keys kitchen table", [weak, other, best]);
  assert.equal(match.kind, "closest");
  if (match.kind === "closest") {
    assert.equal(match.answer, best);
    assert.equal(match.overlap, 2 / 3);
  }
});
