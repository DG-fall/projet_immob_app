import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Badge } from "@/components/ui/badge";
import { Search, Plus, Home, MapPin, Euro, Edit, Trash2, Eye } from "lucide-react";
import { useBiens, useCreateBien, useUpdateBien, useDeleteBien } from '@/hooks/useBiens';
import { useLandlords } from '@/hooks/useLandlords';
import type { Bien, TypeBien, StatutBien } from '@/types';
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from '@/components/ui/select';
import { useState } from "react";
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
import { Loader2 } from "lucide-react";

export default function Biens() {
  const { data, isLoading, error } = useBiens({ limit: 100 });
  const biens = data?.data || [];
console.log('useBiens data:', data);
console.log('Fetched biens:', biens);
  const create = useCreateBien();
  const update = useUpdateBien();
  const remove = useDeleteBien();
  const { data: landlordsData, isLoading: isLoadingLandlords } = useLandlords({});
  const landlordsList = landlordsData?.data || [];
  const [isCreateModalOpen, setIsCreateModalOpen] = useState(false);
  const [isEditModalOpen, setIsEditModalOpen] = useState(false);
  const [isDeleteDialogOpen, setIsDeleteDialogOpen] = useState(false);
  const [isViewModalOpen, setIsViewModalOpen] = useState(false);
  const [selectedBien, setSelectedBien] = useState<Bien | null>(null);
  const [formData, setFormData] = useState({
    reference: '',
    type_bien: '',
    adresse: '',
    surface: '',
    nb_pieces: '',
    loyer_base: '',
    statut: 'DISPONIBLE',
    bailleur_id: ''
  });
  const { toast } = useToast();

  if (isLoading) return <div>Chargement...</div>;
  if (error) return <div>Erreur: {error.message}</div>;

  // Remove this line: const biens = biensList as Bien[];
  // The stats will now use the first 'biens' declaration
  const totalBiens = biens.length;
  const occupes = biens.filter(b => b.statut === 'OCCUPE').length;
  const disponibles = biens.filter(b => b.statut === 'DISPONIBLE').length;
  const revenusMensuel = biens.reduce((sum, b) => sum + (b.statut === 'OCCUPE' ? b.loyer_base : 0), 0);

  const getStatutColor = (statut: string) => {
    switch (statut) {
      case "OCCUPE":
        return "bg-success/10 text-success border-success/20";
      case "DISPONIBLE":
        return "bg-blue-50 text-blue-700 border-blue-200";
      case "TRAVAIL":
        return "bg-warning/10 text-warning border-warning/20";
      default:
        return "bg-muted text-muted-foreground";
    }
  };

  const isFormValid = () => {
    return (
      formData.reference.trim() !== '' &&
      formData.type_bien !== '' &&
      formData.adresse.trim() !== '' &&
      formData.bailleur_id !== '' &&
      formData.loyer_base.trim() !== '' &&
      parseFloat(formData.loyer_base) > 0
    );
  };

  const handleCreate = () => {
    if (!isFormValid()) {
      toast({ title: "Formulaire incomplet", description: "Veuillez remplir tous les champs requis.", variant: "destructive" });
      return;
    }
    const data = {
      ...formData,
      surface: parseInt(formData.surface) || 0,
      nb_pieces: parseInt(formData.nb_pieces) || 0,
      loyer_base: parseFloat(formData.loyer_base) || 0,
      bailleur_id: parseInt(formData.bailleur_id) || 0,
      type_bien: formData.type_bien as TypeBien,
      statut: formData.statut as StatutBien
    };
    create.mutate(data, {
      onSuccess: () => {
        toast({ title: "Bien créé avec succès" });
        setIsCreateModalOpen(false);
        // reset form
      },
      onError: (error) => {
        const msg = error?.message || String(error);
        toast({ title: "Erreur", description: msg, variant: "destructive" });
      }
    });
  };
  // similar changes for handleUpdate: update.mutate({ id: Number(selectedBien.id), data: ... })
  // for handleDelete: remove.mutate(Number(selectedBien.id), ...)
  const handleEdit = (bien: Bien) => {
    setSelectedBien(bien);
    setFormData({
      reference: bien.reference,
      type_bien: String(bien.type_bien),
      adresse: bien.adresse,
      surface: bien.surface !== undefined && bien.surface !== null ? String(bien.surface) : '',
      nb_pieces: bien.nb_pieces !== undefined && bien.nb_pieces !== null ? String(bien.nb_pieces) : '',
  loyer_base: bien.loyer_base !== undefined && bien.loyer_base !== null ? String(bien.loyer_base) : '',
      statut: String(bien.statut),
      bailleur_id: bien.bailleur_id !== undefined && bien.bailleur_id !== null ? String(bien.bailleur_id) : ''
    });
    setIsEditModalOpen(true);
  };

  const handleUpdate = () => {
    if (!selectedBien) return;
    
    const data = {
      ...formData,
      surface: parseInt(formData.surface) || 0,
      nb_pieces: parseInt(formData.nb_pieces) || 0,
      loyer_base: parseFloat(formData.loyer_base) || 0,
      bailleur_id: parseInt(formData.bailleur_id) || 0,
      type_bien: formData.type_bien as TypeBien,
      statut: formData.statut as StatutBien
    };
    update.mutate({ id: Number(selectedBien.id), data: data }, {
      onSuccess: () => {
        toast({ title: "Bien modifié avec succès" });
        setIsEditModalOpen(false);
        setSelectedBien(null);
      },
      onError: (error: unknown) => {
        const msg = (error as Error)?.message || String(error);
        toast({ title: "Erreur", description: msg, variant: "destructive" });
      }
    });
  };

  const handleDelete = (bien: Bien) => {
    setSelectedBien(bien);
    setIsDeleteDialogOpen(true);
  };

  const confirmDelete = () => {
    if (!selectedBien) return;
    
    remove.mutate(Number(selectedBien.id), {
      onSuccess: () => {
        toast({ title: "Bien supprimé avec succès" });
        setIsDeleteDialogOpen(false);
        setSelectedBien(null);
      },
      onError: (error: unknown) => {
        const msg = (error as Error)?.message || String(error);
        toast({ title: "Erreur", description: msg, variant: "destructive" });
      }
    });
  };

  return (
    <div className="space-y-6 animate-in fade-in duration-300">
      {/* Header */}
      <div className="flex justify-between items-center">
        <div>
          <h1 className="text-3xl font-bold text-foreground flex items-center gap-3">
            <Home className="h-8 w-8 text-primary" />
            Gestion des Biens
          </h1>
          <p className="text-muted-foreground mt-1">Gérez votre patrimoine immobilier</p>
        </div>
        <Button 
          onClick={() => setIsCreateModalOpen(true)}
          className="bg-gradient-primary hover:bg-gradient-primary/90 text-primary-foreground shadow-elegant transition-all hover:scale-105">
          <Plus className="h-4 w-4 mr-2" />
          Nouveau Bien
        </Button>
      </div>

      {/* Stats Cards avec gradients et animations */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4 animate-in fade-in slide-in-from-bottom duration-700">
        <Card className="shadow-card animate-in fade-in slide-in-from-bottom duration-900 bg-gradient-to-r from-blue-50 to-blue-100 hover:shadow-lg transition-all hover:scale-105">
          <CardContent className="p-6">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-muted-foreground">Total Biens</p>
                <p className="text-3xl font-bold text-foreground">{totalBiens}</p>
              </div>
              <div className="h-12 w-12 bg-gradient-primary rounded-xl flex items-center justify-center shadow-lg">
                <Home className="h-6 w-6 text-white" />
              </div>
            </div>
          </CardContent>
        </Card>
        <Card className="shadow-card animate-in fade-in slide-in-from-bottom duration-1100 bg-gradient-to-r from-green-50 to-green-100 hover:shadow-lg transition-all hover:scale-105">
          <CardContent className="p-6">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-muted-foreground">Occupés</p>
                <p className="text-3xl font-bold text-foreground">{occupes}</p>
              </div>
              <div className="h-12 w-12 bg-gradient-success rounded-xl flex items-center justify-center shadow-lg">
                <Home className="h-6 w-6 text-white" />
              </div>
            </div>
          </CardContent>
        </Card>
        <Card className="shadow-card animate-in fade-in slide-in-from-bottom duration-1300 bg-gradient-to-r from-purple-50 to-purple-100 hover:shadow-lg transition-all hover:scale-105">
          <CardContent className="p-6">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-muted-foreground">Disponibles</p>
                <p className="text-3xl font-bold text-foreground">{disponibles}</p>
              </div>
              <div className="h-12 w-12 bg-gradient-accent rounded-xl flex items-center justify-center shadow-lg">
                <Home className="h-6 w-6 text-white" />
              </div>
            </div>
          </CardContent>
        </Card>
        <Card className="shadow-card animate-in fade-in slide-in-from-bottom duration-1500 bg-gradient-to-r from-yellow-50 to-yellow-100 hover:shadow-lg transition-all hover:scale-105">
          <CardContent className="p-6">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-muted-foreground">Revenus/mois</p>
                <p className="text-3xl font-bold text-foreground">{revenusMensuel.toLocaleString()} FCFA</p>
              </div>
              <div className="h-12 w-12 bg-gradient-warning rounded-xl flex items-center justify-center shadow-lg">
                <Euro className="h-6 w-6 text-white" />
              </div>
            </div>
          </CardContent>
        </Card>
      </div>

      {/* Search and Filters avec micro-interactions */}
      <Card className="shadow-card animate-in fade-in slide-in-from-bottom duration-700">
        <CardHeader>
          <CardTitle>Rechercher un bien</CardTitle>
          <CardDescription>Filtrer et rechercher dans votre portefeuille immobilier</CardDescription>
        </CardHeader>
        <CardContent>
          <div className="flex gap-4">
            <div className="relative flex-1">
              <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 h-4 w-4 text-muted-foreground" />
              <Input 
                placeholder="Rechercher par référence, adresse..." 
                className="pl-10 transition-all focus:ring-2 focus:ring-primary/20"
              />
            </div>
            <Button variant="outline" className="transition-all hover:scale-105">Filtres</Button>
          </div>
        </CardContent>
      </Card>

      {/* Biens Grid avec cards modernes */}
      <div className="grid grid-cols-1 lg:grid-cols-2 xl:grid-cols-3 gap-6 animate-in fade-in slide-in-from-bottom duration-700">
        {biens.map((bien, index) => (
          <Card key={bien.id} className="shadow-card hover:shadow-lg transition-all duration-300 hover:scale-105 group">
            <CardHeader className="pb-3">
              <div className="flex justify-between items-start">
                <div>
                  <CardTitle className="text-lg">{bien.reference}</CardTitle>
                  <CardDescription className="text-sm">{bien.type_bien}</CardDescription>
                </div>
                <Badge className={`${getStatutColor(bien.statut)} transition-all hover:scale-105`}>
                  {bien.statut}
                </Badge>
              </div>
            </CardHeader>
            <CardContent className="space-y-3">
              <div className="flex items-center text-sm">
                <MapPin className="h-4 w-4 mr-2 text-muted-foreground" />
                <span className="text-muted-foreground">{bien.adresse}</span>
              </div>
              
              <div className="grid grid-cols-2 gap-4 text-sm">
                <div>
                  <p className="text-muted-foreground">Surface</p>
                  <p className="font-semibold">{bien.surface} m²</p>
                </div>
                <div>
                  <p className="text-muted-foreground">Pièces</p>
                  <p className="font-semibold">{bien.nb_pieces}</p>
                </div>
                <div>
                  <p className="text-muted-foreground">Loyer</p>
                  <p className="font-semibold text-primary">{bien.loyer_base.toLocaleString()} FCFA</p>
                </div>
                <div>
                  <p className="text-muted-foreground">Bailleur</p>
                  <p className="font-semibold">{bien.bailleur?.nom}</p>
                </div>
              </div>
              
              <div className="flex gap-2 pt-3 border-t">
                <Button
                  onClick={() => { setSelectedBien(bien); setIsViewModalOpen(true); }}
                  variant="outline"
                  size="sm"
                  className="flex-1 transition-all hover:scale-105"
                >
                  <Eye className="h-3 w-3 mr-1" />
                  Voir
                </Button>
                <Button 
                  onClick={() => handleEdit(bien)}
                  variant="outline" 
                  size="sm"
                  className="flex-1 transition-all hover:scale-105"
                >
                  <Edit className="h-3 w-3 mr-1" />
                  Modifier
                </Button>
                <Button 
                  onClick={() => handleDelete(bien)}
                  variant="outline" 
                  size="sm"
                  className="flex-1 transition-all hover:scale-105 text-destructive hover:bg-destructive/10"
                >
                  <Trash2 className="h-3 w-3 mr-1" />
                  Supprimer
                </Button>
              </div>
            </CardContent>
          </Card>
        ))}
      </div>

      {/* View Modal */}
      <Dialog open={isViewModalOpen} onOpenChange={setIsViewModalOpen}>
        <DialogContent className="max-w-md max-h-[90vh] overflow-y-auto">
          <DialogHeader>
            <DialogTitle>Détails du bien</DialogTitle>
            <DialogDescription>
              Consultez les informations du bien sélectionné.
            </DialogDescription>
          </DialogHeader>
          <div className="space-y-4">
            <div className="grid grid-cols-2 gap-4">
              <div>
                <Label>Référence</Label>
                <div className="mt-1 text-foreground font-medium">{selectedBien?.reference}</div>
              </div>
              <div>
                <Label>Type</Label>
                <div className="mt-1 text-foreground font-medium">{selectedBien?.type_bien}</div>
              </div>
              <div className="col-span-2">
                <Label>Adresse</Label>
                <div className="mt-1 text-muted-foreground">{selectedBien?.adresse}</div>
              </div>
              <div>
                <Label>Surface</Label>
                <div className="mt-1">{selectedBien?.surface} m²</div>
              </div>
              <div>
                <Label>Pièces</Label>
                <div className="mt-1">{selectedBien?.nb_pieces}</div>
              </div>
              <div>
                <Label>Loyer</Label>
                <div className="mt-1 text-primary font-semibold">{selectedBien?.loyer_base?.toLocaleString()} FCFA</div>
              </div>
              <div>
                <Label>Bailleur</Label>
                <div className="mt-1">{selectedBien?.bailleur?.prenom} {selectedBien?.bailleur?.nom}</div>
              </div>
              <div>
                <Label>Statut</Label>
                <div className="mt-1">
                  <Badge className={getStatutColor(String(selectedBien?.statut))}>{selectedBien?.statut}</Badge>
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
        <DialogContent className="max-w-md max-h-[90vh] overflow-y-auto">
          <DialogHeader>
            <DialogTitle>Créer un nouveau bien</DialogTitle>
            <DialogDescription>
              Ajoutez un nouveau bien à votre portefeuille immobilier.
            </DialogDescription>
          </DialogHeader>
          <div className="space-y-4">
            <div>
              <Label>Référence</Label>
              <Input 
                value={formData.reference}
                onChange={(e) => setFormData({...formData, reference: e.target.value})}
                placeholder="Référence du bien"
              />
            </div>
            <div>
              <Label>Type de bien</Label>
              <select
                value={formData.type_bien}
                onChange={(e) => setFormData({...formData, type_bien: e.target.value})}
                className="flex h-10 w-full rounded-md border border-input bg-background px-3 py-2 text-sm ring-offset-background file:border-0 file:bg-transparent file:text-sm file:font-medium placeholder:text-muted-foreground focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2 disabled:cursor-not-allowed disabled:opacity-50"
              >
                <option value="">Sélectionner un type</option>
                <option value="APPARTEMENT">Appartement</option>
                <option value="MAISON">Maison</option>
                <option value="STUDIO">Studio</option>
                <option value="DUPLEX">Duplex</option>
                <option value="IMMEUBLE">Immeuble</option>
                <option value="VILLA">Villa</option>
              </select>
            </div>
            <div>
              <Label>Adresse</Label>
              <Input 
                value={formData.adresse}
                onChange={(e) => setFormData({...formData, adresse: e.target.value})}
                placeholder="Adresse complète"
              />
            </div>
            <div>
              <Label>Bailleur</Label>
              <Select
                value={formData.bailleur_id}
                onValueChange={(value) => setFormData({...formData, bailleur_id: value})}
              >
                <SelectTrigger>
                  <SelectValue placeholder="Sélectionner un bailleur" />
                </SelectTrigger>
                <SelectContent>
                  {landlordsList.map((bailleur) => (
                    <SelectItem key={bailleur.id} value={String(bailleur.id)}>
                      {bailleur.prenom} {bailleur.nom}
                    </SelectItem>
                  ))}
                </SelectContent>
              </Select>
            </div>
            <div className="grid grid-cols-2 gap-4">
              <div>
                <Label>Surface (m²)</Label>
                <Input 
                  type="number"
                  value={formData.surface}
                  onChange={(e) => setFormData({...formData, surface: e.target.value})}
                  placeholder="Surface"
                />
              </div>
              <div>
                <Label>Pièces</Label>
                <Input 
                  type="number"
                  value={formData.nb_pieces}
                onChange={(e) => setFormData({...formData, nb_pieces: e.target.value})}
                  placeholder="Nombre de pièces"
                />
              </div>
            </div>
            <div>
              <Label>Loyer mensuel (FCFA)</Label>
              <Input 
                type="number"
                value={formData.loyer_base}
                onChange={(e) => setFormData({...formData, loyer_base: e.target.value})}
                placeholder="Loyer mensuel"
              />
            </div>
            <div>
              <Label>Statut</Label>
              <select
                value={formData.statut}
                onChange={(e) => setFormData({...formData, statut: e.target.value})}
                className="flex h-10 w-full rounded-md border border-input bg-background px-3 py-2 text-sm ring-offset-background file:border-0 file:bg-transparent file:text-sm file:font-medium placeholder:text-muted-foreground focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2 disabled:cursor-not-allowed disabled:opacity-50"
              >
                <option value="DISPONIBLE">Disponible</option>
                <option value="OCCUPE">Occupé</option>
                <option value="TRAVAUX">En travaux</option>
                <option value="INDISPONIBLE">Indisponible</option>
              </select>
            </div>
          </div>
          <DialogFooter>
            <Button variant="outline" onClick={() => setIsCreateModalOpen(false)}>
              Annuler
            </Button>
            <Button onClick={handleCreate} disabled={!isFormValid()}>
              {isFormValid() ? 'Créer' : 'Formulaire incomplet'}
            </Button>
          </DialogFooter>
        </DialogContent>
      </Dialog>

      {/* Edit Modal */}
      <Dialog open={isEditModalOpen} onOpenChange={setIsEditModalOpen}>
        <DialogContent className="max-w-md max-h-[90vh] overflow-y-auto">
          <DialogHeader>
            <DialogTitle>Modifier le bien</DialogTitle>
            <DialogDescription>
              Modifiez les informations du bien {selectedBien?.reference}.
            </DialogDescription>
          </DialogHeader>
          <div className="space-y-4">
            <div>
              <Label>Référence</Label>
              <Input 
                value={formData.reference}
                onChange={(e) => setFormData({...formData, reference: e.target.value})}
                placeholder="Référence du bien"
              />
            </div>
            <div>
              <Label>Type de bien</Label>
              <select
                value={formData.type_bien}
                onChange={(e) => setFormData({...formData, type_bien: e.target.value})}
                className="flex h-10 w-full rounded-md border border-input bg-background px-3 py-2 text-sm ring-offset-background file:border-0 file:bg-transparent file:text-sm file:font-medium placeholder:text-muted-foreground focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2 disabled:cursor-not-allowed disabled:opacity-50"
              >
                <option value="">Sélectionner un type</option>
                <option value="APPARTEMENT">Appartement</option>
                <option value="MAISON">Maison</option>
                <option value="STUDIO">Studio</option>
                <option value="DUPLEX">Duplex</option>
                <option value="IMMEUBLE">Immeuble</option>
                <option value="VILLA">Villa</option>
              </select>
            </div>
            <div>
              <Label>Adresse</Label>
              <Input 
                value={formData.adresse}
                onChange={(e) => setFormData({...formData, adresse: e.target.value})}
                placeholder="Adresse complète"
              />
            </div>
            <div className="grid grid-cols-2 gap-4">
              <div>
                <Label>Surface (m²)</Label>
                <Input 
                  type="number"
                  value={formData.surface}
                  onChange={(e) => setFormData({...formData, surface: e.target.value})}
                  placeholder="Surface"
                />
              </div>
              <div>
                <Label>Pièces</Label>
                <Input 
                  type="number"
                  value={formData.nb_pieces}
                onChange={(e) => setFormData({...formData, nb_pieces: e.target.value})}
                  placeholder="Nombre de pièces"
                />
              </div>
            </div>
            <div>
              <Label>Loyer mensuel (FCFA)</Label>
              <Input 
                type="number"
                value={formData.loyer_base}
                onChange={(e) => setFormData({...formData, loyer_base: e.target.value})}
                placeholder="Loyer mensuel"
              />
            </div>
          </div>
          <DialogFooter>
            <Button variant="outline" onClick={() => setIsEditModalOpen(false)}>
              Annuler
            </Button>
            <Button onClick={handleUpdate}>
              Modifier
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
              Cette action est irréversible. Le bien {selectedBien?.reference} sera définitivement supprimé.
            </AlertDialogDescription>
          </AlertDialogHeader>
          <AlertDialogFooter>
            <AlertDialogCancel>Annuler</AlertDialogCancel>
            <AlertDialogAction onClick={confirmDelete} className="bg-destructive text-destructive-foreground">
              Supprimer
            </AlertDialogAction>
          </AlertDialogFooter>
        </AlertDialogContent>
      </AlertDialog>
    </div>
  );
}