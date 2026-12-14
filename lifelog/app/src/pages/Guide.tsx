import { useEffect, useState } from "react";
import { Volume2, Play, Square } from "lucide-react";
import { data } from "../data";
import { ANSWER_MIN } from "../components/store";
import { SectionTitle, UncertainBadge } from "../components/shared";

/**
 * Guide — the glasses themselves: live scene narration.
 * Demo mode steps through the sample day's frame captions; anything below
 * the confidence threshold is announced as "uncertain", never guessed.
 */
export default function Guide() {
  const threshold = ANSWER_MIN;
  const [playing, setPlaying] = useState(false);
  const [idx, setIdx] = useState(0);
  const feed = data.guideFeed;

  useEffect(() => {
    if (!playing) return;
    const id = setInterval(() => setIdx((i) => Math.min(i + 1, feed.length - 1)), 2600);
    return () => clearInterval(id);
  }, [playing, feed.length]);
  useEffect(() => { if (idx >= feed.length - 1) setPlaying(false); }, [idx, feed.length]);

  const shown = feed.slice(0, idx + 1).reverse();
  return (
    <div className="page">
      <SectionTitle index="06" title="Glasses guide"
        sub="Live scene narration, simulated · below the threshold it says “uncertain”, never a guess" />
      <section className="plate">
        <div style={{ display: "flex", alignItems: "center", gap: 12, flexWrap: "wrap" }}>
          <Volume2 size={20} />
          <strong>Voice narration</strong>
          <span className="mono dim">{`confidence gate ${threshold.toFixed(2)} (fixed, same as the navigation engine)`}</span>
          <button className="pause-btn" style={{ width: "auto", padding: "10px 18px", marginLeft: "auto", fontSize: "0.98rem" }}
            onClick={() => { if (idx >= feed.length - 1) setIdx(0); setPlaying(!playing); }}>
            {playing ? <Square size={16} /> : <Play size={16} />} {playing ? "Stop" : "Play the sample day"}
          </button>
        </div>
      </section>
      <div className="guide-feed" aria-live="polite">
        {shown.map((g, i) => {
          const low = g.score !== null && g.score < threshold;
          return (
            <div className="guide-item" key={feed.length - i}>
              <span className="mono dim">{g.time}</span>
              <div>
                <p className="voice" style={{ color: low ? "var(--uncertain-fg)" : "var(--speech)" }}>
                  {low
                    ? `Uncertain: ${g.text}`
                    : g.text}
                </p>
                <p className="mono dim" style={{ marginTop: 3 }}>
                  {g.score !== null ? `${Math.round(g.score * 100)}%` : ""} {low && <UncertainBadge />}
                </p>
              </div>
            </div>
          );
        })}
      </div>
      <p className="dim" style={{ fontSize: "0.9rem" }}>
        This is the navigation-glasses principle: announce what is seen; when the view is unclear, say so plainly — never invent directions or obstacles.
      </p>
    </div>
  );
}
