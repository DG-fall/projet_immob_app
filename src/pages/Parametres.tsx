import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Switch } from "@/components/ui/switch";
import { Settings, Building2, User, Bell, Shield, Database } from "lucide-react";

export default function Parametres() {
  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex justify-between items-center">
        <div>
          <h1 className="text-3xl font-bold text-foreground">Paramètres</h1>
          <p className="text-muted-foreground">Configurez votre application</p>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Informations de l'Agence */}
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <Building2 className="h-5 w-5" />
              Informations de l'Agence
            </CardTitle>
            <CardDescription>Gérez les informations de base de votre agence</CardDescription>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="space-y-2">
              <Label htmlFor="nom-agence">Nom de l'agence</Label>
              <Input id="nom-agence" defaultValue="RealtivateSync" />
            </div>
            <div className="space-y-2">
              <Label htmlFor="adresse">Adresse</Label>
              <Input id="adresse" defaultValue="123 Avenue de la République, Dakar" />
            </div>
            <div className="grid grid-cols-2 gap-4">
              <div className="space-y-2">
                <Label htmlFor="telephone">Téléphone</Label>
                <Input id="telephone" defaultValue="+221 33 123 45 67" />
              </div>
              <div className="space-y-2">
                <Label htmlFor="email">Email</Label>
                <Input id="email" type="email" defaultValue="contact@realtivatesync.sn" />
              </div>
            </div>
            <div className="space-y-2">
              <Label htmlFor="taux-gerance">Taux de gérance par défaut (%)</Label>
              <Input id="taux-gerance" type="number" defaultValue="10" />
            </div>
            <Button className="w-full">Sauvegarder</Button>
          </CardContent>
        </Card>

        {/* Profil Utilisateur */}
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <User className="h-5 w-5" />
              Profil Utilisateur
            </CardTitle>
            <CardDescription>Gérez votre profil personnel</CardDescription>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="space-y-2">
              <Label htmlFor="nom-user">Nom complet</Label>
              <Input id="nom-user" defaultValue="Administrateur Principal" />
            </div>
            <div className="space-y-2">
              <Label htmlFor="email-user">Email</Label>
              <Input id="email-user" type="email" defaultValue="admin@realtivatesync.sn" />
            </div>
            <div className="space-y-2">
              <Label htmlFor="telephone-user">Téléphone</Label>
              <Input id="telephone-user" defaultValue="+221 77 123 45 67" />
            </div>
            <div className="space-y-2">
              <Label htmlFor="password">Nouveau mot de passe</Label>
              <Input id="password" type="password" placeholder="Laisser vide pour ne pas changer" />
            </div>
            <Button className="w-full">Mettre à jour</Button>
          </CardContent>
        </Card>

        {/* Notifications */}
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <Bell className="h-5 w-5" />
              Notifications
            </CardTitle>
            <CardDescription>Configurez vos préférences de notification</CardDescription>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="flex items-center justify-between">
              <div className="space-y-0.5">
                <Label>Notifications email</Label>
                <p className="text-sm text-muted-foreground">Recevoir les notifications par email</p>
              </div>
              <Switch defaultChecked />
            </div>
            <div className="flex items-center justify-between">
              <div className="space-y-0.5">
                <Label>Rappels de paiement</Label>
                <p className="text-sm text-muted-foreground">Notifications pour les échéances</p>
              </div>
              <Switch defaultChecked />
            </div>
            <div className="flex items-center justify-between">
              <div className="space-y-0.5">
                <Label>Rapports mensuels</Label>
                <p className="text-sm text-muted-foreground">Recevoir les rapports automatiques</p>
              </div>
              <Switch defaultChecked />
            </div>
            <div className="flex items-center justify-between">
              <div className="space-y-0.5">
                <Label>Alertes de maintenance</Label>
                <p className="text-sm text-muted-foreground">Notifications pour les entretiens</p>
              </div>
              <Switch />
            </div>
          </CardContent>
        </Card>

        {/* Sécurité */}
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <Shield className="h-5 w-5" />
              Sécurité
            </CardTitle>
            <CardDescription>Paramètres de sécurité et d'accès</CardDescription>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="flex items-center justify-between">
              <div className="space-y-0.5">
                <Label>Authentification à deux facteurs</Label>
                <p className="text-sm text-muted-foreground">Sécurité renforcée pour votre compte</p>
              </div>
              <Switch />
            </div>
            <div className="flex items-center justify-between">
              <div className="space-y-0.5">
                <Label>Déconnexion automatique</Label>
                <p className="text-sm text-muted-foreground">Après 30 minutes d'inactivité</p>
              </div>
              <Switch defaultChecked />
            </div>
            <div className="space-y-2">
              <Label>Sessions actives</Label>
              <div className="p-3 bg-muted rounded-lg">
                <p className="text-sm">Navigateur actuel - Dakar, Sénégal</p>
                <p className="text-xs text-muted-foreground">Dernière activité: Maintenant</p>
              </div>
            </div>
            <Button variant="outline" className="w-full">Voir toutes les sessions</Button>
          </CardContent>
        </Card>

        {/* Sauvegarde et Export */}
        <Card className="lg:col-span-2">
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <Database className="h-5 w-5" />
              Sauvegarde et Export
            </CardTitle>
            <CardDescription>Gérez vos données et sauvegardes</CardDescription>
          </CardHeader>
          <CardContent>
            <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
              <Card>
                <CardContent className="p-4 text-center">
                  <Database className="h-8 w-8 mx-auto mb-2 text-primary" />
                  <h3 className="font-semibold mb-2">Sauvegarde complète</h3>
                  <p className="text-sm text-muted-foreground mb-4">Exportez toutes vos données</p>
                  <Button variant="outline" size="sm">Télécharger</Button>
                </CardContent>
              </Card>
              <Card>
                <CardContent className="p-4 text-center">
                  <Settings className="h-8 w-8 mx-auto mb-2 text-primary" />
                  <h3 className="font-semibold mb-2">Configuration</h3>
                  <p className="text-sm text-muted-foreground mb-4">Exportez vos paramètres</p>
                  <Button variant="outline" size="sm">Exporter</Button>
                </CardContent>
              </Card>
              <Card>
                <CardContent className="p-4 text-center">
                  <Database className="h-8 w-8 mx-auto mb-2 text-primary" />
                  <h3 className="font-semibold mb-2">Restauration</h3>
                  <p className="text-sm text-muted-foreground mb-4">Importez une sauvegarde</p>
                  <Button variant="outline" size="sm">Importer</Button>
                </CardContent>
              </Card>
            </div>
            <div className="mt-6 p-4 bg-muted rounded-lg">
              <p className="text-sm font-medium mb-2">Dernière sauvegarde automatique</p>
              <p className="text-sm text-muted-foreground">Aujourd'hui à 03:00 - Sauvegarde réussie</p>
            </div>
          </CardContent>
        </Card>
      </div>
    </div>
  );
}