import React, { useState } from 'react';
import { motion } from 'framer-motion';

const docsSections = [
  {
    id: 'introduction',
    title: 'Introduction',
    content: 'Welcome to the Truth Weaver documentation. Here you will find all the information needed to use the platform effectively.',
  },
  {
    id: 'upload',
    title: 'Uploading Audio',
    content: 'Instructions on how to upload audio files for analysis, including supported formats and best practices.',
  },
  {
    id: 'analysis',
    title: 'Analysis Process',
    content: 'Details about the transcription, contradiction detection, and truth inference processes.',
  },
  {
    id: 'results',
    title: 'Understanding Results',
    content: 'How to interpret the results and use the detailed transcripts and contradiction explanations.',
  },
];

export default function Documentation() {
  const [activeSection, setActiveSection] = useState(docsSections[0].id);

  return (
    <motion.div
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      className="flex max-w-6xl mx-auto bg-white dark:bg-gray-800 rounded-lg shadow-lg overflow-hidden"
    >
      <nav className="w-64 bg-gray-100 dark:bg-gray-900 p-4 overflow-y-auto">
        <ul className="space-y-2 sticky top-0">
          {docsSections.map((section) => (
            <li key={section.id}>
              <button
                onClick={() => setActiveSection(section.id)}
                className={`w-full text-left px-3 py-2 rounded-md font-medium transition-colors ${
                  activeSection === section.id
                    ? 'bg-primary text-white'
                    : 'text-gray-700 dark:text-gray-300 hover:bg-gray-200 dark:hover:bg-gray-700'
                }`}
              >
                {section.title}
              </button>
            </li>
          ))}
        </ul>
      </nav>
      <main className="flex-1 p-6 overflow-y-auto max-h-[80vh]">
        {docsSections.map((section) =>
          activeSection === section.id ? (
            <section key={section.id}>
              <h2 className="text-2xl font-bold mb-4 text-gray-900 dark:text-gray-100">{section.title}</h2>
              <p className="text-gray-700 dark:text-gray-300">{section.content}</p>
            </section>
          ) : null
        )}
      </main>
    </motion.div>
  );
}
