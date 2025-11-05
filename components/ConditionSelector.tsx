'use client';

import React from 'react';

interface ConditionSelectorProps {
  conditions: string[];
  selectedCondition: string;
  onSelect: (condition: string) => void;
  onGetReport: () => void;
  loading: boolean;
}

export default function ConditionSelector({
  conditions,
  selectedCondition,
  onSelect,
  onGetReport,
  loading,
}: ConditionSelectorProps) {
  return (
    <div className="bg-white rounded-lg shadow-lg p-6">
      <h2 className="text-xl font-semibold text-gray-800 mb-4">
        Select Condition for Report
      </h2>
      <div className="grid grid-cols-1 md:grid-cols-2 gap-3 mb-4">
        {conditions.map((condition) => (
          <button
            key={condition}
            onClick={() => onSelect(condition)}
            className={`px-4 py-3 rounded-lg border-2 transition-all ${
              selectedCondition === condition
                ? 'border-primary-600 bg-primary-50 text-primary-800 font-semibold'
                : 'border-gray-300 bg-white text-gray-700 hover:border-primary-400'
            }`}
          >
            {condition}
          </button>
        ))}
      </div>
      <button
        onClick={onGetReport}
        disabled={loading || !selectedCondition}
        className="w-full px-6 py-2 bg-indigo-600 text-white rounded-lg hover:bg-indigo-700 disabled:bg-gray-400 disabled:cursor-not-allowed transition-colors"
      >
        {loading ? 'Loading Report...' : 'Get Condition Report'}
      </button>
    </div>
  );
}

