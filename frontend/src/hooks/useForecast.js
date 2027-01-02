import { useCallback, useEffect, useRef, useState } from "react";
import { createForecast } from "../services/api.js";

export function useForecast() {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const controllerRef = useRef(null);

  useEffect(() => () => controllerRef.current?.abort(), []);

  const run = useCallback(async (payload) => {
    controllerRef.current?.abort();
    const controller = new AbortController();
    controllerRef.current = controller;
    setLoading(true);
    setError("");
    setData(null);
    try {
      const result = await createForecast(payload, controller.signal);
      setData(result);
      return result;
    } catch (err) {
      if (err.name !== "AbortError") {
        setError(err.message || "Forecast request failed.");
        setData(null);
      }
      return null;
    } finally {
      if (controllerRef.current === controller) setLoading(false);
    }
  }, []);

  return { data, loading, error, run };
}
