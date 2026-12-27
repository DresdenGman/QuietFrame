import { expect, test, type Locator, type Page } from "@playwright/test";

const MAX_TABS = 40;

async function tabTo(page: Page, target: Locator, name: string) {
  for (let i = 0; i < MAX_TABS; i += 1) {
    await page.keyboard.press("Tab");
    if (await target.evaluate((el) => el === document.activeElement)) return;
  }
  throw new Error(`Did not reach "${name}" within ${MAX_TABS} Tab presses`);
}

async function expectFocusedControl(target: Locator, name: string) {
  await expect
    .poll(
      () =>
        target.evaluate((el) => {
          const rect = el.getBoundingClientRect();
          const style = getComputedStyle(el);
          return {
            active: el === document.activeElement,
            inViewport:
              rect.width > 0 &&
              rect.height > 0 &&
              rect.top >= 0 &&
              rect.left >= 0 &&
              rect.bottom <= window.innerHeight &&
              rect.right <= window.innerWidth,
            outlineVisible:
              style.outlineStyle !== "none" &&
              Number.parseFloat(style.outlineWidth) >= 2 &&
              !/(^rgba\(.*,|\/) 0\)$/.test(style.outlineColor),
          };
        }),
      { message: `${name} should be focused, inside the viewport, and have a visible outline` },
    )
    .toEqual({ active: true, inViewport: true, outlineVisible: true });
}

test("walks year, day, timeline, and ask with the keyboard only", async ({ page }) => {
  await page.goto("/");

  const skip = page.getByRole("link", { name: "Skip to content" });
  await page.keyboard.press("Tab");
  await expectFocusedControl(skip, "Skip to content");

  const readDay = page.getByRole("link", { name: "Read the day" });
  await tabTo(page, readDay, "Read the day");
  await expectFocusedControl(readDay, "Read the day");
  await page.keyboard.press("Enter");
  await expect(page).toHaveURL(/\/day\/2026-04-18\/summary\/?$/);

  const dayNav = page.getByRole("navigation", { name: "Day" });
  const timelineLink = dayNav.getByRole("link", { name: "Timeline", exact: true });
  await expect(timelineLink).toBeVisible();
  await tabTo(page, timelineLink, "Timeline (Day nav)");
  await expectFocusedControl(timelineLink, "Timeline (Day nav)");
  await page.keyboard.press("Enter");
  await expect(page).toHaveURL(/\/day\/2026-04-18\/?$/);

  const playhead = page.getByTestId("playhead");
  const before = await playhead.innerText();
  await expect(async () => {
    await page.keyboard.press("ArrowRight");
    await expect(playhead).not.toHaveText(before, { timeout: 1000 });
  }).toPass();

  const askLink = dayNav.getByRole("link", { name: "Ask", exact: true });
  await tabTo(page, askLink, "Ask (Day nav)");
  await expectFocusedControl(askLink, "Ask (Day nav)");
  await page.keyboard.press("Enter");
  await expect(page).toHaveURL(/\/ask\/?$/);

  const question = page.getByRole("textbox", { name: "Ask about this day" });
  await expect(question).toBeVisible();
  await tabTo(page, question, "Ask about this day");
  await expectFocusedControl(question, "Ask about this day");
  await page.keyboard.type("Where did I put the screws?");
  await page.keyboard.press("Enter");

  const answer = page.getByRole("region", { name: "Answer" });
  await expect(answer).toContainText(/red toolbox/i);

  const firstChip = answer.getByRole("button", { name: /E\d/ }).first();
  await tabTo(page, firstChip, "First evidence chip");
  await expectFocusedControl(firstChip, "First evidence chip");
  await page.keyboard.press("Enter");
  await expect(page.getByRole("dialog")).toBeVisible();
  await page.keyboard.press("Escape");
  await expect(page.getByRole("dialog")).toBeHidden();
});
