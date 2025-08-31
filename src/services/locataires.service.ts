import { httpClient } from './httpClient';
import type { ApiResponse, Locataire, LocataireFilters, CreateLocataireData, PaginatedResponse } from '@/types';

export const locatairesService = {
  list: (params: LocataireFilters = {}) => {
    const query = new URLSearchParams();
    if (params.page) query.set('page', String(params.page));
    if (params.limit) query.set('limit', String(params.limit));
    if (params.search) query.set('search', params.search);
    if (params.sortBy) query.set('sortBy', params.sortBy);
    if (params.sortOrder) query.set('sortOrder', params.sortOrder);
    if (params.statut) query.set('statut', params.statut);

    const qs = query.toString();
    return httpClient.get<PaginatedResponse<Locataire>>(`/locataires/${qs ? `?${qs}` : ''}`);
  },

  getById: (id: number) => {
    return httpClient.get<ApiResponse<Locataire>>(`/locataires/${id}/`);
  },

  create: (data: CreateLocataireData) => httpClient.post<ApiResponse<Locataire>>('/locataires/', data),

  update: (id: number, data: Partial<CreateLocataireData>) => httpClient.put<ApiResponse<Locataire>>(`/locataires/${id}/`, data),

  remove: (id: number) => httpClient.delete<ApiResponse<null>>(`/locataires/${id}/`),
};