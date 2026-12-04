import { createContext, useContext, useEffect, useMemo, useState, type ReactNode } from "react";

export type PageKey = "today" | "timeline" | "summary" | "ask" | "objects" | "guide" | "backup" | "privacy" | "settings";
export type ThemeMode = "light" | "dark" | "system";
export type BackupTarget = "nas" | "cloud";

interface AppState {
  page: PageKey; go: (p: PageKey) => void;
  theme: ThemeMode; setTheme: (t: ThemeMode) => void;
  paused: boolean; setPaused: (v: boolean) => void;
  localFirst: boolean; setLocalFirst: (v: boolean) => void;
  retentionDays: number; setRetentionDays: (n: number) => void;
  threshold: number; setThreshold: (n: number) => void;
  backupTarget: BackupTarget; setBackupTarget: (v: BackupTarget) => void;
  focusSegment: number | null; openSegment: (i: number) => void; clearFocus: () => void;
}

const Ctx = createContext<AppState | null>(null);

// ---------- persisted settings (validated on read) ----------
const PREFIX = "lifelog.";
export const RETENTION_OPTIONS = [30, 90, 180, 365] as const;
export const THRESHOLD_MIN = 0.5;
export const THRESHOLD_MAX = 0.95;

function read(k: string): string | null {
  try { return localStorage.getItem(PREFIX + k); } catch { return null; }
}
function save(k: string, v: string) {
  try { localStorage.setItem(PREFIX + k, v); } catch { /* storage unavailable: keep in memory only */ }
}
function readEnum<T extends string>(k: string, allowed: readonly T[], d: T): T {
  const v = read(k);
  return v !== null && (allowed as readonly string[]).includes(v) ? (v as T) : d;
}
function readBool(k: string, d: boolean): boolean {
  const v = read(k);
  return v === "1" ? true : v === "0" ? false : d;
}
function readNumber(k: string, d: number, ok: (n: number) => boolean): number {
  const v = read(k);
  if (v === null) return d;
  const n = Number(v);
  return Number.isFinite(n) && ok(n) ? n : d;
}

const DARK_QUERY = "(prefers-color-scheme: dark)";

// The app is English-only; drop the locale key older builds persisted.
try { localStorage.removeItem(PREFIX + "locale"); } catch { /* ignore */ }

export function AppProvider({ children }: { children: ReactNode }) {
  const [page, setPage] = useState<PageKey>("today");
  const [theme, setThemeS] = useState<ThemeMode>(() => readEnum("theme", ["light", "dark", "system"] as const, "system"));
  const [paused, setPausedS] = useState(() => readBool("paused", false));
  const [localFirst, setLocalFirstS] = useState(() => readBool("localFirst", true));
  const [retentionDays, setRetentionDaysS] = useState(() =>
    readNumber("retention", 365, (n) => (RETENTION_OPTIONS as readonly number[]).includes(n)));
  const [threshold, setThresholdS] = useState(() =>
    readNumber("threshold", 0.7, (n) => n >= THRESHOLD_MIN && n <= THRESHOLD_MAX));
  const [backupTarget, setBackupTargetS] = useState<BackupTarget>(() => readEnum("backupTarget", ["nas", "cloud"] as const, "nas"));
  const [focusSegment, setFocusSegment] = useState<number | null>(null);
  const [systemDark, setSystemDark] = useState(() => window.matchMedia(DARK_QUERY).matches);

  // Follow OS light/dark changes while the app is open.
  useEffect(() => {
    const mq = window.matchMedia(DARK_QUERY);
    const onChange = (e: MediaQueryListEvent) => setSystemDark(e.matches);
    setSystemDark(mq.matches);
    mq.addEventListener("change", onChange);
    return () => mq.removeEventListener("change", onChange);
  }, []);

  useEffect(() => {
    const dark = theme === "dark" || (theme === "system" && systemDark);
    document.documentElement.classList.toggle("dark", dark);
  }, [theme, systemDark]);

  const value = useMemo<AppState>(() => ({
    page, go: (p) => { setPage(p); window.scrollTo({ top: 0 }); },
    theme, setTheme: (v) => { setThemeS(v); save("theme", v); },
    paused, setPaused: (v) => { setPausedS(v); save("paused", v ? "1" : "0"); },
    localFirst, setLocalFirst: (v) => { setLocalFirstS(v); save("localFirst", v ? "1" : "0"); },
    retentionDays, setRetentionDays: (n) => { setRetentionDaysS(n); save("retention", String(n)); },
    threshold, setThreshold: (n) => { setThresholdS(n); save("threshold", String(n)); },
    backupTarget, setBackupTarget: (v) => { setBackupTargetS(v); save("backupTarget", v); },
    focusSegment,
    openSegment: (i) => { setFocusSegment(i); setPage("timeline"); },
    clearFocus: () => setFocusSegment(null),
  }), [page, theme, paused, localFirst, retentionDays, threshold, backupTarget, focusSegment]);

  return <Ctx.Provider value={value}>{children}</Ctx.Provider>;
}

export function useApp() {
  const v = useContext(Ctx);
  if (!v) throw new Error("useApp outside provider");
  return v;
}
