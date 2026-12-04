import { useEffect, useMemo, useState } from "react";
import { data } from "../data";
import { useApp } from "../components/store";
import { SectionTitle, SegmentModal, UncertainBadge } from "../components/shared";

export default function Timeline() {
  const { focusSegment, clearFocus } = useApp();
  const [open, setOpen] = useState<number | null>(null);

  useEffect(() => {
    if (focusSegment !== null) {
      setOpen(focusSegment);
      clearFocus();
      document.getElementById("seg-" + focusSegment)?.scrollIntoView({ block: "center" });
    }
  }, [focusSegment, clearFocus]);

  const hours = useMemo(() => {
    const m = new Map<string, number[]>();
    data.segments.forEach((s, i) => {
      const h = s.start.slice(0, 2) + ":00";
      m.set(h, [...(m.get(h) ?? []), i]);
    });
    return [...m.entries()];
  }, []);

  return (
    <div className="page">
      <SectionTitle index="02" title="Timeline"
        sub="2026-04-18 · filmstrip and segment cards — tap to open" />
      <div className="filmstrip" role="group" aria-label="Filmstrip">
        {data.segments.map((s, i) => (
          <button type="button" key={s.id} className="film-item" aria-pressed={open === i}
            aria-label={`${s.start} · ${s.title}`} onClick={() => setOpen(i)}>
            <img src={s.photo} alt="" loading="lazy" />
            <span className="film-cap" aria-hidden="true"><span>{s.start}</span><span>F-{String(i + 1).padStart(2, "0")}</span></span>
          </button>
        ))}
      </div>
      <div>
        {hours.map(([hour, idxs]) => (
          <div className="hour-group" key={hour}>
            <h3>{hour}</h3>
            {idxs.map((i) => {
              const s = data.segments[i];
              return (
                <button type="button" className="seg-card" key={s.id} id={"seg-" + i} onClick={() => setOpen(i)}>
                  <img src={s.photo} alt="" loading="lazy" />
                  <span>
                    <span className="mono dim">{s.start} – {s.end} · {s.place}</span>
                    <span className="seg-title">{s.title}</span>
                    <span className="seg-summary">{s.summary}</span>
                    {s.certainty === "uncertain" && <span style={{ marginTop: 6, display: "inline-block" }}><UncertainBadge /></span>}
                  </span>
                </button>
              );
            })}
          </div>
        ))}
      </div>
      {open !== null && <SegmentModal index={open} onClose={() => setOpen(null)} />}
    </div>
  );
}
