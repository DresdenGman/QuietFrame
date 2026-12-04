import { useApp, THRESHOLD_MIN, THRESHOLD_MAX } from "../components/store";
import type { ThemeMode } from "../components/store";
import { SectionTitle } from "../components/shared";

export default function Settings() {
  const app = useApp();
  const themes: { v: ThemeMode; label: string }[] = [
    { v: "light", label: "Light" },
    { v: "dark", label: "Dark" },
    { v: "system", label: "System" },
  ];
  return (
    <div className="page">
      <SectionTitle index="09" title="Settings" sub="Theme and recognition behaviour" />
      <section className="plate">
        <div className="row">
          <div className="row-main"><div className="row-title">Theme</div>
            <div className="row-sub">Archive paper light / ink dark</div></div>
          <div className="seg-btns" role="group" aria-label="Theme">
            {themes.map((th) => (
              <button key={th.v} aria-pressed={app.theme === th.v} onClick={() => app.setTheme(th.v)}>{th.label}</button>
            ))}
          </div>
        </div>
        <div className="row" style={{ display: "block" }}>
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "baseline" }}>
            <div className="row-title">Confidence threshold</div>
            <span className="mono">{app.threshold.toFixed(2)}</span>
          </div>
          <div className="row-sub" style={{ marginBottom: 8 }}>
            {"Results below this score are announced as “uncertain” and never presented as fact. Default 0.70, matching the glasses firmware."}
          </div>
          <input type="range" min={THRESHOLD_MIN} max={THRESHOLD_MAX} step={0.01} value={app.threshold}
            onChange={(e) => app.setThreshold(Number(e.target.value))}
            aria-label="Confidence threshold" />
        </div>
      </section>

      <section className="plate">
        <h3 className="serif" style={{ fontSize: "1.3rem", marginBottom: 8 }}>About</h3>
        <p style={{ marginBottom: 8 }}>
          Lifelog is the companion app for the AI navigation glasses: it turns frame captures and watch audio into an archive you can replay, search, and trust — because it admits what it doesn't know.
        </p>
        <p style={{ marginBottom: 8 }}>
          <strong>Prototype statement.</strong>{" "}
          This app is a research prototype. It is not a medical device, has not been clinically validated or certified, and does not replace a white cane, a guide dog, orientation-and-mobility training, or your own judgement.
        </p>
        <p className="mono dim">
          Version {__APP_VERSION__} · front-end demo · data: fictional showcase set (sample day 2026-04-18)
          <br />Open source: github.com/DresdenGman/QuietFrame
        </p>
      </section>
    </div>
  );
}
