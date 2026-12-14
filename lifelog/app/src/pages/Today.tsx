import { Pause, Play, Glasses, Watch, Smartphone, Monitor, CloudUpload, MapPin } from "lucide-react";
import { data } from "../data";
import { useApp } from "../components/store";
import { SectionTitle } from "../components/shared";

export default function Today() {
  const { paused, setPaused, go, audioEnabled } = useApp();
  const places = [...new Set(data.segments.map((s) => s.place))];
  const devices = [
    { icon: Glasses, name: "QuietFrame", status: paused ? "Paused" : "Capturing · 1 frame / 5 min", live: !paused },
    { icon: Watch, name: "Apple Watch", status: paused ? "Paused" : audioEnabled ? "Recording · ambient audio" : "Audio off · turn on in Privacy", live: !paused && audioEnabled },
    { icon: Smartphone, name: "Phone", status: "Synced · just now", live: true },
    { icon: Monitor, name: "Computer", status: "Synced · backup done 02:30", live: true },
  ];
  return (
    <div className="page">
      <SectionTitle index="01" title="Today"
        sub="Saturday, 18 April 2026 · sample day" />
      <section className={"plate rec-card" + (paused ? " paused" : "")} aria-label="recording status">
        <div style={{ display: "flex", alignItems: "center", gap: 10 }}>
          <span className={"rec-dot" + (paused ? " paused" : "")} />
          <strong style={{ fontSize: "1.15rem" }}>
            {paused ? "Recording paused" : "Recording"}
          </strong>
          <span className="badge badge-ok" style={{ marginLeft: "auto" }}>
            <CloudUpload size={12} /> Auto-sync on
          </span>
        </div>
        <p className="dim" style={{ marginTop: 8, fontSize: "0.92rem" }}>
          {paused
            ? "Glasses and watch have stopped capturing. Existing records are untouched."
            : audioEnabled
              ? "The glasses capture a frame every few minutes and the watch records audio; new segments sync to phone and computer automatically."
              : "The glasses capture a frame every few minutes; audio is off until you turn it on in Privacy. New segments sync to phone and computer automatically."}
        </p>
        <div style={{ marginTop: 14 }}>
          <button className={"pause-btn" + (paused ? " resume" : "")} onClick={() => setPaused(!paused)}>
            {paused ? <Play size={20} /> : <Pause size={20} />}
            {paused ? "Resume recording" : "Pause recording"}
          </button>
        </div>
      </section>

      <section>
        <div className="grid3">
          <div className="plate"><div className="stat-num">{data.framesTotal}</div><div className="stat-label">Frames today</div></div>
          <div className="plate"><div className="stat-num">{data.segments.length}</div><div className="stat-label">Segments</div></div>
          <div className="plate"><div className="stat-num">{places.length}</div><div className="stat-label">Places</div></div>
        </div>
        <p className="dim" style={{ marginTop: 10, display: "flex", gap: 6, alignItems: "center", fontSize: "0.9rem" }}>
          <MapPin size={14} /> {places.join(" · ")}
        </p>
      </section>

      <section className="plate">
        <h3 className="serif" style={{ fontSize: "1.25rem", marginBottom: 4 }}>Devices</h3>
        {devices.map((d) => (
          <div className="device-row" key={d.name}>
            <span className="device-ic"><d.icon size={19} /></span>
            <div style={{ flex: 1, minWidth: 0 }}>
              <div style={{ fontWeight: 500 }}>{d.name}</div>
              <div className="dim" style={{ fontSize: "0.88rem" }}>{d.status}</div>
            </div>
            <span className={"badge " + (d.live ? "badge-ok" : "badge-notfound")}>{d.live ? "online" : "paused"}</span>
          </div>
        ))}
        <button className="text-btn" style={{ marginTop: 12 }} onClick={() => go("timeline")}>
          Replay today's timeline →
        </button>
      </section>
    </div>
  );
}
