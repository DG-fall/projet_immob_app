import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Badge } from "@/components/ui/badge";
import { Search, Plus, UserCheck, Phone, Mail, Edit, Trash2, Eye, Loader2 } from "lucide-react";
import { useState } from 'react';
import type { Locataire, LocataireFilters } from '@/types';
import { useLocataires, useCreateLocataire, useUpdateLocataire, useDeleteLocataire } from '@/hooks/useLocataires';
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

export default function Locataires() {
  const [filters, setFilters] = useState<LocataireFilters>({ page: 1, limit: 100, sortBy: 'date_creation', sortOrder: 'desc' });
  const { data, isLoading, error } = useLocataires(filters);
  const locatairesList = data?.data || [];
  
  const { toast } = useToast();
  const createLocataire = useCreateLocataire();
  const updateLocataire = useUpdateLocataire();
  const deleteLocataire = useDeleteLocataire();
  
  const [isCreateModalOpen, setIsCreateModalOpen] = useState(false);
  const [isEditModalOpen, setIsEditModalOpen] = useState(false);
  const [isDeleteDialogOpen, setIsDeleteDialogOpen] = useState(false);
  const [isViewModalOpen, setIsViewModalOpen] = useState(false);
  const [selectedLocataire, setSelectedLocataire] = useState<Locataire | null>(null);
  const [formData, setFormData] = useState({
    nom: '',
    prenom: '',
    telephone: '',
    email: '',
    profession: '',
    adresse: '',
    statut: 'ACTIF'
  });
  const getStatutColor = (statut: string) => {
    switch (statut) {
      case "ACTIF":
        return "bg-success/10 text-success border-success/20";
      case "SUSPENDU":
        return "bg-destructive/10 text-destructive border-destructive/20";
      case "INACTIF":
        return "bg-muted text-muted-foreground";
      default:
        return "bg-muted text-muted-foreground";
    }
  };

  const handleCreate = () => {
    createLocataire.mutate(formData, {
      onSuccess: () => {
        toast({ title: "Locataire créé avec succès" });
        setIsCreateModalOpen(false);
        setFormData({
          nom: '',
          prenom: '',
          telephone: '',
          email: '',
          profession: '',
          adresse: '',
          statut: 'Actif'
        });
      },
      onError: (error: unknown) => {
        const msg = (error as Error)?.message || String(error);
        toast({ title: "Erreur", description: msg, variant: "destructive" });
      }
    });
  };

  const handleEdit = (locataire: Locataire) => {
    setSelectedLocataire(locataire);
    setFormData({
      nom: locataire.nom,
      prenom: locataire.prenom,
      telephone: locataire.telephone,
      email: locataire.email,
      profession: locataire.profession,
      adresse: locataire.adresse,
      statut: locataire.statut
    });
    setIsEditModalOpen(true);
  };

  const handleUpdate = () => {
    if (!selectedLocataire) return;
    
    updateLocataire.mutate({
      id: selectedLocataire.id,
      data: formData
    }, {
      onSuccess: () => {
        toast({ title: "Locataire modifié avec succès" });
        setIsEditModalOpen(false);
        setSelectedLocataire(null);
      },
      onError: (error: unknown) => {
        const msg = (error as Error)?.message || String(error);
        toast({ title: "Erreur", description: msg, variant: "destructive" });
      }
    });
  };

  const handleDelete = (locataire: Locataire) => {
    setSelectedLocataire(locataire);
    setIsDeleteDialogOpen(true);
  };

  const confirmDelete = () => {
    if (!selectedLocataire) return;
    
    deleteLocataire.mutate(selectedLocataire.id, {
      onSuccess: () => {
        toast({ title: "Locataire supprimé avec succès" });
        setIsDeleteDialogOpen(false);
        setSelectedLocataire(null);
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
          <h1 className="text-3xl font-bold text-foreground">Gestion des Locataires</h1>
          <p className="text-muted-foreground">Gérez vos relations locatives</p>
        </div>
        <Button 
          onClick={() => setIsCreateModalOpen(true)}
          className="bg-gradient-primary hover:bg-gradient-primary/90 text-primary-foreground shadow-elegant transition-all hover:scale-105">
          <Plus className="h-4 w-4 mr-2" />
          Nouveau Locataire
        </Button>
      </div>

      {/* Stats Cards */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <Card>
          <CardContent className="p-6">
            <div className="flex items-center space-x-2">
              <UserCheck className="h-8 w-8 text-primary" />
              <div>
                <p className="text-2xl font-bold">{locatairesList.length}</p>
                <p className="text-sm text-muted-foreground">Total Locataires</p>
              </div>
            </div>
          </CardContent>
        </Card>
        <Card>
          <CardContent className="p-6">
            <div className="flex items-center space-x-2">
              <div className="h-8 w-8 rounded-full bg-success/10 flex items-center justify-center">
                <UserCheck className="h-4 w-4 text-success" />
              </div>
              <div>
                <p className="text-2xl font-bold">{locatairesList.filter(l => l.statut === 'ACTIF').length}</p>
                <p className="text-sm text-muted-foreground">Actifs</p>
              </div>
            </div>
          </CardContent>
        </Card>
        <Card>
          <CardContent className="p-6">
            <div className="flex items-center space-x-2">
              <div className="h-8 w-8 rounded-full bg-destructive/10 flex items-center justify-center">
                <UserCheck className="h-4 w-4 text-destructive" />
              </div>
              <div>
                <p className="text-2xl font-bold">{locatairesList.filter(l => l.statut === 'SUSPENDU').length}</p>
                <p className="text-sm text-muted-foreground">Suspendus</p>
              </div>
            </div>
          </CardContent>
        </Card>
        <Card>
          <CardContent className="p-6">
            <div className="flex items-center space-x-2">
              <div className="h-8 w-8 rounded-full bg-warning/10 flex items-center justify-center">
                <UserCheck className="h-4 w-4 text-warning" />
              </div>
              <div>
                <p className="text-2xl font-bold">{((locatairesList.filter(l => l.statut === 'ACTIF').length / locatairesList.length) * 100 || 0).toFixed(0)}%</p>
                <p className="text-sm text-muted-foreground">Taux paiement</p>
              </div>
            </div>
          </CardContent>
        </Card>
      </div>

      {/* Search and Filters */}
      <Card>
        <CardHeader>
          <CardTitle>Rechercher un locataire</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="flex gap-4">
            <div className="relative flex-1">
              <Search className="absolute left-3 top-3 h-4 w-4 text-muted-foreground" />
              <Input placeholder="Rechercher par nom, téléphone, email..." className="pl-10" />
            </div>
            <Button variant="outline">Filtres</Button>
          </div>
        </CardContent>
      </Card>

      {/* Locataires Table */}
      <Card>
        <CardHeader>
          <CardTitle>Liste des Locataires</CardTitle>
          <CardDescription>Gérez vos relations avec les locataires</CardDescription>
        </CardHeader>
        <CardContent>
          <div className="overflow-x-auto">
            <table className="w-full min-w-[1000px]">
              <thead>
                <tr className="border-b">
                  <th className="text-left p-4">Nom & Prénom</th>
                  <th className="text-left p-4 hidden md:table-cell">Contact</th>
                  <th className="text-left p-4 hidden lg:table-cell">Profession</th>
                  <th className="text-left p-4 hidden sm:table-cell">Bien Occupé</th>
                  <th className="text-left p-4 hidden md:table-cell">Date Entrée</th>
                  <th className="text-left p-4">Loyer</th>
                  <th className="text-left p-4">Statut</th>
                  <th className="text-left p-4">Actions</th>
                </tr>
              </thead>
              <tbody>
                {locatairesList.map((locataire) => (
                  <tr key={locataire.id} className="border-b hover:bg-muted/50">
                    <td className="p-4">
                      <div>
                        <p className="font-medium">{locataire.nom} {locataire.prenom}</p>
                      </div>
                    </td>
                    <td className="hidden md:table-cell p-4">
                      <div className="space-y-1">
                        <div className="flex items-center text-sm">
                          <Phone className="h-3 w-3 mr-1 text-muted-foreground" />
                          {locataire.telephone}
                        </div>
                        <div className="flex items-center text-sm">
                          <Mail className="h-3 w-3 mr-1 text-muted-foreground" />
                          {locataire.email}
                        </div>
                      </div>
                    </td>
                    <td className="hidden lg:table-cell p-4">{locataire.profession}</td>
                    <td className="hidden sm:table-cell p-4">{locataire.contrats?.[0]?.bien?.adresse || 'N/A'}</td>
                    <td className="hidden md:table-cell p-4">{locataire.contrats?.[0]?.date_debut ? new Date(locataire.contrats[0].date_debut).toLocaleDateString() : 'N/A'}</td>
                    <td className="p-4 font-medium">{locataire.contrats?.[0]?.loyer_mensuel?.toLocaleString() || 'N/A'} FCFA</td>
                    <td className="p-4">
                      <Badge className={getStatutColor(locataire.statut)}>
                        {locataire.statut}
                      </Badge>
                    </td>
                    <td className="p-4">
                      <div className="flex gap-2">
                        <Button
                          onClick={() => { setSelectedLocataire(locataire); setIsViewModalOpen(true); }}
                          variant="outline"
                          size="sm">
                          <Eye className="h-3 w-3 mr-1" />
                          Voir
                        </Button>
                        <Button
                          onClick={() => handleEdit(locataire)}
                          variant="outline"
                          size="sm">
                          <Edit className="h-3 w-3 mr-1" />
                          Modifier
                        </Button>
                        <Button
                          onClick={() => handleDelete(locataire)}
                          variant="outline"
                          size="sm"
                          className="text-destructive hover:bg-destructive/10">
                          <Trash2 className="h-3 w-3 mr-1" />
                          Supprimer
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

      {/* View Modal */}
      <Dialog open={isViewModalOpen} onOpenChange={setIsViewModalOpen}>
        <DialogContent className="max-w-md">
          <DialogHeader>
            <DialogTitle>Détails du locataire</DialogTitle>
            <DialogDescription>
              Consultez les informations du locataire sélectionné.
            </DialogDescription>
          </DialogHeader>
          <div className="space-y-4">
            <div className="grid grid-cols-2 gap-4">
              <div>
                <Label>Nom</Label>
                <div className="mt-1 font-medium text-foreground">{selectedLocataire?.nom}</div>
              </div>
              <div>
                <Label>Prénom</Label>
                <div className="mt-1 font-medium text-foreground">{selectedLocataire?.prenom}</div>
              </div>
              <div>
                <Label>Téléphone</Label>
                <div className="mt-1 text-muted-foreground">{selectedLocataire?.telephone || '-'}</div>
              </div>
              <div>
                <Label>Email</Label>
                <div className="mt-1 text-muted-foreground">{selectedLocataire?.email || '-'}</div>
              </div>
              <div className="col-span-2">
                <Label>Profession</Label>
                <div className="mt-1 text-muted-foreground">{selectedLocataire?.profession || '-'}</div>
              </div>
              <div className="col-span-2">
                <Label>Adresse</Label>
                <div className="mt-1 text-muted-foreground">{selectedLocataire?.adresse || '-'}</div>
              </div>
              <div>
                <Label>Statut</Label>
                <div className="mt-1">
                  <Badge className={getStatutColor(String(selectedLocataire?.statut))}>
                    {selectedLocataire?.statut}
                  </Badge>
                </div>
              </div>
              <div>
                <Label>Loyer (contrat en cours)</Label>
                <div className="mt-1 font-medium">
                  {selectedLocataire?.contrats?.[0]?.loyer_mensuel?.toLocaleString?.() || 'N/A'} FCFA
                </div>
              </div>
              <div className="col-span-2">
                <Label>Bien occupé</Label>
                <div className="mt-1 text-muted-foreground">
                  {selectedLocataire?.contrats?.[0]?.bien?.adresse || 'N/A'}
                </div>
              </div>
              <div>
                <Label>Date d'entrée</Label>
                <div className="mt-1 text-muted-foreground">
                  {selectedLocataire?.contrats?.[0]?.date_debut ? new Date(selectedLocataire.contrats[0].date_debut).toLocaleDateString() : 'N/A'}
                </div>
              </div>
            </div>
          </div>
          <DialogFooter>
            <Button variant="outline" onClick={() => setIsViewModalOpen(false)}>
              Fermer
            </Button>
          </DialogFooter>
        </DialogContent>
      </Dialog>

      {/* Create Modal */}
      <Dialog open={isCreateModalOpen} onOpenChange={setIsCreateModalOpen}>
        <DialogContent className="max-w-md">
          <DialogHeader>
            <DialogTitle>Créer un nouveau locataire</DialogTitle>
            <DialogDescription>
              Ajoutez un nouveau locataire.
            </DialogDescription>
          </DialogHeader>
          <div className="space-y-4">
            <div>
              <Label>Nom</Label>
              <Input 
                value={formData.nom}
                onChange={(e) => setFormData({...formData, nom: e.target.value})}
                placeholder="Nom"
              />
            </div>
            <div>
              <Label>Prénom</Label>
              <Input 
                value={formData.prenom}
                onChange={(e) => setFormData({...formData, prenom: e.target.value})}
                placeholder="Prénom"
              />
            </div>
            <div>
              <Label>Téléphone</Label>
              <Input 
                value={formData.telephone}
                onChange={(e) => setFormData({...formData, telephone: e.target.value})}
                placeholder="Téléphone"
              />
            </div>
            <div>
              <Label>Email</Label>
              <Input 
                value={formData.email}
                onChange={(e) => setFormData({...formData, email: e.target.value})}
                placeholder="Email"
              />
            </div>
            <div>
              <Label>Profession</Label>
              <Input 
                value={formData.profession}
                onChange={(e) => setFormData({...formData, profession: e.target.value})}
                placeholder="Profession"
              />
            </div>
            <div>
              <Label>Adresse</Label>
              <Input 
                value={formData.adresse}
                onChange={(e) => setFormData({...formData, adresse: e.target.value})}
                placeholder="Adresse"
              />
            </div>
          </div>
          <DialogFooter>
            <Button variant="outline" onClick={() => setIsCreateModalOpen(false)}>
              Annuler
            </Button>
            <Button onClick={handleCreate} disabled={createLocataire.isPending}>
              {createLocataire.isPending ? <Loader2 className="h-4 w-4 animate-spin" /> : 'Créer'}
            </Button>
          </DialogFooter>
        </DialogContent>
      </Dialog>

      {/* Edit Modal */}
      <Dialog open={isEditModalOpen} onOpenChange={setIsEditModalOpen}>
        <DialogContent className="max-w-md">
          <DialogHeader>
            <DialogTitle>Modifier le locataire</DialogTitle>
            <DialogDescription>
              Modifiez les informations du locataire {selectedLocataire?.nom} {selectedLocataire?.prenom}.
            </DialogDescription>
          </DialogHeader>
          <div className="space-y-4">
            <div>
              <Label>Nom</Label>
              <Input 
                value={formData.nom}
                onChange={(e) => setFormData({...formData, nom: e.target.value})}
                placeholder="Nom"
              />
            </div>
            <div>
              <Label>Prénom</Label>
              <Input 
                value={formData.prenom}
                onChange={(e) => setFormData({...formData, prenom: e.target.value})}
                placeholder="Prénom"
              />
            </div>
            <div>
              <Label>Téléphone</Label>
              <Input 
                value={formData.telephone}
                onChange={(e) => setFormData({...formData, telephone: e.target.value})}
                placeholder="Téléphone"
              />
            </div>
            <div>
              <Label>Email</Label>
              <Input 
                value={formData.email}
                onChange={(e) => setFormData({...formData, email: e.target.value})}
                placeholder="Email"
              />
            </div>
            <div>
              <Label>Profession</Label>
              <Input 
                value={formData.profession}
                onChange={(e) => setFormData({...formData, profession: e.target.value})}
                placeholder="Profession"
              />
            </div>
            <div>
              <Label>Adresse</Label>
              <Input 
                value={formData.adresse}
                onChange={(e) => setFormData({...formData, adresse: e.target.value})}
                placeholder="Adresse"
              />
            </div>
          </div>
          <DialogFooter>
            <Button variant="outline" onClick={() => setIsEditModalOpen(false)}>
              Annuler
            </Button>
            <Button onClick={handleUpdate} disabled={updateLocataire.isPending}>
              {updateLocataire.isPending ? <Loader2 className="h-4 w-4 animate-spin" /> : 'Modifier'}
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
              Cette action est irréversible. Le locataire {selectedLocataire?.nom} {selectedLocataire?.prenom} sera définitivement supprimé.
            </AlertDialogDescription>
          </AlertDialogHeader>
          <AlertDialogFooter>
            <AlertDialogCancel>Annuler</AlertDialogCancel>
            <AlertDialogAction onClick={confirmDelete} className="bg-destructive text-destructive-foreground" disabled={deleteLocataire.isPending}>
              {deleteLocataire.isPending ? <Loader2 className="h-4 w-4 animate-spin" /> : 'Supprimer'}
            </AlertDialogAction>
          </AlertDialogFooter>
        </AlertDialogContent>
      </AlertDialog>
    </div>
  );
}