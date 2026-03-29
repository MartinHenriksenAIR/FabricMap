export function Header() {
  return (
    <header
      style={{
        padding: "12px 24px",
        borderBottom: "1px solid #e5e7eb",
        display: "flex",
        alignItems: "center",
        gap: 16,
        background: "#fff",
      }}
    >
      <h1 style={{ margin: 0, fontSize: 20, fontWeight: 700, color: "#111" }}>
        FabricMap
      </h1>
      <span style={{ color: "#6b7280", fontSize: 14 }}>
        Understand the social fabric before you design
      </span>
    </header>
  );
}
