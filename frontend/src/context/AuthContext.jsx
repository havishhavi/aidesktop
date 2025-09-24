import React, { createContext, useContext, useState, useEffect } from 'react';
import { authService, userService } from '../services/authService';
import toast from 'react-hot-toast';

// Create context
const AuthContext = createContext();

export { AuthContext };

// Export the hook to use the context
export function useAuth() {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
}

// Export the provider component
export function AuthProvider({ children }) {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);
  const [isAuthenticated, setIsAuthenticated] = useState(false);

  useEffect(() => {
    const initializeAuth = async () => {
      const token = localStorage.getItem('accessToken');
      if (token) {
        try {
          // Verify token and get user info
          const userData = await userService.getCurrentUser();
          setUser(userData);
          setIsAuthenticated(true);
        } catch (error) {
          console.error('Failed to fetch user profile:', error);
          // Clear invalid tokens
          authService.logout();
        }
      }
      setLoading(false);
    };

    initializeAuth();
  }, []);

  const login = async (email, password) => {
    try {
      const response = await authService.login({ email, password });
      const { access_token, refresh_token } = response;
      
      // Store tokens
      localStorage.setItem('accessToken', access_token);
      localStorage.setItem('refreshToken', refresh_token);
      
      // Get user profile
      const userData = await userService.getCurrentUser();
      setUser(userData);
      setIsAuthenticated(true);
      
      toast.success('Login successful!');
      return { success: true };
    } catch (error) {
      const errorMessage = error.response?.data?.detail || 'Login failed';
      toast.error(errorMessage);
      return { success: false, error: errorMessage };
    }
  };

  const register = async (userData) => {
    try {
      await authService.register(userData);
      toast.success('Registration successful! Please login.');
      return { success: true };
    } catch (error) {
      const errorMessage = error.response?.data?.detail || 'Registration failed';
      toast.error(errorMessage);
      return { success: false, error: errorMessage };
    }
  };

  const logout = () => {
    authService.logout();
    setUser(null);
    setIsAuthenticated(false);
    toast.success('Logged out successfully');
  };

  const updateUser = async (userData) => {
    try {
      const updatedUser = await userService.updateProfile(userData);
      setUser(updatedUser);
      toast.success('Profile updated successfully');
      return { success: true };
    } catch (error) {
      const errorMessage = error.response?.data?.detail || 'Update failed';
      toast.error(errorMessage);
      return { success: false, error: errorMessage };
    }
  };

  // Handle SSO login completion
const handleSSOLogin = async (token, userData) => {
  try {
    // Store token first
    localStorage.setItem('accessToken', token);
    
    // Set user data directly if provided, otherwise fetch from API
    if (userData) {
      setUser(userData);
      setIsAuthenticated(true);
    } else {
      // Get user profile from API
      const userProfile = await userService.getCurrentUser();
      setUser(userProfile);
      setIsAuthenticated(true);
    }
    
    toast.success('SSO login successful!');
    return { success: true };
  } catch (error) {
    console.error('SSO login error:', error);
    toast.error('SSO authentication failed');
    return { success: false, error: 'SSO authentication failed' };
  }
};

  const value = {
    user,
    loading,
    isAuthenticated,
    setIsAuthenticated,
    login,
    register,
    logout,
    updateUser,
    handleSSOLogin
  };

  return (
    <AuthContext.Provider value={value}>
      {children}
    </AuthContext.Provider>
  );
}



// import React, { createContext, useContext, useState, useEffect } from 'react';
// import { authService, userService } from '../services/authService';
// import toast from 'react-hot-toast';

// const AuthContext = createContext();

// export const useAuth = () => {
//   const context = useContext(AuthContext);
//   if (!context) {
//     throw new Error('useAuth must be used within an AuthProvider');
//   }
//   return context;
// };

// export const AuthProvider = ({ children }) => {
//   const [user, setUser] = useState(null);
//   const [loading, setLoading] = useState(true);
//   const [isAuthenticated, setIsAuthenticated] = useState(false);

//   useEffect(() => {
//     const initializeAuth = async () => {
//       const token = localStorage.getItem('accessToken');
//       if (token) {
//         try {
//           // Verify token and get user info
//           const userData = await userService.getCurrentUser();
//           setUser(userData);
//           setIsAuthenticated(true);
//         } catch (error) {
//           console.error('Failed to fetch user profile:', error);
//           // Clear invalid tokens
//           authService.logout();
//         }
//       }
//       setLoading(false);
//     };

//     initializeAuth();
//   }, []);

//   const login = async (email, password) => {
//     try {
//       const response = await authService.login({ email, password });
//       const { access_token, refresh_token } = response;
      
//       // Store tokens
//       localStorage.setItem('accessToken', access_token);
//       localStorage.setItem('refreshToken', refresh_token);
      
//       // Get user profile
//       const userData = await userService.getCurrentUser();
//       setUser(userData);
//       setIsAuthenticated(true);
      
//       toast.success('Login successful!');
//       return { success: true };
//     } catch (error) {
//       const errorMessage = error.response?.data?.detail || 'Login failed';
//       toast.error(errorMessage);
//       return { success: false, error: errorMessage };
//     }
//   };

//   const register = async (userData) => {
//     try {
//       await authService.register(userData);
//       toast.success('Registration successful! Please login.');
//       return { success: true };
//     } catch (error) {
//       const errorMessage = error.response?.data?.detail || 'Registration failed';
//       toast.error(errorMessage);
//       return { success: false, error: errorMessage };
//     }
//   };

//   const logout = () => {
//     authService.logout();
//     setUser(null);
//     setIsAuthenticated(false);
//     toast.success('Logged out successfully');
//   };

//   const updateUser = async (userData) => {
//     try {
//       const updatedUser = await userService.updateProfile(userData);
//       setUser(updatedUser);
//       toast.success('Profile updated successfully');
//       return { success: true };
//     } catch (error) {
//       const errorMessage = error.response?.data?.detail || 'Update failed';
//       toast.error(errorMessage);
//       return { success: false, error: errorMessage };
//     }
//   };

//   const value = {
//     user,
//     loading,
//     isAuthenticated,
//     login,
//     register,
//     logout,
//     updateUser
//   };

//   return (
//     <AuthContext.Provider value={value}>
//       {children}
//     </AuthContext.Provider>
//   );
// };
