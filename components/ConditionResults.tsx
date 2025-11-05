'use client';

import React from 'react';

interface ConditionResultsProps {
  result: any;
}

export default function ConditionResults({ result }: ConditionResultsProps) {
  const renderICDCodes = (icdCodesDetails: any) => {
    if (typeof icdCodesDetails === 'string') {
      return React.createElement('p', { className: 'text-gray-600' }, icdCodesDetails);
    }

    return (
      <div className="space-y-2">
        <div>
          <h4 className="font-semibold text-gray-700 mb-2">ICD Codes:</h4>
          <div className="flex flex-wrap gap-2">
            {icdCodesDetails.icd_codes?.map((code: string, idx: number) => (
              <span
                key={idx}
                className="px-3 py-1 bg-blue-100 text-blue-800 rounded-full text-sm"
              >
                {code}
              </span>
            ))}
          </div>
        </div>
        <div>
          <h4 className="font-semibold text-gray-700 mb-2">Descriptions:</h4>
          <ul className="list-disc list-inside space-y-1 text-gray-600">
            {icdCodesDetails.descriptions?.map((desc: string, idx: number) => (
              <li key={idx}>{desc}</li>
            ))}
          </ul>
        </div>
      </div>
    );
  };

  const renderTreatmentProtocols = (protocols: any) => {
    if (typeof protocols === 'string') {
      return <p className="text-gray-600">{protocols}</p>;
    }

    return (
      <div className="space-y-4">
        <div>
          <h4 className="font-semibold text-gray-700 mb-2">
            Diagnostic Basket:
          </h4>
          <div className="space-y-2">
            {protocols.diagnostic_basket?.map((item: any, idx: number) => (
              <div
                key={idx}
                className="p-3 bg-gray-50 rounded border border-gray-200"
              >
                <p className="font-medium text-gray-800">
                  {item.procedure_description}
                </p>
                <p className="text-sm text-gray-600">
                  Code: {item.procedure_code} | Procedures: {item.num_procedures}
                </p>
              </div>
            ))}
          </div>
        </div>
        <div>
          <h4 className="font-semibold text-gray-700 mb-2">
            Ongoing Management Basket:
          </h4>
          <div className="space-y-2">
            {protocols.ongoing_management_basket?.map(
              (item: any, idx: number) => (
                <div
                  key={idx}
                  className="p-3 bg-gray-50 rounded border border-gray-200"
                >
                  <p className="font-medium text-gray-800">
                    {item.procedure_description}
                  </p>
                  <p className="text-sm text-gray-600">
                    Code: {item.procedure_code} | Procedures: {item.num_procedures}
                  </p>
                </div>
              )
            )}
          </div>
        </div>
        {protocols.num_specialists_covered && (
          <p className="text-gray-600">
            Specialists covered per year: {protocols.num_specialists_covered}
          </p>
        )}
      </div>
    );
  };

  const renderMedicineDetails = (medicines: any) => {
    if (typeof medicines === 'string') {
      return <p className="text-gray-600">{medicines}</p>;
    }

    return (
      <div className="space-y-3">
        {medicines.map((medicine: any, idx: number) => (
          <div
            key={idx}
            className="p-4 bg-green-50 rounded-lg border border-green-200"
          >
            <p className="font-semibold text-gray-800 mb-2">
              {medicine.medicine_name_and_strength}
            </p>
            <div className="space-y-1 text-sm text-gray-600">
              <p>
                <span className="font-medium">Class:</span> {medicine.medicine_class}
              </p>
              <p>
                <span className="font-medium">Active Ingredient:</span>{' '}
                {medicine.active_ingredient}
              </p>
              <p>
                <span className="font-medium">CDA (Core/Priority/Saver):</span>{' '}
                {medicine.cda_core_priority_saver}
              </p>
              <p>
                <span className="font-medium">CDA (Executive/Comprehensive):</span>{' '}
                {medicine.cda_executive_comprehensive}
              </p>
            </div>
          </div>
        ))}
      </div>
    );
  };

  return (
    <div className="bg-white rounded-lg shadow-lg p-6 space-y-6">
      <h2 className="text-2xl font-bold text-gray-800 border-b pb-2">
        {result.condition_name || 'Analysis Results'}
      </h2>

      {result.explicit_keywords_from_note && (
        <div>
          <h3 className="text-lg font-semibold text-gray-700 mb-2">
            Explicit Keywords Found:
          </h3>
          <div className="flex flex-wrap gap-2">
            {Array.isArray(result.explicit_keywords_from_note) ? (
              result.explicit_keywords_from_note.map((keyword: string, idx: number) => (
                <span
                  key={idx}
                  className="px-3 py-1 bg-purple-100 text-purple-800 rounded-full text-sm"
                >
                  {keyword}
                </span>
              ))
            ) : (
              <p className="text-gray-600">{result.explicit_keywords_from_note}</p>
            )}
          </div>
        </div>
      )}

      {result.clinicalbert_suggested_terms && (
        <div>
          <h3 className="text-lg font-semibold text-gray-700 mb-2">
            ClinicalBERT Suggested Terms:
          </h3>
          <div className="flex flex-wrap gap-2">
            {Array.isArray(result.clinicalbert_suggested_terms) ? (
              result.clinicalbert_suggested_terms.map(
                (term: string, idx: number) => (
                  <span
                    key={idx}
                    className="px-3 py-1 bg-pink-100 text-pink-800 rounded-full text-sm"
                  >
                    {term}
                  </span>
                )
              )
            ) : (
              <p className="text-gray-600">{result.clinicalbert_suggested_terms}</p>
            )}
          </div>
        </div>
      )}

      {result.icd_codes_details && (
        <div>
          <h3 className="text-lg font-semibold text-gray-700 mb-3">
            ICD Codes & Descriptions
          </h3>
          {renderICDCodes(result.icd_codes_details)}
        </div>
      )}

      {result.treatment_protocols && (
        <div>
          <h3 className="text-lg font-semibold text-gray-700 mb-3">
            Treatment Protocols
          </h3>
          {renderTreatmentProtocols(result.treatment_protocols)}
        </div>
      )}

      {result.medicine_details && (
        <div>
          <h3 className="text-lg font-semibold text-gray-700 mb-3">
            Medicine Details
          </h3>
          {renderMedicineDetails(result.medicine_details)}
        </div>
      )}
    </div>
  );
}

