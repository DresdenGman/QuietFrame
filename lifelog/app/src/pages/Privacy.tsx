import { useState } from "react";
import { Trash2, ShieldCheck } from "lucide-react";
import { data } from "../data";
import { useApp, RETENTION_OPTIONS, RETENTION_DEFAULT } from "../components/store";
import { SectionTitle, Toggle, fmtBytes } from "../components/shared";

export default function Privacy() {
  const app = useApp();
  const [confirmPurge, setConfirmPurge] = useState(false);
  const [purged, setPurged] = useState(false);
  const [askAudio, setAskAudio] = useState(false);
  const [audioAck, setAudioAck] = useState(false);
  const [askCloud, setAskCloud] = useState(false);
  const onAudio = (v: boolean) => {
    if (!v) { app.setAudioEnabled(false); return; }
    setAudioAck(false); setAskAudio(true);
  };
  const onLocalFirst = (v: boolean) => {
    if (v) { app.setLocalFirst(true); setAskCloud(false); return; }
    setAskCloud(true);
  };
  return (
    <div className="page">
      <SectionTitle index="08" title="Privacy"
        sub="Stop capture any time. Data stays local by default; every byte sent out is logged." />
      <section className="plate">
        <div className="row">
          <div className="row-main">
            <div className="row-title">Pause recording</div>
            <div className="row-sub">Glasses and watch stop capturing immediately. Mirrors the big button on Today.</div>
          </div>
          <Toggle on={app.paused} onChange={app.setPaused} label="Pause recording" />
        </div>
        <div className="row">
          <div className="row-main">
            <div className="row-title">Local-first</div>
            <div className="row-sub">While this is on, no cloud model is called: answers come from on-device extraction or a local model. The only thing allowed off this device is an encrypted backup to your own NAS, and each run is written to the log below.</div>
          </div>
          <Toggle on={app.localFirst} onChange={onLocalFirst} label="Local-first" />
        </div>
        {askCloud && (
          <div className="row" style={{ display: "block" }}>
            <p style={{ marginBottom: 8 }}>
              Turning local-first off allows a cloud model (DeepSeek) to receive evidence text — transcripts, captions and OCR, never record ids — and allows a cloud backup through an encrypted remote. Every send is logged.
            </p>
            <div style={{ display: "flex", gap: 10, flexWrap: "wrap" }}>
              <button className="danger-btn" onClick={() => { app.setLocalFirst(false); setAskCloud(false); }}>Turn local-first off</button>
              <button className="text-btn" onClick={() => setAskCloud(false)}>Keep it on</button>
            </div>
          </div>
        )}
        <div className="row">
          <div className="row-main">
            <div className="row-title">Ambient audio</div>
            <div className="row-sub">Off by default. The watch records audio only after you confirm that the people around you may be recorded.</div>
          </div>
          <Toggle on={app.audioEnabled} onChange={onAudio} label="Ambient audio" />
        </div>
        {askAudio && (
          <div className="row" style={{ display: "block" }}>
            <label style={{ display: "flex", gap: 8, alignItems: "flex-start", marginBottom: 8 }}>
              <input type="checkbox" checked={audioAck} onChange={(e) => setAudioAck(e.target.checked)} />
              <span>I will tell the people I talk to that audio is being recorded, and I will pause recording where that is not allowed.</span>
            </label>
            <div style={{ display: "flex", gap: 10, flexWrap: "wrap" }}>
              <button className="danger-btn" disabled={!audioAck}
                onClick={() => { app.setAudioEnabled(true); setAskAudio(false); }}>Turn audio on</button>
              <button className="text-btn" onClick={() => setAskAudio(false)}>Cancel</button>
            </div>
          </div>
        )}
        <div className="row">
          <div className="row-main">
            <div className="row-title">Auto-delete</div>
            <div className="row-sub">{`A day is deleted in full once it is older than this window: frames, audio, transcripts, captions, image embeddings, summaries and search rows. Only a purge log of counts remains. Lowering the window does not delete right away. Default ${RETENTION_DEFAULT} days.`}</div>
          </div>
          <select value={app.retentionDays} onChange={(e) => app.setRetentionDays(Number(e.target.value))}
            aria-label="Retention days">
            {RETENTION_OPTIONS.map((d) => <option key={d} value={d}>{d} days</option>)}
          </select>
        </div>
      </section>

      <section>
        <h3 className="serif" style={{ fontSize: "1.3rem", marginBottom: 6 }}>
          <ShieldCheck size={18} style={{ verticalAlign: -2 }} /> Egress log
        </h3>
        <p className="dim" style={{ fontSize: "0.9rem", marginBottom: 6 }}>
          Every send to a cloud model is recorded: time, purpose, bytes, and what was included.
        </p>
        <div className="table-scroll">
          <table className="log-table">
            <thead><tr><th>Time</th><th>Purpose</th><th>Items</th><th>Bytes</th></tr></thead>
            <tbody>
              {data.egress.map((e, i) => (
                <tr key={i}>
                  <td className="mono">{e.ts}</td>
                  <td>{e.purpose}</td>
                  <td className="mono dim">{Object.entries(e.items).map(([k, v]) => `${k}×${v}`).join(" · ") || "—"}</td>
                  <td>{fmtBytes(e.bytes)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>

      <section className="plate" style={{ borderColor: "var(--danger)" }}>
        <h3 className="serif" style={{ fontSize: "1.25rem", color: "var(--danger)" }}>Delete records</h3>
        <p className="dim" style={{ fontSize: "0.92rem", margin: "6px 0 12px" }}>
          Permanently delete a whole day: frames, audio, transcripts, summaries and search rows. This cannot be undone on this device; the deletion itself leaves an audit entry of counts. An existing backup drops the day at its next run, and a cloud provider may keep its own trash copy for a while.
        </p>
        {!confirmPurge && !purged && (
          <button className="danger-btn" onClick={() => setConfirmPurge(true)}>
            <Trash2 size={15} style={{ verticalAlign: -2 }} /> {"Delete the sample day (2026-04-18)…"}
          </button>
        )}
        {confirmPurge && !purged && (
          <div style={{ display: "flex", gap: 10, flexWrap: "wrap", alignItems: "center" }}>
            <span>Really delete this day permanently?</span>
            <button className="danger-btn" onClick={() => setPurged(true)}>Confirm delete</button>
            <button className="text-btn" onClick={() => setConfirmPurge(false)}>Cancel</button>
          </div>
        )}
        {purged && <p style={{ color: "var(--danger)" }}>Demo mode: nothing was actually deleted — the showcase data is unchanged.</p>}
        <div style={{ marginTop: 14 }}>
          <p className="stat-label" style={{ marginBottom: 6 }}>Past deletions</p>
          {data.purges.map((p, i) => (
            <p key={i} className="mono dim" style={{ marginBottom: 3 }}>
              {p.ts} · {p.trigger} · {p.days.join(", ") || "—"} · {p.frames} frames · {fmtBytes(p.bytes)}
            </p>
          ))}
        </div>
      </section>
    </div>
  );
}
