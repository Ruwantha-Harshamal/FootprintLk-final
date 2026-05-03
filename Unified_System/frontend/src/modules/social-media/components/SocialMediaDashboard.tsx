"use client";

import { useState, useEffect } from 'react';
import { Card, CardContent } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Badge } from '@/components/ui/badge';
import { Search, Info, ArrowLeft, Download, FileText, CheckCircle, ShieldAlert, GraduationCap, Briefcase, ExternalLink, Activity, Globe, Users } from 'lucide-react';
import { FacebookLogo, InstagramLogo } from '@phosphor-icons/react';
import { motion, AnimatePresence } from 'framer-motion';
import { socialMediaApi } from '../services/socialMediaApi';
import { ScanResult, SocialProfile, ExtractedPII, RiskLevel } from '../types';
import { UsageLimitModal } from '@/shared/components/modals/UsageLimitModal';
import { useAuthStore } from '@/shared/store/authStore';
import { apiClient } from '@/shared/services/api';
import { exportToPDF } from '@/shared/utils/ReportGenerator';

export function SocialMediaDashboard() {
  const [targetName, setTargetName] = useState('');
  const [selectedPlatform, setSelectedPlatform] = useState<'facebook' | 'instagram'>('instagram');
  const [scanResult, setScanResult] = useState<ScanResult>({
    scanId: '',
    targetName: '',
    status: 'idle',
    progress: 0,
    profilesFound: [],
    extractedPII: [],
    summary: { totalProfiles: 0, criticalRiskItems: 0, highRiskItems: 0, impersonationThreats: 0 },
    recommendations: []
  });

  // Usage Limit State
  const { setUser } = useAuthStore();
  const [showLimitModal, setShowLimitModal] = useState(false);

  const handleStartAnalysis = async () => {
    if (!targetName.trim()) return;

    setScanResult(prev => ({ ...prev, status: 'scanning', progress: 10 }));

    try {
      // 1. Check Usage Limit
      try {
        const usageCheck = await apiClient.post('/api/auth/usage/check-and-increment', { feature: 'social-media' });
        if (!usageCheck.allowed) {
          setShowLimitModal(true);
          setScanResult(prev => ({ ...prev, status: 'idle' }));
          return;
        }
        if (usageCheck.user) {
          setUser(usageCheck.user);
        }
      } catch (usageError: any) {
        if (usageError.response?.status === 403) {
          setShowLimitModal(true);
          setScanResult(prev => ({ ...prev, status: 'idle' }));
          return;
        }
        console.warn('Usage check bypass due to error:', usageError);
      }

      setScanResult(prev => ({ ...prev, progress: 30 }));
      
      // 2. Main Analysis Call (DFA Backend)
      // Automatically detect if identifier is a name (contains spaces)
      const isName = targetName.trim().includes(' ');
      // Instant Sync: Save basic info immediately so Advisor is ready even if scan is slow
      localStorage.setItem('social_footprint_data', JSON.stringify({
        targetName: targetName,
        platform: selectedPlatform,
        status: 'scanning',
        timestamp: Date.now()
      }));

      const apiResponse = await socialMediaApi.startScan({
        identifier: targetName,
        identifier_type: isName ? 'name' : 'username',
        use_search: true, // Enable robust session-based discovery
        platforms: [selectedPlatform] // Target ONLY the selected surface area
      });

      const response = apiResponse.data;

      setScanResult(prev => ({ ...prev, progress: 85 }));

      // Map OSINT Backend response to UI types
      const profiles: SocialProfile[] = Object.entries(response.platform_results || {}).map(([key, res]: [string, any], idx) => {
        const pName = key.charAt(0).toUpperCase() + key.slice(1);
        return {
          id: `profile-${idx}`,
          platform: pName,
          username: res.username || targetName,
          fullName: res.name || targetName,
          profileUrl: res.url || '',
          matchScore: res.success ? 100 : 0,
          isImpersonationRisk: response.overall_risk === 'high' || response.overall_risk === 'critical',
          status: res.success ? 'active' : 'not_found',
          extractedData: res.extracted_data || []
        };
      });

      // Map recommendations based on risk
      const recommendations = [];
      const risk = (response.overall_risk || 'low').toLowerCase();
      if (risk === 'high' || risk === 'critical') {
        recommendations.push({ id: 'rec-1', text: 'Critical data exposure detected. Review privacy settings immediately.', severity: 'critical' as RiskLevel });
        recommendations.push({ id: 'rec-2', text: 'Possible impersonation accounts found. Consider reporting them.', severity: 'high' as RiskLevel });
      } else {
        recommendations.push({ id: 'rec-1', text: 'Your digital footprint appears relatively secure. Continue monitoring for changes.', severity: 'low' as RiskLevel });
      }

      // 3. Extract and Merge all PII for the Advisor
      const masterPiiList = [...(response.exposed_pii || [])];
      
      // Also collect from individual profiles if any were missed
      Object.values(response.platform_results || {}).forEach((res: any) => {
        if (res.extracted_data && Array.isArray(res.extracted_data)) {
          res.extracted_data.forEach((item: any) => {
            if (!masterPiiList.some(p => p.value === item.value && p.type === item.type)) {
              masterPiiList.push(item);
            }
          });
        }
      });

      const piiItems: ExtractedPII[] = masterPiiList.map((item: any, idx: number) => ({
        id: `pii-${idx}`,
        type: (item.type || 'unknown').toUpperCase(),
        value: item.value,
        source: item.platform || 'OSINT Engine',
        riskLevel: (item.risk_level?.toLowerCase() as RiskLevel) || 'medium'
      }));

      setScanResult(prev => ({ ...prev, progress: 98 }));

      // Add impersonations to PII for visibility
      (response.possible_impersonations || []).forEach((imp, idx) => {
        piiItems.push({
          id: `imp-${idx}`,
          type: 'IMPERSONATION',
          value: `${imp.name} on ${imp.platform}`,
          source: 'Detection Engine',
          riskLevel: 'high'
        });
      });

      setScanResult(prev => ({ ...prev, progress: 98 }));

      const riskLevel = (response.overall_risk || 'low').toLowerCase() as RiskLevel;
      const riskScore = riskLevel === 'critical' ? 95 : (riskLevel === 'high' ? 80 : (riskLevel === 'medium' ? 50 : 20));

      setScanResult({
        scanId: Date.now().toString(),
        targetName: targetName,
        status: 'completed',
        progress: 100,
        profilesFound: profiles,
        extractedPII: piiItems,
        summary: {
          totalProfiles: profiles.length,
          criticalRiskItems: riskLevel === 'critical' ? 1 : 0,
          highRiskItems: riskLevel === 'high' ? 1 : 0,
          impersonationThreats: (response.possible_impersonations || []).length
        },
        recommendations: recommendations
      });

      // Save findings for the Privacy Advisor and Report (Auto-fill)
      const advisorData = {
        targetName: targetName,
        impersonation_detected: (response.possible_impersonations || []).length > 0,
        impersonation_threats: (response.possible_impersonations || []).length,
        platforms: profiles.map(p => p.platform),
        platform: selectedPlatform,
        profiles: profiles,
        extractedPII: piiItems,
        findings: piiItems,
        riskScore: riskScore,
        riskLevel: riskLevel,
        recommendations: recommendations,
        timestamp: Date.now()
      };
      
      localStorage.setItem('social_footprint_data', JSON.stringify(advisorData));
      console.log('✅ OSINT Data saved for Privacy Advisor:', advisorData);
    } catch (e) {
      console.error('Scan Error:', e);
      setScanResult(prev => ({ ...prev, status: 'idle' }));
    }
  };

  const handleExportPDF = () => {
    exportToPDF('social-report-content', `Social_Media_Report_${targetName}`);
  };

  return (
    <div className="w-full">
      <AnimatePresence mode="wait">
        {scanResult.status === 'idle' || scanResult.status === 'scanning' ? (
          <motion.div 
            key="idle"
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -10 }}
            transition={{ duration: 0.3 }}
            className="flex justify-center"
          >
            <Card className="w-full max-w-2xl shadow-[0_0_30px_rgba(0,0,0,0.5)] border-border bg-card">
              <CardContent className="p-8 md:p-10">
                <div className="space-y-8">
                  {/* Input Section */}
                  <div className="space-y-3">
                    <label className="text-sm font-medium text-foreground tracking-wide uppercase">Enter Target Identifier</label>
                    <Input
                      placeholder="e.g., Dushan or දුෂාන්"
                      className="text-base py-6 px-4 bg-background border-border focus-visible:ring-primary shadow-[0_0_15px_rgba(0,255,255,0.05)]"
                      value={targetName}
                      onChange={(e) => setTargetName(e.target.value)}
                      disabled={scanResult.status === 'scanning'}
                    />
                    <p className="text-xs text-muted-foreground">Supports English and Sinhala (සිංහල) input</p>
                  </div>

                  {/* Platform Selection */}
                  <div className="space-y-4 text-center">
                    <div>
                      <h3 className="text-sm font-medium text-foreground tracking-wide uppercase">Target Vector</h3>
                      <p className="text-xs text-muted-foreground">Select surface area to scan</p>
                    </div>
                    
                    <div className="flex justify-center gap-4">
                      <Button 
                        variant="outline" 
                        type="button"
                        onClick={() => setSelectedPlatform('facebook')}
                        disabled={scanResult.status === 'scanning'}
                        className={`py-6 px-8 rounded-md flex items-center gap-2 transition-all duration-300 ${
                          selectedPlatform === 'facebook' 
                            ? 'border-primary bg-primary/10 text-primary shadow-[0_0_15px_rgba(0,255,255,0.2)]' 
                            : 'border-border bg-background text-muted-foreground hover:border-primary/50 hover:bg-muted/30'
                        }`}
                      >
                        <FacebookLogo className={`h-5 w-5 ${selectedPlatform === 'facebook' ? 'text-primary' : 'text-muted-foreground'}`} />
                        <span className="font-medium tracking-wide">Facebook</span>
                        {selectedPlatform === 'facebook' && <CheckCircle className="h-4 w-4 ml-1" />}
                      </Button>

                      <Button 
                        variant="outline" 
                        type="button"
                        onClick={() => setSelectedPlatform('instagram')}
                        disabled={scanResult.status === 'scanning'}
                        className={`py-6 px-8 rounded-md flex items-center gap-2 transition-all duration-300 ${
                          selectedPlatform === 'instagram' 
                            ? 'border-primary bg-primary/10 text-primary shadow-[0_0_15px_rgba(0,255,255,0.2)]' 
                            : 'border-border bg-background text-muted-foreground hover:border-primary/50 hover:bg-muted/30'
                        }`}
                      >
                        <InstagramLogo className={`h-5 w-5 ${selectedPlatform === 'instagram' ? 'text-primary' : 'text-muted-foreground'}`} />
                        <span className="font-medium tracking-wide">Instagram</span>
                        {selectedPlatform === 'instagram' && <CheckCircle className="h-4 w-4 ml-1" />}
                      </Button>
                    </div>
                    <p className="text-xs text-muted-foreground italic lowercase font-mono">[{selectedPlatform}_selected]</p>
                  </div>

                  {/* Submit Button */}
                  <div className="pt-2">
                    <Button 
                      onClick={handleStartAnalysis} 
                      disabled={!targetName.trim() || scanResult.status === 'scanning'}
                      className="w-full bg-primary hover:bg-primary/90 text-primary-foreground py-6 text-base font-semibold shadow-[0_0_15px_rgba(0,255,255,0.3)] transition-all relative overflow-hidden tracking-widest uppercase"
                    >
                      {scanResult.status === 'scanning' ? (
                        <>
                          <div className="absolute inset-0 bg-background/20" style={{ width: `${scanResult.progress}%`, transition: 'width 0.5s ease' }} />
                          <Activity className="animate-spin h-5 w-5 mr-2 relative z-10" />
                          <span className="relative z-10">Initializing Routine... {scanResult.progress}%</span>
                        </>
                      ) : (
                        'Execute Scan'
                      )}
                    </Button>
                  </div>

                  {/* Informational Box */}
                  <div className="bg-primary/5 border border-primary/20 rounded-lg p-5 shadow-sm">
                    <div className="flex items-start gap-3">
                      <Info className="h-5 w-5 text-primary shrink-0 mt-0.5" />
                      <div>
                        <h4 className="font-semibold text-primary text-sm mb-1 tracking-wide uppercase">Operational Protocol:</h4>
                        <ol className="list-decimal list-inside text-sm text-muted-foreground space-y-1.5 ml-1">
                          <li>Configure target vectors and parameters</li>
                          <li>Execute cross-reference data scraping algorithms</li>
                          <li>Analyze profiles for critical PII and impersonation risks</li>
                        </ol>
                      </div>
                    </div>
                  </div>
                </div>
              </CardContent>
            </Card>
          </motion.div>
        ) : (
          <motion.div 
            key="results"
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            className="space-y-8"
          >
            {/* Header / Sub-navigation */}
            <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 border-b border-border pb-4">
              <div className="flex items-center gap-4">
                <Button 
                  variant="ghost" 
                  size="sm" 
                  className="text-muted-foreground hover:text-foreground hover:bg-muted -ml-2 transition-colors uppercase tracking-wider text-xs"
                  onClick={() => setScanResult(prev => ({ ...prev, status: 'idle', progress: 0 }))}
                >
                  <ArrowLeft className="h-4 w-4 mr-1" /> Terminate
                </Button>
                <div className="h-4 w-px bg-border" />
                <div className="flex items-center gap-2">
                  <span className="font-semibold text-lg text-foreground tracking-wide uppercase">Threat Report</span>
                  <Badge variant="secondary" className="bg-muted text-foreground border border-border rounded-sm font-mono text-xs shadow-none">
                    TARGET: {targetName}
                  </Badge>
                </div>
              </div>
              <div className="flex items-center gap-3">
                <Button 
                  onClick={() => window.location.href = '/dashboard/report'}
                  variant="outline" 
                  className="border-primary/50 text-primary bg-primary/5 hover:bg-primary/10 transition-all"
                >
                  <FileText className="h-4 w-4 mr-2" /> View Full Report
                </Button>
                <Button 
                  onClick={handleExportPDF}
                  variant="outline" 
                  className="border-border text-muted-foreground bg-background hover:bg-muted hover:text-foreground transition-all"
                >
                  <Download className="h-4 w-4 mr-2" /> Download Page PDF
                </Button>
                <Button 
                  className="bg-primary hover:bg-primary/90 text-primary-foreground shadow-[0_0_10px_rgba(0,255,255,0.2)] tracking-wide uppercase text-xs"
                  onClick={() => setScanResult(prev => ({ ...prev, status: 'idle', progress: 0, targetName: '' }))}
                >
                  New Trace
                </Button>
              </div>
            </div>

            {/* Exposure Summary Section */}
            <div id="social-report-content" className="space-y-8">
              <div className="space-y-4">
                <h2 className="text-lg font-semibold text-foreground tracking-wide uppercase border-l-2 border-primary pl-2">Risk Matrix</h2>
                <Card className="shadow-lg border-border bg-card">
                <CardContent className="p-6">
                  {/* Stat Cards */}
                  <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-6">
                    <div className="border border-destructive/30 bg-destructive/10 rounded-lg p-5 flex flex-col items-center justify-center text-center shadow-[inset_0_0_15px_rgba(255,0,0,0.05)]">
                      <span className="text-4xl font-bold text-destructive mb-1 font-mono">{scanResult.summary.criticalRiskItems}</span>
                      <span className="text-xs font-bold text-destructive/80 tracking-wider uppercase">Critical Vectors</span>
                    </div>
                    <div className="border border-orange-500/30 bg-orange-500/10 rounded-lg p-5 flex flex-col items-center justify-center text-center shadow-[inset_0_0_15px_rgba(255,165,0,0.05)]">
                      <span className="text-4xl font-bold text-orange-500 mb-1 font-mono">{scanResult.summary.highRiskItems}</span>
                      <span className="text-xs font-bold text-orange-500/80 tracking-wider uppercase">High Alert</span>
                    </div>
                    <div className="border border-yellow-500/30 bg-yellow-500/10 rounded-lg p-5 flex flex-col items-center justify-center text-center shadow-[inset_0_0_15px_rgba(255,255,0,0.05)]">
                      <span className="text-4xl font-bold text-yellow-500 mb-1 font-mono">{scanResult.summary.impersonationThreats}</span>
                      <span className="text-xs font-bold text-yellow-500/80 tracking-wider uppercase">Elevated</span>
                    </div>
                    <div className="border border-green-500/30 bg-green-500/10 rounded-lg p-5 flex flex-col items-center justify-center text-center shadow-[inset_0_0_15px_rgba(0,255,0,0.05)]">
                      <span className="text-4xl font-bold text-green-500 mb-1 font-mono">{scanResult.summary.totalProfiles}</span>
                      <span className="text-xs font-bold text-green-500/80 tracking-wider uppercase">Profiles Located</span>
                    </div>
                  </div>

                  {/* Scope Details */}
                  <div className="bg-background border border-border rounded-lg p-4">
                    <p className="text-xs font-semibold text-muted-foreground mb-2 tracking-widest uppercase">Coverage Scope</p>
                    <div className="flex gap-2">
                      <Badge variant="outline" className="bg-muted text-foreground font-normal border-border">Facebook</Badge>
                      <Badge variant="outline" className="bg-muted text-foreground font-normal border-border">Instagram</Badge>
                    </div>
                  </div>
                </CardContent>
              </Card>
            </div>

            {/* Recommendations Section */}
            {scanResult.recommendations.length > 0 && (
              <div className="space-y-4">
                <h2 className="text-lg font-semibold text-foreground tracking-wide uppercase border-l-2 border-primary pl-2">Operational Recommendations</h2>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  {scanResult.recommendations.map((rec) => (
                    <Card key={rec.id} className="border-border bg-card shadow-sm hover:border-primary/50 transition-colors">
                      <CardContent className="p-4 flex gap-3 items-start">
                        <div className={`p-2 rounded-md ${
                          rec.severity === 'critical' ? 'bg-destructive/20 text-destructive' :
                          rec.severity === 'high' ? 'bg-orange-500/20 text-orange-500' :
                          'bg-primary/20 text-primary'
                        }`}>
                          <ShieldAlert className="h-4 w-4" />
                        </div>
                        <div>
                          <p className="text-sm font-medium text-foreground">{rec.text}</p>
                          <Badge variant="outline" className="mt-2 text-[10px] uppercase border-border font-mono">{rec.severity}</Badge>
                        </div>
                      </CardContent>
                    </Card>
                  ))}
                </div>
              </div>
            )}

            {/* Detected Profiles Section */}
            <div className="space-y-4">
              <h2 className="text-lg font-semibold text-foreground tracking-wide uppercase border-l-2 border-primary pl-2">Detected Profiles</h2>
              <div className="grid grid-cols-1 gap-4">
                {scanResult.profilesFound.map((profile) => (
                  <div key={profile.id} className="border border-border rounded-lg p-5 flex flex-col md:flex-row gap-4 justify-between items-start md:items-center bg-background hover:border-primary/50 transition-all duration-300 shadow-sm relative overflow-hidden group">
                    <div className={`absolute left-0 top-0 bottom-0 w-1 ${profile.isImpersonationRisk ? 'bg-destructive' : 'bg-primary/50'} group-hover:bg-primary transition-colors`} />
                    <div className="flex gap-4 items-start pl-2">
                      <div className="bg-muted border border-border p-2.5 rounded-md shrink-0 mt-1">
                        {profile.platform === 'Facebook' ? <FacebookLogo className="h-5 w-5 text-primary" /> : <InstagramLogo className="h-5 w-5 text-primary" />}
                      </div>
                      <div className="space-y-1.5">
                        <div className="flex items-center gap-2">
                          {profile.isImpersonationRisk && <Badge className="bg-destructive/20 text-destructive border border-destructive/30 uppercase text-[10px] px-1.5 py-0 rounded-sm font-bold shadow-none tracking-widest">Risk</Badge>}
                          <span className="text-xs font-bold text-muted-foreground tracking-widest uppercase">{profile.platform}</span>
                        </div>
                        <p className="text-lg font-semibold text-foreground font-mono truncate max-w-[200px] md:max-w-md">"{profile.username}"</p>
                        <div className="space-y-0.5 pt-1">
                          <p className="text-xs text-muted-foreground">
                            Detected profile on <span className="font-semibold text-primary uppercase">{profile.platform}</span>
                          </p>
                        </div>
                      </div>
                    </div>
                    <Button 
                      variant="outline" 
                      size="sm" 
                      className="bg-primary/10 text-primary hover:bg-primary hover:text-primary-foreground border border-primary/30 shadow-none shrink-0 transition-colors"
                      onClick={() => window.open(profile.profileUrl, '_blank')}
                    >
                      <ExternalLink className="h-4 w-4 mr-2" /> View Profile
                    </Button>
                  </div>
                ))}
              </div>
            </div>

            {/* Exposed PII Section */}
            <Card className="shadow-lg border-border bg-card overflow-hidden">
              <div className="bg-muted/50 px-6 py-4 border-b border-border flex items-center gap-3">
                <div className="bg-primary/20 border border-primary/30 p-2 rounded-md">
                  <FileText className="h-5 w-5 text-primary" />
                </div>
                <div>
                  <h3 className="text-base font-semibold text-foreground tracking-wide uppercase">Extracted Identifiers (PII)</h3>
                  <p className="text-xs text-muted-foreground">Classified data points exposed on the clearweb</p>
                </div>
              </div>

              <CardContent className="p-6">
                <div className="bg-primary/5 border border-primary/20 rounded-md px-4 py-3 flex items-center justify-between mb-4">
                  <div className="flex items-center gap-2">
                    <ShieldAlert className="h-5 w-5 text-primary" />
                    <span className="font-semibold text-foreground tracking-wide uppercase">Extraction Grid</span>
                    <span className="text-muted-foreground mx-1">::</span>
                    <span className="text-muted-foreground font-mono text-sm">{targetName}</span>
                  </div>
                  <span className="text-xs font-semibold text-primary bg-primary/10 px-2 py-1 rounded border border-primary/20 font-mono">{scanResult.extractedPII.length} packets</span>
                </div>

                <div className="space-y-4">
                  {scanResult.extractedPII.map((pii) => (
                    <div key={pii.id} className="border border-border rounded-lg p-5 flex flex-col md:flex-row gap-4 justify-between items-start md:items-center bg-background hover:border-primary/50 transition-all duration-300 shadow-sm relative overflow-hidden group">
                      <div className={`absolute left-0 top-0 bottom-0 w-1 ${pii.riskLevel === 'high' || pii.riskLevel === 'critical' ? 'bg-orange-500' : 'bg-yellow-500/50'} group-hover:bg-primary transition-colors`} />
                      <div className="flex gap-4 items-start pl-2">
                        <div className="bg-muted border border-border p-2.5 rounded-md shrink-0 mt-1">
                          {pii.type.includes('EMAIL') ? <Globe className="h-5 w-5 text-primary" /> : 
                           pii.type.includes('PHONE') ? <Activity className="h-5 w-5 text-primary" /> :
                           pii.type.includes('PERSON') || pii.type.includes('MENTION') ? <Users className="h-5 w-5 text-primary" /> :
                           pii.type.includes('LOCATION') ? <Globe className="h-5 w-5 text-primary" /> :
                           pii.type.includes('EDU') ? <GraduationCap className="h-5 w-5 text-primary" /> : <Briefcase className="h-5 w-5 text-primary" />}
                        </div>
                        <div className="space-y-1.5">
                          <div className="flex items-center gap-2">
                            <Badge className={`${pii.riskLevel === 'high' || pii.riskLevel === 'critical' ? 'bg-orange-500/20 text-orange-500 border border-orange-500/30' : 'bg-yellow-500/20 text-yellow-400 border border-yellow-500/30'} uppercase text-[10px] px-1.5 py-0 rounded-sm font-bold shadow-none tracking-widest`}>{pii.riskLevel}</Badge>
                            <span className="text-xs font-bold text-muted-foreground tracking-widest uppercase">{pii.type}</span>
                          </div>
                          <p className="text-lg font-semibold text-foreground font-mono">"{pii.value}"</p>
                          <div className="space-y-0.5 pt-1">
                            <p className="text-xs text-muted-foreground">
                              Intercepted via <span className="font-semibold text-primary uppercase">Unified Analysis</span>
                            </p>
                          </div>
                        </div>
                      </div>
                      <Button variant="outline" size="sm" className="bg-primary/10 text-primary hover:bg-primary hover:text-primary-foreground border border-primary/30 shadow-none shrink-0 transition-colors">
                        <ExternalLink className="h-4 w-4 mr-2" /> Inspect Block
                      </Button>
                    </div>
                  ))}

                  {scanResult.extractedPII.length === 0 && (
                    <div className="text-center py-10 text-muted-foreground">
                      No PII exposure detected in this trace.
                    </div>
                  )}
                </div>
              </CardContent>
            </Card>
            </div>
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
