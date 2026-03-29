import type { ParishCollection } from "../../types";
import { computeSummary } from "../../utils/stats";
import { ExportButton } from "../Layout/ExportButton";

interface SummaryPanelProps {
  data: ParishCollection;
}

export function SummaryPanel({ data }: SummaryPanelProps) {
  const summary = computeSummary(data.features);
  if (!summary) return null;

  const items = [
    { label: "Population", value: summary.total_population.toLocaleString() },
    { label: "Parishes", value: String(summary.parish_count) },
    { label: "Avg Income", value: `${Math.round(summary.avg_income / 1000)}k DKK` },
    { label: "Education", value: `${(summary.avg_education_rate * 100).toFixed(1)}%` },
    { label: "Diversity", value: summary.avg_diversity_index.toFixed(3) },
    { label: "Avg Density", value: summary.avg_density ? `${Math.round(summary.avg_density)}/km²` : "N/A" },
  ];

  return (
    <div
      style={{
        padding: "10px 16px",
        background: "#fafafa",
        borderTop: "1px solid #e5e7eb",
        display: "flex",
        alignItems: "center",
        gap: 20,
        fontSize: 13,
        flexWrap: "wrap",
      }}
    >
      {items.map((item) => (
        <div key={item.label}>
          <span style={{ color: "#6b7280" }}>{item.label}: </span>
          <span style={{ fontWeight: 600 }}>{item.value}</span>
        </div>
      ))}
      <div style={{ marginLeft: "auto" }}>
        <ExportButton features={data.features} label="Export all" />
      </div>
    </div>
  );
}
