import React from 'react';

export const ResponsiveGrid: React.FC<React.PropsWithChildren<{ className?: string }>> = ({ children, className = '' }) => (
  <div className={`grid gap-4 ${className}`}>{children}</div>
);

export const ResponsiveItem: React.FC<React.PropsWithChildren<{ className?: string }>> = ({ children, className = '' }) => (
  <div className={className}>{children}</div>
);

export default ResponsiveGrid;
