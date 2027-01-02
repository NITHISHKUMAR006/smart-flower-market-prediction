import { describe, expect, it } from "vitest";

import { formatDate, formatRupees } from "./formatters.js";

describe("formatRupees", () => {
  it("formats Indian rupee amounts", () => {
    expect(formatRupees(1234.5)).toContain("1,234.50");
  });

  it("returns a placeholder for non-numeric values", () => {
    expect(formatRupees("not-a-number")).toBe("—");
    expect(formatRupees(null)).toBe("—");
    expect(formatRupees("")).toBe("—");
  });
});

describe("formatDate", () => {
  it("formats ISO dates without shifting the calendar day", () => {
    expect(formatDate("2026-01-05")).toBe("05 Jan 2026");
  });

  it("returns a placeholder for invalid dates", () => {
    expect(formatDate("not-a-date")).toBe("—");
    expect(formatDate("")).toBe("—");
    expect(formatDate("2026-02-31")).toBe("—");
    expect(formatDate("2026-1-05")).toBe("—");
  });
});
