import React, { createContext, useContext, useState } from "react";

const DashboardContext = createContext();

export function DashboardProvider({ children }) {
  // State for the optimized plan
  const [routes, setRoutes] = useState([]);
  const [isOptimizing, setIsOptimizing] = useState(false);

  // State for current fleet status (could be real-time later)
  const [trucks, setTrucks] = useState([]);

  return (
    <DashboardContext.Provider
      value={{
        routes,
        setRoutes,
        trucks,
        setTrucks,
        isOptimizing,
        setIsOptimizing,
      }}
    >
      {children}
    </DashboardContext.Provider>
  );
}

export const useDashboard = () => useContext(DashboardContext);
