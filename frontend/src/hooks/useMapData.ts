import { useState, useEffect } from "react";
import type { ParishCollection } from "../types";

const API_BASE = import.meta.env.VITE_API_URL || "http://localhost:8000";

export function useMapData() {
  const [data, setData] = useState<ParishCollection | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    fetch(`${API_BASE}/api/geodata`)
      .then((res) => {
        if (!res.ok) throw new Error(`HTTP ${res.status}`);
        return res.json();
      })
      .then((geojson: ParishCollection) => {
        setData(geojson);
        setLoading(false);
      })
      .catch((err) => {
        setError(err.message);
        setLoading(false);
      });
  }, []);

  return { data, loading, error };
}
