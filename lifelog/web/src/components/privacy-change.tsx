import { displayValue, privacyChange, type PrivacyKey } from "@/lib/privacy-defaults";
import { usePrefs } from "@/lib/prefs";
import { formatDateTime } from "@/lib/time";
import { t } from "@/lib/i18n";

export function PrivacyChange({ field, value, compact = false }: {
  field: PrivacyKey;
  value: boolean | number;
  compact?: boolean;
}) {
  const { locale, privacyAudit } = usePrefs();
  const change = privacyChange(field, value, privacyAudit);
  if (!change) return null;

  const { entry, defaultValue } = change;
  const copy = t(locale);
  const when = entry ? `${copy.ownerChange} ${formatDateTime(entry.ts_ms, locale)}` : copy.customSetting;
  const label = `${when} · ${copy.defaultWord} ${defaultValue}`;
  if (compact) return <span role="img" aria-label={label} title={label}>*</span>;

  return (
    <p className="mt-1 text-sm text-ink-muted">
      {copy.defaultWord} {defaultValue}
      {entry && <> · <a className="editorial-link" href={`#audit-${entry.ts_ms}`}>{when}</a></>}
    </p>
  );
}

export function PrivacyHistory() {
  const { locale, privacyAudit } = usePrefs();
  const copy = t(locale);
  const names: Record<string, string> = {
    retention_days: copy.retention, location_enabled: copy.location, audio_enabled: copy.audio,
    local_first: copy.localFirst, face_blur: copy.faceBlur, keep_raw_audio: copy.keepRaw, cloud_vision_enabled: copy.cloudVision,
  };
  const changes = privacyAudit.filter((row) => names[row.key] && row.from !== row.to && row.source === "owner");
  if (!changes.length) return null;
  return (
    <section className="mt-8">
      <h2 className="serif text-2xl">{copy.ownerHistory}</h2>
      <ul className="mt-3 space-y-2 text-sm">
        {changes.map((row) => (
          <li key={row.ts_ms} id={`audit-${row.ts_ms}`} tabIndex={-1} className="scroll-mt-32 target:font-semibold">
            {formatDateTime(row.ts_ms, locale)} · {names[row.key]} · {displayValue(row.from)} → {displayValue(row.to)}
          </li>
        ))}
      </ul>
    </section>
  );
}
