import type { Metadata } from "next";
import tokens from "../../design-tokens.json";
import { SiteChrome } from "@/components/site-chrome";
import { showcase } from "@/lib/api/showcase";
import { getClient } from "@/lib/api/client";
import { fontClassName } from "@/lib/fonts";
import { PrefsProvider, type ShowcaseOverrides } from "@/lib/prefs";
import { getUi } from "@/lib/request";
import { withBasePath } from "@/lib/base-path";
import "./globals.css";

export const metadata: Metadata = {
  metadataBase: new URL(process.env.NEXT_PUBLIC_SITE_URL ?? "https://dresdengman.github.io"),
  title: { default: "Lifelog", template: "%s · Lifelog" },
  description: "One day, remembered — with receipts.",
  robots: { index: false, follow: false },
  openGraph: {
    title: "Lifelog",
    description: "One day, remembered — with receipts.",
    images: [{ url: withBasePath("/showcase/brand/og-image.jpg"), width: 1600, height: 839, alt: "Lifelog" }],
  },
};

const RESTORE_PREFS = `(function(){try{var j={};document.cookie.split(";").forEach(function(p){var i=p.indexOf("=");var k=p.slice(0,i).trim();if(k&&!(k in j))j[k]=decodeURIComponent(p.slice(i+1));});var d=document.documentElement;if(j.ll_theme==="dark")d.classList.add("dark");if(j.ll_large==="1")d.dataset.large="1";}catch(e){}})();`;

function colorVars(colors: Record<string, string>): string {
  return Object.entries(colors)
    .map(([key, value]) => `--${key}:${value}`)
    .join(";");
}

export default async function RootLayout({ children }: { children: React.ReactNode }) {
  const ui = await getUi();
  const client = getClient();
  const [privacy, backup, devices] = await Promise.all([
    client.getPrivacy(),
    client.getBackupConfig(),
    client.listDevices(),
  ]);
  const lastSync = devices.devices.reduce<number | null>((latest, device) => {
    if (device.last_seen_ms === null) return latest;
    return latest === null ? device.last_seen_ms : Math.max(latest, device.last_seen_ms);
  }, null);
  const initialOverrides: ShowcaseOverrides = {
    paused: privacy.capture_paused,
    retentionDays: privacy.retention_days,
    localFirst: privacy.local_first,
    audioEnabled: privacy.audio_enabled,
    faceBlur: privacy.face_blur,
    locationEnabled: privacy.location_enabled,
    keepRawAudio: privacy.keep_raw_audio,
    cloudVision: privacy.cloud_vision_enabled,
    backupEnabled: backup.enabled,
    backupTarget: backup.target_type === "cloud" ? "cloud" : "nas",
    speakerNames: {},
    pausedAt: null,
    pausedUntil: null,
  };
  const light = colorVars(tokens.color.light);
  const dark = colorVars(tokens.color.dark);
  return (
    <html suppressHydrationWarning lang="en" className={ui.theme === "dark" ? "dark" : undefined} data-large={ui.large ? "1" : "0"}>
      <head>
        <style>{`:root{${light}}html.dark{${dark}}`}</style>
        {/* Apply saved theme / large text before first paint, so a
            static page load never flashes light mode at a dark-mode reader. */}
        <script dangerouslySetInnerHTML={{ __html: RESTORE_PREFS }} />
      </head>
      <body className={fontClassName}>
        <PrefsProvider privacyAudit={process.env.LIFELOG_MODE === "live" ? [] : showcase.privacyAudit()} initialLocale={ui.locale} initialTheme={ui.theme} initialLarge={ui.large} initialOverrides={initialOverrides}>
          <SiteChrome
            consentMs={privacy.audio_consent_ack_ms}
            lastSyncMs={lastSync}
          >
            {children}
          </SiteChrome>
        </PrefsProvider>
      </body>
    </html>
  );
}
