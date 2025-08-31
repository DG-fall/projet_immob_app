// Types génériques
export type Status = 'ACTIF' | 'INACTIF' | 'SUSPENDU';
export type TypePersonne = 'PHYSIQUE' | 'MORALE';
export type TypeBien = 'MAISON' | 'APPARTEMENT' | 'LOCAL_COMMERCIAL' | 'TERRAIN' | 'STUDIO' | 'BUREAU' | 'DUPLEX' | 'IMMEUBLE' | 'VILLA';
export type StatutBien = 'DISPONIBLE' | 'OCCUPE' | 'TRAVAUX' | 'INDISPONIBLE';
export type StatutContrat = 'ACTIF' | 'EXPIRE' | 'RESILIE' | 'SUSPENDU';
export type StatutPaiement = 'EN_ATTENTE' | 'PAYE' | 'PARTIEL' | 'ANNULE';
export type TypeDepense = 'REPARATION' | 'ENTRETIEN' | 'TAXE' | 'ASSURANCE' | 'AUTRE';
export type ModePaiement = 'ESPECES' | 'VIREMENT' | 'ORANGE_MONEY' | 'WAVE' | 'CHEQUE';

// Entité Agence
export interface Agence {
  id: number;
  nom: string;
  adresse?: string;
  telephone?: string;
  email?: string;
  tauxGeranceDefaut: number;
  dateCreation: string;
  statut: Status;
  logoUrl?: string;
  siret?: string;
  codePostal?: string;
  ville?: string;
  pays: string;
}

export interface CreateAgenceData {
  nom: string;
  adresse?: string;
  telephone?: string;
  email?: string;
  tauxGeranceDefaut?: number;
  logoUrl?: string;
  siret?: string;
  codePostal?: string;
  ville?: string;
  pays?: string;
}

// Entité Bailleur
export interface Bailleur {
  id: number;
  agenceId: number;
  nom: string;
  prenom?: string;
  telephone?: string;
  email?: string;
  adresse?: string;
  dateNaissance?: string;
  profession?: string;
  tauxGerance: number;
  iban?: string;
  banque?: string;
  dateCreation: string;
  statut: Status;
  notes?: string;
  typePersonne: TypePersonne;
  // Propriétés calculées
  nbBiens?: number;
  revenusMensuels?: number;
}

export interface CreateBailleurData {
  nom: string;
  prenom?: string;
  telephone?: string;
  email?: string;
  adresse?: string;
  dateNaissance?: string;
  profession?: string;
  tauxGerance: number;
  iban?: string;
  banque?: string;
  notes?: string;
  typePersonne?: TypePersonne;
}

// Entité Bien
export interface Bien {
  id: number;
  agenceId: number;
  bailleur_id: number;
  reference: string;
  type_bien: TypeBien;
  adresse: string;
  quartier?: string;
  ville?: string;
  surface?: number;
  nb_pieces?: number;
  nb_chambres?: number;
  nb_salles_bain?: number;
  equipements?: string;
  loyer_base: number;
  charges?: number;
  caution?: number;
  statut: StatutBien;
  dateCreation: string;
  description?: string;
  photosUrls?: string[];
  coordonneesGps?: { lat: number; lng: number };
  // Relations
  bailleur?: Bailleur;
  locataireActuel?: Locataire;
}

export interface CreateBienData {
  bailleur_id: number;
  reference: string;
  type_bien: TypeBien;
  adresse: string;
  quartier?: string;
  ville?: string;
  surface?: number;
  nb_pieces?: number;
  nb_chambres?: number;
  nb_salles_bain?: number;
  equipements?: string;
  loyer_base: number;
  charges?: number;
  caution?: number;
  description?: string;
  photosUrls?: string[];
  coordonneesGps?: { lat: number; lng: number };
}

// Entité Locataire
export interface Locataire {
  id: number;
  agenceId: number;
  nom: string;
  prenom: string;
  telephone?: string;
  email?: string;
  adresse?: string;
  dateNaissance?: string;
  profession?: string;
  salaire?: number;
  pieceIdentite?: string;
  numeroIdentite?: string;
  dateCreation: string;
  statut: Status;
  notes?: string;
  // Relations
  contrats?: Contrat[];
  paiements?: Paiement[];
}

export interface CreateLocataireData {
  nom: string;
  prenom: string;
  telephone?: string;
  email?: string;
  adresse?: string;
  dateNaissance?: string;
  profession?: string;
  salaire?: number;
  pieceIdentite?: string;
  numeroIdentite?: string;
  notes?: string;
}

// Entité Contrat
export interface Contrat {
  id: number;
  agence_id: number;
  bien_id: number;
  locataire_id: number;
  date_debut: string;
  date_fin: string;
  loyer_mensuel: number;
  charges: number;
  caution: number;
  statut: StatutContrat;
  date_creation: string;
  clauses_particulieres?: string;
  // Relations
  bien?: Bien;
  locataire?: Locataire;
  paiements?: Paiement[];
}

export interface CreateContratData {
  bien_id: number;
  locataire_id: number;
  date_debut: string;
  date_fin: string;
  loyer_mensuel: number;
  charges?: number;
  caution?: number;
  clauses_particulieres?: string;
}

// Entité Paiement
export interface Paiement {
  id: number;
  agenceId: number;
  contratId: number;
  montant: number;
  modePaiement: ModePaiement;
  datePaiement: string;
  moisConcerne: string;
  statut: StatutPaiement;
  anneeConcerne?: number;
  reference?: string;
  notes?: string;
  dateCreation: string;
  periodeDebut?: string;
  periodeFin?: string;
  // Relations
  contrat?: Contrat;
}

export interface CreatePaiementData {
  contrat_id: number;
  montant: number;
  mode_paiement: ModePaiement;
  date_paiement: string;
  periode_debut: string;
  periode_fin: string;
  statut?: StatutPaiement;
  reference_transaction?: string;
  notes?: string;
}

// Entité Dépense
export interface Depense {
  id: number;
  agenceId: number;
  bienId: number;
  typeDepense: TypeDepense;
  montant: number;
  dateDepense: string;
  description: string;
  fournisseur?: string;
  facture?: string;
  dateCreation: string;
  // Relations
  bien?: Bien;
}

export interface CreateDepenseData {
  bienId: number;
  typeDepense: TypeDepense;
  montant: number;
  dateDepense: string;
  description?: string;
  fournisseur?: string;
  factureUrl?: string;
  notes?: string;
}

// Entité Reversement
export interface Reversement {
  id: number;
  agenceId: number;
  bailleurId: number;
  moisConcerne: string;
  montantLoyers: number;
  montantCharges: number;
  montantDepenses: number;
  montantGerance: number;
  montantNet: number;
  dateVersement?: string;
  statut: 'CALCULE' | 'VERSE' | 'ANNULE';
  notes?: string;
  dateCreation: string;
  // Relations
  bailleur?: Bailleur;
  detailsPaiements?: Paiement[];
  detailsDepenses?: Depense[];
}

export interface CreateReversementData {
  bailleur_id: number;
  periode_debut: string;
  periode_fin: string;
  montant_loyers: number;
  montant_frais_gerance: number;
  montant_depenses: number;
  montant_net: number;
  date_versement?: string;
  mode_reversement?: string;
  reference_virement?: string;
  statut?: string;
  notes?: string;
}

// Types pour les réponses API
export interface ApiResponse<T> {
  success: boolean;
  data: T;
  message?: string;
}

export interface PaginatedResponse<T> {
  success: boolean;
  data: T[];
  total: number;
  page: number;
  limit: number;
  totalPages: number;
}

// Types pour les filtres et recherches
export interface PaginationParams {
  page?: number;
  limit?: number;
}

export interface SearchParams extends PaginationParams {
  search?: string;
  sortBy?: string;
  sortOrder?: 'asc' | 'desc';
}

export interface AgenceFilters extends SearchParams {
  statut?: Status;
  ville?: string;
}

export interface BailleurFilters extends SearchParams {
  statut?: Status;
  typePersonne?: TypePersonne;
  tauxGeranceMin?: number;
  tauxGeranceMax?: number;
}

export interface BienFilters extends SearchParams {
  bailleurId?: number;
  typeBien?: TypeBien;
  statut?: StatutBien;
  loyerMin?: number;
  loyerMax?: number;
  ville?: string;
  quartier?: string;
}

export interface LocataireFilters extends SearchParams {
  statut?: Status;
  profession?: string;
}

export interface PaiementFilters extends SearchParams {
  contratId?: number;
  locataireId?: number;
  bienId?: number;
  modePaiement?: ModePaiement;
  statut?: StatutPaiement;
  dateDebut?: string;
  dateFin?: string;
  moisConcerne?: string;
}

export interface DepenseFilters extends SearchParams {
  bienId?: number;
  bailleurId?: number;
  typeDepense?: TypeDepense;
  dateDebut?: string;
  dateFin?: string;
  montantMin?: number;
  montantMax?: number;
}

export interface ContratFilters extends SearchParams {
  bienId?: number;
  locataireId?: number;
  statut?: StatutContrat;
  dateDebut?: string;
  dateFin?: string;
}

// Types pour les statistiques
export interface StatsGenerales {
  totalAgences: number;
  totalBailleurs: number;
  totalBiens: number;
  totalLocataires: number;
  totalContrats: number;
  tauxOccupation: number;
  revenusMensuel: number;
  revenusMensuelPrecedent: number;
  nbImpayes: number;
  montantImpayes: number;
}

export interface StatsAgence {
  agenceId: number;
  nbBailleurs: number;
  nbBiens: number;
  nbLocataires: number;
  nbContrats: number;
  tauxOccupation: number;
  revenusMensuel: number;
  montantGerance: number;
  nbImpayes: number;
  montantImpayes: number;
}

export interface StatsBailleur {
  bailleurId: number;
  nbBiens: number;
  nbLocataires: number;
  revenusMensuel: number;
  montantDepenses: number;
  montantNet: number;
  tauxOccupation: number;
}