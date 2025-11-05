'use client';

import { useState } from 'react';
import ClinicalNoteInput from '@/components/ClinicalNoteInput';
import ConditionResults from '@/components/ConditionResults';
import ConditionSelector from '@/components/ConditionSelector';

export default function Home() {
  const [clinicalNote, setClinicalNote] = useState('');
  const [selectedCondition, setSelectedCondition] = useState('');
  const [analysisResult, setAnalysisResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const targetConditions = [
    'Cardiac Failure',
    'Hypertension',
    'Diabetes insipidus',
    'Diabetes mellitus type 1',
    'Diabetes mellitus type 2',
  ];

  const handleAnalyze = async () => {
    if (!clinicalNote.trim()) {
      setError('Please enter a clinical note');
      return;
    }

    setLoading(true);
    setError(null);

    try {
      const response = await fetch('/api/python/analyze', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ clinical_note: clinicalNote }),
      });

      if (!response.ok) {
        throw new Error('Analysis failed');
      }

      const data = await response.json();
      setAnalysisResult(data);
    } catch (err) {
      setError(err.message || 'An error occurred during analysis');
      console.error('Error:', err);
    } finally {
      setLoading(false);
    }
  };

  const handleGetReport = async () => {
    if (!selectedCondition) {
      setError('Please select a condition');
      return;
    }

    setLoading(true);
    setError(null);

    try {
      const response = await fetch('/api/python/report', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          condition_name: selectedCondition,
          clinical_note: clinicalNote || null,
        }),
      });

      if (!response.ok) {
        throw new Error('Failed to fetch report');
      }

      const data = await response.json();
      setAnalysisResult(data);
    } catch (err) {
      setError(err.message || 'An error occurred while fetching the report');
      console.error('Error:', err);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100">
      <div className="container mx-auto px-4 py-8">
        <div className="text-center mb-8">
          <h1 className="text-4xl font-bold text-gray-800 mb-2">
            Authi 1.0
          </h1>
          <p className="text-lg text-gray-600">
            Clinical Note Analysis with ClinicalBERT
          </p>
        </div>

        <div className="max-w-4xl mx-auto space-y-6">
          <ClinicalNoteInput
            value={clinicalNote}
            onChange={setClinicalNote}
            onAnalyze={handleAnalyze}
            loading={loading}
          />

          <ConditionSelector
            conditions={targetConditions}
            selectedCondition={selectedCondition}
            onSelect={setSelectedCondition}
            onGetReport={handleGetReport}
            loading={loading}
          />

          {error && (
            <div className="bg-red-100 border border-red-400 text-red-700 px-4 py-3 rounded">
              {error}
            </div>
          )}

          {analysisResult && (
            <ConditionResults result={analysisResult} />
          )}
        </div>
      </div>
    </div>
  );
}

