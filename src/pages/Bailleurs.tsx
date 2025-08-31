import { Users, Plus, Search, MoreHorizontal, Edit, Trash2, Eye, Loader2 } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Avatar, AvatarFallback } from "@/components/ui/avatar";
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
import { useLandlords, useCreateLandlord, useUpdateLandlord, useDeleteLandlord } from "@/hooks/useLandlords";
import { useState, useMemo, useEffect } from "react";
import { ArrowUpDown } from "lucide-react";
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
import { useToast } from "@/components/ui/use-toast";

interface Landlord {
  id: number;
  prenom?: string | null;
  nom: string;
  telephone?: string | null;
  email?: string | null;
  adresse?: string | null;
  dateCreation?: string | null;
  nbBiens?: number;
  tauxGerance?: number;
  revenusMensuels?: number;
  statut?: string;
  profession?: string | null;
  typePersonne?: string;
  iban?: string | null;
  banque?: string | null;
  notes?: string | null;
}

export default function Bailleurs() {
  const [searchInput, setSearchInput] = useState("");
  const [debouncedSearch, setDebouncedSearch] = useState("");
  const [currentPage, setCurrentPage] = useState(1);

  const [sortBy, setSortBy] = useState('nom');
  const [sortOrder, setSortOrder] = useState<'asc' | 'desc'>('asc');

  // Modal states
  const [isCreateModalOpen, setIsCreateModalOpen] = useState(false);
  const [isEditModalOpen, setIsEditModalOpen] = useState(false);
  const [isDeleteDialogOpen, setIsDeleteDialogOpen] = useState(false);
  const [isViewModalOpen, setIsViewModalOpen] = useState(false);
  const [selectedLandlord, setSelectedLandlord] = useState<Landlord | null>(null);

  // Form data state
  const [formData, setFormData] = useState({
    nom: '',
    prenom: '',
    telephone: '',
    email: '',
    adresse: '',
    tauxGerance: 0,
    statut: 'ACTIF',
    notes: ''
  });

  // Initialize mutation hooks
  const { toast } = useToast();
  const createLandlord = useCreateLandlord();
  const updateLandlord = useUpdateLandlord();
  const deleteLandlord = useDeleteLandlord();

  useEffect(() => {
    const timer = setTimeout(() => {
      setDebouncedSearch(searchInput);
      setCurrentPage(1);
    }, 500);

    return () => clearTimeout(timer);
  }, [searchInput]);

  const { data: landlordsData, isLoading, error } = useLandlords({
    page: currentPage,
    limit: 10,
    search: debouncedSearch,
    sortBy,
    sortOrder,
  });

  // Ensure we work with a strongly typed array to avoid `any` casts
  const landlordsList: Landlord[] = useMemo(() => (landlordsData?.data as Landlord[]) ?? [], [landlordsData]);

  const sortedData = useMemo(() => {
    return landlordsList;
  }, [landlordsList]);

  const paginatedData = sortedData;

  const formatCurrency = (amount: number) => {
    return new Intl.NumberFormat('fr-FR', {
      style: 'currency',
      currency: 'XOF',
      minimumFractionDigits: 0,
    }).format(amount);
  };

  const getInitials = (prenom: string | undefined, nom: string) => {
    const p = (prenom?.[0] ?? '').toUpperCase();
    const n = (nom?.[0] ?? '').toUpperCase();
    return `${p}${n}` || "B";
  };

  const handleCreate = () => {
    const dataToSend = {
      ...formData,
      taux_gerance: formData.tauxGerance, // Convertir en snake_case pour le backend
    };
    // Supprimer la version camelCase si nécessaire, ou laisser le backend l'ignorer
    delete dataToSend.tauxGerance;

    createLandlord.mutate(dataToSend, {
      onSuccess: () => {
        toast({ title: "Bailleur créé avec succès" });
        setIsCreateModalOpen(false);
        setFormData({
          nom: '',
          prenom: '',
          telephone: '',
          email: '',
          adresse: '',
          tauxGerance: 0,
          statut: 'ACTIF',
          notes: ''
        });
      },
      onError: (error: unknown) => {
        const msg = (error as Error)?.message || String(error);
        toast({ title: "Erreur", description: msg, variant: "destructive" });
      }
    });
  };

  const handleEdit = (landlord: Landlord) => {
    setSelectedLandlord(landlord);
    setFormData({
      nom: landlord.nom,
      prenom: landlord.prenom || '',
      telephone: landlord.telephone || '',
      email: landlord.email || '',
      adresse: landlord.adresse || '',
      tauxGerance: landlord.tauxGerance || 0,
      statut: landlord.statut || 'ACTIF',
      notes: landlord.notes || ''
    });
    setIsEditModalOpen(true);
  };

  const handleUpdate = () => {
    if (!selectedLandlord) return;
    
    updateLandlord.mutate({
      id: selectedLandlord.id,
      data: formData
    }, {
      onSuccess: () => {
        toast({ title: "Bailleur modifié avec succès" });
        setIsEditModalOpen(false);
        setSelectedLandlord(null);
      },
      onError: (error: unknown) => {
        const msg = (error as Error)?.message || String(error);
        toast({ title: "Erreur", description: msg, variant: "destructive" });
      }
    });
  };

  const handleDelete = (landlord: Landlord) => {
    setSelectedLandlord(landlord);
    setIsDeleteDialogOpen(true);
  };

  const confirmDelete = () => {
    if (!selectedLandlord) return;
    
    deleteLandlord.mutate(selectedLandlord.id, {
      onSuccess: () => {
        toast({ title: "Bailleur supprimé avec succès" });
        setIsDeleteDialogOpen(false);
        setSelectedLandlord(null);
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
      <div className="flex items-center justify-between animate-in fade-in slide-in-from-bottom duration-500">
        <div>
          <h1 className="text-3xl font-bold text-foreground flex items-center gap-3">
            <Users className="h-8 w-8 text-primary" />
            Gestion des Bailleurs
          </h1>
          <p className="text-muted-foreground mt-1">
            Gérez vos propriétaires et leurs biens immobiliers
          </p>
        </div>
        
        <Button 
          className="bg-gradient-primary hover:bg-primary-dark text-primary-foreground shadow-elegant"
          onClick={() => setIsCreateModalOpen(true)}
        >
          <Plus className="mr-2 h-4 w-4" />
          Nouveau Bailleur
        </Button>
      </div>

      {/* Statistiques rapides */}
      <div className="grid gap-4 md:grid-cols-4 animate-in fade-in slide-in-from-bottom duration-700">
        <Card className="shadow-card animate-in fade-in slide-in-from-bottom duration-900 bg-gradient-to-r from-blue-50 to-blue-100 hover:shadow-lg transition-shadow">
          <CardContent className="p-4">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-muted-foreground">Total Bailleurs</p>
                <p className="text-2xl font-bold text-foreground">{landlordsData?.total ?? 0}</p>
              </div>
              <Users className="h-8 w-8 text-primary hover:scale-110 transition-transform" />
            </div>
          </CardContent>
        </Card>
        
        <Card className="shadow-card animate-in fade-in slide-in-from-bottom duration-1100 bg-gradient-to-r from-green-50 to-green-100 hover:shadow-lg transition-shadow">
          <CardContent className="p-4">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-muted-foreground">Bailleurs Actifs</p>
                <p className="text-2xl font-bold text-success">
                  {landlordsList.filter(b => b.statut === "ACTIF").length ?? 0}
                </p>
              </div>
              <div className="h-8 w-8 bg-gradient-success rounded-lg flex items-center justify-center hover:scale-110 transition-transform">
                <span className="text-white text-sm font-bold">✓</span>
              </div>
            </div>
          </CardContent>
        </Card>
        
        <Card className="shadow-card animate-in fade-in slide-in-from-bottom duration-1300 bg-gradient-to-r from-purple-50 to-purple-100 hover:shadow-lg transition-shadow">
          <CardContent className="p-4">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-muted-foreground">Total Biens</p>
                <p className="text-2xl font-bold text-foreground">
                  {landlordsList.reduce((sum, b) => sum + (b.nbBiens ?? 0), 0) ?? 0}
                </p>
              </div>
              <div className="h-8 w-8 bg-gradient-accent rounded-lg flex items-center justify-center hover:scale-110 transition-transform">
                <span className="text-white text-sm font-bold">🏠</span>
              </div>
            </div>
          </CardContent>
        </Card>
        
        <Card className="shadow-card animate-in fade-in slide-in-from-bottom duration-1500 bg-gradient-to-r from-yellow-50 to-yellow-100 hover:shadow-lg transition-shadow">
          <CardContent className="p-4">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-muted-foreground">Revenus Totaux</p>
                <p className="text-2xl font-bold text-foreground">
                  {formatCurrency((landlordsList.reduce((sum, b) => sum + (b.revenusMensuels ?? 0), 0) ?? 0))}
                </p>
              </div>
              <div className="h-8 w-8 bg-gradient-primary rounded-lg flex items-center justify-center hover:scale-110 transition-transform">
                <span className="text-white text-sm font-bold">💰</span>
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
                placeholder="Rechercher par nom, téléphone ou email..."
                className="pl-10 pr-10"
                value={searchInput}
                onChange={(e) => setSearchInput(e.target.value)}
              />
              {searchInput && (
                <button
                  onClick={() => {
                    setSearchInput("");
                    setDebouncedSearch("");
                    setCurrentPage(1);
                  }}
                  className="absolute right-3 top-1/2 -translate-y-1/2 text-sm text-muted-foreground hover:text-foreground"
                  aria-label="Effacer la recherche"
                >
                  ×
                </button>
              )}
              {isLoading && (
                <Loader2 className="absolute right-10 top-1/2 -translate-y-1/2 h-4 w-4 animate-spin text-muted-foreground" />
              )}
            </div>
            <Button variant="outline">
              Filtrer par statut
            </Button>
            <Button variant="outline">
              Exporter
            </Button>
          </div>
        </CardContent>
      </Card>

      {/* Tableau des bailleurs */}
      <Card className="shadow-card">
        <CardHeader>
          <CardTitle>Liste des Bailleurs</CardTitle>
        </CardHeader>
        <CardContent>
          {error && (
            <div className="mb-4 text-destructive">Erreur de chargement des bailleurs.</div>
          )}
          <Table className="min-w-[900px]">
            <TableHeader>
              <TableRow>
                <TableHead className="cursor-pointer" onClick={() => {
                  setSortBy('nom');
                  setSortOrder(sortOrder === 'asc' ? 'desc' : 'asc');
                }}>
                  Bailleur <ArrowUpDown className="ml-2 h-4 w-4 inline" />
                </TableHead>
                <TableHead className="hidden md:table-cell">Contact</TableHead>
                <TableHead className="hidden sm:table-cell text-center">Biens</TableHead>
                <TableHead className="hidden lg:table-cell text-center cursor-pointer" onClick={() => {
                  setSortBy('tauxGerance');
                  setSortOrder(sortOrder === 'asc' ? 'desc' : 'asc');
                }}>
                  Taux Gérance <ArrowUpDown className="ml-2 h-4 w-4 inline" />
                </TableHead>
                <TableHead className="hidden xl:table-cell text-right cursor-pointer" onClick={() => {
                  setSortBy('revenusMensuels');
                  setSortOrder(sortOrder === 'asc' ? 'desc' : 'asc');
                }}>
                  Revenus Mensuels <ArrowUpDown className="ml-2 h-4 w-4 inline" />
                </TableHead>
                <TableHead className="hidden md:table-cell text-center">Statut</TableHead>
                <TableHead className="text-center">Actions</TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {isLoading && (
                <TableRow>
                  <TableCell colSpan={7} className="text-center py-10">
                    <div className="flex items-center justify-center gap-2 text-muted-foreground">
                      <Loader2 className="h-5 w-5 animate-spin" />
                      Chargement des bailleurs...
                    </div>
                  </TableCell>
                </TableRow>
              )}
              {!isLoading && (!landlordsData?.data || landlordsData.data.length === 0) && (
                <TableRow className="hover:bg-gray-50 transition-colors duration-200">
                  <TableCell colSpan={7} className="text-center py-10 text-muted-foreground">
                    Aucun bailleur trouvé
                  </TableCell>
                </TableRow>
              )}
              {!isLoading && paginatedData.map((bailleur) => (
                <TableRow key={bailleur.id} className="hover:bg-muted/50 transition-colors duration-200 hover:shadow-md cursor-pointer hover:scale-[1.01] transform transition-all duration-200">
                  <TableCell>
                    <div className="flex items-center gap-3">
                      <Avatar className="h-10 w-10">
                        <AvatarFallback className="bg-gradient-primary text-primary-foreground font-medium">
                          {getInitials(bailleur.prenom, bailleur.nom)}
                        </AvatarFallback>
                      </Avatar>
                      <div>
                        <p className="font-medium text-foreground">
                          {bailleur.prenom} {bailleur.nom}
                        </p>
                        <p className="text-sm text-muted-foreground">
                          Depuis {new Date(bailleur.dateCreation).toLocaleDateString('fr-FR')}
                        </p>
                      </div>
                    </div>
                  </TableCell>
                  <TableCell className="hidden md:table-cell">
                    <div>
                      <p className="text-sm">{bailleur.telephone || '-'}</p>
                      <p className="text-sm text-muted-foreground">{bailleur.email || '-'}</p>
                    </div>
                  </TableCell>
                  <TableCell className="hidden sm:table-cell text-center">
                    <Badge variant="outline" className="bg-primary/10 text-primary border-primary">
                      {(bailleur.nbBiens ?? 0)} {(bailleur.nbBiens ?? 0) > 1 ? 'biens' : 'bien'}
                    </Badge>
                  </TableCell>
                  <TableCell className="hidden lg:table-cell text-center">
                    <span className="font-medium">{bailleur.tauxGerance}%</span>
                  </TableCell>
                  <TableCell className="hidden xl:table-cell text-right">
                    <div>
                      <p className="font-medium">{formatCurrency(bailleur.revenusMensuels ?? 0)}</p>
                      {(bailleur.revenusMensuels ?? 0) > 0 && (
                        <p className="text-xs text-muted-foreground">
                          Gérance: {formatCurrency(((bailleur.revenusMensuels ?? 0) * bailleur.tauxGerance) / 100)}
                        </p>
                      )}
                    </div>
                  </TableCell>
                  <TableCell className="hidden md:table-cell text-center">
                    <Badge 
                      variant={bailleur.statut === "ACTIF" ? "default" : "secondary"}
                      className={bailleur.statut === "ACTIF" ? "bg-success text-success-foreground" : "bg-muted text-muted-foreground"}
                    >
                      {bailleur.statut}
                    </Badge>
                  </TableCell>
                  <TableCell className="text-center">
                    <DropdownMenu>
                      <DropdownMenuTrigger asChild>
                        <Button variant="ghost" size="icon" className="hover:bg-muted">
                          <MoreHorizontal className="h-4 w-4" />
                        </Button>
                      </DropdownMenuTrigger>
                      <DropdownMenuContent align="end" className="bg-popover">
                        <DropdownMenuItem onClick={() => { setSelectedLandlord(bailleur); setIsViewModalOpen(true); }} className="cursor-pointer hover:bg-blue-50 hover:text-blue-600 transition-colors duration-200">
                          <Eye className="mr-2 h-4 w-4" />
                          Voir détails
                        </DropdownMenuItem>
                        <DropdownMenuItem onClick={() => handleEdit(bailleur)} className="cursor-pointer hover:bg-yellow-50 hover:text-yellow-600 transition-colors duration-200">
                          <Edit className="mr-2 h-4 w-4" />
                          Modifier
                        </DropdownMenuItem>
                        <DropdownMenuItem onClick={() => handleDelete(bailleur)} className="cursor-pointer text-destructive hover:bg-red-50 hover:text-red-600 transition-colors duration-200">
                          <Trash2 className="mr-2 h-4 w-4" />
                          Supprimer
                        </DropdownMenuItem>
                      </DropdownMenuContent>
                    </DropdownMenu>
                  </TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>
          <div className="flex items-center justify-between mt-4">
              <div className="text-sm text-muted-foreground">
                Page {currentPage} sur {landlordsData?.totalPages ?? 1} • Total: {landlordsData?.total ?? 0}
              </div>
              <div className="flex items-center gap-2">
                <Button
                  variant="outline"
                  onClick={() => setCurrentPage((p) => Math.max(1, p - 1))}
                  disabled={currentPage <= 1 || isLoading}
                  className="hover:bg-primary hover:text-primary-foreground transition-all duration-200 hover:scale-105"
                >
                  Précédent
                </Button>
                <Button
                  variant="outline"
                  onClick={() => setCurrentPage((p) => p + 1)}
                  disabled={isLoading || currentPage >= (landlordsData?.totalPages ?? 1)}
                  className="hover:bg-primary hover:text-primary-foreground transition-all duration-200 hover:scale-105"
                >
                  Suivant
                </Button>
              </div>
          </div>
        </CardContent>
      </Card>

      {/* View Modal */}
      <Dialog open={isViewModalOpen} onOpenChange={setIsViewModalOpen}>
        <DialogContent className="sm:max-w-[500px] max-h-[90vh] overflow-y-auto">
          <DialogHeader>
            <DialogTitle>Détails du bailleur</DialogTitle>
            <DialogDescription>
              Consultez les informations du bailleur sélectionné.
            </DialogDescription>
          </DialogHeader>
          <div className="space-y-4">
            <div className="grid grid-cols-2 gap-4">
              <div className="col-span-2">
                <Label>Nom complet</Label>
                <div className="mt-1 font-medium text-foreground">{selectedLandlord?.prenom} {selectedLandlord?.nom}</div>
              </div>
              <div>
                <Label>Téléphone</Label>
                <div className="mt-1 text-muted-foreground">{selectedLandlord?.telephone || '-'}</div>
              </div>
              <div>
                <Label>Email</Label>
                <div className="mt-1 text-muted-foreground">{selectedLandlord?.email || '-'}</div>
              </div>
              <div className="col-span-2">
                <Label>Adresse</Label>
                <div className="mt-1 text-muted-foreground">{selectedLandlord?.adresse || '-'}</div>
              </div>
              <div>
                <Label>Statut</Label>
                <div className="mt-1">
                  <Badge
                    variant={selectedLandlord?.statut === "ACTIF" ? "default" : "secondary"}
                    className={selectedLandlord?.statut === "ACTIF" ? "bg-success text-success-foreground" : "bg-muted text-muted-foreground"}
                  >
                    {selectedLandlord?.statut}
                  </Badge>
                </div>
              </div>
              <div>
                <Label>Taux de gérance</Label>
                <div className="mt-1">{selectedLandlord?.tauxGerance ?? 0}%</div>
              </div>
              <div>
                <Label>Nombre de biens</Label>
                <div className="mt-1">{selectedLandlord?.nbBiens ?? 0}</div>
              </div>
              <div>
                <Label>Revenus mensuels</Label>
                <div className="mt-1 font-semibold text-primary">{formatCurrency(selectedLandlord?.revenusMensuels ?? 0)}</div>
              </div>
              <div>
                <Label>Banque</Label>
                <div className="mt-1 text-muted-foreground">{selectedLandlord?.banque || '-'}</div>
              </div>
              <div>
                <Label>IBAN</Label>
                <div className="mt-1 text-muted-foreground">{selectedLandlord?.iban || '-'}</div>
              </div>
              <div className="col-span-2">
                <Label>Notes</Label>
                <div className="mt-1 text-muted-foreground">{selectedLandlord?.notes || '-'}</div>
              </div>
              <div className="col-span-2">
                <Label>Date de création</Label>
                <div className="mt-1 text-muted-foreground">
                  {selectedLandlord?.dateCreation ? new Date(selectedLandlord.dateCreation as string).toLocaleDateString('fr-FR') : '-'}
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
        <DialogContent className="sm:max-w-[425px] max-h-[90vh] overflow-y-auto">
          <DialogHeader>
            <DialogTitle>Créer un nouveau bailleur</DialogTitle>
            <DialogDescription>
              Ajoutez un nouveau propriétaire à votre portefeuille.
            </DialogDescription>
          </DialogHeader>
          <div className="space-y-4">
            <div>
              <Label>Nom *</Label>
              <Input 
                value={formData.nom}
                onChange={(e) => setFormData({...formData, nom: e.target.value})}
                placeholder="Nom du bailleur"
              />
            </div>
            <div>
              <Label>Prénom</Label>
              <Input 
                value={formData.prenom}
                onChange={(e) => setFormData({...formData, prenom: e.target.value})}
                placeholder="Prénom du bailleur"
              />
            </div>
            <div>
              <Label>Téléphone</Label>
              <Input 
                value={formData.telephone}
                onChange={(e) => setFormData({...formData, telephone: e.target.value})}
                placeholder="Numéro de téléphone"
              />
            </div>
            <div>
              <Label>Email</Label>
              <Input 
                type="email"
                value={formData.email}
                onChange={(e) => setFormData({...formData, email: e.target.value})}
                placeholder="Adresse email"
              />
            </div>
            <div>
              <Label>Adresse</Label>
              <Input 
                value={formData.adresse}
                onChange={(e) => setFormData({...formData, adresse: e.target.value})}
                placeholder="Adresse du bailleur"
              />
            </div>
            <div>
              <Label>Taux de gérance (%)</Label>
              <Input 
                type="number"
                step="0.1"
                value={formData.tauxGerance}
                onChange={(e) => setFormData({...formData, tauxGerance: parseFloat(e.target.value) || 0})}
                placeholder="Taux de gérance"
              />
            </div>
            <div>
              <Label>Statut</Label>
              <select 
                value={formData.statut}
                onChange={(e) => setFormData({...formData, statut: e.target.value})}
                className="w-full p-2 border rounded-md"
              >
                <option value="ACTIF">Actif</option>
                <option value="INACTIF">Inactif</option>
              </select>
            </div>
            <div>
              <Label>Notes</Label>
              <Input 
                value={formData.notes}
                onChange={(e) => setFormData({...formData, notes: e.target.value})}
                placeholder="Notes complémentaires"
              />
            </div>
          </div>
          <DialogFooter>
            <Button variant="outline" onClick={() => setIsCreateModalOpen(false)}>
              Annuler
            </Button>
            <Button onClick={handleCreate} disabled={createLandlord.isPending || !formData.nom}>
              {createLandlord.isPending ? <Loader2 className="h-4 w-4 animate-spin" /> : 'Créer'}
            </Button>
          </DialogFooter>
        </DialogContent>
      </Dialog>

      {/* Edit Modal */}
      <Dialog open={isEditModalOpen} onOpenChange={setIsEditModalOpen}>
        <DialogContent className="sm:max-w-[425px] max-h-[90vh] overflow-y-auto">
          <DialogHeader>
            <DialogTitle>Modifier le bailleur</DialogTitle>
            <DialogDescription>
              Modifiez les informations du bailleur {selectedLandlord?.nom} {selectedLandlord?.prenom}.
            </DialogDescription>
          </DialogHeader>
          <div className="space-y-4">
            <div>
              <Label>Nom *</Label>
              <Input 
                value={formData.nom}
                onChange={(e) => setFormData({...formData, nom: e.target.value})}
                placeholder="Nom du bailleur"
              />
            </div>
            <div>
              <Label>Prénom</Label>
              <Input 
                value={formData.prenom}
                onChange={(e) => setFormData({...formData, prenom: e.target.value})}
                placeholder="Prénom du bailleur"
              />
            </div>
            <div>
              <Label>Téléphone</Label>
              <Input 
                value={formData.telephone}
                onChange={(e) => setFormData({...formData, telephone: e.target.value})}
                placeholder="Numéro de téléphone"
              />
            </div>
            <div>
              <Label>Email</Label>
              <Input 
                type="email"
                value={formData.email}
                onChange={(e) => setFormData({...formData, email: e.target.value})}
                placeholder="Adresse email"
              />
            </div>
            <div>
              <Label>Adresse</Label>
              <Input 
                value={formData.adresse}
                onChange={(e) => setFormData({...formData, adresse: e.target.value})}
                placeholder="Adresse du bailleur"
              />
            </div>
            <div>
              <Label>Taux de gérance (%)</Label>
              <Input 
                type="number"
                step="0.1"
                value={formData.tauxGerance}
                onChange={(e) => setFormData({...formData, tauxGerance: parseFloat(e.target.value) || 0})}
                placeholder="Taux de gérance"
              />
            </div>
            <div>
              <Label>Statut</Label>
              <select 
                value={formData.statut}
                onChange={(e) => setFormData({...formData, statut: e.target.value})}
                className="w-full p-2 border rounded-md"
              >
                <option value="ACTIF">Actif</option>
                <option value="INACTIF">Inactif</option>
              </select>
            </div>
            <div>
              <Label>Notes</Label>
              <Input 
                value={formData.notes}
                onChange={(e) => setFormData({...formData, notes: e.target.value})}
                placeholder="Notes complémentaires"
              />
            </div>
          </div>
          <DialogFooter>
            <Button variant="outline" onClick={() => setIsEditModalOpen(false)}>
              Annuler
            </Button>
            <Button onClick={handleUpdate} disabled={updateLandlord.isPending || !formData.nom}>
              {updateLandlord.isPending ? <Loader2 className="h-4 w-4 animate-spin" /> : 'Modifier'}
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
              Cette action est irréversible. Le bailleur {selectedLandlord?.nom} {selectedLandlord?.prenom} sera définitivement supprimé.
            </AlertDialogDescription>
          </AlertDialogHeader>
          <AlertDialogFooter>
            <AlertDialogCancel>Annuler</AlertDialogCancel>
            <AlertDialogAction onClick={confirmDelete} className="bg-destructive text-destructive-foreground" disabled={deleteLandlord.isPending}>
              {deleteLandlord.isPending ? <Loader2 className="h-4 w-4 animate-spin" /> : 'Supprimer'}
            </AlertDialogAction>
          </AlertDialogFooter>
        </AlertDialogContent>
      </AlertDialog>
    </div>
  );
}