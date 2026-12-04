import { useMemo, useState } from "react";
import { Search, Clock3 } from "lucide-react";
import { data } from "../data";
import type { Answer } from "../data";
import { useApp } from "../components/store";
import { SectionTitle, UncertainBadge, NotFoundBadge } from "../components/shared";

function matchScore(q: string, a: Answer): number {
  const query = q.toLowerCase().trim();
  if (!query) return 0;
  const target = (a.q + " " + a.a).toLowerCase();
  if (a.q.toLowerCase() === query) return 100;
  let score = 0;
  for (const w of query.split(/[\s,?.!]+/).filter((w) => w.length > 1)) {
    if (target.includes(w)) score += w.length;
  }
  return score;
}

export default function Ask() {
  const { openSegment } = useApp();
  const answers = data.answers;
  const [query, setQuery] = useState("");
  const [picked, setPicked] = useState<Answer | null>(null);
  const [notFound, setNotFound] = useState(false);

  const presets = useMemo(() => answers.slice(0, 10), [answers]);

  const submit = (q: string) => {
    const scored = answers.map((a) => ({ a, s: matchScore(q, a) })).sort((x, y) => y.s - x.s);
    if (scored.length && scored[0].s >= 4) { setPicked(scored[0].a); setNotFound(false); }
    else { setPicked(null); setNotFound(true); }
  };

  const showAnswer = (a: Answer) => {
    setPicked(a); setNotFound(false);
    document.getElementById("ask-result")?.scrollIntoView({ behavior: "smooth", block: "start" });
  };

  return (
    <div className="page">
      <SectionTitle index="04" title="Ask your day"
        sub="Answers carry evidence timestamps — tap to jump to the segment. No match means it says so." />
      <form className="ask-input" onSubmit={(e) => { e.preventDefault(); submit(query); }}>
        <input value={query} onChange={(e) => setQuery(e.target.value)}
          placeholder="e.g. Where did I put the screwdriver?"
          aria-label="Ask a question" />
        <button type="submit"><Search size={17} style={{ verticalAlign: -3 }} /> Ask</button>
      </form>
      <div className="q-list">
        {presets.map((a) => (
          <button key={a.id} className="q-chip" onClick={() => { setQuery(a.q); showAnswer(a); }}>{a.q}</button>
        ))}
      </div>

      <div id="ask-result">
        {notFound && (
          <div className="answer-card">
            <NotFoundBadge />
            <p style={{ marginTop: 10 }}>
              There is no evidence in the records that answers this. Recording may have been paused, or it was never captured. I won't invent an answer.
            </p>
          </div>
        )}
        {picked && (
          <article className={"answer-card" + (picked.uncertain ? " uncertain" : "")}>
            <p className="mono dim" style={{ marginBottom: 6 }}>{picked.q}</p>
            <p className="serif" style={{ fontSize: "1.28rem", lineHeight: 1.4 }}>{picked.a}</p>
            {picked.uncertain && <p style={{ marginTop: 10 }}><UncertainBadge /></p>}
            {picked.status === "not_found" && <p style={{ marginTop: 10 }}><NotFoundBadge /></p>}
            <div className="evidence-row">
              {picked.evidence.map((e, i) => {
                const seg = e.seg;
                return (
                  <button key={i} type="button" className={"ev-chip" + (e.certainty === "uncertain" ? " unc" : "")}
                    disabled={seg === null}
                    onClick={seg === null ? undefined : () => openSegment(seg)}
                    title={seg === null ? "No matching segment on the sample day" : "Open the segment"}>
                    <Clock3 size={12} /> {e.time} · {e.label}
                  </button>
                );
              })}
            </div>
            <p className="mono dim" style={{ marginTop: 10 }}>
              Demo mode: keyword match over the preset answer set (46 questions)
            </p>
          </article>
        )}
      </div>

      <section>
        <h3 className="serif" style={{ fontSize: "1.3rem", marginBottom: 10 }}>All preset questions</h3>
        <div className="q-list">
          {answers.map((a) => (
            <button key={a.id} className="q-chip" onClick={() => showAnswer(a)}>{a.q}</button>
          ))}
        </div>
      </section>
    </div>
  );
}
