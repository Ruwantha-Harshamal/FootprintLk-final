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
import { 
  Shield, 
  Search, 
  Activity, 
  ArrowRight, 
  ShieldAlert, 
  CheckCircle, 
  Info, 
  Settings,
  User,
  Facebook,
  Instagram,
  Linkedin,
  AlertTriangle
} from 'lucide-react';

// Route CDN image URLs through the backend proxy to bypass CDN hotlink/IP blocks
const proxiedUrl = (url) => {
  if (!url) return null;
  if (url.startsWith('data:') || url.startsWith('/')) return url;
  return `/api/proxy-image?url=${encodeURIComponent(url)}`;
};

// Profile avatar with initials fallback
function ProfileAvatar({ url, initials, platform }) {
  const [imgError, setImgError] = useState(false);
  const src = proxiedUrl(url);
  
  const platformColors = {
    facebook: 'bg-blue-600',
    instagram: 'bg-pink-500',
  };
  const bgColor = platformColors[platform] || 'bg-slate-400';

  if (!url || imgError || !src) {
    return (
      <div className={`flex-shrink-0 w-12 h-12 rounded-full ${bgColor} flex items-center justify-center border-2 border-white shadow-sm`}>
        <span className="text-white font-bold text-sm">{initials || '?'}</span>
      </div>
    );
  }
  return (
    <img
      src={src}
      alt="Profile"
      className="flex-shrink-0 w-12 h-12 rounded-full object-cover border-2 border-slate-200"
      onError={() => setImgError(true)}
    />
  );
}

// Platform configurations
const PLATFORMS = [
  {
    id: 'facebook',
    name: 'Facebook',
    color: 'blue',
    icon: <Facebook className="w-8 h-8" />
  },
  {
    id: 'instagram',
    name: 'Instagram',
    color: 'pink',
    icon: <Instagram className="w-8 h-8" />
  }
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
  const [identifierType, setIdentifierType] = useState('name'); // Default to name
  const [selectedPlatforms, setSelectedPlatforms] = useState(['facebook', 'instagram']); // Multi-platform by default
  const [isSearching, setIsSearching] = useState(false);
  const [searchResults, setSearchResults] = useState(null);
  
  // Transliteration state
  const [showTransliterationSelector, setShowTransliterationSelector] = useState(false);
  const [transliterationData, setTransliterationData] = useState(null);
  const [isCheckingTransliteration, setIsCheckingTransliteration] = useState(false);
  const [actualSearchIdentifier, setActualSearchIdentifier] = useState('');
  const [scanMode, setScanMode] = useState('light'); // 'light' or 'deep'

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
    scrape_posts: false,
    max_posts: 10,
    detect_impersonations: true,
    extract_pii: true,
    generate_report: true,
    deep_scan: false
  });

  const { showNotification } = useNotification();
  const { user } = useAuth();
  const navigate = useNavigate();

  // Handle platform selection — multi-platform support
  const togglePlatform = (platformId) => {
    setSelectedPlatforms(prev => 
      prev.includes(platformId) 
        ? prev.filter(p => p !== platformId) 
        : [...prev, platformId]
    );
  };

  // Check for Sinhala and get transliterations
  const checkTransliteration = async (e) => {
    e.preventDefault();
    
    if (!identifier.trim()) {
      showNotification('Please enter an identifier to search for', 'error');
      return;
    }

    if (selectedPlatforms.length === 0) {
      showNotification('Please select at least one platform to search', 'error');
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
        identifier_type: identifierType,
        platforms: selectedPlatforms,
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
        identifier: actualSearchIdentifier || identifier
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
        <div className="text-center mb-12">
          <h1 className="text-5xl font-bold text-slate-900 mb-4 tracking-tight">
            Digital Footprint Analysis
          </h1>
          <p className="text-slate-500 text-lg font-medium">
            {searchResults 
              ? "Select your profiles for detailed analysis" 
              : "Enter a name or username to search across platforms"}
          </p>
        </div>

        {/* Transliteration Selector (Show when Sinhala is detected) */}
        {showTransliterationSelector && transliterationData && (
          <TransliterationSelector
            original={transliterationData.original}
            variants={[
              ...(transliterationData.transliterations || []),
              ...(transliterationData.variants || [])
            ].filter((v, i, a) => a.indexOf(v) === i)}
            onSelect={handleTransliterationSelect}
            onCancel={handleTransliterationCancel}
          />
        )}

        {/* Phase 1: Search Form (Only show if no results yet and not showing transliteration selector) */}
        {!searchResults && !showTransliterationSelector && (
          <div className="bg-white rounded-2xl shadow-xl p-8">
            <form onSubmit={checkTransliteration} className="space-y-8">
              {/* Identifier Type Selector */}
              <div className="flex justify-center gap-4 mb-4">
                {['name', 'username', 'email'].map((type) => (
                  <button
                    key={type}
                    type="button"
                    onClick={() => setIdentifierType(type)}
                    className={`
                      px-6 py-2 rounded-full text-xs font-black uppercase tracking-widest transition-all
                      ${identifierType === type 
                        ? 'bg-blue-600 text-white shadow-lg' 
                        : 'bg-slate-100 text-slate-400 hover:bg-slate-200'
                      }
                    `}
                  >
                    {type}
                  </button>
                ))}
              </div>

              {/* Identifier Input */}
              <div>
                <label className="block text-sm font-bold text-slate-700 mb-2">
                  Enter {identifierType.charAt(0).toUpperCase() + identifierType.slice(1)}
                </label>
                <input
                  type="text"
                  value={identifier}
                  onChange={(e) => setIdentifier(e.target.value)}
                  placeholder={
                    identifierType === 'name' ? "e.g., Dushan or දුෂාන්" :
                    identifierType === 'username' ? "e.g., dushan_01" :
                    "e.g., dushan@example.lk"
                  }
                  className="w-full px-6 py-4 border-2 border-slate-100 rounded-2xl focus:ring-4 focus:ring-blue-500/10 focus:border-blue-500 transition-all text-lg font-medium"
                  disabled={isSearching}
                />
                <p className="mt-3 text-xs text-slate-400 font-medium">
                  {identifierType === 'name' ? 'Supports English and Sinhala (සිංහල) input' : `Enter a valid ${identifierType} for better results`}
                </p>
              </div>

              {/* Platform Selection */}
              <div>
                <label className="block text-sm font-medium text-slate-700 mb-1 text-center">
                  Select a Platform
                </label>
                <p className="text-xs text-slate-500 text-center mb-3">Choose a platform to initiate scanning</p>
                
                <div className="flex flex-wrap gap-4 justify-center">
                  {PLATFORMS.map(platform => {
                    const colors = COLOR_CLASSES[platform.color];
                    const isSelected = selectedPlatforms.includes(platform.id);
                    
                    return (
                      <button
                        key={platform.id}
                        type="button"
                        onClick={() => togglePlatform(platform.id)}
                        className={`
                          inline-flex items-center gap-3 px-6 py-3 rounded-xl font-bold text-sm
                          transition-all duration-300
                          ${isSelected 
                            ? `${colors.bg} ${colors.text} ${colors.border} border-2 shadow-xl shadow-blue-100/50` 
                            : 'bg-white text-slate-400 border-2 border-slate-100 hover:border-slate-200'
                          }
                        `}
                      >
                        {/* Icon */}
                        <span className={`${isSelected ? '' : 'opacity-40'}`}>
                          {platform.icon}
                        </span>
                        
                        {/* Name */}
                        <span>{platform.name}</span>
                        
                        {/* Checkmark */}
                        {isSelected && (
                          <div className="w-5 h-5 bg-blue-600 rounded-full flex items-center justify-center">
                            <CheckCircle className="w-3 h-3 text-white" />
                          </div>
                        )}
                      </button>
                    );
                  })}
                </div>
              </div>

              {/* Scan Mode Toggle */}
              <div>
                <label className="block text-sm font-bold text-slate-700 mb-3 text-center">
                  Choose Scan Intensity
                </label>
                <div className="flex gap-4 p-2 bg-slate-100 rounded-2xl max-w-sm mx-auto">
                  <button
                    type="button"
                    onClick={() => {
                      setScanMode('light');
                      setAnalysisOptions(prev => ({ ...prev, deep_scan: false, scrape_posts: false }));
                    }}
                    className={`flex-1 py-3 rounded-xl font-bold text-sm transition-all ${
                      scanMode === 'light' ? 'bg-white text-blue-600 shadow-md' : 'text-slate-500 hover:text-slate-700'
                    }`}
                  >
                    Light Scan
                  </button>
                  <button
                    type="button"
                    onClick={() => {
                      setScanMode('deep');
                      setAnalysisOptions(prev => ({ ...prev, deep_scan: true, scrape_posts: true, max_posts: 50 }));
                    }}
                    className={`flex-1 py-3 rounded-xl font-bold text-sm transition-all ${
                      scanMode === 'deep' ? 'bg-white text-purple-600 shadow-md' : 'text-slate-500 hover:text-slate-700'
                    }`}
                  >
                    Deep Scan
                  </button>
                </div>
                <p className="mt-3 text-[10px] text-center font-bold text-slate-400 uppercase tracking-widest">
                  {scanMode === 'light' ? 'Fast search via public dorking' : 'Exhaustive search via session cookies'}
                </p>
              </div>

              {/* Submit Button */}
              <button
                type="submit"
                disabled={isSearching || isCheckingTransliteration || showTransliterationSelector}
                className={`
                  w-full py-4 rounded-xl font-semibold text-white transition-all duration-200
                  ${(isSearching || isCheckingTransliteration || showTransliterationSelector)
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
        <div className="bg-white rounded-[2rem] shadow-2xl shadow-blue-100/50 p-10 border border-slate-100">
          <div className="mb-8">
            <h2 className="text-3xl font-bold text-slate-900 mb-3 tracking-tight">
              Select Your Profiles
            </h2>
            <p className="text-slate-500 font-medium">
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
                <div key={platform} className="border border-red-100 rounded-2xl p-6 bg-white">
                  <h3 className={`text-xl font-bold mb-4 flex items-center gap-2 text-pink-600`}>
                    {platformEmojis[platform] || '🌐'} 
                    {platform.charAt(0).toUpperCase() + platform.slice(1)} 
                    <span className="text-sm text-slate-400 font-bold">
                      ({profiles.length} {profiles.length === 1 ? 'profile' : 'profiles'})
                    </span>
                  </h3>

                  <p className="text-[11px] font-bold text-blue-300 uppercase tracking-widest mb-6">Select 1 profile from this platform</p>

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
                            border-2 rounded-2xl p-5 cursor-pointer transition-all duration-300 relative
                            ${isSelected
                              ? `border-pink-500 bg-white shadow-xl shadow-pink-100/50 ring-4 ring-pink-50/50`
                              : 'border-slate-100 bg-white hover:border-slate-200 hover:shadow-lg'
                            }
                          `}
                        >
                          <div className="flex items-center gap-4">
                            {/* Radio indicator */}
                            <div className={`
                              flex-shrink-0 w-6 h-6 rounded-full border-2 flex items-center justify-center transition-all
                              ${isSelected ? 'border-blue-500 bg-blue-500 shadow-lg shadow-blue-200' : 'border-slate-200 bg-white'}
                            `}>
                              {isSelected && <div className="w-2.5 h-2.5 rounded-full bg-white" />}
                            </div>

                            {/* Profile Picture with initials fallback */}
                            <ProfileAvatar
                              url={profile.profile_picture_url}
                              initials={initials}
                              platform={platform}
                            />
                            
                            {/* Profile Info */}
                            <div className="flex-1 min-w-0">
                              <h4 className="font-bold text-slate-900 truncate text-lg">
                                {profile.display_name || profile.name || 'Unknown Name'}
                              </h4>
                              {profile.username && (
                                <p className="text-sm text-slate-500 font-medium">
                                  @{profile.username}
                                </p>
                              )}
                              {profile.verified && (
                                <div className="mt-1">
                                  <Badge className="bg-pink-50 text-pink-600 border-none font-bold text-[10px] px-2.5 py-0">
                                    ✓ Verified
                                  </Badge>
                                </div>
                              )}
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
            <div className="mt-10 p-8 bg-[#f0f7ff] border border-blue-100 rounded-[1.5rem]">
              <h3 className="font-bold text-slate-900 mb-6 flex items-center gap-2.5">
                <Settings className="w-5 h-5 text-blue-600" />
                Analysis Options
              </h3>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
                <label className="flex items-center gap-4 cursor-pointer group">
                  <div className="relative flex items-center">
                    <input
                      type="checkbox"
                      checked={analysisOptions.detect_impersonations}
                      onChange={(e) => setAnalysisOptions({...analysisOptions, detect_impersonations: e.target.checked})}
                      className="w-6 h-6 text-blue-600 rounded-md border-2 border-slate-300 focus:ring-blue-500 transition-all"
                    />
                  </div>
                  <div>
                    <span className="text-base font-bold text-slate-900 group-hover:text-blue-600 transition-colors">Detect impersonations</span>
                    <p className="text-sm text-slate-500 font-medium">Identify potential fake accounts</p>
                  </div>
                </label>
                <label className="flex items-center gap-4 cursor-pointer group">
                  <div className="relative flex items-center">
                    <input
                      type="checkbox"
                      checked={analysisOptions.extract_pii}
                      onChange={(e) => setAnalysisOptions({...analysisOptions, extract_pii: e.target.checked})}
                      className="w-6 h-6 text-blue-600 rounded-md border-2 border-slate-300 focus:ring-blue-500 transition-all"
                    />
                  </div>
                  <div>
                    <span className="text-base font-bold text-slate-900 group-hover:text-blue-600 transition-colors">Extract PII</span>
                    <p className="text-sm text-slate-500 font-medium">Find personal identifiable information</p>
                  </div>
                </label>
              </div>
            </div>
          )}

          {/* Analyze Button */}
          <div className="mt-12 flex items-center justify-between">
            <div className="text-lg font-bold text-slate-900">
              {selectedProfiles.size} profile selected <span className="text-slate-400 font-medium">({Array.from(selectedProfiles.keys()).join(', ')})</span>
            </div>
            <button
              onClick={handleAnalyze}
              disabled={isAnalyzing || selectedProfiles.size === 0}
              className={`
                px-10 py-4 rounded-xl font-bold text-lg text-white transition-all duration-300 flex items-center gap-3
                ${isAnalyzing || selectedProfiles.size === 0
                  ? 'bg-slate-300 cursor-not-allowed' 
                  : 'bg-blue-600 hover:bg-blue-700 shadow-xl shadow-blue-200 hover:scale-[1.02] active:scale-[0.98]'
                }
              `}
            >
              {isAnalyzing ? (
                <>
                  <Activity className="animate-pulse h-6 w-6" />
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
            <div className="sticky top-0 bg-blue-600 text-white p-6 border-b border-blue-700 z-10">
              <div className="flex items-center justify-between">
                <div className="flex items-center gap-3">
                  <div className="w-12 h-12 bg-blue-500 rounded-xl flex items-center justify-center shadow-lg">
                    <Activity className="w-8 h-8 animate-pulse" />
                  </div>
                  <div>
                    <h2 className="text-2xl font-bold text-white tracking-tight">Digital Footprint Analysis</h2>
                    <p className="text-blue-100 text-sm font-medium">Analyzing {selectedProfiles.size} profile{selectedProfiles.size !== 1 ? 's' : ''}...</p>
                  </div>
                </div>
                <div className="text-right">
                  <div className="text-3xl font-black text-white">
                    {(() => {
                      const mins = Math.floor(analysisProgress.elapsedSeconds / 60);
                      const secs = analysisProgress.elapsedSeconds % 60;
                      return `${mins}:${secs.toString().padStart(2, '0')}`;
                    })()}
                  </div>
                  <div className="text-[10px] font-black uppercase tracking-widest text-blue-200">Elapsed Time</div>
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
