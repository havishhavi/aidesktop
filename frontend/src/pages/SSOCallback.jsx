import React, { useEffect, useState } from 'react';
import { useNavigate, useSearchParams } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { authService } from '../services/authService';
import toast from 'react-hot-toast';

const SSOCallback = () => {
  const [searchParams] = useSearchParams();
  const navigate = useNavigate();
  const { handleSSOLogin } = useAuth();
  const [error, setError] = useState(null);

  useEffect(() => {
    const processAuth = async () => {
      const token = searchParams.get('token');
      
      if (!token) {
        setError('No authentication token received');
        toast.error('Authentication failed: No token received');
        setTimeout(() => navigate('/login'), 3000);
        return;
      }

      try {
        // First store the token in localStorage and set headers
        authService.handleSSOCallback(token);
        
        // Then complete the authentication process via context
        const result = await handleSSOLogin(token);
        
        if (result.success) {
          navigate('/dashboard');
        } else {
          setError('Failed to authenticate with the provided token');
          setTimeout(() => navigate('/login'), 3000);
        }
      } catch (err) {
        console.error('SSO authentication error:', err);
        setError('An error occurred during authentication');
        toast.error('Authentication failed');
        setTimeout(() => navigate('/login'), 3000);
      }
    };

    processAuth();
  }, [searchParams, navigate, handleSSOLogin]);

  return (
    <div className="min-h-screen flex items-center justify-center bg-gray-50 py-12 px-4 sm:px-6 lg:px-8">
      <div className="max-w-md w-full space-y-8 text-center">
        {error ? (
          <div className="bg-red-50 p-4 rounded-md">
            <h2 className="text-xl font-medium text-red-800 mb-2">Authentication Failed</h2>
            <p className="text-red-700">{error}</p>
            <p className="mt-2 text-sm text-gray-600">Redirecting to login page...</p>
          </div>
        ) : (
          <>
            <h2 className="text-2xl font-bold text-gray-900">
              Completing your sign-in
            </h2>
            <p className="mt-2 text-gray-600">
              Please wait while we authenticate your account...
            </p>
            <div className="mt-5 flex justify-center">
              <div className="w-16 h-16 border-t-4 border-b-4 border-primary-600 rounded-full animate-spin"></div>
            </div>
          </>
        )}
      </div>
    </div>
  );
};

export default SSOCallback;