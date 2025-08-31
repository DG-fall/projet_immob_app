import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { landlordsService } from '@/services/landlords.service';
import type { BailleurFilters, CreateBailleurData } from '@/types';

const QUERY_KEYS = {
  all: ['landlords'] as const,
  lists: () => [...QUERY_KEYS.all, 'list'] as const,
  list: (filters: BailleurFilters) => [...QUERY_KEYS.lists(), filters] as const,
  details: () => [...QUERY_KEYS.all, 'detail'] as const,
  detail: (id: number) => [...QUERY_KEYS.details(), id] as const,
};

export function useLandlords(filters: BailleurFilters = {}) {
  return useQuery({
    queryKey: QUERY_KEYS.list(filters),
    queryFn: () => landlordsService.list(filters),
    staleTime: 5 * 60 * 1000, // 5 minutes
  });
}

export function useLandlord(id: number) {
  return useQuery({
    queryKey: QUERY_KEYS.detail(id),
    queryFn: () => landlordsService.getById(id),
    enabled: !!id,
    staleTime: 5 * 60 * 1000, // 5 minutes
  });
}

export function useCreateLandlord() {
  const queryClient = useQueryClient();
  
  return useMutation({
    mutationFn: landlordsService.create,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: QUERY_KEYS.all });
      queryClient.invalidateQueries({ queryKey: ['dashboardStats'] });
    },
  });
}

export function useUpdateLandlord() {
  const queryClient = useQueryClient();
  
  return useMutation({
    mutationFn: ({ id, data }: { id: number; data: Partial<CreateBailleurData> }) =>
      landlordsService.update(id, data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: QUERY_KEYS.all });
      queryClient.invalidateQueries({ queryKey: QUERY_KEYS.details() });
      queryClient.invalidateQueries({ queryKey: ['dashboardStats'] });
    },
  });
}

export function useDeleteLandlord() {
  const queryClient = useQueryClient();
  
  return useMutation({
    mutationFn: landlordsService.remove,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: QUERY_KEYS.all });
      queryClient.invalidateQueries({ queryKey: ['dashboardStats'] });
    },
  });
}