import { motion } from 'framer-motion';
import { Check, AlertTriangle, Clock, BarChart2 } from 'lucide-react';
import DailyMetricsChart from './DailyMetricsChart';

interface ResultsDisplayProps {
  data: {
    status: string;
    anomalies_detected: number;
    daily_metrics: Array<{
      date: string;
      peak_load_kw: number;
      total_consumption_kwh: number;
      total_production_kwh: number;
    }>;
    processing_time_seconds: number;
    message: string;
  };
}

export default function ResultsDisplay({ data }: ResultsDisplayProps) {
  return (
    <motion.div
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      className="bg-white rounded-xl shadow-sm overflow-hidden"
    >
      <div className="p-6">
        <h3 className="text-lg font-medium text-gray-900 mb-6">Analysis Results</h3>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8">
          <div className="bg-green-50 rounded-lg p-4">
            <div className="flex items-center space-x-3">
              <div className="bg-green-100 p-2 rounded-full">
                <Check className="h-5 w-5 text-green-600" />
              </div>
              <div>
                <p className="text-sm font-medium text-gray-500">Status</p>
                <p className="text-lg font-semibold text-green-700 capitalize">
                  {data.status}
                </p>
              </div>
            </div>
          </div>

          <div className="bg-blue-50 rounded-lg p-4">
            <div className="flex items-center space-x-3">
              <div className="bg-blue-100 p-2 rounded-full">
                <Clock className="h-5 w-5 text-blue-600" />
              </div>
              <div>
                <p className="text-sm font-medium text-gray-500">Processing Time</p>
                <p className="text-lg font-semibold text-blue-700">
                  {data.processing_time_seconds.toFixed(2)}s
                </p>
              </div>
            </div>
          </div>

          <div className="bg-amber-50 rounded-lg p-4">
            <div className="flex items-center space-x-3">
              <div className="bg-amber-100 p-2 rounded-full">
                <AlertTriangle className="h-5 w-5 text-amber-600" />
              </div>
              <div>
                <p className="text-sm font-medium text-gray-500">Anomalies Detected</p>
                <p className="text-lg font-semibold text-amber-700">
                  {data.anomalies_detected}
                </p>
              </div>
            </div>
          </div>
        </div>

        <div className="mb-6">
          <div className="flex items-center space-x-2 mb-4">
            <BarChart2 className="h-5 w-5 text-gray-700" />
            <h4 className="text-md font-medium text-gray-900">Daily Metrics</h4>
          </div>
          <DailyMetricsChart metrics={data.daily_metrics} />
        </div>

        <div className="bg-gray-50 rounded-lg p-4">
          <p className="text-sm text-gray-700">{data.message}</p>
        </div>
      </div>
    </motion.div>
  );
}