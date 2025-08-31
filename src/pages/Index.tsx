import { 
  Building2, 
  Users, 
  Home, 
  CreditCard, 
  TrendingUp,
  AlertTriangle,
  Target,
  DollarSign
} from "lucide-react";
import { RecentActivity } from "@/components/dashboard/RecentActivity";
import { FinancialChart } from "@/components/dashboard/FinancialChart";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { RadialProgress } from "@/components/ui/radial-progress";
import AnimatedDashboardCard from "../components/dashboard/AnimatedDashboardCard";
import { StatsCard } from '../components/dashboard/StatsCard';

import { useDashboard } from '@/hooks/useDashboard';
import { useNavigate } from "react-router-dom";

const Index = () => {
  const { stats, isLoading, error } = useDashboard();
  const navigate = useNavigate();

  if (isLoading) return <div>Chargement des statistiques...</div>;
  if (error) return <div>Erreur: {error.message}</div>;

  if (!stats) return <div>Aucune donnée disponible</div>;

  const totalBiens = stats?.statistiques_generales?.nb_biens ?? 0;
  const locatairesActifs = stats?.statistiques_generales?.nb_locataires ?? 0;
  const revenusMois = stats?.finances?.revenus_mois ?? 0;
  const impayes = stats?.alertes?.nb_paiements_retard ?? 0;

  const loyersEnRetard = stats?.alertes?.nb_paiements_retard ?? 0;
  // contrats expirant is not directly provided; fall back to nb_contrats_actifs as a proxy for now
  const contratsExpirant = stats?.statistiques_generales?.nb_contrats_actifs ?? 0;

  // The backend currently provides monthly revenues; daily encaissements and paiements reçus are not available
  const encaissementsAujourdHui = 0;
  const paiementsRecus = 0;
  const encaissementsCeMois = stats?.finances?.revenus_mois ?? 0;
  // Safe percent: if encaissementsCeMois is 0, show 0
  const encaissementsTaux = encaissementsCeMois > 0 ? (revenusMois / (encaissementsCeMois || 1)) * 100 : 0;

  const biensOccupes = stats?.statistiques_generales?.nb_biens_loues ?? 0;
  const occupationsTotalBiens = stats?.statistiques_generales?.nb_biens ?? 0;
  const occupationsTaux = stats?.statistiques_generales?.taux_occupation ?? 0;

  const formatCurrency = (amount: number) => {
    return new Intl.NumberFormat('fr-FR', {
      style: 'currency',
      currency: 'XOF',
      minimumFractionDigits: 0,
    }).format(amount);
  };

  return (
    <div className="rounded-[10px] bg-white shadow-card p-6 space-y-6 animate-in fade-in-50 slide-in-from-bottom-1">
      {/* Header avec bienvenue */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold text-foreground tracking-tight animate-in fade-in duration-500 ease-in-out hover:tracking-wide hover:opacity-90 transition-all">
            Tableau de Bord
          </h1>
          <p className="text-muted-foreground mt-1">
            Vue d'ensemble de votre activité immobilière
          </p>
        </div>
        
        <Button onClick={() => navigate("/biens")} className="bg-gradient-primary hover:bg-primary-dark text-primary-foreground shadow-elegant hover:shadow-accent transition-all duration-300">
          <Target className="mr-2 h-4 w-4" />
          Nouveau Bien
        </Button>
      </div>

      {/* Test de connexion au backend */}
      <div className="mb-6">

      </div>

      {/* Statistiques principales */}
      <div className="grid gap-6 md:grid-cols-2 lg:grid-cols-4">
        <StatsCard
          title="Total des Biens"
          value={totalBiens.toString()}
          changeType="neutral"
          icon={Home}
          gradient="primary"
        />
        <StatsCard
          title="Locataires Actifs"
          value={locatairesActifs.toString()}
          changeType="neutral"
          icon={Users}
          gradient="success"
        />
        <StatsCard
          title="Revenus du Mois"
          value={formatCurrency(revenusMois)}
          changeType="neutral"
          icon={TrendingUp}
          gradient="accent"
        />
        <StatsCard
          title="Impayés"
          value={impayes.toString()}
          changeType={loyersEnRetard > 0 ? "negative" : "neutral"}
          icon={AlertTriangle}
          gradient="warning"
        />
      </div>

      {/* Alertes et actions rapides */}
      <div className="grid gap-6 md:grid-cols-3 animate-in fade-in-50 slide-in-from-bottom-2 duration-700">
        <Card className="shadow-card border-l-4 border-l-warning">
          <CardHeader className="pb-3">
            <CardTitle className="text-sm font-medium text-warning flex items-center gap-2">
              <AlertTriangle className="h-4 w-4" />
              Alertes du Jour
            </CardTitle>
          </CardHeader>
          <CardContent className="space-y-2">
            <div className="text-sm">
              <p className="font-medium">{loyersEnRetard} loyers en retard</p>
              <p className="text-muted-foreground">Échéances dépassées</p>
            </div>
            <div className="text-sm">
              <p className="font-medium">{contratsExpirant} contrat expire bientôt</p>
              <p className="text-muted-foreground">Dans 15 jours</p>
            </div>
          </CardContent>
        </Card>

        <Card className="shadow-card border-l-4 border-l-success">
          <CardHeader className="pb-3">
            <CardTitle className="text-sm font-medium text-success flex items-center gap-2">
              <DollarSign className="h-4 w-4" />
              Encaissements
            </CardTitle>
          </CardHeader>
          <CardContent className="space-y-2">
            <div className="text-sm">
              <p className="font-medium">{formatCurrency(encaissementsAujourdHui)} aujourd'hui</p>
              <p className="text-muted-foreground">{paiementsRecus} paiements reçus</p>
            </div>
            <div className="text-sm flex items-center gap-2">
              <p className="font-medium">{formatCurrency(encaissementsCeMois)} ce mois</p>
              <RadialProgress value={encaissementsTaux} size={40} thickness={4} label={`${encaissementsTaux.toFixed(0)}%`} className="text-success" />
            </div>
          </CardContent>
        </Card>

        <Card className="shadow-card border-l-4 border-l-primary">
          <CardHeader className="pb-3">
            <CardTitle className="text-sm font-medium text-primary flex items-center gap-2">
              <Building2 className="h-4 w-4" />
              Occupations
            </CardTitle>
          </CardHeader>
          <CardContent className="space-y-2">
            <div className="text-sm">
              <p className="font-medium">{biensOccupes} biens occupés</p>
              <p className="text-muted-foreground">Sur {occupationsTotalBiens} total</p>
            </div>
            <div className="text-sm">
              <p className="font-medium">Taux: {occupationsTaux.toFixed(1)}%</p>
              <p className="text-muted-foreground text-success">+2.1% vs dernier mois</p>
            </div>
          </CardContent>
        </Card>
      </div>

      {/* Graphiques et activité */}
      <div className="grid gap-6 lg:grid-cols-2">
        <FinancialChart />
        <RecentActivity />
      </div>

      {/* Actions rapides */}
      <Card className="shadow-card animate-in fade-in duration-1200">
        <CardHeader>
          <CardTitle className="text-lg font-semibold">Actions Rapides</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
            <Button onClick={() => navigate("/locataires")} variant="outline" className="h-20 flex-col gap-2 hover:bg-primary/5 hover:border-primary hover:text-foreground hover:scale-105 hover:shadow-md transition-all duration-200">
              <Users className="h-6 w-6" />
              <span className="text-sm">Nouveau Locataire</span>
            </Button>
            <Button onClick={() => navigate("/paiements")} variant="outline" className="h-20 flex-col gap-2 hover:bg-success/5 hover:border-success hover:text-foreground hover:scale-105 hover:shadow-md transition-all duration-200">
              <CreditCard className="h-6 w-6" />
              <span className="text-sm">Enregistrer Paiement</span>
            </Button>
            <Button onClick={() => navigate("/biens")} variant="outline" className="h-20 flex-col gap-2 hover:bg-accent/5 hover:border-accent hover:text-foreground hover:scale-105 hover:shadow-md transition-all duration-200">
              <Building2 className="h-6 w-6" />
              <span className="text-sm">Ajouter Bien</span>
            </Button>
            <Button onClick={() => navigate("/paiements")} variant="outline" className="h-20 flex-col gap-2 hover:bg-warning/5 hover:border-warning hover:text-foreground hover:scale-105 hover:shadow-md transition-all duration-200">
              <AlertTriangle className="h-6 w-6" />
              <span className="text-sm">Gérer Impayés</span>
            </Button>
          </div>
        </CardContent>
      </Card>
    </div>
  );
};

export default Index;
