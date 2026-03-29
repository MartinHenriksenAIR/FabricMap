import type { ParishFeature } from "../../types";
import { INDICATORS } from "../../utils/colours";
import { ExportButton } from "../Layout/ExportButton";

interface DetailPanelProps {
  feature: ParishFeature;
  onClose: () => void;
}

function BarChart({ data, colour }: { data: Record<string, number | null>; colour: string }) {
  const entries = Object.entries(data).filter(([, v]) => v != null) as [string, number][];
  const max = Math.max(...entries.map(([, v]) => v), 0.01);

  return (
    <div style={{ marginTop: 8 }}>
      {entries.map(([label, value]) => (
        <div key={label} style={{ display: "flex", alignItems: "center", gap: 8, marginBottom: 4 }}>
          <span style={{ fontSize: 11, color: "#6b7280", width: 48, textAlign: "right" }}>
            {label}
          </span>
          <div style={{ flex: 1, background: "#f3f4f6", borderRadius: 3, height: 14 }}>
            <div
              style={{
                width: `${(value / max) * 100}%`,
                background: colour,
                height: "100%",
                borderRadius: 3,
                minWidth: 2,
              }}
            />
          </div>
          <span style={{ fontSize: 11, color: "#374151", width: 44 }}>
            {(value * 100).toFixed(1)}%
          </span>
        </div>
      ))}
    </div>
  );
}

export function DetailPanel({ feature, onClose }: DetailPanelProps) {
  const p = feature.properties;

  const ageData: Record<string, number | null> = {
    "0-17": p.age_0_17,
    "18-29": p.age_18_29,
    "30-49": p.age_30_49,
    "50-64": p.age_50_64,
    "65+": p.age_65_plus,
  };

  return (
    <div
      style={{
        width: 320,
        background: "#fff",
        borderLeft: "1px solid #e5e7eb",
        padding: 20,
        overflowY: "auto",
        flexShrink: 0,
      }}
    >
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
        <h2 style={{ margin: 0, fontSize: 16, fontWeight: 700 }}>{p.parish_name}</h2>
        <button
          onClick={onClose}
          style={{
            background: "none",
            border: "none",
            fontSize: 20,
            cursor: "pointer",
            color: "#9ca3af",
            padding: "0 4px",
          }}
        >
          &times;
        </button>
      </div>

      <p style={{ color: "#6b7280", fontSize: 12, margin: "4px 0 16px" }}>
        Parish code: {p.parish_code}
      </p>

      <div style={{ display: "flex", flexDirection: "column", gap: 12 }}>
        {INDICATORS.map((ind) => {
          let value: number | null;
          if (ind.key === "age_median") {
            value = p.age_0_17 != null && p.age_18_29 != null
              ? p.age_0_17 + p.age_18_29
              : null;
          } else {
            value = p[ind.key as keyof typeof p] as number | null;
          }

          const isEstimated =
            (ind.key === "median_income" && p.income_estimated) ||
            (ind.key === "avg_household_size" && p.household_estimated);

          return (
            <div key={ind.key} style={{ borderBottom: "1px solid #f3f4f6", paddingBottom: 8 }}>
              <div style={{ display: "flex", justifyContent: "space-between" }}>
                <span style={{ fontSize: 13, color: "#6b7280" }}>
                  {ind.label}
                  {isEstimated && (
                    <span style={{ fontSize: 10, color: "#d97706", marginLeft: 4 }}>est.</span>
                  )}
                </span>
                <span style={{ fontSize: 14, fontWeight: 600 }}>{ind.format(value)}</span>
              </div>
            </div>
          );
        })}
      </div>

      {p.population != null && (
        <div style={{ marginTop: 4, fontSize: 13, color: "#6b7280" }}>
          Population: {p.population.toLocaleString()}
        </div>
      )}

      <h3 style={{ fontSize: 13, fontWeight: 600, marginTop: 20, marginBottom: 4 }}>
        Age Distribution
      </h3>
      <BarChart data={ageData} colour="#7c3aed" />

      <div style={{ marginTop: 20 }}>
        <ExportButton features={[feature]} label="Export this parish" />
      </div>
    </div>
  );
}
