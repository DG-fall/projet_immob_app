import { useState, useMemo } from "react";
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Badge } from "@/components/ui/badge";
import { Label } from "@/components/ui/label";
import { Dialog, DialogContent, DialogDescription, DialogFooter, DialogHeader, DialogTitle } from "@/components/ui/dialog";
import { AlertDialog, AlertDialogAction, AlertDialogCancel, AlertDialogContent, AlertDialogDescription, AlertDialogFooter, AlertDialogHeader, AlertDialogTitle } from "@/components/ui/alert-dialog";
import { Table, TableHeader, TableBody, TableRow, TableHead, TableCell } from "@/components/ui/table";
import { Search, Plus, Receipt, Wrench, Zap, Droplets, Edit, Trash2, Eye, Loader2 } from "lucide-react";
import { useToast } from "@/hooks/use-toast";
import { useQueryClient } from "@tanstack/react-query";
import { useDepenses, useCreateDepense, useUpdateDepense, useDeleteDepense } from "@/hooks/useDepenses";
import { useBiens } from "@/hooks/useBiens";
import type { Depense as DepenseType, TypeDepense, DepenseFilters } from "@/types";

type SortKey = "dateDepense" | "montant" | "typeDepense" | "statut";

/**
 * Composant Depenses - Gère l'affichage et la gestion des dépenses.
 * 
 * Changements récents :
 * - Correction du problème d'affichage en alignant les services API avec ceux de Biens et Locataires.
 * - Amélioration de la compatibilité mobile avec overflow-x-auto.
 * - Ajout d'attributs ARIA pour l'accessibilité.
 * - Optimisations des performances via React Query dans useDepenses.ts.
 */
export default function Depenses() {
  const [filters] = useState<DepenseFilters>({ page: 1, limit: 50 });
  const { data, isLoading, error, refetch } = useDepenses(filters);
  const depensesList: DepenseType[] = data?.data || [];
  const { data: biensData } = useBiens({});
  const biensList = Array.isArray(biensData?.data) ? biensData.data : [];

  const [currentPage, setCurrentPage] = useState(1);
  const [sortBy, setSortBy] = useState<SortKey>("dateDepense");
  const [sortOrder, setSortOrder] = useState<"asc" | "desc">("desc");
  const itemsPerPage = 10;

  const { toast } = useToast();
  const queryClient = useQueryClient();
  const createDepense = useCreateDepense();
  const updateDepense = useUpdateDepense();
  const deleteDepense = useDeleteDepense();

  const [isCreateModalOpen, setIsCreateModalOpen] = useState(false);
  const [isEditModalOpen, setIsEditModalOpen] = useState(false);
  const [isDeleteDialogOpen, setIsDeleteDialogOpen] = useState(false);
  const [selectedDepense, setSelectedDepense] = useState<DepenseType | null>(null);

  const [formData, setFormData] = useState({
    bienId: "",
    type: "REPARATION",
    montant: "",
    dateDepense: "",
    description: "",
    fournisseur: "",
    statut: "En attente",
    notes: "",
  });

  const totalDepensesMois = useMemo(() => {
    const now = new Date();
    return depensesList.reduce((sum, d) => {
      const date = (d as any)?.dateDepense ? new Date((d as any).dateDepense) : null;
      if (date && date.getMonth() === now.getMonth() && date.getFullYear() === now.getFullYear()) {
        return sum + ((d as any)?.montant || 0);
      }
      return sum;
    }, 0);
  }, [depensesList]);

  const depensesValidees = depensesList.filter(d => String((d as any).statut || "").toUpperCase().includes("VALID")).length;
  const enAttente = depensesList.filter(d => String((d as any).statut || "").toUpperCase().includes("ATTENT")).length;
  const pourcentageReparations = depensesList.length
    ? Math.round((depensesList.filter(d => String((d as any).typeDepense || "").toUpperCase().includes("REPAR")).length / depensesList.length) * 100)
    : 0;

  const sortedDepenses = useMemo(() => {
   const list = [...depensesList];
   list.sort((a, b) => {
     let valA: any = (a as any)[sortBy];
     let valB: any = (b as any)[sortBy];
     if (sortBy === "dateDepense") {
       valA = valA ? new Date(valA).getTime() : 0;
       valB = valB ? new Date(valB).getTime() : 0;
     } else if (sortBy === "montant") {
       valA = parseFloat(valA ?? "0");
       valB = parseFloat(valB ?? "0");
     } else {
       valA = (valA ?? "").toString().toUpperCase();
       valB = (valB ?? "").toString().toUpperCase();
     }
     if (valA < valB) return sortOrder === "asc" ? -1 : 1;
     if (valA > valB) return sortOrder === "asc" ? 1 : -1;
     return 0;
   });
   return list;
  }, [depensesList, sortBy, sortOrder]);

  const totalPages = Math.ceil(sortedDepenses.length / itemsPerPage) || 1;
  const paginatedDepenses = sortedDepenses.slice((currentPage - 1) * itemsPerPage, currentPage * itemsPerPage);

  const getStatutColor = (statut?: string) => {
    const s = String(statut || "").toUpperCase();
    if (s.includes("VALID")) return "bg-success/10 text-success border border-success/20";
    if (s.includes("ATTENT")) return "bg-warning/10 text-warning border border-warning/20";
    if (s.includes("ANNU") || s.includes("REJET")) return "bg-destructive/10 text-destructive border border-destructive/20";
    return "bg-muted text-muted-foreground";
  };
  const getTypeIcon = (type?: string) => {
    const t = String(type || "").toUpperCase();
    if (t.includes("REPAR")) return <Wrench className="h-4 w-4" />;
    if (t.includes("ELECT") || t.includes("ELEC")) return <Zap className="h-4 w-4" />;
    if (t.includes("PLOMB")) return <Droplets className="h-4 w-4" />;
    return <Receipt className="h-4 w-4" />;
  };

  const handleCreate = () => {
    const payload = {
      bienId: parseInt(formData.bienId || "0", 10),
      typeDepense: formData.type as TypeDepense,
      montant: parseFloat(formData.montant || "0"),
      dateDepense: formData.dateDepense,
      description: formData.description,
      fournisseur: formData.fournisseur,
      notes: formData.notes,
    };
    createDepense.mutate(payload as any, {
      onSuccess: () => {
        toast({ title: "Dépense créée avec succès" });
        queryClient.invalidateQueries({ queryKey: ["depenses"] });
        setIsCreateModalOpen(false);
        setFormData({ bienId: "", type: "REPARATION", montant: "", dateDepense: "", description: "", fournisseur: "", statut: "En attente", notes: "" });
        refetch();
      },
      onError: (err: any) => {
        toast({ title: "Erreur", description: err?.response?.data?.message || "Erreur lors de la création", variant: "destructive" });
      },
    });
  };

  const handleEdit = (depense: DepenseType) => {
    setSelectedDepense(depense);
    setFormData({
      bienId: ((depense as any)?.bienId ?? (depense as any)?.bien?.id ?? "").toString(),
      type: (depense as any)?.typeDepense || "REPARATION",
      montant: ((depense as any)?.montant ?? "").toString(),
      dateDepense: (depense as any)?.dateDepense ? String((depense as any).dateDepense).split("T")[0] : "",
      description: (depense as any)?.description || "",
      fournisseur: (depense as any)?.fournisseur || "",
      statut: (depense as any)?.statut || "En attente",
      notes: (depense as any)?.factureUrl || "",
    });
    setIsEditModalOpen(true);
  };

  const handleUpdate = () => {
    if (!selectedDepense) return;
    const id = (selectedDepense as any).id as number;
    const payload = {
      bienId: parseInt(formData.bienId || "0", 10),
      typeDepense: formData.type as TypeDepense,
      montant: parseFloat(formData.montant || "0"),
      dateDepense: formData.dateDepense,
      description: formData.description,
      fournisseur: formData.fournisseur,
      factureUrl: formData.notes,
    };
    updateDepense.mutate({ id, data: payload as any } as any, {
      onSuccess: () => {
        toast({ title: "Dépense modifiée" });
        queryClient.invalidateQueries({ queryKey: ["depenses"] });
        setIsEditModalOpen(false);
        setSelectedDepense(null);
        refetch();
      },
      onError: (err: any) => {
        toast({ title: "Erreur", description: err?.response?.data?.message || "Erreur lors de la modification", variant: "destructive" });
      },
    });
  };

  const handleDelete = (depense: DepenseType) => {
    setSelectedDepense(depense);
    setIsDeleteDialogOpen(true);
  };

  const confirmDelete = () => {
    if (!selectedDepense) return;
    deleteDepense.mutate((selectedDepense as any).id as number, {
      onSuccess: () => {
        toast({ title: "Dépense supprimée" });
        queryClient.invalidateQueries({ queryKey: ["depenses"] });
        setIsDeleteDialogOpen(false);
        setSelectedDepense(null);
        refetch();
      },
      onError: (err: any) => {
        toast({ title: "Erreur", description: err?.response?.data?.message || "Erreur lors de la suppression", variant: "destructive" });
      },
    });
  };

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold text-foreground">Gestion des Dépenses</h1>
          <p className="text-muted-foreground">Suivez et gérez facilement les frais liés à vos biens</p>
        </div>
        <Button className="bg-gradient-primary hover:bg-gradient-primary/90" onClick={() => setIsCreateModalOpen(true)}>
          <Plus className="h-4 w-4 mr-2" />
          Nouvelle Dépense
        </Button>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <Card>
          <CardContent className="p-6">
            <div className="flex items-center space-x-2">
              <div className="h-8 w-8 rounded-full bg-primary/10 flex items-center justify-center">
                <Receipt className="h-4 w-4 text-primary" />
              </div>
              <div>
                <p className="text-2xl font-bold">{totalDepensesMois.toLocaleString()} FCFA</p>
                <p className="text-sm text-muted-foreground">Dépenses ce mois</p>
              </div>
            </div>
          </CardContent>
        </Card>
        <Card>
          <CardContent className="p-6">
            <div className="flex items-center space-x-2">
              <div className="h-8 w-8 rounded-full bg-success/10 flex items-center justify-center">
                <Receipt className="h-4 w-4 text-success" />
              </div>
              <div>
                <p className="text-2xl font-bold">{depensesValidees}</p>
                <p className="text-sm text-muted-foreground">Dépenses validées</p>
              </div>
            </div>
          </CardContent>
        </Card>
        <Card>
          <CardContent className="p-6">
            <div className="flex items-center space-x-2">
              <div className="h-8 w-8 rounded-full bg-warning/10 flex items-center justify-center">
                <Receipt className="h-4 w-4 text-warning" />
              </div>
              <div>
                <p className="text-2xl font-bold">{enAttente}</p>
                <p className="text-sm text-muted-foreground">En attente</p>
              </div>
            </div>
          </CardContent>
        </Card>
        <Card>
          <CardContent className="p-6">
            <div className="flex items-center space-x-2">
              <div className="h-8 w-8 rounded-full bg-blue-50 flex items-center justify-center">
                <Wrench className="h-4 w-4 text-blue-600" />
              </div>
              <div>
                <p className="text-2xl font-bold">{pourcentageReparations}%</p>
                <p className="text-sm text-muted-foreground">Réparations</p>
              </div>
            </div>
          </CardContent>
        </Card>
      </div>

      <Card>
        <CardHeader>
          <CardTitle>Rechercher une dépense</CardTitle>
          <CardDescription>Filtrer et rechercher dans vos dépenses</CardDescription>
        </CardHeader>
        <CardContent>
          <div className="flex gap-4">
            <div className="relative flex-1">
              <Search className="absolute left-3 top-3 h-4 w-4 text-muted-foreground" />
              <Input placeholder="Rechercher par numéro, bien, fournisseur..." className="pl-10" />
            </div>
            <Button variant="outline" onClick={() => setCurrentPage(1)}>Rafraîchir</Button>
          </div>
        </CardContent>
      </Card>

      <div className="rounded-md border overflow-x-auto">
        <Table aria-label="Tableau des dépenses" className="min-w-[1000px]">
          <TableHeader role="rowgroup">
            <TableRow role="row">
              <TableHead onClick={() => { setSortBy("dateDepense"); setSortOrder(sortOrder === "asc" ? "desc" : "asc"); }} className="cursor-pointer hidden sm:table-cell">Date</TableHead>
              <TableHead role="columnheader">Référence</TableHead>
              <TableHead className="hidden lg:table-cell">Bien</TableHead>
              <TableHead onClick={() => { setSortBy("typeDepense"); setSortOrder(sortOrder === "asc" ? "desc" : "asc"); }} className="cursor-pointer hidden md:table-cell">Type</TableHead>
              <TableHead onClick={() => { setSortBy("montant"); setSortOrder(sortOrder === "asc" ? "desc" : "asc"); }} className="cursor-pointer">Montant</TableHead>
              <TableHead>Statut</TableHead>
              <TableHead>Actions</TableHead>
            </TableRow>
          </TableHeader>
          <TableBody role="rowgroup">
            {isLoading ? (
              <TableRow>
                <TableCell colSpan={7}><div className="flex items-center gap-2 text-muted-foreground"><Loader2 className="h-4 w-4 animate-spin" /> Chargement...</div></TableCell>
              </TableRow>
            ) : error ? (
              <TableRow>
                <TableCell colSpan={7} className="text-destructive">Erreur de chargement des dépenses</TableCell>
              </TableRow>
            ) : paginatedDepenses.length === 0 ? (
              <TableRow>
                <TableCell colSpan={7} className="text-muted-foreground">Aucune dépense trouvée.</TableCell>
              </TableRow>
            ) : (
              paginatedDepenses.map((depense) => (
                <TableRow key={(depense as any).id} role="row">
                  <TableCell role="cell" className="hidden sm:table-cell">{(depense as any)?.dateDepense ? new Date((depense as any).dateDepense).toLocaleDateString("fr-FR") : "-"}</TableCell>
                  <TableCell>{(depense as any).numero || `Dépense #${(depense as any).id}`}</TableCell>
                  <TableCell className="hidden lg:table-cell">{(depense as any)?.bien?.adresse || (depense as any)?.bien?.reference || "-"}</TableCell>
                  <TableCell className="hidden md:table-cell"><div className="flex items-center gap-2">{getTypeIcon((depense as any)?.typeDepense)}<span>{(depense as any)?.typeDepense}</span></div></TableCell>
                  <TableCell>{(((depense as any).montant) ?? 0).toLocaleString()} FCFA</TableCell>
                  <TableCell><Badge className={getStatutColor((depense as any)?.statut)}>{(depense as any)?.statut || "-"}</Badge></TableCell>
                  <TableCell>
                    <div className="flex gap-2">
                      <Button variant="ghost" size="sm" onClick={() => {}} aria-label="Voir la dépense"><Eye className="h-4 w-4" /></Button>
                      <Button variant="ghost" size="sm" onClick={() => handleEdit(depense)} aria-label="Modifier la dépense"><Edit className="h-4 w-4" /></Button>
                      <Button variant="ghost" size="sm" onClick={() => handleDelete(depense)} aria-label="Supprimer la dépense"><Trash2 className="h-4 w-4 text-red-500" /></Button>
                    </div>
                  </TableCell>
                </TableRow>
              ))
            )}
          </TableBody>
        </Table>
      </div>

      <div className="flex items-center justify-end space-x-2 py-4">
        <Button variant="outline" size="sm" onClick={() => setCurrentPage(prev => Math.max(prev - 1, 1))} disabled={currentPage === 1}>Précédent</Button>
        <span>Page {currentPage} sur {totalPages}</span>
        <Button variant="outline" size="sm" onClick={() => setCurrentPage(prev => Math.min(prev + 1, totalPages))} disabled={currentPage === totalPages}>Suivant</Button>
      </div>

      <Dialog open={isCreateModalOpen} onOpenChange={setIsCreateModalOpen}>
        <DialogContent className="sm:max-w-[625px]">
          <DialogHeader>
            <DialogTitle>Créer une nouvelle dépense</DialogTitle>
            <DialogDescription>Remplissez les informations ci-dessous.</DialogDescription>
          </DialogHeader>
          <div className="grid gap-4 py-4">
            <div className="grid grid-cols-4 items-center gap-4">
              <Label htmlFor="bienId" className="text-right">Bien</Label>
              <select id="bienId" value={formData.bienId} onChange={(e) => setFormData({ ...formData, bienId: e.target.value })} className="col-span-3 p-2 border rounded">
                <option value="">Sélectionnez</option>
                {biensList.map((bien: any) => <option key={bien.id} value={bien.id}>{bien.reference} - {bien.adresse}</option>)}
              </select>
            </div>
            <div className="grid grid-cols-4 items-center gap-4">
              <Label htmlFor="type" className="text-right">Type</Label>
              <select id="type" value={formData.type} onChange={(e) => setFormData({ ...formData, type: e.target.value })} className="col-span-3 p-2 border rounded">
                <option value="REPARATION">Réparation</option>
                <option value="ENTRETIEN">Entretien</option>
                <option value="TAXE">Taxe</option>
                <option value="ASSURANCE">Assurance</option>
                <option value="AUTRE">Autre</option>
              </select>
            </div>
            <div className="grid grid-cols-4 items-center gap-4">
              <Label htmlFor="montant" className="text-right">Montant</Label>
              <Input id="montant" type="number" value={formData.montant} onChange={(e) => setFormData({ ...formData, montant: e.target.value })} className="col-span-3" />
            </div>
            <div className="grid grid-cols-4 items-center gap-4">
              <Label htmlFor="dateDepense" className="text-right">Date</Label>
              <Input id="dateDepense" type="date" value={formData.dateDepense} onChange={(e) => setFormData({ ...formData, dateDepense: e.target.value })} className="col-span-3" />
            </div>
            <div className="grid grid-cols-4 items-center gap-4">
              <Label htmlFor="description" className="text-right">Description</Label>
              <Input id="description" value={formData.description} onChange={(e) => setFormData({ ...formData, description: e.target.value })} className="col-span-3" />
            </div>
            <div className="grid grid-cols-4 items-center gap-4">
              <Label htmlFor="fournisseur" className="text-right">Fournisseur</Label>
              <Input id="fournisseur" value={formData.fournisseur} onChange={(e) => setFormData({ ...formData, fournisseur: e.target.value })} className="col-span-3" />
            </div>
            <div className="grid grid-cols-4 items-center gap-4">
              <Label htmlFor="notes" className="text-right">Notes</Label>
              <Input id="notes" value={formData.notes} onChange={(e) => setFormData({ ...formData, notes: e.target.value })} className="col-span-3" />
            </div>
          </div>
          <DialogFooter>
            <Button variant="outline" onClick={() => setIsCreateModalOpen(false)}>Annuler</Button>
            <Button onClick={handleCreate} disabled={createDepense.isPending}>{createDepense.isPending ? <Loader2 className="mr-2 h-4 w-4 animate-spin" /> : "Créer"}</Button>
          </DialogFooter>
        </DialogContent>
      </Dialog>

      <Dialog open={isEditModalOpen} onOpenChange={setIsEditModalOpen}>
        <DialogContent className="sm:max-w-[625px]">
          <DialogHeader>
            <DialogTitle>Modifier la dépense</DialogTitle>
            <DialogDescription>Modifiez les informations ci-dessous.</DialogDescription>
          </DialogHeader>
          <div className="grid gap-4 py-4">
            <div className="grid grid-cols-4 items-center gap-4">
              <Label htmlFor="edit-bienId" className="text-right">Bien</Label>
              <select id="edit-bienId" value={formData.bienId} onChange={(e) => setFormData({ ...formData, bienId: e.target.value })} className="col-span-3 p-2 border rounded">
                <option value="">Sélectionnez</option>
                {biensList.map((bien: any) => <option key={bien.id} value={bien.id}>{bien.reference} - {bien.adresse}</option>)}
              </select>
            </div>
            <div className="grid grid-cols-4 items-center gap-4">
              <Label htmlFor="edit-type" className="text-right">Type</Label>
              <select id="edit-type" value={formData.type} onChange={(e) => setFormData({ ...formData, type: e.target.value })} className="col-span-3 p-2 border rounded">
                <option value="REPARATION">Réparation</option>
                <option value="ENTRETIEN">Entretien</option>
                <option value="TAXE">Taxe</option>
                <option value="ASSURANCE">Assurance</option>
                <option value="AUTRE">Autre</option>
              </select>
            </div>
            <div className="grid grid-cols-4 items-center gap-4">
              <Label htmlFor="edit-montant" className="text-right">Montant</Label>
              <Input id="edit-montant" type="number" value={formData.montant} onChange={(e) => setFormData({ ...formData, montant: e.target.value })} className="col-span-3" />
            </div>
            <div className="grid grid-cols-4 items-center gap-4">
              <Label htmlFor="edit-dateDepense" className="text-right">Date</Label>
              <Input id="edit-dateDepense" type="date" value={formData.dateDepense} onChange={(e) => setFormData({ ...formData, dateDepense: e.target.value })} className="col-span-3" />
            </div>
            <div className="grid grid-cols-4 items-center gap-4">
              <Label htmlFor="edit-description" className="text-right">Description</Label>
              <Input id="edit-description" value={formData.description} onChange={(e) => setFormData({ ...formData, description: e.target.value })} className="col-span-3" />
            </div>
            <div className="grid grid-cols-4 items-center gap-4">
              <Label htmlFor="edit-fournisseur" className="text-right">Fournisseur</Label>
              <Input id="edit-fournisseur" value={formData.fournisseur} onChange={(e) => setFormData({ ...formData, fournisseur: e.target.value })} className="col-span-3" />
            </div>
            <div className="grid grid-cols-4 items-center gap-4">
              <Label htmlFor="edit-notes" className="text-right">Notes</Label>
              <Input id="edit-notes" value={formData.notes} onChange={(e) => setFormData({ ...formData, notes: e.target.value })} className="col-span-3" />
            </div>
          </div>
          <DialogFooter>
            <Button variant="outline" onClick={() => setIsEditModalOpen(false)}>Annuler</Button>
            <Button onClick={handleUpdate} disabled={updateDepense.isPending}>{updateDepense.isPending ? <Loader2 className="mr-2 h-4 w-4 animate-spin" /> : "Modifier"}</Button>
          </DialogFooter>
        </DialogContent>
      </Dialog>

      <AlertDialog open={isDeleteDialogOpen} onOpenChange={setIsDeleteDialogOpen}>
        <AlertDialogContent>
          <AlertDialogHeader>
            <AlertDialogTitle>Êtes-vous sûr ?</AlertDialogTitle>
            <AlertDialogDescription>Cette action est irréversible. La dépense sera définitivement supprimée.</AlertDialogDescription>
          </AlertDialogHeader>
          <AlertDialogFooter>
            <AlertDialogCancel>Annuler</AlertDialogCancel>
            <AlertDialogAction onClick={confirmDelete} disabled={deleteDepense.isPending} className="bg-red-600 hover:bg-red-700">
              {deleteDepense.isPending && <Loader2 className="h-4 w-4 animate-spin mr-2" />}
              Supprimer
            </AlertDialogAction>
          </AlertDialogFooter>
        </AlertDialogContent>
      </AlertDialog>
    </div>
  );
}
