import type { ParishFeature } from "../../types";
import { downloadCSV } from "../../utils/csv";

interface ExportButtonProps {
  features: ParishFeature[];
  label?: string;
}

export function ExportButton({ features, label = "Export CSV" }: ExportButtonProps) {
  return (
    <button
      onClick={() => downloadCSV(features)}
      style={{
        padding: "6px 14px",
        fontSize: 13,
        background: "#f3f4f6",
        border: "1px solid #d1d5db",
        borderRadius: 6,
        cursor: "pointer",
        color: "#374151",
      }}
    >
      {label}
    </button>
  );
}
