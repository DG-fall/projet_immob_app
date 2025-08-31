import { httpClient } from './httpClient';
import type { Reversement } from '@/types';

// Backend fields are snake_case; UI expects camelCase. Normalize here.
function adaptReversement(r: any): Reversement {
  return {
    id: r.id,
    agenceId: r.agenceId ?? r.agence_id,
    bailleurId: r.bailleurId ?? r.bailleur_id,
    // The backend does not persist mois/annee; compute from periode_debut if present
    moisConcerne: r.moisConcerne ?? r.mois_concerne ?? (r.periode_debut ? new Date(r.periode_debut).toLocaleString('fr', { month: 'long' }) : ''),
    montantLoyers: r.montantLoyers ?? r.montant_loyers ?? 0,
    montantCharges: r.montantCharges ?? r.montant_charges ?? 0,
    montantDepenses: r.montantDepenses ?? r.montant_depenses ?? 0,
    montantGerance: r.montantGerance ?? r.montant_frais_gerance ?? 0,
    montantNet: r.montantNet ?? r.montant_net ?? 0,
    dateVersement: r.dateVersement ?? r.date_reversement ?? r.date_versement,
    statut: r.statut,
    notes: r.notes,
    dateCreation: r.dateCreation ?? r.date_creation ?? r.created_at ?? r.createdAt,
    // Relations if provided by backend
    bailleur: r.bailleur,
    detailsPaiements: r.detailsPaiements ?? r.details_paiements,
    detailsDepenses: r.detailsDepenses ?? r.details_depenses,
  } as Reversement;
}

export const reversementsService = {
  list: (params?: Record<string, string | number | boolean>): Promise<{ data: Reversement[] }> => {
    const searchParams: Record<string, string> | undefined = params
      ? Object.fromEntries(Object.entries(params).map(([k, v]) => [k, String(v)]))
      : undefined;
    const query = searchParams ? '?' + new URLSearchParams(searchParams).toString() : '';
    return httpClient.get<any>(`/reversements/${query}`).then((res: any) => {
      if (Array.isArray(res)) {
        return { data: res.map(adaptReversement) };
      }
      if (res && Array.isArray(res.data)) {
        return { ...res, data: res.data.map(adaptReversement) };
      }
      return { data: [] as Reversement[] };
    });
  },

  getById: (id: number): Promise<Reversement> => {
    return httpClient.get<any>(`/reversements/${id}`).then((res: any) => {
      if (res && res.data) return adaptReversement(res.data);
      return adaptReversement(res);
    });
  },

  // For create/update, callers send snake_case payloads already (see page).
  create: (data: any): Promise<Reversement> => {
    return httpClient.post<any>('/reversements', data).then((res: any) => {
      if (res && res.data) return adaptReversement(res.data);
      return adaptReversement(res);
    });
  },

  update: (id: number, data: any): Promise<Reversement> => {
    // Accept camelCase as well and convert to backend snake_case
    const payload: any = { ...data };
    if ('bailleurId' in payload) { payload.bailleur_id = payload.bailleurId; delete payload.bailleurId; }
    if ('periodeDebut' in payload) { payload.periode_debut = payload.periodeDebut; delete payload.periodeDebut; }
    if ('periodeFin' in payload) { payload.periode_fin = payload.periodeFin; delete payload.periodeFin; }
    if ('montantLoyers' in payload) { payload.montant_loyers = payload.montantLoyers; delete payload.montantLoyers; }
    if ('montantFraisGerance' in payload) { payload.montant_frais_gerance = payload.montantFraisGerance; delete payload.montantFraisGerance; }
    if ('montantDepenses' in payload) { payload.montant_depenses = payload.montantDepenses; delete payload.montantDepenses; }
    if ('montantNet' in payload) { payload.montant_net = payload.montantNet; delete payload.montantNet; }
    if ('dateVersement' in payload) { payload.date_reversement = payload.dateVersement; delete payload.dateVersement; }
    if ('modeReversement' in payload) { payload.mode_reversement = payload.modeReversement; delete payload.modeReversement; }
    if ('reference' in payload) { payload.reference_virement = payload.reference; delete payload.reference; }

    return httpClient.put<any>(`/reversements/${id}`, payload).then((res: any) => {
      if (res && res.data) return adaptReversement(res.data);
      return adaptReversement(res);
    });
  },

  remove: (id: number): Promise<void> => httpClient.delete<void>(`/reversements/${id}`),
};