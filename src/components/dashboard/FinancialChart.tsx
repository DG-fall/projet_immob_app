import React from "react";
import {
  ChartContainer,
  ChartTooltip,
  ChartTooltipContent,
  ChartLegend,
  ChartLegendContent,
} from "@/components/ui/chart";
import {
  Card,
  CardContent,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";
import {
  AreaChart,
  Area,
  CartesianGrid,
  XAxis,
  YAxis,
}
from "recharts";

import { useDashboard } from '@/hooks/useDashboard';

// Données mockées pour le graphique




const chartConfig = {
  loyers: {
    label: "Loyers",
    color: "hsl(var(--success))",
  },
  depenses: {
    label: "Dépenses",
    color: "hsl(var(--destructive))",
  },
  revenus: {
    label: "Revenus",
    color: "hsl(var(--primary))",
  },
} as const;

const formatCurrency = (amount: number) =>
  new Intl.NumberFormat("fr-FR", {
    style: "currency",
    currency: "XOF",
    minimumFractionDigits: 0,
  }).format(amount);

export function FinancialChart() {
    const { stats } = useDashboard();
  const revenusMois = stats?.finances?.revenus_mois || 0;
  const depensesMois = stats?.finances?.depenses_mois || 0;
  const beneficeMois = stats?.finances?.benefice_mois || 0;

  // For now, we'll use a simplified approach for the chart data
  // If historical data is needed, the API needs to provide it.
  const chartData = [
    { month: 'Current', loyers: revenusMois, depenses: depensesMois, revenus: revenusMois }
  ];

  const maxValue = Math.max(revenusMois, depensesMois, beneficeMois);

  return (
    <Card className="shadow-card animate-in fade-in-50 slide-in-from-bottom-2">
      <CardHeader>
        <CardTitle className="text-lg font-semibold flex items-center justify-between">
          <span className="flex items-center gap-2">
            <span className="text-muted-foreground">📈</span>
            <span>Évolution Financière</span>
          </span>
          <div className="text-right">
            <span className="text-sm text-muted-foreground block">Revenus (dernier mois)</span>
            <span className="text-lg font-bold text-primary">
              {formatCurrency(revenusMois)}
            </span>
          </div>
        </CardTitle>
      </CardHeader>
      <CardContent>
                <ChartContainer config={chartConfig} className="w-full h-[300px]">
          <AreaChart data={chartData} margin={{ left: 12, right: 12, top: 8, bottom: 8 }}>
            <defs>
              <linearGradient id="fillRevenus" x1="0" y1="0" x2="0" y2="1">
                <stop offset="5%" stopColor="hsl(var(--primary))" stopOpacity={0.3} />
                <stop offset="95%" stopColor="hsl(var(--primary))" stopOpacity={0} />
              </linearGradient>
              <linearGradient id="fillLoyers" x1="0" y1="0" x2="0" y2="1">
                <stop offset="5%" stopColor="hsl(var(--success))" stopOpacity={0.25} />
                <stop offset="95%" stopColor="hsl(var(--success))" stopOpacity={0} />
              </linearGradient>
              <linearGradient id="fillDepenses" x1="0" y1="0" x2="0" y2="1">
                <stop offset="5%" stopColor="hsl(var(--destructive))" stopOpacity={0.25} />
                <stop offset="95%" stopColor="hsl(var(--destructive))" stopOpacity={0} />
              </linearGradient>
            </defs>
            <CartesianGrid strokeDasharray="3 3" className="stroke-muted" />
            <XAxis dataKey="month" tickLine={false} axisLine={false} tickMargin={8} />
            <YAxis
              tickFormatter={(v) => `${Math.round((v as number) / 1000)}k`}
              tickLine={false}
              axisLine={false}
              width={40}
            />

            <ChartTooltip
              content={<ChartTooltipContent labelKey="label" />}
              formatter={(value: number, name: string) => [
                formatCurrency(value),
                chartConfig[name as keyof typeof chartConfig]?.label || name,
              ]}
            />

            <Area
              type="monotone"
              dataKey="revenus"
              stroke="hsl(var(--primary))"
              fill="url(#fillRevenus)"
              strokeWidth={2.5}
              dot={{ r: 2 }}
              activeDot={{ r: 4 }}
              isAnimationActive
            />
            <Area
              type="monotone"
              dataKey="loyers"
              stroke="hsl(var(--success))"
              fill="url(#fillLoyers)"
              strokeWidth={2}
              dot={false}
              isAnimationActive
            />
            <Area
              type="monotone"
              dataKey="depenses"
              stroke="hsl(var(--destructive))"
              fill="url(#fillDepenses)"
              strokeWidth={1.5}
              dot={false}
              isAnimationActive
            />

            <ChartLegend
              verticalAlign="top"
              content={<ChartLegendContent className="pt-0" />}
            />
          </AreaChart>
        </ChartContainer>


      </CardContent>
    </Card>
  );
}