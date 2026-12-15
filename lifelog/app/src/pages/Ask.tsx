import { useMemo, useState } from "react";
import { Search, Clock3 } from "lucide-react";
import { data } from "../data";
import type { Answer } from "../data";
import { useApp } from "../components/store";
import { SectionTitle, UncertainBadge, NotFoundBadge } from "../components/shared";
import { matchQuestion } from "../lib/askMatch";

export default function Ask() {
  const { openSegment } = useApp();
  const answers = data.answers;
  const [query, setQuery] = useState("");
  const [picked, setPicked] = useState<Answer | null>(null);
  const [notFound, setNotFound] = useState(false);
  const [closest, setClosest] = useState<Answer | null>(null);

  const presets = useMemo(() => answers.slice(0, 10), [answers]);

  const submit = (q: string) => {
    const match = matchQuestion(q, answers);
    setPicked(match.kind === "exact" ? match.answer : null);
    setClosest(match.kind === "closest" ? match.answer : null);
    setNotFound(match.kind !== "exact");
  };

  const showAnswer = (a: Answer) => {
    setPicked(a); setNotFound(false); setClosest(null);
    document.getElementById("ask-result")?.scrollIntoView({ behavior: "smooth", block: "start" });
  };

  return (
    <div className="page">
      <SectionTitle index="04" title="Ask your day"
        sub="Answers carry evidence timestamps — tap to jump to the segment. No match means it says so." />
      <form className="ask-input" onSubmit={(e) => { e.preventDefault(); submit(query); }}>
        <input value={query} onChange={(e) => setQuery(e.target.value)}
          placeholder={answers[0] ? `e.g. ${answers[0].q}` : "Ask a question"}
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
              {closest
                ? "This question has no answer in the sample day. I won't answer a different question in its place."
                : "There is no evidence in the records that answers this. Recording may have been paused, or it was never captured. I won't invent an answer."}
            </p>
            {closest && (
              <p style={{ marginTop: 10 }}>
                Closest prepared question:{" "}
                <button type="button" className="q-chip" onClick={() => { setQuery(closest.q); showAnswer(closest); }}>{closest.q}</button>
              </p>
            )}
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
              Demo mode: answers only the {answers.length} prepared questions; anything else names the closest one or says not found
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
