import { expect, test } from "@playwright/test";
import AxeBuilder from "@axe-core/playwright";

const pages = [
  { path: "/", name: /2026/ },
  { path: "/day/2026-04-18/summary", name: /2026/ },
  { path: "/day/2026-04-18", name: /2026/ },
  { path: "/ask", name: /Ask the record/ },
  { path: "/objects", name: /Last seen/ },
  { path: "/privacy", name: /Privacy/ },
  { path: "/settings", name: /Settings/ },
  { path: "/about", name: /About this prototype/ },
  { path: "/voices", name: /Read all 30/ },
  { path: "/day/2026-04-18/people", name: /People on this day/ },
  { path: "/day/2026-04-17/summary", name: /17 April 2026/ },
  { path: "/day/2026-04-17", name: /17 April 2026/ },
  { path: "/day/2026-04-17/people", name: /People on this day/ },
  { path: "/no-such-page", name: /404/ },
];

async function expectClean(page: import("@playwright/test").Page) {
  const results = await new AxeBuilder({ page }).withTags(["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22aa", "best-practice"]).analyze();
  expect(results.violations, JSON.stringify(results.violations, null, 2)).toEqual([]);
}

test.describe("showcase pages", () => {
  for (const entry of pages) {
    test(entry.path, async ({ page }) => {
      await page.goto(entry.path);
      await expect(page.getByRole("heading", { level: 1 })).toContainText(entry.name);
      await expect(page.getByRole("link", { name: "Lifelog" })).toBeVisible();
      await expectClean(page);
    });
  }

  test("timeline follows citation links, including on the same day", async ({ page }) => {
    await page.goto("/day/2026-04-18?t=1776550800000&focus=utt_01JRQ4H8ZE0000000000000001");
    const playhead = page.getByTestId("playhead");
    await expect(playhead).toContainText("15:20");
    const transcript = page.getByRole("button", { name: /the base has four screws/ });
    await expect(transcript).toHaveAttribute("data-current", "true");
    await transcript.click();
    await expect(playhead).toContainText("07:05");

    for (const query of ["?t=invalid", "?t=1776582000000", "?"]) {
      await page.evaluate(() => history.pushState(null, "", "?t=1776554400000"));
      await expect(playhead).toContainText("16:20");
      await page.evaluate((url) => history.pushState(null, "", url), query);
      await expect(playhead).toContainText("07:00");
    }
  });

  test("J and K move to the neighboring segments from a pause", async ({ page }) => {
    await page.goto("/day/2026-04-18");
    const playhead = page.getByTestId("playhead");
    const pause = page.getByRole("button", { name: /Paused 12:30/ });
    await pause.click();
    await expect(playhead).toContainText("12:30");
    await page.keyboard.press("k");
    await expect(playhead).toContainText("13:00");
    await page.keyboard.press("j");
    await expect(playhead).toContainText("11:30");
    await pause.click();
    await page.keyboard.press("j");
    await expect(playhead).toContainText("11:30");
    await page.keyboard.press("k");
    await expect(playhead).toContainText("13:00");
  });

  test("segment shortcuts do not wrap outside the recorded stretches", async ({ page }) => {
    await page.goto("/day/2026-04-18");
    const playhead = page.getByTestId("playhead");
    const slider = page.getByRole("slider", { name: "Time of day" });
    await slider.press("End");
    await expect(playhead).toContainText("23:59");
    await page.keyboard.press("Tab");
    await page.keyboard.press("k");
    await expect(playhead).toContainText("23:59");
    await page.keyboard.press("j");
    await expect(playhead).toContainText("19:05");

    await slider.press("Home");
    await expect(playhead).toContainText("00:00");
    await page.keyboard.press("Tab");
    await page.keyboard.press("j");
    await expect(playhead).toContainText("00:00");
    await page.keyboard.press("k");
    await expect(playhead).toContainText("07:00");
  });

  test("English, ask, timeline keys, and pause", async ({ page }) => {
    await page.goto("/day/2026-04-18/summary");
    await expect(page.getByText("Uncertain").first()).toBeVisible();
    await expect(page.getByRole("heading", { level: 1 })).toContainText("2026");
    await page.getByRole("button", { name: /E\d/ }).first().click();
    await expect(page.getByRole("dialog")).toBeVisible();
    await page.keyboard.press("Escape");
    await expect(page.getByRole("dialog")).toBeHidden();

    await page.goto("/ask");
    await page.getByRole("button", { name: "Where did I put the screws?" }).click();
    await expect(page.getByText(/red toolbox/i).first()).toBeVisible();
    await page.getByRole("button", { name: /E\d/ }).first().click();
    await expect(page.getByRole("dialog")).toBeVisible();
    await page.keyboard.press("Escape");
    // Suggestion groups fold past the first 10 into a "More questions"
    // details block; expand the day group before clicking folded items.
    await page.getByText(/More questions/).first().click();
    await page.getByRole("button", { name: "Where are my keys?", exact: true }).first().click();
    await expect(page.locator(".border-dashed.border-uncertain-rule")).toBeVisible();
    await expect(page.locator(".bg-uncertain-bg")).toHaveCount(0);
    await page.getByRole("button", { name: "When did the replacement switch for the desk lamp arrive?" }).click();
    await page.getByRole("button", { name: "What did the bakery cashier say about my passport?" }).click();
    await expect(page.getByText("not in records", { exact: true })).toBeVisible();
    await expect(page.getByText("I couldn't find this in the records for 2026-04-18.")).toBeVisible();
    await expect(page.locator(".border-uncertain-rule")).toHaveCount(0);
    await page.getByLabel("Ask about this day").fill("Where is the moon passport?");
    await page.getByRole("button", { name: "Ask", exact: true }).click();
    await expect(page.getByText("not in records", { exact: true })).toBeVisible();

    await page.goto("/day/2026-04-18");
    const playhead = page.getByTestId("playhead");
    const before = await playhead.innerText();
    await page.keyboard.press("ArrowRight");
    await expect(playhead).not.toHaveText(before);

    await page.getByRole("button", { name: "Pause capture" }).click();
    // The header toggle reads "Paused · 00:00:00 · Resume capture"; the
    // timeline's pause chip ("Paused 12:30–13:00") would also match a
    // bare /Paused/, so scope to the header's separator.
    await expect(page.getByRole("button", { name: /Paused ·/ })).toBeVisible();

    await page.goto("/");
    await expect(page.getByRole("img", { name: "Guide dog walk by the lake" })).toBeVisible();
    await expect(page.getByText("F-0418-0099")).toBeVisible();
    await page.getByRole("link", { name: /18 APR\. 2026/ }).first().click();
    await expect(page).toHaveURL(/\/day\/2026-04-18\/summary/);

    await page.goto("/objects");
    await expect(page.getByRole("img", { name: "Wallet on a sunlit entryway shelf" })).toBeVisible();
    await expect(page.getByRole("img", { name: "Keys partly hidden under papers on a desk" })).toBeVisible();
    await expect(page.getByRole("img", { name: /pill|reading glasses|sunglasses/i })).toHaveCount(0);
  });

  test("Until I resume turns a timed pause into an open-ended one", async ({ page }) => {
    await page.clock.install();
    await page.goto("/privacy");
    // The header toggle reads "Paused · 00:15:00 left · Resume capture"
    // during a timed pause and "Paused · 00:00:00 · Resume capture" after.
    const header = page.getByRole("button", { name: /Paused ·/ });

    await page.getByRole("button", { name: "15 min", exact: true }).click();
    await expect(header).toContainText("left");

    await page.getByRole("button", { name: "Until I resume", exact: true }).click();
    await expect(page.getByRole("dialog")).toBeHidden();
    await expect(header).toBeVisible();
    await expect(header).not.toContainText("left");

    // Capture stays paused after the original 15 minutes are over.
    await page.clock.fastForward("16:00");
    await expect(header).toBeVisible();

    // The large Pause/Resume button still asks before resuming.
    await page.getByRole("button", { name: "Resume capture", exact: true }).click();
    await expect(page.getByRole("dialog")).toBeVisible();
  });
});
