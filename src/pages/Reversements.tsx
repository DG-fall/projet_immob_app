import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Badge } from "@/components/ui/badge";
import { Search, Plus, ArrowUpRight, Calendar, TrendingUp, Edit, Trash2, Loader2 } from "lucide-react";
import { useState, useEffect } from 'react';
import { useReversements, useCreateReversement, useUpdateReversement, useDeleteReversement } from '@/hooks/useReversements';
import { useLandlords } from '@/hooks/useLandlords';
import { Dialog, DialogContent, DialogHeader, DialogTitle, DialogDescription, DialogFooter } from "@/components/ui/dialog";
import { AlertDialog, AlertDialogContent, AlertDialogHeader, AlertDialogTitle, AlertDialogDescription, AlertDialogFooter, AlertDialogCancel, AlertDialogAction } from "@/components/ui/alert-dialog";
import { Label } from "@/components/ui/label";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { useToast } from '@/hooks/use-toast';
import type { Reversement, CreateReversementData } from '@/types';

interface ExtendedReversement extends Reversement {
  anneeConcerne?: number;
  numero?: string;
}

export default function Reversements() {
  const [filters, setFilters] = useState({});
  const { data, isLoading, error } = useReversements(filters);
  const { data: landlordsData } = useLandlords({ limit: 1000 });
  const landlords = landlordsData?.data || [];
  const reversementsList: ExtendedReversement[] = (data && typeof data === 'object' && 'data' in data ? (data as { data: ExtendedReversement[] }).data : []);
  // Derived stats
  const totalReversementsThisMonth = reversementsList.reduce((sum, r) => {
    if (!r.dateVersement) return sum;
    const d = new Date(r.dateVersement);
    if (d.getMonth() === new Date().getMonth() && d.getFullYear() === new Date().getFullYear()) {
      return sum + (r.montantNet || 0);
    }
    return sum;
  }, 0);

  const reversementsEffectues = reversementsList.filter(r => {
    const s = String(r.statut || '').toUpperCase();
    return s.includes('VERSE') || s.includes('EFFECT') || s.includes('VALID');
  }).length;

  const enAttenteReversements = reversementsList.filter(r => {
    const s = String(r.statut || '').toUpperCase();
    return s.includes('CALC') || s.includes('EN ATT');
  }).length;

  const fraisGeranceTotal = reversementsList.reduce((sum, r) => sum + (r.montantGerance || 0), 0);
  
  // Modal states
  const [isCreateModalOpen, setIsCreateModalOpen] = useState(false);
  const [isEditModalOpen, setIsEditModalOpen] = useState(false);
  const [isDeleteDialogOpen, setIsDeleteDialogOpen] = useState(false);
  const [selectedReversement, setSelectedReversement] = useState<ExtendedReversement | null>(null);
  
  // Form state
  const [formData, setFormData] = useState({
    bailleurId: '',
    moisConcerne: '',
    anneeConcerne: '',
    montantLoyers: '',
    montantGerance: '',
    montantDepenses: '',
    montantNet: '',
    dateVersement: '',
    statut: 'CALCULE',
    modePaiement: 'VIREMENT',
    reference: '',
    notes: ''
  });

  // Mutation hooks
  const { toast } = useToast();
  const createReversement = useCreateReversement();
  const updateReversement = useUpdateReversement();
  const deleteReversement = useDeleteReversement();

useEffect(() => {
  const loyers = parseFloat(formData.montantLoyers) || 0;
  const gerance = parseFloat(formData.montantGerance) || 0;
  const depenses = parseFloat(formData.montantDepenses) || 0;
  const net = loyers - gerance - depenses;
  setFormData(prev => ({ ...prev, montantNet: net.toString() }));
}, [formData.montantLoyers, formData.montantGerance, formData.montantDepenses]);
/** Normalize numbers typed with comma or spaces into a float */
const toNum = (v: string) => {
  if (v == null) return 0;
  const cleaned = String(v).replace(',', '.').replace(/\s/g, '');
  const n = parseFloat(cleaned);
  return isNaN(n) ? 0 : n;
};

const getStatutColor = (statut: string) => {
    switch (statut) {
      case "Effectué":
        return "bg-success/10 text-success border-success/20";
      case "Calculé":
        return "bg-blue-50 text-blue-700 border-blue-200";
      case "En cours":
        return "bg-warning/10 text-warning border-warning/20";
      case "Annulé":
        return "bg-destructive/10 text-destructive border-destructive/20";
      default:
        return "bg-muted text-muted-foreground";
    }
  };

  const handleCreate = () => {
    setFormData({
      bailleurId: '',
      moisConcerne: '',
      anneeConcerne: new Date().getFullYear().toString(),
      montantLoyers: '',
      montantGerance: '',
      montantDepenses: '',
      montantNet: '',
      dateVersement: '',
      statut: 'CALCULE',
      modePaiement: 'VIREMENT',
      reference: '',
      notes: ''
    });
    setIsCreateModalOpen(true);
  };

  const handleEdit = (reversement: ExtendedReversement) => {
    setSelectedReversement(reversement);
    setFormData({
      bailleurId: reversement.bailleurId?.toString() || '',
      moisConcerne: reversement.moisConcerne || '',
      anneeConcerne: reversement.anneeConcerne?.toString() || '',
      montantLoyers: reversement.montantLoyers?.toString() || '',
      montantGerance: reversement.montantGerance?.toString() || '',
      montantDepenses: reversement.montantDepenses?.toString() || '',
      montantNet: reversement.montantNet?.toString() || '',
      dateVersement: reversement.dateVersement || '',
      statut: reversement.statut || 'CALCULE',
      modePaiement: 'VIREMENT',
      reference: '',
      notes: ''
    });
    setIsEditModalOpen(true);
  };

  const handleUpdate = () => {
    // Validations côté client pour éviter les 400 du backend
    if (!formData.bailleurId) {
      toast({ title: "Bailleur requis", description: "Veuillez sélectionner un bailleur.", variant: "destructive" });
      return;
    }
    if (!formData.moisConcerne) {
      toast({ title: "Mois requis", description: "Veuillez sélectionner le mois concerné.", variant: "destructive" });
      return;
    }
    if (!formData.anneeConcerne) {
      toast({ title: "Année requise", description: "Veuillez renseigner l'année concernée.", variant: "destructive" });
      return;
    }

    const monthMap: Record<string, number> = {
      'Janvier': 1, 'Février': 2, 'Mars': 3, 'Avril': 4, 'Mai': 5, 'Juin': 6,
      'Juillet': 7, 'Août': 8, 'Septembre': 9, 'Octobre': 10, 'Novembre': 11, 'Décembre': 12
    };
    const monthNumber = monthMap[formData.moisConcerne] || parseInt(formData.moisConcerne);
    if (isNaN(monthNumber) || monthNumber < 1 || monthNumber > 12) {
      toast({ title: "Mois invalide", description: "Veuillez entrer un mois valide.", variant: "destructive" });
      return;
    }

    const year = parseInt(formData.anneeConcerne) || new Date().getFullYear();

    const transformedData = {
      bailleur_id: parseInt(formData.bailleurId, 10) || 0,
      periode_debut: `${year}-${String(monthNumber).padStart(2, '0')}-01`,
      periode_fin: new Date(year, monthNumber, 0).toISOString().split('T')[0],
      montant_loyers: toNum(formData.montantLoyers),
      montant_frais_gerance: toNum(formData.montantGerance),
      montant_depenses: toNum(formData.montantDepenses),
      montant_net: toNum(formData.montantNet),
      // Champs attendus par le backend (voir backend/app/api/reversements.py:132)
      date_reversement: formData.dateVersement || undefined,
      mode_reversement: formData.modePaiement || 'VIREMENT',
      reference_virement: formData.reference || undefined,
      // Statut optionnel (backend par défaut 'ENREGISTRE')
      statut: formData.statut as 'CALCULE' | 'VERSE' | 'ANNULE'
    };

    if (isEditModalOpen && selectedReversement) {
      updateReversement.mutate(
        { id: selectedReversement.id, data: transformedData as Partial<Reversement> },
        {
          onSuccess: () => {
            toast({ title: "Reversement modifié avec succès" });
            setIsEditModalOpen(false);
            setSelectedReversement(null);
          },
          onError: () => {
            toast({ title: "Erreur lors de la modification", variant: "destructive" });
          }
        }
      );
    } else {
      createReversement.mutate(transformedData as CreateReversementData, {
        onSuccess: () => {
          toast({ title: "Reversement créé avec succès" });
          setIsCreateModalOpen(false);
        },
        onError: () => {
          toast({ title: "Erreur lors de la création", description: "Vérifiez les champs requis (bailleur, période, montants).", variant: "destructive" });
        }
      });
    }
  };

  const handleDelete = (reversement: ExtendedReversement) => {
    setSelectedReversement(reversement);
    setIsDeleteDialogOpen(true);
  };

  const confirmDelete = () => {
    if (selectedReversement) {
      deleteReversement.mutate(selectedReversement.id, {
        onSuccess: () => {
          toast({ title: "Reversement supprimé avec succès" });
          setIsDeleteDialogOpen(false);
          setSelectedReversement(null);
        },
        onError: () => {
          toast({ title: "Erreur lors de la suppression", variant: "destructive" });
        }
      });
    }
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex justify-between items-center">
        <div>
          <h1 className="text-3xl font-bold text-foreground">Gestion des Reversements</h1>
          <p className="text-muted-foreground">Gérez les versements aux bailleurs</p>
        </div>
        <Button onClick={handleCreate} className="bg-gradient-primary hover:bg-gradient-primary/90">
          <Plus className="h-4 w-4 mr-2" />
          Nouveau Reversement
        </Button>
      </div>

      {/* Stats Cards */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <Card>
          <CardContent className="p-6">
            <div className="flex items-center space-x-2">
              <ArrowUpRight className="h-8 w-8 text-primary" />
              <div>
                <p className="text-2xl font-bold">{totalReversementsThisMonth.toLocaleString()} FCFA</p>
                <p className="text-sm text-muted-foreground">Reversé ce mois</p>
              </div>
            </div>
          </CardContent>
        </Card>
        <Card>
          <CardContent className="p-6">
            <div className="flex items-center space-x-2">
              <div className="h-8 w-8 rounded-full bg-success/10 flex items-center justify-center">
                <ArrowUpRight className="h-4 w-4 text-success" />
              </div>
              <div>
                <p className="text-2xl font-bold">{reversementsEffectues}</p>
                <p className="text-sm text-muted-foreground">Reversements effectués</p>
              </div>
            </div>
          </CardContent>
        </Card>
        <Card>
          <CardContent className="p-6">
            <div className="flex items-center space-x-2">
              <div className="h-8 w-8 rounded-full bg-blue-50 flex items-center justify-center">
                <Calendar className="h-4 w-4 text-blue-600" />
              </div>
              <div>
                <p className="text-2xl font-bold">{enAttenteReversements}</p>
                <p className="text-sm text-muted-foreground">En attente</p>
              </div>
            </div>
          </CardContent>
        </Card>
        <Card>
          <CardContent className="p-6">
            <div className="flex items-center space-x-2">
              <TrendingUp className="h-8 w-8 text-primary" />
              <div>
                <p className="text-2xl font-bold">{fraisGeranceTotal.toLocaleString()} FCFA</p>
                <p className="text-sm text-muted-foreground">Frais de gérance</p>
              </div>
            </div>
          </CardContent>
        </Card>
      </div>

      {/* Search and Filters */}
      <Card>
        <CardHeader>
          <CardTitle>Rechercher un reversement</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="flex gap-4">
            <div className="relative flex-1">
              <Search className="absolute left-3 top-3 h-4 w-4 text-muted-foreground" />
              <Input placeholder="Rechercher par numéro, bailleur, période..." className="pl-10" />
            </div>
            <Button variant="outline">Filtres</Button>
          </div>
        </CardContent>
      </Card>

      {/* Reversements Table */}
      <Card>
        <CardHeader>
          <CardTitle>Historique des Reversements</CardTitle>
          <CardDescription>Suivez tous les versements aux bailleurs</CardDescription>
        </CardHeader>
        <CardContent>
          <div className="overflow-x-auto">
            <table className="w-full min-w-[1100px]">
              <thead>
                <tr className="border-b">
                  <th className="text-left p-4">Numéro</th>
                  <th className="text-left p-4">Bailleur</th>
                  <th className="text-left p-4 hidden sm:table-cell">Période</th>
                  <th className="text-left p-4">Loyers</th>
                  <th className="text-left p-4 hidden lg:table-cell">Gérance</th>
                  <th className="text-left p-4 hidden lg:table-cell">Dépenses</th>
                  <th className="text-left p-4 hidden xl:table-cell">Prêt</th>
                  <th className="text-left p-4">Net à verser</th>
                  <th className="text-left p-4 hidden md:table-cell">Date versement</th>
                  <th className="text-left p-4">Statut</th>
                  <th className="text-left p-4">Actions</th>
                </tr>
              </thead>
              <tbody>
                {reversementsList.map((reversement) => (
                  <tr key={reversement.id} className="border-b hover:bg-muted/50">
                    <td className="p-4 font-medium">{reversement.numero || `#${reversement.id}`}</td>
                    <td className="p-4">{reversement.bailleur?.nom || `Bailleur #${reversement.bailleurId}`}</td>
                    <td className="hidden sm:table-cell p-4">{reversement.moisConcerne} {reversement.anneeConcerne || new Date().getFullYear()}</td>
                    <td className="p-4 text-success font-medium whitespace-nowrap">+{reversement.montantLoyers.toLocaleString()}</td>
                    <td className="hidden lg:table-cell p-4 text-destructive whitespace-nowrap">-{reversement.montantGerance.toLocaleString()}</td>
                    <td className="hidden lg:table-cell p-4 text-destructive whitespace-nowrap">-{reversement.montantDepenses.toLocaleString()}</td>
                    <td className="hidden xl:table-cell p-4 text-destructive whitespace-nowrap">-{reversement.montantNet.toLocaleString()}</td>
                    <td className="p-4 font-bold text-lg whitespace-nowrap">{reversement.montantNet.toLocaleString()} FCFA</td>
                    <td className="hidden md:table-cell p-4">
                      {reversement.dateVersement
                        ? new Date(reversement.dateVersement).toLocaleDateString()
                        : "-"}
                    </td>
                    <td className="p-4">
                      <Badge className={getStatutColor(reversement.statut)}>
                        {reversement.statut}
                      </Badge>
                    </td>
                    <td className="p-4">
                      <div className="flex gap-2">
                        <Button variant="outline" size="sm">Bulletin</Button>
                        {reversement.statut === "CALCULE" && (
                          <Button size="sm" className="bg-gradient-primary">Effectuer</Button>
                        )}
                        <Button
                          variant="ghost"
                          size="sm"
                          onClick={() => handleEdit(reversement)}
                          className="hover:bg-primary/10"
                          aria-label="Modifier le reversement"
                        >
                          <Edit className="w-4 h-4" />
                        </Button>
                        <Button
                          variant="ghost"
                          size="sm"
                          onClick={() => handleDelete(reversement)}
                          className="hover:bg-destructive/10 text-destructive"
                          aria-label="Supprimer le reversement"
                        >
                          <Trash2 className="w-4 h-4" />
                        </Button>
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </CardContent>
  </Card>

      {/* Create/Edit Modal */}
      <Dialog open={isCreateModalOpen || isEditModalOpen} onOpenChange={(isCreateModalOpen ? setIsCreateModalOpen : setIsEditModalOpen)}> 
        <DialogContent className="max-w-4xl max-h-[90vh] overflow-y-auto">
          <DialogHeader>
            <DialogTitle>
              {isCreateModalOpen ? "Créer un reversement" : "Modifier le reversement"}
            </DialogTitle>
            <DialogDescription>
              {isCreateModalOpen ? "Ajouter un nouveau reversement" : "Modifier les informations du reversement"}
            </DialogDescription>
          </DialogHeader>
          
          <div className="grid gap-6 py-6">
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              <div>
                <Label htmlFor="bailleur">Bailleur</Label>
                <Select value={formData.bailleurId} onValueChange={(value) => setFormData({ ...formData, bailleurId: value })}>
                  <SelectTrigger aria-label="Sélectionner un bailleur">
                    <SelectValue placeholder="Sélectionnez un bailleur" />
                  </SelectTrigger>
                  <SelectContent>
                    {landlords.map((bailleur) => (
                      <SelectItem key={bailleur.id} value={bailleur.id.toString()}>
                        {bailleur.nom} {bailleur.prenom} ({bailleur.email})
                      </SelectItem>
                    ))}
                  </SelectContent>
                </Select>
              </div>
              <div>
                <Label htmlFor="mois">Mois</Label>
                <Select value={formData.moisConcerne} onValueChange={(value) => setFormData({ ...formData, moisConcerne: value })}>
                  <SelectTrigger aria-label="Sélectionner un mois">
                    <SelectValue placeholder="Sélectionnez un mois" />
                  </SelectTrigger>
                  <SelectContent>
                    <SelectItem value="Janvier">Janvier</SelectItem>
                    <SelectItem value="Février">Février</SelectItem>
                    <SelectItem value="Mars">Mars</SelectItem>
                    <SelectItem value="Avril">Avril</SelectItem>
                    <SelectItem value="Mai">Mai</SelectItem>
                    <SelectItem value="Juin">Juin</SelectItem>
                    <SelectItem value="Juillet">Juillet</SelectItem>
                    <SelectItem value="Août">Août</SelectItem>
                    <SelectItem value="Septembre">Septembre</SelectItem>
                    <SelectItem value="Octobre">Octobre</SelectItem>
                    <SelectItem value="Novembre">Novembre</SelectItem>
                    <SelectItem value="Décembre">Décembre</SelectItem>
                  </SelectContent>
                </Select>
              </div>
            </div>
            
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              <div>
                <Label htmlFor="annee">Année</Label>
                <Input
                  id="annee"
                  type="number"
                  value={formData.anneeConcerne}
                  onChange={(e) => setFormData({ ...formData, anneeConcerne: e.target.value })}
                  placeholder="2024"
                />
              </div>
              <div>
                <Label htmlFor="dateVersement">Date de versement</Label>
                <Input
                  id="dateVersement"
                  type="date"
                  value={formData.dateVersement}
                  onChange={(e) => setFormData({ ...formData, dateVersement: e.target.value })}
                />
              </div>
              <div>
                <Label htmlFor="modePaiement">Mode de versement</Label>
                <select
                  id="modePaiement"
                  value={formData.modePaiement}
                  onChange={(e) => setFormData({ ...formData, modePaiement: e.target.value })}
                  className="w-full p-2 border rounded-md"
                >
                  <option value="VIREMENT">Virement</option>
                  <option value="CHEQUE">Chèque</option>
                  <option value="ESPECES">Espèces</option>
                </select>
              </div>
            </div>
            
            <div>
              <Label htmlFor="reference">Référence de versement</Label>
              <Input
                id="reference"
                value={formData.reference}
                onChange={(e) => setFormData({ ...formData, reference: e.target.value })}
                placeholder="Référence du virement ou chèque"
              />
            </div>
            
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              <div>
                <Label htmlFor="montantLoyers">Montant loyers (€)</Label>
                <Input
                  id="montantLoyers"
                  type="number"
                  step="0.01"
                  value={formData.montantLoyers}
                  onChange={(e) => setFormData({ ...formData, montantLoyers: e.target.value })}
                  placeholder="0.00"
                />
              </div>
              <div>
                <Label htmlFor="montantGerance">Montant gestion (€)</Label>
                <Input
                  id="montantGerance"
                  type="number"
                  step="0.01"
                  value={formData.montantGerance}
                  onChange={(e) => setFormData({ ...formData, montantGerance: e.target.value })}
                  placeholder="0.00"
                />
              </div>
            </div>
            
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              <div>
                <Label htmlFor="montantDepenses">Montant dépenses (€)</Label>
                <Input
                  id="montantDepenses"
                  type="number"
                  step="0.01"
                  value={formData.montantDepenses}
                  onChange={(e) => setFormData({ ...formData, montantDepenses: e.target.value })}
                  placeholder="0.00"
                />
              </div>
              <div>
                <Label htmlFor="montantNet">Montant net (€)</Label>
                <Input
                  id="montantNet"
                  type="number"
                  step="0.01"
                  value={formData.montantNet}
                  onChange={(e) => setFormData({ ...formData, montantNet: e.target.value })}
                  placeholder="0.00"
                />
              </div>
            </div>
            
            <div>
              <Label>Statut</Label>
              <select
                value={formData.statut}
              onChange={(e) => setFormData({ ...formData, statut: e.target.value as 'CALCULE' | 'VERSE' | 'ANNULE' })}
              className="w-full p-2 border rounded-md"
            >
                <option value="CALCULE">Calculé</option>
                <option value="VERSE">Versé</option>
                <option value="ANNULE">Annulé</option>
              </select>
            </div>
            
            <div>
              <Label>Notes</Label>
              <textarea
                value={formData.notes}
                onChange={(e) => setFormData({ ...formData, notes: e.target.value })}
                placeholder="Notes additionnelles"
                className="w-full p-2 border rounded-md"
                rows={3}
              />
            </div>
          </div>
          
          <DialogFooter>
            <Button variant="outline" onClick={() => {
              if (isCreateModalOpen) {
                setIsCreateModalOpen(false);
              } else {
                setIsEditModalOpen(false);
              }
            }}>
              Annuler
            </Button>
            <Button 
              onClick={handleUpdate}
              disabled={createReversement.isPending || updateReversement.isPending}
            >
              {createReversement.isPending || updateReversement.isPending ? (
                <Loader2 className="w-4 h-4 mr-2 animate-spin" />
              ) : null}
              {isCreateModalOpen ? "Créer" : "Modifier"}
            </Button>
          </DialogFooter>
        </DialogContent>
      </Dialog>

      {/* Delete Confirmation Dialog */}
      <AlertDialog open={isDeleteDialogOpen} onOpenChange={setIsDeleteDialogOpen}>
        <AlertDialogContent>
          <AlertDialogHeader>
            <AlertDialogTitle>Confirmer la suppression</AlertDialogTitle>
            <AlertDialogDescription>
              Êtes-vous sûr de vouloir supprimer ce reversement ? Cette action est irréversible.
            </AlertDialogDescription>
          </AlertDialogHeader>
          <AlertDialogFooter>
            <AlertDialogCancel onClick={() => setSelectedReversement(null)}>
              Annuler
            </AlertDialogCancel>
            <AlertDialogAction
              onClick={confirmDelete}
              className="bg-destructive text-destructive-foreground hover:bg-destructive/90"
              disabled={deleteReversement.isPending}
            >
              {deleteReversement.isPending ? (
                <Loader2 className="w-4 h-4 mr-2 animate-spin" />
              ) : null}
              Supprimer
            </AlertDialogAction>
          </AlertDialogFooter>
        </AlertDialogContent>
      </AlertDialog>
    </div>
  );
}