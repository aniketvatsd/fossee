/**
 * API Service for Chemical Equipment Visualizer
 */
import axios from 'axios';

// Base URL for API
const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000/api';

// Create axios instance
const api = axios.create({
    baseURL: API_BASE_URL,
    headers: {
        'Content-Type': 'application/json',
    },
});

// Request interceptor: add auth token, omit Content-Type for FormData so axios sets multipart
api.interceptors.request.use(
    (config) => {
        const token = localStorage.getItem('token');
        if (token) {
            config.headers.Authorization = `Token ${token}`;
        }
        if (config.data instanceof FormData) {
            delete config.headers['Content-Type'];
        }
        return config;
    },
    (error) => {
        return Promise.reject(error);
    }
);

// Response interceptor for error handling
api.interceptors.response.use(
    (response) => response,
    (error) => {
        // Network error (backend unreachable)
        if (!error.response) {
            error.apiUnreachable = true;
            error.message = 'Cannot connect to API. Is the backend running at ' + (import.meta.env.VITE_API_URL || 'http://localhost:8000/api') + '?';
        }
        if (error.response?.status === 401) {
            localStorage.removeItem('token');
            localStorage.removeItem('user');
            window.location.href = '/login';
        }
        return Promise.reject(error);
    }
);

/**
 * Authentication API
 */
export const authAPI = {
    login: async (username, password) => {
        const response = await api.post('/auth/login/', { username, password });
        return response.data;
    },

    guestLogin: async () => {
        const response = await api.post('/auth/guest/');
        return response.data;
    },

    googleLogin: async (credential) => {
        const response = await api.post('/auth/google/', { credential });
        return response.data;
    },

    logout: () => {
        localStorage.removeItem('token');
        localStorage.removeItem('user');
    },
};

/**
 * Get a user-friendly error message from an API error.
 */
export function getApiErrorMessage(error, fallback = 'Something went wrong. Please try again.') {
    if (!error) return fallback;
    if (error.apiUnreachable && error.message) return error.message;
    const data = error.response?.data;
    if (!data) return error.response?.statusText || fallback;
    if (typeof data === 'string') {
        if (data.trimStart().startsWith('<')) return 'Server error. Please try again.';
        return data.slice(0, 200);
    }
    if (data.error) return typeof data.error === 'string' ? data.error : JSON.stringify(data.error);
    if (data.detail) return typeof data.detail === 'string' ? data.detail : JSON.stringify(data.detail);
    if (data.message) return data.message;
    if (data.file && Array.isArray(data.file)) return data.file[0] || fallback;
    if (typeof data === 'object') return JSON.stringify(data).slice(0, 200);
    return fallback;
}

/**
 * Dataset API
 */
export const datasetAPI = {
    upload: async (file, onProgress) => {
        const formData = new FormData();
        formData.append('file', file);

        const response = await api.post('/upload/', formData, {
            onUploadProgress: (progressEvent) => {
                if (onProgress) {
                    const percent = Math.round((progressEvent.loaded * 100) / progressEvent.total);
                    onProgress(percent);
                }
            },
        });
        return response.data;
    },

    getSummary: async (datasetId = null) => {
        const params = datasetId ? { dataset_id: datasetId } : {};
        const response = await api.get('/summary/', { params });
        return response.data;
    },

    getHistory: async () => {
        const response = await api.get('/history/');
        return response.data;
    },

    downloadReport: async (datasetId = null) => {
        const params = datasetId ? { dataset_id: datasetId } : {};
        const response = await api.get('/report/', {
            params,
            responseType: 'blob',
        });

        const url = window.URL.createObjectURL(new Blob([response.data]));
        const link = document.createElement('a');
        link.href = url;
        link.setAttribute('download', `equipment_report_${datasetId || 'latest'}.pdf`);
        document.body.appendChild(link);
        link.click();
        link.remove();
        window.URL.revokeObjectURL(url);
    },

    /**
     * Export current summary + equipment data as CSV (client-side).
     */
    exportSummaryAsCsv: (summary, filename = 'equipment_summary') => {
        if (!summary?.equipment_data?.length) return;
        const headers = ['Equipment Name', 'Type', 'Flowrate', 'Pressure', 'Temperature'];
        const rows = summary.equipment_data.map((row) =>
            [row.name ?? '', row.type ?? '', row.flowrate ?? 0, row.pressure ?? 0, row.temperature ?? 0].join(',')
        );
        const csv = [headers.join(','), ...rows].join('\n');
        const blob = new Blob([csv], { type: 'text/csv;charset=utf-8;' });
        const url = window.URL.createObjectURL(blob);
        const link = document.createElement('a');
        link.href = url;
        link.setAttribute('download', `${filename}.csv`);
        document.body.appendChild(link);
        link.click();
        link.remove();
        window.URL.revokeObjectURL(url);
    },
};

export default api;
