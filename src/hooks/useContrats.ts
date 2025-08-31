import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { contratsService } from '@/services/contrats.service';
import type { ContratFilters } from '@/types';

const QUERY_KEYS = {
  all: ['contrats'] as const,
  lists: () => [...QUERY_KEYS.all, 'list'] as const,
  list: (filters: ContratFilters) => [...QUERY_KEYS.lists(), filters] as const,
  details: () => [...QUERY_KEYS.all, 'detail'] as const,
  detail: (id: number) => [...QUERY_KEYS.details(), id] as const,
};

export function useContrats(filters: ContratFilters = {}) {
  return useQuery({
    queryKey: QUERY_KEYS.list(filters),
    queryFn: () => contratsService.list(filters),
    staleTime: 5 * 60 * 1000, // 5 minutes
  });
}

export function useContrat(id: number) {
  return useQuery({
    queryKey: QUERY_KEYS.detail(id),
    queryFn: () => contratsService.getById(id),
    enabled: !!id,
    staleTime: 5 * 60 * 1000, // 5 minutes
  });
}

export function useCreateContrat() {
  const queryClient = useQueryClient();
  
  return useMutation({
    mutationFn: contratsService.create,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: QUERY_KEYS.lists() });
      queryClient.invalidateQueries({ queryKey: QUERY_KEYS.all });
      queryClient.invalidateQueries({ queryKey: ['dashboardStats'] });
    },
  });
}

export function useUpdateContrat() {
  const queryClient = useQueryClient();
  
  return useMutation({
    mutationFn: ({ id, data }: { id: number; data: any }) => contratsService.update(id, data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: QUERY_KEYS.lists() });
      queryClient.invalidateQueries({ queryKey: QUERY_KEYS.all });
      queryClient.invalidateQueries({ queryKey: ['dashboardStats'] });
    },
  });
}

export function useDeleteContrat() {
  const queryClient = useQueryClient();
  
  return useMutation({
    mutationFn: contratsService.remove,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: QUERY_KEYS.lists() });
      queryClient.invalidateQueries({ queryKey: QUERY_KEYS.all });
      queryClient.invalidateQueries({ queryKey: ['dashboardStats'] });
    },
  });
}