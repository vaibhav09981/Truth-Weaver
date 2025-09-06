import React from 'react';
import { motion } from 'framer-motion';

const sections = [
  {
    title: 'About Truth Weaver',
    content:
      'Truth Weaver is an AI-powered tool designed to analyze audio testimonies, detect contradictions, and infer the most likely truth.',
  },
  {
    title: 'Our Team',
    content:
      'A passionate group of developers and researchers dedicated to building innovative AI solutions for truth detection.',
  },
  {
    title: 'Our Purpose',
    content:
      'To empower users with advanced audio analysis tools that bring clarity and insight to complex testimonies.',
  },
];

export default function About() {
  return (
    <motion.div
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      className="max-w-4xl mx-auto space-y-8"
    >
      {sections.map((section) => (
        <motion.div
          key={section.title}
          className="p-6 bg-white dark:bg-gray-800 rounded-lg shadow-md"
          whileHover={{ scale: 1.02 }}
          transition={{ type: 'spring', stiffness: 300 }}
        >
          <h2 className="text-2xl font-bold mb-2 text-gray-900 dark:text-gray-100">{section.title}</h2>
          <p className="text-gray-700 dark:text-gray-300">{section.content}</p>
        </motion.div>
      ))}
    </motion.div>
  );
}
