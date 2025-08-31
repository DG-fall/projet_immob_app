import { useState, useEffect } from 'react';
import AuthService, { LoginCredentials, User } from '@/services/auth.service';

export const useAuth = () => {
  const [isAuthenticated, setIsAuthenticated] = useState(false);
  const [user, setUser] = useState<User | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    checkAuth();
  }, []);

  const checkAuth = async () => {
    const token = AuthService.getToken();
    if (token) {
      try {
        const userInfo = await AuthService.getCurrentUser();
        setUser(userInfo);
        setIsAuthenticated(true);
      } catch (error) {
        // Token invalide ou expiré
        AuthService.logout();
        setIsAuthenticated(false);
        setUser(null);
      }
    }
    setLoading(false);
  };

  const login = async (credentials: LoginCredentials) => {
    try {
      const response = await AuthService.login(credentials);
      const userInfo = await AuthService.getCurrentUser();
      setUser(userInfo);
      setIsAuthenticated(true);
      return response;
    } catch (error) {
      throw error;
    }
  };

  const logout = () => {
    AuthService.logout();
    setIsAuthenticated(false);
    setUser(null);
  };

  return {
    isAuthenticated,
    user,
    loading,
    login,
    logout,
    checkAuth
  };
};