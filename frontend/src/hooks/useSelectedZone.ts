import { useState, useCallback } from "react";
import type { ParishFeature } from "../types";

export function useSelectedZone() {
  const [selectedZone, setSelectedZone] = useState<ParishFeature | null>(null);

  const selectZone = useCallback((feature: ParishFeature | null) => {
    setSelectedZone(feature);
  }, []);

  const clearSelection = useCallback(() => {
    setSelectedZone(null);
  }, []);

  return { selectedZone, selectZone, clearSelection };
}
