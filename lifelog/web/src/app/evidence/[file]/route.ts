import { getClient } from "@/lib/api/client";
import type { Locale } from "@/lib/api/schemas";
import { FEATURED_DAY } from "@/lib/time";

/**
 * Featured-day frames and utterances for the evidence sheet, emitted as a
 * static JSON file (out/evidence/en.json). The sheet fetches
 * it on first open instead of every page inlining ~300 KB of RSC payload.
 */
export const dynamic = "force-static";

const FILES: Record<string, Locale> = { "en.json": "en" };

export function generateStaticParams() {
  return Object.keys(FILES).map((file) => ({ file }));
}

export async function GET(_request: Request, { params }: { params: Promise<{ file: string }> }) {
  const { file } = await params;
  const locale = FILES[file];
  if (!locale) return new Response("Not found", { status: 404 });
  const client = getClient();
  const [frames, utterances] = await Promise.all([
    client.listFrames(FEATURED_DAY, locale),
    client.listUtterances(FEATURED_DAY, locale),
  ]);
  return Response.json({ frames: frames.frames, utterances: utterances.utterances });
}
