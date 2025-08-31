import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { agenciesService } from '@/services/agencies.service';
import type { AgenceFilters, CreateAgenceData } from '@/types';

const QUERY_KEYS = {
  all: ['agencies'] as const,
  lists: () => [...QUERY_KEYS.all, 'list'] as const,
  list: (filters: AgenceFilters) => [...QUERY_KEYS.lists(), filters] as const,
  details: () => [...QUERY_KEYS.all, 'detail'] as const,
  detail: (id: number) => [...QUERY_KEYS.details(), id] as const,
};

export function useAgencies(filters: AgenceFilters = {}) {
  return useQuery({
    queryKey: QUERY_KEYS.list(filters),
    queryFn: () => agenciesService.list(filters),
    staleTime: 5 * 60 * 1000, // 5 minutes
  });
}

export function useAgency(id: number) {
  return useQuery({
    queryKey: QUERY_KEYS.detail(id),
    queryFn: () => agenciesService.getById(id),
    enabled: !!id,
    staleTime: 5 * 60 * 1000, // 5 minutes
  });
}

export function useCreateAgency() {
  const queryClient = useQueryClient();
  
  return useMutation({
    mutationFn: (data: CreateAgenceData) => agenciesService.create(data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: QUERY_KEYS.lists() });
    },
  });
}

export function useUpdateAgency() {
  const queryClient = useQueryClient();
  
  return useMutation({
    mutationFn: ({ id, data }: { id: number; data: Partial<CreateAgenceData> }) => 
      agenciesService.update(id, data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: QUERY_KEYS.lists() });
      queryClient.invalidateQueries({ queryKey: QUERY_KEYS.details() });
    },
  });
}

export function useDeleteAgency() {
  const queryClient = useQueryClient();
  
  return useMutation({
    mutationFn: (id: number) => agenciesService.remove(id),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: QUERY_KEYS.lists() });
    },
  });
}