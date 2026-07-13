import axios from "axios";

const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL || "http://127.0.0.1:5000/api",
  timeout: 120000
});

api.interceptors.request.use((config) => {
  const token = localStorage.getItem("token");
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  console.log("API request:", config.method?.toUpperCase(), config.baseURL, config.url);
  return config;
});

api.interceptors.response.use(
  (response) => {
    console.log("API response:", response.status, response.config.url, response.data);
    return response;
  },
  (error) => {
    console.error("API error:", error.response?.status, error.config?.url, error.response?.data || error.message);
    if (error.response?.status === 401) {
      localStorage.removeItem("token");
      localStorage.removeItem("user");
      if (window.location.pathname !== "/login") {
        window.location.assign("/login");
      }
    }
    return Promise.reject(error);
  }
);

export default api;

export function getApiError(error) {
  if (error.response?.data?.error) {
    return error.response.data.error;
  }
  if (error.response?.data?.message) {
    return error.response.data.message;
  }
  if (error.code === "ERR_NETWORK") {
    return "Cannot connect to the backend. Start Flask on http://127.0.0.1:5000 and try again.";
  }
  if (error.code === "ECONNABORTED") {
    return "Prediction timed out after 120 seconds. Check /api/debug-model to confirm the model is loaded once and the backend is not retraining.";
  }
  return error.message || "Request failed. Please try again with a clear livestock image.";
}
