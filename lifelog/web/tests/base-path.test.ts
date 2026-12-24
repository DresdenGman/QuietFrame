import assert from "node:assert/strict";
import { before, test } from "node:test";

let lib: typeof import("../src/lib/base-path");

before(async () => {
  // base-path.ts reads the variable once, when it is loaded, so it is set before the import.
  process.env.NEXT_PUBLIC_BASE_PATH = "/QuietFrame";
  lib = await import("../src/lib/base-path");
});

test("a root-relative URL gets the base path", () => {
  assert.equal(lib.withBasePath("/ask"), "/QuietFrame/ask");
  assert.equal(lib.withBasePath("/"), "/QuietFrame/");
  assert.equal(lib.withBasePath("/media/a.jpg?w=640#top"), "/QuietFrame/media/a.jpg?w=640#top");
});

test("a URL that already has the base path is unchanged", () => {
  assert.equal(lib.withBasePath("/QuietFrame"), "/QuietFrame");
  assert.equal(lib.withBasePath("/QuietFrame/ask"), "/QuietFrame/ask");
});

test("a path that only starts with the same letters still gets the base path", () => {
  assert.equal(lib.withBasePath("/QuietFrames/ask"), "/QuietFrame/QuietFrames/ask");
});

test("protocol-relative, absolute and relative URLs are unchanged", () => {
  for (const url of ["//cdn.example/a.jpg", "https://example.com/a.jpg", "data:image/png;base64,AAAA", "a.jpg", "#top", ""]) {
    assert.equal(lib.withBasePath(url), url);
  }
});

test("normalizePath drops trailing slashes and keeps the root", () => {
  assert.equal(lib.normalizePath("/ask/"), "/ask");
  assert.equal(lib.normalizePath("/ask//"), "/ask");
  assert.equal(lib.normalizePath("/ask"), "/ask");
  assert.equal(lib.normalizePath("/"), "/");
  assert.equal(lib.normalizePath(""), "/");
  assert.equal(lib.normalizePath(null), "/");
});

test("withBasePathSrcSet prefixes every candidate and keeps its descriptor", () => {
  assert.equal(
    lib.withBasePathSrcSet("/media/a-640.webp 640w, /media/a-1280.webp 1280w"),
    "/QuietFrame/media/a-640.webp 640w, /QuietFrame/media/a-1280.webp 1280w",
  );
  assert.equal(
    lib.withBasePathSrcSet("/media/a.webp, https://example.com/a.webp 2x,/QuietFrame/media/b.webp 3x"),
    "/QuietFrame/media/a.webp, https://example.com/a.webp 2x, /QuietFrame/media/b.webp 3x",
  );
});
