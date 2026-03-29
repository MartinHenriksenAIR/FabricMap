import type { IndicatorConfig } from "../../types";

interface LegendProps {
  config: IndicatorConfig;
  breaks: number[];
}

export function Legend({ config, breaks }: LegendProps) {
  const { colours, format } = config;

  return (
    <div
      style={{
        position: "absolute",
        bottom: 24,
        right: 24,
        background: "rgba(255,255,255,0.95)",
        padding: "10px 14px",
        borderRadius: 8,
        boxShadow: "0 1px 4px rgba(0,0,0,0.15)",
        zIndex: 1000,
        fontSize: 12,
      }}
    >
      <div style={{ fontWeight: 600, marginBottom: 6 }}>
        {config.label} ({config.unit})
      </div>
      {colours.map((colour, i) => {
        const from = i === 0 ? null : breaks[i - 1];
        const to = i < breaks.length ? breaks[i] : null;

        let label: string;
        if (from == null && to != null) label = `≤ ${format(to)}`;
        else if (from != null && to == null) label = `> ${format(from)}`;
        else if (from != null && to != null) label = `${format(from)} – ${format(to)}`;
        else label = "";

        return (
          <div key={i} style={{ display: "flex", alignItems: "center", gap: 6, marginBottom: 2 }}>
            <div
              style={{
                width: 16,
                height: 12,
                background: colour,
                borderRadius: 2,
                border: "1px solid #ccc",
              }}
            />
            <span style={{ color: "#555" }}>{label}</span>
          </div>
        );
      })}
    </div>
  );
}
