import React from 'react';

type Props = React.ButtonHTMLAttributes<HTMLButtonElement> & {
  variant?: 'ghost' | 'primary' | 'outline';
  size?: 'sm' | 'md' | 'lg';
  ariaLabel?: string;
};

export const AccessibleButton: React.FC<Props> = ({ children, className = '', ariaLabel, ...props }) => {
  return (
    <button aria-label={ariaLabel} className={`inline-flex items-center justify-center ${className}`} {...props}>
      {children}
    </button>
  );
};

export default AccessibleButton;
