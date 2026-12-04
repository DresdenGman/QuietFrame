import { useState } from "react";
import { data } from "../data";
import type { TrackedObject } from "../data";
import { Dialog, SectionTitle, UncertainBadge } from "../components/shared";

function Detail({ obj, onClose }: { obj: TrackedObject; onClose: () => void }) {
  const last = obj.last;
  return (
    <Dialog title={obj.name} onClose={onClose} media={
        <div className="obj-imgwrap" style={{ position: "relative" }}>
          <img className="modal-photo" src={obj.photo} alt={obj.name} />
          {last?.bbox && (
            <span className="bbox" style={{
              left: `${last.bbox.x * 100}%`, top: `${last.bbox.y * 100}%`,
              width: `${last.bbox.w * 100}%`, height: `${last.bbox.h * 100}%`,
            }} />
          )}
        </div>}>
          <p className="dim">{obj.note}</p>
          {last && (
            <p>
              Last confirmed sighting:{" "}
              <strong>{last.day} {last.time}</strong> · {last.place}
              <span className="mono dim"> · {last.frame} · {Math.round(last.score * 100)}%</span>
            </p>
          )}
          {obj.newerUncertain && (
            <p>
              A later, unconfirmed glimpse:{" "}
              {obj.newerUncertain.day} {obj.newerUncertain.time} · {obj.newerUncertain.place}{" "}
              <UncertainBadge />
            </p>
          )}
          <div>
            <p className="stat-label" style={{ marginBottom: 6 }}>Sightings</p>
            {obj.sightings.filter(Boolean).map((s, i) => (
              <p key={i} className="mono dim" style={{ marginBottom: 3 }}>
                {s!.day} {s!.time} · {s!.place} · {Math.round(s!.score * 100)}%
                {s!.certainty === "uncertain" ? " · uncertain" : ""}
              </p>
            ))}
          </div>
    </Dialog>
  );
}

export default function Objects() {
  const [open, setOpen] = useState<TrackedObject | null>(null);
  return (
    <div className="page">
      <SectionTitle index="05" title="Object finder"
        sub="Where each tracked item was last seen — time, place, and the frame itself" />
      <div className="obj-grid">
        {data.objects.map((o) => (
          <button type="button" className="obj-card" key={o.key} onClick={() => setOpen(o)}>
            <span className="obj-imgwrap">
              <img src={o.photo} alt={o.name} loading="lazy" />
              {o.last?.bbox && (
                <span className="bbox" style={{
                  left: `${o.last.bbox.x * 100}%`, top: `${o.last.bbox.y * 100}%`,
                  width: `${o.last.bbox.w * 100}%`, height: `${o.last.bbox.h * 100}%`,
                }} />
              )}
            </span>
            <span className="obj-body">
              <span className="obj-name">{o.name}</span>
              {o.last ? (
                <span className="mono dim" style={{ display: "block", marginTop: 3 }}>
                  {o.last.day.slice(5)} {o.last.time} · {o.last.place}
                </span>
              ) : <span className="mono dim">no sightings</span>}
              {o.newerUncertain && <span style={{ display: "block", marginTop: 6 }}><UncertainBadge /></span>}
            </span>
          </button>
        ))}
      </div>
      <p className="dim" style={{ fontSize: "0.9rem" }}>
        The outline marks the item in its last confirmed frame. Sightings below the confidence threshold are labelled uncertain and never presented as fact.
      </p>
      {open && <Detail obj={open} onClose={() => setOpen(null)} />}
    </div>
  );
}
