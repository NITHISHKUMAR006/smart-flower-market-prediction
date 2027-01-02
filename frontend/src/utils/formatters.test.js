import { describe, expect, it } from "vitest";

import { formatDate, formatRupees } from "./formatters.js";

describe("formatRupees", () => {
  it("formats Indian rupee amounts", () => {
    expect(formatRupees(1234.5)).toContain("1,234.50");
    expect(formatRupees("1234.5")).toContain("1,234.50");
  });

  it("returns a placeholder for unsupported or non-numeric values", () => {
    for (const value of ["not-a-number", null, undefined, "", true, false, [], {}, Infinity]) {
      expect(formatRupees(value)).toBe("—");
    }
  });

  it("falls back to two decimal places for invalid precision", () => {
    expect(formatRupees(10, -1)).toContain("10.00");
    expect(formatRupees(10, 2.5)).toContain("10.00");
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
