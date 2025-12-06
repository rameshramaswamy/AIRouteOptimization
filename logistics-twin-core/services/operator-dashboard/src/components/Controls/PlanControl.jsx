import React, { useState } from "react";
import { useDashboard } from "../../context/DashboardContext";
import { triggerOptimization, getPlanStatus } from "../../services/api";

// Helper to generate random coords in Delaware
const randomLoc = () => ({
  lat: 38.5 + Math.random() * (39.7 - 38.5),
  lon: -75.7 + Math.random() * (-75.1 - -75.7),
});

export default function PlanControl() {
  const { setRoutes, setIsOptimizing, isOptimizing } = useDashboard();
  const [statusMsg, setStatusMsg] = useState("Ready");

  const handleRunOptimization = async () => {
    setIsOptimizing(true);
    setStatusMsg("Generating 50 Orders...");

    // 1. Generate Payload
    const payload = {
      id: crypto.randomUUID(),
      orders: Array.from({ length: 50 }).map((_, i) => ({
        id: `ord-${i}`,
        location: randomLoc(),
        weight: Math.floor(Math.random() * 200) + 50,
        service_duration: 300,
        time_window: { start: 28800, end: 61200 },
      })),
      trucks: Array.from({ length: 5 }).map((_, i) => ({
        id: `trk-${i}`,
        start_location: randomLoc(),
        capacity: 3000,
        shift_window: { start: 25200, end: 68400 },
      })),
      config: { timeout: 30, profile: "fast" },
    };

    try {
      // 2. Trigger Backend
      setStatusMsg("Sending to Solver...");
      const { task_id } = await triggerOptimization(payload);

      setStatusMsg(`Solving (Task: ${task_id.substring(0, 8)})...`);

      // 3. Poll for Results
      const interval = setInterval(async () => {
        const status = await getPlanStatus(task_id);

        if (status.status === "SUCCESS") {
          clearInterval(interval);
          setRoutes(status.result.routes);
          setStatusMsg(
            `Success! Generated ${status.result.routes.length} routes.`
          );
          setIsOptimizing(false);
        } else if (status.status === "FAILURE") {
          clearInterval(interval);
          setStatusMsg("Optimization Failed.");
          setIsOptimizing(false);
        }
      }, 1000);
    } catch (error) {
      console.error(error);
      setStatusMsg("Error connecting to API");
      setIsOptimizing(false);
    }
  };

  return (
    <div
      style={{
        position: "absolute",
        top: 20,
        right: 20,
        zIndex: 1000,
        background: "white",
        padding: "1.5rem",
        borderRadius: "8px",
        boxShadow: "0 4px 6px rgba(0,0,0,0.1)",
        minWidth: "250px",
      }}
    >
      <h3 style={{ margin: "0 0 10px 0", fontSize: "1.1rem" }}>
        Dispatcher Controls
      </h3>

      <div style={{ marginBottom: "10px", fontSize: "0.9rem", color: "#666" }}>
        Status: <strong>{statusMsg}</strong>
      </div>

      <button
        onClick={handleRunOptimization}
        disabled={isOptimizing}
        style={{
          width: "100%",
          padding: "10px",
          background: isOptimizing ? "#bdc3c7" : "#2ecc71",
          color: "white",
          border: "none",
          borderRadius: "4px",
          cursor: isOptimizing ? "not-allowed" : "pointer",
          fontWeight: "bold",
        }}
      >
        {isOptimizing ? "Processing..." : "Run Simulation"}
      </button>
    </div>
  );
}
