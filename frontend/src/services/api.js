const API_BASE_URL = (import.meta.env.VITE_API_URL || "http://127.0.0.1:8000").replace(/\/$/, "");

async function request(path, options = {}) {
  let response;
  try {
    response = await fetch(`${API_BASE_URL}${path}`, {
      ...options,
      headers: {
        Accept: "application/json",
        ...(options.body ? { "Content-Type": "application/json" } : {}),
        ...options.headers,
      },
    });
  } catch (error) {
    if (error.name === "AbortError") throw error;
    throw new Error("Cannot reach the API. Check that the backend is running.");
  }

  const contentType = response.headers.get("content-type") || "";
  let payload = null;
  if (contentType.includes("application/json")) {
    try {
      payload = await response.json();
    } catch {
      throw new Error("The API returned invalid JSON.");
    }
  }

  if (!response.ok) {
    const detail = payload?.detail;
    const message = Array.isArray(detail)
      ? detail.map((item) => item.msg || "Invalid request").join("; ")
      : detail || `Request failed (${response.status}).`;
    throw new Error(message);
  }

  if (payload === null) {
    throw new Error("The API returned an unexpected empty response.");
  }
  return payload;
}

export function getMarkets(signal) {
  return request("/api/markets", { signal });
}

export function createForecast(input, signal) {
  return request("/api/forecast", {
    method: "POST",
    body: JSON.stringify(input),
    signal,
  });
}
