import type { Page } from "@playwright/test";
import { expect, test } from "@playwright/test";

// A clip has no Dialog.Trigger of its own, so the dialog library has nothing it
// can return focus to. evidence.tsx puts focus back on the chip that opened the
// clip in onCloseAutoFocus, and these cases keep that from regressing: without
// it, focus lands on the page body and a keyboard user starts again at the top.
async function answeredAsk(page: Page) {
  await page.goto("/ask");
  // /ask renders no chips until a question is answered, and the showcase set is
  // already on the page, so ask one of those instead of inventing a question.
  await page.locator("li > button").first().click();
  const chip = page.locator(".e-chip").first();
  await expect(chip).toBeVisible();
  return chip;
}

test.describe("evidence clip focus", () => {
  test("Escape puts focus back on the chip that opened the clip", async ({ page }) => {
    const chip = await answeredAsk(page);
    await chip.focus();
    await page.keyboard.press("Enter");
    await expect(page.getByRole("dialog")).toBeVisible();

    await page.keyboard.press("Escape");
    await expect(page.getByRole("dialog")).toBeHidden();
    await expect(chip).toBeFocused();
  });

  test("the Esc button puts focus back on the chip", async ({ page }) => {
    const chip = await answeredAsk(page);
    await chip.focus();
    await page.keyboard.press("Enter");
    const dialog = page.getByRole("dialog");
    await expect(dialog).toBeVisible();

    await dialog.getByRole("button", { name: "Esc" }).click();
    await expect(dialog).toBeHidden();
    await expect(chip).toBeFocused();
  });

  test("the timeline link inside the clip still navigates", async ({ page }) => {
    const chip = await answeredAsk(page);
    await chip.click();
    const link = page.getByRole("link", { name: "Open the timeline" });
    await expect(link).toBeVisible();

    await link.click();
    await expect(page).toHaveURL(/\/day\/\d{4}-\d{2}-\d{2}/);
  });
});
