/** Format a numeric flower price as Indian rupees. */
export function formatRupees(value, fractionDigits = 2) {
  if (
    (typeof value !== "number" && typeof value !== "string") ||
    (typeof value === "string" && !value.trim())
  ) {
    return "—";
  }
  const amount = Number(value);
  if (!Number.isFinite(amount)) return "—";
  const digits =
    Number.isInteger(fractionDigits) && fractionDigits >= 0 && fractionDigits <= 20
      ? fractionDigits
      : 2;
  return new Intl.NumberFormat("en-IN", {
    style: "currency",
    currency: "INR",
    minimumFractionDigits: digits,
    maximumFractionDigits: digits,
  }).format(amount);
}

/** Convert an ISO date to a readable local date without timezone shifting. */
export function formatDate(value) {
  if (typeof value !== "string" || !/^\\d{4}-\\d{2}-\\d{2}$/.test(value)) return "—";
  const date = new Date(`${value}T00:00:00`);
  if (Number.isNaN(date.getTime()) || date.toISOString().slice(0, 10) !== value) return "—";
  return new Intl.DateTimeFormat("en-IN", {
    day: "2-digit",
    month: "short",
    year: "numeric",
  }).format(date);
}
