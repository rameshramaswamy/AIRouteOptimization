import axios from "axios";

// Geo-Engine Client
const api = axios.create({ baseURL: "/api" });

// AI-Agent Client
const aiApi = axios.create({ baseURL: "/ai" });

// --- Existing Phase 1/2 ---
export const fetchTrucks = () => api.get("/trucks").then((res) => res.data);
export const triggerOptimization = (data) =>
  api.post("/plans/optimize", data).then((res) => res.data);
export const getPlanStatus = (taskId) =>
  api.get(`/plans/${taskId}`).then((res) => res.data);

// --- New Phase 4: AI ---
export const sendChatQuery = (query) =>
  aiApi.post("/chat/query", { query }).then((res) => res.data);
export const ingestEmail = (text) =>
  aiApi.post("/ingest/text", { text }).then((res) => res.data);
