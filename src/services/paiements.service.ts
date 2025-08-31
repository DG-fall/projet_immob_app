import { httpClient } from './httpClient';
import type { Paiement } from '@/types';

function adaptPaiement(p: any): Paiement {
  return {
    id: p.id,
    agenceId: p.agenceId ?? p.agence_id,
    contratId: p.contratId ?? p.contrat_id,
    montant: p.montant,
    modePaiement: p.modePaiement ?? p.mode_paiement,
    datePaiement: p.datePaiement ?? p.date_paiement,
    moisConcerne: p.moisConcerne ?? p.mois_concerne,
    statut: p.statut,
    anneeConcerne: p.anneeConcerne ?? p.annee_concerne,
    reference: p.reference ?? p.reference_transaction,
    notes: p.notes,
    dateCreation: p.dateCreation ?? p.date_creation ?? p.created_at ?? p.createdAt,
    contrat: p.contrat,
    periodeDebut: p.periodeDebut ?? p.periode_debut,
    periodeFin: p.periodeFin ?? p.periode_fin,
  } as any;
}

export const paiementsService = {
  list: (params): Promise<{ data: Paiement[] }> => {
    const query = params ? '?' + new URLSearchParams(params as any).toString() : '';
    return httpClient.get<any>(`/paiements/${query}`).then((res: any) => {
      if (Array.isArray(res)) {
        return { data: res.map(adaptPaiement) };
      }
      if (res && Array.isArray(res.data)) {
        return { ...res, data: res.data.map(adaptPaiement) };
      }
      return { data: [] as Paiement[] };
    });
  },
  getById: (id: number): Promise<Paiement> => {
    return httpClient.get<any>(`/paiements/${id}`).then((res: any) => {
      if (res && res.data) return adaptPaiement(res.data);
      return adaptPaiement(res);
    });
  },
  create: (data): Promise<Paiement> => {
    // Assume caller already sends snake_case keys as backend expects (see page logic)
    return httpClient.post<any>('/paiements', data).then((res: any) => {
      if (res && res.data) return adaptPaiement(res.data);
      return adaptPaiement(res);
    });
  },
  update: (id, data): Promise<Paiement> => {
    // Accept camelCase from callers and translate to snake_case for backend
    const payload: any = { ...data };
    if ('datePaiement' in payload) { payload.date_paiement = payload.datePaiement; delete payload.datePaiement; }
    if ('periodeDebut' in payload) { payload.periode_debut = payload.periodeDebut; delete payload.periodeDebut; }
    if ('periodeFin' in payload) { payload.periode_fin = payload.periodeFin; delete payload.periodeFin; }
    if ('modePaiement' in payload) { payload.mode_paiement = payload.modePaiement; delete payload.modePaiement; }
    if ('reference' in payload) { payload.reference_transaction = payload.reference; delete payload.reference; }

    return httpClient.put<any>(`/paiements/${id}`, payload).then((res: any) => {
      if (res && res.data) return adaptPaiement(res.data);
      return adaptPaiement(res);
    });
  },
  remove: (id) => httpClient.delete(`/paiements/${id}`),
};