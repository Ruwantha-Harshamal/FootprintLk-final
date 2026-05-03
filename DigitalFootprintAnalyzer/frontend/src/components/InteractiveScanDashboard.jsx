// =============================================================================
// INTERACTIVE SCAN DASHBOARD
// =============================================================================
// Engaging dashboard that keeps users entertained while scanning
// Displays real-time stats, facts, tips, and social media insights

import React, { useState, useEffect } from 'react';

const InteractiveScanDashboard = ({ progress, isScanning }) => {
  const [factIndex, setFactIndex] = useState(0);
  const [showStats, setShowStats] = useState(true);

  // Digital privacy facts to keep users engaged
  const privacyFacts = [
    {
      title: "📱 Did you know?",
      fact: "Your digital footprint is indexed by search engines for up to 20 years. Always manage your privacy settings!",
      icon: "🔍"
    },
    {
      title: "🆔 Personal Data",
      fact: "Companies purchase data about you from data brokers. Regular privacy audits help protect your identity.",
      icon: "📊"
    },
    {
      title: "🔐 Password Security",
      fact: "Using the same password across platforms puts all your accounts at risk. Use unique passwords everywhere!",
      icon: "🔑"
    },
    {
      title: "👥 Friend Lists",
      fact: "Your social connections reveal a lot about you. Consider limiting who can see your friend list.",
      icon: "🤝"
    },
    {
      title: "📸 Photos & Metadata",
      fact: "Photos contain EXIF data with location, camera, and time info. Remove metadata before sharing!",
      icon: "📷"
    },
    {
      title: "🌐 IP Address",
      fact: "Your IP reveals your approximate location. Using a VPN hides your IP from websites.",
      icon: "🗺️"
    },
    {
      title: "💬 Comments & Posts",
      fact: "Even deleted posts can be found via archives. Think twice before posting anything personal!",
      icon: "💭"
    },
    {
      title: "🤖 AI & Scraping",
      fact: "AI tools scan social media for faces and profiles. Privacy + control are your best defenses.",
      icon: "🎯"
    },
    {
      title: "📧 Email Exposure",
      fact: "Your email appears in data breaches globally. Monitor your email with services like Have I Been Pwned.",
      icon: "⚠️"
    },
    {
      title: "🏢 Corporate Tracking",
      fact: "Most websites track you via cookies. Visit privacycheck.org to review your digital identity.",
      icon: "👁️"
    }
  ];

  // Platform insights
  const platformInsights = {
    facebook: {
      icon: "📘",
      risks: ["Friend lists expose network", "Location data in posts", "Phone number searchable"],
      tips: ["Limit profile visibility", "Disable location services", "Review apps with access"]
    },
    instagram: {
      icon: "📷",
      risks: ["Photos have metadata", "Story locations public", "Business profile details"],
      tips: ["Remove photo metadata", "Don't tag locations", "Private account recommended"]
    },
    linkedin: {
      icon: "💼",
      risks: ["Employment information exposed", "Endorsements reveal skills", "Profile searches tracked"],
      tips: ["Limit profile visibility", "Disable/reduce endorsements", "Change search privacy"]
    }
  };

  // Rotate facts every 8 seconds
  useEffect(() => {
    if (!isScanning) return;
    
    const interval = setInterval(() => {
      setFactIndex((prev) => (prev + 1) % privacyFacts.length);
    }, 8000);

    return () => clearInterval(interval);
  }, [isScanning, privacyFacts.length]);

  const currentFact = privacyFacts[factIndex];

  // Calculate stats
  const platformsScanned = Object.keys(progress.platforms || {}).filter(
    p => progress.platforms[p].status !== 'pending'
  ).length;
  
  const totalProfiles = Object.values(progress.platforms || {}).reduce(
    (sum, p) => sum + (p.count || 0),
    0
  );

  return (
    <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
      {/* Left Column: Real-time Statistics */}
      <div className="lg:col-span-2 space-y-6">
        {/* Stats Overview */}
        <div className="bg-blue-50 border border-blue-200 rounded-2xl p-6">
          <h3 className="text-lg font-bold text-blue-900 mb-4">📊 Scan Progress</h3>
          
          <div className="grid grid-cols-3 gap-4 mb-6">
            {/* Stat Card 1: Platforms */}
            <div className="bg-white rounded-xl p-4 border border-blue-100">
              <div className="text-center">
                <div className="text-3xl font-bold text-blue-600">
                  {platformsScanned}
                </div>
                <div className="text-sm text-gray-600 mt-1">Platforms Scanned</div>
              </div>
            </div>

            {/* Stat Card 2: Profiles */}
            <div className="bg-white rounded-xl p-4 border border-indigo-100">
              <div className="text-center">
                <div className="text-3xl font-bold text-indigo-600">
                  {totalProfiles}
                </div>
                <div className="text-sm text-gray-600 mt-1">Profiles Found</div>
              </div>
            </div>

            {/* Stat Card 3: Data Points */}
            <div className="bg-white rounded-xl p-4 border border-purple-100">
              <div className="text-center">
                <div className="text-3xl font-bold text-purple-600">
                  {progress.piiCount || 0}
                </div>
                <div className="text-sm text-gray-600 mt-1">PII Items</div>
              </div>
            </div>
          </div>

          {/* Platforms Being Scanned */}
          <div className="space-y-2">
            <h4 className="text-sm font-semibold text-gray-700">Platform Activity:</h4>
            <div className="space-y-1.5">
              {Object.entries(progress.platforms || {}).map(([platform, data]) => (
                <div key={platform} className="flex items-center justify-between text-sm">
                  <div className="flex items-center gap-2">
                    <span className="text-lg">
                      {platformInsights[platform]?.icon || '🌐'}
                    </span>
                    <span className="capitalize font-medium text-gray-700">{platform}</span>
                  </div>
                  <div className="flex items-center gap-2">
                    {data.status === 'searching' && (
                      <>
                        <span className="text-xs text-blue-600 font-semibold">Searching...</span>
                        <svg className="w-4 h-4 text-blue-500 animate-spin" fill="none" viewBox="0 0 24 24">
                          <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" />
                          <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z" />
                        </svg>
                      </>
                    )}
                    {data.status === 'complete' && (
                      <>
                        <span className="text-xs text-green-600 font-semibold">{data.count} found</span>
                        <svg className="w-4 h-4 text-green-500" fill="currentColor" viewBox="0 0 20 20">
                          <path fillRule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z" clipRule="evenodd" />
                        </svg>
                      </>
                    )}
                    {data.status === 'error' && (
                      <>
                        <span className="text-xs text-red-600 font-semibold">Failed</span>
                        <svg className="w-4 h-4 text-red-500" fill="currentColor" viewBox="0 0 20 20">
                          <path fillRule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zM8.707 7.293a1 1 0 00-1.414 1.414L8.586 10l-1.293 1.293a1 1 0 101.414 1.414L10 11.414l1.293 1.293a1 1 0 001.414-1.414L11.414 10l1.293-1.293a1 1 0 00-1.414-1.414L10 8.586 8.707 7.293z" clipRule="evenodd" />
                        </svg>
                      </>
                    )}
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>

        {/* Activity Timeline */}
        {progress.messages && progress.messages.length > 0 && (
          <div className="bg-white border border-gray-200 rounded-2xl p-6">
            <h3 className="text-lg font-bold text-gray-900 mb-4">⏱️ Activity Timeline</h3>
            
            <div className="max-h-64 overflow-y-auto space-y-2">
              {progress.messages.slice().reverse().map((msg, idx) => (
                <div key={idx} className="flex gap-3 text-sm">
                  <div className="flex-shrink-0 text-gray-400 min-w-fit">
                    {msg.time.toLocaleTimeString()}
                  </div>
                  <div
                    className={`flex-1 px-3 py-2 rounded-lg ${
                      msg.type === 'error'
                        ? 'bg-red-50 text-red-700 border border-red-100'
                        : msg.type === 'success'
                        ? 'bg-green-50 text-green-700 border border-green-100'
                        : msg.type === 'platform'
                        ? 'bg-blue-50 text-blue-700 border border-blue-100'
                        : 'bg-gray-50 text-gray-700 border border-gray-100'
                    }`}
                  >
                    {msg.text}
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}
      </div>

      {/* Right Column: Facts & Tips */}
      <div className="space-y-6">
        {/* Privacy Fact */}
        <div className="bg-blue-50 border-2 border-blue-200 rounded-2xl p-6 min-h-64 flex flex-col justify-between">
          <div>
            <div className="text-4xl mb-3">{currentFact.icon}</div>
            <h4 className="text-sm font-bold text-amber-900 mb-2">{currentFact.title}</h4>
            <p className="text-sm text-amber-800 leading-relaxed">
              {currentFact.fact}
            </p>
          </div>
          
          {/* Fact Counter */}
          <div className="flex gap-1 mt-4 justify-center">
            {privacyFacts.map((_, idx) => (
              <div
                key={idx}
                className={`h-1 rounded-full transition-all duration-300 ${
                  idx === factIndex
                    ? 'bg-amber-600 w-6'
                    : 'bg-amber-200 w-2'
                }`}
              />
            ))}
          </div>
        </div>

        {/* Platform Tips */}
        <div className="bg-white border border-gray-200 rounded-2xl p-6">
          <h4 className="text-sm font-bold text-gray-900 mb-4">💡 Platform Tips</h4>
          
          <div className="space-y-3">
            {Object.entries(platformInsights).map(([platform, insight]) => (
              <div key={platform} className="border border-gray-100 rounded-lg p-3 bg-gray-50">
                <div className="text-sm font-semibold text-gray-900 mb-2">
                  {insight.icon} {platform.charAt(0).toUpperCase() + platform.slice(1)}
                </div>
                <ul className="text-xs text-gray-600 space-y-1">
                  {insight.tips.map((tip, idx) => (
                    <li key={idx} className="flex gap-2">
                      <span className="text-blue-500 flex-shrink-0">→</span>
                      <span>{tip}</span>
                    </li>
                  ))}
                </ul>
              </div>
            ))}
          </div>
        </div>


      </div>
    </div>
  );
};

export default InteractiveScanDashboard;
