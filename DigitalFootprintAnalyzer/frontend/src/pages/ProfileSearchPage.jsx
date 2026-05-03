// =============================================================================
// PROFILE SEARCH PAGE
// =============================================================================
// Two-phase workflow: Search platforms for profiles, then analyze selected ones
// =============================================================================

import React, { useState } from 'react';
import { searchPlatforms, analyzeSelectedProfiles, transliterate } from '../services/api';
import { useNotification } from '../context/NotificationContext';
import { useAuth } from '../context/AuthContext';
import { useNavigate } from 'react-router-dom';
import TransliterationSelector from '../components/TransliterationSelector';

// Route CDN image URLs through the backend proxy to bypass CDN hotlink/IP blocks
// (Instagram CDN denies requests that come directly from a browser origin).
const proxiedUrl = (url) => {
  if (!url) return null;
  if (url.startsWith('data:') || url.startsWith('/')) return url;
  return `/api/proxy-image?url=${encodeURIComponent(url)}`;
};

const platformAvatarColors = {
  facebook:  'bg-blue-600',
  instagram: 'bg-pink-500',
  linkedin:  'bg-indigo-600',
  twitter:   'bg-sky-500',
  x:         'bg-gray-800',
};

const ProfileAvatar = ({ url, name, platform }) => {
  const [imgError, setImgError] = React.useState(false);
  const initials = (name || '?')
    .trim().split(/\s+/).map(w => w[0]).join('').toUpperCase().slice(0, 2);
  const colorClass = platformAvatarColors[platform] || 'bg-gray-500';
  const src = proxiedUrl(url);

  if (!imgError && src) {
    return (
      <img
        src={src}
        alt={name || 'Profile'}
        className="w-12 h-12 rounded-full object-cover flex-shrink-0"
        onError={() => setImgError(true)}
      />
    );
  }
  return (
    <div className={`w-12 h-12 rounded-full flex-shrink-0 flex items-center justify-center text-white font-bold text-sm ${colorClass}`}>
      {initials}
    </div>
  );
};

const ProfileSearchPage = () => {
  // State for the search phase
  const [identifier, setIdentifier] = useState('');
  const [identifierType, setIdentifierType] = useState('');
  const [isSearching, setIsSearching] = useState(false);
  const [searchResults, setSearchResults] = useState(null);
  
  // Transliteration state
  const [showTransliterationSelector, setShowTransliterationSelector] = useState(false);
  const [transliterationData, setTransliterationData] = useState(null);
  const [isCheckingTransliteration, setIsCheckingTransliteration] = useState(false);

  // State for the analysis phase
  const [selectedProfiles, setSelectedProfiles] = useState(new Set());
  const [isAnalyzing, setIsAnalyzing] = useState(false);
  const [analysisOptions, setAnalysisOptions] = useState({
    scrape_posts: false,
    max_posts: 10,
    detect_impersonations: true,
    extract_pii: true,
    generate_report: false
  });

  const { showNotification } = useNotification();
  const { user } = useAuth();
  const navigate = useNavigate();

  // Check for Sinhala and get transliterations
  const checkTransliteration = async (e) => {
    e.preventDefault();
    
    if (!identifier.trim()) {
      showNotification('Please enter an identifier to search for', 'error');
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
    setSelectedProfiles(new Set());

    try {
      const results = await searchPlatforms({
        identifier: searchIdentifier,
        identifier_type: identifierType || undefined,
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

  // Handle profile selection
  const handleProfileToggle = (profileId) => {
    const newSelected = new Set(selectedProfiles);
    if (newSelected.has(profileId)) {
      newSelected.delete(profileId);
    } else {
      newSelected.add(profileId);
    }
    setSelectedProfiles(newSelected);
  };

  // Handle analysis (Phase 2)
  const handleAnalyze = async () => {
    if (selectedProfiles.size === 0) {
      showNotification('Please select at least one profile to analyze', 'error');
      return;
    }

    setIsAnalyzing(true);

    try {
      const results = await analyzeSelectedProfiles({
        search_id: searchResults.search_id,
        selected_profile_ids: Array.from(selectedProfiles),
        analysis_options: analysisOptions
      });

      // Navigate to results page with analysis data
      navigate('/results', { 
        state: { 
          analysisResults: results,
          searchIdentifier: identifier,
          workflowType: 'profile_search'
        } 
      });

    } catch (error) {
      console.error('Analysis failed:', error);
      showNotification(`Analysis failed: ${error.message}`, 'error');
    } finally {
      setIsAnalyzing(false);
    }
  };

  // Platform emoji mapping
  const platformEmojis = {
    facebook: '📘',
    instagram: '📷',
    linkedin: '💼',
    twitter: '𝕏',
    x: '𝕏'
  };

  return (
    <div className="max-w-6xl mx-auto p-6">
      <div className="text-center mb-8">
        <h1 className="text-3xl font-bold text-gray-800 dark:text-white mb-4">
          🔍 Platform Profile Search
        </h1>
        <p className="text-gray-600 dark:text-gray-300 max-w-2xl mx-auto">
          First, we'll search for profiles across platforms that match your identifier. 
          Then you can select which profiles are actually yours for detailed analysis.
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

      {/* Phase 1: Search Form (Only show if not showing transliteration selector) */}
      {!showTransliterationSelector && (
      <div className="bg-white dark:bg-gray-800 rounded-lg shadow-md p-6 mb-8">
        <h2 className="text-xl font-semibold text-gray-800 dark:text-white mb-4">
          Step 1: Search for Profiles
        </h2>
        
        <form onSubmit={checkTransliteration} className="space-y-4">
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <div className="md:col-span-2">
              <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                Search Term
              </label>
              <input
                type="text"
                value={identifier}
                onChange={(e) => setIdentifier(e.target.value)}
                placeholder="Enter name, email, or username..."
                className="w-full px-4 py-2 border border-gray-300 dark:border-gray-600 rounded-lg 
                         bg-white dark:bg-gray-700 text-gray-900 dark:text-white
                         focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                required
              />
            </div>
            
            <div>
              <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                Type (Optional)
              </label>
              <select
                value={identifierType}
                onChange={(e) => setIdentifierType(e.target.value)}
                className="w-full px-4 py-2 border border-gray-300 dark:border-gray-600 rounded-lg 
                         bg-white dark:bg-gray-700 text-gray-900 dark:text-white
                         focus:ring-2 focus:ring-blue-500 focus:border-transparent"
              >
                <option value="">Auto-detect</option>
                <option value="name">Name</option>
                <option value="email">Email</option>
                <option value="username">Username</option>
              </select>
            </div>
          </div>

          <button
            type="submit"
            disabled={isSearching || isCheckingTransliteration || !identifier.trim()}
            className="w-full md:w-auto px-6 py-2 bg-blue-600 hover:bg-blue-700 disabled:bg-gray-400 
                     text-white rounded-lg transition-colors duration-200 flex items-center justify-center gap-2"
          >
            {isSearching ? (
              <>
                <div className="animate-spin rounded-full h-5 w-5 border-b-2 border-white"></div>
                Searching...
              </>
            ) : isCheckingTransliteration ? (
              <>
                <div className="animate-spin rounded-full h-5 w-5 border-b-2 border-white"></div>
                Checking transliteration...
              </>
            ) : (
              <>
                🔍 Search Platforms
              </>
            )}
          </button>
        </form>
      </div>
      )}

      {/* Phase 1 Results: Platform Search Results */}
      {searchResults && (
        <div className="bg-white dark:bg-gray-800 rounded-lg shadow-md p-6 mb-8">
          <h2 className="text-xl font-semibold text-gray-800 dark:text-white mb-4">
            Step 2: Select Your Profiles
          </h2>
          
          <div className="mb-4">
            <p className="text-gray-600 dark:text-gray-300">
              Found {searchResults.total_profiles_found} profiles across {searchResults.platforms_searched.length} platforms. 
              Select the profiles that belong to you:
            </p>
            {searchResults.transliterated_identifier && (
              <div className="mt-2 p-3 bg-blue-50 dark:bg-blue-900/20 border border-blue-200 dark:border-blue-700 rounded-lg">
                <p className="text-sm text-blue-800 dark:text-blue-300">
                  🇱🇰 <strong>Sinhala detected:</strong> Searched using transliterated identifier "{searchResults.transliterated_identifier}"
                </p>
              </div>
            )}
          </div>

          {/* Failed platforms warning */}
          {Object.keys(searchResults.platforms_failed).length > 0 && (
            <div className="mb-4 p-4 bg-yellow-100 dark:bg-yellow-900 rounded-lg">
              <h4 className="font-medium text-yellow-800 dark:text-yellow-200">
                ⚠️ Some platforms couldn't be searched:
              </h4>
              <ul className="text-yellow-700 dark:text-yellow-300 text-sm mt-1">
                {Object.entries(searchResults.platforms_failed).map(([platform, error]) => (
                  <li key={platform}>• {platform}: {error}</li>
                ))}
              </ul>
            </div>
          )}

          {/* Platform Results */}
          <div className="space-y-6">
            {Object.entries(searchResults.platform_results).map(([platform, profiles]) => (
              <div key={platform} className="border border-gray-200 dark:border-gray-600 rounded-lg p-4">
                <h3 className="text-lg font-medium text-gray-800 dark:text-white mb-3 flex items-center gap-2">
                  {platformEmojis[platform] || '🌐'} {platform.charAt(0).toUpperCase() + platform.slice(1)} 
                  <span className="text-sm text-gray-500 dark:text-gray-400">
                    ({profiles.length} profiles)
                  </span>
                </h3>

                {profiles.length === 0 ? (
                  <p className="text-gray-500 dark:text-gray-400 italic">No profiles found on this platform</p>
                ) : (
                  <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
                    {profiles.map((profile) => (
                      <div
                        key={profile.profile_id}
                        className={`border rounded-lg p-4 cursor-pointer transition-all duration-200 ${
                          selectedProfiles.has(profile.profile_id)
                            ? 'border-blue-500 bg-blue-50 dark:bg-blue-900/20'
                            : 'border-gray-200 dark:border-gray-600 hover:border-gray-300'
                        }`}
                        onClick={() => handleProfileToggle(profile.profile_id)}
                      >
                        <div className="flex items-start gap-3">
                          <input
                            type="checkbox"
                            checked={selectedProfiles.has(profile.profile_id)}
                            onChange={() => {}} // Handled by parent click
                            className="mt-1"
                          />
                          
                          <ProfileAvatar
                            url={profile.profile_picture_url}
                            name={profile.display_name || profile.name}
                            platform={platform}
                          />
                          
                          <div className="flex-1 min-w-0">
                            <h4 className="font-medium text-gray-800 dark:text-white truncate">
                              {profile.display_name || profile.name || 'Unknown Name'}
                            </h4>
                            {profile.username && (
                              <p className="text-sm text-gray-500 dark:text-gray-400">
                                @{profile.username}
                              </p>
                            )}
                            {profile.profile_url && (
                              <a
                                href={profile.profile_url}
                                target="_blank"
                                rel="noopener noreferrer"
                                onClick={(e) => e.stopPropagation()}
                                className="text-xs text-blue-600 dark:text-blue-400 hover:underline block mt-1 truncate"
                              >
                                🔗 {profile.profile_url}
                              </a>
                            )}
                            {profile.bio && (
                              <p className="text-sm text-gray-600 dark:text-gray-300 mt-1 line-clamp-2">
                                {profile.bio}
                              </p>
                            )}
                            <div className="flex items-center gap-3 mt-1 flex-wrap">
                              {profile.follower_count && (
                                <span className="text-xs text-gray-500 dark:text-gray-400">
                                  👥 {profile.follower_count.toLocaleString()} followers
                                </span>
                              )}
                              {profile.location && (
                                <span className="text-xs text-gray-500 dark:text-gray-400">
                                  📍 {profile.location}
                                </span>
                              )}
                              {profile.verified && (
                                <span className="inline-flex items-center px-2 py-0.5 rounded-full text-xs bg-blue-100 text-blue-800 dark:bg-blue-900 dark:text-blue-200">
                                  ✓ Verified
                                </span>
                              )}
                            </div>
                          </div>
                        </div>
                      </div>
                    ))}
                  </div>
                )}
              </div>
            ))}
          </div>

          {/* Analysis Options */}
          {searchResults.total_profiles_found > 0 && (
            <div className="mt-6 p-4 bg-gray-50 dark:bg-gray-700 rounded-lg">
              <h3 className="text-lg font-medium text-gray-800 dark:text-white mb-3">
                Analysis Options
              </h3>
              
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <label className="flex items-center space-x-3">
                  <input
                    type="checkbox"
                    checked={analysisOptions.detect_impersonations}
                    onChange={(e) => setAnalysisOptions(prev => ({
                      ...prev, 
                      detect_impersonations: e.target.checked
                    }))}
                    className="rounded"
                  />
                  <span className="text-gray-700 dark:text-gray-300">
                    Detect potential impersonations
                  </span>
                </label>
              </div>
            </div>
          )}

          {/* Analysis Button */}
          {selectedProfiles.size > 0 && (
            <div className="mt-6 flex justify-center">
              <button
                onClick={handleAnalyze}
                disabled={isAnalyzing || selectedProfiles.size === 0}
                className="px-8 py-3 bg-green-600 hover:bg-green-700 disabled:bg-gray-400 
                         text-white rounded-lg transition-colors duration-200 flex items-center gap-2 text-lg"
              >
                {isAnalyzing ? (
                  <>
                    <div className="animate-spin rounded-full h-5 w-5 border-b-2 border-white"></div>
                    Analyzing {selectedProfiles.size} Profile{selectedProfiles.size > 1 ? 's' : ''}...
                  </>
                ) : (
                  <>
                    🔬 Analyze {selectedProfiles.size} Selected Profile{selectedProfiles.size > 1 ? 's' : ''}
                  </>
                )}
              </button>
            </div>
          )}
        </div>
      )}
    </div>
  );
};

export default ProfileSearchPage;