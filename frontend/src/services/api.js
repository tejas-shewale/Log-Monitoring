import axios from "axios";

const API = axios.create({
  baseURL: import.meta.env.VITE_API_URL || "http://127.0.0.1:8004" // Default to localhost:8004 backend if VITE_API_URL is not set
});


// API functions
export const getApplications = (params = {}) => API.get("/applications", { params });
export const getApplication = (app) => API.get(`/applications/${app}`);
export const getErrors = (app, params = {}) => API.get(`/applications/${app}/errors`, { params });
export const getWarnings = (app, params = {}) => API.get(`/applications/${app}/warnings`, { params });
export const getWarningRows = (app, params = {}) => API.get(`/applications/${app}/warnings/rows`, { params });
export const getSimilarErrors = (app, errorId, params = {}) =>
  API.get(`/applications/${app}/errors/${errorId}/similar`, { params });
export const resetDatabase = () => API.post('/admin/reset');
export const sendReport = (payload) => API.post('/reports', payload);
