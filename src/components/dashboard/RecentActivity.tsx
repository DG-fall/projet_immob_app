import { Badge } from "@/components/ui/badge";
import { Avatar, AvatarFallback } from "@/components/ui/avatar";
import { formatDistanceToNow } from "date-fns";
import { fr } from "date-fns/locale";
import {
  Card,
  CardContent,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";

interface Activity {
  id: string;
  type: "payment" | "contract" | "maintenance" | "document";
  title: string;
  description: string;
  timestamp: Date;
  user: string;
  status: "success" | "pending" | "error";
}



const statusConfig = {
  success: { color: "bg-success", label: "Terminé" },
  pending: { color: "bg-warning", label: "En cours" },
  error: { color: "bg-destructive", label: "Erreur" }
};

const typeConfig = {
  payment: { color: "text-success", icon: "💰" },
  contract: { color: "text-primary", icon: "📄" },
  maintenance: { color: "text-warning", icon: "🔧" },
  document: { color: "text-accent", icon: "📋" }
};

export function RecentActivity() {
  return (
    <Card className="shadow-card animate-in fade-in-50 slide-in-from-bottom-2">
      <CardHeader>
        <CardTitle className="text-lg font-semibold flex items-center gap-2">
          📊 Activité Récente
        </CardTitle>
      </CardHeader>
      <CardContent className="space-y-4">
        <p className="text-center text-muted-foreground">Activity data will be displayed here.</p>
      </CardContent>
    </Card>
  );
}