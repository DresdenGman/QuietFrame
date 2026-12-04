import { data } from "../data";
import { SectionTitle, UncertainBadge } from "../components/shared";
import type { SummaryItem } from "../data";

function Block({ title, items }: { title: string; items: SummaryItem[] }) {
  if (!items.length) return null;
  return (
    <section className="plate">
      <h3 className="serif" style={{ fontSize: "1.3rem", marginBottom: 8 }}>{title}</h3>
      {items.map((it, i) => (
        <p key={i} style={{ marginBottom: 8 }}>
          {it.text} {it.certainty === "uncertain" && <UncertainBadge />}
        </p>
      ))}
    </section>
  );
}

export default function Summary() {
  const s = data.summary;
  const y = data.year;
  return (
    <div className="page">
      <SectionTitle index="03" title="Daily summary"
        sub="Generated from the day's records · unsure items are labelled, never hidden" />
      <p className="serif" style={{ fontSize: "1.55rem", lineHeight: 1.3 }}>{s.headline}</p>
      <Block title="Where you went" items={s.places} />
      <Block title="What you did" items={s.activities} />
      <Block title="Who you met" items={s.people} />
      <Block title="What was said" items={s.quotes} />
      {s.uncertain.length > 0 && (
        <section className="plate" style={{ borderStyle: "dashed", borderColor: "var(--uncertain-rule)" }}>
          <h3 className="serif" style={{ fontSize: "1.3rem", marginBottom: 8 }}>Marked uncertain</h3>
          {s.uncertain.map((it, i) => <p key={i} style={{ marginBottom: 8 }}>{it.text} <UncertainBadge /></p>)}
        </section>
      )}
      <section>
        <h3 className="serif" style={{ fontSize: "1.3rem", marginBottom: 10 }}>The year in numbers</h3>
        <div className="grid3">
          <div className="plate"><div className="stat-num">{y.days_captured}<span className="dim" style={{ fontSize: "1rem" }}> / {y.days_total}</span></div><div className="stat-label">Days captured</div></div>
          <div className="plate"><div className="stat-num">{y.frames.toLocaleString("en-US")}</div><div className="stat-label">Frames</div></div>
          <div className="plate"><div className="stat-num">{y.questions_asked}</div><div className="stat-label">Questions asked</div></div>
          <div className="plate"><div className="stat-num">{y.objects_found}</div><div className="stat-label">Objects found</div></div>
          <div className="plate"><div className="stat-num">{y.uncertain_items}</div><div className="stat-label">Items marked uncertain</div></div>
          <div className="plate"><div className="stat-num">{y.backups_ok_last_30}<span className="dim" style={{ fontSize: "1rem" }}> / 30</span></div><div className="stat-label">Backups OK · 30 days</div></div>
        </div>
      </section>
    </div>
  );
}
