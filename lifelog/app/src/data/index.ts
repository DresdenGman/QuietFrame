import demo from "./demo.json";

export interface Segment {
  id: string; startMs: number; endMs: number; start: string; end: string;
  certainty: string; photo: string;
  title: string; summary: string; place: string;
}
export interface SummaryItem { text: string; certainty: string }
export interface DaySummary {
  headline: string; places: SummaryItem[]; activities: SummaryItem[];
  people: SummaryItem[]; quotes: SummaryItem[]; uncertain: SummaryItem[];
}
export interface Evidence { label: string; time: string; certainty: string; seg: number | null }
export interface Answer {
  id: string; q: string; a: string; status: string; uncertain: boolean; evidence: Evidence[];
}
export interface Sighting {
  day: string; time: string; place: string; score: number; certainty: string;
  bbox?: { x: number; y: number; w: number; h: number } | null; frame?: string;
}
export interface TrackedObject {
  key: string; name: string; note: string; status: string; photo: string;
  last: Sighting | null; newerUncertain: Sighting | null; sightings: (Sighting | null)[];
}
export interface GuideItem { time: string; text: string; certainty: string; score: number | null }

export const data = demo as unknown as {
  day: string; today: string; segments: Segment[];
  summary: DaySummary;
  answers: Answer[];
  objects: TrackedObject[]; guideFeed: GuideItem[];
  backups: { started: string; state: string; target: string; files: number; bytes: number }[];
  egress: { ts: string; purpose: string; host: string; bytes: number; items: Record<string, number> }[];
  purges: { ts: string; trigger: string; days: string[]; frames: number; bytes: number }[];
  settings: {
    retention_days: number; local_first: boolean; audio_enabled: boolean; face_blur: boolean;
    location_enabled: boolean; cloud_vision_enabled: boolean; capture_paused: boolean;
    frame_interval_s: number;
    backup: { enabled: boolean; target_type: string; encrypted: boolean; schedule_local: string };
  };
  year: {
    days_total: number; days_captured: number; hours_captured: number; frames: number;
    questions_asked: number; objects_found: number; uncertain_items: number; days_with_uncertain: number;
    backups_ok_last_30: number; tracked_objects: number;
    top_places: { place: string; days: number }[];
  };
  framesTotal: number;
};

export const L = {
  appName: "Lifelog",
  tagline: "QuietFrame · Memory Archive",
  demoBanner:
    "Front-end demo — all records on this device are fictional showcase data (sample day 2026-04-18). No real capture is running.",
  more: "More",
  uncertain: "uncertain",
  notFound: "not in records",
  confident: "confident",
} as const;

export const NAV_LABELS: Record<string, string> = {
  today: "Today", timeline: "Timeline", summary: "Summary", ask: "Ask",
  objects: "Objects", guide: "Guide", backup: "Backup", privacy: "Privacy",
  settings: "Settings",
};
