import { useState } from "react";
import { Header } from "./components/Layout/Header";
import { LayerControl } from "./components/Map/LayerControl";
import { MapView } from "./components/Map/MapContainer";
import { DetailPanel } from "./components/Panel/DetailPanel";
import { SummaryPanel } from "./components/Panel/SummaryPanel";
import { useMapData } from "./hooks/useMapData";
import { useSelectedZone } from "./hooks/useSelectedZone";
import type { IndicatorKey } from "./types";

function App() {
  const { data, loading, error } = useMapData();
  const { selectedZone, selectZone, clearSelection } = useSelectedZone();
  const [activeIndicator, setActiveIndicator] = useState<IndicatorKey>("median_income");

  if (loading) {
    return (
      <div style={{ display: "flex", alignItems: "center", justifyContent: "center", height: "100vh" }}>
        <div style={{ textAlign: "center" }}>
          <div style={{ fontSize: 18, fontWeight: 600, marginBottom: 8 }}>FabricMap</div>
          <div style={{ color: "#6b7280" }}>Loading Copenhagen data...</div>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div style={{ display: "flex", alignItems: "center", justifyContent: "center", height: "100vh" }}>
        <div style={{ textAlign: "center", color: "#dc2626" }}>
          <div style={{ fontSize: 18, fontWeight: 600, marginBottom: 8 }}>Error</div>
          <div>{error}</div>
          <div style={{ marginTop: 8, fontSize: 13, color: "#6b7280" }}>
            Make sure the backend is running on port 8000
          </div>
        </div>
      </div>
    );
  }

  if (!data) return null;

  return (
    <div style={{ display: "flex", flexDirection: "column", height: "100vh", fontFamily: "Inter, system-ui, sans-serif" }}>
      <Header />
      <LayerControl activeIndicator={activeIndicator} onChange={setActiveIndicator} />
      <div style={{ display: "flex", flex: 1, overflow: "hidden" }}>
        <MapView
          data={data}
          activeIndicator={activeIndicator}
          onZoneClick={selectZone}
          selectedCode={selectedZone?.properties.parish_code ?? null}
        />
        {selectedZone && (
          <DetailPanel feature={selectedZone} onClose={clearSelection} />
        )}
      </div>
      <SummaryPanel data={data} />
    </div>
  );
}

export default App;
