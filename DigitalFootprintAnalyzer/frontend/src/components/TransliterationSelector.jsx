// =============================================================================
// TRANSLITERATION SELECTOR COMPONENT
// =============================================================================
// Component to display Sinhala transliteration variants and allow user selection
// before proceeding with search. User selects the correct transliteration.
// =============================================================================

import React, { useState } from 'react';

/**
 * TransliterationSelector Component
 * 
 * Features:
 * - Displays original Sinhala text
 * - Shows all transliteration variants as selectable cards
 * - Allows single selection
 * - Returns selected variant to parent
 * 
 * Props:
 * - original: Original Sinhala text
 * - variants: Array of transliterated variants
 * - onSelect: Callback function when user confirms selection
 * - onCancel: Optional callback to cancel and go back
 */

function TransliterationSelector({ original, variants, onSelect, onCancel }) {
  const [selectedVariant, setSelectedVariant] = useState(null);

  const handleConfirm = () => {
    if (selectedVariant) {
      onSelect(selectedVariant);
    }
  };

  return (
    <div className="bg-white rounded-2xl shadow-xl p-8 border-2 border-blue-100">
      {/* Header */}
      <div className="text-center mb-6">
        <h2 className="text-2xl font-bold text-slate-900 mb-2">
          Sinhala Text Detected
        </h2>
        <p className="text-slate-600">
          Select the correct romanized version to search with
        </p>
      </div>

      {/* Original Sinhala Text */}
      <div className="mb-6 p-6 bg-blue-50 rounded-xl border border-blue-200">
        <p className="text-xs text-purple-600 font-semibold uppercase tracking-wider mb-2">
          Original Input
        </p>
        <p className="text-3xl font-medium text-purple-900 text-center">
          {original}
        </p>
      </div>

      {/* Transliteration Variants */}
      <div className="mb-6">
        <p className="text-sm font-medium text-slate-700 mb-4 flex items-center">
          <svg className="w-5 h-5 mr-2 text-blue-500" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2" />
          </svg>
          Select the correct transliteration:
        </p>

        <div className="grid gap-3">
          {variants && variants.length > 0 ? (
            variants.map((variant, index) => (
              <button
                key={index}
                type="button"
                onClick={() => setSelectedVariant(variant)}
                className={`
                  relative p-4 rounded-xl border-2 text-left transition-all duration-200
                  ${selectedVariant === variant
                    ? 'border-blue-500 bg-blue-50 shadow-md scale-[1.02]'
                    : 'border-gray-200 bg-white hover:border-blue-300 hover:bg-gray-50'
                  }
                `}
              >
                {/* Radio indicator */}
                <div className="flex items-center">
                  <div className={`
                    w-5 h-5 rounded-full border-2 mr-3 flex items-center justify-center transition-all
                    ${selectedVariant === variant 
                      ? 'border-blue-500 bg-blue-500' 
                      : 'border-gray-300'
                    }
                  `}>
                    {selectedVariant === variant && (
                      <svg className="w-3 h-3 text-white" fill="currentColor" viewBox="0 0 20 20">
                        <path fillRule="evenodd" d="M16.707 5.293a1 1 0 010 1.414l-8 8a1 1 0 01-1.414 0l-4-4a1 1 0 011.414-1.414L8 12.586l7.293-7.293a1 1 0 011.414 0z" clipRule="evenodd" />
                      </svg>
                    )}
                  </div>

                  {/* Variant text */}
                  <div className="flex-1">
                    <p className={`
                      text-lg font-medium transition-colors
                      ${selectedVariant === variant ? 'text-blue-900' : 'text-slate-900'}
                    `}>
                      {variant}
                    </p>
                    {index === 0 && (
                      <span className="inline-block mt-1 px-2 py-0.5 text-xs font-medium bg-blue-100 text-blue-700 rounded">
                        Recommended
                      </span>
                    )}
                  </div>

                  {/* Check mark for selected */}
                  {selectedVariant === variant && (
                    <svg className="w-6 h-6 text-blue-500 ml-3" fill="currentColor" viewBox="0 0 20 20">
                      <path fillRule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z" clipRule="evenodd" />
                    </svg>
                  )}
                </div>
              </button>
            ))
          ) : (
            <div className="text-center py-8 text-slate-500">
              <svg className="w-12 h-12 mx-auto mb-3 text-slate-300" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 8v4m0 4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
              </svg>
              <p>No transliteration variants available</p>
            </div>
          )}
        </div>
      </div>

      {/* Action Buttons */}
      <div className="flex gap-3">
        {onCancel && (
          <button
            type="button"
            onClick={onCancel}
            className="flex-1 py-3 px-6 border-2 border-slate-300 text-slate-700 rounded-xl font-semibold hover:bg-slate-50 transition-all"
          >
            ← Go Back
          </button>
        )}
        <button
          type="button"
          onClick={handleConfirm}
          disabled={!selectedVariant}
          className={`
            flex-1 py-3 px-6 rounded-xl font-semibold transition-all
            ${selectedVariant
              ? 'bg-blue-600 hover:bg-blue-700 text-white shadow-lg hover:shadow-xl'
              : 'bg-slate-200 text-slate-400 cursor-not-allowed'
            }
          `}
        >
          {selectedVariant ? (
            <span className="flex items-center justify-center">
              Continue with &quot;{selectedVariant}&quot;
              <svg className="w-5 h-5 ml-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2.5} d="M13 7l5 5m0 0l-5 5m5-5H6" />
              </svg>
            </span>
          ) : (
            'Select a variant to continue'
          )}
        </button>
      </div>

      {/* Info Note */}
      <div className="mt-6 p-4 bg-slate-50 rounded-lg border border-slate-200">
        <div className="flex items-start gap-3">
          <svg className="w-5 h-5 text-slate-500 flex-shrink-0 mt-0.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 16h-1v-4h-1m1-4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
          </svg>
          <div className="text-sm text-slate-600">
            <p className="font-medium mb-1">Why do I need to select?</p>
            <p className="text-slate-500">
              Sinhala names can be romanized in multiple ways. Select the spelling that matches 
              how the name appears on social media profiles for the best search results.
            </p>
          </div>
        </div>
      </div>
    </div>
  );
}

export default TransliterationSelector;
