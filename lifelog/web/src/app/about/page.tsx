import type { Metadata } from "next";
import { getUi } from "@/lib/request";
import { t } from "@/lib/i18n";

export const metadata: Metadata = { title: "About" };

export default async function AboutPage() {
  const { locale } = await getUi();
  const copy = t(locale);
  const paragraphs = [
    "Lifelog is an experimental research prototype. It does not guide navigation, and it is not a medical device or a certified aid.",
    "The year is a placeholder archive of the end state. Frames point at image slots, so later seasonal photographs appear by being added to the same registry.",
    "Answers cite only moments that are in the record. Items under the confidence floor wear an uncertain mark. Anything without a citation is left out. If it is not in the record, the page says so.",
    "Pause is a button in the header. Paused time is a hatched gap on the timeline, not a guess. While local-first is on, cloud models and cloud-drive backup stay off. A home NAS backup can still run.",
    "Type can grow. Pictures have descriptions. The day moves from the keyboard: arrows for a frame, shift plus arrows for five minutes, J and K for a stretch, slash for Ask, P to pause.",
  ];
  return (
    <article className="mx-auto max-w-page px-4 py-12 md:px-8">
      <h1 className="enter serif text-display">{copy.aboutTitle}</h1>
      <div className="mt-8 max-w-measure space-y-5 text-lg">
        {paragraphs.map((paragraph) => (
          <p key={paragraph}>{paragraph}</p>
        ))}
      </div>
    </article>
  );
}
