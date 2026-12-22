// Product defaults from the privacy contract, independent of the demo owner's choices.
export const defaults = {
  retention_days: 14,
  location_enabled: false,
  audio_enabled: false,
  local_first: true,
  face_blur: true,
  keep_raw_audio: false,
  cloud_vision_enabled: false,
};

export type PrivacyKey = keyof typeof defaults;
export type AuditEntry = {
  key: string;
  ts_ms: number;
  source: string;
  from: boolean | number | string | null;
  to: boolean | number | string;
};

export function displayValue(value: boolean | number | string | null) {
  return typeof value === "boolean" ? (value ? "on" : "off") : String(value ?? "—");
}

export function privacyChange(key: PrivacyKey, value: boolean | number, audit: AuditEntry[]) {
  if (value === defaults[key]) return null;
  const latest = audit.filter((entry) => entry.key === key).at(-1);
  // A new slider value in this browser has no corresponding owner action.
  const entry = latest?.source === "owner" && latest.to === value ? latest : null;
  return { defaultValue: displayValue(defaults[key]), entry };
}
