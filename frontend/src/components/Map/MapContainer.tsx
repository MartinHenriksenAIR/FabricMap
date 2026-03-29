import { MapContainer as LeafletMap, TileLayer } from "react-leaflet";
import "leaflet/dist/leaflet.css";
import type { ParishCollection, ParishFeature, IndicatorKey } from "../../types";
import { ChoroplethLayer } from "./ChoroplethLayer";
import { Legend } from "./Legend";
import { getIndicatorConfig, computeQuantileBreaks, getIndicatorValue } from "../../utils/colours";
import { useMemo } from "react";

interface MapViewProps {
  data: ParishCollection;
  activeIndicator: IndicatorKey;
  onZoneClick: (feature: ParishFeature) => void;
  selectedCode: string | null;
}

export function MapView({ data, activeIndicator, onZoneClick, selectedCode }: MapViewProps) {
  const config = getIndicatorConfig(activeIndicator);

  const breaks = useMemo(() => {
    const values: number[] = [];
    for (const f of data.features) {
      const val = getIndicatorValue(f.properties, activeIndicator);
      if (val != null) values.push(val);
    }
    return computeQuantileBreaks(values, config.colours.length);
  }, [data, activeIndicator, config.colours.length]);

  return (
    <div style={{ position: "relative", flex: 1 }}>
      <LeafletMap
        center={[55.676, 12.568]}
        zoom={12}
        style={{ height: "100%", width: "100%" }}
      >
        <TileLayer
          attribution='&copy; <a href="https://carto.com/">CARTO</a>'
          url="https://{s}.basemaps.cartocdn.com/light_all/{z}/{x}/{y}{r}.png"
        />
        <ChoroplethLayer
          data={data}
          activeIndicator={activeIndicator}
          onZoneClick={onZoneClick}
          selectedCode={selectedCode}
        />
      </LeafletMap>
      <Legend config={config} breaks={breaks} />
    </div>
  );
}
