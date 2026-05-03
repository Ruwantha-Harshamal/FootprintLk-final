// =============================================================================
// RESULTS PAGE
// =============================================================================
// Completely redesigned to focus on Sri Lanka context, clear PII exposure,
// and actionable recommendations.
// =============================================================================

import React, { useState } from 'react';
import { useLocation, useNavigate, Link } from 'react-router-dom';
import { useLanguage } from '../context/LanguageContext';

// =============================================================================
// ICONS & ASSETS
// =============================================================================

const Icons = {
  facebook: (
    <svg className="w-5 h-5" fill="currentColor" viewBox="0 0 24 24">
      <path d="M24 12.073c0-6.627-5.373-12-12-12s-12 5.373-12 12c0 5.99 4.388 10.954 10.125 11.854v-8.385H7.078v-3.47h3.047V9.43c0-3.007 1.792-4.669 4.533-4.669 1.312 0 2.686.235 2.686.235v2.953H15.83c-1.491 0-1.956.925-1.956 1.874v2.25h3.328l-.532 3.47h-2.796v8.385C19.612 23.027 24 18.062 24 12.073z" />
    </svg>
  ),
  instagram: (
    <svg className="w-5 h-5" fill="currentColor" viewBox="0 0 24 24">
      <path d="M12 2.163c3.204 0 3.584.012 4.85.07 3.252.148 4.771 1.691 4.919 4.919.058 1.265.069 1.645.069 4.849 0 3.205-.012 3.584-.069 4.849-.149 3.225-1.664 4.771-4.919 4.919-1.266.058-1.644.07-4.85.07-3.204 0-3.584-.012-4.849-.07-3.26-.149-4.771-1.699-4.919-4.92-.058-1.265-.07-1.644-.07-4.849 0-3.204.013-3.583.07-4.849.149-3.227 1.664-4.771 4.919-4.919 1.266-.057 1.645-.069 4.849-.069zm0-2.163c-3.259 0-3.667.014-4.947.072-4.358.2-6.78 2.618-6.98 6.98-.059 1.281-.073 1.689-.073 4.948 0 3.259.014 3.668.072 4.948.2 4.358 2.618 6.78 6.98 6.98 1.281.058 1.689.072 4.948.072 3.259 0 3.668-.014 4.948-.072 4.354-.2 6.782-2.618 6.979-6.98.059-1.28.073-1.689.073-4.948 0-3.259-.014-3.667-.072-4.947-.196-4.354-2.617-6.78-6.979-6.98-1.281-.059-1.69-.073-4.949-.073zm0 5.838c-3.403 0-6.162 2.759-6.162 6.162s2.759 6.163 6.162 6.163 6.162-2.759 6.162-6.163c0-3.403-2.759-6.162-6.162-6.162zm0 10.162c-2.209 0-4-1.79-4-4 0-2.209 1.791-4 4-4s4 1.791 4 4c0 2.21-1.791 4-4 4zm6.406-11.845c-.796 0-1.441.645-1.441 1.44s.645 1.44 1.441 1.44c.795 0 1.439-.645 1.439-1.44s-.644-1.44-1.439-1.44z" />
    </svg>
  ),
  linkedin: (
    <svg className="w-5 h-5" fill="currentColor" viewBox="0 0 24 24">
      <path d="M20.447 20.452h-3.554v-5.569c0-1.328-.027-3.037-1.852-3.037-1.853 0-2.136 1.445-2.136 2.939v5.667H9.351V9h3.414v1.561h.046c.477-.9 1.637-1.85 3.37-1.85 3.601 0 4.267 2.37 4.267 5.455v6.286zM5.337 7.433c-1.144 0-2.063-.926-2.063-2.065 0-1.138.92-2.063 2.063-2.063 1.14 0 2.064.925 2.064 2.063 0 1.139-.925 2.065-2.064 2.065zm1.782 13.019H3.555V9h3.564v11.452zM22.225 0H1.771C.792 0 0 .774 0 1.729v20.542C0 23.227.792 24 1.771 24h20.451C23.2 24 24 23.227 24 22.271V1.729C24 .774 23.2 0 22.222 0h.003z" />
    </svg>
  ),
  check: (
    <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" />
    </svg>
  ),
  alert: (
    <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z" />
    </svg>
  ),
  external: (
    <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M10 6H6a2 2 0 00-2 2v10a2 2 0 002 2h10a2 2 0 002-2v-4M14 4h6m0 0v6m0-6L10 14" />
    </svg>
  )
};

// =============================================================================
// HELPER FUNCTIONS
// =============================================================================

const getPlatformColor = (platform) => {
  const colors = {
    facebook: 'bg-blue-600',
    instagram: 'bg-pink-600',
    linkedin: 'bg-blue-700',
  };
  return colors[platform?.toLowerCase()] || 'bg-gray-500';
};

const getRiskColor = (level) => {
  switch (level?.toLowerCase()) {
    case 'critical': return 'text-red-600 bg-red-50 border-red-200';
    case 'high': return 'text-orange-600 bg-orange-50 border-orange-200';
    case 'medium': return 'text-yellow-600 bg-yellow-50 border-yellow-200';
    case 'low': return 'text-green-600 bg-green-50 border-green-200';
    default: return 'text-gray-600 bg-gray-50 border-gray-200';
  }
};

const getRiskBadgeColor = (level) => {
  switch (level?.toLowerCase()) {
    case 'critical': return 'bg-red-100 text-red-800';
    case 'high': return 'bg-orange-100 text-orange-800';
    case 'medium': return 'bg-yellow-100 text-yellow-800';
    case 'low': return 'bg-green-100 text-green-800';
    default: return 'bg-gray-100 text-gray-800';
  }
};

// Helper to safely extract string values from potentially nested objects
const safeExtractValue = (value, defaultValue = '') => {
  if (value === null || value === undefined) {
    return defaultValue;
  }
  if (typeof value === 'object') {
    // Handle {type, value} structure from deep scan
    if (value.value !== undefined) return String(value.value);
    if (value.level !== undefined) return String(value.level);
    if (value.text !== undefined) return String(value.text);
    if (value.name !== undefined) return String(value.name);
    // Fallback to JSON string for debugging
    return JSON.stringify(value);
  }
  return String(value) || defaultValue;
};

const normalizePiiType = (item) => {
  const type = safeExtractValue(item?.type, 'unknown').toLowerCase();
  const source = safeExtractValue(item?.source, '').toLowerCase();
  const context = safeExtractValue(item?.context, '').toLowerCase();

  if (type === 'organization' && (source.includes('work') || context.includes('work'))) {
    return 'workplace';
  }
  if (type === 'external_url') {
    return 'url';
  }
  return type;
};

const getValidSourceUrl = (item) => {
  const sourceUrl = safeExtractValue(item?.source_url, '').trim();
  if (!sourceUrl) return null;
  if (/^https?:\/\//i.test(sourceUrl)) return sourceUrl;
  return null;
};

const getPiiImpactSummary = (itemType) => {
  const normalizedType = safeExtractValue(itemType, 'other').toLowerCase();

  if (normalizedType.includes('birthday') || normalizedType.includes('birth') || normalizedType === 'age') {
    return 'Can aid identity checks and reset scams.';
  }
  if (normalizedType.includes('email')) return 'Can be used for phishing and account attacks.';
  if (normalizedType.includes('phone') || normalizedType.includes('mobile')) return 'Can enable scam calls, texts, and SIM-swap targeting.';
  if (normalizedType.includes('location') || normalizedType.includes('hometown') || normalizedType.includes('address')) return 'Can reveal real-world location patterns.';
  if (normalizedType === 'full_name' || normalizedType === 'person_name' || normalizedType.includes('person')) return 'Makes identity matching and impersonation easier.';
  if (normalizedType.includes('username') || normalizedType === 'social_handle' || normalizedType.includes('handle')) return 'Helps attackers find and track your accounts.';
  if (normalizedType.includes('education') || normalizedType.includes('school')) return 'Useful for social engineering and guessable questions.';
  if (normalizedType.includes('workplace') || normalizedType.includes('organization') || normalizedType.includes('company') || normalizedType.includes('job_title') || normalizedType.includes('job') || normalizedType.includes('work')) return 'Can be abused for targeted work-related phishing.';
  if (normalizedType.includes('external_url') || normalizedType.includes('url') || normalizedType.includes('link') || normalizedType.includes('website')) return 'Can expose linked accounts and more personal data.';
  if (normalizedType.includes('relationship') || normalizedType.includes('spouse') || normalizedType.includes('family')) return 'Can be used in personal manipulation scams.';
  if (normalizedType.includes('pronouns') || normalizedType.includes('gender')) return 'Can be misused for profiling or harassment.';
  if (normalizedType.includes('language') || normalizedType.includes('nationality') || normalizedType.includes('religious') || normalizedType.includes('political')) return 'Can be used to profile and discriminate.';
  if (normalizedType.includes('hashtag') || normalizedType.includes('interests') || normalizedType.includes('hobbies')) return 'Reveals interests that improve scam targeting.';
  return 'Adds details attackers can combine for identity abuse.';
};

// =============================================================================
// MAIN COMPONENT
// =============================================================================

function ResultsPage() {
  const { t } = useLanguage();
  const location = useLocation();
  const navigate = useNavigate();
  // Support both 'results' and 'analysisResults' for compatibility
  const { results: resultsData, analysisResults, searchIdentifier } = location.state || {};
  const results = resultsData || analysisResults;

  // Redirect if no results
  if (!results) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center p-4">
        <div className="bg-white rounded-2xl shadow-xl p-8 text-center max-w-md w-full">
          <div className="w-16 h-16 bg-gray-100 rounded-full flex items-center justify-center mx-auto mb-4">
            <svg className="w-8 h-8 text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9.172 16.172a4 4 0 015.656 0M9 10h.01M15 10h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
            </svg>
          </div>
          <h2 className="text-2xl font-bold text-gray-900 mb-2">No Results Found</h2>
          <p className="text-gray-600 mb-6">Please start a new analysis to see your digital footprint.</p>
          <Link to="/analyze" className="inline-flex items-center justify-center px-6 py-3 border border-transparent text-base font-medium rounded-xl text-white bg-blue-600 hover:bg-blue-700 transition-colors w-full">
            Start Analysis
          </Link>
        </div>
      </div>
    );
  }

  // Determine scan type and extract data
  const isDeepScan = !!(results?.scan_type === 'deep' || results?.scanId || results?.backendAnalysis);
  const scanType = results?.scan_type || (isDeepScan ? 'deep' : 'light');
  const riskScore = safeExtractValue(
    results.risk_score || 
    results.backendAnalysis?.risk_assessment?.score ||
    results.risk_assessment?.overall_risk_score, 
    0
  );
  const riskLevel = safeExtractValue(
    results.risk_level || 
    results.backendAnalysis?.risk_assessment?.level ||
    results.risk_assessment?.overall_risk_level, 
    'low'
  );

  // Extract PII items (support multiple response shapes/keys)
  const exposedPii =
    results.exposed_pii ||
    results.exposedPii ||
    results.pii_items ||
    results.piiItems ||
    results.backendAnalysis?.exposed_pii ||
    results.backendAnalysis?.exposedPii ||
    results.backendAnalysis?.pii_items ||
    results.backendAnalysis?.piiItems ||
    [];

  const piiArray = Array.isArray(exposedPii)
    ? exposedPii
    : Array.isArray(exposedPii?.items)
      ? exposedPii.items
      : [];

  // ── Client-side noise filter: remove known Facebook UI field-label
  // placeholders and other non-profile values that may slip through.
  const _FB_NOISE_VALUES = new Set([
    'date of birth', 'birth date', 'birth year', 'birthday',
    'current city or town', 'current city', 'current town/city',
    'hometown', 'home town', 'relationship status',
    'gender', 'language', 'languages',
    'add a workplace', 'add a school', 'add your hometown',
    'add a city', 'add a phone number', 'add your email',
    'add a website', 'add your birthday', 'add your gender',
    'other names', 'family members', 'social media', 'category', 'names',
    'interests', 'hobbies', 'favorite quotes',
    'overview', 'intro', 'featured', 'education', 'work', 'more',
    'all likes', 'likes', 'see more', 'posts', 'photos', 'videos',
    'reels', 'followers', 'following', 'friends',
    'facebook', 'instagram', 'twitter', 'youtube', 'tiktok',
  ]);
  const isValidPiiDisplay = (item) => {
    const val = safeExtractValue(item?.value, '').trim();
    if (!val || val.length < 2) return false;
    if (_FB_NOISE_VALUES.has(val.toLowerCase())) return false;
    // followers/following/friends count patterns like "1.2K followers"
    if (/^\d[\d,. ]*\s*(followers?|following|friends?)\b/i.test(val)) return false;
    return true;
  };
  const filteredPiiArray = piiArray.filter(isValidPiiDisplay);

  // Compute displayed PII items (excluding full_name headers and deduped social_handles)
  // so that Exposure Summary counts match what is actually shown in the PII section
  const displayedPiiItems = (() => {
    const result = [];
    const byPlatform = {};
    filteredPiiArray.forEach(item => {
      const pName = safeExtractValue(item.platform_name || item.platform, 'Unknown Platform');
      if (!byPlatform[pName]) byPlatform[pName] = [];
      byPlatform[pName].push(item);
    });
    Object.values(byPlatform).forEach(items => {
      const hasNonFullName = items.some(i => normalizePiiType(i) !== 'full_name');
      const usernameVals = new Set(
        items.filter(i => normalizePiiType(i) === 'username')
             .map(i => safeExtractValue(i.value, '').replace(/^@/, '').toLowerCase())
      );
      // Deduplicate items with same type+value within this platform
      const seenTypeVal = new Set();
      items.forEach(i => {
        const t = normalizePiiType(i);
        const normalizedItem = t === safeExtractValue(i.type, '').toLowerCase() ? i : { ...i, type: t };
        if (t === 'full_name') {
          if (hasNonFullName) return;
          const currentRisk = safeExtractValue(normalizedItem.risk_level, '').toLowerCase();
          result.push(currentRisk ? normalizedItem : { ...normalizedItem, risk_level: 'low' });
          return;
        }
        if (t === 'social_handle') {
          const cleanVal = safeExtractValue(normalizedItem.value, '').replace(/^@/, '').toLowerCase();
          if (usernameVals.has(cleanVal)) return;
        }
        // Skip duplicate type+value within the same platform
        const dedupKey = `${t}|${safeExtractValue(normalizedItem.value, '').toLowerCase()}`;
        if (seenTypeVal.has(dedupKey)) return;
        seenTypeVal.add(dedupKey);
        result.push(normalizedItem);
      });
    });
    return result;
  })();

  // Group displayed PII by risk
  const criticalPii = displayedPiiItems.filter(p => safeExtractValue(p.risk_level) === 'critical');
  const highPii = displayedPiiItems.filter(p => safeExtractValue(p.risk_level) === 'high');
  const mediumPii = displayedPiiItems.filter(p => safeExtractValue(p.risk_level) === 'medium');
  const lowPii = displayedPiiItems.filter(p => safeExtractValue(p.risk_level) === 'low');

  // Extract Impersonation Risks (supports all key variants returned by different endpoints)
  const impersonationRisks = results.impersonations || results.possible_impersonations || results.impersonation_risks || results.backendAnalysis?.impersonation_risks || [];

  // DEBUG: Log results structure
  console.log('[ResultsPage] Full results:', results);
  console.log('[ResultsPage] Scan type:', scanType);
  console.log('[ResultsPage] exposedPii array:', piiArray);
  console.log('[ResultsPage] exposedPii length:', piiArray.length);
  console.log('[ResultsPage] impersonationRisks:', impersonationRisks);
  console.log('[ResultsPage] impersonationRisks length:', impersonationRisks.length);
  console.log('[ResultsPage] total_profiles_found:', results.total_profiles_found);
  console.log('[ResultsPage] platforms_scanned:', results.platforms_scanned);

  return (
    <div className="min-h-screen bg-slate-50 pb-20">
      {/* -----------------------------------------------------------------------
       * HEADER
       * ----------------------------------------------------------------------- */}
      <div className="bg-white border-b border-slate-200 sticky top-0 z-10">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 h-16 flex items-center justify-between">
          <div className="flex items-center">
            <Link to="/" className="flex items-center text-slate-500 hover:text-slate-700 mr-4">
              <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M10 19l-7-7m0 0l7-7m-7 7h18" />
              </svg>
            </Link>
            <h1 className="text-xl font-bold text-slate-900">
              Analysis Report {scanType === 'deep' && <span className="text-purple-600">• Deep Scan</span>}
            </h1>
            <span className="mx-3 text-slate-300">|</span>
            <span className="text-slate-600 font-mono bg-slate-100 px-2 py-1 rounded text-sm">
              {searchIdentifier || safeExtractValue(results.original_identifier || results.input || results.identifier) || safeExtractValue(results.username) || 'Unknown Target'}
            </span>
          </div>
          <div className="flex items-center gap-3">
            <button
              onClick={() => window.print()}
              className="hidden sm:flex items-center px-4 py-2 text-sm font-medium text-slate-700 bg-white border border-slate-300 rounded-lg hover:bg-slate-50"
            >
              <svg className="w-4 h-4 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 16v1a3 3 0 003 3h10a3 3 0 003-3v-1m-4-4l-4 4m0 0l-4-4m4 4V4" />
              </svg>
              Save PDF
            </button>
            <Link
              to="/analyze"
              className="flex items-center px-4 py-2 text-sm font-medium text-white bg-blue-600 rounded-lg hover:bg-blue-700"
            >
              New Scan
            </Link>
          </div>
        </div>
      </div>

      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">

        {/* -----------------------------------------------------------------------
         * SCAN STATUS BANNER (if no data found but scan completed)
         * ----------------------------------------------------------------------- */}
        {results.total_profiles_found === 0 && (
          <div className="mb-8 bg-yellow-50 border-2 border-yellow-200 rounded-2xl p-6">
            <div className="flex items-start gap-4">
              <div className="flex-shrink-0">
                <svg className="w-8 h-8 text-yellow-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 16h-1v-4h-1m1-4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
                </svg>
              </div>
              <div className="flex-1">
                <h3 className="text-lg font-semibold text-yellow-900 mb-2">No Profiles Found</h3>
                <p className="text-yellow-800 mb-3">
                  The scan completed successfully, but we couldn't find any profiles matching "{safeExtractValue(results.input || results.identifier)}" 
                  on the selected platforms.
                </p>
                <div className="text-sm text-yellow-700 space-y-2">
                  <p><strong>Possible reasons:</strong></p>
                  <ul className="list-disc list-inside ml-4 space-y-1">
                    <li>The username/name doesn't exist on these platforms</li>
                    <li>The account might be private or deleted</li>
                    <li>Platform authentication sessions have expired (most common)</li>
                    <li>Platform anti-bot protection blocked the request</li>
                  </ul>
                  <div className="mt-4 p-3 bg-yellow-100 rounded-lg">
                    <p className="font-medium mb-1">🔧 To get real results:</p>
                    <ol className="list-decimal list-inside ml-2 space-y-1 text-xs">
                      <li>Refresh platform sessions using: <code className="bg-yellow-200 px-1 rounded">python refresh_facebook_session.py</code></li>
                      <li>Ensure you're logged into Facebook/Instagram in the browser</li>
                      <li>Sessions expire every 30 days and need manual refresh</li>
                      <li>Check backend logs for detailed error messages</li>
                    </ol>
                  </div>
                </div>
              </div>
            </div>
          </div>
        )}

        {/* Show platforms scanned info */}
        {results.platforms_scanned && results.platforms_scanned.length > 0 && (
          <div className="mb-8 bg-blue-50 border border-blue-200 rounded-xl p-4">
            <div className="flex items-center gap-3">
              <svg className="w-5 h-5 text-blue-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" />
              </svg>
              <div className="flex-1">
                <p className="text-sm text-blue-900">
                  <strong>Scanned Platforms:</strong> {results.platforms_scanned.join(', ')} 
                  {results.total_profiles_found > 0 && (
                    <span className="ml-2">| Found {results.total_profiles_found} profile(s)</span>
                  )}
                </p>
                {/* Show platform-specific errors */}
                {results.platform_results && Object.keys(results.platform_results).some(p => !results.platform_results[p].success) && (
                  <div className="mt-2 text-xs text-red-700">
                    <strong>Platform Issues:</strong>
                    {Object.entries(results.platform_results).filter(([_, r]) => !r.success).map(([platform, result]) => (
                      <div key={platform} className="ml-2">• {platform}: {result.error || 'Unknown error'}</div>
                    ))}
                  </div>
                )}
              </div>
            </div>
          </div>
        )}

        {/* -----------------------------------------------------------------------
         * EXECUTIVE SUMMARY
         * ----------------------------------------------------------------------- */}
        <div className="mb-8">{}
          {/* Quick Stats - Exposure Summary (PII + Impersonation Risks) */}
          <div className="bg-white rounded-2xl shadow-sm border border-slate-200 p-6">
            <h2 className="text-lg font-semibold text-slate-700 mb-6">Exposure Summary</h2>
            {/* Calculate combined counts for each risk level */}
            {(() => {
              // Helper to get risk level from item
              const getRisk = item => safeExtractValue(item.risk_level, 'low');
              // PII risk counts (use displayedPiiItems so counts match what's shown)
              const piiCritical = displayedPiiItems.filter(p => getRisk(p) === 'critical').length;
              const piiHigh = displayedPiiItems.filter(p => getRisk(p) === 'high').length;
              const piiMedium = displayedPiiItems.filter(p => getRisk(p) === 'medium').length;
              const piiLow = displayedPiiItems.filter(p => getRisk(p) === 'low').length;
              // Impersonation risk counts
              const impCritical = impersonationRisks.filter(r => getRisk(r) === 'critical').length;
              const impHigh = impersonationRisks.filter(r => getRisk(r) === 'high').length;
              const impMedium = impersonationRisks.filter(r => getRisk(r) === 'medium').length;
              const impLow = impersonationRisks.filter(r => getRisk(r) === 'low').length;
              // Combined counts
              const criticalCount = piiCritical + impCritical;
              const highCount = piiHigh + impHigh;
              const mediumCount = piiMedium + impMedium;
              const lowCount = piiLow + impLow;
              return (
                <div className="grid grid-cols-2 sm:grid-cols-4 gap-4">
                  <div className="p-4 bg-red-50 rounded-xl border border-red-100 text-center">
                    <div className="text-3xl font-bold text-red-600 mb-1">{criticalCount || 0}</div>
                    <div className="text-xs font-medium text-red-800 uppercase tracking-wide">Critical Items</div>
                  </div>
                  <div className="p-4 bg-orange-50 rounded-xl border border-orange-100 text-center">
                    <div className="text-3xl font-bold text-orange-600 mb-1">{highCount || 0}</div>
                    <div className="text-xs font-medium text-orange-800 uppercase tracking-wide">High Risk</div>
                  </div>
                  <div className="p-4 bg-yellow-50 rounded-xl border border-yellow-100 text-center">
                    <div className="text-3xl font-bold text-yellow-600 mb-1">{mediumCount || 0}</div>
                    <div className="text-xs font-medium text-yellow-800 uppercase tracking-wide">Medium Risk</div>
                  </div>
                  <div className="p-4 bg-green-50 rounded-xl border border-green-100 text-center">
                    <div className="text-3xl font-bold text-green-600 mb-1">{lowCount || 0}</div>
                    <div className="text-xs font-medium text-green-800 uppercase tracking-wide">Low Risk</div>
                  </div>
                </div>
              );
            })()}


          </div>
        </div>

        {/* -----------------------------------------------------------------------
         * MAIN CONTENT - TWO SECTIONS
         * ----------------------------------------------------------------------- */}
        <div className="space-y-8">
          
          {/* SECTION 1: EXPOSED PERSONALLY IDENTIFIABLE INFORMATION (PII) */}
          <div className="bg-white rounded-2xl shadow-sm border border-slate-200 overflow-hidden">
            <div className="bg-blue-50 px-6 py-5 border-b border-slate-200">
              <div className="flex items-center gap-3">
                <div className="w-12 h-12 bg-blue-600 rounded-xl flex items-center justify-center text-white">
                  <svg className="w-7 h-7" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
                  </svg>
                </div>
                <div>
                  <h2 className="text-xl font-bold text-slate-900">Exposed Personally Identifiable Information (PII)</h2>
                  <p className="text-sm text-slate-600 mt-0.5">Information publicly visible across platforms</p>
                </div>
              </div>
            </div>

            {displayedPiiItems.length > 0 ? (
              <div className="p-6">
                {/* Group PII by platform for better organization */}
                {(() => {
                  // Group displayed PII items by platform
                  const piiByPlatform = {};
                  displayedPiiItems.forEach(item => {
                    const platformName = safeExtractValue(item.platform_name || item.platform, 'Unknown Platform');
                    if (!piiByPlatform[platformName]) {
                      piiByPlatform[platformName] = [];
                    }
                    piiByPlatform[platformName].push(item);
                  });

                  // Keep full-name headers from raw PII list (if present)
                  const headerNameByPlatform = {};
                  piiArray.forEach(item => {
                    const t = safeExtractValue(item.type);
                    if (t !== 'full_name') return;
                    const platformName = safeExtractValue(item.platform_name || item.platform, 'Unknown Platform');
                    if (!headerNameByPlatform[platformName]) {
                      headerNameByPlatform[platformName] = item;
                    }
                  });

                  return Object.entries(piiByPlatform).map(([platformName, items]) => {
                    // Platform config with emojis
                    const platformConfig = {
                      'Facebook': { emoji: '📘', color: 'bg-blue-50 border-blue-200' },
                      'Instagram': { emoji: '📷', color: 'bg-pink-50 border-pink-200' },
                      'LinkedIn': { emoji: '💼', color: 'bg-blue-50 border-blue-300' },
                    };
                    const pConfig = platformConfig[platformName] || { emoji: '🌐', color: 'bg-slate-50 border-slate-200' };

                    // Extract display name for the header from raw items
                    const nameItem = headerNameByPlatform[platformName] || null;
                    const otherItems = items;

                    return (
                      <div key={platformName} className="mb-6 last:mb-0">
                        {/* Platform Header */}
                        <div className={`flex items-center gap-2 mb-3 p-3 rounded-lg ${pConfig.color}`}>
                          <span className="text-2xl">{pConfig.emoji}</span>
                          <h3 className="text-lg font-bold text-slate-900">{platformName}</h3>
                          {nameItem && (
                            <span className="text-sm text-slate-600 font-medium">
                              — {safeExtractValue(nameItem.value)
                                  .replace(/\s*[•|–—]\s*(Instagram|Facebook|LinkedIn).*$/i, '')
                                  .replace(/\s*\|\s*(Instagram|Facebook|LinkedIn).*$/i, '')
                                  .trim()}
                            </span>
                          )}
                          <span className="ml-auto px-2 py-1 bg-white rounded-full text-xs font-medium text-slate-600">
                            {otherItems.length} {otherItems.length === 1 ? 'item' : 'items'}
                          </span>
                        </div>

                        {/* PII Items for this platform */}
                        <div className="space-y-3 ml-4">
                          {otherItems.map((item, idx) => {
                            const itemType = normalizePiiType(item);
                            const itemValue = safeExtractValue(item.value, '');
                            const sourceUrl = getValidSourceUrl(item);
                            const sourceType = safeExtractValue(item.source_type || item.source, '').trim();
                            const confidence = Number(item.confidence);
                            const itemRiskLevel = safeExtractValue(item.risk_level, 'low');
                            const piiImpactSummary = getPiiImpactSummary(itemType);

                            // Risk level styling
                            const riskBadgeColor = itemRiskLevel === 'critical' ? 'bg-red-600 text-white border-red-700' :
                              itemRiskLevel === 'high' ? 'bg-orange-100 text-orange-700 border-orange-200' :
                              itemRiskLevel === 'medium' ? 'bg-yellow-100 text-yellow-700 border-yellow-200' :
                              'bg-green-100 text-green-700 border-green-200';

                            // Icon based on type
                            const typeIcon = 
                              itemType.includes('phone') || itemType.includes('mobile') ? '📱' :
                              itemType.includes('email') ? '📧' :
                              itemType.includes('hometown') ? '🏡' :
                              itemType.includes('address') || itemType.includes('location') ? '📍' :
                              itemType.includes('birthday') || itemType.includes('birth') ? '🎂' :
                              itemType === 'age' ? '🎂' :
                              itemType === 'pronouns' ? '🗣️' :
                              itemType.includes('gender') ? '⚧️' :
                              itemType.includes('religious') ? '🛐' :
                              itemType.includes('political') ? '🏛️' :
                              itemType === 'nationality' ? '🌍' :
                              itemType === 'language' ? '💬' :
                              itemType === 'interests' ? '🎯' :
                              itemType.includes('education') || itemType.includes('school') ? '🎓' :
                              itemType.includes('workplace') || itemType.includes('work') || itemType.includes('organization') || itemType.includes('company') ? '💼' :
                              itemType === 'full_name' || itemType.includes('person') ? '👤' :
                              itemType.includes('url') || itemType.includes('link') || itemType.includes('website') ? '🔗' :
                              itemType.includes('relation') || itemType.includes('family') || itemType.includes('spouse') ? '💑' :
                              itemType.includes('headline') || itemType.includes('title') || itemType.includes('job') ? '🏷️' :
                              itemType.includes('username') || itemType === 'social_handle' ? '🆔' :
                              itemType.includes('hashtag') ? '#️⃣' :
                              itemType === 'basic_info' ? 'ℹ️' :
                              itemType === 'other' ? '🧩' :
                              '📝';

                            // Better display labels for PII types
                            const typeLabel = {
                              'full_name': 'Full Name',
                              'bio_content': 'Bio Content',
                              'social_handle': 'Social Handle',
                              'person_name': 'Person Name',
                              'organization': 'Organization',
                              'relationship_status': 'Relationship Status',
                              'job_title': 'Job Title',
                              'workplace': 'Workplace',
                              'external_url': 'External Link',
                              'education': 'Education',
                              'hometown': 'Hometown',
                              'location': 'Location',
                              'username': 'Username',
                              'email': 'Email Address',
                              'phone': 'Phone Number',
                              'birthday': 'Birthday',
                              'age': 'Age',
                              'url': 'URL / Link',
                              'gender': 'Gender',
                              'religious_views': 'Religious Views',
                              'political_views': 'Political Views',
                              'basic_info': 'Basic Info',
                              'pronouns': 'Pronouns',
                              'nationality': 'Nationality',
                              'language': 'Language',
                              'interests': 'Interests / Hobbies',
                              'other': 'Other',
                            }[itemType] || itemType.replace(/_/g, ' ');

                            return (
                              <div key={idx} className="flex items-start gap-4 p-4 bg-white border border-slate-200 rounded-lg hover:shadow-md transition-shadow">
                                <div className="flex-shrink-0 w-10 h-10 bg-slate-100 rounded-lg flex items-center justify-center text-xl">
                                  {typeIcon}
                                </div>
                                
                                <div className="flex-1 min-w-0">
                                  <div className="flex items-center gap-2 mb-1 flex-wrap">
                                    <span className={`px-2 py-0.5 rounded text-xs font-bold uppercase border ${riskBadgeColor}`}>
                                      {itemRiskLevel}
                                    </span>
                                    <span className="text-sm font-semibold text-slate-700 uppercase tracking-wider">
                                      {typeLabel}
                                    </span>
                                  </div>
                                  
                                  <div className="font-mono text-base font-semibold text-slate-900 mb-2 break-words">
                                    "{itemValue}"
                                  </div>
                                  
                                  <div className="text-xs text-slate-500">
                                    Exposed on <span className="font-medium text-slate-700">{platformName}</span>
                                    <span className="block mt-1 text-slate-400 italic">
                                      {piiImpactSummary}
                                    </span>
                                    {(sourceType || Number.isFinite(confidence)) && (
                                      <span className="block mt-1 text-slate-400">
                                        {sourceType ? `source: ${sourceType}` : ''}
                                        {Number.isFinite(confidence) ? `${sourceType ? ' · ' : ''}confidence: ${(confidence * 100).toFixed(0)}%` : ''}
                                      </span>
                                    )}
                                  </div>
                                </div>

                                {sourceUrl && (
                                  <div className="flex-shrink-0">
                                    <a
                                      href={sourceUrl}
                                      target="_blank"
                                      rel="noopener noreferrer"
                                      className="inline-flex items-center gap-1.5 px-3 py-2 bg-blue-600 text-white text-xs font-medium rounded-lg hover:bg-blue-700 transition-colors shadow-sm"
                                      title="View on profile"
                                    >
                                      <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M10 6H6a2 2 0 00-2 2v10a2 2 0 002 2h10a2 2 0 002-2v-4M14 4h6m0 0v6m0-6L10 14" />
                                      </svg>
                                      View Source
                                    </a>
                                  </div>
                                )}
                              </div>
                            );
                          })}
                        </div>
                      </div>
                    );
                  });
                })()}
              </div>
            ) : (
              <div className="p-8 text-center">
                <div className="w-16 h-16 bg-green-50 rounded-full flex items-center justify-center mx-auto mb-4">
                  <svg className="w-8 h-8 text-green-500" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" />
                  </svg>
                </div>
                <h3 className="text-lg font-medium text-slate-900">No PII Detected</h3>
                <p className="text-slate-500 max-w-sm mx-auto mt-1">
                  We didn't find any personally identifiable information publicly exposed.
                </p>
              </div>
            )}
          </div>

          {/* SECTION 2: POSSIBLE IMPERSONATIONS */}
          <div className="bg-white rounded-2xl shadow-sm border border-slate-200 overflow-hidden">
            <div className="bg-blue-50 px-6 py-5 border-b border-slate-200">
              <div className="flex items-center gap-3">
                <div className="w-12 h-12 bg-purple-600 rounded-xl flex items-center justify-center text-white">
                  <svg className="w-7 h-7" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M16 7a4 4 0 11-8 0 4 4 0 018 0zM12 14a7 7 0 00-7 7h14a7 7 0 00-7-7z" />
                  </svg>
                </div>
                <div>
                  <h2 className="text-xl font-bold text-slate-900">Profile Matches (Possible Impersonations)</h2>
                  <p className="text-sm text-slate-600 mt-0.5">Accounts using similar usernames</p>
                </div>
                {impersonationRisks.length === 0 && (
                  <span className="ml-auto px-3 py-1 bg-green-100 text-green-700 rounded-full text-sm font-medium flex items-center gap-1">
                    {Icons.check} No Risks Found
                  </span>
                )}
              </div>
            </div>

            <div className="p-6">
              {impersonationRisks.length > 0 ? (
                <div className="space-y-4">
                  <div className="bg-amber-50 border border-amber-200 rounded-xl p-4 mb-4">
                    <div className="flex items-start gap-3">
                      <span className="text-xl">⚠️</span>
                      <div>
                        <p className="text-sm font-medium text-amber-900">
                          We found {impersonationRisks.length} potential impersonation {impersonationRisks.length === 1 ? 'risk' : 'risks'}.
                        </p>
                        <p className="text-xs text-amber-700 mt-1">
                          Verify if these accounts belong to you. If not, they might be impersonating you.
                        </p>
                      </div>
                    </div>
                  </div>

                  {impersonationRisks.map((risk, idx) => {
                    const profileName = safeExtractValue(risk.profile_name, 'Unknown Profile');
                    const profileUrl = safeExtractValue(risk.profile_url, '#');
                    const platform = safeExtractValue(risk.platform, 'unknown');
                    const riskLevel = safeExtractValue(risk.risk_level, 'low');
                    const confidence = safeExtractValue(risk.confidence_score, 0);
                    const similarity = Math.round(confidence * 100);
                    const indicators = risk.indicators || [];

                    // Extract username from URL
                    let username = '';
                    try {
                      if (profileUrl && profileUrl !== '#') {
                        const urlObj = new URL(profileUrl);
                        const pathParts = urlObj.pathname.split('/').filter(p => p);
                        if (pathParts.length > 0) {
                          username = pathParts[pathParts.length - 1];
                        }
                      }
                    } catch (e) {
                      username = '';
                    }

                    // Platform config (removed Twitter/X)
                    const platformConfig = {
                      'facebook': { emoji: '📘', name: 'Facebook', color: 'bg-blue-50 border-blue-200 text-blue-700' },
                      'instagram': { emoji: '📷', name: 'Instagram', color: 'bg-pink-50 border-pink-200 text-pink-700' },
                      'linkedin': { emoji: '💼', name: 'LinkedIn', color: 'bg-blue-50 border-blue-300 text-blue-800' },
                    };

                    const pConfig = platformConfig[platform.toLowerCase()] || { emoji: '🌐', name: platform, color: 'bg-slate-50 border-slate-200 text-slate-600' };

                    return (
                      <div key={idx} className="border border-slate-200 rounded-xl overflow-hidden hover:shadow-md transition-shadow bg-white">
                        <div className="p-5 flex flex-col sm:flex-row sm:items-center justify-between gap-4">
                          <div className="flex items-start gap-4 flex-1">
                            {/* Avatar / Icon */}
                            <div className={`w-14 h-14 rounded-xl flex items-center justify-center text-2xl flex-shrink-0 ${pConfig.color.split(' ')[0]}`}>
                              {pConfig.emoji}
                            </div>

                            <div className="flex-1 min-w-0">
                              <h3 className="font-bold text-lg text-slate-900 break-words">{profileName}</h3>
                              {username && <p className="text-sm text-slate-500 font-mono mt-0.5">@{username}</p>}

                              <div className="mt-2 flex items-center gap-2 flex-wrap">
                                <span className={`px-2.5 py-1 rounded text-xs font-bold uppercase ${
                                  riskLevel === 'critical' ? 'bg-red-600 text-white border border-red-700' :
                                  riskLevel === 'high' ? 'bg-orange-100 text-orange-700 border border-orange-200' :
                                  riskLevel === 'medium' ? 'bg-yellow-100 text-yellow-700 border border-yellow-200' :
                                  'bg-green-100 text-green-700 border border-green-200'
                                }`}>
                                  {riskLevel} Risk
                                </span>
                                <span className="text-xs text-slate-400">•</span>
                                <span className="text-xs text-slate-600 font-medium">{similarity}% Match</span>
                                <span className="text-xs text-slate-400">•</span>
                                <span className={`text-xs font-medium px-2 py-0.5 rounded ${pConfig.color}`}>
                                  {pConfig.name}
                                </span>
                              </div>

                              {/* Indicators / Reasons for flagging */}
                              {indicators.length > 0 && (
                                <div className="mt-3 p-3 bg-slate-50 rounded-lg border border-slate-200">
                                  <h4 className="text-xs font-semibold text-slate-700 uppercase tracking-wide mb-2">
                                    Reasons for Flagging:
                                  </h4>
                                  <ul className="space-y-1">
                                    {indicators.map((indicator, iIdx) => (
                                      <li key={iIdx} className="text-xs text-slate-600 flex items-start gap-1.5">
                                        <span className="text-orange-500 mt-0.5">•</span>
                                        <span>
                                          {indicator.description || indicator.type?.replace(/_/g, ' ')}
                                          {indicator.details?.similarity_percentage && 
                                            ` (${indicator.details.similarity_percentage}% similar)`
                                          }
                                        </span>
                                      </li>
                                    ))}
                                  </ul>
                                </div>
                              )}
                            </div>
                          </div>

                          <a
                            href={profileUrl}
                            target="_blank"
                            rel="noopener noreferrer"
                            className="flex-shrink-0 px-4 py-2.5 bg-slate-900 text-white text-sm font-medium rounded-lg hover:bg-slate-800 transition-colors flex items-center justify-center gap-2 w-full sm:w-auto"
                          >
                            View Profile
                            <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M10 6H6a2 2 0 00-2 2v10a2 2 0 002 2h10a2 2 0 002-2v-4M14 4h6m0 0v6m0-6L10 14" />
                            </svg>
                          </a>
                        </div>
                      </div>
                    );
                  })}
                </div>
              ) : (
                <div className="text-center py-8">
                  <div className="w-16 h-16 bg-green-50 rounded-full flex items-center justify-center mx-auto mb-4">
                    <svg className="w-8 h-8 text-green-500" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" />
                    </svg>
                  </div>
                  <h3 className="text-lg font-medium text-slate-900">Clean Record</h3>
                  <p className="text-slate-500 max-w-sm mx-auto mt-1">
                    We didn't find any suspicious accounts using your username on other platforms.
                  </p>
                </div>
              )}
            </div>
          </div>
        </div>

        {/* -----------------------------------------------------------------------
         * SIDEBAR: Context & Recommendations
         * ----------------------------------------------------------------------- */}
        <div className="mt-8 grid grid-cols-1 md:grid-cols-2 gap-6">
            {/* Sri Lanka Context Card */}
            <div className="bg-blue-700 rounded-2xl shadow-lg text-white overflow-hidden">
              <div className="p-6">
                <div className="flex items-center gap-2 mb-4">
                
                  <h2 className="text-lg font-bold text-white">Sri Lanka Context</h2>
                </div>

                <div className="space-y-4 text-blue-50 text-sm">
                  <p>
                    If your digital footprint in Sri Lanka carries specific risks. Here's what you need to know:
                  </p>

                  {piiArray.some(p => safeExtractValue(p.type)?.includes('phone')) && (
                    <div className="bg-white/10 rounded-lg p-3 backdrop-blur-sm">
                      <p className="font-semibold text-white mb-1">📞 Phone Exposure</p>
                      <p>Exposed numbers are often targeted by:</p>
                      <ul className="list-disc list-inside mt-1 opacity-90">
                        <li>Fake lottery scams (Dialog/Mobitel)</li>
                        <li>WhatsApp impersonation attacks</li>
                        <li>Unsolicited marketing calls</li>
                      </ul>
                    </div>
                  )}

                  <div className="bg-white/10 rounded-lg p-3 backdrop-blur-sm">
                    <p className="font-semibold text-white mb-1">Report Cybercrime</p>
                    <p>If you are a victim of online harassment or fraud:</p>
                    <div className="mt-2 flex items-center gap-2">
                      <span className="font-mono bg-white/20 px-2 py-1 rounded">119</span>
                      <span>Police Hotline</span>
                    </div>
                    <div className="mt-1 flex items-center gap-2">
                      <span className="font-mono bg-white/20 px-2 py-1 rounded">cert.gov.lk</span>
                      <span>Sri Lanka CERT</span>
                    </div>
                  </div>
                </div>
              </div>
            </div>

            {/* Action Checklist */}
            <div className="bg-white rounded-2xl shadow-sm border border-slate-200">
              <div className="p-6 border-b border-slate-100">
                <h2 className="text-lg font-bold text-slate-900">Recommended Actions</h2>
                <p className="text-sm text-slate-500">Steps to secure your footprint</p>
              </div>
              <div className="p-4">
                <div className="space-y-3">
                  {piiArray.some(p => ['critical', 'high'].includes(safeExtractValue(p.risk_level))) && (
                    <label className="flex items-start gap-3 p-3 bg-red-50 rounded-xl border border-red-100 cursor-pointer">
                      <input type="checkbox" className="mt-1 w-4 h-4 text-red-600 rounded border-red-300 focus:ring-red-500" />
                      <span className="text-sm text-red-800 font-medium">
                        Remove critical PII (Phone/Address) from public profiles immediately
                      </span>
                    </label>
                  )}

                  <label className="flex items-start gap-3 p-3 hover:bg-slate-50 rounded-xl cursor-pointer">
                    <input type="checkbox" className="mt-1 w-4 h-4 text-blue-600 rounded border-slate-300 focus:ring-blue-500" />
                    <span className="text-sm text-slate-700">
                      Enable Two-Factor Authentication (2FA) on all social accounts
                    </span>
                  </label>

                  <label className="flex items-start gap-3 p-3 hover:bg-slate-50 rounded-xl cursor-pointer">
                    <input type="checkbox" className="mt-1 w-4 h-4 text-blue-600 rounded border-slate-300 focus:ring-blue-500" />
                    <span className="text-sm text-slate-700">
                      Review "Tagged Photos" settings on Facebook & Instagram
                    </span>
                  </label>

                  {impersonationRisks.length > 0 && (
                    <label className="flex items-start gap-3 p-3 hover:bg-slate-50 rounded-xl cursor-pointer">
                      <input type="checkbox" className="mt-1 w-4 h-4 text-blue-600 rounded border-slate-300 focus:ring-blue-500" />
                      <span className="text-sm text-slate-700">
                        Report impersonation accounts to respective platforms
                      </span>
                    </label>
                  )}
                </div>
              </div>
            </div>
        </div>
      </div>
    </div>
  );
}

export default ResultsPage;
