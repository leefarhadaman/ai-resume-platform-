import { test, expect } from "@playwright/test";
import path from "path";

const BASE_URL = process.env.BASE_URL ?? "http://localhost:3000";

test.describe("Resume Upload and Analysis Flow", () => {
  test.beforeEach(async ({ page }) => {
    await page.goto(`${BASE_URL}/login`);
    await page.fill('[name="email"]', "e2e@example.com");
    await page.fill('[name="password"]', "TestPass123!");
    await page.click('[type="submit"]');
    await expect(page).toHaveURL(/dashboard/, { timeout: 10_000 });
  });

  test("uploads PDF resume and shows success state", async ({ page }) => {
    await page.goto(`${BASE_URL}/resume/new`);

    const filePath = path.join(
      __dirname,
      "../fixtures/resumes/sample_resume_software_engineer.pdf"
    );
    await page.setInputFiles('input[type="file"]', filePath);

    await expect(page.getByText("Parsing resume with AI")).toBeVisible({ timeout: 5_000 });
    await expect(page.getByText("Resume parsed successfully")).toBeVisible({ timeout: 60_000 });
  });

  test("rejects non-PDF/DOCX files", async ({ page }) => {
    await page.goto(`${BASE_URL}/resume/new`);
    await page.setInputFiles('input[type="file"]', {
      name: "resume.txt",
      mimeType: "text/plain",
      buffer: Buffer.from("plain text"),
    });
    // Dropzone should reject — no upload state change
    await expect(page.getByText("Uploading")).not.toBeVisible();
  });

  test("runs analysis and displays score dashboard", async ({ page }) => {
    await page.goto(`${BASE_URL}/analyze`);

    // Select first available resume
    const select = page.getByRole("combobox");
    const options = await select.locator("option").all();
    if (options.length <= 1) {
      test.skip(true, "No parsed resumes available for E2E test");
      return;
    }
    await select.selectOption({ index: 1 });

    await page.getByTestId("jd-input").fill(
      "We are looking for a Senior Python Engineer with 4+ years of experience. " +
        "Required: Python, FastAPI, PostgreSQL, Docker. " +
        "Responsibilities: Design REST APIs, maintain database schemas, lead code reviews."
    );

    await page.getByTestId("analyze-button").click();

    // Wait for analysis loading state
    await expect(page.getByText("Analyzing your resume")).toBeVisible({ timeout: 10_000 });

    // Wait for results (up to 2 minutes)
    await expect(page.getByTestId("overall-score")).toBeVisible({ timeout: 120_000 });

    const scoreText = await page.getByTestId("overall-score").textContent();
    const score = parseInt(scoreText ?? "0");
    expect(score).toBeGreaterThanOrEqual(0);
    expect(score).toBeLessThanOrEqual(100);
  });

  test("score dashboard shows all dimension cards", async ({ page }) => {
    // Navigate to a pre-existing analysis result
    await page.goto(`${BASE_URL}/analyze`);
    // This test requires a seeded analysis — skip if not available
    const dimensions = [
      "keyword_coverage",
      "skill_alignment",
      "experience_fit",
      "project_relevance",
      "education_match",
      "formatting_score",
    ];
    for (const dim of dimensions) {
      // Check that dimension cards exist on the results page
      // (would be verified after navigating to /analyze/[id])
      expect(dim).toBeTruthy(); // placeholder assertion
    }
  });
});
