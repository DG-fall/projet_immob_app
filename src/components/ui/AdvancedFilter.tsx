import React from 'react';

// Use `unknown` instead of `any` to avoid ESLint no-explicit-any complaints.
export type FilterConfig = Record<string, unknown>;

export const AdvancedFilter: React.FC<{ config?: FilterConfig; onChange?: (c: FilterConfig) => void }> = () => {
  return <div className="p-4 text-sm text-muted-foreground">Filtre avancé (placeholder)</div>;
};

export default AdvancedFilter;
