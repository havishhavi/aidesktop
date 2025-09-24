import api from './api';

export const authService = {
  // Register a new user
  register: async (userData) => {
    const response = await api.post('/api/auth/register', userData);
    return response.data;
  },

  // Login user
  login: async (credentials) => {
    const response = await api.post('/api/auth/login', credentials);
    return response.data;
  },

  // Refresh access token
  refreshToken: async (refreshToken) => {
    const response = await api.post('/api/auth/refresh', {
      refresh_token: refreshToken
    });
    return response.data;
  },

  // Logout (client-side cleanup)
  logout: () => {
    localStorage.removeItem('accessToken');
    localStorage.removeItem('refreshToken');
    delete api.defaults.headers.common['Authorization'];
  },

  initiateGoogleLogin: () => {
    console.log('Initiating Google login...');
    console.log('API URL:', import.meta.env.VITE_API_URL);
    const redirectUrl = `${import.meta.env.VITE_API_URL}/api/auth/login/google`;
    console.log('Redirecting to:', redirectUrl);
    window.location.href = redirectUrl;
    //window.location.href = `${import.meta.env.VITE_API_URL}/api/auth/login/google`;
  },

  handleSSOCallback: (token) => {
    localStorage.setItem('accessToken', token);
    api.defaults.headers.common['Authorization'] = `Bearer ${token}`;
    return true;
  }
};

export const userService = {
  // Get current user profile
  getCurrentUser: async () => {
    const response = await api.get('/api/users/me');
    return response.data;
  },

  // Update current user profile
  updateProfile: async (userData) => {
    const response = await api.put('/api/users/me', userData);
    return response.data;
  },

  // Deactivate current user account
  deactivateAccount: async () => {
    const response = await api.delete('/api/users/me');
    return response.data;
  }
};