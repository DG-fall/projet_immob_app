import { httpClient } from './httpClient';
import type { ApiResponse, Bien, BienFilters, PaginatedResponse } from '@/types';

export const biensService = {
  list: (params: BienFilters = {}) => {
    const query = new URLSearchParams();
    if (params.page) query.set('page', String(params.page));
    if (params.limit) query.set('limit', String(params.limit));
    if (params.search) query.set('search', params.search);
    if (params.sortBy) query.set('sortBy', params.sortBy);
    if (params.sortOrder) query.set('sortOrder', params.sortOrder);
    if (params.statut) query.set('statut', params.statut);

    const qs = query.toString();
    return httpClient.get<PaginatedResponse<Bien>>(`/biens/${qs ? `?${qs}` : ''}`);
  },

  getById: (id: number) => {
    return httpClient.get<ApiResponse<Bien>>(`/biens/${id}/`);
  },

  create: (data: any) => httpClient.post<ApiResponse<Bien>>('/biens/', data),

  update: (id: number, data: any) => httpClient.put<ApiResponse<Bien>>(`/biens/${id}/`, data),

  remove: (id: number) => httpClient.delete<ApiResponse<null>>(`/biens/${id}/`),
};