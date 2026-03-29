import { useEffect, useMemo, useRef } from "react";
import { GeoJSON, useMap } from "react-leaflet";
import L from "leaflet";
import type { ParishCollection, ParishFeature, IndicatorKey } from "../../types";
import {
  getIndicatorConfig,
  computeQuantileBreaks,
  getColour,
  getIndicatorValue,
} from "../../utils/colours";

interface ChoroplethLayerProps {
  data: ParishCollection;
  activeIndicator: IndicatorKey;
  onZoneClick: (feature: ParishFeature) => void;
  selectedCode: string | null;
}

export function ChoroplethLayer({
  data,
  activeIndicator,
  onZoneClick,
  selectedCode,
}: ChoroplethLayerProps) {
  const map = useMap();
  const geoJsonRef = useRef<L.GeoJSON | null>(null);

  const config = getIndicatorConfig(activeIndicator);

  const breaks = useMemo(() => {
    const values: number[] = [];
    for (const f of data.features) {
      const val = getIndicatorValue(f.properties, activeIndicator);
      if (val != null) values.push(val);
    }
    return computeQuantileBreaks(values, config.colours.length);
  }, [data, activeIndicator, config.colours.length]);

  const styleFeature = (feature: ParishFeature | undefined) => {
    if (!feature) return {};
    const val = getIndicatorValue(feature.properties, activeIndicator);
    const isSelected = feature.properties.parish_code === selectedCode;
    return {
      fillColor: getColour(val, breaks, config.colours),
      fillOpacity: 0.75,
      color: isSelected ? "#111" : "#fff",
      weight: isSelected ? 3 : 1,
      opacity: 1,
    };
  };

  const onEachFeature = (feature: ParishFeature, layer: L.Layer) => {
    const p = feature.properties;
    const val = getIndicatorValue(p, activeIndicator);

    (layer as L.Path).bindTooltip(
      `<strong>${p.parish_name}</strong><br/>${config.label}: ${config.format(val)}`,
      { sticky: true }
    );

    layer.on({
      click: () => onZoneClick(feature),
      mouseover: (e: L.LeafletEvent) => {
        const target = e.target as L.Path;
        target.setStyle({ weight: 3, color: "#333" });
        target.bringToFront();
      },
      mouseout: (e: L.LeafletEvent) => {
        if (geoJsonRef.current) {
          geoJsonRef.current.resetStyle(e.target);
        }
      },
    });
  };

  // Fit bounds on first load
  useEffect(() => {
    if (geoJsonRef.current && data.features.length > 0) {
      const bounds = geoJsonRef.current.getBounds();
      if (bounds.isValid()) {
        map.fitBounds(bounds, { padding: [20, 20] });
      }
    }
  }, [data, map]);

  return (
    <GeoJSON
      key={`${activeIndicator}-${selectedCode}`}
      ref={(ref) => {
        geoJsonRef.current = ref as unknown as L.GeoJSON;
      }}
      data={data}
      style={(feature) => styleFeature(feature as ParishFeature)}
      onEachFeature={(feature, layer) =>
        onEachFeature(feature as ParishFeature, layer)
      }
    />
  );
}
