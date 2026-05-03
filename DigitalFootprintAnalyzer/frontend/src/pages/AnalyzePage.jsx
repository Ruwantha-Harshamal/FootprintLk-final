// =============================================================================
// ANALYZE PAGE - Unified Workflow (Search → Select → Analyze)
// =============================================================================

import React, { useState } from 'react';
import { searchPlatforms, analyzeSelectedProfiles, transliterate } from '../services/api';
import { useNotification } from '../context/NotificationContext';
import { useAuth } from '../context/AuthContext';
import { useNavigate } from 'react-router-dom';
import InteractiveScanDashboard from '../components/InteractiveScanDashboard';
import TransliterationSelector from '../components/TransliterationSelector';

// Profile avatar with initials fallback (handles CORS-blocked images like Facebook)
function ProfileAvatar({ url, initials, platform }) {
  const [imgError, setImgError] = useState(false);
  const platformColors = {
    facebook: 'bg-blue-600',
    instagram: 'bg-pink-500',
    // linkedin: 'bg-indigo-600', // Temporarily removed
  };
  const bgColor = platformColors[platform] || 'bg-slate-400';

  if (!url || imgError) {
    return (
      <div className={`flex-shrink-0 w-12 h-12 rounded-full ${bgColor} flex items-center justify-center border-2 border-white shadow-sm`}>
        <span className="text-white font-bold text-sm">{initials || '?'}</span>
      </div>
    );
  }
  return (
    <img
      src={url}
      alt="Profile"
      className="flex-shrink-0 w-12 h-12 rounded-full object-cover border-2 border-slate-200"
      onError={() => setImgError(true)}
    />
  );
}

// Platform configurations with SVG icons
const PLATFORMS = [
  {
    id: 'facebook',
    name: 'Facebook',
    color: 'blue',
    icon: (
      <svg className="w-8 h-8" fill="currentColor" viewBox="0 0 24 24">
        <path d="M24 12.073c0-6.627-5.373-12-12-12s-12 5.373-12 12c0 5.99 4.388 10.954 10.125 11.854v-8.385H7.078v-3.47h3.047V9.43c0-3.007 1.792-4.669 4.533-4.669 1.312 0 2.686.235 2.686.235v2.953H15.83c-1.491 0-1.956.925-1.956 1.874v2.25h3.328l-.532 3.47h-2.796v8.385C19.612 23.027 24 18.062 24 12.073z"/>
      </svg>
    )
  },
  {
    id: 'instagram',
    name: 'Instagram',
    color: 'pink',
    icon: (
      <svg className="w-8 h-8" fill="currentColor" viewBox="0 0 24 24">
        <path d="M12 2.163c3.204 0 3.584.012 4.85.07 3.252.148 4.771 1.691 4.919 4.919.058 1.265.069 1.645.069 4.849 0 3.205-.012 3.584-.069 4.849-.149 3.225-1.664 4.771-4.919 4.919-1.266.058-1.644.07-4.85.07-3.204 0-3.584-.012-4.849-.07-3.26-.149-4.771-1.699-4.919-4.92-.058-1.265-.07-1.644-.07-4.849 0-3.204.013-3.583.07-4.849.149-3.227 1.664-4.771 4.919-4.919 1.266-.057 1.645-.069 4.849-.069zm0-2.163c-3.259 0-3.667.014-4.947.072-4.358.2-6.78 2.618-6.98 6.98-.059 1.281-.073 1.689-.073 4.948 0 3.259.014 3.668.072 4.948.2 4.358 2.618 6.78 6.98 6.98 1.281.058 1.689.072 4.948.072 3.259 0 3.668-.014 4.948-.072 4.354-.2 6.782-2.618 6.979-6.98.059-1.28.073-1.689.073-4.948 0-3.259-.014-3.667-.072-4.947-.196-4.354-2.617-6.78-6.979-6.98-1.281-.059-1.69-.073-4.949-.073zm0 5.838c-3.403 0-6.162 2.759-6.162 6.162s2.759 6.163 6.162 6.163 6.162-2.759 6.162-6.163c0-3.403-2.759-6.162-6.162-6.162zm0 10.162c-2.209 0-4-1.79-4-4 0-2.209 1.791-4 4-4s4 1.791 4 4c0 2.21-1.791 4-4 4zm6.406-11.845c-.796 0-1.441.645-1.441 1.44s.645 1.44 1.441 1.44c.795 0 1.439-.645 1.439-1.44s-.644-1.44-1.439-1.44z"/>
      </svg>
    )
  }
  // LinkedIn temporarily removed
  // {
  //   id: 'linkedin',
  //   name: 'LinkedIn',
  //   color: 'indigo',
  //   icon: (
  //     <svg className="w-8 h-8" fill="currentColor" viewBox="0 0 24 24">
  //       <path d="M20.447 20.452h-3.554v-5.569c0-1.328-.027-3.037-1.852-3.037-1.853 0-2.136 1.445-2.136 2.939v5.667H9.351V9h3.414v1.561h.046c.477-.9 1.637-1.85 3.37-1.85 3.601 0 4.267 2.37 4.267 5.455v6.286zM5.337 7.433c-1.144 0-2.063-.926-2.063-2.065 0-1.138.92-2.063 2.063-2.063 1.14 0 2.064.925 2.064 2.063 0 1.139-.925 2.065-2.064 2.065zm1.782 13.019H3.555V9h3.564v11.452zM22.225 0H1.771C.792 0 0 .774 0 1.729v20.542C0 23.227.792 24 1.771 24h20.451C23.2 24 24 23.227 24 22.271V1.729C24 .774 23.2 0 22.222 0h.003z"/>
  //     </svg>
  //   )
  // }
];

// Color classes for platform cards
const COLOR_CLASSES = {
  blue: {
    border: 'border-blue-500',
    bg: 'bg-blue-50',
    text: 'text-blue-600',
    hover: 'hover:border-blue-600'
  },
  pink: {
    border: 'border-pink-500',
    bg: 'bg-pink-50',
    text: 'text-pink-600',
    hover: 'hover:border-pink-600'
  },
  indigo: {
    border: 'border-indigo-500',
    bg: 'bg-indigo-50',
    text: 'text-indigo-600',
    hover: 'hover:border-indigo-600'
  }
};

function AnalyzePage() {
  // State for the search phase
  const [identifier, setIdentifier] = useState('');
  const [identifierType, setIdentifierType] = useState('');
  const [selectedPlatform, setSelectedPlatform] = useState(null); // Single platform selection
  const [isSearching, setIsSearching] = useState(false);
  const [searchResults, setSearchResults] = useState(null);
  
  // Transliteration state
  const [showTransliterationSelector, setShowTransliterationSelector] = useState(false);
  const [transliterationData, setTransliterationData] = useState(null);
  const [isCheckingTransliteration, setIsCheckingTransliteration] = useState(false);
  const [actualSearchIdentifier, setActualSearchIdentifier] = useState('');

  // State for the analysis phase
  const [selectedProfiles, setSelectedProfiles] = useState(new Map()); // Map<platform, profileId>
  const [isAnalyzing, setIsAnalyzing] = useState(false);
  const [analysisProgress, setAnalysisProgress] = useState({
    status: 'idle',
    platforms: {},
    piiCount: 0,
    profileCount: 0,
    currentPhase: 'Preparing analysis...',
    messages: [],
    startTime: null,
    elapsedSeconds: 0
  });
  const [analysisOptions, setAnalysisOptions] = useState({
    scrape_posts: true,
    max_posts: 20,
    detect_impersonations: true,
    extract_pii: true,
    generate_report: true
  });

  const { showNotification } = useNotification();
  const { user } = useAuth();
  const navigate = useNavigate();

  // Handle platform selection — only one platform at a time
  const togglePlatform = (platformId) => {
    setSelectedPlatform(prev => (prev === platformId ? null : platformId));
  };

  // Check for Sinhala and get transliterations
  const checkTransliteration = async (e) => {
    e.preventDefault();
    
    if (!identifier.trim()) {
      showNotification('Please enter an identifier to search for', 'error');
      return;
    }

    if (!selectedPlatform) {
      showNotification('Please select a platform (Instagram or Facebook) to search', 'error');
      return;
    }

    // Check if input contains Sinhala characters
    const sinhalaRegex = /[\u0D80-\u0DFF]/;
    const hasSinhala = sinhalaRegex.test(identifier);

    if (hasSinhala) {
      // Get transliterations
      setIsCheckingTransliteration(true);
      try {
        const result = await transliterate(identifier.trim());
        setTransliterationData(result);
        setShowTransliterationSelector(true);
      } catch (error) {
        console.error('Transliteration failed:', error);
        showNotification('Transliteration failed. Searching with original text.', 'warning');
        // Proceed with original identifier
        performSearch(identifier.trim());
      } finally {
        setIsCheckingTransliteration(false);
      }
    } else {
      // No Sinhala detected, proceed directly
      performSearch(identifier.trim());
    }
  };

  // Handle transliteration variant selection
  const handleTransliterationSelect = (selectedVariant) => {
    setActualSearchIdentifier(selectedVariant);
    setShowTransliterationSelector(false);
    performSearch(selectedVariant);
  };

  // Cancel transliteration and go back
  const handleTransliterationCancel = () => {
    setShowTransliterationSelector(false);
    setTransliterationData(null);
  };

  // Perform the actual search
  const performSearch = async (searchIdentifier) => {
    setIsSearching(true);
    setSearchResults(null);
    setSelectedProfiles(new Map());

    try {
      const results = await searchPlatforms({
        identifier: searchIdentifier,
        identifier_type: identifierType || undefined,
        platforms: [selectedPlatform], // Single platform per scan
        max_results_per_platform: 6
      });

      setSearchResults(results);
      
      if (results.total_profiles_found === 0) {
        showNotification('No profiles found. Try a different search term.', 'warning');
      } else {
        showNotification(
          `Found ${results.total_profiles_found} profiles across ${results.platforms_searched.length} platforms`,
          'success'
        );
      }
    } catch (error) {
      console.error('Search failed:', error);
      showNotification(`Search failed: ${error.message}`, 'error');
    } finally {
      setIsSearching(false);
    }
  };

  // Handle profile selection — max 1 per platform
  const handleProfileToggle = (profileId, platform) => {
    const newSelected = new Map(selectedProfiles);
    if (newSelected.get(platform) === profileId) {
      newSelected.delete(platform);
    } else {
      newSelected.set(platform, profileId);
    }
    setSelectedProfiles(newSelected);
  };

  // Handle analysis (Phase 3)
  const handleAnalyze = async () => {
    if (selectedProfiles.size === 0) {
      showNotification('Please select at least one profile to analyze', 'error');
      return;
    }

    setIsAnalyzing(true);
    setAnalysisProgress({
      status: 'analyzing',
      platforms: {},
      piiCount: 0,
      profileCount: Array.from(selectedProfiles.values()).length,
      currentPhase: 'Initializing analysis...',
      messages: [{ text: 'Starting analysis of selected profiles', type: 'info', time: new Date() }],
      startTime: Date.now(),
      elapsedSeconds: 0
    });

    // Simulate progress updates during analysis
    const progressInterval = setInterval(() => {
      setAnalysisProgress(prev => ({
        ...prev,
        elapsedSeconds: Math.floor((Date.now() - (prev.startTime || Date.now())) / 1000)
      }));
    }, 1000);

    let analysisSucceeded = false;

    try {
      // Add initial progress message
      setAnalysisProgress(prev => ({
        ...prev,
        messages: [
          ...prev.messages,
          { text: 'Connecting to analysis engine...', type: 'platform', time: new Date() }
        ]
      }));

      const results = await analyzeSelectedProfiles({
        search_id: searchResults.search_id,
        selected_profile_ids: Array.from(selectedProfiles.values()),
        analysis_options: analysisOptions,
        platform_results: searchResults.platform_results,
        identifier: identifier
      });

      analysisSucceeded = true;

      // Success messages
      setAnalysisProgress(prev => ({
        ...prev,
        status: 'complete',
        currentPhase: 'Analysis complete!',
        piiCount: results.pii_count || 0,
        messages: [
          ...prev.messages,
          { text: `PII Extraction: Found ${results.pii_count || 0} data points`, type: 'success', time: new Date() },
          { text: 'Entity correlation completed', type: 'success', time: new Date() },
          { text: 'Preparing results...', type: 'success', time: new Date() }
        ]
      }));

      // Give user a moment to see completion
      await new Promise(resolve => setTimeout(resolve, 2000));

      // Navigate to results page with analysis data
      navigate('/results', { 
        state: { 
          analysisResults: results,
          searchIdentifier: identifier,
          workflowType: 'unified_scan'
        } 
      });

    } catch (error) {
      console.error('Analysis failed:', error);
      setAnalysisProgress(prev => ({
        ...prev,
        status: 'error',
        currentPhase: 'Analysis failed',
        messages: [
          ...prev.messages,
          { text: `Error: ${error.message}`, type: 'error', time: new Date() }
        ]
      }));
      showNotification(`Analysis failed: ${error.message}`, 'error');
    } finally {
      clearInterval(progressInterval);
      if (analysisSucceeded) {
        setIsAnalyzing(false);
      } else {
        // Keep modal open briefly so user can see the error, then close
        setTimeout(() => setIsAnalyzing(false), 4000);
      }
    }
  };

  // Platform emoji mapping for results
  const platformEmojis = {
    facebook: '📘',
    instagram: '📷',
    // linkedin: '💼', // Temporarily removed
    twitter: '𝕏',
    x: '𝕏'
  };

  return (
    <div className="min-h-screen bg-blue-50 py-12 px-4">
      <div className="max-w-4xl mx-auto">
        {/* Header */}
        <div className="text-center mb-8">
          <h1 className="text-4xl font-bold text-black mb-3">
            Digital Footprint Analysis
          </h1>
          <p className="text-slate-600">
            {searchResults 
              ? "Select your profiles for detailed analysis" 
              : "Enter a name or username to search across platforms"}
          </p>
        </div>

        {/* Transliteration Selector (Show when Sinhala is detected) */}
        {showTransliterationSelector && transliterationData && (
          <TransliterationSelector
            original={transliterationData.original}
            variants={transliterationData.variants}
            onSelect={handleTransliterationSelect}
            onCancel={handleTransliterationCancel}
          />
        )}

        {/* Phase 1: Search Form (Only show if no results yet and not showing transliteration selector) */}
        {!searchResults && !showTransliterationSelector && (
          <div className="bg-white rounded-2xl shadow-xl p-8">
            <form onSubmit={checkTransliteration} className="space-y-8">
              {/* Identifier Input */}
              <div>
                <label className="block text-sm font-medium text-slate-700 mb-2">
                  Enter Name or Username
                </label>
                <input
                  type="text"
                  value={identifier}
                  onChange={(e) => setIdentifier(e.target.value)}
                  placeholder="e.g., Dushan or දුෂාන්"
                  className="w-full px-4 py-3 border border-slate-300 rounded-xl focus:ring-2 focus:ring-blue-500 focus:border-blue-500 transition-all"
                  disabled={isSearching}
                />
                <p className="mt-2 text-xs text-slate-500">
                  Supports English and Sinhala (සිංහල) input
                </p>
              </div>

              {/* Platform Selection */}
              <div>
                <label className="block text-sm font-medium text-slate-700 mb-1 text-center">
                  Select a Platform
                </label>
                <p className="text-xs text-slate-500 text-center mb-3">Choose a platform to initiate scanning</p>
                
                <div className="flex flex-wrap gap-3 justify-center">
                  {PLATFORMS.map(platform => {
                    const colors = COLOR_CLASSES[platform.color];
                    const isSelected = selectedPlatform === platform.id;
                    
                    return (
                      <button
                        key={platform.id}
                        type="button"
                        onClick={() => togglePlatform(platform.id)}
                        className={`
                          inline-flex items-center gap-2 px-4 py-2.5 rounded-lg font-medium text-sm
                          transition-all duration-200
                          ${isSelected 
                            ? `${colors.bg} ${colors.text} ${colors.border} border-2 shadow-sm` 
                            : 'bg-white text-slate-400 border-2 border-slate-200 hover:border-slate-300'
                          }
                        `}
                      >
                        {/* Icon */}
                        <span className={`${isSelected ? '' : 'opacity-50'}`}>
                          {platform.icon}
                        </span>
                        
                        {/* Name */}
                        <span>{platform.name}</span>
                        
                        {/* Checkmark */}
                        {isSelected && (
                          <svg className="w-4 h-4 ml-1" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2.5} d="M5 13l4 4L19 7" />
                          </svg>
                        )}
                      </button>
                    );
                  })}
                </div>
                <p className="mt-3 text-xs text-slate-500 text-center">
                  {selectedPlatform ? `${selectedPlatform.charAt(0).toUpperCase() + selectedPlatform.slice(1)} selected` : 'No platform selected'}
                </p>
              </div>

              {/* Submit Button */}
              <button
                type="submit"
                disabled={isSearching || isCheckingTransliteration}
                className={`
                  w-full py-4 rounded-xl font-semibold text-white transition-all duration-200
                  ${(isSearching || isCheckingTransliteration)
                    ? 'bg-slate-400 cursor-not-allowed' 
                    : 'bg-blue-600 hover:bg-blue-700 shadow-lg hover:shadow-xl'
                  }
                `}
              >
                {isSearching ? (
                  <span className="flex items-center justify-center gap-2">
                    <svg className="animate-spin h-5 w-5" fill="none" viewBox="0 0 24 24">
                      <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" />
                      <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z" />
                    </svg>
                    Searching...
                  </span>
                ) : isCheckingTransliteration ? (
                  <span className="flex items-center justify-center gap-2">
                    <svg className="animate-spin h-5 w-5" fill="none" viewBox="0 0 24 24">
                      <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" />
                      <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z" />
                    </svg>
                    Checking transliteration...
                  </span>
                ) : (
                  'Start Analysis'
                )}
              </button>
            </form>

            {/* Info Box */}
            <div className="mt-6 bg-blue-50 border border-blue-100 rounded-xl p-4">
              <div className="flex items-start gap-3">
                <svg className="w-5 h-5 text-blue-500 flex-shrink-0 mt-0.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 16h-1v-4h-1m1-4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
                </svg>
                <div className="text-sm text-blue-700">
                  <strong>How it works:</strong>
                  <ol className="mt-2 space-y-1 list-decimal list-inside">
                    <li>Select platforms and enter the identifier to search</li>
                    <li>Review search results and select profiles that belong to you</li>
                    <li>We'll analyze only your selected profiles for PII and impersonation risks</li>
                  </ol>
                </div>
              </div>
            </div>
          </div>
        )}

      {/* Phase 2: Search Results - Profile Selection */}
      {searchResults && (
        <div className="bg-white rounded-2xl shadow-xl p-8">
          <div className="mb-6">
            <h2 className="text-2xl font-bold text-slate-900 mb-2">
              Select Your Profiles
            </h2>
            <p className="text-slate-600">
              Found {searchResults.total_profiles_found} profiles across {searchResults.platforms_searched.length} platforms. 
              Select the profiles that belong to you for analysis.
            </p>
          </div>

          {/* Sinhala Transliteration Notice */}
          {searchResults.transliterated_identifier && (
            <div className="mb-6 p-4 bg-blue-50 border border-blue-100 rounded-xl">
              <div className="flex items-start gap-3">
                <span className="text-2xl">🇱🇰</span>
                <div className="text-sm text-blue-700">
                  <strong>Sinhala detected:</strong> Searched using transliterated identifier 
                  <span className="font-mono bg-blue-100 px-2 py-0.5 rounded ml-1">
                    {searchResults.transliterated_identifier}
                  </span>
                </div>
              </div>
            </div>
          )}

          {/* Failed Platforms Warning */}
          {Object.keys(searchResults.platforms_failed).length > 0 && (
            <div className="mb-6 p-4 bg-yellow-50 border border-yellow-200 rounded-xl">
              <div className="flex items-start gap-3">
                <svg className="w-5 h-5 text-yellow-600 flex-shrink-0 mt-0.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z" />
                </svg>
                <div className="text-sm text-yellow-800">
                  <strong>Some platforms couldn't be searched:</strong>
                  <ul className="mt-2 space-y-1">
                    {Object.entries(searchResults.platforms_failed).map(([platform, error]) => (
                      <li key={platform}>• {platform}: {error}</li>
                    ))}
                  </ul>
                </div>
              </div>
            </div>
          )}

          {/* Platform Results */}
          <div className="space-y-4">
            {Object.entries(searchResults.platform_results).map(([platform, profiles]) => {
              const platformObj = PLATFORMS.find(p => p.id === platform);
              const colors = platformObj ? COLOR_CLASSES[platformObj.color] : COLOR_CLASSES.slate;
              
              return (
                <div key={platform} className="border border-slate-200 rounded-xl p-5 bg-slate-50">
                  <h3 className={`text-lg font-semibold mb-4 flex items-center gap-2 ${colors.text}`}>
                    {platformEmojis[platform] || '🌐'} 
                    {platform.charAt(0).toUpperCase() + platform.slice(1)} 
                    <span className="text-sm text-slate-500 font-normal">
                      ({profiles.length} {profiles.length === 1 ? 'profile' : 'profiles'})
                    </span>
                  </h3>

                  <p className="text-xs text-slate-400 mb-3">Select 1 profile from this platform</p>

                  {profiles.length === 0 ? (
                    <p className="text-slate-500 italic text-sm">No profiles found on this platform</p>
                  ) : (
                    <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                      {profiles.map((profile) => {
                        const isSelected = selectedProfiles.get(platform) === profile.profile_id;
                        const initials = (profile.display_name || profile.name || '?')
                          .split(' ').slice(0, 2).map(w => w[0]).join('').toUpperCase();
                        return (
                        <div
                          key={profile.profile_id}
                          onClick={() => handleProfileToggle(profile.profile_id, platform)}
                          className={`
                            border-2 rounded-xl p-4 cursor-pointer transition-all duration-200
                            ${isSelected
                              ? `${colors.border} ${colors.bg} shadow-md`
                              : 'border-slate-200 bg-white hover:border-slate-300 hover:shadow-sm'
                            }
                          `}
                        >
                          <div className="flex items-start gap-3">
                            {/* Radio indicator */}
                            <div className={`
                              flex-shrink-0 w-5 h-5 rounded-full border-2 flex items-center justify-center mt-0.5 transition-colors
                              ${isSelected ? 'border-blue-500 bg-blue-500' : 'border-slate-300 bg-white'}
                            `}>
                              {isSelected && <div className="w-2 h-2 rounded-full bg-white" />}
                            </div>

                            {/* Profile Picture with initials fallback */}
                            <ProfileAvatar
                              url={profile.profile_picture_url}
                              initials={initials}
                              platform={platform}
                            />
                            
                            {/* Profile Info */}
                            <div className="flex-1 min-w-0">
                              <h4 className="font-semibold text-slate-900 truncate">
                                {profile.display_name || profile.name || 'Unknown Name'}
                              </h4>
                              {profile.username && (
                                <p className="text-sm text-slate-600">
                                  @{profile.username}
                                </p>
                              )}
                              {profile.bio && (
                                <p className="text-xs text-slate-500 mt-1 line-clamp-2">
                                  {profile.bio}
                                </p>
                              )}
                              <div className="flex items-center gap-2 mt-2">
                                {profile.location && (
                                  <span className="text-xs text-slate-500">
                                    📍 {profile.location}
                                  </span>
                                )}
                                {profile.verified && (
                                  <span className={`inline-flex items-center px-2 py-0.5 rounded-full text-xs font-medium ${colors.bg} ${colors.text}`}>
                                    ✓ Verified
                                  </span>
                                )}
                              </div>
                            </div>
                          </div>
                        </div>
                        );
                      })}
                    </div>
                  )}
                </div>
              );
            })}
          </div>

          {/* Analysis Options */}
          {selectedProfiles.size > 0 && (
            <div className="mt-6 p-5 bg-blue-50 border border-blue-100 rounded-xl">
              <h3 className="font-semibold text-slate-900 mb-4 flex items-center gap-2">
                <svg className="w-5 h-5 text-blue-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 6V4m0 2a2 2 0 100 4m0-4a2 2 0 110 4m-6 8a2 2 0 100-4m0 4a2 2 0 110-4m0 4v2m0-6V4m6 6v10m6-2a2 2 0 100-4m0 4a2 2 0 110-4m0 4v2m0-6V4" />
                </svg>
                Analysis Options
              </h3>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <label className="flex items-start gap-3 cursor-pointer">
                  <input
                    type="checkbox"
                    checked={analysisOptions.detect_impersonations}
                    onChange={(e) => setAnalysisOptions({...analysisOptions, detect_impersonations: e.target.checked})}
                    className="mt-1 w-4 h-4 text-blue-600 rounded focus:ring-blue-500"
                  />
                  <div>
                    <span className="text-sm font-medium text-slate-900">Detect impersonations</span>
                    <p className="text-xs text-slate-600 mt-0.5">Identify potential fake accounts</p>
                  </div>
                </label>
                <label className="flex items-start gap-3 cursor-pointer">
                  <input
                    type="checkbox"
                    checked={analysisOptions.extract_pii}
                    onChange={(e) => setAnalysisOptions({...analysisOptions, extract_pii: e.target.checked})}
                    className="mt-1 w-4 h-4 text-blue-600 rounded focus:ring-blue-500"
                  />
                  <div>
                    <span className="text-sm font-medium text-slate-900">Extract PII</span>
                    <p className="text-xs text-slate-600 mt-0.5">Find personal identifiable information</p>
                  </div>
                </label>
              </div>
            </div>
          )}

          {/* Analyze Button */}
          <div className="mt-8 flex items-center justify-between">
            <div className="text-sm text-slate-600">
              <span className="font-semibold text-slate-900">{selectedProfiles.size}</span> profile{selectedProfiles.size !== 1 ? 's' : ''} selected
              {selectedProfiles.size > 0 && (
                <span className="ml-1 text-slate-400">({Array.from(selectedProfiles.keys()).join(', ')})</span>
              )}
            </div>
            <button
              onClick={handleAnalyze}
              disabled={isAnalyzing || selectedProfiles.size === 0}
              className={`
                px-8 py-3 rounded-xl font-semibold text-white transition-all duration-200 flex items-center gap-2
                ${isAnalyzing || selectedProfiles.size === 0
                  ? 'bg-slate-400 cursor-not-allowed' 
                  : 'bg-blue-600 hover:bg-blue-700 shadow-lg hover:shadow-xl'
                }
              `}
            >
              {isAnalyzing ? (
                <>
                  <svg className="animate-spin h-5 w-5" fill="none" viewBox="0 0 24 24">
                    <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" />
                    <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z" />
                  </svg>
                  Analyzing...
                </>
              ) : (
                <>
                  Analyze Selected Profiles
                </>
              )}
            </button>
          </div>
        </div>
      )}

      {/* Analysis Modal Overlay */}
      {isAnalyzing && (
        <div className="fixed inset-0 bg-black/50 backdrop-blur-sm z-50 flex items-center justify-center p-4">
          <div className="bg-white rounded-2xl shadow-2xl max-w-5xl w-full max-h-[90vh] overflow-y-auto">
            {/* Modal Header */}
            <div className="sticky top-0 bg-blue-600 text-white p-6 border-b border-blue-700">
              <div className="flex items-center justify-between">
                <div className="flex items-center gap-3">
                  <svg className="w-8 h-8 animate-pulse" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 10V3L4 14h7v7l9-11h-7z" />
                  </svg>
                  <div>
                    <h2 className="text-2xl font-bold text-black mb-3">Digital Footprint Analysis</h2>
                    <p className="text-blue-100 text-sm mt-0.5">Analyzing {selectedProfiles.size} profile{selectedProfiles.size !== 1 ? 's' : ''}...</p>
                  </div>
                </div>
                <div className="text-right">
                  <div className="text-4xl font-bold">
                    {Math.floor(analysisProgress.elapsedSeconds / 60)}:{String(analysisProgress.elapsedSeconds % 60).padStart(2, '0')}
                  </div>
                  <div className="text-blue-100 text-sm">Elapsed Time</div>
                </div>
              </div>
            </div>

            {/* Modal Content */}
            <div className="p-8">
              <InteractiveScanDashboard 
                progress={analysisProgress} 
                isScanning={analysisProgress.status === 'analyzing'}
              />
            </div>
          </div>
        </div>
      )}
      </div>
    </div>
  );
}

export default AnalyzePage;
