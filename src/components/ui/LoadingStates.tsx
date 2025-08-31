import React from 'react';

export const Skeleton: React.FC<{ className?: string }> = ({ className = '' }) => (
  <div className={`animate-pulse bg-muted/30 ${className}`} />
);

export const CardSkeleton: React.FC = () => (
  <div className="p-4 border rounded-md">
    <div className="h-4 bg-muted/30 rounded w-3/4 mb-2" />
    <div className="h-3 bg-muted/30 rounded w-1/2" />
  </div>
);

export const ErrorState: React.FC<{ message?: string; onRetry?: () => void }> = ({ message = 'Erreur', onRetry }) => (
  <div className="p-4 text-center text-destructive">
    <div className="font-semibold">{message}</div>
    {onRetry && <button onClick={onRetry} className="mt-2 underline">Réessayer</button>}
  </div>
);

export const EmptyState: React.FC<{ message?: string }> = ({ message = 'Aucune donnée' }) => (
  <div className="p-4 text-center text-muted-foreground">{message}</div>
);

export default Skeleton;
