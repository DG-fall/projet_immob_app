import { httpClient } from './httpClient';
import type { ApiResponse, Bailleur, BailleurFilters, CreateBailleurData, PaginatedResponse } from '@/types';

export const landlordsService = {
  list: (params: BailleurFilters = {}) => {
    const query = new URLSearchParams();
    if (params.page) query.set('page', String(params.page));
    if (params.limit) query.set('limit', String(params.limit));
    if (params.search) query.set('search', params.search);
    if (params.sortBy) query.set('sortBy', params.sortBy);
    if (params.sortOrder) query.set('sortOrder', params.sortOrder);
    if (params.statut) query.set('statut', params.statut);
    if (params.typePersonne) query.set('typePersonne', params.typePersonne);
    if (params.tauxGeranceMin) query.set('tauxGeranceMin', String(params.tauxGeranceMin));
    if (params.tauxGeranceMax) query.set('tauxGeranceMax', String(params.tauxGeranceMax));

    const qs = query.toString();
    return httpClient.get<PaginatedResponse<Bailleur>>(`/bailleurs/${qs ? `?${qs}` : ''}`);
  },

  getById: (id: number) => {
    return httpClient.get<ApiResponse<Bailleur>>(`/bailleurs/${id}/`);
  },

  create: (data: CreateBailleurData) => httpClient.post<ApiResponse<Bailleur>>('/bailleurs/', data),

  update: (id: number, data: Partial<CreateBailleurData>) => httpClient.put<ApiResponse<Bailleur>>(`/bailleurs/${id}/`, data),

  remove: (id: number) => httpClient.delete<ApiResponse<null>>(`/bailleurs/${id}/`),
};