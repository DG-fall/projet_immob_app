import React from 'react';

const AnimatedDashboardCard: React.FC<React.PropsWithChildren<{ className?: string }>> = ({ children, className = '' }) => {
  return (
    <div className={`animate-in fade-in slide-in-from-bottom duration-500 ${className}`}>
      {children}
    </div>
  );
};

export default AnimatedDashboardCard;
