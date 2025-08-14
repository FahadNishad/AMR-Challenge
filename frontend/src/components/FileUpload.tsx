import { useCallback, useState } from 'react';
import { useDropzone, type FileRejection } from 'react-dropzone';
import { motion } from 'framer-motion';
import { UploadCloud, FileText, X } from 'lucide-react';

interface FileUploadProps {
  onUpload: (file: File) => void;
  onReject: (fileRejections: FileRejection[]) => void;
  isLoading: boolean;
}

export default function FileUpload({ onUpload, onReject, isLoading }: FileUploadProps) {
  const [file, setFile] = useState<File | null>(null);

  const onDrop = useCallback(
    (acceptedFiles: File[], fileRejections: FileRejection[]) => {
      if (fileRejections.length > 0) {
        onReject(fileRejections);
        return;
      }

      const selectedFile = acceptedFiles[0];
      setFile(selectedFile);
      onUpload(selectedFile);
    },
    [onUpload, onReject]
  );

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: {
      'text/csv': ['.csv'],
      'application/vnd.ms-excel': ['.csv'],
    },
    maxFiles: 1,
    disabled: isLoading,
  });

  const removeFile = () => {
    setFile(null);
  };

  return (
    <div className="mb-12">
      <div
        {...getRootProps()}
        className={`border-2 border-dashed rounded-xl p-8 text-center cursor-pointer transition-all ${
          isDragActive
            ? 'border-primary-500 bg-primary-50'
            : 'border-gray-300 hover:border-primary-400'
        } ${isLoading ? 'opacity-50 cursor-not-allowed' : ''}`}
      >
        <input {...getInputProps()} />
        <div className="flex flex-col items-center justify-center space-y-4">
          <UploadCloud
            className={`h-12 w-12 ${
              isDragActive ? 'text-primary-500' : 'text-gray-400'
            }`}
          />
          {isDragActive ? (
            <motion.p
              initial={{ scale: 0.95 }}
              animate={{ scale: 1 }}
              className="text-lg font-medium text-primary-600"
            >
              Drop the CSV file here
            </motion.p>
          ) : (
            <>
              <p className="text-lg font-medium text-gray-700">
                Drag & drop a CSV file, or click to select
              </p>
              <p className="text-sm text-gray-500">Supports .csv files only</p>
            </>
          )}
        </div>
      </div>

      {file && (
        <motion.div
          initial={{ opacity: 0, y: -10 }}
          animate={{ opacity: 1, y: 0 }}
          className="mt-4 bg-white rounded-lg shadow-sm p-4 flex items-center justify-between"
        >
          <div className="flex items-center space-x-3">
            <FileText className="h-5 w-5 text-gray-500" />
            <span className="text-sm font-medium text-gray-700 truncate max-w-xs">
              {file.name}
            </span>
            <span className="text-xs text-gray-500">
              {(file.size / 1024).toFixed(2)} KB
            </span>
          </div>
          <button
            onClick={removeFile}
            className="text-gray-400 hover:text-gray-600 transition-colors"
            disabled={isLoading}
          >
            <X className="h-5 w-5" />
          </button>
        </motion.div>
      )}
    </div>
  );
}