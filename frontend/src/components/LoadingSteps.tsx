import { motion } from 'framer-motion';
import { Loader2, FileSearch, Gauge, Activity, Check } from 'lucide-react';

interface LoadingStepsProps {
  processingTime?: number;
}

const steps = [
  {
    id: 1,
    name: 'Uploading file',
    icon: FileSearch,
    description: 'Your file is being uploaded to our servers',
  },
  {
    id: 2,
    name: 'Initial analysis',
    icon: Gauge,
    description: 'Performing initial data quality checks',
  },
  {
    id: 3,
    name: 'Processing data',
    icon: Activity,
    description: 'Detecting anomalies and calculating metrics',
  },
  {
    id: 4,
    name: 'Generating report',
    icon: Check,
    description: 'Preparing your analytics dashboard',
  },
];

export default function LoadingSteps({ processingTime }: LoadingStepsProps) {
  // Calculate which step to show based on processing time
  let activeStep = 1;
  if (processingTime) {
    if (processingTime > 3) activeStep = 4;
    else if (processingTime > 2) activeStep = 3;
    else if (processingTime > 1) activeStep = 2;
  }

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      className="bg-white rounded-xl shadow-sm p-6 mb-8"
    >
      <div className="flex items-center justify-between mb-6">
        <h3 className="text-lg font-medium text-gray-900">Processing your data</h3>
        <div className="flex items-center space-x-2">
          <Loader2 className="h-5 w-5 text-primary-500 animate-spin" />
          <span className="text-sm text-gray-500">Working...</span>
        </div>
      </div>

      <div className="space-y-6">
        {steps.map((step) => (
          <motion.div
            key={step.id}
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            transition={{ delay: step.id * 0.1 }}
            className={`flex items-start space-x-4 p-3 rounded-lg ${
              step.id <= activeStep ? 'bg-primary-50' : 'bg-gray-50'
            }`}
          >
            <div
              className={`flex-shrink-0 flex items-center justify-center h-10 w-10 rounded-full ${
                step.id < activeStep
                  ? 'bg-primary-100 text-primary-600'
                  : step.id === activeStep
                  ? 'bg-primary-600 text-white'
                  : 'bg-gray-200 text-gray-500'
              }`}
            >
              {step.id < activeStep ? (
                <Check className="h-5 w-5" />
              ) : (
                <step.icon className="h-5 w-5" />
              )}
            </div>
            <div className="flex-1 min-w-0">
              <p
                className={`text-sm font-medium ${
                  step.id <= activeStep ? 'text-gray-900' : 'text-gray-500'
                }`}
              >
                {step.name}
              </p>
              <p
                className={`text-sm ${
                  step.id <= activeStep ? 'text-gray-600' : 'text-gray-400'
                }`}
              >
                {step.description}
              </p>
            </div>
            {step.id === activeStep && (
              <motion.div
                animate={{ scale: [1, 1.05, 1] }}
                transition={{ duration: 1.5, repeat: Infinity }}
                className="flex-shrink-0 h-2 w-2 rounded-full bg-primary-500"
              />
            )}
          </motion.div>
        ))}
      </div>

      {processingTime && (
        <motion.div
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          className="mt-6 text-center text-sm text-gray-500"
        >
          Processed in {processingTime.toFixed(2)} seconds
        </motion.div>
      )}
    </motion.div>
  );
}