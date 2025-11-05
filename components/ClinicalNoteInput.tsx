'use client';

import React from 'react';

interface ClinicalNoteInputProps {
  value: string;
  onChange: (value: string) => void;
  onAnalyze: () => void;
  loading: boolean;
}

export default function ClinicalNoteInput({
  value,
  onChange,
  onAnalyze,
  loading,
}: ClinicalNoteInputProps) {
  return (
    <div className="bg-white rounded-lg shadow-lg p-6">
      <h2 className="text-xl font-semibold text-gray-800 mb-4">
        Enter Clinical Note
      </h2>
      <textarea
        value={value}
        onChange={(e) => onChange(e.target.value)}
        placeholder="Enter a clinical note here... Example: The patient presented with symptoms of heart failure. The doctor considered a diagnosis of type 2 diabetes and prescribed enalapril."
        className="w-full h-32 p-4 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-transparent resize-none"
      />
      <button
        onClick={onAnalyze}
        disabled={loading || !value.trim()}
        className="mt-4 px-6 py-2 bg-primary-600 text-white rounded-lg hover:bg-primary-700 disabled:bg-gray-400 disabled:cursor-not-allowed transition-colors"
      >
        {loading ? 'Analyzing...' : 'Analyze Note'}
      </button>
    </div>
  );
}

