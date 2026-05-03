"use client";

import { useState, useEffect } from 'react';
import { DashboardLayout } from '@/shared/components/layout/DashboardLayout';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { 
  ShieldAlert, AlertTriangle, ShieldCheck, Database, Key, Search, Loader2, 
  FileUp, Settings, BarChart3, Clock, CheckCircle2, AlertCircle, Download,
  ExternalLink, Info, Shield, Users, Layers, Activity, FileText, Globe, ArrowLeft
} from 'lucide-react';
import { Badge } from '@/components/ui/badge';
import { Input } from '@/components/ui/input';
import { Button } from '@/components/ui/button';
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { Progress } from "@/components/ui/progress";
import { 
  Table, TableBody, TableCell, TableHead, TableHeader, TableRow 
} from "@/components/ui/table";
import { breachApi, BreachResult, BreachStats, CrawlerStatus } from '@/modules/breach-detection/services/breachApi';
import { UsageLimitModal } from '@/shared/components/modals/UsageLimitModal';
import { useAuthStore } from '@/shared/store/authStore';
import { apiClient } from '@/shared/services/api';
import { exportToPDF } from '@/shared/utils/ReportGenerator';

export default function BreachDetectionPage() {
  const [identifier, setIdentifier] = useState('');
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<BreachResult | null>(null);
  const [stats, setStats] = useState<BreachStats | null>(null);
  const [crawlerStatus, setCrawlerStatus] = useState<CrawlerStatus | null>(null);
  const [activeTab, setActiveTab] = useState('overview');
  
  // Bulk Upload State
  const [bulkFile, setBulkFile] = useState<File | null>(null);
  const [bulkLoading, setBulkLoading] = useState(false);
  const [bulkResult, setBulkResult] = useState<any>(null);
  
  // Usage Limit State
  const { user, setUser } = useAuthStore();
  const [showLimitModal, setShowLimitModal] = useState(false);

  useEffect(() => {
    fetchStats();
    const interval = setInterval(fetchCrawlerStatus, 5000);
    return () => clearInterval(interval);
  }, []);

  const fetchStats = async () => {
    try {
      const data = await breachApi.getStats();
      setStats(data);
    } catch (error) {
      console.error('Error fetching stats:', error);
    }
  };

  const fetchCrawlerStatus = async () => {
    try {
      const data = await breachApi.getCrawlerStatus();
      setCrawlerStatus(data);
    } catch (error) {
      console.error('Error fetching crawler status:', error);
    }
  };

  const handleSearch = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!identifier.trim()) return;

    // 1. Check Usage Limit
    try {
      const usageCheck = await apiClient.post('/api/auth/usage/check-and-increment', { feature: 'breach-detection' });
      if (!usageCheck.allowed) {
        setShowLimitModal(true);
        return;
      }
      if (usageCheck.user) {
        setUser(usageCheck.user);
      }
    } catch (error: any) {
      if (error.response?.status === 403) {
        setShowLimitModal(true);
        return;
      }
      console.error('Usage check failed:', error);
    }

    setLoading(true);
    try {
      const isEmail = identifier.includes('@');
      const isPhone = /^\+?[\d\s-]{8,}$/.test(identifier);
      
      const response = await breachApi.search({
        email: isEmail ? identifier : undefined,
        username: !isEmail && !isPhone ? identifier : undefined,
        phone: isPhone ? identifier : undefined,
      });
      setResult(response);
      setActiveTab('search'); 

      localStorage.setItem('breach_detected_data', JSON.stringify({
        summary: response.summary,
        timeline: response.timeline,
        recommendations: response.recommendations,
        data_classes: response.exposed_data_types || [],
        targetIdentifier: identifier,
        timestamp: Date.now()
      }));
    } catch (error) {
      console.error('Breach search error:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleBulkUpload = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!bulkFile) return;

    setBulkLoading(true);
    try {
      const response = await breachApi.bulkUpload(bulkFile);
      setBulkResult(response);
      fetchStats();
    } catch (error) {
      console.error('Bulk upload error:', error);
    } finally {
      setBulkLoading(false);
    }
  };

  const handleRunCrawler = async () => {
    try {
      await breachApi.runCrawler();
      fetchCrawlerStatus();
    } catch (error) {
      console.error('Error running crawler:', error);
    }
  };

  const handleDownload = () => {
    if (!bulkResult?.output_file) return;
    const url = `${process.env.NEXT_PUBLIC_API_URL || ''}/api/risk/api/download-results?path=${encodeURIComponent(bulkResult.output_file)}`;
    window.open(url, '_blank');
  };

  const handleExportPDF = () => {
    exportToPDF('breach-report-content', 'Breach_Detection_Report');
  };

  const formatNumber = (num: number | undefined | null) => {
    if (num === undefined || num === null) return '0';
    if (num >= 1000000) return (num / 1000000).toFixed(1) + 'M';
    if (num >= 1000) return (num / 1000).toFixed(1) + 'K';
    return num.toString();
  };

  return (
    <DashboardLayout>
      <div className="min-h-screen bg-background text-foreground font-sans relative overflow-x-hidden selection:bg-primary/20 pb-20">
        <div className="relative z-10">
          
          {/* Main Hero / Tabs Section */}
          {(!result || activeTab !== 'search') && (
            <div className="-mx-3 md:-mx-6 -mt-3 md:-mt-6 bg-background border-b border-border pb-24 pt-12 md:pt-16 px-3 md:px-6 text-center">
              <h1 className="text-3xl md:text-4xl font-black mb-4 flex items-center justify-center gap-4 text-foreground uppercase tracking-tight">
                Breach <span className="text-primary">Detection</span>
              </h1>
              <p className="text-[12px] text-muted-foreground mb-8 font-bold max-w-2xl mx-auto uppercase tracking-widest">
                Advanced Dark Web Monitoring & Compromise Assessment
              </p>

              <div className="max-w-4xl mx-auto">
                <Tabs value={activeTab} onValueChange={setActiveTab} className="w-full">
                  <TabsList className="grid w-full max-w-2xl mx-auto grid-cols-4 mb-8 bg-muted/20 p-1 rounded-xl border border-border">
                    <TabsTrigger value="overview" className="rounded-lg font-black text-[12px] uppercase tracking-widest data-[state=active]:bg-card data-[state=active]:text-primary shadow-sm transition-all py-3">Overview</TabsTrigger>
                    <TabsTrigger value="search" className="rounded-lg font-black text-[12px] uppercase tracking-widest data-[state=active]:bg-card data-[state=active]:text-primary shadow-sm transition-all py-3">Personal</TabsTrigger>
                    <TabsTrigger value="bulk" className="rounded-lg font-black text-[12px] uppercase tracking-widest data-[state=active]:bg-card data-[state=active]:text-primary shadow-sm transition-all py-3">Bulk Trace</TabsTrigger>
                    <TabsTrigger value="admin" className="rounded-lg font-black text-[12px] uppercase tracking-widest data-[state=active]:bg-card data-[state=active]:text-primary shadow-sm transition-all py-3">Control</TabsTrigger>
                  </TabsList>

                  <TabsContent value="search" className="mt-0">
                    <form onSubmit={handleSearch} className="max-w-xl mx-auto flex gap-4">
                      <Input 
                        placeholder="Enter email, username or phone..." 
                        value={identifier}
                        onChange={(e) => setIdentifier(e.target.value)}
                        className="h-16 px-8 bg-background border-2 border-border rounded-2xl text-lg font-bold placeholder:text-muted-foreground/30 focus:border-primary focus:bg-card transition-all shadow-inner"
                      />
                      <Button type="submit" disabled={loading} className="h-16 px-10 bg-primary hover:opacity-90 text-primary-foreground rounded-2xl font-black uppercase tracking-[0.2em] shadow-xl shadow-primary/20">
                        {loading ? <Loader2 className="h-5 w-5 animate-spin" /> : "Execute"}
                      </Button>
                    </form>
                  </TabsContent>

                  <TabsContent value="overview" className="mt-0">
                    <div className="grid grid-cols-2 md:grid-cols-4 gap-6 max-w-4xl mx-auto">
                      {[
                        { label: 'Total Breaches', val: stats?.total_breaches || 0, color: 'text-primary' },
                        { label: 'Pwned Accounts', val: formatNumber(stats?.total_breached_accounts || 0), color: 'text-foreground' },
                        { label: 'Data Classes', val: stats?.unique_data_classes || 0, color: 'text-foreground' },
                        { label: 'Search Engine', val: 'READY', color: 'text-emerald-500' }
                      ].map((stat, i) => (
                        <div key={i} className="bg-card border border-border rounded-[1.5rem] p-8 text-center shadow-sm">
                          <div className={`text-2xl font-black mb-1 tracking-tighter ${stat.color}`}>{stat.val}</div>
                          <div className="text-[12px] font-black text-muted-foreground uppercase tracking-[0.2em]">{stat.label}</div>
                        </div>
                      ))}
                    </div>
                  </TabsContent>
                </Tabs>
              </div>
            </div>
          )}

          <div className="max-w-4xl mx-auto pt-12 px-4">
            {activeTab === 'search' && result && (
              <div id="breach-report-content" className="space-y-12 animate-in fade-in duration-500">
                {/* Header */}
                <div className="flex items-center justify-between py-6 border-b border-border">
                  <div className="flex items-center gap-4">
                    <ShieldAlert className="w-8 h-8 text-primary" />
                    <div>
                      <h2 className="text-xl font-black tracking-tight text-foreground uppercase">Analysis Results</h2>
                      <p className="text-[12px] font-black text-muted-foreground uppercase tracking-widest">Target Identity: {identifier}</p>
                    </div>
                  </div>
                  <Badge className="bg-red-500/10 text-red-500 border-none font-black text-[12px] px-3 py-1.5 uppercase tracking-widest animate-pulse">
                    Identity Compromised
                  </Badge>
                </div>

                {/* Risk Banner */}
                <div className="bg-card border border-border rounded-[2.5rem] p-16 text-center relative overflow-hidden shadow-2xl shadow-primary/5">
                  <div className="absolute inset-0 bg-gradient-to-b from-primary/5 to-transparent pointer-events-none"></div>
                  <div className="text-[12px] font-black tracking-[0.3em] uppercase text-muted-foreground mb-8 relative z-10">Risk Factor Assessment</div>
                  <div className="text-8xl font-black leading-none mb-6 relative z-10 tracking-tighter" style={{ color: result.summary.risk_level === 'CRITICAL' ? '#ef4444' : result.summary.risk_level === 'HIGH' ? '#f97316' : '#eab308' }}>
                    {result.summary.overall_risk_score}
                  </div>
                  <div className="text-2xl font-black tracking-[0.2em] uppercase mb-10 relative z-10" style={{ color: result.summary.risk_level === 'CRITICAL' ? '#ef4444' : result.summary.risk_level === 'HIGH' ? '#f97316' : '#eab308' }}>
                    {result.summary.risk_level}
                  </div>
                  <p className="text-base text-muted-foreground leading-relaxed max-w-xl mx-auto relative z-10 font-bold">
                    Target identity "{identifier}" found in {result.summary.total_breaches} distinct security incidents across {result.summary.unique_data_types} data classes.
                  </p>
                </div>

                {/* Breach Timeline (Linear) */}
                <div className="space-y-8">
                  <div className="flex items-center gap-4">
                    <Clock className="w-5 h-5 text-foreground" />
                    <h3 className="text-xl font-black text-foreground uppercase tracking-tight">Incident Timeline</h3>
                  </div>
                  
                  <div className="space-y-6">
                    {result.timeline.map((breach, idx) => (
                      <div key={idx} className="bg-card border border-border border-l-8 rounded-2xl p-8 shadow-xl shadow-primary/5 transition-all hover:shadow-primary/10 group" style={{ borderLeftColor: breach.risk_score >= 80 ? '#ef4444' : breach.risk_score >= 50 ? '#f97316' : '#eab308' }}>
                        <div className="flex flex-col md:flex-row md:items-start justify-between gap-6 mb-6">
                          <div className="flex-1">
                            <div className="text-xl font-black text-foreground mb-2 tracking-tight group-hover:text-primary transition-colors">
                              {breach.name}
                            </div>
                            <div className="text-[12px] font-black text-muted-foreground uppercase tracking-widest">Breach Event • {breach.date}</div>
                          </div>
                          <Badge className="bg-muted/30 text-muted-foreground border-none font-black tracking-widest px-3 py-1 text-[12px] uppercase h-fit">
                            Severity: {breach.risk_score}/100
                          </Badge>
                        </div>
                        
                        <div className="text-sm text-muted-foreground leading-relaxed mb-8 font-medium">
                          {breach.description}
                        </div>
                        
                        <div className="flex flex-wrap gap-2">
                          {breach.data_classes.map((cls, cIdx) => (
                            <Badge key={cIdx} className="bg-primary/10 text-primary border-none text-[12px] font-black px-2.5 py-1 uppercase rounded-lg">
                              {cls}
                            </Badge>
                          ))}
                        </div>
                      </div>
                    ))}
                  </div>
                </div>

                {/* GitHub Style Sidebars */}
                <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
                    {/* Sri Lanka Context Card */}
                    <div className="bg-primary rounded-[2rem] shadow-2xl shadow-primary/20 text-primary-foreground overflow-hidden relative group">
                      <div className="absolute top-0 right-0 w-64 h-64 bg-background/20 rounded-full -mr-32 -mt-32 blur-3xl opacity-50 group-hover:opacity-100 transition-opacity duration-1000" />
                      <div className="p-8 relative z-10">
                        <div className="flex items-center gap-4 mb-6">
                          <div className="w-10 h-10 bg-white/10 rounded-xl flex items-center justify-center backdrop-blur-md border border-white/20">
                            <Globe className="w-5 h-5 text-primary-foreground" />
                          </div>
                          <h2 className="text-xl font-black tracking-tight uppercase">Sri Lanka Context</h2>
                        </div>

                        <div className="space-y-6">
                          <p className="text-primary-foreground/80 font-bold text-xs leading-relaxed">
                            Compromised identifiers in Sri Lanka are often weaponized for Mobitel/Dialog lottery scams and e-government harvesting.
                          </p>

                          <div className="bg-white/10 rounded-xl p-5 backdrop-blur-md border border-white/10">
                            <p className="font-black text-[12px] uppercase tracking-widest text-primary-foreground mb-4">Emergency Protocols</p>
                            <div className="space-y-3">
                              <div className="flex items-center justify-between">
                                <span className="text-xs font-medium">Sri Lanka CERT</span>
                                <span className="font-black bg-white/20 px-3 py-1 rounded-lg text-xs">cert.gov.lk</span>
                              </div>
                              <div className="flex items-center justify-between">
                                <span className="text-xs font-medium">TechCert Hotline</span>
                                <span className="font-black bg-white/20 px-3 py-1 rounded-lg text-xs">0112691618</span>
                              </div>
                            </div>
                          </div>
                        </div>
                      </div>
                    </div>

                    {/* Recovery Plan Card */}
                    <div className="bg-card rounded-[2rem] shadow-2xl shadow-primary/5 border border-border overflow-hidden">
                      <div className="p-8">
                        <div className="flex items-center gap-4 mb-2">
                          <div className="w-10 h-10 bg-muted/20 rounded-xl flex items-center justify-center text-primary border border-border">
                            <CheckCircle2 className="w-5 h-5" />
                          </div>
                          <div>
                            <h2 className="text-xl font-black tracking-tight text-foreground uppercase">Recovery Plan</h2>
                            <p className="text-[12px] font-black text-muted-foreground uppercase tracking-widest">Security Checklist</p>
                          </div>
                        </div>
                        
                        <div className="space-y-3 mt-8">
                          {result.recommendations?.map((rec, idx) => (
                            <label key={idx} className="flex items-start gap-4 p-4 hover:bg-muted/10 rounded-xl border border-transparent hover:border-border cursor-pointer group transition-all">
                              <input type="checkbox" className="mt-1 w-4 h-4 accent-primary rounded border-border" />
                              <span className="text-xs text-muted-foreground font-bold leading-tight group-hover:translate-x-1 transition-transform">
                                {rec}
                              </span>
                            </label>
                          ))}
                        </div>
                      </div>
                    </div>
                </div>

                <div className="flex justify-center gap-4 no-pdf pb-10">
                  <Button 
                    onClick={() => setResult(null)}
                    className="px-10 py-6 bg-card border border-border text-muted-foreground hover:text-foreground hover:bg-muted/20 rounded-xl font-black text-[12px] tracking-widest uppercase transition-all flex items-center justify-center gap-3 shadow-xl shadow-primary/5"
                  >
                    <ArrowLeft className="w-4 h-4" /> Back to Search
                  </Button>
                  <Button onClick={handleExportPDF} className="px-10 py-6 bg-primary text-primary-foreground hover:opacity-90 rounded-xl font-black text-[12px] tracking-widest uppercase transition-all flex items-center justify-center gap-3 shadow-xl shadow-primary/10">
                    <Download className="h-4 w-4" /> Download Report
                  </Button>
                </div>
              </div>
            )}

            {activeTab === 'overview' && stats && (
              <div className="grid grid-cols-1 gap-12 animate-in fade-in duration-500">
                <div className="bg-white border-2 border-slate-100 rounded-[3rem] p-12 shadow-2xl shadow-slate-100">
                  <div className="flex items-center gap-4 mb-10">
                    <AlertTriangle className="w-8 h-8 text-red-600" />
                    <div>
                      <h3 className="text-2xl font-black text-slate-900 uppercase tracking-tight">Critical Incidents</h3>
                      <p className="text-[12px] font-black text-slate-400 uppercase tracking-widest">Most severe breaches in active database</p>
                    </div>
                  </div>
                  <div className="overflow-hidden rounded-[2rem] border-2 border-slate-50">
                    <Table>
                      <TableHeader className="bg-slate-50">
                        <TableRow>
                          <TableHead className="font-black uppercase text-[12px] tracking-widest px-8 py-6">Incident Name</TableHead>
                          <TableHead className="font-black uppercase text-[12px] tracking-widest">Impact</TableHead>
                          <TableHead className="font-black uppercase text-[12px] tracking-widest text-center">Risk Score</TableHead>
                        </TableRow>
                      </TableHeader>
                      <TableBody>
                        {stats.top_breaches.map((breach, idx) => (
                          <TableRow key={idx} className="hover:bg-slate-50/50 transition-colors">
                            <TableCell className="px-8 py-6">
                              <div className="font-black text-slate-900">{breach.name}</div>
                              <div className="text-[12px] font-bold text-slate-400 uppercase">{breach.breach_date}</div>
                            </TableCell>
                            <TableCell className="font-black text-blue-600">{formatNumber(breach.pwn_count)}</TableCell>
                            <TableCell className="text-center">
                              <Badge className="bg-slate-100 text-slate-600 border-none font-black text-[12px] px-3 py-1 uppercase">{breach.risk_score}/100</Badge>
                            </TableCell>
                          </TableRow>
                        ))}
                      </TableBody>
                    </Table>
                  </div>
                </div>

                <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
                  <Card className="bg-white border-2 border-slate-100 rounded-[2.5rem] p-10 shadow-xl shadow-slate-100">
                    <h4 className="text-xl font-black text-slate-900 uppercase tracking-tight mb-6">System Health</h4>
                    <div className="space-y-4">
                      {['Database Node', 'Search Engine', 'Crawler Service'].map((svc, i) => (
                        <div key={i} className="flex items-center justify-between p-4 bg-slate-50 rounded-2xl border border-slate-100">
                          <span className="text-sm font-bold text-slate-600 uppercase tracking-tight">{svc}</span>
                          <Badge className="bg-green-50 text-green-600 border-none font-black text-[12px] px-3 py-1 uppercase">Online</Badge>
                        </div>
                      ))}
                    </div>
                  </Card>
                  <Card className="bg-white border-2 border-slate-100 rounded-[2.5rem] p-10 shadow-xl shadow-slate-100 flex flex-col items-center justify-center text-center">
                    <Activity className="w-12 h-12 text-blue-600 mb-4" />
                    <div className="text-5xl font-black text-slate-900 mb-2 tracking-tighter">{stats.total_searches}</div>
                    <div className="text-[12px] font-black text-slate-400 uppercase tracking-widest">Global Scans Performed</div>
                  </Card>
                </div>
              </div>
            )}

            {activeTab === 'bulk' && (
              <div className="animate-in fade-in duration-500">
                {!bulkResult ? (
                  <Card className="bg-white border-2 border-slate-100 rounded-[3rem] p-20 text-center shadow-2xl shadow-slate-100">
                    <FileUp className="w-16 h-16 text-blue-600 mx-auto mb-8" />
                    <h3 className="text-3xl font-black text-slate-900 uppercase tracking-tight mb-4">Bulk Identity Trace</h3>
                    <p className="text-slate-500 font-bold mb-10 max-w-sm mx-auto uppercase tracking-widest text-[12px]">Upload a CSV list of identifiers to perform a mass compromise check.</p>
                    <form onSubmit={handleBulkUpload} className="space-y-6">
                      <Input 
                        type="file" 
                        onChange={(e) => setBulkFile(e.target.files?.[0] || null)}
                        className="max-w-xs mx-auto border-2 border-slate-100 rounded-xl h-14 p-3 bg-slate-50 font-bold text-xs" 
                      />
                      <Button type="submit" disabled={bulkLoading || !bulkFile} className="h-16 px-12 bg-blue-600 hover:bg-blue-700 text-white rounded-2xl font-black uppercase tracking-widest shadow-xl shadow-blue-100">
                        {bulkLoading ? <Loader2 className="w-6 h-6 animate-spin" /> : "Start Bulk Trace"}
                      </Button>
                    </form>
                  </Card>
                ) : (
                  <div className="space-y-8 animate-in zoom-in-95 duration-500">
                    <div className="bg-green-600 rounded-[3rem] p-16 text-center text-white shadow-2xl shadow-green-200 relative overflow-hidden">
                      <div className="absolute top-0 right-0 w-64 h-64 bg-green-500 rounded-full -mr-32 -mt-32 blur-3xl opacity-50" />
                      <CheckCircle2 className="w-16 h-16 text-white mx-auto mb-6" />
                      <h3 className="text-4xl font-black uppercase tracking-tight mb-4">Bulk Trace Complete</h3>
                      <div className="grid grid-cols-4 gap-6 mt-12">
                        {[
                          { label: 'Processed', val: bulkResult.total_processed },
                          { label: 'Affected', val: bulkResult.affected_count, color: 'text-red-200' },
                          { label: 'Safe', val: bulkResult.safe_count },
                          { label: 'Avg Risk', val: bulkResult.avg_risk_score }
                        ].map((stat, i) => (
                          <div key={i}>
                            <div className={`text-4xl font-black ${stat.color || 'text-white'}`}>{stat.val}</div>
                            <div className="text-[12px] font-black uppercase tracking-widest opacity-60">{stat.label}</div>
                          </div>
                        ))}
                      </div>
                      <Button 
                        onClick={handleDownload}
                        className="mt-12 h-16 px-12 bg-white text-green-600 hover:bg-green-50 rounded-2xl font-black uppercase tracking-widest shadow-xl"
                      >
                        <Download className="w-5 h-5 mr-3" /> Download Master Report
                      </Button>
                    </div>
                  </div>
                )}
              </div>
            )}

            {activeTab === 'admin' && stats && (
              <div className="grid grid-cols-1 md:grid-cols-2 gap-8 animate-in fade-in duration-500">
                <Card className="bg-white border-2 border-slate-100 rounded-[3rem] p-10 shadow-xl shadow-slate-100">
                  <div className="flex items-center gap-4 mb-8">
                    <Settings className="w-6 h-6 text-slate-900" />
                    <h3 className="text-xl font-black text-slate-900 uppercase tracking-tight">Engine Control</h3>
                  </div>
                  <div className="space-y-6">
                    <div className="p-6 bg-slate-50 rounded-2xl border border-slate-100">
                      <p className="font-black text-slate-900 uppercase text-xs mb-1">Breach Crawler</p>
                      <p className="text-[12px] text-slate-400 font-bold uppercase mb-6">Updates local database from HIBP/GitHub/Pastebin</p>
                      <Button 
                        onClick={handleRunCrawler} 
                        disabled={crawlerStatus?.running}
                        className="w-full h-14 bg-blue-600 hover:bg-blue-700 text-white rounded-xl font-black uppercase tracking-widest text-[12px]"
                      >
                        {crawlerStatus?.running ? <Loader2 className="h-4 w-4 animate-spin mr-2" /> : <Search className="h-4 w-4 mr-2" />}
                        {crawlerStatus?.running ? "In Progress..." : "Trigger Crawler Node"}
                      </Button>
                    </div>
                    {crawlerStatus?.running && (
                      <div className="space-y-2 px-2">
                        <div className="flex justify-between text-[12px] font-black uppercase text-slate-400">
                          <span>{crawlerStatus.status_message}</span>
                          <span>{crawlerStatus.progress}%</span>
                        </div>
                        <Progress value={crawlerStatus.progress} className="h-2 bg-slate-100" />
                      </div>
                    )}
                  </div>
                </Card>
                <Card className="bg-white border-2 border-slate-100 rounded-[3rem] p-10 shadow-xl shadow-slate-100">
                  <div className="flex items-center gap-4 mb-8">
                    <Database className="w-6 h-6 text-slate-900" />
                    <h3 className="text-xl font-black text-slate-900 uppercase tracking-tight">Risk Distribution</h3>
                  </div>
                  <div className="space-y-6">
                    {Object.entries(stats.risk_distribution).map(([level, count]) => (
                      <div key={level} className="space-y-2">
                        <div className="flex justify-between text-[12px] font-black uppercase tracking-widest">
                          <span className={level === 'CRITICAL' ? 'text-red-600' : 'text-slate-400'}>{level}</span>
                          <span className="text-slate-900">{count} Events</span>
                        </div>
                        <Progress 
                          value={(count / stats.total_breaches) * 100} 
                          className={`h-2 bg-slate-50 ${level === 'CRITICAL' ? '[&>div]:bg-red-500' : ''}`}
                        />
                      </div>
                    ))}
                  </div>
                </Card>
              </div>
            )}
          </div>
        </div>
      </div>

      <UsageLimitModal 
        isOpen={showLimitModal} 
        onClose={() => setShowLimitModal(false)} 
        featureName="Breach Detection" 
      />
    </DashboardLayout>
  );
}
