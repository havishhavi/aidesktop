/**
 * Admin API Service for RBAC endpoints
 */
import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

// Create axios instance with default config
const apiClient = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor to add auth token
apiClient.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('access_token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => Promise.reject(error)
);

// Response interceptor for error handling
apiClient.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      // Token expired or invalid
      localStorage.removeItem('access_token');
      localStorage.removeItem('user_data');
      localStorage.removeItem('user_type');
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);

/**
 * Authentication Services
 */
export const authAPI = {
  // Regular user login
  loginUser: async (email, password) => {
    const response = await apiClient.post('/api/auth/login', {
      username: email,
      password: password,
    }, {
      headers: {
        'Content-Type': 'application/x-www-form-urlencoded',
      },
    });
    return response.data;
  },

  // Admin login
  loginAdmin: async (email, password) => {
    const response = await apiClient.post('/api/admin/auth/login', {
      username: email,
      password: password,
    }, {
      headers: {
        'Content-Type': 'application/x-www-form-urlencoded',
      },
    });
    return response.data;
  },

  // Setup first admin
  setupAdmin: async (adminData) => {
    const formData = new FormData();
    formData.append('admin_email', adminData.email);
    formData.append('admin_password', adminData.password);
    formData.append('admin_first_name', adminData.firstName);
    formData.append('admin_last_name', adminData.lastName);
    formData.append('setup_key', adminData.setupKey);

    const response = await apiClient.post('/api/admin/auth/setup', formData);
    return response.data;
  },

  // Register user
  registerUser: async (userData) => {
    const response = await apiClient.post('/api/auth/register', userData);
    return response.data;
  },

  // Get current user profile
  getProfile: async () => {
    const response = await apiClient.get('/api/auth/me');
    return response.data;
  },

  // Get admin profile
  getAdminProfile: async () => {
    const response = await apiClient.get('/api/admin/auth/me');
    return response.data;
  },
};

/**
 * Admin API Services
 */
export const adminAPI = {
  // Dashboard stats
  getDashboardStats: async () => {
    const response = await apiClient.get('/api/admin/dashboard/stats');
    return response.data;
  },

  // User management
  getUsers: async (params = {}) => {
    const queryParams = new URLSearchParams(params).toString();
    const response = await apiClient.get(`/api/admin/users?${queryParams}`);
    return response.data;
  },

  getUserById: async (userId) => {
    const response = await apiClient.get(`/api/admin/users/${userId}`);
    return response.data;
  },

  updateUser: async (userId, userData) => {
    const response = await apiClient.put(`/api/admin/users/${userId}`, userData);
    return response.data;
  },

  deleteUser: async (userId) => {
    const response = await apiClient.delete(`/api/admin/users/${userId}`);
    return response.data;
  },

  activateUser: async (userId) => {
    const response = await apiClient.post(`/api/admin/users/${userId}/activate`);
    return response.data;
  },

  // Create additional admin
  createAdmin: async (adminData) => {
    const formData = new FormData();
    formData.append('admin_email', adminData.email);
    formData.append('admin_password', adminData.password);
    formData.append('admin_first_name', adminData.firstName);
    formData.append('admin_last_name', adminData.lastName);

    const response = await apiClient.post('/api/admin/auth/create-admin', formData);
    return response.data;
  },

  // System settings
  getSystemSettings: async () => {
    const response = await apiClient.get('/api/admin/settings');
    return response.data;
  },

  updateSystemSettings: async (settings) => {
    const response = await apiClient.put('/api/admin/settings', settings);
    return response.data;
  },
};

/**
 * User API Services
 */
export const userAPI = {
  // User profile management
  updateProfile: async (profileData) => {
    const response = await apiClient.put('/api/user/profile', profileData);
    return response.data;
  },

  changePassword: async (passwordData) => {
    const response = await apiClient.put('/api/user/change-password', passwordData);
    return response.data;
  },
};

/**
 * Utility functions
 */
export const authUtils = {
  // Store authentication data
  storeAuthData: (authResponse) => {
    localStorage.setItem('access_token', authResponse.access_token);
    localStorage.setItem('user_data', JSON.stringify(authResponse.user));
    localStorage.setItem('user_type', authResponse.user.user_type);
  },

  // Get stored user data
  getStoredUserData: () => {
    const userData = localStorage.getItem('user_data');
    return userData ? JSON.parse(userData) : null;
  },

  // Get user type
  getUserType: () => {
    return localStorage.getItem('user_type');
  },

  // Check if user is admin
  isAdmin: () => {
    return localStorage.getItem('user_type') === 'admin';
  },

  // Check if user is authenticated
  isAuthenticated: () => {
    return !!localStorage.getItem('access_token');
  },

  // Logout
  logout: () => {
    localStorage.removeItem('access_token');
    localStorage.removeItem('user_data');
    localStorage.removeItem('user_type');
  },
};

export default apiClient;