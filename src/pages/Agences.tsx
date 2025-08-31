import { Building2, Plus, Search, MoreHorizontal, Edit, Trash2, Loader2 } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuTrigger,
} from "@/components/ui/dropdown-menu";
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table";
import { useAgencies, useCreateAgency, useUpdateAgency, useDeleteAgency } from "@/hooks/useAgencies";
import { useState, useMemo } from "react";
import { ArrowUpDown } from "lucide-react";
import { Pagination, PaginationContent, PaginationItem, PaginationLink, PaginationNext, PaginationPrevious } from "@/components/ui/pagination";
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
} from "@/components/ui/dialog";
import {
  Form,
  FormControl,
  FormDescription,
  FormField,
  FormItem,
  FormLabel,
  FormMessage,
} from "@/components/ui/form";
import { Label } from "@/components/ui/label";
import { useToast } from "@/hooks/use-toast";
import { AlertDialog, AlertDialogAction, AlertDialogCancel, AlertDialogContent, AlertDialogDescription, AlertDialogFooter, AlertDialogHeader, AlertDialogTitle } from "@/components/ui/alert-dialog";

interface Agency {
  id: string;
  nom: string;
  adresse?: string;
  telephone?: string;
  email?: string;
  nbBiens?: number;
  nbLocataires?: number;
  tauxGeranceDefaut?: number;
  statut?: string;
}

export default function Agences() {
  const [searchTerm, setSearchTerm] = useState('');
  const [page, setPage] = useState(1);
  const [sortBy, setSortBy] = useState('nom');
  const [sortOrder, setSortOrder] = useState<'asc' | 'desc'>('asc');
  const [isCreateModalOpen, setIsCreateModalOpen] = useState(false);
  const [isEditModalOpen, setIsEditModalOpen] = useState(false);
  const [isDeleteDialogOpen, setIsDeleteDialogOpen] = useState(false);
  const [selectedAgency, setSelectedAgency] = useState<Agency | null>(null);
  const [formData, setFormData] = useState({
    nom: '',
    adresse: '',
    telephone: '',
    email: '',
  });
  
  const { data: agenciesData, isLoading, error } = useAgencies({
    page,
    limit: 10,
    search: searchTerm,
    sortBy,
    sortOrder,
  });
  
  const createAgency = useCreateAgency();
  const updateAgency = useUpdateAgency();
  const deleteAgency = useDeleteAgency();
  const { toast } = useToast();

  // local typed list
  const agenciesList = (agenciesData?.data ?? []) as unknown as Agency[];

  const handleSort = (column) => {
    if (sortBy === column) {
      setSortOrder(sortOrder === 'asc' ? 'desc' : 'asc');
    } else {
      setSortBy(column);
      setSortOrder('asc');
    }
    setPage(1);
  };

  const handleCreate = async () => {
    try {
      await createAgency.mutateAsync(formData);
      setIsCreateModalOpen(false);
      setFormData({ nom: '', adresse: '', telephone: '', email: '' });
      toast({
        title: "Succès",
        description: "L'agence a été créée avec succès.",
      });
    } catch (error) {
      toast({
        title: "Erreur",
        description: "Impossible de créer l'agence.",
        variant: "destructive",
      });
    }
  };

  const handleEdit = (agency: Agency) => {
    setSelectedAgency(agency);
    setFormData({
      nom: agency.nom,
      adresse: agency.adresse || '',
      telephone: agency.telephone || '',
      email: agency.email || '',
    });
    setIsEditModalOpen(true);
  };

  const handleUpdate = async () => {
    if (!selectedAgency) return;
    
    try {
      await updateAgency.mutateAsync({
        id: parseInt(selectedAgency.id),
        data: formData
      });
      setIsEditModalOpen(false);
      setSelectedAgency(null);
      setFormData({ nom: '', adresse: '', telephone: '', email: '' });
      toast({
        title: "Succès",
        description: "L'agence a été modifiée avec succès.",
      });
    } catch (error) {
      toast({
        title: "Erreur",
        description: "Impossible de modifier l'agence.",
        variant: "destructive",
      });
    }
  };

  const handleDelete = (agency: Agency) => {
    setSelectedAgency(agency);
    setIsDeleteDialogOpen(true);
  };

  const confirmDelete = async () => {
    if (!selectedAgency) return;
    
    try {
      await deleteAgency.mutateAsync(parseInt(selectedAgency.id));
      setIsDeleteDialogOpen(false);
      setSelectedAgency(null);
      toast({
        title: "Succès",
        description: "L'agence a été supprimée avec succès.",
      });
    } catch (error) {
      toast({
        title: "Erreur",
        description: "Impossible de supprimer l'agence.",
        variant: "destructive",
      });
    }
  };
  return (
    <div className="space-y-6 animate-in fade-in duration-300">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold text-foreground flex items-center gap-3">
            <Building2 className="h-8 w-8 text-primary" />
            Gestion des Agences
          </h1>
          <p className="text-muted-foreground mt-1">
            Gérez les agences immobilières du système
          </p>
        </div>
        
        <Button 
          className="bg-gradient-primary hover:bg-primary-dark text-primary-foreground shadow-elegant"
          onClick={() => setIsCreateModalOpen(true)}
        >
          <Plus className="mr-2 h-4 w-4" />
          Nouvelle Agence
        </Button>
      </div>

      {/* Statistiques rapides */}
      <div className="grid gap-4 md:grid-cols-4 animate-in fade-in slide-in-from-bottom duration-700">
        <Card className="shadow-card animate-in fade-in slide-in-from-bottom duration-900 bg-gradient-to-r from-blue-50 to-blue-100 hover:shadow-lg transition-shadow">
          <CardContent className="p-4">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-muted-foreground">Total Agences</p>
                <p className="text-2xl font-bold text-foreground">{agenciesData?.total ?? 0}</p>
              </div>
              <Building2 className="h-8 w-8 text-primary" />
            </div>
          </CardContent>
        </Card>
        
        <Card className="shadow-card animate-in fade-in slide-in-from-bottom duration-1100 bg-gradient-to-r from-green-50 to-green-100 hover:shadow-lg transition-shadow">
          <CardContent className="p-4">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-muted-foreground">Total Biens</p>
                <p className="text-2xl font-bold text-foreground">
                  {agenciesList.reduce((sum, agence) => sum + (agence.nbBiens || 0), 0)}
                </p>
              </div>
              <div className="h-8 w-8 bg-gradient-success rounded-lg flex items-center justify-center">
                <span className="text-white text-sm font-bold">🏠</span>
              </div>
            </div>
          </CardContent>
        </Card>
        
        <Card className="shadow-card animate-in fade-in slide-in-from-bottom duration-1100 bg-gradient-to-r from-purple-50 to-purple-100 hover:shadow-lg transition-shadow">
          <CardContent className="p-4">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-muted-foreground">Total Locataires</p>
                <p className="text-2xl font-bold text-foreground">
                  {agenciesList.reduce((sum, agence) => sum + (agence.nbLocataires || 0), 0)}
                </p>
              </div>
              <div className="h-8 w-8 bg-gradient-accent rounded-lg flex items-center justify-center">
                <span className="text-white text-sm font-bold">👥</span>
              </div>
            </div>
          </CardContent>
        </Card>
        
        <Card className="shadow-card animate-in fade-in slide-in-from-bottom duration-1100 bg-gradient-to-r from-yellow-50 to-yellow-100 hover:shadow-lg transition-shadow">
          <CardContent className="p-4">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-muted-foreground">Taux Moyen</p>
                <p className="text-2xl font-bold text-foreground">
                  {(() => {
                    const count = agenciesList.length;
                    if (!count) return '0%';
                    const sum = agenciesList.reduce((s, a) => s + (a.tauxGeranceDefaut || 0), 0);
                    return `${(sum / count).toFixed(1)}%`;
                  })()}
                </p>
              </div>
              <div className="h-8 w-8 bg-gradient-primary rounded-lg flex items-center justify-center">
                <span className="text-white text-sm font-bold">📊</span>
              </div>
            </div>
          </CardContent>
        </Card>
      </div>

      {/* Filtres et recherche */}
      <Card className="shadow-card">
        <CardHeader>
          <CardTitle>Rechercher et Filtrer</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="flex gap-4">
            <div className="relative flex-1">
              <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 h-4 w-4 text-muted-foreground" />
              <Input 
                placeholder="Rechercher par nom, ville ou email..." 
                className="pl-10"
                value={searchTerm}
                onChange={(e) => setSearchTerm(e.target.value)}
              />
            </div>
            <Button variant="outline">
              Filtrer
            </Button>
          </div>
        </CardContent>
      </Card>

      {/* Tableau des agences */}
      <Card className="shadow-card">
        <CardHeader>
          <CardTitle>Liste des Agences</CardTitle>
        </CardHeader>
        <CardContent>
          <Table>
            <TableHeader>
              <TableRow>
                <TableHead className="cursor-pointer" onClick={() => handleSort('nom')}>
  Agence {sortBy === 'nom' && <span>({sortOrder})</span>}
  <ArrowUpDown className="ml-2 h-4 w-4 inline" />
</TableHead>
<TableHead>Contact</TableHead>
<TableHead className="text-center">Biens</TableHead>
<TableHead className="text-center">Locataires</TableHead>
<TableHead className="text-center">Taux Gérance</TableHead>
<TableHead className="text-center">Statut</TableHead>
<TableHead className="text-center">Actions</TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {isLoading ? (
                <TableRow>
                  <TableCell colSpan={7} className="text-center py-10 text-muted-foreground">
                    <div className="flex items-center justify-center gap-2">
                      <Loader2 className="h-4 w-4 animate-spin" /> Chargement...
                    </div>
                  </TableCell>
                </TableRow>
              ) : error ? (
                <TableRow>
                  <TableCell colSpan={7} className="text-center py-8 text-destructive">
                    Une erreur est survenue lors du chargement des agences.
                  </TableCell>
                </TableRow>
              ) : (
                agenciesList.map((agence) => (
                  <TableRow key={agence.id} className="hover:bg-muted/50 transition-colors duration-200 hover:shadow-md transition-colors">
                    <TableCell>
                      <div>
                        <p className="font-medium text-foreground">{(agence as Agency).nom}</p>
                        <p className="text-sm text-muted-foreground">{agence.adresse}</p>
                      </div>
                    </TableCell>
                    <TableCell>
                      <div>
                        <p className="text-sm">{agence.telephone}</p>
                        <p className="text-sm text-muted-foreground">{agence.email}</p>
                      </div>
                    </TableCell>
                    <TableCell className="text-center">
                      <Badge variant="outline" className="bg-primary/10 text-primary border-primary">
                        {agence.nbBiens ?? 0}
                      </Badge>
                    </TableCell>
                    <TableCell className="text-center">
                      <Badge variant="outline" className="bg-success/10 text-success border-success">
                        {agence.nbLocataires ?? 0}
                      </Badge>
                    </TableCell>
                    <TableCell className="text-center">
                      <span className="font-medium">{agence.tauxGeranceDefaut ?? 0}%</span>
                    </TableCell>
                    <TableCell className="text-center">
                      <Badge 
                        variant={agence.statut === "ACTIF" ? "default" : "secondary"}
                        className={agence.statut === "ACTIF" ? "bg-success text-success-foreground" : ""}
                      >
                        {agence.statut}
                      </Badge>
                    </TableCell>
                    <TableCell className="text-center">
                      <DropdownMenu>
                        <DropdownMenuTrigger asChild>
                          <Button variant="ghost" size="icon">
                            <MoreHorizontal className="h-4 w-4" />
                          </Button>
                        </DropdownMenuTrigger>
                        <DropdownMenuContent align="end" className="bg-popover">
                          <DropdownMenuItem className="cursor-pointer" onClick={() => handleEdit(agence)}>
                            <Edit className="mr-2 h-4 w-4" />
                            Modifier
                          </DropdownMenuItem>
                          <DropdownMenuItem className="cursor-pointer text-destructive" onClick={() => handleDelete(agence)}>
                            <Trash2 className="mr-2 h-4 w-4" />
                            Supprimer
                          </DropdownMenuItem>
                        </DropdownMenuContent>
                      </DropdownMenu>
                    </TableCell>
                  </TableRow>
                ))
              )}
            </TableBody>
          </Table>
          {agenciesData && (
            <Pagination className="mt-4">
              <PaginationContent>
                <PaginationItem>
  <PaginationPrevious href="#" onClick={(e) => { e.preventDefault(); if (page > 1) setPage(p => p - 1); }} className={page === 1 ? 'pointer-events-none opacity-50' : ''} />
</PaginationItem>
                <PaginationItem>
                  <PaginationLink isActive>{page}</PaginationLink>
                </PaginationItem>
                <PaginationItem>
  <PaginationNext href="#" onClick={(e) => { e.preventDefault(); if (page < agenciesData.totalPages) setPage(p => p + 1); }} className={page >= agenciesData.totalPages ? 'pointer-events-none opacity-50' : ''} />
</PaginationItem>
              </PaginationContent>
            </Pagination>
          )}
        </CardContent>
      </Card>

      {/* Modal de création */}
      <Dialog open={isCreateModalOpen} onOpenChange={setIsCreateModalOpen}>
        <DialogContent className="sm:max-w-[500px] max-h-[90vh] overflow-y-auto">
          <DialogHeader>
            <DialogTitle>Créer une nouvelle agence</DialogTitle>
            <DialogDescription>
              Remplissez les informations de la nouvelle agence.
            </DialogDescription>
          </DialogHeader>
          <div className="grid gap-4 py-4">
            <div className="grid gap-2">
              <Label htmlFor="nom">Nom de l'agence</Label>
              <Input
                id="nom"
                value={formData.nom}
                onChange={(e) => setFormData({ ...formData, nom: e.target.value })}
                placeholder="Entrez le nom de l'agence"
              />
            </div>
            <div className="grid gap-2">
              <Label htmlFor="adresse">Adresse</Label>
              <Input
                id="adresse"
                value={formData.adresse}
                onChange={(e) => setFormData({ ...formData, adresse: e.target.value })}
                placeholder="Entrez l'adresse"
              />
            </div>
            <div className="grid gap-2">
              <Label htmlFor="telephone">Téléphone</Label>
              <Input
                id="telephone"
                value={formData.telephone}
                onChange={(e) => setFormData({ ...formData, telephone: e.target.value })}
                placeholder="Entrez le numéro de téléphone"
              />
            </div>
            <div className="grid gap-2">
              <Label htmlFor="email">Email</Label>
              <Input
                id="email"
                type="email"
                value={formData.email}
                onChange={(e) => setFormData({ ...formData, email: e.target.value })}
                placeholder="Entrez l'email"
              />
            </div>
          </div>
          <DialogFooter>
            <Button variant="outline" onClick={() => setIsCreateModalOpen(false)}>
              Annuler
            </Button>
            <Button 
              onClick={handleCreate} 
              disabled={createAgency.isPending || !formData.nom}
            >
              {createAgency.isPending ? <Loader2 className="h-4 w-4 animate-spin" /> : "Créer"}
            </Button>
          </DialogFooter>
        </DialogContent>
      </Dialog>

      {/* Modal de modification */}
      <Dialog open={isEditModalOpen} onOpenChange={setIsEditModalOpen}>
        <DialogContent className="sm:max-w-[500px] max-h-[90vh] overflow-y-auto">
          <DialogHeader>
            <DialogTitle>Modifier l'agence</DialogTitle>
            <DialogDescription>
              Modifiez les informations de l'agence.
            </DialogDescription>
          </DialogHeader>
          <div className="grid gap-4 py-4">
            <div className="grid gap-2">
              <Label htmlFor="edit-nom">Nom de l'agence</Label>
              <Input
                id="edit-nom"
                value={formData.nom}
                onChange={(e) => setFormData({ ...formData, nom: e.target.value })}
                placeholder="Entrez le nom de l'agence"
              />
            </div>
            <div className="grid gap-2">
              <Label htmlFor="edit-adresse">Adresse</Label>
              <Input
                id="edit-adresse"
                value={formData.adresse}
                onChange={(e) => setFormData({ ...formData, adresse: e.target.value })}
                placeholder="Entrez l'adresse"
              />
            </div>
            <div className="grid gap-2">
              <Label htmlFor="edit-telephone">Téléphone</Label>
              <Input
                id="edit-telephone"
                value={formData.telephone}
                onChange={(e) => setFormData({ ...formData, telephone: e.target.value })}
                placeholder="Entrez le numéro de téléphone"
              />
            </div>
            <div className="grid gap-2">
              <Label htmlFor="edit-email">Email</Label>
              <Input
                id="edit-email"
                type="email"
                value={formData.email}
                onChange={(e) => setFormData({ ...formData, email: e.target.value })}
                placeholder="Entrez l'email"
              />
            </div>
          </div>
          <DialogFooter>
            <Button variant="outline" onClick={() => setIsEditModalOpen(false)}>
              Annuler
            </Button>
            <Button 
              onClick={handleUpdate} 
              disabled={updateAgency.isPending || !formData.nom}
            >
              {updateAgency.isPending ? <Loader2 className="h-4 w-4 animate-spin" /> : "Modifier"}
            </Button>
          </DialogFooter>
        </DialogContent>
      </Dialog>

      {/* Dialog de suppression */}
      <AlertDialog open={isDeleteDialogOpen} onOpenChange={setIsDeleteDialogOpen}>
        <AlertDialogContent>
          <AlertDialogHeader>
            <AlertDialogTitle>Êtes-vous sûr ?</AlertDialogTitle>
            <AlertDialogDescription>
              Cette action est irréversible. L'agence "{selectedAgency?.nom}" sera définitivement supprimée.
            </AlertDialogDescription>
          </AlertDialogHeader>
          <AlertDialogFooter>
            <AlertDialogCancel>Annuler</AlertDialogCancel>
            <AlertDialogAction 
              onClick={confirmDelete}
              disabled={deleteAgency.isPending}
              className="bg-destructive text-destructive-foreground hover:bg-destructive/90"
            >
              {deleteAgency.isPending ? <Loader2 className="h-4 w-4 animate-spin" /> : "Supprimer"}
            </AlertDialogAction>
          </AlertDialogFooter>
        </AlertDialogContent>
      </AlertDialog>
    </div>
  );
}