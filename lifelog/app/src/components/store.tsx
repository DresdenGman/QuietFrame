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
  audioEnabled: boolean; setAudioEnabled: (v: boolean) => void;
  backupTarget: BackupTarget; setBackupTarget: (v: BackupTarget) => void;
  focusSegment: number | null; openSegment: (i: number) => void; clearFocus: () => void;
}

const Ctx = createContext<AppState | null>(null);

// ---------- persisted settings (validated on read) ----------
const PREFIX = "lifelog.";
// Contract: retention_days is 1..365 with a default of 14 (lifelog/docs/CONTRACTS.md §1).
export const RETENTION_OPTIONS = [7, 14, 30, 90, 180, 365] as const;
export const RETENTION_DEFAULT = 14;
// Contract: ANSWER_MIN is fixed at 0.70, the same gate as the navigation engine. Not a user setting.
export const ANSWER_MIN = 0.7;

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

// The app is English-only; drop the locale key older builds persisted. The confidence
// threshold used to be adjustable; the contract fixes it at ANSWER_MIN, so drop that too.
try { localStorage.removeItem(PREFIX + "locale"); localStorage.removeItem(PREFIX + "threshold"); } catch { /* ignore */ }

export function AppProvider({ children }: { children: ReactNode }) {
  const [page, setPage] = useState<PageKey>("today");
  const [theme, setThemeS] = useState<ThemeMode>(() => readEnum("theme", ["light", "dark", "system"] as const, "system"));
  const [paused, setPausedS] = useState(() => readBool("paused", false));
  const [localFirst, setLocalFirstS] = useState(() => readBool("localFirst", true));
  const [retentionDays, setRetentionDaysS] = useState(() =>
    readNumber("retention", RETENTION_DEFAULT, (n) => (RETENTION_OPTIONS as readonly number[]).includes(n)));
  // Contract: audio_enabled defaults to false and is turned on only with an explicit consent acknowledgement.
  const [audioEnabled, setAudioEnabledS] = useState(() => readBool("audioEnabled", false));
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
    audioEnabled, setAudioEnabled: (v) => { setAudioEnabledS(v); save("audioEnabled", v ? "1" : "0"); },
    // Contract: while local-first is on, backups go to the owner's NAS only (409 local_first_blocks_cloud).
    backupTarget: localFirst ? "nas" : backupTarget,
    setBackupTarget: (v) => { if (localFirst && v === "cloud") return; setBackupTargetS(v); save("backupTarget", v); },
    focusSegment,
    openSegment: (i) => { setFocusSegment(i); setPage("timeline"); },
    clearFocus: () => setFocusSegment(null),
  }), [page, theme, paused, localFirst, retentionDays, audioEnabled, backupTarget, focusSegment]);

  return <Ctx.Provider value={value}>{children}</Ctx.Provider>;
}

export function useApp() {
  const v = useContext(Ctx);
  if (!v) throw new Error("useApp outside provider");
  return v;
}
