"use client";

import { useState, useEffect } from 'react';
import { DashboardLayout } from '@/shared/components/layout/DashboardLayout';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { 
  ShieldAlert, AlertTriangle, ShieldCheck, Database, Key, Search, Loader2, 
  FileUp, Settings, BarChart3, Clock, CheckCircle2, AlertCircle, Download,
  ExternalLink, Info, Shield, Users, Layers, Activity, FileText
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
      // Update local user state if successful
      if (usageCheck.user) {
        setUser(usageCheck.user);
      }
    } catch (error: any) {
      if (error.response?.status === 403) {
        setShowLimitModal(true);
        return;
      }
      console.error('Usage check failed:', error);
      // If server error, maybe allow it for better UX or block? 
      // For now, let's just log it and proceed if it's not a 403.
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
      setActiveTab('search'); // Switch to search tab to show results if on overview

      // Save findings for the Privacy Advisor and Report (Auto-fill)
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

  const getRiskColor = (level: string) => {
    switch (level?.toUpperCase()) {
      case 'CRITICAL': return 'text-destructive border-destructive/50 bg-destructive/10';
      case 'HIGH': return 'text-orange-500 border-orange-500/50 bg-orange-500/10';
      case 'MEDIUM': return 'text-yellow-500 border-yellow-500/50 bg-yellow-500/10';
      default: return 'text-green-500 border-green-500/50 bg-green-500/10';
    }
  };

  const formatNumber = (num: number | undefined | null) => {
    if (num === undefined || num === null) return '0';
    if (num >= 1000000) return (num / 1000000).toFixed(1) + 'M';
    if (num >= 1000) return (num / 1000).toFixed(1) + 'K';
    return num.toString();
  };

  return (
    <DashboardLayout>
      <div className="relative">
        {/* Cyber Background Accents */}
        <div className="absolute inset-0 pointer-events-none overflow-hidden -z-10">
          <div className="absolute top-0 left-1/4 w-96 h-96 bg-primary/5 rounded-full blur-3xl animate-pulse" />
          <div className="absolute bottom-0 right-1/4 w-96 h-96 bg-destructive/5 rounded-full blur-3xl animate-pulse" />
        </div>

        <div className="-mx-3 md:-mx-6 -mt-3 md:-mt-6 bg-card/50 backdrop-blur-sm border-b border-border pb-24 pt-12 md:pt-16 px-3 md:px-6 text-center text-foreground">
          <h1 className="text-4xl md:text-5xl font-bold mb-4 flex items-center justify-center gap-4 text-primary">
            <Shield className="h-10 w-10 md:h-12 md:w-12 drop-shadow-[0_0_15px_rgba(0,255,255,0.5)]" />
            Data Breach Detection
          </h1>
          <p className="text-lg md:text-xl text-muted-foreground mb-8 font-light max-w-2xl mx-auto">
            Advanced dark web monitoring and compromise assessment engine.
          </p>

          <div className="max-w-4xl mx-auto">
            <Tabs value={activeTab} onValueChange={setActiveTab} className="w-full">
              <TabsList className="grid w-full max-w-2xl mx-auto grid-cols-4 mb-8">
                <TabsTrigger value="overview">
                  <BarChart3 className="h-4 w-4 mr-2" />
                  Overview
                </TabsTrigger>
                <TabsTrigger value="search">
                  <Search className="h-4 w-4 mr-2" />
                  Personal
                </TabsTrigger>
                <TabsTrigger value="bulk">
                  <FileUp className="h-4 w-4 mr-2" />
                  Bulk
                </TabsTrigger>
                <TabsTrigger value="admin">
                  <Settings className="h-4 w-4 mr-2" />
                  Admin
                </TabsTrigger>
              </TabsList>

              <TabsContent value="search" className="mt-0">
                <form onSubmit={handleSearch} className="max-w-xl mx-auto flex gap-2">
                  <Input 
                    placeholder="Enter email, username or phone..." 
                    value={identifier}
                    onChange={(e) => setIdentifier(e.target.value)}
                    className="bg-background/80 border-border"
                  />
                  <Button type="submit" disabled={loading} className="bg-primary text-primary-foreground hover:bg-primary/90">
                    {loading ? <Loader2 className="h-4 w-4 animate-spin" /> : <Search className="h-4 w-4" />}
                    <span className="ml-2">Scan</span>
                  </Button>
                </form>
              </TabsContent>

              <TabsContent value="overview" className="mt-0">
                <div className="grid grid-cols-2 md:grid-cols-4 gap-4 max-w-4xl mx-auto">
                  <Card className="bg-background/40 border-primary/20">
                    <CardHeader className="p-3 pb-0">
                      <CardTitle className="text-[10px] text-muted-foreground uppercase flex items-center justify-center gap-1">
                        <Database className="h-3 w-3" /> Total Breaches
                      </CardTitle>
                    </CardHeader>
                    <CardContent className="p-3 pt-1">
                      <div className="text-2xl font-bold text-primary">{stats?.total_breaches || 0}</div>
                    </CardContent>
                  </Card>
                  <Card className="bg-background/40 border-primary/20">
                    <CardHeader className="p-3 pb-0">
                      <CardTitle className="text-[10px] text-muted-foreground uppercase flex items-center justify-center gap-1">
                        <Users className="h-3 w-3" /> Breached Accounts
                      </CardTitle>
                    </CardHeader>
                    <CardContent className="p-3 pt-1">
                      <div className="text-2xl font-bold text-purple-500">{formatNumber(stats?.total_breached_accounts || 0)}</div>
                    </CardContent>
                  </Card>
                  <Card className="bg-background/40 border-primary/20">
                    <CardHeader className="p-3 pb-0">
                      <CardTitle className="text-[10px] text-muted-foreground uppercase flex items-center justify-center gap-1">
                        <Layers className="h-3 w-3" /> Data Classes
                      </CardTitle>
                    </CardHeader>
                    <CardContent className="p-3 pt-1">
                      <div className="text-2xl font-bold text-blue-500">{stats?.unique_data_classes || 0}</div>
                    </CardContent>
                  </Card>
                  <Card className="bg-background/40 border-primary/20">
                    <CardHeader className="p-3 pb-0">
                      <CardTitle className="text-[10px] text-muted-foreground uppercase flex items-center justify-center gap-1">
                        <Activity className="h-3 w-3" /> Avg Risk Score
                      </CardTitle>
                    </CardHeader>
                    <CardContent className="p-3 pt-1">
                      <div className="text-2xl font-bold text-orange-500">{stats?.average_risk || 0}</div>
                    </CardContent>
                  </Card>
                </div>
              </TabsContent>
            </Tabs>
          </div>
        </div>

        <div className="max-w-6xl mx-auto -mt-12 relative z-10 space-y-6 pb-20 px-3 md:px-0">
          
          {activeTab === 'overview' && stats && (
            <div className="grid grid-cols-1 gap-6">
              <Card className="bg-background border-border shadow-2xl">
                <CardHeader>
                  <div className="flex items-center justify-between">
                    <div>
                      <CardTitle className="text-xl flex items-center gap-2">
                        <AlertTriangle className="h-5 w-5 text-destructive" />
                        Most Severe Breaches
                      </CardTitle>
                      <CardDescription>Top high-risk incidents currently in the database</CardDescription>
                    </div>
                  </div>
                </CardHeader>
                <CardContent>
                  <div className="rounded-md border border-border">
                    <Table>
                      <TableHeader className="bg-muted/30">
                        <TableRow>
                          <TableHead className="w-[200px]">Breach Name</TableHead>
                          <TableHead>Date</TableHead>
                          <TableHead>Impact</TableHead>
                          <TableHead>Risk</TableHead>
                          <TableHead className="hidden md:table-cell">Exposed Data</TableHead>
                        </TableRow>
                      </TableHeader>
                      <TableBody>
                        {stats.top_breaches.map((breach, idx) => (
                          <TableRow key={idx}>
                            <TableCell className="font-bold">{breach.name}</TableCell>
                            <TableCell className="whitespace-nowrap font-mono text-xs">{breach.breach_date}</TableCell>
                            <TableCell className="font-medium text-purple-400">{formatNumber(breach.pwn_count)}</TableCell>
                            <TableCell>
                              <Badge variant="outline" className={breach.risk_score >= 80 ? "text-destructive border-destructive" : "text-orange-500 border-orange-500"}>
                                {breach.risk_score}/100
                              </Badge>
                            </TableCell>
                            <TableCell className="hidden md:table-cell text-xs text-muted-foreground">
                              {breach.data_classes.slice(0, 3).join(', ')}{breach.data_classes.length > 3 && '...'}
                            </TableCell>
                          </TableRow>
                        ))}
                      </TableBody>
                    </Table>
                  </div>
                </CardContent>
              </Card>

              <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                <Card className="bg-background">
                  <CardHeader>
                    <CardTitle className="text-lg flex items-center gap-2">
                      <ShieldCheck className="h-5 w-5 text-green-500" />
                      System Health
                    </CardTitle>
                  </CardHeader>
                  <CardContent className="space-y-4">
                    <div className="flex items-center justify-between p-3 rounded-lg bg-green-500/5 border border-green-500/10">
                      <div className="flex items-center gap-3">
                        <div className="w-2 h-2 rounded-full bg-green-500 animate-pulse" />
                        <span className="text-sm font-medium">Database Node</span>
                      </div>
                      <Badge variant="outline" className="text-green-500 border-green-500/30">ONLINE</Badge>
                    </div>
                    <div className="flex items-center justify-between p-3 rounded-lg bg-green-500/5 border border-green-500/10">
                      <div className="flex items-center gap-3">
                        <div className="w-2 h-2 rounded-full bg-green-500 animate-pulse" />
                        <span className="text-sm font-medium">Search Engine</span>
                      </div>
                      <Badge variant="outline" className="text-green-500 border-green-500/30">READY</Badge>
                    </div>
                    <div className="flex items-center justify-between p-3 rounded-lg bg-green-500/5 border border-green-500/10">
                      <div className="flex items-center gap-3">
                        <div className="w-2 h-2 rounded-full bg-green-500 animate-pulse" />
                        <span className="text-sm font-medium">Crawler Service</span>
                      </div>
                      <Badge variant="outline" className="text-green-500 border-green-500/30">ACTIVE</Badge>
                    </div>
                  </CardContent>
                </Card>

                <Card className="bg-background">
                  <CardHeader>
                    <CardTitle className="text-lg flex items-center gap-2">
                      <Activity className="h-5 w-5 text-primary" />
                      Usage Activity
                    </CardTitle>
                  </CardHeader>
                  <CardContent className="flex flex-col items-center justify-center py-8">
                    <div className="text-4xl font-bold text-primary mb-2">{stats.total_searches}</div>
                    <p className="text-sm text-muted-foreground uppercase tracking-widest">Total Scans Performed</p>
                    <div className="mt-6 flex gap-2">
                      <div className="h-1 w-8 bg-primary rounded-full" />
                      <div className="h-1 w-8 bg-primary/40 rounded-full" />
                      <div className="h-1 w-8 bg-primary/20 rounded-full" />
                    </div>
                  </CardContent>
                </Card>
              </div>
            </div>
          )}

          {activeTab === 'search' && result && (
            <div id="breach-report-content">
              {/* Risk Summary Cards */}
              <div className="grid grid-cols-1 md:grid-cols-4 gap-4 mb-6">
                <Card className="bg-background border-destructive/20 shadow-lg">
                  <CardHeader className="p-4 pb-0">
                    <CardTitle className="text-xs text-muted-foreground uppercase font-medium">Breaches Found</CardTitle>
                  </CardHeader>
                  <CardContent className="p-4 pt-2">
                    <div className="text-3xl font-bold text-destructive">{result.summary.total_breaches}</div>
                  </CardContent>
                </Card>
                <Card className="bg-background border-destructive/20 shadow-lg">
                  <CardHeader className="p-4 pb-0">
                    <CardTitle className="text-xs text-muted-foreground uppercase font-medium">Exposed Data Types</CardTitle>
                  </CardHeader>
                  <CardContent className="p-4 pt-2">
                    <div className="text-3xl font-bold text-purple-500">{result.summary.unique_data_types}</div>
                  </CardContent>
                </Card>
                <Card className="bg-background border-destructive/20 shadow-lg">
                  <CardHeader className="p-4 pb-0">
                    <CardTitle className="text-xs text-muted-foreground uppercase font-medium">Risk Score</CardTitle>
                  </CardHeader>
                  <CardContent className="p-4 pt-2">
                    <div className="text-3xl font-bold text-orange-500">{result.summary.overall_risk_score}</div>
                  </CardContent>
                </Card>
                <Card className="bg-background border-destructive/20 shadow-lg">
                  <CardHeader className="p-4 pb-0">
                    <CardTitle className="text-xs text-muted-foreground uppercase font-medium">Risk Level</CardTitle>
                  </CardHeader>
                  <CardContent className="p-4 pt-2">
                    <Badge className={`text-sm py-1 px-3 ${getRiskColor(result.summary.risk_level)}`}>
                      {result.summary.risk_level}
                    </Badge>
                  </CardContent>
                </Card>
              </div>

              {/* Breach Timeline Table */}
              <Card className="bg-background border-border shadow-xl">
                <CardHeader>
                  <div className="flex items-center justify-between">
                    <div>
                      <CardTitle className="text-xl flex items-center gap-2">
                        <Clock className="h-5 w-5 text-destructive" />
                        Breach Timeline
                      </CardTitle>
                      <CardDescription>Chronological list of security incidents involving your data</CardDescription>
                    </div>
                    <Badge variant="outline" className="border-destructive/30">
                      {result.timeline.length} Incidents
                    </Badge>
                  </div>
                </CardHeader>
                <CardContent>
                  <div className="rounded-md border border-border">
                    <Table>
                      <TableHeader className="bg-muted/50">
                        <TableRow>
                          <TableHead className="w-[200px]">Breach Name</TableHead>
                          <TableHead>Date</TableHead>
                          <TableHead>Risk</TableHead>
                          <TableHead className="max-w-[200px]">Exposed Data</TableHead>
                          <TableHead className="hidden md:table-cell">Description</TableHead>
                        </TableRow>
                      </TableHeader>
                      <TableBody>
                        {result.timeline.map((breach, idx) => (
                          <TableRow key={idx}>
                            <TableCell className="font-bold">{breach.name}</TableCell>
                            <TableCell className="whitespace-nowrap font-mono text-xs">{breach.date}</TableCell>
                            <TableCell>
                              <Badge variant="outline" className={breach.risk_score >= 80 ? "text-destructive border-destructive" : breach.risk_score >= 50 ? "text-orange-500 border-orange-500" : "text-yellow-500 border-yellow-500"}>
                                {breach.risk_score}/100
                              </Badge>
                            </TableCell>
                            <TableCell>
                              <div className="flex flex-wrap gap-1">
                                {breach.data_classes.slice(0, 3).map((cls, cIdx) => (
                                  <Badge key={cIdx} variant="secondary" className="text-[10px] py-0">{cls}</Badge>
                                ))}
                                {breach.data_classes.length > 3 && <span className="text-[10px] text-muted-foreground">+{breach.data_classes.length - 3} more</span>}
                              </div>
                            </TableCell>
                            <TableCell className="hidden md:table-cell text-xs text-muted-foreground line-clamp-2">
                              {breach.description}
                            </TableCell>
                          </TableRow>
                        ))}
                      </TableBody>
                    </Table>
                  </div>
                </CardContent>
              </Card>

              {/* Recommendations */}
              <Card className="border-green-500/30 bg-background shadow-xl">
                <CardHeader>
                  <CardTitle className="flex items-center gap-2 text-xl text-green-500">
                    <ShieldCheck className="h-6 w-6" />
                    Recommended Actions
                  </CardTitle>
                  <CardDescription>Personalized security steps to protect your accounts</CardDescription>
                </CardHeader>
                <CardContent>
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                    {result.recommendations?.map((rec, idx) => (
                      <div key={idx} className="flex items-start gap-3 p-3 bg-green-500/5 rounded-lg border border-green-500/10">
                        <div className="mt-1">
                          <CheckCircle2 className="h-4 w-4 text-green-500" />
                        </div>
                        <p className="text-sm text-foreground">{rec}</p>
                      </div>
                    ))}
                    {(!result.recommendations || result.recommendations.length === 0) && (
                      <div className="col-span-2 py-4 text-center text-muted-foreground">
                        No immediate critical actions required. Stay vigilant!
                      </div>
                    )}
                  </div>
                </CardContent>
              </Card>

              <div className="flex justify-end gap-3 mt-6 no-pdf">
                <Button 
                  onClick={() => window.location.href = '/dashboard/report'}
                  variant="outline" 
                  className="border-primary/50 text-primary bg-primary/5 hover:bg-primary/10 transition-all"
                >
                  <FileText className="h-4 w-4 mr-2" />
                  View Full Report
                </Button>
                <Button onClick={handleExportPDF} className="bg-primary hover:bg-primary/90">
                  <Download className="h-4 w-4 mr-2" />
                  Download Page PDF
                </Button>
              </div>
            </div>
          )}

          {activeTab === 'bulk' && bulkResult && (
            <Card className="bg-background border-destructive/20 shadow-xl">
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <CheckCircle2 className="h-6 w-6 text-green-500" />
                  Bulk Analysis Complete
                </CardTitle>
              </CardHeader>
              <CardContent className="space-y-6">
                <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                  <div className="bg-muted/50 p-4 rounded-lg">
                    <p className="text-xs text-muted-foreground uppercase">Total Processed</p>
                    <p className="text-2xl font-bold">{bulkResult.total_processed || 0}</p>
                  </div>
                  <div className="bg-muted/50 p-4 rounded-lg">
                    <p className="text-xs text-muted-foreground uppercase">Affected</p>
                    <p className="text-2xl font-bold text-destructive">{bulkResult.affected_count || 0}</p>
                  </div>
                  <div className="bg-muted/50 p-4 rounded-lg">
                    <p className="text-xs text-muted-foreground uppercase">Safe</p>
                    <p className="text-2xl font-bold text-green-500">{bulkResult.safe_count || 0}</p>
                  </div>
                  <div className="bg-muted/50 p-4 rounded-lg">
                    <p className="text-xs text-muted-foreground uppercase">Avg Risk</p>
                    <p className="text-2xl font-bold text-orange-500">{bulkResult.avg_risk_score || 0}</p>
                  </div>
                </div>

                <div className="flex flex-col items-center justify-center p-8 border border-dashed rounded-lg bg-muted/20">
                  <Download className="h-12 w-12 text-muted-foreground mb-4" />
                  <h4 className="text-lg font-medium mb-2">Analysis Report Ready</h4>
                  <p className="text-sm text-muted-foreground mb-6">Detailed report with findings for each individual</p>
                  <Button 
                    onClick={handleDownload}
                    className="bg-green-600 hover:bg-green-700"
                  >
                    <Download className="h-4 w-4 mr-2" />
                    Download Results
                  </Button>
                </div>
              </CardContent>
            </Card>
          )}

          {activeTab === 'admin' && stats && (
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              <Card className="bg-background">
                <CardHeader>
                  <CardTitle className="text-lg flex items-center gap-2">
                    <AlertCircle className="h-5 w-5 text-destructive" />
                    Risk Distribution
                  </CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="space-y-4">
                    {Object.entries(stats.risk_distribution).map(([level, count]) => (
                      <div key={level} className="space-y-1">
                        <div className="flex justify-between text-xs">
                          <span className="font-medium">{level}</span>
                          <span>{count} breaches</span>
                        </div>
                        <Progress 
                          value={(count / stats.total_breaches) * 100} 
                          className={`h-2 ${level === 'CRITICAL' ? 'bg-destructive/20' : ''}`}
                        />
                      </div>
                    ))}
                  </div>
                </CardContent>
              </Card>

              <Card className="bg-background">
                <CardHeader>
                  <CardTitle className="text-lg flex items-center gap-2">
                    <Database className="h-5 w-5 text-blue-500" />
                    Crawler Control
                  </CardTitle>
                </CardHeader>
                <CardContent className="space-y-4">
                  <div className="flex items-center justify-between">
                    <div className="text-left">
                      <p className="font-medium text-sm">Update Breach Database</p>
                      <p className="text-xs text-muted-foreground">Scans HIBP, Pastebin, and GitHub</p>
                    </div>
                    <Button 
                      onClick={handleRunCrawler} 
                      disabled={crawlerStatus?.running}
                      variant={crawlerStatus?.running ? "outline" : "default"}
                      size="sm"
                    >
                      {crawlerStatus?.running ? <Loader2 className="h-3 w-3 animate-spin mr-2" /> : <Search className="h-3 w-3 mr-2" />}
                      {crawlerStatus?.running ? "Running..." : "Run Crawler"}
                    </Button>
                  </div>

                  {crawlerStatus?.running && (
                    <div className="space-y-2">
                      <div className="flex justify-between text-xs">
                        <span>{crawlerStatus.status_message}</span>
                        <span>{crawlerStatus.progress}%</span>
                      </div>
                      <Progress value={crawlerStatus.progress} className="h-2" />
                    </div>
                  )}

                  {!crawlerStatus?.running && crawlerStatus?.last_run && (
                    <div className="flex items-center gap-2 text-xs text-green-500">
                      <CheckCircle2 className="h-3 w-3" />
                      Last run: {new Date(crawlerStatus.last_run).toLocaleString()}
                    </div>
                  )}
                </CardContent>
              </Card>
            </div>
          )}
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


