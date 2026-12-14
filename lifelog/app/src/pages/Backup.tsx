import { HardDrive, Cloud, CheckCircle2, AlertCircle, Lock } from "lucide-react";
import { data } from "../data";
import { useApp } from "../components/store";
import { SectionTitle, fmtBytes } from "../components/shared";

export default function Backup() {
  const { backupTarget, setBackupTarget, localFirst } = useApp();
  const used = 0.62; // demo storage figure, labelled as showcase data below
  return (
    <div className="page">
      <SectionTitle index="07" title="Backup"
        sub="Back up to your own NAS. A cloud drive is available only when local-first is off." />
      <div className="grid2">
        <button className="plate" style={{ textAlign: "left", borderColor: backupTarget === "nas" ? "var(--ink)" : undefined, borderWidth: backupTarget === "nas" ? 2 : 1 }}
          onClick={() => setBackupTarget("nas")} aria-pressed={backupTarget === "nas"}>
          <HardDrive size={22} />
          <h3 className="serif" style={{ fontSize: "1.3rem", margin: "8px 0 4px" }}>Home NAS</h3>
          <p className="dim" style={{ fontSize: "0.92rem" }}>Stays on your own network. Synced nightly at 02:30 through an encrypted (rclone crypt) remote; each run is written to the egress log.</p>
          <p style={{ marginTop: 8 }}><span className="badge badge-ok">{backupTarget === "nas" ? "Active target" : "Available"}</span></p>
        </button>
        <button className="plate" style={{ textAlign: "left", borderColor: backupTarget === "cloud" ? "var(--ink)" : undefined, borderWidth: backupTarget === "cloud" ? 2 : 1 }}
          onClick={() => setBackupTarget("cloud")} aria-pressed={backupTarget === "cloud"} disabled={localFirst}
          aria-describedby={localFirst ? "cloud-blocked" : undefined}>
          <Cloud size={22} />
          <h3 className="serif" style={{ fontSize: "1.3rem", margin: "8px 0 4px" }}>Cloud drive</h3>
          <p className="dim" style={{ fontSize: "0.92rem" }}>Off-site safety net. Accepted only through an encrypted (rclone crypt) remote; the provider may keep its own trash copy of deleted files.</p>
          <p style={{ marginTop: 8 }}>{localFirst
            ? <span id="cloud-blocked" className="badge badge-notfound">Blocked while local-first is on</span>
            : <span className="badge badge-ok">{backupTarget === "cloud" ? "Active target" : "Available"}</span>}</p>
        </button>
      </div>

      <section className="plate">
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "baseline" }}>
          <h3 className="serif" style={{ fontSize: "1.25rem" }}>Storage</h3>
          <span className="mono dim"><Lock size={12} style={{ verticalAlign: -1 }} /> backups encrypted</span>
        </div>
        <div className="usage-bar" style={{ margin: "12px 0 6px" }}><div style={{ width: `${used * 100}%` }} /></div>
        <p className="mono dim">Showcase figures: 62% used · 43,705 frames · 436 h audio</p>
      </section>

      <section>
        <h3 className="serif" style={{ fontSize: "1.3rem", marginBottom: 6 }}>Recent runs</h3>
        <div className="table-scroll">
          <table className="log-table">
            <thead><tr><th>Started</th><th>Target</th><th>Files</th><th>Size</th><th>State</th></tr></thead>
            <tbody>
              {data.backups.map((b, i) => (
                <tr key={i}>
                  <td className="mono">{b.started}</td>
                  <td>{b.target === "nas" ? "NAS" : "Cloud"}</td>
                  <td>{b.files}</td><td>{fmtBytes(b.bytes)}</td>
                  <td>{b.state === "ok"
                    ? <span style={{ color: "var(--speech)", display: "inline-flex", gap: 5, alignItems: "center" }}><CheckCircle2 size={14} /> OK</span>
                    : <span style={{ color: "var(--danger)", display: "inline-flex", gap: 5, alignItems: "center" }}><AlertCircle size={14} /> {b.state}</span>}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>
    </div>
  );
}
