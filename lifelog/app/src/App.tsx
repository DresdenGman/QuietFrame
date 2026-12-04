import { useEffect, useRef, useState } from "react";
import {
  Sun, Rows3, Sparkles, MessageCircleQuestion, PackageSearch,
  Glasses, HardDriveDownload, ShieldCheck, Settings as SettingsIcon, LayoutGrid,
} from "lucide-react";
import { AppProvider, useApp, type PageKey } from "./components/store";
import { L, NAV_LABELS } from "./data";
import Today from "./pages/Today";
import Timeline from "./pages/Timeline";
import Summary from "./pages/Summary";
import Ask from "./pages/Ask";
import Objects from "./pages/Objects";
import Guide from "./pages/Guide";
import Backup from "./pages/Backup";
import Privacy from "./pages/Privacy";
import Settings from "./pages/Settings";

const NAV: { key: PageKey; icon: typeof Sun }[] = [
  { key: "today", icon: Sun },
  { key: "timeline", icon: Rows3 },
  { key: "summary", icon: Sparkles },
  { key: "ask", icon: MessageCircleQuestion },
  { key: "objects", icon: PackageSearch },
  { key: "guide", icon: Glasses },
  { key: "backup", icon: HardDriveDownload },
  { key: "privacy", icon: ShieldCheck },
  { key: "settings", icon: SettingsIcon },
];
const MOBILE_PRIMARY: PageKey[] = ["today", "timeline", "ask", "objects"];
const PAGES: Record<PageKey, () => JSX.Element> = {
  today: Today, timeline: Timeline, summary: Summary, ask: Ask, objects: Objects,
  guide: Guide, backup: Backup, privacy: Privacy, settings: Settings,
};
const MORE_SHEET_ID = "more-sheet";

function Shell() {
  const { page, go } = useApp();
  const [moreOpen, setMoreOpen] = useState(false);
  const moreBtnRef = useRef<HTMLButtonElement>(null);
  const Page = PAGES[page];
  const inMore = !MOBILE_PRIMARY.includes(page);

  // Escape closes the "More" sheet and returns focus to its toggle.
  useEffect(() => {
    if (!moreOpen) return;
    const onKey = (e: KeyboardEvent) => {
      if (e.key === "Escape") { setMoreOpen(false); moreBtnRef.current?.focus(); }
    };
    document.addEventListener("keydown", onKey);
    return () => document.removeEventListener("keydown", onKey);
  }, [moreOpen]);

  const navBtn = (key: PageKey, Icon: typeof Sun) => (
    <button type="button" key={key} aria-current={page === key ? "page" : undefined}
      onClick={() => { go(key); setMoreOpen(false); }}>
      <Icon size={19} aria-hidden="true" /> <span>{NAV_LABELS[key]}</span>
    </button>
  );
  return (
    <div className="shell">
      <aside className="sidebar">
        <div className="brand">
          <div className="wordmark">{L.appName}</div>
          <div className="mono dim" style={{ fontSize: "0.68rem", letterSpacing: "0.14em", textTransform: "uppercase" }}>{L.tagline}</div>
        </div>
        <nav aria-label="Primary">
          {NAV.map((n) => navBtn(n.key, n.icon))}
        </nav>
        <div className="foot">
          <div>Research prototype · not a medical device</div>
          <div>Front-end demo v{__APP_VERSION__}</div>
        </div>
      </aside>
      <div>
        <div className="topbar">
          <span className="wordmark">{L.appName}</span>
          <span className="tag">{L.tagline}</span>
          <span className="mono dim" style={{ marginLeft: "auto" }}>{NAV_LABELS[page]}</span>
        </div>
        <main className="main">
          <p className="demo-banner" role="note">{L.demoBanner}</p>
          <Page />
        </main>
      </div>
      {moreOpen && (
        <nav className="more-sheet" id={MORE_SHEET_ID} aria-label="More pages">
          {NAV.filter((n) => !MOBILE_PRIMARY.includes(n.key)).map((n) => navBtn(n.key, n.icon))}
        </nav>
      )}
      <nav className="tabbar" aria-label="Primary (mobile)">
        {NAV.filter((n) => MOBILE_PRIMARY.includes(n.key)).map((n) => navBtn(n.key, n.icon))}
        <button type="button" ref={moreBtnRef} aria-current={inMore ? "page" : undefined}
          aria-expanded={moreOpen} aria-controls={MORE_SHEET_ID} onClick={() => setMoreOpen(!moreOpen)}>
          <LayoutGrid size={19} aria-hidden="true" /> <span>{L.more}</span>
        </button>
      </nav>
    </div>
  );
}

export default function App() {
  return (
    <AppProvider>
      <Shell />
    </AppProvider>
  );
}
