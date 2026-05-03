"use client";

import { useState, useEffect, useRef } from 'react';
import { DashboardLayout } from '@/shared/components/layout/DashboardLayout';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import { Input } from '@/components/ui/input';
import {
  Shield, AlertTriangle, Scale, Lightbulb,
  Database, FileText, BookOpen, ArrowLeft, Search, Download, ChevronRight
} from 'lucide-react';
import { UsageLimitModal } from '@/shared/components/modals/UsageLimitModal';
import { useAuthStore } from '@/shared/store/authStore';
import { apiClient } from '@/shared/services/api';
import { exportToPDF } from '@/shared/utils/ReportGenerator';
import { PrintableReport } from '@/shared/components/reports/PrintableReport';

// --- Mock Data Types ---
const dataTypes = [
  { id: 'fullName', label: 'Full Name', icon: '📄' },
  { id: 'idNic', label: 'ID / NIC', icon: '🆔' },
  { id: 'phone', label: 'Phone', icon: '📱' },
  { id: 'email', label: 'Email', icon: '💬' },
  { id: 'address', label: 'Address', icon: '📍' },
  { id: 'birthDate', label: 'Birth Date', icon: '📅' },
  { id: 'username', label: 'Username', icon: '👤' },
  { id: 'location', label: 'Location', icon: '🏢' },
  { id: 'passwords', label: 'Passwords', icon: '🔑' },
  { id: 'ipAddress', label: 'IP Address', icon: '🌐' },
];

const riskFactors = [
  { id: 'impersonation', label: 'Impersonation Detected', icon: '⚠️' },
  { id: 'imageExposed', label: 'Image / Photo Exposed', icon: '📸' },
];

const mockLegalClauses = [
  { code: 'OSA 18(a)', text: 'Online cheating by personation', score: 0.81, color: 'bg-green-500' },
  { code: 'OSA 18(c)', text: 'Online cheating by personation', score: 0.81, color: 'bg-green-500' },
  { code: 'OSA 18(b)', text: 'Online cheating by personation', score: 0.79, color: 'bg-yellow-500' },
  { code: 'CCA 4(b)', text: 'Securing unauthorized access to information with intent', score: 0.78, color: 'bg-red-500' },
];

const mockRecommendations = [
  'File a complaint with the Sri Lanka CERT (Computer Emergency Readiness Team)',
  'Report the impersonation to the relevant social media platform',
  'Document all evidence of impersonation for legal proceedings',
  'Consider filing a complaint under the Online Safety Act',
  'Enable two-factor authentication on all accounts',
  'Monitor your accounts for unauthorized activity',
  'Consider a credit freeze to prevent identity theft',
];

type TabKey = 'clauses' | 'why' | 'recommendations' | 'coverage';

export default function RiskScoringPage() {
  const [view, setView] = useState<'input' | 'results'>('input');
  const [selectedData, setSelectedData] = useState<string[]>([]);
  const [selectedFactors, setSelectedFactors] = useState<string[]>([]);
  const [platform, setPlatform] = useState('');
  const [activeTab, setActiveTab] = useState<TabKey>('clauses');
  const [autoFilled, setAutoFilled] = useState(false);
  const printableReportRef = useRef<HTMLDivElement>(null);

  // Usage Limit State
  const { setUser } = useAuthStore();
  const [showLimitModal, setShowLimitModal] = useState(false);
  const [analyzing, setAnalyzing] = useState(false);

  // Auto-fill logic from other modules
  useEffect(() => {
    const loadAutoFillData = () => {
      let dataFound = false;
      const newSelectedData = new Set<string>();
      const newSelectedFactors = new Set<string>();
      let newPlatform = '';

      const breachData = localStorage.getItem('breach_detected_data');
      if (breachData) {
        try {
          const { data_classes } = JSON.parse(breachData);
          if (Array.isArray(data_classes)) {
            data_classes.forEach((cls: string) => {
              const lower = cls.toLowerCase();
              if (lower.includes('name')) newSelectedData.add('fullName');
              if (lower.includes('id') || lower.includes('nic')) newSelectedData.add('idNic');
              if (lower.includes('phone')) newSelectedData.add('phone');
              if (lower.includes('email')) newSelectedData.add('email');
              if (lower.includes('address')) newSelectedData.add('address');
              if (lower.includes('birth')) newSelectedData.add('birthDate');
              if (lower.includes('username')) newSelectedData.add('username');
              if (lower.includes('location')) newSelectedData.add('location');
              if (lower.includes('password')) newSelectedData.add('passwords');
              if (lower.includes('ip address')) newSelectedData.add('ipAddress');
            });
            if (data_classes.length > 0) dataFound = true;
          }
        } catch (e) {
          console.error('Error parsing breach data:', e);
        }
      }

      const socialData = localStorage.getItem('social_footprint_data');
      if (socialData) {
        try {
          const { impersonation_detected, platforms } = JSON.parse(socialData);
          if (impersonation_detected) {
            newSelectedFactors.add('impersonation');
            dataFound = true;
          }
          if (platforms && platforms.length > 0) {
            newPlatform = platforms.join(', ');
            dataFound = true;
          }
        } catch (e) {
          console.error('Error parsing social data:', e);
        }
      }

      const imageData = localStorage.getItem('image_exposure_data');
      if (imageData) {
        try {
          const { image_exposed } = JSON.parse(imageData);
          if (image_exposed) {
            newSelectedFactors.add('imageExposed');
            dataFound = true;
          }
        } catch (e) {
          console.error('Error parsing image data:', e);
        }
      }

      if (dataFound) {
        setSelectedData(Array.from(newSelectedData));
        setSelectedFactors(Array.from(newSelectedFactors));
        if (newPlatform) setPlatform(newPlatform);
        setAutoFilled(true);
      }
    };

    loadAutoFillData();
  }, []);

  const toggleData = (id: string) => {
    setSelectedData(prev =>
      prev.includes(id) ? prev.filter(d => d !== id) : [...prev, id]
    );
  };

  const toggleFactor = (id: string) => {
    setSelectedFactors(prev =>
      prev.includes(id) ? prev.filter(f => f !== id) : [...prev, id]
    );
  };

  const calculateScore = () => {
    let total = 0;
    selectedData.forEach(id => {
      switch(id) {
        case 'passwords': case 'idNic': total += 30; break;
        case 'birthDate': case 'ipAddress': total += 20; break;
        case 'phone': case 'address': case 'location': total += 15; break;
        case 'email': case 'fullName': case 'username': total += 10; break;
        default: total += 5;
      }
    });
    if (selectedFactors.includes('impersonation')) total += 40;
    if (selectedFactors.includes('imageExposed')) total += 20;
    if (total > 0 && total < 15) total = 15;
    return Math.min(100, total);
  };

  const getScenarios = () => {
    const scenarios = [];
    if (selectedFactors.includes('impersonation')) {
      scenarios.push({
        title: 'Identity Impersonation',
        badge: 'PRIMARY',
        confidence: 93,
        description: 'Someone is actively impersonating the victim or using their identity fraudulently. This triggers specific criminal provisions under the Online Safety Act.',
        color: 'text-yellow-400 border-yellow-500/30 bg-yellow-500/5',
      });
    }
    if (selectedFactors.includes('imageExposed')) {
      scenarios.push({
        title: 'Visual Media Exposure',
        badge: 'HIGH RISK',
        confidence: 88,
        description: 'Personal photos or videos have been detected on unauthorized platforms, increasing the risk of deepfakes or harassment.',
        color: 'text-orange-400 border-orange-500/30 bg-orange-500/5',
      });
    }
    if (selectedData.length > 3 || selectedData.includes('passwords') || selectedData.includes('idNic')) {
      scenarios.push({
        title: 'Critical Data Leak',
        badge: 'URGENT',
        confidence: 95,
        description: 'Highly sensitive personal identifiers have been compromised, enabling potential account takeover or financial fraud.',
        color: 'text-destructive border-destructive/30 bg-destructive/5',
      });
    }
    if (scenarios.length === 0) {
      scenarios.push({
        title: 'General Data Exposure',
        badge: null,
        confidence: 48,
        description: 'Personal data has been made accessible publicly or to unauthorized parties. Review your footprint regularly.',
        color: 'text-blue-400 border-blue-500/30 bg-blue-500/5',
      });
    }
    return scenarios;
  };

  const [result, setResult] = useState<any>(null);

  const handleAnalyze = async () => {
    setAnalyzing(true);
    
    // Usage check (kept from solid state)
    try {
      const usageCheck = await apiClient.post('/api/auth/usage/check-and-increment', { feature: 'risk-scoring' });
      if (!usageCheck.allowed) {
        setShowLimitModal(true);
        setAnalyzing(false);
        return;
      }
      if (usageCheck.user) {
        setUser(usageCheck.user);
      }
    } catch (error: any) {
      console.warn('Usage check bypass:', error);
    }

    // Map UI selection to backend tags
    const tagMap: Record<string, string> = {
      fullName: 'names',
      idNic: 'nic',
      phone: 'phones',
      email: 'emails',
      address: 'addresses',
      birthDate: 'birthdays',
      username: 'usernames',
      location: 'locations',
      passwords: 'passwords',
      ipAddress: 'ip_addresses'
    };

    const tags = selectedData.map(id => tagMap[id]).filter(Boolean);
    const impersonate = selectedFactors.includes('impersonation');
    const img_exposed = selectedFactors.includes('imageExposed');

    try {
      const response = await apiClient.post('/api/advisor/analyze', {
        tags,
        impersonate,
        img_exposed,
        platform,
        description: "" // Situation text could be added here if needed
      });

      if (response.data && response.data.valid) {
        setResult(response.data);
        
        // Save to localStorage for compatibility with other modules (Report module)
        const riskData = {
          overallScore: response.data.severity.score,
          riskLevel: response.data.severity.level,
          inferredScenario: response.data.scenario.scenario_description,
          targetName: 'Assessment User',
          matchedClauses: response.data.matched_clauses.map((c: any) => ({
            code: `${c.law_code} ${c.section}`,
            description: c.title,
            relevanceScore: Math.round(c.relevance_score * 100),
            fullText: c.explanation,
            explanation: c.explanation_text?.why_relevant || c.explanation,
            penalty: c.penalty || 'Statutory penalties apply.',
            section: c.section
          })),
          recommendations: response.data.recommendations.map((r: any) => ({
            text: r.action,
            severity: r.priority.toLowerCase(),
            category: 'Legal'
          }))
        };
        localStorage.setItem('risk_assessment_data', JSON.stringify(riskData));
        setView('results');
      }
    } catch (error) {
      console.error('Analysis failed:', error);
    } finally {
      setAnalyzing(false);
    }
  };

  const handleExportPDF = async () => {
    if (!printableReportRef.current) return;
    setAnalyzing(true);
    try {
      await exportToPDF(printableReportRef.current, `Privacy_Risk_Report_${new Date().getTime()}`);
    } catch (error) {
      console.error('PDF export failed:', error);
    } finally {
      setAnalyzing(false);
    }
  };

  const tabs: { key: TabKey; label: string; icon: React.ReactNode }[] = [
    { key: 'clauses', label: `Legal Clauses (${mockLegalClauses.length})`, icon: <Scale className="w-3.5 h-3.5" /> },
    { key: 'why', label: 'Why It Applies', icon: <Lightbulb className="w-3.5 h-3.5" /> },
    { key: 'recommendations', label: `Recommendations (${mockRecommendations.length})`, icon: <BookOpen className="w-3.5 h-3.5" /> },
    { key: 'coverage', label: 'Data Coverage', icon: <Database className="w-3.5 h-3.5" /> },
  ];

  const score = calculateScore();
  const scenarios = getScenarios();
  const severity = score < 25 ? 'LOW' : score < 50 ? 'MODERATE' : score < 75 ? 'HIGH' : 'CRITICAL';
  const severityColor = score < 25 ? 'text-green-500' : score < 50 ? 'text-yellow-400' : score < 75 ? 'text-orange-500' : 'text-destructive';
  const severityDesc = 
    score < 25 ? "Your data exposure is minimal. Maintain good digital hygiene." :
    score < 50 ? "Moderate exposure detected. Some personal identifiers are public. Review your privacy settings." :
    score < 75 ? "High risk! Sensitive data or multiple platforms are involved. Immediate protective action is recommended." :
    "CRITICAL THREAT: Severe data exposure or active impersonation detected. Change passwords and contact authorities immediately.";

  if (view === 'input') {
    return (
      <DashboardLayout>
        <div className="-mx-3 md:-mx-6 -mt-3 md:-mt-6 bg-card border-b border-border pb-24 pt-12 md:pt-16 px-3 md:px-6 text-center text-foreground">
          <h1 className="text-3xl md:text-4xl font-bold mb-2 flex items-center justify-center gap-3">
            <Shield className="h-8 w-8 md:h-10 md:w-10 text-primary drop-shadow-[0_0_12px_rgba(0,200,255,0.5)]" />
            Privacy Advisor
            <span className="text-muted-foreground text-lg">⊙</span>
          </h1>
          <p className="text-sm md:text-base text-muted-foreground font-light">
            Sri Lanka — Data Exposure Risk & Legal Guidance
          </p>
          {autoFilled && (
            <Badge className="mt-4 bg-primary/20 text-primary border-primary/30 animate-pulse">
              ✨ Findings Auto-filled from Scans
            </Badge>
          )}
        </div>

        <div className="max-w-2xl mx-auto -mt-12 relative z-10 space-y-6">
          <Card className="border-border bg-background shadow-xl overflow-hidden">
            <CardContent className="p-4 md:p-8 space-y-6">
              <Input placeholder="Describe the situation (optional)" className="bg-muted/50 border-border h-12 text-sm" />
              <div className="space-y-3">
                <h3 className="text-xs font-bold uppercase tracking-widest text-primary">What personal data has been exposed?</h3>
                <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
                  {dataTypes.map(dt => (
                    <label key={dt.id} className="flex items-center gap-2 cursor-pointer group">
                      <div className={`w-5 h-5 rounded border-2 flex items-center justify-center transition-all ${selectedData.includes(dt.id) ? 'bg-destructive border-destructive' : 'border-muted-foreground/40 group-hover:border-primary/60'}`} onClick={() => toggleData(dt.id)}>
                        {selectedData.includes(dt.id) && <svg className="w-3 h-3 text-white" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={3}><path strokeLinecap="round" strokeLinejoin="round" d="M5 13l4 4L19 7" /></svg>}
                      </div>
                      <span className="text-sm text-foreground">{dt.icon} {dt.label}</span>
                    </label>
                  ))}
                </div>
              </div>
              <div className="space-y-3">
                <h3 className="text-xs font-bold uppercase tracking-widest text-primary">Additional Risk Factors</h3>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
                  {riskFactors.map(rf => (
                    <label key={rf.id} className="flex items-center gap-2 cursor-pointer group">
                      <div className={`w-5 h-5 rounded border-2 flex items-center justify-center transition-all ${selectedFactors.includes(rf.id) ? 'bg-destructive border-destructive' : 'border-muted-foreground/40 group-hover:border-primary/60'}`} onClick={() => toggleFactor(rf.id)}>
                        {selectedFactors.includes(rf.id) && <svg className="w-3 h-3 text-white" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={3}><path strokeLinecap="round" strokeLinejoin="round" d="M5 13l4 4L19 7" /></svg>}
                      </div>
                      <span className="text-sm text-foreground">{rf.icon} {rf.label}</span>
                    </label>
                  ))}
                </div>
              </div>
              <Input placeholder="🌐 Which platform? (e.g. Facebook, Telegram)" value={platform} onChange={e => setPlatform(e.target.value)} className="bg-muted/50 border-border h-12 text-sm" />
              <Button onClick={handleAnalyze} disabled={analyzing} className="w-full h-14 text-base font-semibold bg-blue-600 hover:bg-blue-700 text-white shadow-[0_0_20px_rgba(59,130,246,0.3)] transition-all">
                {analyzing ? <Search className="w-5 h-5 mr-2 animate-spin" /> : <Search className="w-5 h-5 mr-2" />}
                {analyzing ? 'Processing...' : 'Analyze My Risk'}
              </Button>
            </CardContent>
          </Card>
        </div>
        <UsageLimitModal isOpen={showLimitModal} onClose={() => setShowLimitModal(false)} featureName="Privacy Risk Advisor" />
      </DashboardLayout>
    );
  }

  const displayScore = result?.severity?.score ?? calculateScore();
  const displaySeverity = result?.severity?.level ?? severity;
  const displaySeverityColor = displayScore < 25 ? 'text-green-500' : displayScore < 50 ? 'text-yellow-400' : displayScore < 75 ? 'text-orange-500' : 'text-destructive';
  const displaySeverityDesc = result?.scenario?.scenario_description ?? severityDesc;

  return (
    <DashboardLayout>
      <div className="-mx-3 md:-mx-6 -mt-3 md:-mt-6 bg-card border-b border-border pb-6 pt-4 md:pt-6 px-3 md:px-6">
        <Button variant="outline" size="sm" className="border-primary text-primary hover:bg-primary/10" onClick={() => setView('input')}>
          <ArrowLeft className="w-4 h-4 mr-1" /> Back to Input
        </Button>
      </div>

      <div className="max-w-3xl mx-auto mt-4 md:mt-6 space-y-6">
        <div id="risk-report-content" className="space-y-6">
          <div className="text-center">
            <h1 className="text-2xl md:text-3xl font-bold flex items-center justify-center gap-3">
              <Shield className="w-7 h-7 text-primary" />
              Risk Report
            </h1>
          </div>

          <Card className="border-purple-500/30 bg-gradient-to-br from-purple-900/20 to-purple-800/10 overflow-hidden">
            <CardContent className="py-8 text-center space-y-2">
              <p className="text-xs uppercase tracking-[0.25em] text-purple-400 font-semibold">Privacy Risk Score</p>
              <p className={`text-6xl md:text-7xl font-black ${displaySeverityColor}`}>{displayScore}</p>
              <p className={`text-lg font-bold tracking-wider ${displaySeverityColor}`}>{displaySeverity}</p>
              <p className="text-xs text-muted-foreground max-w-md mx-auto mt-2 leading-relaxed italic">"{displaySeverityDesc}"</p>
            </CardContent>
          </Card>

          <div className="grid grid-cols-3 gap-3">
            {[
              { value: result?.validated_input?.normalized_tags?.length || selectedData.length, label: 'Data Types Exposed' },
              { value: result?.detected_scenarios?.length || scenarios.length, label: 'Scenarios Detected' },
              { value: result?.matched_clauses?.length || 0, label: 'Legal Clauses' },
            ].map((stat, i) => (
              <Card key={i} className="border-border bg-background text-center">
                <CardContent className="py-4 md:py-6">
                  <p className="text-2xl md:text-3xl font-black text-foreground">{stat.value}</p>
                  <p className="text-[10px] md:text-xs text-muted-foreground mt-1 leading-tight">{stat.label}</p>
                </CardContent>
              </Card>
            ))}
          </div>

          <Card className="border-border bg-background">
            <CardContent className="py-4 px-4 md:px-6">
              <p className="text-[10px] uppercase tracking-widest text-muted-foreground mb-3">Exposed Data Inputs</p>
              <div className="flex flex-wrap gap-2">
                {(result?.validated_input?.normalized_tags || selectedData).map((id: string) => {
                  // Attempt to map back to UI labels for icons
                  const uiId = Object.keys({
                    fullName: 'names', idNic: 'nic', phone: 'phones', email: 'emails',
                    address: 'addresses', birthDate: 'birthdays', username: 'usernames',
                    location: 'locations', passwords: 'passwords', ipAddress: 'ip_addresses'
                  }).find(key => (
                    {
                      fullName: 'names', idNic: 'nic', phone: 'phones', email: 'emails',
                      address: 'addresses', birthDate: 'birthdays', username: 'usernames',
                      location: 'locations', passwords: 'passwords', ipAddress: 'ip_addresses'
                    } as any)[key] === id) || id;
                  
                  const dt = dataTypes.find(d => d.id === uiId);
                  return (
                    <Badge key={id} variant="secondary" className="bg-muted text-foreground text-xs px-3 py-1">
                      {dt?.icon || '📄'} {dt?.label || id.replace(/_/g, ' ')}
                    </Badge>
                  );
                })}
                {selectedFactors.includes('impersonation') && (
                  <Badge className="bg-yellow-500/20 text-yellow-400 border-yellow-500/30 text-xs px-3 py-1">⚠️ Impersonation</Badge>
                )}
              </div>
            </CardContent>
          </Card>

          <div className="space-y-3">
            <h2 className="text-sm font-bold uppercase tracking-widest text-foreground flex items-center gap-2">
              <Shield className="w-4 h-4 text-primary" />
              Detected Scenarios
            </h2>
            {(result?.detected_scenarios || scenarios).map((s: any, i: number) => (
              <Card key={i} className={`border-l-4 ${s.color || 'border-blue-500'} bg-background/40 overflow-hidden`}>
                <CardContent className="py-4 px-4 md:px-6">
                  <div className="flex items-center justify-between mb-2">
                    <div className="flex items-center gap-2">
                      <h3 className="font-bold text-foreground">{s.key?.replace(/_/g, ' ') || s.title}</h3>
                      {s.badge && <Badge variant="outline" className="text-[10px] border-yellow-500/50 text-yellow-400 px-1.5 py-0">{s.badge}</Badge>}
                    </div>
                    <span className="text-sm font-mono text-primary">{Math.round((s.confidence || 0.8) * 100)}% confidence</span>
                  </div>
                  <p className="text-sm text-muted-foreground leading-relaxed">
                    {s.description || "The analysis engine has detected patterns consistent with this privacy threat scenario."}
                  </p>
                </CardContent>
              </Card>
            ))}
          </div>

          <div className="space-y-4">
            <div className="flex flex-wrap gap-1 border-b border-border pb-2">
              {tabs.map(tab => (
                <button 
                  key={tab.key} 
                  onClick={() => setActiveTab(tab.key)} 
                  className={`flex items-center gap-1.5 px-3 py-2 text-xs font-medium rounded-t-md transition-colors ${activeTab === tab.key ? 'bg-primary/10 text-primary border-b-2 border-primary' : 'text-muted-foreground hover:text-foreground hover:bg-muted/30'}`}
                >
                  {tab.icon} {tab.label}
                </button>
              ))}
            </div>

            {activeTab === 'clauses' && (
              <div className="space-y-3">
                <p className="text-xs text-muted-foreground">The following legal provisions are triggered by your data exposure:</p>
                {result?.matched_clauses?.map((clause: any, i: number) => (
                  <Card key={i} className="border-l-4 border-primary/50 bg-background overflow-hidden hover:bg-muted/5 transition-colors">
                    <CardContent className="py-4 px-4 md:px-6">
                      <div className="flex justify-between items-start mb-2">
                        <div>
                           <p className="text-[10px] font-black text-primary uppercase tracking-widest mb-1">{clause.law_code} § {clause.section}</p>
                           <h4 className="font-bold text-foreground">{clause.title}</h4>
                        </div>
                        <Badge className="bg-primary/10 text-primary border-primary/20">{Math.round(clause.relevance_score * 100)}% Match</Badge>
                      </div>
                      <p className="text-xs text-muted-foreground leading-relaxed italic bg-muted/20 p-3 rounded-lg border border-border/50">
                        "{clause.explanation}"
                      </p>
                    </CardContent>
                  </Card>
                ))}
              </div>
            )}

            {activeTab === 'why' && (
              <div className="space-y-4">
                {result?.matched_clauses?.map((clause: any, i: number) => {
                  const expl = clause.explanation_text || {};
                  return (
                    <Card key={i} className="border border-border bg-background/60 overflow-hidden shadow-sm">
                      <div className="bg-muted/30 px-6 py-3 border-b border-border flex justify-between items-center">
                        <span className="text-[10px] font-black text-muted-foreground uppercase tracking-[0.2em]">{clause.law_code} SECTION {clause.section}</span>
                        <Badge variant="outline" className="text-[9px] uppercase tracking-tighter">{expl.impact_type || "Compliance"}</Badge>
                      </div>
                      <CardContent className="p-6 space-y-4">
                        <h4 className="text-base font-bold text-foreground">{expl.title || clause.title}</h4>
                        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                          <div className="space-y-2">
                            <p className="text-[10px] font-bold text-primary uppercase tracking-widest">Why It Applies</p>
                            <p className="text-sm text-muted-foreground leading-relaxed">{expl.why_relevant || "This provision is relevant because the exposed data types fall under protected categories defined in the statute."}</p>
                          </div>
                          <div className="space-y-2">
                            <p className="text-[10px] font-bold text-emerald-500 uppercase tracking-widest">Impact Analysis</p>
                            <p className="text-sm text-muted-foreground leading-relaxed">{expl.what_this_means || "Unauthorized exposure of this data may lead to regulatory investigations or statutory penalties."}</p>
                          </div>
                        </div>
                      </CardContent>
                    </Card>
                  );
                })}
              </div>
            )}

            {activeTab === 'recommendations' && (
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                {result?.recommendations?.map((rec: any, i: number) => (
                  <Card key={i} className="border border-border bg-background hover:border-primary/30 transition-all group">
                    <CardContent className="p-5">
                      <div className="flex items-center gap-2 mb-3">
                        <div className={`w-2 h-2 rounded-full ${rec.priority === 'URGENT' ? 'bg-destructive' : 'bg-orange-500'}`} />
                        <span className={`text-[10px] font-black uppercase tracking-widest ${rec.priority === 'URGENT' ? 'text-destructive' : 'text-orange-400'}`}>
                          {rec.priority}
                        </span>
                      </div>
                      <p className="text-sm text-foreground font-semibold leading-relaxed group-hover:text-primary transition-colors">{rec.action}</p>
                      <div className="mt-4 pt-3 border-t border-border flex gap-1 flex-wrap">
                        {rec.linked_clauses?.map((lc: any, idx: number) => (
                          <Badge key={idx} variant="outline" className="text-[9px] bg-muted/50">{lc.law_code} §{lc.section}</Badge>
                        ))}
                      </div>
                    </CardContent>
                  </Card>
                ))}
              </div>
            )}

            {activeTab === 'coverage' && (
              <div className="space-y-6">
                <Card className="border border-primary/20 bg-primary/5">
                  <CardContent className="p-6">
                    <h4 className="text-xs font-black text-primary uppercase tracking-widest mb-4">Statutory Data Coverage</h4>
                    <div className="flex flex-wrap gap-2">
                      {result?.validated_input?.normalized_tags?.map((tag: string) => {
                        const uiId = Object.keys({
                          fullName: 'names', idNic: 'nic', phone: 'phones', email: 'emails',
                          address: 'addresses', birthDate: 'birthdays', username: 'usernames',
                          location: 'locations', passwords: 'passwords', ipAddress: 'ip_addresses'
                        }).find(key => (
                          {
                            fullName: 'names', idNic: 'nic', phone: 'phones', email: 'emails',
                            address: 'addresses', birthDate: 'birthdays', username: 'usernames',
                            location: 'locations', passwords: 'passwords', ipAddress: 'ip_addresses'
                          } as any)[key] === tag) || tag;
                        const dt = dataTypes.find(d => d.id === uiId);
                        return (
                          <div key={tag} className="flex items-center gap-2 bg-background border border-primary/20 px-3 py-2 rounded-xl text-xs font-bold text-foreground">
                            <Shield className="w-3.5 h-3.5 text-primary" />
                            {dt?.label || tag.replace(/_/g, ' ')}
                          </div>
                        );
                      })}
                    </div>
                  </CardContent>
                </Card>

                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                   <Card className="border-border bg-background">
                     <CardContent className="p-5">
                        <p className="text-[10px] font-bold text-muted-foreground uppercase tracking-widest mb-2">Legal Context</p>
                        <p className="text-sm text-foreground font-bold">Full LK-Statute Compliance</p>
                        <p className="text-xs text-muted-foreground mt-1">PDPA (2022), OSA (2024), CCA</p>
                     </CardContent>
                   </Card>
                   <Card className="border-border bg-background">
                     <CardContent className="p-5">
                        <p className="text-[10px] font-bold text-muted-foreground uppercase tracking-widest mb-2">Confidence Level</p>
                        <p className="text-sm text-foreground font-bold">High Precision AI Analysis</p>
                        <p className="text-xs text-muted-foreground mt-1">Legal reasoning validated against local statutes.</p>
                     </CardContent>
                   </Card>
                </div>
              </div>
            )}
          </div>
        </div>

        <div className="text-center space-y-4 pb-8">
          <p className="text-xs text-muted-foreground">Processing model: cyber-sentinel | Clauses: LK-§5</p>
          <Button onClick={() => setView('input')} className="w-full h-14 text-base font-semibold bg-blue-600 hover:bg-blue-700 text-white shadow-[0_0_20px_rgba(59,130,246,0.3)]">
            <ArrowLeft className="w-5 h-5 mr-2" /> Analyze Again
          </Button>
          <div className="mt-4 no-pdf">
            <Button onClick={handleExportPDF} variant="outline" className="w-full h-14 text-base font-semibold border-primary text-primary hover:bg-primary/10">
              <Download className="w-5 h-5 mr-2" /> Download Full Legal Report (PDF)
            </Button>
          </div>
        </div>
      </div>

      <div style={{ position: 'absolute', left: '-9999px', top: '-9999px' }}>
        <PrintableReport 
          ref={printableReportRef} 
          reportData={{ 
            risk: JSON.parse(localStorage.getItem('risk_assessment_data') || '{}') 
          }} 
        />
      </div>
    </DashboardLayout>
  );
}
