import { httpClient } from './httpClient';

export interface DashboardStats {
  statistiques_generales: {
    nb_biens: number;
    nb_biens_loues: number;
    nb_biens_disponibles: number;
    nb_bailleurs: number;
    nb_locataires: number;
    nb_contrats_actifs: number;
    taux_occupation: number;
  };
  finances: {
    revenus_mois: number;
    depenses_mois: number;
    reversements_mois: number;
    benefice_mois: number;
  };
  alertes: {
    nb_paiements_retard: number;
  };
}

export const dashboardService = {
  getStats: async (): Promise<DashboardStats> => {
    return httpClient.get('/reporting/dashboard');
  },
};