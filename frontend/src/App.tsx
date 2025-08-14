import { useState } from "react";
import { motion, AnimatePresence } from "framer-motion";
import FileUpload from "./components/FileUpload";
import ResultsDisplay from "./components/ResultsDisplay";
import type { FileRejection } from "react-dropzone";
import LoadingSteps from "./components/LoadingSteps";

type ApiResponse = {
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

function App() {
  const [response, setResponse] = useState<ApiResponse | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleUpload = async (file: File) => {
    setIsLoading(true);
    setError(null);

    const formData = new FormData();
    formData.append("file", file);

    try {
      const response = await fetch("http://127.0.0.1:8000/process-data/", {
        method: "POST",
        body: formData,
      });

      if (!response.ok) {
        throw new Error(`Server responded with ${response.status}`);
      }

      const data: ApiResponse = await response.json();
      setResponse(data);
    } catch (err) {
      setError(
        err instanceof Error ? err.message : "An unknown error occurred"
      );
    } finally {
      setIsLoading(false);
    }
  };

  const handleRejectedFiles = (fileRejections: FileRejection[]) => {
    setError(fileRejections[0].errors[0].message);
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-gray-50 to-gray-100 py-12 px-4 sm:px-6 lg:px-8">
      <div className="max-w-4xl mx-auto">
        <motion.div
          initial={{ opacity: 0, y: -20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.5 }}
          className="text-center mb-12"
        >
          <h1 className="text-4xl font-extrabold text-gray-900 sm:text-5xl mb-4">
            ARM Analytics Dashboard
          </h1>
          <p className="text-xl text-gray-600">
            Upload your energy data CSV to enable advanced anomaly detection and
            intelligent data processing.
          </p>
        </motion.div>

        <AnimatePresence>
          {error && (
            <motion.div
              initial={{ opacity: 0, y: -20 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0 }}
              className="bg-red-100 border-l-4 border-red-500 text-red-700 p-4 mb-8 rounded"
              role="alert"
            >
              <p>{error}</p>
            </motion.div>
          )}
        </AnimatePresence>

        <FileUpload
          onUpload={handleUpload}
          onReject={handleRejectedFiles}
          isLoading={isLoading}
        />

        {isLoading && (
          <LoadingSteps processingTime={response?.processing_time_seconds} />
        )}

        <AnimatePresence>
          {response && !isLoading && (
            <motion.div
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.2 }}
            >
              <ResultsDisplay data={response} />
            </motion.div>
          )}
        </AnimatePresence>
      </div>
    </div>
  );
}

export default App;
