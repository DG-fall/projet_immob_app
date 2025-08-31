import { httpClient } from './httpClient';
import type { ApiResponse, Depense, DepenseFilters, CreateDepenseData, PaginatedResponse } from '@/types';

function adaptDepense(d: any): Depense {
  return {
    id: d.id,
    agenceId: d.agenceId ?? d.agence_id,
    bienId: d.bienId ?? d.bien_id,
    typeDepense: d.typeDepense ?? d.type_depense,
    montant: d.montant,
    dateDepense: d.dateDepense ?? d.date_depense,
    description: d.description,
    fournisseur: d.fournisseur,
    facture: d.facture ?? d.numero_facture,
    dateCreation: d.dateCreation ?? d.date_creation ?? d.created_at ?? d.createdAt,
    // attach relations if backend provides them
    bien: d.bien ?? d.property ?? d.propriete,
    // optional fields not in type but used by UI
    statut: d.statut ?? d.status,
    factureUrl: d.factureUrl ?? d.justificatif_url,
  } as any;
}

export const depensesService = {
  list: (params: DepenseFilters = {}) => {
    const query = new URLSearchParams();
    if (params.page) query.set('page', String(params.page));
    if (params.limit) query.set('limit', String(params.limit));
    if (params.search) query.set('search', params.search);
    if (params.sortBy) query.set('sortBy', params.sortBy);
    if (params.sortOrder) query.set('sortOrder', params.sortOrder);

    const qs = query.toString();
    return httpClient.get<any>(`/depenses/${qs ? `?${qs}` : ''}`).then((res) => {
      // Backend returns a raw array []; adapt it to the PaginatedResponse shape expected by the frontend
      if (Array.isArray(res)) {
        const data = res.map(adaptDepense);
        const wrapped: PaginatedResponse<Depense> = {
          success: true as unknown as boolean, // not used by UI, but satisfies typing
          data,
          total: data.length,
          page: 1,
          limit: data.length || (params.limit ?? 10),
          totalPages: 1,
        } as any;
        return wrapped;
      }
      // If backend later returns an object, adapt its inner array
      if (res && Array.isArray(res.data)) {
        return {
          ...res,
          data: res.data.map(adaptDepense),
        };
      }
      return res;
    });
  },

  getById: (id: number) => {
    return httpClient.get<ApiResponse<Depense>>(`/depenses/${id}`).then((res: any) => {
      if (res && res.data) {
        return { ...res, data: adaptDepense(res.data) };
      }
      return adaptDepense(res);
    });
  },

  create: (data: CreateDepenseData) => httpClient.post<ApiResponse<Depense>>('/depenses', data),

  update: (id: number, data: Partial<CreateDepenseData>) => {
    // Backend expects snake_case keys for updates; adapt payload
    const payload: any = { ...data };
    if ('bienId' in payload) { payload.bien_id = payload.bienId; delete payload.bienId; }
    if ('typeDepense' in payload) { payload.type_depense = payload.typeDepense; delete payload.typeDepense; }
    if ('dateDepense' in payload) { payload.date_depense = payload.dateDepense; delete payload.dateDepense; }
    if ('factureUrl' in payload) { payload.justificatif_url = payload.factureUrl; delete payload.factureUrl; }
    // description, fournisseur, montant are identical
    return httpClient.put<ApiResponse<Depense>>(`/depenses/${id}`, payload);
  },

  remove: (id: number) => httpClient.delete<ApiResponse<null>>(`/depenses/${id}`),
};