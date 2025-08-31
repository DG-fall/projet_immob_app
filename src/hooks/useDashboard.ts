import { useQuery } from '@tanstack/react-query';
import { dashboardService, type DashboardStats } from '@/services/dashboard.service';

export const useDashboard = () => {
  const { data, isLoading, error } = useQuery<DashboardStats>({
    queryKey: ['dashboardStats'],
    queryFn: () => dashboardService.getStats(),
  });

  return {
    stats: data,
    isLoading,
    error,
  };
};