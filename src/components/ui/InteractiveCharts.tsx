import React, { useRef, useEffect, useState } from 'react';
import { Chart, registerables } from 'chart.js';
import { AccessibleButton } from './AccessibleButton';
import { Skeleton } from './LoadingStates';
import { cn } from '@/lib/utils';

Chart.register(...registerables);

interface ChartDataPoint {
  label: string;
  value: number;
  color?: string;
}

interface TimeSeriesDataPoint {
  date: string;
  value: number;
}

interface InteractiveChartProps {
  type: 'bar' | 'line' | 'doughnut' | 'pie' | 'area';
  data: ChartDataPoint[] | TimeSeriesDataPoint[];
  title?: string;
  height?: number;
  loading?: boolean;
  error?: string;
  onRetry?: () => void;
  className?: string;
  showLegend?: boolean;
  showDataLabels?: boolean;
  responsive?: boolean;
}

export const InteractiveChart: React.FC<InteractiveChartProps> = ({
  type,
  data,
  title,
  height = 300,
  loading = false,
  error,
  onRetry,
  className,
  showLegend = true,
  showDataLabels = false,
  responsive = true,
}) => {
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const chartRef = useRef<Chart | null>(null);
  const [isFullscreen, setIsFullscreen] = useState(false);

  useEffect(() => {
    if (!canvasRef.current || loading || error || !data || data.length === 0) {
      return;
    }

    const ctx = canvasRef.current.getContext('2d');
    if (!ctx) return;

    // Destroy existing chart
    if (chartRef.current) {
      chartRef.current.destroy();
    }

    // Prepare data for Chart.js
    const chartData = prepareChartData(type, data);
    const options = getChartOptions(type, showLegend, showDataLabels, responsive);

    chartRef.current = new Chart(ctx, {
      type: type === 'area' ? 'line' : type,
      data: chartData,
      options: options as any,
    });

    return () => {
      if (chartRef.current) {
        chartRef.current.destroy();
        chartRef.current = null;
      }
    };
  }, [type, data, loading, error, showLegend, showDataLabels, responsive]);

  const prepareChartData = (type: string, data: any[]) => {
    const colors = [
      '#3B82F6', '#EF4444', '#10B981', '#F59E0B', '#8B5CF6',
      '#06B6D4', '#84CC16', '#F97316', '#EC4899', '#6366F1'
    ];

    if (type === 'line' || type === 'area') {
      return {
        labels: (data as TimeSeriesDataPoint[]).map(d => d.date),
        datasets: [{
          label: 'Valeur',
          data: (data as TimeSeriesDataPoint[]).map(d => d.value),
          backgroundColor: type === 'area' ? 'rgba(59, 130, 246, 0.2)' : undefined,
          borderColor: '#3B82F6',
          borderWidth: 2,
          fill: type === 'area',
          tension: 0.4,
        }],
      };
    }

    return {
      labels: (data as ChartDataPoint[]).map(d => d.label),
      datasets: [{
        data: (data as ChartDataPoint[]).map(d => d.value),
        backgroundColor: (data as ChartDataPoint[]).map((_, i) => colors[i % colors.length]),
        borderColor: 'white',
        borderWidth: 2,
      }],
    };
  };

  const getChartOptions = (type: string, showLegend: boolean, showDataLabels: boolean, responsive: boolean) => {
    const baseOptions = {
      responsive,
      maintainAspectRatio: false,
      plugins: {
        legend: {
          display: showLegend,
          position: 'top' as const,
        },
        tooltip: {
          enabled: true,
          backgroundColor: 'rgba(0, 0, 0, 0.8)',
          titleColor: 'white',
          bodyColor: 'white',
          borderColor: 'rgba(255, 255, 255, 0.2)',
          borderWidth: 1,
        },
        datalabels: showDataLabels ? {
          display: true,
          color: 'white',
          font: {
            weight: 'bold',
          },
        } : undefined,
      },
    };

    switch (type) {
      case 'bar':
        return {
          ...baseOptions,
          scales: {
            y: {
              beginAtZero: true,
              grid: {
                color: 'rgba(0, 0, 0, 0.1)',
              },
            },
            x: {
              grid: {
                display: false,
              },
            },
          },
        };
      case 'line':
      case 'area':
        return {
          ...baseOptions,
          scales: {
            y: {
              beginAtZero: true,
              grid: {
                color: 'rgba(0, 0, 0, 0.1)',
              },
            },
            x: {
              grid: {
                display: false,
              },
            },
          },
        };
      default:
        return baseOptions;
    }
  };

  if (loading) {
    return <Skeleton className={cn('h-64 w-full', className)} />;
  }

  if (error) {
    return (
      <div className={cn('h-64 flex items-center justify-center', className)}>
        <div className="text-center">
          <svg className="mx-auto h-12 w-12 text-red-500" fill="none" viewBox="0 0 24 24" stroke="currentColor">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 8v4m0 4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
          </svg>
          <h3 className="mt-2 text-sm font-medium text-gray-900">Erreur</h3>
          <p className="mt-1 text-sm text-gray-500">{error}</p>
          {onRetry && (
            <div className="mt-4">
              <AccessibleButton onClick={onRetry} variant="primary" size="sm">
                Réessayer
              </AccessibleButton>
            </div>
          )}
        </div>
      </div>
    );
  }

  if (!data || data.length === 0) {
    return (
      <div className={cn('h-64 flex items-center justify-center', className)}>
        <div className="text-center">
          <svg className="mx-auto h-12 w-12 text-gray-400" fill="none" viewBox="0 0 24 24" stroke="currentColor">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z" />
          </svg>
          <h3 className="mt-2 text-sm font-medium text-gray-900">Aucune donnée</h3>
          <p className="mt-1 text-sm text-gray-500">Aucune donnée disponible pour ce graphique</p>
        </div>
      </div>
    );
  }

  return (
    <>
      <div className={cn('bg-white rounded-lg shadow p-4', className)}>
        {title && (
          <div className="flex items-center justify-between mb-4">
            <h3 className="text-lg font-semibold text-gray-900">{title}</h3>
            <AccessibleButton
              variant="ghost"
              size="sm"
              onClick={() => setIsFullscreen(true)}
              ariaLabel="Agrandir le graphique"
            >
              <svg className="h-4 w-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 8V4m0 0h4M4 4l5 5m11-1V4m0 0h-4m4 0l-5 5M4 16v4m0 0h4m-4 0l5-5m11 5l-5-5m5 5v-4m0 4h-4" />
              </svg>
            </AccessibleButton>
          </div>
        )}
        <div style={{ height: `${height}px` }}>
          <canvas ref={canvasRef} />
        </div>
      </div>

      {/* Fullscreen Modal */}
      {isFullscreen && (
        <div 
          className="fixed inset-0 z-50 bg-black bg-opacity-90 flex items-center justify-center"
          onClick={() => setIsFullscreen(false)}
          role="dialog"
          aria-modal="true"
        >
          <div className="relative max-w-7xl max-h-full p-4" onClick={(e) => e.stopPropagation()}>
            <div className="bg-white rounded-lg p-4">
              {title && <h3 className="text-lg font-semibold text-gray-900 mb-4">{title}</h3>}
              <div style={{ height: '60vh' }}>
                <canvas ref={canvasRef} />
              </div>
            </div>
            <AccessibleButton
              variant="ghost"
              className="absolute top-4 right-4 bg-black bg-opacity-50 text-white hover:bg-opacity-75"
              onClick={() => setIsFullscreen(false)}
              ariaLabel="Fermer"
            >
              <svg className="h-6 w-6" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
              </svg>
            </AccessibleButton>
          </div>
        </div>
      )}
    </>
  );
};

// Pre-configured chart components
export const RevenueChart: React.FC<{ data: TimeSeriesDataPoint[] }> = ({ data }) => (
  <InteractiveChart type="area" data={data} title="Revenus" height={300} />
);

export const OccupancyChart: React.FC<{ data: ChartDataPoint[] }> = ({ data }) => (
  <InteractiveChart type="doughnut" data={data} title="Taux d'occupation" height={300} />
);

export const PropertyTypeChart: React.FC<{ data: ChartDataPoint[] }> = ({ data }) => (
  <InteractiveChart type="bar" data={data} title="Types de biens" height={300} />
);

export const MonthlyRentChart: React.FC<{ data: TimeSeriesDataPoint[] }> = ({ data }) => (
  <InteractiveChart type="line" data={data} title="Loyers mensuels" height={300} />
);