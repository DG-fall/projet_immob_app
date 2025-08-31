import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { paiementsService } from '@/services/paiements.service';
import type { Paiement, CreatePaiementData } from '@/types';

const QUERY_KEYS = {
  all: ['paiements'] as const,
  lists: () => [...QUERY_KEYS.all, 'list'] as const,
  list: (params: object) => [...QUERY_KEYS.lists(), params] as const,
  details: () => [...QUERY_KEYS.all, 'detail'] as const,
  detail: (id: number) => [...QUERY_KEYS.details(), id] as const,
};

export const usePaiements = (params = {}) => {
  return useQuery<{ data: Paiement[] }, Error>({
    queryKey: QUERY_KEYS.list(params),
    queryFn: () => paiementsService.list(params),
    staleTime: 30 * 1000, // 30 seconds
    refetchOnWindowFocus: true,
    refetchOnMount: true,
  });
};

export const useCreatePaiement = () => {
  const queryClient = useQueryClient();
  return useMutation<Paiement, Error, CreatePaiementData>({
    mutationFn: (data) => paiementsService.create(data) as Promise<Paiement>,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: QUERY_KEYS.lists() });
      queryClient.invalidateQueries({ queryKey: QUERY_KEYS.details() });
      queryClient.invalidateQueries({ queryKey: QUERY_KEYS.all });
      queryClient.invalidateQueries({ queryKey: ['dashboardStats'] });
    },
  });
};

export const useUpdatePaiement = () => {
  const queryClient = useQueryClient();
  return useMutation<Paiement, Error, { id: number; data: Partial<Paiement> }>({
    mutationFn: ({ id, data }) => paiementsService.update(id, data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: QUERY_KEYS.lists() });
      queryClient.invalidateQueries({ queryKey: QUERY_KEYS.details() });
      queryClient.invalidateQueries({ queryKey: QUERY_KEYS.all });
      queryClient.invalidateQueries({ queryKey: ['dashboardStats'] });
    },
  });
};

export const useDeletePaiement = () => {
  const queryClient = useQueryClient();
  return useMutation<unknown, Error, number>({
    mutationFn: (id) => paiementsService.remove(id),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: QUERY_KEYS.lists() });
      queryClient.invalidateQueries({ queryKey: QUERY_KEYS.details() });
      queryClient.invalidateQueries({ queryKey: QUERY_KEYS.all });
      queryClient.invalidateQueries({ queryKey: ['dashboardStats'] });
    },
  });
};