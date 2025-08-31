import { httpClient } from './httpClient';
import type { Agence, AgenceFilters, ApiResponse, CreateAgenceData, PaginatedResponse } from '@/types';

export const agenciesService = {
  list: (params: AgenceFilters = {}) => {
    const query = new URLSearchParams();
    if (params.page) query.set('page', String(params.page));
    if (params.limit) query.set('limit', String(params.limit));
    if (params.search) query.set('search', params.search);
    if (params.sortBy) query.set('sortBy', params.sortBy);
    if (params.sortOrder) query.set('sortOrder', params.sortOrder);
    if (params.statut) query.set('statut', params.statut);
    if (params.ville) query.set('ville', params.ville);

    const qs = query.toString();
    return httpClient.get<PaginatedResponse<Agence>>(`/agences${qs ? `?${qs}` : ''}`);
  },

  getById: (id: number) => {
    return httpClient.get<ApiResponse<Agence>>(`/agences/${id}`);
  },

  create: (data: CreateAgenceData) => httpClient.post<ApiResponse<Agence>>('/agences', data),

  update: (id: number, data: Partial<CreateAgenceData>) => httpClient.put<ApiResponse<Agence>>(`/agences/${id}`, data),

  remove: (id: number) => httpClient.delete<ApiResponse<null>>(`/agences/${id}`),
};