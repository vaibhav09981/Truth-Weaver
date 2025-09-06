import React from 'react';
import { motion } from 'framer-motion';
import { useNavigate } from 'react-router-dom';

export default function Home() {
  const navigate = useNavigate();

  const handleGetStarted = () => {
    navigate('/upload');
  };

  return (
    <motion.section
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      exit={{ opacity: 0 }}
      className="min-h-[80vh] flex flex-col justify-center items-center text-center px-4 sm:px-8 md:px-16 bg-gradient-to-r from-indigo-600 via-purple-600 to-pink-600 text-white rounded-lg shadow-lg"
    >
      <h1 className="text-5xl sm:text-6xl font-extrabold mb-4 drop-shadow-lg">
        Uncover the Truth from Audio Testimonies
      </h1>
      <p className="text-lg sm:text-xl max-w-3xl mb-8 drop-shadow-md">
        Truth Weaver analyzes multiple audio sessions, transcribes them, detects contradictions, and reveals the most likely truth.
      </p>
      <button
        onClick={handleGetStarted}
        className="px-8 py-4 bg-gradient-to-r from-pink-500 to-yellow-400 rounded-full text-lg font-semibold shadow-lg hover:from-pink-600 hover:to-yellow-500 transition-colors"
      >
        Get Started
      </button>
    </motion.section>
  );
}
