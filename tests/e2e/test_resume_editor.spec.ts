import { test, expect } from "@playwright/test";

const BASE_URL = process.env.BASE_URL ?? "http://localhost:3000";

test.describe("Resume Editor", () => {
  test.beforeEach(async ({ page }) => {
    await page.goto(`${BASE_URL}/login`);
    await page.fill('[name="email"]', "e2e@example.com");
    await page.fill('[name="password"]', "TestPass123!");
    await page.click('[type="submit"]');
    await expect(page).toHaveURL(/dashboard/, { timeout: 10_000 });
  });

  test("opens resume editor from dashboard", async ({ page }) => {
    await page.goto(`${BASE_URL}/dashboard`);

    const editButton = page.getByRole("link", { name: "Edit" }).first();
    if (!(await editButton.isVisible())) {
      test.skip(true, "No resumes available");
      return;
    }

    await editButton.click();
    await expect(page.getByText("Contact Information")).toBeVisible({ timeout: 5_000 });
    await expect(page.getByText("Professional Summary")).toBeVisible();
    await expect(page.getByText("Skills")).toBeVisible();
    await expect(page.getByText("Experience")).toBeVisible();
    await expect(page.getByText("Education")).toBeVisible();
  });

  test("saves changes to resume", async ({ page }) => {
    await page.goto(`${BASE_URL}/dashboard`);

    const editButton = page.getByRole("link", { name: "Edit" }).first();
    if (!(await editButton.isVisible())) {
      test.skip(true, "No resumes available");
      return;
    }

    await editButton.click();
    await expect(page.getByText("Contact Information")).toBeVisible({ timeout: 5_000 });

    // Edit the summary
    const summaryField = page.locator('textarea').first();
    await summaryField.fill("Updated professional summary for testing.");

    await page.getByRole("button", { name: "Save changes" }).click();
    await expect(page.getByText("Saved successfully")).toBeVisible({ timeout: 5_000 });
  });

  test("exports resume as DOCX", async ({ page }) => {
    await page.goto(`${BASE_URL}/dashboard`);

    const editButton = page.getByRole("link", { name: "Edit" }).first();
    if (!(await editButton.isVisible())) {
      test.skip(true, "No resumes available");
      return;
    }

    await editButton.click();
    await expect(page.getByText("Contact Information")).toBeVisible({ timeout: 5_000 });

    const [download] = await Promise.all([
      page.waitForEvent("download"),
      page.getByRole("button", { name: "DOCX" }).click(),
    ]);

    expect(download.suggestedFilename()).toMatch(/\.docx$/);
  });
});
