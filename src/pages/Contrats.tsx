import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Badge } from "@/components/ui/badge";
import { Search, Plus, FileText, Calendar, Euro, Edit, Trash2, Eye, Loader2 } from "lucide-react";
import { useState } from 'react';
import type { Contrat, ContratFilters } from '@/types';
import { useContrats, useCreateContrat, useUpdateContrat, useDeleteContrat } from '@/hooks/useContrats';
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
import { useToast } from "@/hooks/use-toast";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { useLocataires } from '@/hooks/useLocataires';
import { useBiens } from '@/hooks/useBiens';

export default function Contrats() {
  const [filters, setFilters] = useState<ContratFilters>({ page: 1, limit: 100, sortBy: 'date_creation', sortOrder: 'desc' });
  const { data, isLoading, error } = useContrats(filters);
  const contratsList = data?.data || [];
  
  const { toast } = useToast();
  const createContrat = useCreateContrat();
  const updateContrat = useUpdateContrat();
  const deleteContrat = useDeleteContrat();
  
  const { data: locatairesData } = useLocataires({});
  const locataires = locatairesData?.data || [];
  const { data: biensData } = useBiens({});
  const biens = biensData?.data || [];

  const [isCreateModalOpen, setIsCreateModalOpen] = useState(false);
  const [isEditModalOpen, setIsEditModalOpen] = useState(false);
  const [isDeleteDialogOpen, setIsDeleteDialogOpen] = useState(false);
  const [selectedContrat, setSelectedContrat] = useState<Contrat | null>(null);
  const [formData, setFormData] = useState({
    locataire_id: '',
    bien_id: '',
    date_debut: '',
    date_fin: '',
    loyer_mensuel: '',
    charges_mensuelles: '',
    caution_versee: '',
    statut: 'ACTIF',
    conditions_particulieres: ''
  });

  const getStatutColor = (statut: string) => {
    switch (statut) {
      case "ACTIF":
        return "bg-success/10 text-success border-success/20";
      case "EXPIRE":
        return "bg-destructive/10 text-destructive border-destructive/20";
      case "RESILIE":
        return "bg-muted text-muted-foreground";
      default:
        return "bg-muted text-muted-foreground";
    }
  };

  const handleCreate = () => {
    if (!formData.locataire_id || !formData.bien_id || !formData.date_debut || !formData.loyer_mensuel) {
      toast({ 
        title: "Champs manquants", 
        description: "Veuillez remplir tous les champs obligatoires", 
        variant: "destructive" 
      });
      return;
    }

    const transformedData = {
      locataire_id: parseInt(formData.locataire_id),
      bien_id: parseInt(formData.bien_id),
      date_debut: formData.date_debut,
      date_fin: formData.date_fin,
      loyer_mensuel: parseFloat(formData.loyer_mensuel),
      charges_mensuelles: parseFloat(formData.charges_mensuelles) || 0,
      caution_versee: parseFloat(formData.caution_versee) || 0,
      statut: formData.statut,
      conditions_particulieres: formData.conditions_particulieres
    };

    createContrat.mutate(transformedData, {
      onSuccess: () => {
        toast({ title: "Contrat créé avec succès" });
        setIsCreateModalOpen(false);
        setFormData({
          locataire_id: '',
          bien_id: '',
          date_debut: '',
          date_fin: '',
          loyer_mensuel: '',
          charges_mensuelles: '',
          caution_versee: '',
          statut: 'ACTIF',
          conditions_particulieres: ''
        });
      },
      onError: (error: unknown) => {
        const msg = (error as Error)?.message || String(error);
        toast({ title: "Erreur", description: msg, variant: "destructive" });
      }
    });
  };

  const handleEdit = (contrat: Contrat) => {
    setSelectedContrat(contrat);
    setFormData({
      locataire_id: contrat.locataire_id?.toString() || '',
      bien_id: contrat.bien_id?.toString() || '',
      date_debut: contrat.date_debut || '',
      date_fin: contrat.date_fin || '',
      loyer_mensuel: contrat.loyer_mensuel?.toString() || '',
      charges_mensuelles: contrat.charges?.toString() || '',
      caution_versee: contrat.caution?.toString() || '',
      statut: contrat.statut || 'ACTIF',
      conditions_particulieres: contrat.clauses_particulieres || ''
    });
    setIsEditModalOpen(true);
  };

  const handleUpdate = () => {
    if (!selectedContrat) return;
    
    if (!formData.locataire_id || !formData.bien_id || !formData.date_debut || !formData.loyer_mensuel) {
      toast({ 
        title: "Champs manquants", 
        description: "Veuillez remplir tous les champs obligatoires", 
        variant: "destructive" 
      });
      return;
    }

    const transformedData = {
      locataire_id: parseInt(formData.locataire_id),
      bien_id: parseInt(formData.bien_id),
      date_debut: formData.date_debut,
      date_fin: formData.date_fin,
      loyer_mensuel: parseFloat(formData.loyer_mensuel),
      charges_mensuelles: parseFloat(formData.charges_mensuelles) || 0,
      caution_versee: parseFloat(formData.caution_versee) || 0,
      statut: formData.statut,
      conditions_particulieres: formData.conditions_particulieres
    };

    updateContrat.mutate({
      id: selectedContrat.id,
      data: transformedData
    }, {
      onSuccess: () => {
        toast({ title: "Contrat modifié avec succès" });
        setIsEditModalOpen(false);
        setSelectedContrat(null);
      },
      onError: (error: unknown) => {
        const msg = (error as Error)?.message || String(error);
        toast({ title: "Erreur", description: msg, variant: "destructive" });
      }
    });
  };

  const handleDelete = (contrat: Contrat) => {
    setSelectedContrat(contrat);
    setIsDeleteDialogOpen(true);
  };

  const confirmDelete = () => {
    if (!selectedContrat) return;
    
    deleteContrat.mutate(selectedContrat.id, {
      onSuccess: () => {
        toast({ title: "Contrat supprimé avec succès" });
        setIsDeleteDialogOpen(false);
        setSelectedContrat(null);
      },
      onError: (error: unknown) => {
        const msg = (error as Error)?.message || String(error);
        toast({ title: "Erreur", description: msg, variant: "destructive" });
      }
    });
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex justify-between items-center">
        <div>
          <h1 className="text-3xl font-bold text-foreground">Gestion des Contrats</h1>
          <p className="text-muted-foreground">Gérez vos contrats de location</p>
        </div>
        <Button 
          onClick={() => setIsCreateModalOpen(true)}
          className="bg-gradient-primary hover:bg-gradient-primary/90 text-primary-foreground shadow-elegant transition-all hover:scale-105">
          <Plus className="h-4 w-4 mr-2" />
          Nouveau Contrat
        </Button>
      </div>

      {/* Stats Cards */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <Card>
          <CardContent className="p-6">
            <div className="flex items-center space-x-2">
              <FileText className="h-8 w-8 text-primary" />
              <div>
                <p className="text-2xl font-bold">{contratsList.length}</p>
                <p className="text-sm text-muted-foreground">Total Contrats</p>
              </div>
            </div>
          </CardContent>
        </Card>
        <Card>
          <CardContent className="p-6">
            <div className="flex items-center space-x-2">
              <div className="h-8 w-8 rounded-full bg-success/10 flex items-center justify-center">
                <FileText className="h-4 w-4 text-success" />
              </div>
              <div>
                <p className="text-2xl font-bold">{contratsList.filter(c => c.statut === 'ACTIF').length}</p>
                <p className="text-sm text-muted-foreground">Actifs</p>
              </div>
            </div>
          </CardContent>
        </Card>
        <Card>
          <CardContent className="p-6">
            <div className="flex items-center space-x-2">
              <div className="h-8 w-8 rounded-full bg-warning/10 flex items-center justify-center">
                <FileText className="h-4 w-4 text-warning" />
              </div>
              <div>
                <p className="text-2xl font-bold">{contratsList.filter(c => {
                  const fin = new Date(c.date_fin);
                  const now = new Date();
                  const diff = (fin.getTime() - now.getTime()) / (1000 * 3600 * 24);
                  return diff <= 30 && diff > 0 && c.statut === 'ACTIF';
                }).length}</p>
                <p className="text-sm text-muted-foreground">Expirent bientôt</p>
              </div>
            </div>
          </CardContent>
        </Card>
        <Card>
          <CardContent className="p-6">
            <div className="flex items-center space-x-2">
              <div className="h-8 w-8 rounded-full bg-green-50 flex items-center justify-center">
                <Euro className="h-4 w-4 text-green-600" />
              </div>
              <div>
                <p className="text-2xl font-bold">{contratsList.reduce((sum, c) => sum + (c.loyer_mensuel || 0), 0)}€</p>
                <p className="text-sm text-muted-foreground">Loyer total/mois</p>
              </div>
            </div>
          </CardContent>
        </Card>
      </div>

      {/* Search and Filters */}
      <Card>
        <CardHeader>
          <CardTitle>Rechercher un contrat</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="flex gap-4">
            <div className="relative flex-1">
              <Search className="absolute left-3 top-3 h-4 w-4 text-muted-foreground" />
              <Input placeholder="Rechercher par locataire, bien..." className="pl-10" />
            </div>
            <Button variant="outline">Filtres</Button>
          </div>
        </CardContent>
      </Card>

      {/* Contrats Table */}
      <Card>
        <CardHeader>
          <CardTitle>Liste des Contrats</CardTitle>
          <CardDescription>Gérez vos contrats de location</CardDescription>
        </CardHeader>
        <CardContent>
          <div className="overflow-x-auto">
            <table className="w-full min-w-[1000px]">
              <thead>
                <tr className="border-b">
                  <th className="text-left p-4">Référence</th>
                  <th className="text-left p-4">Locataire</th>
                  <th className="text-left p-4 hidden md:table-cell">Bien</th>
                  <th className="text-left p-4 hidden sm:table-cell">Période</th>
                  <th className="text-left p-4">Loyer</th>
                  <th className="text-left p-4">Statut</th>
                  <th className="text-left p-4">Actions</th>
                </tr>
              </thead>
              <tbody>
                {contratsList.map((contrat) => (
                  <tr key={contrat.id} className="border-b hover:bg-muted/50">
                    <td className="p-4 font-medium">{`CTR-${contrat.id.toString().padStart(4, '0')}`}</td>
                    <td className="p-4">
                      <div>
                        <div className="font-medium">{contrat.locataire?.nom} {contrat.locataire?.prenom}</div>
                        <div className="text-sm text-muted-foreground">{contrat.locataire?.telephone}</div>
                      </div>
                    </td>
                    <td className="hidden md:table-cell p-4">
                      <div>
                        <div className="font-medium">{contrat.bien?.adresse}</div>
                        <div className="text-sm text-muted-foreground">{contrat.bien?.type_bien}</div>
                      </div>
                    </td>
                    <td className="hidden sm:table-cell p-4">
                      <div className="text-sm">
                        <div>Début: {new Date(contrat.date_debut).toLocaleDateString()}</div>
                        <div>Fin: {new Date(contrat.date_fin).toLocaleDateString()}</div>
                      </div>
                    </td>
                    <td className="p-4 font-medium">{contrat.loyer_mensuel}€</td>
                    <td className="p-4">
                      <Badge className={getStatutColor(contrat.statut)}>
                        {contrat.statut}
                      </Badge>
                    </td>
                    <td className="p-4">
                      <div className="flex space-x-2">
                        <Button variant="ghost" size="sm" onClick={() => handleEdit(contrat)}>
                          <Edit className="h-4 w-4" />
                        </Button>
                        <Button variant="ghost" size="sm" onClick={() => handleDelete(contrat)}>
                          <Trash2 className="h-4 w-4" />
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

      {/* Create Modal */}
      <Dialog open={isCreateModalOpen} onOpenChange={setIsCreateModalOpen}>
        <DialogContent className="max-w-2xl">
          <DialogHeader>
            <DialogTitle>Créer un nouveau contrat</DialogTitle>
            <DialogDescription>
              Remplissez les informations du contrat de location
            </DialogDescription>
          </DialogHeader>
          <div className="space-y-4">
            <div className="grid grid-cols-2 gap-4">
              <div>
                <Label>Locataire *</Label>
                <Select value={formData.locataire_id} onValueChange={(value) => setFormData({...formData, locataire_id: value})}>
                  <SelectTrigger>
                    <SelectValue placeholder="Sélectionner un locataire" />
                  </SelectTrigger>
                  <SelectContent>
                    {locataires.map((locataire) => (
                      <SelectItem key={locataire.id} value={locataire.id.toString()}>
                        {locataire.nom} {locataire.prenom}
                      </SelectItem>
                    ))}
                  </SelectContent>
                </Select>
              </div>
              <div>
                <Label>Bien immobilier *</Label>
                <Select value={formData.bien_id} onValueChange={(value) => setFormData({...formData, bien_id: value})}>
                  <SelectTrigger>
                    <SelectValue placeholder="Sélectionner un bien" />
                  </SelectTrigger>
                  <SelectContent>
                    {biens.filter(b => b.statut === 'DISPONIBLE').map((bien) => (
                      <SelectItem key={bien.id} value={bien.id.toString()}>
                        {bien.adresse} - {bien.type_bien}
                      </SelectItem>
                    ))}
                  </SelectContent>
                </Select>
              </div>
            </div>
            <div className="grid grid-cols-2 gap-4">
              <div>
                <Label>Date de début *</Label>
                <Input 
                  type="date" 
                  value={formData.date_debut}
                  onChange={(e) => setFormData({...formData, date_debut: e.target.value})}
                />
              </div>
              <div>
                <Label>Date de fin</Label>
                <Input 
                  type="date" 
                  value={formData.date_fin}
                  onChange={(e) => setFormData({...formData, date_fin: e.target.value})}
                />
              </div>
            </div>
            <div className="grid grid-cols-3 gap-4">
              <div>
                <Label>Loyer mensuel *</Label>
                <Input 
                  type="number" 
                  placeholder="0.00"
                  value={formData.loyer_mensuel}
                  onChange={(e) => setFormData({...formData, loyer_mensuel: e.target.value})}
                />
              </div>
              <div>
                <Label>Charges mensuelles</Label>
                <Input 
                  type="number" 
                  placeholder="0.00"
                  value={formData.charges_mensuelles}
                  onChange={(e) => setFormData({...formData, charges_mensuelles: e.target.value})}
                />
              </div>
              <div>
                <Label>Caution versée</Label>
                <Input 
                  type="number" 
                  placeholder="0.00"
                  value={formData.caution_versee}
                  onChange={(e) => setFormData({...formData, caution_versee: e.target.value})}
                />
              </div>
            </div>
            <div>
              <Label>Statut</Label>
              <Select value={formData.statut} onValueChange={(value) => setFormData({...formData, statut: value})}>
                <SelectTrigger>
                  <SelectValue />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="ACTIF">ACTIF</SelectItem>
                  <SelectItem value="EXPIRE">EXPIRE</SelectItem>
                  <SelectItem value="RESILIE">RÉSILIE</SelectItem>
                </SelectContent>
              </Select>
            </div>
            <div>
              <Label>Notes</Label>
              <Input 
                placeholder="Conditions particulières..."
                value={formData.conditions_particulieres}
                onChange={(e) => setFormData({...formData, conditions_particulieres: e.target.value})}
              />
            </div>
          </div>
          <DialogFooter>
            <Button variant="outline" onClick={() => setIsCreateModalOpen(false)}>
              Annuler
            </Button>
            <Button onClick={handleCreate}>
              Créer le contrat
            </Button>
          </DialogFooter>
        </DialogContent>
      </Dialog>

      {/* Edit Modal */}
      <Dialog open={isEditModalOpen} onOpenChange={setIsEditModalOpen}>
        <DialogContent className="max-w-2xl">
          <DialogHeader>
            <DialogTitle>Modifier le contrat</DialogTitle>
            <DialogDescription>
              Modifiez les informations du contrat
            </DialogDescription>
          </DialogHeader>
          <div className="space-y-4">
            <div className="grid grid-cols-2 gap-4">
              <div>
                <Label>Locataire *</Label>
                <Select value={formData.locataire_id} onValueChange={(value) => setFormData({...formData, locataire_id: value})}>
                  <SelectTrigger>
                    <SelectValue placeholder="Sélectionner un locataire" />
                  </SelectTrigger>
                  <SelectContent>
                    {locataires.map((locataire) => (
                      <SelectItem key={locataire.id} value={locataire.id.toString()}>
                        {locataire.nom} {locataire.prenom}
                      </SelectItem>
                    ))}
                  </SelectContent>
                </Select>
              </div>
              <div>
                <Label>Bien immobilier *</Label>
                <Select value={formData.bien_id} onValueChange={(value) => setFormData({...formData, bien_id: value})}>
                  <SelectTrigger>
                    <SelectValue placeholder="Sélectionner un bien" />
                  </SelectTrigger>
                  <SelectContent>
                    {biens.map((bien) => (
                      <SelectItem key={bien.id} value={bien.id.toString()}>
                        {bien.adresse} - {bien.type_bien}
                      </SelectItem>
                    ))}
                  </SelectContent>
                </Select>
              </div>
            </div>
            <div className="grid grid-cols-2 gap-4">
              <div>
                <Label>Date de début *</Label>
                <Input 
                  type="date" 
                  value={formData.date_debut}
                  onChange={(e) => setFormData({...formData, date_debut: e.target.value})}
                />
              </div>
              <div>
                <Label>Date de fin</Label>
                <Input 
                  type="date" 
                  value={formData.date_fin}
                  onChange={(e) => setFormData({...formData, date_fin: e.target.value})}
                />
              </div>
            </div>
            <div className="grid grid-cols-3 gap-4">
              <div>
                <Label>Loyer mensuel *</Label>
                <Input 
                  type="number" 
                  placeholder="0.00"
                  value={formData.loyer_mensuel}
                  onChange={(e) => setFormData({...formData, loyer_mensuel: e.target.value})}
                />
              </div>
              <div>
                <Label>Charges mensuelles</Label>
                <Input 
                  type="number" 
                  placeholder="0.00"
                  value={formData.charges_mensuelles}
                  onChange={(e) => setFormData({...formData, charges_mensuelles: e.target.value})}
                />
              </div>
              <div>
                <Label>Caution versée</Label>
                <Input 
                  type="number" 
                  placeholder="0.00"
                  value={formData.caution_versee}
                  onChange={(e) => setFormData({...formData, caution_versee: e.target.value})}
                />
              </div>
            </div>
            <div>
              <Label>Statut</Label>
              <Select value={formData.statut} onValueChange={(value) => setFormData({...formData, statut: value})}>
                <SelectTrigger>
                  <SelectValue />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="ACTIF">ACTIF</SelectItem>
                  <SelectItem value="EXPIRE">EXPIRE</SelectItem>
                  <SelectItem value="RESILIE">RÉSILIE</SelectItem>
                </SelectContent>
              </Select>
            </div>
            <div>
              <Label>Notes</Label>
              <Input 
                placeholder="Conditions particulières..."
                value={formData.conditions_particulieres}
                onChange={(e) => setFormData({...formData, conditions_particulieres: e.target.value})}
              />
            </div>
          </div>
          <DialogFooter>
            <Button variant="outline" onClick={() => setIsEditModalOpen(false)}>
              Annuler
            </Button>
            <Button onClick={handleUpdate}>
              Modifier le contrat
            </Button>
          </DialogFooter>
        </DialogContent>
      </Dialog>

      {/* Delete Confirmation Dialog */}
      <AlertDialog open={isDeleteDialogOpen} onOpenChange={setIsDeleteDialogOpen}>
        <AlertDialogContent>
          <AlertDialogHeader>
            <AlertDialogTitle>Êtes-vous sûr ?</AlertDialogTitle>
            <AlertDialogDescription>
              Cette action est irréversible. Le contrat sera définitivement supprimé.
            </AlertDialogDescription>
          </AlertDialogHeader>
          <AlertDialogFooter>
            <AlertDialogCancel>Annuler</AlertDialogCancel>
            <AlertDialogAction onClick={confirmDelete}>
              Supprimer
            </AlertDialogAction>
          </AlertDialogFooter>
        </AlertDialogContent>
      </AlertDialog>
    </div>
  );
}