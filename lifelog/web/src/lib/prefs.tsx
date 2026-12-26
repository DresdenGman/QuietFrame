"use client";

import { createContext, useContext, useEffect, useMemo, useState } from "react";
import type { AuditEntry } from "@/lib/privacy-defaults";
import type { Locale } from "@/lib/api/schemas";
import { BASE_PATH } from "@/lib/base-path";

const STORAGE_KEY = "ll_showcase_state";

export type ShowcaseOverrides = {
  paused: boolean;
  retentionDays: number;
  localFirst: boolean;
  audioEnabled: boolean;
  faceBlur: boolean;
  locationEnabled: boolean;
  keepRawAudio: boolean;
  cloudVision: boolean;
  backupEnabled: boolean;
  backupTarget: "nas" | "cloud";
  speakerNames: Record<string, string>;
  pausedAt: number | null;
  pausedUntil: number | null;
};

type DialogName = "resume" | "cloud" | "audio" | null;

type PrefsValue = {
  privacyAudit: AuditEntry[];
  locale: Locale;
  theme: "light" | "dark";
  large: boolean;
  overrides: ShowcaseOverrides;
  dialog: DialogName;
  setTheme: (theme: "light" | "dark") => void;
  toggleLarge: () => void;
  pause: () => void;
  askResume: () => void;
  confirmResume: () => void;
  closeDialog: () => void;
  requestCloudOff: () => void;
  confirmCloudOff: () => void;
  requestAudio: () => void;
  confirmAudio: () => void;
  pauseFor: (seconds: number) => void;
  update: (patch: Partial<ShowcaseOverrides>) => void;
  setSpeakerName: (id: string, name: string) => void;
};

const PrefsContext = createContext<PrefsValue | null>(null);

function writeCookie(name: string, value: string) {
  // Scope to the site prefix so other project sites on the same github.io host never see these.
  document.cookie = `${name}=${encodeURIComponent(value)}; Path=${BASE_PATH || "/"}; Max-Age=31536000; SameSite=Lax`;
}

export function PrefsProvider({
  initialLocale,
  initialTheme,
  initialLarge,
  initialOverrides,
  privacyAudit,
  children,
}: {
  initialLocale: Locale;
  initialTheme: "light" | "dark";
  initialLarge: boolean;
  initialOverrides: ShowcaseOverrides;
  privacyAudit: AuditEntry[];
  children: React.ReactNode;
}) {
  const locale = initialLocale;
  const [theme, setThemeState] = useState(initialTheme);
  const [large, setLarge] = useState(initialLarge);
  const [overrides, setOverrides] = useState(initialOverrides);
  const [dialog, setDialog] = useState<DialogName>(null);
  const [ready, setReady] = useState(false);

  // The static export cannot read cookies on the server, so the provider
  // restores theme / large-text from cookies once on mount.
  // Without this, every full page load silently reset dark mode and
  // large text — core preferences for low-vision readers.
  useEffect(() => {
    const jar = new Map(
      document.cookie
        .split(";")
        .map((part) => part.trim().split("=") as [string, string])
        .filter(([name]) => name)
        // Browsers list the most specific path first; reverse so it wins over a
        // legacy Path=/ cookie with the same name when the Map is built.
        .reverse()
        .map(([name, value]) => [name, decodeURIComponent(value ?? "")] as [string, string]),
    );
    const savedTheme = jar.get("ll_theme");
    if (savedTheme === "dark" || savedTheme === "light") {
      setThemeState(savedTheme);
      document.documentElement.classList.toggle("dark", savedTheme === "dark");
    }
    if (jar.get("ll_large") === "1") {
      setLarge(true);
      document.documentElement.dataset.large = "1";
    }
  }, []);

  useEffect(() => {
    try {
      const raw = localStorage.getItem(STORAGE_KEY);
      if (raw) {
        const saved = JSON.parse(raw) as Partial<ShowcaseOverrides>;
        setOverrides((current) => ({
          ...current,
          ...saved,
          speakerNames: { ...current.speakerNames, ...(saved.speakerNames ?? {}) },
        }));
      }
    } catch {
      localStorage.removeItem(STORAGE_KEY);
    }
    setReady(true);
  }, []);

  useEffect(() => {
    if (!ready) return;
    localStorage.setItem(STORAGE_KEY, JSON.stringify(overrides));
  }, [overrides, ready]);

  useEffect(() => {
    if (!overrides.pausedUntil) return;
    const remaining = overrides.pausedUntil - Date.now();
    if (remaining <= 0) {
      setOverrides((current) => ({ ...current, paused: false, pausedAt: null, pausedUntil: null }));
      return;
    }
    const timer = window.setTimeout(() => {
      setOverrides((current) => ({ ...current, paused: false, pausedAt: null, pausedUntil: null }));
    }, remaining);
    return () => window.clearTimeout(timer);
  }, [overrides.pausedUntil]);

  const value = useMemo<PrefsValue>(() => {
    const update = (patch: Partial<ShowcaseOverrides>) => {
      setOverrides((current) => ({ ...current, ...patch }));
    };
    return {
      locale,
      theme,
      large,
      overrides,
      privacyAudit,
      dialog,
      setTheme: (next) => {
        writeCookie("ll_theme", next);
        document.documentElement.classList.toggle("dark", next === "dark");
        setThemeState(next);
      },
      toggleLarge: () => {
        setLarge((current) => {
          const next = !current;
          writeCookie("ll_large", next ? "1" : "0");
          document.documentElement.dataset.large = next ? "1" : "0";
          return next;
        });
      },
      // Also turns a timed pause into an open-ended one; keep its start time.
      pause: () =>
        setOverrides((current) => ({
          ...current,
          paused: true,
          pausedAt: current.pausedAt ?? Date.now(),
          pausedUntil: null,
        })),
      pauseFor: (seconds) => {
        const now = Date.now();
        update({ paused: true, pausedAt: now, pausedUntil: now + seconds * 1000 });
      },
      askResume: () => setDialog("resume"),
      confirmResume: () => {
        update({ paused: false, pausedAt: null, pausedUntil: null });
        setDialog(null);
      },
      closeDialog: () => setDialog(null),
      requestCloudOff: () => setDialog("cloud"),
      confirmCloudOff: () => {
        update({ localFirst: false });
        setDialog(null);
      },
      requestAudio: () => setDialog("audio"),
      confirmAudio: () => {
        update({ audioEnabled: true });
        setDialog(null);
      },
      update,
      setSpeakerName: (id, name) => {
        setOverrides((current) => ({
          ...current,
          speakerNames: { ...current.speakerNames, [id]: name },
        }));
      },
    };
  }, [dialog, large, locale, overrides, privacyAudit, theme]);

  return <PrefsContext.Provider value={value}>{children}</PrefsContext.Provider>;
}

export function usePrefs(): PrefsValue {
  const value = useContext(PrefsContext);
  if (!value) throw new Error("usePrefs must be used inside PrefsProvider");
  return value;
}
