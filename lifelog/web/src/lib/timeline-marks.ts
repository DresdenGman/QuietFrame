export const DAY_MS = 86_400_000;

/** Smallest width a speech mark is drawn at, as a share of the day (0.4%). */
export const MIN_MARK_FRACTION = 0.004;

/**
 * Where a span of time sits on the time-of-day bar, as CSS percentages.
 * The span is clamped to the day. Short spans are widened to
 * MIN_MARK_FRACTION so they stay visible, and a widened mark is moved left
 * when needed so it does not run past the end of the bar.
 */
export function markPosition(
  startMs: number,
  endMs: number,
  midnight: number,
  minFraction = MIN_MARK_FRACTION,
): { left: number; width: number } {
  const clamp = (ms: number) => Math.min(1, Math.max(0, (ms - midnight) / DAY_MS));
  const start = clamp(startMs);
  const end = Math.max(start, clamp(endMs));
  const width = Math.min(1, Math.max(minFraction, end - start));
  const left = Math.min(start, 1 - width);
  return { left: left * 100, width: width * 100 };
}
