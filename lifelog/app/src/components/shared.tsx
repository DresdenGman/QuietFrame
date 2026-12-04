import { useEffect, useId, useRef, type ReactNode } from "react";
import { X, CircleDashed, ShieldQuestion } from "lucide-react";
import { data, L } from "../data";

export function UncertainBadge() {
  return (
    <span className="badge badge-uncertain">
      <CircleDashed size={12} strokeWidth={2} /> {L.uncertain}
    </span>
  );
}

export function NotFoundBadge() {
  return (
    <span className="badge badge-notfound">
      <ShieldQuestion size={12} strokeWidth={2} /> {L.notFound}
    </span>
  );
}

export function Toggle({ on, onChange, label }: { on: boolean; onChange: (v: boolean) => void; label: string }) {
  return (
    <button type="button" role="switch" aria-checked={on} aria-label={label}
      className={"toggle" + (on ? " on" : "")} onClick={() => onChange(!on)}>
      <span className="toggle-knob" />
    </button>
  );
}

export function SectionTitle({ index, title, sub }: { index: string; title: string; sub?: string }) {
  return (
    <header className="section-head">
      <span className="section-index">{index}</span>
      <div>
        <h2>{title}</h2>
        {sub && <p className="section-sub">{sub}</p>}
      </div>
    </header>
  );
}

const FOCUSABLE = 'a[href], button:not([disabled]), input:not([disabled]), select:not([disabled]), textarea:not([disabled]), [tabindex]:not([tabindex="-1"])';

/**
 * Accessible modal dialog: labelled by its title, moves focus inside on open,
 * keeps Tab within the dialog, closes on Escape or backdrop click, and returns
 * focus to the element that opened it.
 */
export function Dialog({ title, onClose, media, eyebrow, children }: {
  title: string; onClose: () => void; media?: ReactNode; eyebrow?: ReactNode; children: ReactNode;
}) {
  const titleId = useId();
  const dialogRef = useRef<HTMLDivElement>(null);
  const closeRef = useRef<HTMLButtonElement>(null);
  const onCloseRef = useRef(onClose);
  onCloseRef.current = onClose;

  useEffect(() => {
    const opener = document.activeElement instanceof HTMLElement ? document.activeElement : null;
    closeRef.current?.focus();
    const onKey = (e: KeyboardEvent) => {
      if (e.key === "Escape") { e.preventDefault(); onCloseRef.current(); return; }
      if (e.key !== "Tab" || !dialogRef.current) return;
      const items = [...dialogRef.current.querySelectorAll<HTMLElement>(FOCUSABLE)];
      if (!items.length) return;
      const first = items[0], last = items[items.length - 1];
      if (e.shiftKey && document.activeElement === first) { e.preventDefault(); last.focus(); }
      else if (!e.shiftKey && document.activeElement === last) { e.preventDefault(); first.focus(); }
    };
    document.addEventListener("keydown", onKey);
    return () => {
      document.removeEventListener("keydown", onKey);
      if (opener && opener.isConnected) opener.focus();
    };
  }, []);

  return (
    <div className="modal-backdrop" onClick={onClose} role="presentation">
      <div className="modal" role="dialog" aria-modal="true" aria-labelledby={titleId} ref={dialogRef}
        onClick={(e) => e.stopPropagation()}>
        <button type="button" className="modal-close" onClick={onClose} aria-label="Close" ref={closeRef}><X size={18} /></button>
        {media}
        <div className="modal-body">
          {eyebrow}
          <h3 className="serif" id={titleId}>{title}</h3>
          {children}
        </div>
      </div>
    </div>
  );
}

/** Segment detail overlay — opened from Timeline cards and the filmstrip. */
export function SegmentModal({ index, onClose }: { index: number; onClose: () => void }) {
  const seg = data.segments[index];
  if (!seg) return null;
  const framesInSeg = Math.max(1, Math.round((seg.endMs - seg.startMs) / 300000));
  return (
    <Dialog title={seg.title} onClose={onClose}
      media={<img className="modal-photo" src={seg.photo} alt={seg.title} />}
      eyebrow={<p className="mono dim">{seg.start} – {seg.end} · {seg.place}</p>}>
      <p>{seg.summary}</p>
      <p className="mono dim">≈ {framesInSeg} frames in this segment · showcase data</p>
      {seg.certainty === "uncertain" && <UncertainBadge />}
    </Dialog>
  );
}

export const fmtBytes = (n: number) =>
  n >= 1e9 ? (n / 1e9).toFixed(1) + " GB" : n >= 1e6 ? (n / 1e6).toFixed(0) + " MB" : (n / 1e3).toFixed(0) + " KB";
