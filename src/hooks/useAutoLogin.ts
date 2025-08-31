import { useEffect } from 'react';
import { useAuth } from './useAuth';
import { toast } from '@/components/ui/use-toast';

export const useAutoLogin = () => {
  const { login, isAuthenticated } = useAuth();

  useEffect(() => {
    const autoLogin = async () => {
      if (!isAuthenticated) {
        try {
          // Tentative de connexion automatique avec les credentials par défaut
          await login({
            username: 'admin',
            password: 'admin123'
          });
          
          toast({
            title: "Connexion réussie",
            description: "Vous êtes connecté avec le compte admin par défaut.",
          });
        } catch (error) {
          console.log('Auto-login échoué, redirection vers la page de connexion');
          // L'utilisateur sera redirigé vers la page de login par ProtectedRoute
        }
      }
    };

    autoLogin();
  }, [login, isAuthenticated]);
};