import type { ParishFeature } from "../types";

export function computeSummary(features: ParishFeature[]) {
  let totalPop = 0;
  let weightedIncome = 0;
  let weightedEducation = 0;
  let weightedDiversity = 0;
  let weightedHousehold = 0;
  const densities: number[] = [];
  let count = 0;

  for (const f of features) {
    const p = f.properties;
    const pop = p.population;
    if (pop == null || pop === 0) continue;

    count++;
    totalPop += pop;
    weightedIncome += (p.median_income ?? 0) * pop;
    weightedEducation += (p.education_rate ?? 0) * pop;
    weightedDiversity += (p.diversity_index ?? 0) * pop;
    weightedHousehold += (p.avg_household_size ?? 0) * pop;
    if (p.density != null) densities.push(p.density);
  }

  if (totalPop === 0) return null;

  return {
    total_population: totalPop,
    parish_count: count,
    avg_income: Math.round(weightedIncome / totalPop),
    avg_education_rate: +(weightedEducation / totalPop).toFixed(4),
    avg_diversity_index: +(weightedDiversity / totalPop).toFixed(4),
    avg_household_size: +(weightedHousehold / totalPop).toFixed(2),
    avg_density: densities.length
      ? +(densities.reduce((a, b) => a + b, 0) / densities.length).toFixed(1)
      : null,
  };
}
