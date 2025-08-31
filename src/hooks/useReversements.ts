import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { reversementsService } from '@/services/reversements.service';
import type { Reversement, CreateReversementData } from '@/types';

export const useReversements = (params: Record<string, string | number | boolean> = {}) => {
  return useQuery<{ data: Reversement[] }, Error>({
    queryKey: ['reversements', params],
    queryFn: () => reversementsService.list(params),
  });
};

export const useCreateReversement = () => {
  const queryClient = useQueryClient();
  return useMutation<Reversement, Error, CreateReversementData>({
    mutationFn: (data) => reversementsService.create(data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['reversements'] });
      queryClient.invalidateQueries({ queryKey: ['dashboardStats'] });
    },
  });
};

export const useUpdateReversement = () => {
  const queryClient = useQueryClient();
  return useMutation<Reversement, Error, { id: number; data: Partial<Reversement> }>({
    mutationFn: ({ id, data }) => reversementsService.update(id, data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['reversements'] });
      queryClient.invalidateQueries({ queryKey: ['dashboardStats'] });
    },
  });
};

export const useDeleteReversement = () => {
  const queryClient = useQueryClient();
  return useMutation<unknown, Error, number>({
    mutationFn: (id) => reversementsService.remove(id),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['reversements'] });
      queryClient.invalidateQueries({ queryKey: ['dashboardStats'] });
    },
  });
};