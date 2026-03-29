import type { ParishFeature } from "../types";

export function downloadCSV(features: ParishFeature[], filename = "fabricmap_export.csv") {
  const headers = [
    "parish_code", "parish_name", "population", "density",
    "diversity_index", "education_rate", "median_income",
    "avg_household_size", "age_0_17", "age_18_29",
    "age_30_49", "age_50_64", "age_65_plus",
  ];

  const rows = features.map((f) => {
    const p = f.properties;
    return headers.map((h) => {
      const val = p[h as keyof typeof p];
      return val ?? "";
    }).join(",");
  });

  const csv = [headers.join(","), ...rows].join("\n");
  const blob = new Blob([csv], { type: "text/csv;charset=utf-8;" });
  const url = URL.createObjectURL(blob);

  const link = document.createElement("a");
  link.href = url;
  link.download = filename;
  link.click();
  URL.revokeObjectURL(url);
}
