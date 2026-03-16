import axios from "axios";

const API = axios.create({
  baseURL: "http://127.0.0.1:8002"
});

export const getApplications = (params = {}) => API.get("/applications", { params });
export const getApplication = (app) => API.get(`/applications/${app}`);
export const getErrors = (app, params = {}) => API.get(`/applications/${app}/errors`, { params });
export const getWarnings = (app, params = {}) => API.get(`/applications/${app}/warnings`, { params });
export const getSimilarErrors = (app, errorId, params = {}) =>
  API.get(`/applications/${app}/errors/${errorId}/similar`, { params });
