import { LucideIcon } from "lucide-react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { cn } from "@/lib/utils";
import React, { useEffect, useState } from "react";

interface StatsCardProps {
  title: string;
  value: string;
  change?: string;
  changeType?: "positive" | "negative" | "neutral";
  icon: LucideIcon;
  gradient?: "primary" | "success" | "accent" | "warning";
}

export function StatsCard({ 
  title, 
  value, 
  change, 
  changeType = "neutral", 
  icon: Icon, 
  gradient = "primary" 
}: StatsCardProps) {
  const gradientClasses = {
    primary: "bg-gradient-primary",
    success: "bg-gradient-success", 
    accent: "bg-gradient-accent",
    warning: "bg-gradient-warning"
  };

  const changeClasses = {
    positive: "text-success font-medium",
    negative: "text-destructive font-medium",
    neutral: "text-muted-foreground"
  };
  
  // Ajouter des classes pour les animations et effets de survol (animations réduites)
  const cardClasses = "transition-all duration-300 hover:shadow-elegant hover:-translate-y-1";
  const iconClasses = "transition-all duration-300 hover:scale-110";
  const valueClasses = "transition-all duration-300";


  // Count-up animation for numeric values (keeps original string when non-numeric)
  const [displayValue, setDisplayValue] = useState<string>(value);

  useEffect(() => {
    // try to parse an integer (remove non-digits)
    const raw = value.replace(/[^0-9.-]/g, "");
    const target = Number(raw);

    if (!isFinite(target)) {
      setDisplayValue(value);
      return;
    }

    const duration = 1000; // ms - augmenté pour une animation plus fluide
    const frameRate = 60; // updates per second - augmenté pour une animation plus fluide
    const totalFrames = Math.round((duration / 1000) * frameRate);
    let frame = 0;
    const start = 0;

    const tick = () => {
      frame++;
      const progress = frame / totalFrames;
      const current = Math.round(start + (target - start) * easeOutCubic(progress));
      setDisplayValue(new Intl.NumberFormat('fr-FR', { maximumFractionDigits: 0 }).format(current));
      if (frame < totalFrames) {
        requestAnimationFrame(tick);
      } else {
        // append suffixes like currency if they existed
        const suffix = value.replace(/[-0-9.,\s]/g, "");
        setDisplayValue(new Intl.NumberFormat('fr-FR', { maximumFractionDigits: 0 }).format(target) + (suffix || ""));
      }
    };

    requestAnimationFrame(tick);

    function easeOutCubic(t: number) {
      return 1 - Math.pow(1 - t, 3);
    }
  }, [value]);

  return (
    <Card className={cn("relative overflow-hidden shadow-card hover:shadow-elegant transition-transform duration-300 group hover:-translate-y-1 rounded-[10px]", cardClasses)}>
      <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
        <CardTitle className="text-sm font-medium text-muted-foreground transition-colors duration-300 group-hover:text-foreground">
          {title}
        </CardTitle>
        <div className={cn(
          "h-10 w-10 rounded-[10px] flex items-center justify-center bg-[hsl(202_27%_90%)]",
          "group-hover:scale-110 transition-transform duration-300 shadow",
          iconClasses
        )}>
          <Icon className="h-5 w-5 text-[hsl(208_51%_21%)]" />
        </div>
      </CardHeader>
      <CardContent>
        <div className={cn("text-[24px] font-bold text-[hsl(208_51%_21%)] leading-tight tracking-tight", valueClasses)}>{displayValue}</div>
        {change && (
          <p className={cn("text-xs mt-1 flex items-center gap-1", changeClasses[changeType])}>
            {changeType === "positive" && <span className="text-lg">↑</span>}
            {changeType === "negative" && <span className="text-lg">↓</span>}
            {change}
          </p>
        )}
      </CardContent>
      {/* Accent gradient line */}
      <div className={cn(
        "absolute bottom-0 left-0 h-1 w-full",
        gradientClasses[gradient],
        "opacity-70 animate-in fade-in-50"
      )} />
      {/* Subtle background glow */}
      <div className={cn(
        "pointer-events-none absolute -bottom-10 -right-10 h-24 w-24 blur-2xl opacity-20",
        gradientClasses[gradient]
      )} />
    </Card>
  );
}