import type { FeatureCollection, Feature, Geometry } from "geojson";

export type IndicatorKey =
  | "median_income"
  | "education_rate"
  | "diversity_index"
  | "density"
  | "avg_household_size"
  | "age_median";

export interface ParishProperties {
  parish_code: string;
  parish_name: string;
  population: number | null;
  density: number | null;
  diversity_index: number | null;
  education_rate: number | null;
  median_income: number | null;
  avg_household_size: number | null;
  income_estimated: boolean;
  household_estimated: boolean;
  age_0_17: number | null;
  age_18_29: number | null;
  age_30_49: number | null;
  age_50_64: number | null;
  age_65_plus: number | null;
  ancestry_breakdown?: Record<string, number>;
  education_breakdown?: Record<string, number>;
}

export type ParishFeature = Feature<Geometry, ParishProperties>;
export type ParishCollection = FeatureCollection<Geometry, ParishProperties>;

export interface IndicatorConfig {
  key: IndicatorKey;
  label: string;
  unit: string;
  colours: string[];
  format: (value: number | null) => string;
}

export interface SummaryStats {
  total_population: number;
  parish_count: number;
  avg_income: number;
  avg_education_rate: number;
  avg_diversity_index: number;
  avg_household_size: number;
  avg_density: number | null;
  min_density: number | null;
  max_density: number | null;
}

export interface ZoneDetail {
  parish_code: string;
  parish_name: string;
  population: number | null;
  density: number | null;
  diversity_index: number | null;
  education_rate: number | null;
  median_income: number | null;
  avg_household_size: number | null;
  income_estimated: boolean;
  household_estimated: boolean;
  age_distribution: Record<string, number | null>;
  ancestry_breakdown: Record<string, number>;
  education_breakdown: Record<string, number>;
}
