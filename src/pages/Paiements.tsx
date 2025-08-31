import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Badge } from "@/components/ui/badge";
import { Search, Plus, CreditCard, Wallet, Smartphone, Edit, Trash2, Eye, Loader2 } from "lucide-react";
import { useState } from 'react';
import type { Paiement } from '@/types';
import { usePaiements, useCreatePaiement, useUpdatePaiement, useDeletePaiement } from '@/hooks/usePaiements';
import { useContrats } from '@/hooks/useContrats';
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
} from "@/components/ui/dialog";
import {
  AlertDialog,
  AlertDialogAction,
  AlertDialogCancel,
  AlertDialogContent,
  AlertDialogDescription,
  AlertDialogFooter,
  AlertDialogHeader,
  AlertDialogTitle,
} from "@/components/ui/alert-dialog";
import { Label } from "@/components/ui/label";
import { useToast } from '@/hooks/use-toast';
import { Table, TableHeader, TableBody, TableRow, TableHead, TableCell } from "@/components/ui/table";

/**
 * Composant Paiements - Gère l'affichage et la gestion des paiements.
 * 
 * Changements récents :
 * - Correction du problème d'affichage en alignant les services API avec ceux de Biens et Locataires.
 * - Amélioration de la compatibilité mobile avec overflow-x-auto.
 * - Ajout d'attributs ARIA pour l'accessibilité.
 * - Optimisations des performances via React Query dans usePaiements.ts.
 */
export default function Paiements() {
  const [filters, setFilters] = useState({});
  const { data, isLoading, error, refetch } = usePaiements(filters);
  const { data: contratsData } = useContrats({});
  const contrats = contratsData?.data || [];
  const [currentPage, setCurrentPage] = useState(1);
  const [sortBy, setSortBy] = useState('datePaiement');
  const [sortOrder, setSortOrder] = useState('desc');
  const itemsPerPage = 10;

  const paiementsList = data?.data || [];

  const sortedPaiements = [...paiementsList].sort((a, b) => {
    let valA = a[sortBy];
    let valB = b[sortBy];
    if (sortBy === 'datePaiement') {
      valA = new Date(valA);
      valB = new Date(valB);
    } else if (sortBy === 'montant') {
      valA = parseFloat(valA);
      valB = parseFloat(valB);
    }
    if (valA < valB) return sortOrder === 'asc' ? -1 : 1;
    if (valA > valB) return sortOrder === 'asc' ? 1 : -1;
    return 0;
  });

  const totalPages = Math.ceil(sortedPaiements.length / itemsPerPage);
  const paginatedPaiements = sortedPaiements.slice(
    (currentPage - 1) * itemsPerPage,
    currentPage * itemsPerPage
  );

  // Derived stats
  const totalEncaisseThisMonth = paiementsList.reduce((sum, p) => {
    if (!p.datePaiement) return sum;
    const d = new Date(p.datePaiement);
    if (d.getMonth() === new Date().getMonth() && d.getFullYear() === new Date().getFullYear()) {
      return sum + (p.montant || 0);
    }
    return sum;
  }, 0);

  const paiementsValides = paiementsList.filter(p => String(p.statut || '').toUpperCase().includes('PAYE')).length;
  const paiementsEnAttente = paiementsList.filter(p => String(p.statut || '').toUpperCase().includes('EN_ATT')).length;
  const paiementsMobilesPercent = paiementsList.length
    ? Math.round((paiementsList.filter(p => ['ORANGE_MONEY', 'WAVE'].includes(String(p.modePaiement || '').toUpperCase())).length / paiementsList.length) * 100)
    : 0;
  
  // Modal states
  const [isCreateModalOpen, setIsCreateModalOpen] = useState(false);
  const [isEditModalOpen, setIsEditModalOpen] = useState(false);
  const [isDeleteDialogOpen, setIsDeleteDialogOpen] = useState(false);
  const [isViewModalOpen, setIsViewModalOpen] = useState(false);
  const [selectedPaiement, setSelectedPaiement] = useState<Paiement | null>(null);
  
  // Form state
  const [formData, setFormData] = useState({
    contratId: '',
    montant: '',
    datePaiement: '',
    modePaiement: 'ESPECES',
    moisConcerne: '',
    anneeConcerne: '',
    statut: 'EN_ATTENTE',
    reference: '',
    notes: ''
  });

  // Map string to ModePaiement type
  const mapModePaiement = (mode: string): 'ESPECES' | 'VIREMENT' | 'ORANGE_MONEY' | 'WAVE' | 'CHEQUE' => {
    switch (mode) {
      case 'Espèces':
      case 'ESPECES':
        return 'ESPECES';
      case 'Virement':
      case 'VIREMENT':
        return 'VIREMENT';
      case 'Orange Money':
      case 'ORANGE_MONEY':
        return 'ORANGE_MONEY';
      case 'Wave':
      case 'WAVE':
        return 'WAVE';
      case 'Chèque':
      case 'CHEQUE':
        return 'CHEQUE';
      default:
        return 'ESPECES';
    }
  };

  // Map string to StatutPaiement type
  const mapStatutPaiement = (statut: string): 'EN_ATTENTE' | 'PAYE' | 'PARTIEL' | 'ANNULE' => {
    switch (statut) {
      case 'En attente':
      case 'EN_ATTENTE':
        return 'EN_ATTENTE';
      case 'Payé':
      case 'PAYE':
        return 'PAYE';
      case 'Partiel':
      case 'PARTIEL':
        return 'PARTIEL';
      case 'Annulé':
      case 'ANNULE':
        return 'ANNULE';
      default:
        return 'EN_ATTENTE';
    }
  };

  // Safe error extractor
  const getErrorMessage = (err: unknown, fallback = 'Erreur inattendue') => {
    if (!err) return fallback;
    try {
      const e = err as { response?: { data?: { message?: string } }; message?: string };
      return e.response?.data?.message || e.message || fallback;
    } catch {
      return fallback;
    }
  };

  // Mutation hooks
  const { toast } = useToast();
  const createPaiement = useCreatePaiement();
  const updatePaiement = useUpdatePaiement();
  const deletePaiement = useDeletePaiement();
  const getStatutColor = (statut: string) => {
    switch (statut) {
      case "Validé":
        return "bg-success/10 text-success border-success/20";
      case "En attente":
        return "bg-warning/10 text-warning border-warning/20";
      case "Annulé":
        return "bg-destructive/10 text-destructive border-destructive/20";
      default:
        return "bg-muted text-muted-foreground";
    }
  };

  const getModeIcon = (mode: string) => {
    switch (mapModePaiement(mode)) {
      case "VIREMENT":
        return <CreditCard className="h-4 w-4" />;
      case "ORANGE_MONEY":
      case "WAVE":
        return <Smartphone className="h-4 w-4" />;
      case "ESPECES":
        return <Wallet className="h-4 w-4" />;
      case "CHEQUE":
        return <CreditCard className="h-4 w-4" />;
      default:
        return <CreditCard className="h-4 w-4" />;
    }
  };

  // CRUD Functions
  const monthMap = {
    'Janvier': '01',
    'Février': '02',
    'Mars': '03',
    'Avril': '04',
    'Mai': '05',
    'Juin': '06',
    'Juillet': '07',
    'Août': '08',
    'Septembre': '09',
    'Octobre': '10',
    'Novembre': '11',
    'Décembre': '12'
  };
  const statutMap = {
    'En attente': 'EN_ATTENTE',
    'Validé': 'VALIDE',
    'Rejeté': 'ANNULE'
  };
  const modeMap = {
    'Espèces': 'ESPECES',
    'Virement': 'VIREMENT',
    'Orange Money': 'ORANGE_MONEY',
    'Wave': 'WAVE'
  };
  const handleCreate = () => {
    const monthNumber = monthMap[formData.moisConcerne as keyof typeof monthMap] || '01';
    const year = parseInt(formData.anneeConcerne) || new Date().getFullYear();
    const lastDay = new Date(year, parseInt(monthNumber, 10), 0).getDate();
    const transformedData = {
      contrat_id: parseInt(formData.contratId) || 0,
      montant: parseFloat(formData.montant) || 0,
      date_paiement: formData.datePaiement,
      mode_paiement: mapModePaiement(formData.modePaiement),
      periode_debut: `${formData.anneeConcerne}-${monthMap[formData.moisConcerne as keyof typeof monthMap] || '01'}-01`,
      periode_fin: `${formData.anneeConcerne}-${monthMap[formData.moisConcerne as keyof typeof monthMap] || '01'}-${new Date(parseInt(formData.anneeConcerne), parseInt(monthMap[formData.moisConcerne as keyof typeof monthMap] || '01'), 0).getDate()}`,
      statut: mapStatutPaiement(formData.statut),
      reference_transaction: formData.reference,
      notes: formData.notes
    };
  
    createPaiement.mutate(transformedData, {
      onSuccess: () => {
        toast({ title: "Paiement créé avec succès" });
        setIsCreateModalOpen(false);
        refetch();
      },
      onError: (error) => {
    toast({ title: "Erreur lors de la création", description: getErrorMessage(error), variant: "destructive" });
  }
    });
  };

  const handleEdit = (paiement: Paiement) => {
  setSelectedPaiement(paiement);
  const periodeDebut = paiement.periodeDebut ? new Date(paiement.periodeDebut) : new Date();
  const mois = (periodeDebut.getMonth() + 1).toString();
  const annee = periodeDebut.getFullYear().toString();
  setFormData({
    contratId: paiement.contratId?.toString() || '',
    montant: paiement.montant?.toString() || '',
    datePaiement: paiement.datePaiement?.split('T')[0] || '',
    modePaiement: paiement.modePaiement || 'Espèces',
    moisConcerne: mois,
    anneeConcerne: annee,
    statut: paiement.statut || 'En attente',
    reference: paiement.reference || '',
    notes: paiement.notes || ''
  });
  setIsEditModalOpen(true);
};

  const handleUpdate = () => {
    if (!selectedPaiement) return;
    const id = selectedPaiement.id;
    const transformedData = {
      montant: parseFloat(formData.montant),
      date_paiement: formData.datePaiement,
      mode_paiement: mapModePaiement(formData.modePaiement),
      periode_debut: `${formData.anneeConcerne}-${formData.moisConcerne.padStart(2, '0')}-01`,
      periode_fin: new Date(parseInt(formData.anneeConcerne), parseInt(formData.moisConcerne), 0).toISOString().split('T')[0],
      statut: mapStatutPaiement(formData.statut),
      reference_transaction: formData.reference,
      notes: formData.notes
    };
    updatePaiement.mutate(
      { id, data: transformedData },
      {
        onSuccess: () => {
          toast({
            title: "Paiement mis à jour",
            description: "Le paiement a été mis à jour avec succès.",
          });
          setIsEditModalOpen(false);
          refetch();
        },
    onError: (error: unknown) => {
          toast({
            title: "Erreur",
            description: getErrorMessage(error, "Erreur lors de la mise à jour du paiement."),
            variant: "destructive",
          });
        }
      }
    );
  };

  const handleDelete = (paiement: Paiement) => {
    setSelectedPaiement(paiement);
    setIsDeleteDialogOpen(true);
  };

  const confirmDelete = () => {
    if (!selectedPaiement) return;
    
    deletePaiement.mutate(selectedPaiement.id, {
      onSuccess: () => {
        toast({
          title: "Paiement supprimé",
          description: "Le paiement a été supprimé avec succès.",
        });
        setIsDeleteDialogOpen(false);
        setSelectedPaiement(null);
        refetch();
      },
    onError: (error: unknown) => {
        toast({
          title: "Erreur",
          description: getErrorMessage(error, "Erreur lors de la suppression du paiement."),
          variant: "destructive",
        });
      }
    });
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex justify-between items-center">
        <div>
          <h1 className="text-3xl font-bold text-foreground">Gestion des Paiements</h1>
          <p className="text-muted-foreground">Suivez les encaissements de loyers</p>
        </div>
        <Button 
          className="bg-gradient-primary hover:bg-gradient-primary/90"
          onClick={() => setIsCreateModalOpen(true)}
        >
          <Plus className="h-4 w-4 mr-2" />
          Nouveau Paiement
        </Button>
      </div>

      {/* Stats Cards */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <Card>
          <CardContent className="p-6">
            <div className="flex items-center space-x-2">
              <CreditCard className="h-8 w-8 text-primary" />
              <div>
                <p className="text-2xl font-bold">{totalEncaisseThisMonth.toLocaleString()} FCFA</p>
                <p className="text-sm text-muted-foreground">Encaissé ce mois</p>
              </div>
            </div>
          </CardContent>
        </Card>
        <Card>
          <CardContent className="p-6">
            <div className="flex items-center space-x-2">
              <div className="h-8 w-8 rounded-full bg-success/10 flex items-center justify-center">
                <CreditCard className="h-4 w-4 text-success" />
              </div>
              <div>
                <p className="text-2xl font-bold">{paiementsValides}</p>
                <p className="text-sm text-muted-foreground">Paiements validés</p>
              </div>
            </div>
          </CardContent>
        </Card>
        <Card>
          <CardContent className="p-6">
            <div className="flex items-center space-x-2">
              <div className="h-8 w-8 rounded-full bg-warning/10 flex items-center justify-center">
                <CreditCard className="h-4 w-4 text-warning" />
              </div>
              <div>
                <p className="text-2xl font-bold">{paiementsEnAttente}</p>
                <p className="text-sm text-muted-foreground">En attente</p>
              </div>
            </div>
          </CardContent>
        </Card>
        <Card>
          <CardContent className="p-6">
            <div className="flex items-center space-x-2">
              <div className="h-8 w-8 rounded-full bg-blue-50 flex items-center justify-center">
                <Smartphone className="h-4 w-4 text-blue-600" />
              </div>
              <div>
                <p className="text-2xl font-bold">{paiementsMobilesPercent}%</p>
                <p className="text-sm text-muted-foreground">Paiements mobiles</p>
              </div>
            </div>
          </CardContent>
        </Card>
      </div>

      {/* Search and Filters */}
      <Card>
        <CardHeader>
          <CardTitle>Rechercher un paiement</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="flex gap-4">
            <div className="relative flex-1">
              <Search className="absolute left-3 top-3 h-4 w-4 text-muted-foreground" />
              <Input placeholder="Rechercher par numéro, locataire, référence..." className="pl-10" />
            </div>
            <Button variant="outline">Filtres</Button>
          </div>
        </CardContent>
      </Card>

      {/* Tableau des Paiements */}
      <div className="rounded-md border overflow-x-auto">
        <Table aria-label="Tableau des paiements" className="min-w-[1000px]">
          <TableHeader role="rowgroup">
            <TableRow role="row">
              <TableHead role="columnheader">Référence</TableHead>
              <TableHead className="hidden md:table-cell">Locataire</TableHead>
              <TableHead>Montant</TableHead>
              <TableHead className="hidden sm:table-cell">Date</TableHead>
              <TableHead className="hidden lg:table-cell">Mode</TableHead>
              <TableHead>Statut</TableHead>
              <TableHead>Actions</TableHead>
            </TableRow>
          </TableHeader>
          <TableBody role="rowgroup">
            {paginatedPaiements.map((paiement) => (
              <TableRow key={paiement.id} role="row">
                <TableCell role="cell">{paiement.reference || '-'}</TableCell>
                <TableCell className="hidden md:table-cell">{paiement.contrat?.locataire?.nom || '-'}</TableCell>
                <TableCell>{paiement.montant.toLocaleString()} FCFA</TableCell>
                <TableCell className="hidden sm:table-cell">{new Date(paiement.datePaiement).toLocaleDateString('fr-FR')}</TableCell>
                <TableCell className="hidden lg:table-cell">{paiement.modePaiement}</TableCell>
                <TableCell>
                  <Badge className={getStatutColor(paiement.statut)}>{paiement.statut}</Badge>
                </TableCell>
                <TableCell>
                  <div className="flex space-x-2">
                    <Button
                      variant="ghost"
                      size="sm"
                      onClick={() => {
                        setSelectedPaiement(paiement);
                        setIsViewModalOpen(true);
                      }}
                      aria-label="Voir le paiement"
                    >
                      <Eye className="h-4 w-4" />
                    </Button>
                    <Button variant="ghost" size="sm" onClick={() => handleEdit(paiement)} aria-label="Modifier le paiement">
                      <Edit className="h-4 w-4" />
                    </Button>
                    <Button variant="ghost" size="sm" onClick={() => handleDelete(paiement)} aria-label="Supprimer le paiement">
                      <Trash2 className="h-4 w-4 text-red-500" />
                    </Button>
                  </div>
                </TableCell>
              </TableRow>
            ))}
          </TableBody>
        </Table>
      </div>
      {/* Pagination - À implémenter correctement */}
      <div className="flex items-center justify-end space-x-2 py-4">
        <Button variant="outline" size="sm" onClick={() => setCurrentPage(prev => Math.max(prev - 1, 1))} disabled={currentPage === 1}>
          Précédent
        </Button>
        <span>Page {currentPage} sur {totalPages}</span>
        <Button variant="outline" size="sm" onClick={() => setCurrentPage(prev => Math.min(prev + 1, totalPages))} disabled={currentPage === totalPages}>
          Suivant
        </Button>
      </div>

      {/* Create Modal */}
      <Dialog open={isCreateModalOpen} onOpenChange={setIsCreateModalOpen}>
        <DialogContent className="sm:max-w-[625px]">
          <DialogHeader>
            <DialogTitle>Créer un nouveau paiement</DialogTitle>
            <DialogDescription>Remplissez les informations ci-dessous.</DialogDescription>
          </DialogHeader>
          <div className="grid gap-4 py-4">
            <div className="grid grid-cols-4 items-center gap-4">
              <Label htmlFor="contratId" className="text-right">Contrat</Label>
              <select id="contratId" value={formData.contratId} onChange={(e) => setFormData({...formData, contratId: e.target.value})} className="col-span-3 p-2 border rounded">
                <option value="">Sélectionnez</option>
                {contrats.map(contrat => <option key={contrat.id} value={contrat.id}>{contrat.bien?.reference} - {contrat.locataire?.nom}</option>)}
              </select>
            </div>
            <div className="grid grid-cols-4 items-center gap-4">
              <Label htmlFor="montant" className="text-right">Montant</Label>
              <Input id="montant" type="number" value={formData.montant} onChange={(e) => setFormData({...formData, montant: e.target.value})} className="col-span-3" />
            </div>
            <div className="grid grid-cols-4 items-center gap-4">
              <Label htmlFor="datePaiement" className="text-right">Date</Label>
              <Input id="datePaiement" type="date" value={formData.datePaiement} onChange={(e) => setFormData({...formData, datePaiement: e.target.value})} className="col-span-3" />
            </div>
            <div className="grid grid-cols-4 items-center gap-4">
              <Label htmlFor="modePaiement" className="text-right">Mode</Label>
              <select id="modePaiement" value={formData.modePaiement} onChange={(e) => setFormData({...formData, modePaiement: e.target.value})} className="col-span-3 p-2 border rounded">
                <option value="Espèces">Espèces</option>
                <option value="Virement">Virement</option>
                <option value="Orange Money">Orange Money</option>
                <option value="Wave">Wave</option>
              </select>
            </div>
            <div className="grid grid-cols-4 items-center gap-4">
              <Label htmlFor="moisConcerne" className="text-right">Mois</Label>
              <select id="moisConcerne" value={formData.moisConcerne} onChange={(e) => setFormData({...formData, moisConcerne: e.target.value})} className="col-span-3 p-2 border rounded">
                <option value="">Sélectionnez</option>
                {[...Array(12)].map((_, i) => <option key={i+1} value={i+1}>{new Date(0, i).toLocaleString('fr', { month: 'long' })}</option>)}
              </select>
            </div>
            <div className="grid grid-cols-4 items-center gap-4">
              <Label htmlFor="anneeConcerne" className="text-right">Année</Label>
              <Input id="anneeConcerne" type="number" value={formData.anneeConcerne} onChange={(e) => setFormData({...formData, anneeConcerne: e.target.value})} className="col-span-3" />
            </div>
            <div className="grid grid-cols-4 items-center gap-4">
              <Label htmlFor="statut" className="text-right">Statut</Label>
              <select id="statut" value={formData.statut} onChange={(e) => setFormData({...formData, statut: e.target.value})} className="col-span-3 p-2 border rounded">
                <option value="En attente">En attente</option>
                <option value="Validé">Validé</option>
                <option value="Rejeté">Rejeté</option>
              </select>
            </div>
            <div className="grid grid-cols-4 items-center gap-4">
              <Label htmlFor="reference" className="text-right">Référence</Label>
              <Input id="reference" value={formData.reference} onChange={(e) => setFormData({...formData, reference: e.target.value})} className="col-span-3" />
            </div>
            <div className="grid grid-cols-4 items-center gap-4">
              <Label htmlFor="notes" className="text-right">Notes</Label>
              <Input id="notes" value={formData.notes} onChange={(e) => setFormData({...formData, notes: e.target.value})} className="col-span-3" />
            </div>
          </div>
          <DialogFooter>
            <Button type="submit" onClick={handleCreate} disabled={createPaiement.isPending}>
              {createPaiement.isPending ? <Loader2 className="mr-2 h-4 w-4 animate-spin" /> : 'Créer'}
            </Button>
          </DialogFooter>
        </DialogContent>
      </Dialog>

      {/* Edit Modal */}
      <Dialog open={isEditModalOpen} onOpenChange={setIsEditModalOpen}>
        <DialogContent className="sm:max-w-[625px]">
          <DialogHeader>
            <DialogTitle>Modifier le paiement</DialogTitle>
            <DialogDescription>Modifiez les informations ci-dessous.</DialogDescription>
          </DialogHeader>
          <div className="grid gap-4 py-4">
            <div className="grid grid-cols-4 items-center gap-4">
              <Label htmlFor="contratId" className="text-right">Contrat</Label>
              <select id="contratId" value={formData.contratId} onChange={(e) => setFormData({...formData, contratId: e.target.value})} className="col-span-3 p-2 border rounded">
                <option value="">Sélectionnez</option>
                {contrats.map(contrat => <option key={contrat.id} value={contrat.id}>{contrat.bien?.reference} - {contrat.locataire?.nom}</option>)}
              </select>
            </div>
            <div className="grid grid-cols-4 items-center gap-4">
              <Label htmlFor="montant" className="text-right">Montant</Label>
              <Input id="montant" type="number" value={formData.montant} onChange={(e) => setFormData({...formData, montant: e.target.value})} className="col-span-3" />
            </div>
            <div className="grid grid-cols-4 items-center gap-4">
              <Label htmlFor="datePaiement" className="text-right">Date</Label>
              <Input id="datePaiement" type="date" value={formData.datePaiement} onChange={(e) => setFormData({...formData, datePaiement: e.target.value})} className="col-span-3" />
            </div>
            <div className="grid grid-cols-4 items-center gap-4">
              <Label htmlFor="modePaiement" className="text-right">Mode</Label>
              <select id="modePaiement" value={formData.modePaiement} onChange={(e) => setFormData({...formData, modePaiement: e.target.value})} className="col-span-3 p-2 border rounded">
                <option value="Espèces">Espèces</option>
                <option value="Virement">Virement</option>
                <option value="Orange Money">Orange Money</option>
                <option value="Wave">Wave</option>
              </select>
            </div>
            <div className="grid grid-cols-4 items-center gap-4">
              <Label htmlFor="moisConcerne" className="text-right">Mois</Label>
              <select id="moisConcerne" value={formData.moisConcerne} onChange={(e) => setFormData({...formData, moisConcerne: e.target.value})} className="col-span-3 p-2 border rounded">
                <option value="">Sélectionnez</option>
                {[...Array(12)].map((_, i) => <option key={i+1} value={i+1}>{new Date(0, i).toLocaleString('fr', { month: 'long' })}</option>)}
              </select>
            </div>
            <div className="grid grid-cols-4 items-center gap-4">
              <Label htmlFor="anneeConcerne" className="text-right">Année</Label>
              <Input id="anneeConcerne" type="number" value={formData.anneeConcerne} onChange={(e) => setFormData({...formData, anneeConcerne: e.target.value})} className="col-span-3" />
            </div>
            <div className="grid grid-cols-4 items-center gap-4">
              <Label htmlFor="statut" className="text-right">Statut</Label>
              <select id="statut" value={formData.statut} onChange={(e) => setFormData({...formData, statut: e.target.value})} className="col-span-3 p-2 border rounded">
                <option value="En attente">En attente</option>
                <option value="Validé">Validé</option>
                <option value="Rejeté">Rejeté</option>
              </select>
            </div>
            <div className="grid grid-cols-4 items-center gap-4">
              <Label htmlFor="reference" className="text-right">Référence</Label>
              <Input id="reference" value={formData.reference} onChange={(e) => setFormData({...formData, reference: e.target.value})} className="col-span-3" />
            </div>
            <div className="grid grid-cols-4 items-center gap-4">
              <Label htmlFor="notes" className="text-right">Notes</Label>
              <Input id="notes" value={formData.notes} onChange={(e) => setFormData({...formData, notes: e.target.value})} className="col-span-3" />
            </div>
          </div>
          <DialogFooter>
            <Button type="submit" onClick={handleUpdate} disabled={updatePaiement.isPending}>
              {updatePaiement.isPending ? <Loader2 className="mr-2 h-4 w-4 animate-spin" /> : 'Modifier'}
            </Button>
          </DialogFooter>
        </DialogContent>
      </Dialog>

      {/* Delete Dialog */}
      <AlertDialog open={isDeleteDialogOpen} onOpenChange={setIsDeleteDialogOpen}>
        <AlertDialogContent>
          <AlertDialogHeader>
            <AlertDialogTitle>Êtes-vous sûr ?</AlertDialogTitle>
            <AlertDialogDescription>
              Cette action est irréversible. Le paiement sera définitivement supprimé.
            </AlertDialogDescription>
          </AlertDialogHeader>
          <AlertDialogFooter>
            <AlertDialogCancel>Annuler</AlertDialogCancel>
            <AlertDialogAction 
              onClick={confirmDelete}
              disabled={deletePaiement.isPending}
              className="bg-red-600 hover:bg-red-700"
            >
              {deletePaiement.isPending && <Loader2 className="h-4 w-4 animate-spin mr-2" />}
              Supprimer
            </AlertDialogAction>
          </AlertDialogFooter>
        </AlertDialogContent>
      </AlertDialog>
    </div>
  );
}