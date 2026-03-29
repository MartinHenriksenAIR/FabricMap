import { INDICATORS } from "../../utils/colours";
import type { IndicatorKey } from "../../types";

interface LayerControlProps {
  activeIndicator: IndicatorKey;
  onChange: (key: IndicatorKey) => void;
}

export function LayerControl({ activeIndicator, onChange }: LayerControlProps) {
  return (
    <div
      style={{
        display: "flex",
        gap: 6,
        padding: "10px 16px",
        background: "#fff",
        borderBottom: "1px solid #e5e7eb",
        flexWrap: "wrap",
      }}
    >
      {INDICATORS.map((ind) => {
        const isActive = ind.key === activeIndicator;
        return (
          <button
            key={ind.key}
            onClick={() => onChange(ind.key)}
            style={{
              padding: "6px 14px",
              fontSize: 13,
              fontWeight: isActive ? 600 : 400,
              background: isActive ? "#1d4ed8" : "#f3f4f6",
              color: isActive ? "#fff" : "#374151",
              border: "1px solid",
              borderColor: isActive ? "#1d4ed8" : "#d1d5db",
              borderRadius: 20,
              cursor: "pointer",
              transition: "all 150ms",
            }}
          >
            {ind.label}
          </button>
        );
      })}
    </div>
  );
}
