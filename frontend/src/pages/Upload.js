import React, { useState, useCallback } from 'react';
import { useDropzone } from 'react-dropzone';
import { UploadCloud, Loader2 } from 'lucide-react';
import { motion } from 'framer-motion';

export default function Upload() {
  const [files, setFiles] = useState([]);
  const [subject, setSubject] = useState('');
  const [session, setSession] = useState('');
  const [uploading, setUploading] = useState(false);
  const [progress, setProgress] = useState(0);
  const [error, setError] = useState(null);

  const onDrop = useCallback((acceptedFiles) => {
    setFiles(acceptedFiles);
  }, []);

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: {
      'audio/*': [],
    },
    multiple: false,
  });

  const handleUpload = async () => {
    if (files.length === 0) {
      setError('Please select an audio file to upload.');
      return;
    }
    if (!subject.trim()) {
      setError('Please enter a subject ID.');
      return;
    }
    if (!session.trim()) {
      setError('Please enter a session number.');
      return;
    }
    setError(null);
    setUploading(true);
    setProgress(0);

    const formData = new FormData();
    formData.append('file', files[0]);
    formData.append('subject', subject);
    formData.append('session', session);

    try {
      const response = await fetch('/', {
        method: 'POST',
        body: formData,
      });

      if (!response.ok) {
        const data = await response.json();
        throw new Error(data.error || 'Upload failed');
      }

      // Redirect or show results page after upload
      window.location.href = '/results';
    } catch (err) {
      setError(err.message);
    } finally {
      setUploading(false);
    }
  };

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      exit={{ opacity: 0, y: -20 }}
      className="max-w-xl mx-auto bg-white dark:bg-gray-800 rounded-lg shadow-lg p-6"
    >
      <h2 className="text-2xl font-semibold mb-4 text-gray-900 dark:text-gray-100">Upload Audio File</h2>
      <div
        {...getRootProps()}
        className={`border-2 border-dashed rounded-md p-8 text-center cursor-pointer transition-colors ${
          isDragActive ? 'border-primary bg-primary/10' : 'border-gray-300 dark:border-gray-600'
        }`}
      >
        <input {...getInputProps()} />
        {isDragActive ? (
          <p className="text-primary dark:text-primary-light">Drop the audio file here...</p>
        ) : (
          <div className="flex flex-col items-center justify-center space-y-2 text-gray-500 dark:text-gray-400">
            <UploadCloud size={48} />
            <p>Drag & drop an audio file here, or click to select file</p>
            {files.length > 0 && <p className="mt-2 font-medium">{files[0].name}</p>}
          </div>
        )}
      </div>
      <div className="mt-4 space-y-4">
        <input
          type="text"
          placeholder="Subject ID (e.g., phoenix_2024)"
          value={subject}
          onChange={(e) => setSubject(e.target.value)}
          className="w-full px-4 py-2 rounded-md border border-gray-300 dark:border-gray-600 bg-white dark:bg-gray-700 text-gray-900 dark:text-gray-100 focus:outline-none focus:ring-2 focus:ring-primary"
        />
        <input
          type="number"
          placeholder="Session Number (e.g., 1)"
          value={session}
          onChange={(e) => setSession(e.target.value)}
          className="w-full px-4 py-2 rounded-md border border-gray-300 dark:border-gray-600 bg-white dark:bg-gray-700 text-gray-900 dark:text-gray-100 focus:outline-none focus:ring-2 focus:ring-primary"
        />
      </div>
      {error && <p className="mt-2 text-red-600 dark:text-red-400">{error}</p>}
      <button
        onClick={handleUpload}
        disabled={uploading}
        className="mt-6 w-full flex items-center justify-center space-x-2 px-4 py-3 bg-gradient-to-r from-pink-500 to-yellow-400 rounded-full text-white font-semibold shadow-lg hover:from-pink-600 hover:to-yellow-500 transition-colors disabled:opacity-50"
      >
        {uploading ? <Loader2 className="animate-spin" size={20} /> : 'Upload and Analyze'}
      </button>
    </motion.div>
  );
}
