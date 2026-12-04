import type { Metadata } from "next";
import Link from "next/link";

export const metadata: Metadata = { title: "Page not found" };

export default function NotFound() {
  return (
    <article className="mx-auto max-w-page px-6 py-16">
      <h1 className="serif text-display">404</h1>
      <p className="mt-4 max-w-measure">
        This page is not part of the Lifelog showcase. If you followed a date, it may be outside the
        archived year.
      </p>
      <p className="mt-6 flex flex-wrap gap-x-6 gap-y-2">
        <Link href="/" className="underline">
          Back to the year
        </Link>
        <Link href="/ask" className="underline">
          Ask your day
        </Link>
      </p>
    </article>
  );
}
