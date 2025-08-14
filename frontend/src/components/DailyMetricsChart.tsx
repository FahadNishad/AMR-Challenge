import { useMemo } from 'react';
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  BarElement,
  Title,
  Tooltip,
  Legend,
  PointElement,
  LineElement,
} from 'chart.js';
import { Bar } from 'react-chartjs-2';
import { format, parseISO, eachMonthOfInterval, startOfYear, endOfYear } from 'date-fns';

ChartJS.register(
  CategoryScale,
  LinearScale,
  BarElement,
  PointElement,
  LineElement,
  Title,
  Tooltip,
  Legend
);

interface MonthlyData {
  month: string;
  peak_load_kw: number;
  total_consumption_kwh: number;
  total_production_kwh: number;
}

interface DailyMetricsChartProps {
  metrics: Array<{
    date: string;
    peak_load_kw: number;
    total_consumption_kwh: number;
    total_production_kwh: number;
  }>;
}

export default function DailyMetricsChart({ metrics }: DailyMetricsChartProps) {
  // Group data by month with proper typing
  const monthlyData = useMemo<MonthlyData[]>(() => {
    if (!metrics.length) return [];

    const dates = metrics.map((m) => parseISO(m.date));
    const startDate = new Date(Math.min(...dates.map((d) => d.getTime())));
    const endDate = new Date(Math.max(...dates.map((d) => d.getTime())));

    const months = eachMonthOfInterval({
      start: startOfYear(startDate),
      end: endOfYear(endDate),
    });

    return months.map((month) => {
      const monthStr = format(month, 'yyyy-MM');
      const monthMetrics = metrics.filter((m) => m.date.startsWith(monthStr));

      if (!monthMetrics.length) return null;

      return {
        month: format(month, 'MMM yyyy'),
        peak_load_kw: Math.max(...monthMetrics.map((m) => m.peak_load_kw)),
        total_consumption_kwh: monthMetrics.reduce(
          (sum, m) => sum + m.total_consumption_kwh,
          0
        ),
        total_production_kwh: monthMetrics.reduce(
          (sum, m) => sum + m.total_production_kwh,
          0
        ),
      };
    }).filter(Boolean) as MonthlyData[];
  }, [metrics]);

  const chartData = {
    labels: monthlyData.map((d) => d.month),
    datasets: [
      {
        label: 'Peak Load (kW)',
        data: monthlyData.map((d) => d.peak_load_kw),
        backgroundColor: 'rgba(79, 70, 229, 0.7)',
        borderColor: 'rgba(79, 70, 229, 1)',
        borderWidth: 1,
        yAxisID: 'y',
      },
      {
        label: 'Total Consumption (kWh)',
        data: monthlyData.map((d) => d.total_consumption_kwh),
        backgroundColor: 'rgba(234, 88, 12, 0.7)',
        borderColor: 'rgba(234, 88, 12, 1)',
        borderWidth: 1,
        type: 'line' as const,
        yAxisID: 'y1',
      },
      {
        label: 'Total Production (kWh)',
        data: monthlyData.map((d) => d.total_production_kwh),
        backgroundColor: 'rgba(16, 185, 129, 0.7)',
        borderColor: 'rgba(16, 185, 129, 1)',
        borderWidth: 1,
        type: 'line' as const,
        yAxisID: 'y1',
      },
    ],
  };

  const options = {
    responsive: true,
    plugins: {
      legend: {
        position: 'top' as const,
      },
      tooltip: {
        callbacks: {
          label: function (context: any) {
            let label = context.dataset.label || '';
            if (label) {
              label += ': ';
            }
            if (context.parsed.y !== null) {
              label += new Intl.NumberFormat('en-US').format(context.parsed.y);
            }
            return label;
          },
        },
      },
    },
    scales: {
      y: {
        type: 'linear' as const,
        display: true,
        position: 'left' as const,
        title: {
          display: true,
          text: 'Peak Load (kW)',
        },
      },
      y1: {
        type: 'linear' as const,
        display: true,
        position: 'right' as const,
        grid: {
          drawOnChartArea: false,
        },
        title: {
          display: true,
          text: 'Energy (kWh)',
        },
      },
    },
  };

  return (
    <div className="bg-white p-4 rounded-lg border border-gray-200">
      {monthlyData.length > 0 ? (
        <Bar 
          data={chartData as any} 
          options={options} 
        />
      ) : (
        <div className="text-center py-8 text-gray-500">
          No metrics data available
        </div>
      )}
    </div>
  );
}