import React from "react";
import { QueryClient, QueryClientProvider } from "react-query";
import DashboardLayout from "./components/Layout/DashboardLayout";
import FleetMap from "./components/Map/FleetMap";
import PlanControl from "./components/Controls/PlanControl";
import ChatWidget from "./components/AI/ChatWidget"; // New
import IngestModal from "./components/AI/IngestModal"; // New
import { DashboardProvider } from "./context/DashboardContext";

const queryClient = new QueryClient();

function App() {
  return (
    <QueryClientProvider client={queryClient}>
      <DashboardProvider>
        <DashboardLayout>
          <FleetMap />
          <PlanControl />
          {/* AI Components */}
          <ChatWidget />
          <IngestModal />
        </DashboardLayout>
      </DashboardProvider>
    </QueryClientProvider>
  );
}

export default App;
