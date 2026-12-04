import type { Locale, Speaker } from "@/lib/api/schemas";
import { t } from "@/lib/i18n";

export function speakerName(
  speaker: Speaker | null | undefined,
  locale: Locale,
  override?: string | null,
): string {
  if (!speaker) return "Unknown";
  if (speaker.is_self) return "You";
  const typed = override?.trim();
  if (typed) return typed;
  if (speaker.display_name) return speaker.display_name;
  return speaker.label;
}

export function noDescription(locale: Locale): string {
  return t(locale).noDescription;
}
