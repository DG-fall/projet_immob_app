import { httpClient } from './httpClient';
import type { ApiResponse, Contrat, ContratFilters, CreateContratData, PaginatedResponse } from '@/types';

function toSnakeCase(obj: any): any {
  if (typeof obj !== 'object' || obj === null) return obj;
  if (Array.isArray(obj)) return obj.map(toSnakeCase);
  return Object.fromEntries(
    Object.entries(obj).map(([key, value]) => [
      key.replace(/[A-Z]/g, (match) => `_${match.toLowerCase()}`),
      toSnakeCase(value)
    ])
  );
}

export const contratsService = {
  list: (params: ContratFilters = {}) => {
    const query = new URLSearchParams();
    if (params.page) query.set('page', String(params.page));
    if (params.limit) query.set('limit', String(params.limit));
    if (params.search) query.set('search', params.search);
    if (params.sortBy) query.set('sortBy', params.sortBy);
    if (params.sortOrder) query.set('sortOrder', params.sortOrder);
    if (params.statut) query.set('statut', params.statut);

    const qs = query.toString();
    return httpClient.get<PaginatedResponse<Contrat>>(`/contrats/${qs ? `?${qs}` : ''}`);
  },

  getById: (id: number) => {
    return httpClient.get<ApiResponse<Contrat>>(`/contrats/${id}/`);
  },

  create: (data: CreateContratData) => {
    console.log('Creating contrat with data:', data);
    return httpClient.post<ApiResponse<Contrat>>('/contrats/', toSnakeCase(data))
      .then(res => {
        console.log('Contrat created successfully:', res.data);
        return res;
      })
      .catch(error => {
        console.error('Error creating contrat:', error);
        console.error('Error response:', error.response?.data);
        console.error('Error status:', error.response?.status);
        throw error;
      });
  },

  update: (id: number, data: Partial<CreateContratData>) => {
    console.log('Updating contrat', id, 'with data:', data);
    return httpClient.put<ApiResponse<Contrat>>(`/contrats/${id}/`, toSnakeCase(data))
      .then(res => {
        console.log('Contrat updated successfully:', res.data);
        return res;
      })
      .catch(error => {
        console.error('Error updating contrat:', error);
        console.error('Error response:', error.response?.data);
        console.error('Error status:', error.response?.status);
        throw error;
      });
  },

  remove: (id: number) => httpClient.delete<ApiResponse<null>>(`/contrats/${id}/`),
};