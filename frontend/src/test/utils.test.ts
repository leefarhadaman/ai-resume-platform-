import { describe, it, expect } from "vitest";
import { scoreToColor, scoreToLabel, priorityToColor, formatDate } from "@/lib/utils";

describe("scoreToColor", () => {
  it("returns green for score >= 80", () => {
    expect(scoreToColor(85)).toBe("text-green-600");
    expect(scoreToColor(80)).toBe("text-green-600");
  });

  it("returns yellow for score 60–79", () => {
    expect(scoreToColor(70)).toBe("text-yellow-600");
    expect(scoreToColor(60)).toBe("text-yellow-600");
  });

  it("returns red for score < 60", () => {
    expect(scoreToColor(55)).toBe("text-red-600");
    expect(scoreToColor(0)).toBe("text-red-600");
  });
});

describe("scoreToLabel", () => {
  it("returns Excellent for 90+", () => {
    expect(scoreToLabel(95)).toBe("Excellent");
  });

  it("returns Good for 80–89", () => {
    expect(scoreToLabel(85)).toBe("Good");
  });

  it("returns Fair for 70–79", () => {
    expect(scoreToLabel(75)).toBe("Fair");
  });

  it("returns Needs Work for 60–69", () => {
    expect(scoreToLabel(65)).toBe("Needs Work");
  });

  it("returns Poor for < 60", () => {
    expect(scoreToLabel(50)).toBe("Poor");
  });
});

describe("priorityToColor", () => {
  it("returns red classes for high priority", () => {
    expect(priorityToColor("high")).toContain("red");
  });

  it("returns yellow classes for medium priority", () => {
    expect(priorityToColor("medium")).toContain("yellow");
  });

  it("returns blue classes for low priority", () => {
    expect(priorityToColor("low")).toContain("blue");
  });

  it("returns gray classes for unknown priority", () => {
    expect(priorityToColor("unknown")).toContain("gray");
  });
});

describe("formatDate", () => {
  it("formats ISO date string to readable format", () => {
    const result = formatDate("2024-01-15T10:30:00Z");
    expect(result).toMatch(/Jan/);
    expect(result).toMatch(/2024/);
  });
});
