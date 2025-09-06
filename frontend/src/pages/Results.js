import React, { useState, useEffect } from 'react';
import { motion } from 'framer-motion';

function CollapsibleSection({ title, children }) {
  const [isOpen, setIsOpen] = useState(false);

  return (
    <div className="mb-4 border border-gray-300 dark:border-gray-700 rounded-md">
      <button
        onClick={() => setIsOpen(!isOpen)}
        className="w-full px-4 py-2 text-left font-semibold bg-gray-100 dark:bg-gray-800 hover:bg-gray-200 dark:hover:bg-gray-700 rounded-t-md focus:outline-none"
      >
        {title} {isOpen ? '▲' : '▼'}
      </button>
      {isOpen && <div className="p-4 bg-white dark:bg-gray-900">{children}</div>}
    </div>
  );
}

export default function Results() {
  const [results, setResults] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    // Fetch results from backend API (to be implemented)
    async function fetchResults() {
      try {
        const response = await fetch('/api/results');
        if (!response.ok) throw new Error('Failed to fetch results');
        const data = await response.json();
        setResults(data);
      } catch (error) {
        console.error(error);
      } finally {
        setLoading(false);
      }
    }
    fetchResults();
  }, []);

  if (loading) {
    return (
      <motion.div
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        className="text-center text-gray-700 dark:text-gray-300"
      >
        Loading results...
      </motion.div>
    );
  }

  if (!results) {
    return (
      <div className="text-center text-red-600 dark:text-red-400">
        No results available.
      </div>
    );
  }

  return (
    <motion.div
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      className="max-w-4xl mx-auto space-y-6"
    >
      <motion.div
        className="grid grid-cols-1 md:grid-cols-3 gap-6"
        initial="hidden"
        animate="visible"
        variants={{
          hidden: { opacity: 0, y: 20 },
          visible: { opacity: 1, y: 0, transition: { staggerChildren: 0.2 } },
        }}
      >
        <motion.div
          className="p-6 bg-gradient-to-r from-indigo-500 to-purple-600 text-white rounded-lg shadow-lg cursor-pointer hover:scale-105 transition-transform"
          whileHover={{ scale: 1.05 }}
        >
          <h3 className="text-xl font-bold mb-2">Transcription</h3>
          <p>{results.transcriptionSummary}</p>
        </motion.div>
        <motion.div
          className="p-6 bg-gradient-to-r from-pink-500 to-red-600 text-white rounded-lg shadow-lg cursor-pointer hover:scale-105 transition-transform"
          whileHover={{ scale: 1.05 }}
        >
          <h3 className="text-xl font-bold mb-2">Contradiction Detection</h3>
          <p>{results.contradictionSummary}</p>
        </motion.div>
        <motion.div
          className="p-6 bg-gradient-to-r from-yellow-400 to-yellow-600 text-white rounded-lg shadow-lg cursor-pointer hover:scale-105 transition-transform"
          whileHover={{ scale: 1.05 }}
        >
          <h3 className="text-xl font-bold mb-2">Truth Inference</h3>
          <p>{results.truthSummary}</p>
        </motion.div>
      </motion.div>

      <CollapsibleSection title="Detailed Transcripts">
        <pre className="whitespace-pre-wrap text-sm">{results.detailedTranscripts}</pre>
      </CollapsibleSection>

      <CollapsibleSection title="Contradiction Explanations">
        <pre className="whitespace-pre-wrap text-sm">{results.contradictionDetails}</pre>
      </CollapsibleSection>
    </motion.div>
  );
}
