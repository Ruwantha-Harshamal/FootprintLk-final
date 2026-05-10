"use client";

import { useState, useEffect, useRef } from 'react';
import { Card, CardContent } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Badge } from '@/components/ui/badge';
import { 
  Search, Info, ArrowLeft, Download, CheckCircle, ShieldAlert, 
  GraduationCap, Briefcase, ExternalLink, Activity, Globe, Users, 
  Settings, ShieldCheck, CheckCircle2, AlertTriangle, 
  Mail, Phone, MapPin, Cake, User, Link as LinkIcon,
  X, History, Lightbulb, Clock, LayoutDashboard, Database,
  BarChart3, XCircle, Camera
} from 'lucide-react';
import { FacebookLogo, InstagramLogo, LinkedinLogo } from '@phosphor-icons/react';
import { motion, AnimatePresence } from 'framer-motion';
import { socialMediaApi } from '../services/socialMediaApi';
import { ScanResult, SocialProfile, ExtractedPII, RiskLevel } from '../types';
import { UsageLimitModal } from '@/shared/components/modals/UsageLimitModal';
import { useAuthStore } from '@/shared/store/authStore';
import { apiClient } from '@/shared/services/api';
import { exportToPDF } from '@/shared/utils/ReportGenerator';

// --- Sub-components (Parity with GitHub) ---

const ProfileAvatar = ({ url, name, platform }: { url?: string, name?: string, platform: string }) => {
  const [imgError, setImgError] = useState(false);
  const initials = name ? name.split(' ').map(n => n[0]).join('').toUpperCase().slice(0, 2) : '?';
  
  const platformColors: Record<string, string> = {
    facebook: 'bg-blue-600',
    instagram: 'bg-pink-500',
    linkedin: 'bg-blue-700'
  };
  const bgColor = platformColors[platform.toLowerCase()] || 'bg-muted';

  if (!url || imgError) {
    return (
      <div className={`flex-shrink-0 w-12 h-12 rounded-full ${bgColor} flex items-center justify-center border-2 border-border shadow-sm`}>
        <span className="text-white font-bold text-sm">{initials}</span>
      </div>
    );
  }
  return (
    <img
      src={url}
      alt={name}
      className="flex-shrink-0 w-12 h-12 rounded-full object-cover border-2 border-border"
      onError={() => setImgError(true)}
    />
  );
};

const InteractiveScanDashboard = ({ progress, isScanning, elapsedSeconds }: any) => {
  const [factIndex, setFactIndex] = useState(0);
  
  const privacyFacts = [
    { title: "📱 Did you know?", fact: "Your digital footprint is indexed by search engines for up to 20 years. Always manage your privacy settings!", icon: "🔍" },
    { title: "🆔 Personal Data", fact: "Companies purchase data about you from data brokers. Regular privacy audits help protect your identity.", icon: "📊" },
    { title: "🔐 Password Security", fact: "Using the same password across platforms puts all your accounts at risk. Use unique passwords everywhere!", icon: "🔑" },
    { title: "📸 Photos & Metadata", fact: "Photos contain EXIF data with location, camera, and time info. Remove metadata before sharing!", icon: "📷" },
    { title: "🤖 AI & Scraping", fact: "AI tools scan social media for faces and profiles. Privacy + control are your best defenses.", icon: "🎯" }
  ];

  const platformInsights: any = {
    facebook: {
      icon: <FacebookLogo weight="fill" className="w-5 h-5 text-blue-600" />,
      tips: ["Limit profile visibility", "Disable location services", "Review apps with access"]
    },
    instagram: {
      icon: <InstagramLogo weight="fill" className="w-5 h-5 text-pink-500" />,
      tips: ["Remove photo metadata", "Don't tag locations", "Private account recommended"]
    }
  };

  useEffect(() => {
    if (!isScanning) return;
    const interval = setInterval(() => {
      setFactIndex((prev) => (prev + 1) % privacyFacts.length);
    }, 8000);
    return () => clearInterval(interval);
  }, [isScanning]);

  const currentFact = privacyFacts[factIndex];

  return (
    <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
      {/* Left Column: Real-time Statistics */}
      <div className="lg:col-span-2 space-y-6">
        <div className="bg-card rounded-[2rem] p-10 border border-border shadow-xl shadow-primary/5">
          <div className="flex items-center gap-3 mb-8">
            <BarChart3 className="w-6 h-6 text-primary" />
            <h3 className="text-xl font-black text-foreground uppercase tracking-tight">Scan Progress</h3>
          </div>
          
          <div className="grid grid-cols-3 gap-8 mb-10">
            <div className="bg-muted/30 rounded-[2rem] p-8 border border-border flex flex-col items-center justify-center transition-all hover:scale-[1.02]">
              <div className="text-5xl font-black text-primary mb-2">{progress.platformsScanned}</div>
              <div className="text-[12px] font-black text-muted-foreground uppercase tracking-[0.2em] text-center leading-tight">Platforms<br/>Scanned</div>
            </div>
            <div className="bg-muted/30 rounded-[2rem] p-8 border border-border flex flex-col items-center justify-center transition-all hover:scale-[1.02]">
              <div className="text-5xl font-black text-primary mb-2">{progress.profileCount}</div>
              <div className="text-[12px] font-black text-muted-foreground uppercase tracking-[0.2em] text-center leading-tight">Profiles<br/>Found</div>
            </div>
            <div className="bg-muted/30 rounded-[2rem] p-8 border border-border flex flex-col items-center justify-center transition-all hover:scale-[1.02]">
              <div className="text-5xl font-black text-primary mb-2">{progress.piiCount}</div>
              <div className="text-[12px] font-black text-muted-foreground uppercase tracking-[0.2em] text-center leading-tight">PII<br/>Items</div>
            </div>
          </div>

          <div className="space-y-4">
            <h4 className="text-[12px] font-black text-muted-foreground uppercase tracking-widest">Platform Activity:</h4>
            <div className="space-y-3">
              {['facebook', 'instagram'].map((p) => (
                <div key={p} className="flex items-center justify-between text-sm">
                  <div className="flex items-center gap-3">
                    {platformInsights[p]?.icon}
                    <span className="capitalize font-black text-foreground text-xs uppercase tracking-tight">{p}</span>
                  </div>
                  <div className="flex items-center gap-2">
                    <span className="text-[12px] font-black text-primary uppercase tracking-widest">Analyzing...</span>
                    <Search className="w-4 h-4 text-primary animate-pulse" />
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>

        <div className="bg-card border border-border rounded-[2rem] p-10 shadow-xl shadow-primary/5">
          <div className="flex items-center gap-3 mb-6">
            <History className="w-6 h-6 text-muted-foreground" />
            <h3 className="text-xl font-black text-foreground uppercase tracking-tight">Activity Timeline</h3>
          </div>
          <div className="max-h-48 overflow-y-auto space-y-3">
            {progress.messages.slice().reverse().map((msg: any, idx: number) => (
              <div key={idx} className="flex gap-4 text-xs font-bold items-start">
                <div className="text-muted-foreground min-w-fit font-mono">{msg.time}</div>
                <div className={`flex-1 px-4 py-3 rounded-2xl ${msg.type === 'error' ? 'bg-red-500/10 text-red-500 border border-red-500/20' : 'bg-primary/10 text-primary border border-primary/20'}`}>
                  {msg.text}
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* Right Column: Facts & Tips */}
      <div className="space-y-8">
        <div className="bg-primary border-2 border-primary/20 rounded-[2.5rem] p-10 min-h-[300px] flex flex-col justify-between shadow-2xl shadow-primary/10 relative overflow-hidden text-primary-foreground">
          <div className="absolute top-0 right-0 w-32 h-32 bg-white/10 rounded-full -mr-16 -mt-16 blur-3xl opacity-50" />
          <div className="relative z-10">
            <div className="bg-white/10 w-16 h-16 rounded-[1.5rem] flex items-center justify-center text-3xl shadow-inner mb-6 backdrop-blur-md">
              <ShieldCheck className="w-8 h-8 text-white" />
            </div>
            <h4 className="text-[13px] font-black uppercase tracking-[0.3em] text-primary-foreground/70 mb-3">{currentFact.title}</h4>
            <p className="text-lg text-white leading-relaxed font-bold tracking-tight">
              {currentFact.fact}
            </p>
          </div>
          <div className="flex gap-1.5 mt-8 justify-center">
            {privacyFacts.map((_, idx) => (
              <div key={idx} className={`h-1 rounded-full transition-all duration-500 ${idx === factIndex ? 'bg-white w-10' : 'bg-white/30 w-2'}`} />
            ))}
          </div>
        </div>

        <div className="bg-card border border-border rounded-[2rem] p-10 shadow-xl shadow-primary/5">
          <div className="flex items-center gap-3 mb-8">
            <Lightbulb className="w-6 h-6 text-amber-500" />
            <h4 className="text-sm font-black text-foreground uppercase tracking-tight">Platform Tips</h4>
          </div>
          <div className="space-y-6">
            {Object.entries(platformInsights).map(([platform, insight]: any) => (
              <div key={platform} className="space-y-3">
                <div className="text-xs font-black text-foreground uppercase tracking-widest flex items-center gap-2">
                  {insight.icon} {platform}
                </div>
                <ul className="text-[12px] font-bold text-muted-foreground space-y-2 ml-7">
                  {insight.tips.map((tip: string, idx: number) => (
                    <li key={idx} className="flex gap-2">
                      <span className="text-primary flex-shrink-0">→</span>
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

// --- Transliteration Selector (Cyber-Dark Edition) ---

const TransliterationSelector = ({ original, variants, onSelect, onCancel }: any) => {
  const [selectedVariant, setSelectedVariant] = useState(variants[0] || "");

  useEffect(() => {
    if (variants && variants.length > 0) {
      setSelectedVariant(variants[0]);
    }
  }, [variants]);

  return (
    <div className="max-w-2xl mx-auto pt-8 pb-24 px-4 animate-in fade-in zoom-in-95 duration-700">
      <div className="bg-card rounded-[2.5rem] shadow-2xl shadow-primary/5 border border-border overflow-hidden p-12">
        {/* Header */}
        <div className="text-center mb-10">
          <div className="w-16 h-16 bg-primary/10 rounded-2xl flex items-center justify-center mx-auto mb-6 border border-primary/20">
            <Globe className="w-8 h-8 text-primary" />
          </div>
          <h2 className="text-3xl font-black text-foreground tracking-tight uppercase mb-2">
            Sinhala Text Detected
          </h2>
          <p className="cyber-label">
            Select the correct romanized version to search with
          </p>
        </div>

        {/* Original Sinhala Text */}
        <div className="mb-10 p-10 bg-background/50 rounded-[2rem] border-2 border-primary/20 relative group overflow-hidden">
          <div className="absolute top-0 right-0 w-32 h-32 bg-primary/5 rounded-full -mr-16 -mt-16 blur-2xl group-hover:bg-primary/10 transition-colors" />
          <p className="cyber-label !text-primary mb-4 relative z-10">
            Original Input
          </p>
          <p className="text-5xl font-black text-foreground text-center py-4 relative z-10 tracking-tight">
            {original}
          </p>
        </div>

        {/* Transliteration Variants */}
        <div className="mb-12">
          <div className="flex items-center gap-3 mb-6">
            <Settings className="w-4 h-4 text-muted-foreground" />
            <p className="cyber-label">
              Select the correct transliteration:
            </p>
          </div>

          <div className="grid gap-4 max-h-[400px] overflow-y-auto pr-2 custom-scrollbar">
            {variants.map((variant: string, index: number) => (
              <button
                key={index}
                onClick={() => setSelectedVariant(variant)}
                className={`
                  relative p-6 rounded-[1.5rem] border-2 text-left transition-all duration-300 flex items-center gap-6
                  ${selectedVariant === variant
                    ? 'border-primary bg-background shadow-xl shadow-primary/5 scale-[1.02]'
                    : 'border-border bg-background/30 hover:border-muted-foreground/30'
                  }
                `}
              >
                {/* Custom Radio indicator */}
                <div className={`
                  w-6 h-6 rounded-full border-2 flex items-center justify-center transition-all
                  ${selectedVariant === variant 
                    ? 'border-primary bg-background' 
                    : 'border-muted'
                  }
                `}>
                  {selectedVariant === variant && (
                    <div className="w-2.5 h-2.5 rounded-full bg-primary" />
                  )}
                </div>

                {/* Variant text */}
                <div className="flex-1 min-w-0">
                  <p className={`
                    text-xl font-black tracking-tight transition-colors truncate
                    ${selectedVariant === variant ? 'text-foreground' : 'text-muted-foreground'}
                  `}>
                    {variant}
                  </p>
                  {index === 0 && (
                    <span className="inline-block mt-1 px-3 py-1 text-[12px] font-black uppercase tracking-widest bg-primary/10 text-primary rounded-full border border-primary/20">
                      Recommended
                    </span>
                  )}
                </div>

                {/* Check mark for selected */}
                {selectedVariant === variant && (
                  <CheckCircle2 size={24} weight="fill" className="text-primary" />
                )}
              </button>
            ))}
          </div>
        </div>

        {/* Action Buttons */}
        <div className="flex gap-6 pt-8 border-t border-border">
          <Button
            onClick={onCancel}
            variant="outline"
            className="flex-1 h-16 px-8 border-2 border-border text-muted-foreground rounded-2xl font-black uppercase tracking-[0.2em] text-xs hover:bg-muted/20"
          >
            ← Go Back
          </Button>
          <Button
            onClick={() => onSelect(selectedVariant)}
            disabled={!selectedVariant}
            className="flex-1 h-16 px-8 bg-primary text-primary-foreground rounded-2xl font-black uppercase tracking-[0.2em] text-[12px] shadow-xl shadow-primary/20 hover:opacity-90"
          >
            Continue with "{selectedVariant}" →
          </Button>
        </div>

        {/* Info Note */}
        <div className="mt-10 p-6 bg-muted/20 rounded-[1.5rem] border border-border">
          <div className="flex items-start gap-4">
            <Info className="w-5 h-5 text-primary flex-shrink-0 mt-0.5" />
            <div className="text-[12px] font-bold text-muted-foreground uppercase leading-relaxed tracking-widest">
              <p className="text-foreground font-black mb-1">Why do I need to select?</p>
              <p>
                Sinhala names can be romanized in multiple ways. Select the spelling that matches 
                how the name appears on social media profiles for the best search results.
              </p>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

// --- Main Dashboard Controller ---

export function SocialMediaDashboard() {
  const [step, setStep] = useState<'input' | 'transliterating' | 'searching' | 'selecting' | 'results'>('input');
  const [targetName, setTargetName] = useState("");
  const [transliteratedName, setTransliteratedName] = useState<string | null>(null);
  const [transliterationVariants, setTransliterationVariants] = useState<string[]>([]);
  const [selectedPlatform, setSelectedPlatform] = useState<'facebook' | 'instagram'>('instagram');
  const [searchId, setSearchId] = useState('');
  const [rawPlatformResults, setRawPlatformResults] = useState<any>(null);
  const [impersonationRisks, setImpersonationRisks] = useState<any[]>([]);
  const [elapsedSeconds, setElapsedSeconds] = useState(0);
  
  const [scanResult, setScanResult] = useState<ScanResult>({
    scanId: '',
    targetName: '',
    status: 'idle',
    progress: 0,
    elapsedSeconds: 0,
    profilesFound: [],
    extractedPII: [],
    summary: { totalProfiles: 0, criticalRiskItems: 0, highRiskItems: 0, impersonationThreats: 0 },
    recommendations: []
  });

  const [selectedProfileId, setSelectedProfileId] = useState<string | null>(null);
  const [analysisOptions, setAnalysisOptions] = useState({
    detectImpersonations: true,
    extractPII: true,
    scrapePosts: false
  });

  const [loadingStats, setLoadingStats] = useState({
    platformsScanned: 0,
    profileCount: 0,
    piiCount: 0,
    messages: [] as any[]
  });

  const timerRef = useRef<any>(null);

  useEffect(() => {
    if (step === 'searching') {
      setElapsedSeconds(0);
      timerRef.current = setInterval(() => {
        setElapsedSeconds(prev => prev + 1);
      }, 1000);
    } else {
      clearInterval(timerRef.current);
    }
    return () => clearInterval(timerRef.current);
  }, [step]);

  // Usage Limit State
  const { setUser } = useAuthStore();
  const [showLimitModal, setShowLimitModal] = useState(false);
  
  // Sinhala detection helper
  const isSinhala = (text: string) => {
    return /[\u0D80-\u0DFF]/.test(text);
  };

  const addMessage = (text: string, type: 'info' | 'success' | 'error' = 'info') => {
    const time = new Date().toLocaleTimeString();
    setLoadingStats(prev => ({
      ...prev,
      messages: [...prev.messages, { text, type, time }]
    }));
  };

  // Phase 0: Transliteration Check
  const handleCheckTransliteration = async () => {
    if (!targetName.trim()) return;

    if (isSinhala(targetName)) {
      setStep('searching'); 
      setLoadingStats({
        platformsScanned: 0,
        profileCount: 0,
        piiCount: 0,
        messages: [{ text: '🇱🇰 Sinhala input detected. Generating romanization variants...', type: 'info', time: new Date().toLocaleTimeString() }]
      });

      try {
        const response = await socialMediaApi.searchPlatforms({
          identifier: targetName,
          platforms: [selectedPlatform],
          max_results_per_platform: 1, 
        });

        if (response.transliterated_identifier) {
          const variants = (response.transliteration_variants && response.transliteration_variants.length > 0)
            ? response.transliteration_variants 
            : [response.transliterated_identifier];
          setTransliterationVariants(variants);
          setStep('transliterating');
        } else {
          handleStartAnalysis(targetName);
        }
      } catch (err) {
        handleStartAnalysis(targetName);
      }
    } else {
      handleStartAnalysis(targetName);
    }
  };

  // Phase 1: Search Platforms
  const handleStartAnalysis = async (searchName: string) => {
    if (!searchName.trim()) return;

    setStep('searching');
    setLoadingStats({
      platformsScanned: 0,
      profileCount: 0,
      piiCount: 0,
      messages: [
        { text: 'Connecting to analysis engine...', type: 'info', time: new Date().toLocaleTimeString() },
        ...(isSinhala(targetName) ? [{ text: '🇱🇰 Sinhala input detected. Performing transliteration...', type: 'info' as any, time: new Date().toLocaleTimeString() }] : [])
      ]
    });

    try {
      const usageCheck = await apiClient.post('/api/auth/usage/check-and-increment', { feature: 'social-media' });
      if (!usageCheck.allowed) {
        setShowLimitModal(true);
        setStep('input');
        return;
      }
      if (usageCheck.user) setUser(usageCheck.user);

      addMessage(`Searching for ${searchName} on ${selectedPlatform}...`, 'info');
      
      const response = await socialMediaApi.searchPlatforms({
        identifier: searchName,
        platforms: [selectedPlatform],
        max_results_per_platform: 20
      });

      setSearchId(response.search_id);
      setRawPlatformResults(response.platform_results);
      setTransliteratedName(response.transliterated_identifier || null);
      
      if (response.transliterated_identifier) {
        addMessage(`Found English equivalent: "${response.transliterated_identifier}". Using it for search.`, 'success');
      }

      const allFoundProfiles: SocialProfile[] = [];
      Object.entries(response.platform_results || {}).forEach(([platform, profiles]: [string, any]) => {
        if (Array.isArray(profiles)) {
          profiles.forEach((p, idx) => {
            allFoundProfiles.push({
              id: p.profile_id || `${platform}-${idx}`,
              platform: platform.charAt(0).toUpperCase() + platform.slice(1),
              username: p.username || 'unknown',
              fullName: p.display_name || p.name || searchName,
              profileUrl: p.profile_url || p.url || '',
              avatarUrl: p.profile_picture_url || p.profile_pic_url || p.profile_pic || '',
              matchScore: p.similarity_score ? Math.round(p.similarity_score * 100) : 80,
              isImpersonationRisk: false,
              status: 'pending',
              extractedData: []
            });
          });
        }
      });

      setLoadingStats(prev => ({ ...prev, platformsScanned: 1, profileCount: allFoundProfiles.length }));
      addMessage(`Discovery complete. Found ${allFoundProfiles.length} candidate profiles.`, 'success');

      setScanResult(prev => ({
        ...prev,
        targetName: searchName,
        profilesFound: allFoundProfiles,
      }));

      setTimeout(() => {
        setStep('selecting');
      }, 1000);

    } catch (err: any) {
      addMessage(`Search failed: ${err.message}`, 'error');
      setTimeout(() => setStep('input'), 2000);
    }
  };

  // Phase 2: Deep Analysis
  const handleDeepAnalysis = async () => {
    if (!selectedProfileId || !searchId) return;

    setStep('searching');
    setLoadingStats(prev => ({
      ...prev,
      messages: [{ text: 'Initializing deep scan protocols...', type: 'info', time: new Date().toLocaleTimeString() }]
    }));

    try {
      addMessage('Connecting to OSINT orchestrator...', 'info');
      addMessage('Performing targeted PII extraction...', 'info');

      const response = await socialMediaApi.analyzeSelected({
        search_id: searchId,
        selected_profile_ids: [selectedProfileId],
        analysis_options: {
          detect_impersonations: analysisOptions.detectImpersonations,
          extract_pii: analysisOptions.extractPII,
          scrape_posts: analysisOptions.scrapePosts,
          generate_report: false
        },
        platform_results: rawPlatformResults,
        identifier: targetName
      });

      setLoadingStats(prev => ({ ...prev, piiCount: response.exposed_pii?.length || 0 }));
      addMessage('Analysis finalized. Generating executive report.', 'success');

      const piiItems: ExtractedPII[] = (response.exposed_pii || []).map((item: any, idx: number) => ({
        id: `pii-${idx}`,
        type: (item.type || 'unknown').toUpperCase(),
        value: item.value,
        source: item.platform || 'OSINT Engine',
        riskLevel: (item.risk_level?.toLowerCase() as RiskLevel) || 'medium'
      }));

      const impersonations = response.possible_impersonations || response.impersonations || [];
      


      setImpersonationRisks(impersonations);

      const recommendations = (response.recommendations || []).map((text: string, idx: number) => ({
        id: `rec-${idx}`,
        text,
        severity: 'medium' as RiskLevel
      }));

      setScanResult(prev => ({
        ...prev,
        status: 'completed',
        extractedPII: piiItems,
        summary: {
          totalProfiles: 1,
          criticalRiskItems: piiItems.filter(p => p.riskLevel === 'critical').length,
          highRiskItems: piiItems.filter(p => p.riskLevel === 'high').length,
          impersonationThreats: impersonations.length
        },
        recommendations
      }));
      
      // Phase 4: Sync with Privacy Advisor (localStorage)
      localStorage.setItem('social_footprint_data', JSON.stringify({
        targetName,
        impersonation_threats: impersonations.length,
        impersonation_detected: impersonations.length > 0,
        extractedPII: piiItems,
        timestamp: new Date().toISOString()
      }));

      setTimeout(() => setStep('results'), 1500);

    } catch (err: any) {
      addMessage(`Deep analysis failed: ${err.message}`, 'error');
      setTimeout(() => setStep('selecting'), 2000);
    }
  };

  const handleExportPDF = () => {
    exportToPDF('social-report-content', `Social_Media_Report_${targetName}`);
  };

  const renderInputPage = () => (
    <div className="max-w-4xl mx-auto pt-16 pb-24 px-4 animate-in fade-in duration-700">
      <div className="text-center mb-16">
        <h1 className="text-4xl font-black text-foreground leading-tight mb-4 tracking-tight uppercase">
          Digital Footprint <span className="text-primary underline decoration-primary/20 underline-offset-8">Analysis</span>
        </h1>
        <p className="text-muted-foreground font-bold uppercase tracking-[0.2em] text-[13px]">
          Enter a name or username to search across platforms
        </p>
      </div>

      <div className="bg-card rounded-[2rem] shadow-2xl shadow-primary/5 p-12 border border-border mb-10 relative overflow-hidden group">
        <div className="absolute top-0 right-0 w-80 h-80 bg-primary/5 rounded-full -mr-40 -mt-40 blur-3xl group-hover:bg-primary/10 transition-colors duration-1000" />
        
        <div className="flex flex-col gap-10 relative z-10">
          <div className="space-y-3">
            <label className="text-[12px] font-black text-muted-foreground uppercase tracking-[0.2em] ml-4">Enter Name or Username</label>
            <div className="relative">
              <Input 
                placeholder="e.g. John Doe" 
                value={targetName}
                onChange={(e) => setTargetName(e.target.value)}
                className="h-20 bg-background/50 border-2 border-border rounded-[1.5rem] px-8 text-xl font-bold placeholder:text-muted-foreground/30 focus:border-primary focus:bg-background transition-all shadow-inner"
              />
              {isSinhala(targetName) && (
                <div className="absolute right-6 top-1/2 -translate-y-1/2 flex items-center gap-2 bg-primary/10 text-primary border border-primary/20 px-4 py-2 rounded-xl animate-in fade-in zoom-in duration-300">
                  <span className="text-[12px] font-black uppercase tracking-widest">🇱🇰 Transliteration Active</span>
                </div>
              )}
            </div>
            <p className="text-[12px] font-bold text-muted-foreground/50 uppercase tracking-widest ml-4">Supports English and Sinhala (සිංහල) input</p>
          </div>

          <div className="space-y-4 text-center">
            <div className="text-[12px] font-black text-muted-foreground uppercase tracking-[0.2em]">Select a Platform</div>
            <div className="flex justify-center gap-6">
              {[
                { id: 'facebook', name: 'Facebook', icon: <FacebookLogo size={24} weight="fill" />, color: 'text-blue-500', border: 'border-blue-500/20' },
                { id: 'instagram', name: 'Instagram', icon: <InstagramLogo size={24} weight="fill" />, color: 'text-pink-500', border: 'border-pink-500/20' }
              ].map((p) => (
                <button 
                  key={p.id}
                  onClick={() => setSelectedPlatform(p.id as any)}
                  className={`px-10 py-5 rounded-[1.5rem] border-2 flex items-center gap-4 transition-all duration-300 ${selectedPlatform === p.id ? `${p.border} ${p.color} bg-background shadow-xl scale-105 ring-4 ring-primary/5` : 'border-transparent text-muted-foreground/40 grayscale hover:grayscale-0'}`}
                >
                  {p.icon}
                  <span className="font-black uppercase tracking-widest text-xs">{p.name}</span>
                  {selectedPlatform === p.id && <CheckCircle2 size={14} className="ml-2" />}
                </button>
              ))}
            </div>
            <div className="text-[12px] font-black text-muted-foreground uppercase tracking-[0.3em] mt-2 italic">{selectedPlatform} selected</div>
          </div>

          <button 
            onClick={handleCheckTransliteration}
            disabled={!targetName.trim()}
            className="w-full h-20 bg-primary text-primary-foreground hover:opacity-90 disabled:bg-muted disabled:text-muted-foreground rounded-[1.5rem] font-black uppercase tracking-[0.3em] text-sm shadow-xl shadow-primary/20 transition-all active:scale-[0.98]"
          >
            Start Analysis
          </button>
        </div>
      </div>

      <div className="bg-primary/5 border-2 border-primary/10 rounded-[2rem] p-10 flex gap-6 items-start">
        <div className="w-12 h-12 bg-background rounded-xl flex items-center justify-center text-primary shadow-sm shrink-0 border border-primary/20">
          <Info size={22} />
        </div>
        <div>
          <h4 className="text-[13px] font-black text-primary uppercase tracking-widest mb-3">How it works:</h4>
          <ul className="space-y-2 text-[12px] font-bold text-muted-foreground uppercase tracking-widest leading-relaxed">
            <li className="flex items-center gap-3"><div className="w-1.5 h-1.5 bg-primary rounded-full" /> 1. Select platforms and enter the identifier to search</li>
            <li className="flex items-center gap-3"><div className="w-1.5 h-1.5 bg-primary rounded-full" /> 2. Review search results and select profiles that belong to you</li>
            <li className="flex items-center gap-3"><div className="w-1.5 h-1.5 bg-primary rounded-full" /> 3. We'll analyze only your selected profiles for PII and impersonation risks</li>
          </ul>
        </div>
      </div>
    </div>
  );

  const renderSearchingPage = () => (
    <div className="fixed inset-0 bg-background/80 backdrop-blur-xl z-[100] flex items-center justify-center p-8">
      <motion.div 
        initial={{ opacity: 0, scale: 0.9 }}
        animate={{ opacity: 1, scale: 1 }}
        className="bg-card rounded-[2.5rem] shadow-[0_0_100px_rgba(0,0,0,0.5)] border-4 border-border max-w-6xl w-full p-12 relative overflow-hidden"
      >
        <div className="absolute top-0 left-0 w-full h-2 bg-primary animate-pulse" />
        
        <header className="flex items-center justify-between mb-12">
          <div className="flex items-center gap-6">
            <div className="w-16 h-16 bg-primary rounded-[1.5rem] flex items-center justify-center text-primary-foreground shadow-xl shadow-primary/20">
              <Activity className="w-8 h-8 animate-pulse" />
            </div>
            <div>
              <h2 className="text-3xl font-black text-foreground tracking-tight uppercase">Digital Footprint Analysis</h2>
              <p className="text-muted-foreground font-bold uppercase tracking-[0.2em] text-[12px] mt-1">Analyzing 1 profile for {targetName}...</p>
            </div>
          </div>
          <div className="text-right">
            <div className="text-4xl font-black text-foreground tracking-tighter font-mono">
              0:{elapsedSeconds.toString().padStart(2, '0')}
            </div>
            <div className="text-[12px] font-black text-muted-foreground uppercase tracking-widest mt-1">Elapsed Time</div>
          </div>
        </header>

        <InteractiveScanDashboard 
          progress={loadingStats} 
          isScanning={true} 
          elapsedSeconds={elapsedSeconds}
        />
      </motion.div>
    </div>
  );

  const renderSelectionPage = () => (
    <div className="max-w-5xl mx-auto pt-16 pb-24 px-4 animate-in fade-in zoom-in-95 duration-700">
      <div className="text-center mb-16">
        <h1 className="text-4xl font-black text-foreground tracking-tight uppercase">Digital Footprint Analysis</h1>
        <p className="text-muted-foreground font-bold uppercase tracking-[0.2em] text-[12px] mt-2">Select your profiles for detailed analysis</p>
      </div>

      <div className="bg-card rounded-[2rem] shadow-2xl shadow-primary/5 border border-border overflow-hidden p-12">
        <div className="mb-12">
          <h2 className="text-2xl font-black text-foreground tracking-tight uppercase">Select Your Profiles</h2>
          <p className="text-muted-foreground font-bold uppercase tracking-widest text-[12px] mt-2">
            Found {scanResult.profilesFound.length} profiles across 1 platforms. Select the profiles that belong to you for analysis.
          </p>
        </div>

        <div className="bg-background/50 border-2 border-border rounded-[2rem] p-10 mb-12">
          <div className="flex items-center gap-4 mb-8">
            {selectedPlatform === 'instagram' ? <InstagramLogo size={24} weight="fill" className="text-pink-500" /> : <FacebookLogo size={24} weight="fill" className="text-blue-500" />}
            <h3 className="text-xl font-black text-foreground uppercase tracking-tight">{selectedPlatform} <span className="text-muted-foreground font-bold text-xs ml-2">({scanResult.profilesFound.length} profiles)</span></h3>
          </div>
          
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            {scanResult.profilesFound.map((profile) => (
              <div 
                key={profile.id} 
                onClick={() => setSelectedProfileId(profile.id)}
                className={`relative flex items-center gap-6 p-6 border-2 rounded-[1.5rem] cursor-pointer transition-all duration-300 ${selectedProfileId === profile.id ? 'border-primary bg-background shadow-xl shadow-primary/5 scale-[1.02]' : 'border-border hover:border-muted-foreground/30 bg-background/30'}`}
              >
                <div className={`w-6 h-6 rounded-full border-2 flex items-center justify-center transition-colors ${selectedProfileId === profile.id ? 'border-primary bg-background' : 'border-muted'}`}>
                  {selectedProfileId === profile.id && <div className="w-2.5 h-2.5 rounded-full bg-primary" />}
                </div>
                <ProfileAvatar url={profile.avatarUrl} name={profile.fullName} platform={selectedPlatform} />
                <div className="flex-1 min-w-0">
                  <h4 className="text-lg font-black text-foreground tracking-tight truncate">{profile.fullName}</h4>
                  <p className="text-xs font-bold text-muted-foreground tracking-tight">@{profile.username}</p>
                </div>
              </div>
            ))}
          </div>
        </div>

        <div className="bg-muted/20 border border-border rounded-[1.5rem] p-10 mb-12">
          <div className="flex items-center gap-4 mb-8">
            <Settings className="w-5 h-5 text-primary" />
            <h4 className="text-base font-black text-foreground uppercase tracking-tight">Analysis Options</h4>
          </div>
          <div className="flex flex-wrap gap-12">
            {[
              { id: 'detectImpersonations', label: 'Detect impersonations', desc: 'Identify potential fake accounts' },
              { id: 'extractPII', label: 'Extract PII', desc: 'Find personal identifiable information' }
            ].map((opt) => (
              <label key={opt.id} className="flex items-center gap-5 cursor-pointer group">
                <div className="relative">
                  <input 
                    type="checkbox" 
                    className="peer hidden" 
                    checked={(analysisOptions as any)[opt.id]}
                    onChange={(e) => setAnalysisOptions(prev => ({ ...prev, [opt.id]: e.target.checked }))}
                  />
                  <div className="w-6 h-6 border-2 border-muted rounded-lg bg-background peer-checked:bg-primary peer-checked:border-primary transition-all flex items-center justify-center">
                    <CheckCircle size={16} weight="bold" className="text-primary-foreground opacity-0 peer-checked:opacity-100" />
                  </div>
                </div>
                <div>
                  <div className="text-xs font-black text-foreground uppercase tracking-tight">{opt.label}</div>
                  <div className="text-[12px] font-black text-muted-foreground uppercase tracking-widest">{opt.desc}</div>
                </div>
              </label>
            ))}
          </div>
        </div>

        <div className="flex items-center justify-between pt-10 border-t border-border">
          <div className="text-[12px] font-black text-muted-foreground uppercase tracking-[0.2em]">
            <span className="text-foreground">{selectedProfileId ? '1' : '0'}</span> profile selected <span className="text-muted-foreground/50 ml-1">({selectedPlatform})</span>
          </div>
          <Button 
            disabled={!selectedProfileId}
            onClick={handleDeepAnalysis}
            className="h-16 px-12 bg-primary text-primary-foreground hover:opacity-90 disabled:bg-muted disabled:text-muted-foreground rounded-[1rem] font-black uppercase tracking-[0.2em] shadow-xl shadow-primary/20"
          >
            Analyze Selected Profiles
          </Button>
        </div>
      </div>
    </div>
  );

  const renderResultsPage = () => {
    const piiItems = scanResult.extractedPII;
    const selectedProfile = scanResult.profilesFound.find(p => p.id === selectedProfileId);
    const profileDisplayName = selectedProfile ? selectedProfile.fullName : (transliteratedName || targetName);

    const stats = [
      { label: 'Critical Items', val: scanResult.summary.criticalRiskItems, color: 'text-red-500', bg: 'bg-red-500/5', border: 'border-red-500/20' },
      { label: 'High Risk', val: scanResult.summary.highRiskItems, color: 'text-orange-500', bg: 'bg-orange-500/5', border: 'border-orange-500/20' },
      { label: 'Medium Risk', val: piiItems.filter(p => p.riskLevel === 'medium').length, color: 'text-yellow-500', bg: 'bg-yellow-500/5', border: 'border-yellow-500/20' },
      { label: 'Low Risk', val: piiItems.filter(p => p.riskLevel === 'low').length, color: 'text-green-500', bg: 'bg-green-500/5', border: 'border-green-500/20' }
    ];

    return (
      <div id="social-report-content" className="max-w-6xl mx-auto pt-8 pb-24 px-4 space-y-12 animate-in fade-in duration-1000">
        <header className="flex items-center justify-between bg-card border-2 border-border rounded-[1.5rem] p-6 shadow-xl shadow-primary/5">
          <div className="flex items-center gap-6">
            <button onClick={() => setStep('input')} className="w-10 h-10 flex items-center justify-center bg-muted/20 text-muted-foreground rounded-xl hover:bg-muted/40 hover:text-foreground transition-all">
              <ArrowLeft size={20} />
            </button>
            <div className="flex items-center gap-4">
              <h2 className="text-xl font-black text-foreground uppercase tracking-tight">Analysis Report</h2>
              <div className="h-4 w-[1px] bg-border" />
              <Badge className="bg-muted text-muted-foreground border-none font-black text-[12px] px-3 py-1 uppercase tracking-widest">{targetName}</Badge>
            </div>
          </div>
          <div className="flex items-center gap-4">
            <Button onClick={handleExportPDF} variant="outline" className="h-12 px-6 border-2 border-border text-foreground rounded-xl font-black uppercase tracking-widest text-[12px]">
              <Download className="w-4 h-4 mr-2" /> Save PDF
            </Button>
            <Button onClick={() => setStep('input')} className="h-12 px-8 bg-primary text-primary-foreground hover:opacity-90 rounded-xl font-black uppercase tracking-widest text-[12px] shadow-lg shadow-primary/10">
              New Scan
            </Button>
          </div>
        </header>

        <section className="space-y-6">
          <h3 className="text-[12px] font-black text-muted-foreground uppercase tracking-[0.3em] ml-2">Exposure Summary</h3>
          <div className="grid grid-cols-2 md:grid-cols-4 gap-6">
            {stats.map((stat, i) => (
              <div key={i} className={`${stat.bg} ${stat.border} border-2 rounded-[2rem] p-8 text-center shadow-sm`}>
                <div className={`text-4xl font-black mb-2 tracking-tighter ${stat.color}`}>{stat.val}</div>
                <div className="text-[12px] font-black uppercase tracking-[0.2em] text-muted-foreground">{stat.label}</div>
              </div>
            ))}
          </div>
        </section>

        {impersonationRisks.length > 0 && (
          <section className="bg-card border-2 border-border rounded-[2.5rem] shadow-xl shadow-primary/5 overflow-hidden animate-in slide-in-from-top duration-700">
            {/* Executive Header - Dark Theme Alignment */}
            <header className="bg-muted/20 px-12 py-8 border-b border-border flex items-center gap-6">
              <div className="w-12 h-12 bg-indigo-500 rounded-2xl flex items-center justify-center text-white shadow-lg shadow-indigo-500/20">
                <User size={24} />
              </div>
              <div>
                <h2 className="text-2xl font-black text-foreground tracking-tight uppercase">Profile Matches (Possible Impersonations)</h2>
                <p className="text-[12px] text-muted-foreground font-black uppercase tracking-widest mt-1">Accounts using similar usernames</p>
              </div>
            </header>

            <div className="p-10 space-y-10">
              {/* Alert Message - Dark Mode Optimized */}
              <div className="bg-amber-500/5 border-2 border-amber-500/20 rounded-[1.5rem] p-8 flex gap-5 items-center">
                <div className="w-12 h-12 bg-amber-500/10 rounded-xl flex items-center justify-center text-amber-500 shadow-sm shrink-0 border border-amber-500/20">
                  <AlertTriangle size={24} />
                </div>
                <div className="flex-1">
                  <h4 className="text-sm font-black text-amber-500 uppercase tracking-tight">We found {impersonationRisks.length} potential impersonation risks.</h4>
                  <p className="text-[12px] font-bold text-amber-500/70 uppercase tracking-widest mt-0.5">
                    Verify if these accounts belong to you. If not, they might be impersonating you.
                  </p>
                </div>
              </div>

              {/* Profiles List - Dark Theme Matching */}
              <div className="space-y-6">
                {impersonationRisks.map((risk, idx) => (
                  <div key={idx} className="bg-background/40 border-2 border-border rounded-[2rem] p-10 flex flex-col md:flex-row gap-10 justify-between items-start group hover:border-primary/20 transition-all duration-500">
                    <div className="flex gap-8 flex-1">
                      {/* Real Profile Image or Placeholder */}
                      <div className="shrink-0">
                        {risk.profile_image ? (
                          <img 
                            src={risk.profile_image} 
                            alt={risk.name} 
                            className="w-16 h-16 rounded-2xl object-cover border-2 border-border shadow-lg shadow-black/20"
                            onError={(e: any) => {
                              e.target.style.display = 'none';
                              e.target.nextSibling.style.display = 'flex';
                            }}
                          />
                        ) : null}
                        <div className={`${risk.profile_image ? 'hidden' : 'flex'} w-16 h-16 bg-pink-500/10 rounded-2xl items-center justify-center text-pink-500 border border-pink-500/20 shadow-inner`}>
                          <div className="bg-muted/30 w-12 h-10 rounded-lg flex items-center justify-center border border-border">
                            <Camera size={20} className="text-muted-foreground/50" />
                          </div>
                        </div>
                      </div>

                      <div className="flex-1 space-y-6">
                        <div>
                          <h4 className="text-2xl font-black text-foreground tracking-tight uppercase mb-0.5">{risk.name || risk.profile_name}</h4>
                          <p className="text-xs font-bold text-muted-foreground tracking-tight">@{risk.username}</p>
                          
                          <div className="flex items-center gap-4 mt-4">
                            <Badge className={`font-black text-[12px] px-3 py-1 rounded-lg uppercase border-none ${
                              risk.risk_level === 'high' || risk.risk_level === 'critical' ? 'bg-red-500 text-white' : 
                              risk.risk_level === 'medium' ? 'bg-amber-500 text-white' : 
                              'bg-green-500 text-white'
                            }`}>
                              {risk.risk_level.toUpperCase()} RISK
                            </Badge>
                            <span className="text-muted-foreground/30">•</span>
                            <span className="text-[12px] font-black text-muted-foreground uppercase tracking-widest">{(risk.similarity_score || risk.confidence_score * 100).toFixed(0)}% Match</span>
                            <span className="text-muted-foreground/30">•</span>
                            <Badge variant="outline" className="text-[12px] font-black text-pink-500 border-pink-500/20 bg-pink-500/5 uppercase tracking-widest rounded-lg px-3">
                              {risk.platform}
                            </Badge>
                          </div>
                        </div>

                        <div className="bg-muted/5 border-2 border-border rounded-[1.5rem] p-8">
                          <h5 className="text-[12px] font-black text-muted-foreground uppercase tracking-[0.2em] mb-4">REASONS FOR FLAGGING:</h5>
                          <ul className="space-y-3">
                            {(risk.reasons || []).map((reason: string, rIdx: number) => (
                              <li key={rIdx} className="text-[13px] font-bold text-muted-foreground flex items-center gap-3">
                                <div className="w-1.5 h-1.5 bg-amber-500 rounded-full shrink-0" />
                                {reason}
                              </li>
                            ))}
                            {(!risk.reasons || risk.reasons.length === 0) && (
                              <li className="text-[13px] font-bold text-muted-foreground flex items-center gap-3">
                                <div className="w-1.5 h-1.5 bg-amber-500 rounded-full shrink-0" />
                                Identity similarity detected above {risk.similarity_score}%
                              </li>
                            )}
                          </ul>
                        </div>
                      </div>
                    </div>
                    
                    <Button 
                      onClick={() => window.open(risk.profile_url, '_blank')} 
                      className="h-14 px-10 bg-primary text-primary-foreground hover:opacity-90 rounded-xl font-black uppercase tracking-widest text-[12px] flex gap-3 shadow-xl shadow-primary/10 self-center md:self-start"
                    >
                      View Profile <ExternalLink size={16} />
                    </Button>
                  </div>
                ))}
              </div>
            </div>
          </section>
        )}

        <section className="bg-card border-2 border-border rounded-[2.5rem] shadow-xl shadow-primary/5 overflow-hidden">
          <header className="bg-muted/20 px-12 py-8 border-b border-border flex items-center gap-6">
            <div className="w-12 h-12 bg-primary rounded-xl flex items-center justify-center text-primary-foreground shadow-lg shadow-primary/10">
              <Database size={24} />
            </div>
            <div>
              <h2 className="text-2xl font-black text-foreground tracking-tight uppercase">Exposed Personally Identifiable Information (PII)</h2>
              <p className="text-[12px] text-muted-foreground font-black uppercase tracking-widest mt-1">Information publicly visible across platforms</p>
            </div>
          </header>

          <div className="p-10 space-y-10">
            <div className="space-y-6">
              <div className="flex items-center justify-between bg-background/50 border border-border p-6 rounded-[1.5rem]">
                <div className="flex items-center gap-4">
                  {selectedPlatform === 'instagram' ? <InstagramLogo size={28} weight="fill" className="text-pink-500" /> : <FacebookLogo size={28} weight="fill" className="text-blue-500" />}
                  <div className="flex items-center gap-3">
                    <h3 className="text-xl font-black text-foreground uppercase tracking-tight">{selectedPlatform}</h3>
                    <span className="text-muted-foreground font-bold text-sm">— {profileDisplayName} 🥷</span>
                  </div>
                </div>
                <Badge className="bg-muted text-muted-foreground border-none font-black text-[12px] px-3 py-1 rounded-lg uppercase">{piiItems.length} items</Badge>
              </div>

              <div className="space-y-4">
                {piiItems.length > 0 ? piiItems.map((item) => {
                  const getIcon = (type: string) => {
                    switch (type.toUpperCase()) {
                      case 'EDUCATION': return <GraduationCap size={24} />;
                      case 'WORKPLACE': return <Briefcase size={24} />;
                      case 'PHONE': return <Phone size={24} />;
                      case 'EMAIL': return <Mail size={24} />;
                      case 'LOCATION': return <MapPin size={24} />;
                      case 'BIRTHDAY': return <Cake size={24} />;
                      default: return <Database size={24} />;
                    }
                  };

                  return (
                    <div key={item.id} className="bg-background/30 border-2 border-border rounded-[1.5rem] p-6 flex items-center justify-between hover:border-primary/30 transition-all group">
                      <div className="flex items-center gap-6">
                        <div className="w-12 h-12 bg-muted/20 border border-border rounded-xl flex items-center justify-center text-foreground group-hover:bg-primary group-hover:text-primary-foreground transition-all duration-500">
                          {getIcon(item.type)}
                        </div>
                        <div>
                          <div className="flex items-center gap-3 mb-1">
                            <Badge className={`font-black text-[12px] px-2 py-0.5 uppercase border-none ${item.riskLevel === 'critical' || item.riskLevel === 'high' ? 'bg-red-500 text-white' : 'bg-green-500 text-white'}`}>
                              {item.riskLevel.toUpperCase()}
                            </Badge>
                            <span className="text-[12px] font-black text-muted-foreground uppercase tracking-widest">{item.type}</span>
                          </div>
                          <p className="text-xl font-black text-foreground tracking-tighter mb-0.5 font-mono">{item.value}</p>
                          <div className="text-[12px] text-muted-foreground font-bold uppercase tracking-tight">Exposed on <span className="text-primary font-black">{item.source}</span></div>
                        </div>
                      </div>
                      <Button variant="ghost" className="h-10 px-6 border-2 border-border text-primary rounded-xl font-black uppercase tracking-widest text-[12px] flex gap-2 hover:bg-primary/5">
                        Source <ExternalLink size={12} />
                      </Button>
                    </div>
                  );
                }) : (
                  <div className="text-center py-16 bg-muted/5 rounded-[1.5rem] border-2 border-dashed border-border">
                    <p className="text-muted-foreground font-black uppercase tracking-widest text-xs">No PII items detected in this profile.</p>
                  </div>
                )}
              </div>

            </div>
          </div>
        </section>

      </div>
    );
  };

  return (
    <div className="min-h-screen bg-background text-foreground font-sans selection:bg-primary/20">
      <AnimatePresence mode="wait">
        {step === 'input' && (
          <motion.div key="input" initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} exit={{ opacity: 0, y: -10 }}>
            {renderInputPage()}
          </motion.div>
        )}
        {step === 'transliterating' && (
          <TransliterationSelector 
            original={targetName}
            variants={transliterationVariants}
            onSelect={(variant: string) => {
              setTransliteratedName(variant);
              handleStartAnalysis(variant);
            }}
            onCancel={() => setStep('input')}
          />
        )}
        {step === 'searching' && (
          <motion.div key="searching" initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }}>
            {renderSearchingPage()}
          </motion.div>
        )}
        {step === 'selecting' && (
          <motion.div key="selecting" initial={{ opacity: 0, scale: 0.98 }} animate={{ opacity: 1, scale: 1 }} exit={{ opacity: 0, scale: 1.02 }}>
            {renderSelectionPage()}
          </motion.div>
        )}
        {step === 'results' && (
          <motion.div key="results" initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }}>
            {renderResultsPage()}
          </motion.div>
        )}
      </AnimatePresence>
      
      <UsageLimitModal 
        isOpen={showLimitModal} 
        onClose={() => setShowLimitModal(false)} 
        featureName="Social Media Analysis" 
      />
    </div>
  );
}
