import type { Locale } from "@/lib/api/schemas";
import { withBasePath } from "@/lib/base-path";

export type Plate = { src: string; alt: { en: string } };

function plate(file: string, en: string): Plate {
  return { src: withBasePath(`/showcase/photos/${file}`), alt: { en } };
}

/** Seasonal plates for the year. April is the hero-day workbench, not one of these. */
export const MONTH_PLATES: Record<string, Plate> = {
  "2025-11": plate("year-12-lecture-hall-study-session.jpg", "Lecture hall study session"),
  "2025-12": plate("year-03-rainy-night-bus-stop-reflections.jpg", "Rainy night bus stop reflections"),
  "2026-01": plate("year-02-steaming-dumplings-shared-at-dinner.jpg", "Steaming dumplings shared at dinner"),
  "2026-02": plate("year-01-snowy-sidewalk-beside-a-warm-caf.jpg", "Snowy sidewalk beside a warm café"),
  "2026-03": plate("year-05-cherry-blossom-crosswalk-corner.jpg", "Cherry blossom crosswalk corner"),
  "2026-04": plate("pov-repair-cafe-workbench.jpg", "Repair café workbench with screws on a red toolbox"),
  "2026-05": plate("year-07-hands-planting-a-seedling-in-the-community-garden.jpg", "Hands planting a seedling in the community garden"),
  "2026-06": plate("year-08-sunny-coastal-boardwalk-to-the-beach.jpg", "Sunny coastal boardwalk to the beach"),
  "2026-07": plate("year-09-peach-slicing-in-a-sunlit-kitchen.jpg", "Peach slicing in a sunlit kitchen"),
  "2026-08": plate("year-10-twilight-concert-under-string-lights.jpg", "Twilight concert under string lights"),
  "2026-09": plate("year-16-twilight-rooftop-coffee-and-city-lights.jpg", "Twilight rooftop coffee and city lights"),
  "2026-10": plate("year-11-golden-journey-through-the-station.jpg", "Golden light along a station platform"),
  "2026-11": plate("year-14-sunlit-entryway-with-everyday-essentials.jpg", "Sunlit entryway with a wallet on the shelf"),
};

export const YEAR_HERO = plate("year-06-guide-dog-walk-by-the-lake.jpg", "Guide dog walk by the lake");

/** Last-seen plates only where the photograph actually shows the thing. */
export const OBJECT_PLATES: Record<string, Plate> = {
  keys: plate("pov-desk-keys-under-papers.jpg", "Keys partly hidden under papers on a desk"),
  wallet: plate("year-14-sunlit-entryway-with-everyday-essentials.jpg", "Wallet on a sunlit entryway shelf"),
  "desk lamp": plate("pov-repair-cafe-workbench.jpg", "Desk lamp over a repair café workbench"),
  "red toolbox": plate("pov-repair-cafe-workbench.jpg", "Red toolbox on a repair café workbench"),
};

export function plateAlt(item: Plate, locale: Locale): string {
  return item.alt[locale];
}
