import type { IndicatorKey, IndicatorConfig, ParishProperties } from "../types";

const RAMPS: Record<IndicatorKey, string[]> = {
  median_income: ["#eff3ff", "#c6dbef", "#9ecae1", "#6baed6", "#3182bd", "#08519c"],
  education_rate: ["#edf8e9", "#c7e9c0", "#a1d99b", "#74c476", "#31a354", "#006d2c"],
  diversity_index: ["#feedde", "#fdd0a2", "#fdae6b", "#fd8d3c", "#e6550d", "#a63603"],
  age_median: ["#f2f0f7", "#dadaeb", "#bcbddc", "#9e9ac8", "#756bb1", "#54278f"],
  avg_household_size: ["#fee5d9", "#fcbba1", "#fc9272", "#fb6a4a", "#de2d26", "#a50f15"],
  density: ["#f7fbff", "#c6dbef", "#9ecae1", "#6baed6", "#3182bd", "#2171b5"],
};

export const INDICATORS: IndicatorConfig[] = [
  {
    key: "median_income",
    label: "Income",
    unit: "DKK/year",
    colours: RAMPS.median_income,
    format: (v) => (v != null ? `${Math.round(v / 1000)}k DKK` : "N/A"),
  },
  {
    key: "education_rate",
    label: "Education",
    unit: "%",
    colours: RAMPS.education_rate,
    format: (v) => (v != null ? `${(v * 100).toFixed(1)}%` : "N/A"),
  },
  {
    key: "diversity_index",
    label: "Diversity",
    unit: "index",
    colours: RAMPS.diversity_index,
    format: (v) => (v != null ? v.toFixed(3) : "N/A"),
  },
  {
    key: "density",
    label: "Density",
    unit: "per km²",
    colours: RAMPS.density,
    format: (v) => (v != null ? `${Math.round(v).toLocaleString()}` : "N/A"),
  },
  {
    key: "avg_household_size",
    label: "Household",
    unit: "persons",
    colours: RAMPS.avg_household_size,
    format: (v) => (v != null ? v.toFixed(2) : "N/A"),
  },
  {
    key: "age_median",
    label: "Youth",
    unit: "%",
    colours: RAMPS.age_median,
    format: (v) => (v != null ? `${(v * 100).toFixed(1)}%` : "N/A"),
  },
];

export function getIndicatorConfig(key: IndicatorKey): IndicatorConfig {
  return INDICATORS.find((i) => i.key === key) || INDICATORS[0];
}

export function computeQuantileBreaks(values: number[], steps: number): number[] {
  const sorted = [...values].sort((a, b) => a - b);
  const breaks: number[] = [];
  for (let i = 1; i < steps; i++) {
    const idx = Math.floor((i / steps) * sorted.length);
    breaks.push(sorted[Math.min(idx, sorted.length - 1)]);
  }
  return breaks;
}

export function getColour(value: number | null, breaks: number[], colours: string[]): string {
  if (value == null) return "#e0e0e0";
  for (let i = 0; i < breaks.length; i++) {
    if (value <= breaks[i]) return colours[i];
  }
  return colours[colours.length - 1];
}

export function getIndicatorValue(
  props: ParishProperties,
  key: IndicatorKey
): number | null {
  if (key === "age_median") {
    const young = props.age_0_17 ?? 0;
    const youngAdult = props.age_18_29 ?? 0;
    if (props.age_0_17 == null) return null;
    return young + youngAdult;
  }
  const val = props[key as keyof ParishProperties];
  return typeof val === "number" ? val : null;
}
