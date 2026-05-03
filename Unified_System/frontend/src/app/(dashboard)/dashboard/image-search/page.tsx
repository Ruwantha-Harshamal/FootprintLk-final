"use client";

import { useState } from 'react';
import { DashboardLayout } from '@/shared/components/layout/DashboardLayout';
import { Card, CardContent } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Search, Camera, AlertTriangle, Lock, Loader2, Download, Globe, CheckCircle2, ArrowLeft, ShieldAlert } from 'lucide-react';
import { cn } from '@/lib/utils';
import { Badge } from '@/components/ui/badge';
import { imageSearchApi } from '@/modules/image-search/services/imageSearchApi';
import { SearchResult, FaceMatch } from '@/modules/image-search/types';
import { UsageLimitModal } from '@/shared/components/modals/UsageLimitModal';
import { useAuthStore } from '@/shared/store/authStore';
import { apiClient } from '@/shared/services/api';
import { exportToPDF } from '@/shared/utils/ReportGenerator';

export default function ImageSearchPage() {
  const [status, setStatus] = useState<'idle' | 'loading' | 'results'>('idle');
  const [isDragging, setIsDragging] = useState(false);
  const [result, setResult] = useState<SearchResult | null>(null);

  // Usage Limit State
  const { setUser } = useAuthStore();
  const [showLimitModal, setShowLimitModal] = useState(false);

  const handleDragOver = (e: React.DragEvent) => {
    e.preventDefault();
    setIsDragging(true);
  };

  const handleDragLeave = (e: React.DragEvent) => {
    e.preventDefault();
    setIsDragging(false);
  };

  const handleUpload = async (file: File) => {
    // 1. Check Usage Limit
    try {
      const usageCheck = await apiClient.post('/api/auth/usage/check-and-increment', { feature: 'image-search' });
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

    setStatus('loading');
    try {
      const response = await imageSearchApi.searchByImage(file);
      setResult(response);
      setStatus('results');

      // Save findings for the Privacy Advisor and Report (Auto-fill)
      localStorage.setItem('image_exposure_data', JSON.stringify({
        status: response.status,
        message: response.message,
        matches: response.matches,
        image_exposed: response.status === 'exposed',
        timestamp: Date.now()
      }));
    } catch (error: any) {
      console.error('Upload error:', error);
      setStatus('idle');
    }
  };

  const handleExportPDF = () => {
    exportToPDF('image-report-content', 'Image_Privacy_Report');
  };

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault();
    setIsDragging(false);
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      handleUpload(e.dataTransfer.files[0]);
    }
  };

  const handleFileSelect = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files[0]) {
      handleUpload(e.target.files[0]);
    }
  };

  return (
    <DashboardLayout>
      <div className="min-h-screen bg-background text-foreground font-sans relative overflow-x-hidden selection:bg-primary/20 pb-20">
        <div className="relative z-10">
          
          {/* Header Section (Only if idle/loading) */}
          {status !== 'results' && (
            <div className="-mx-3 md:-mx-6 -mt-3 md:-mt-6 bg-background border-b border-border pb-24 pt-12 md:pt-16 px-3 md:px-6 text-center">
              <h1 className="text-3xl md:text-4xl font-black mb-4 flex items-center justify-center gap-4 text-foreground uppercase tracking-tight">
                Face <span className="text-primary">Scoring</span>
              </h1>
              <p className="text-[12px] text-muted-foreground mb-8 font-bold max-w-2xl mx-auto uppercase tracking-widest">
                Global Facial Recognition & Image Privacy Engine
              </p>

              <div className="max-w-3xl mx-auto mt-12">
                <div 
                  className={cn(
                    "border-2 border-dashed rounded-[2.5rem] p-16 flex flex-col items-center justify-center transition-all duration-500 bg-card/50 relative overflow-hidden group",
                    isDragging ? "border-primary bg-primary/5" : "border-border hover:border-primary/30 hover:bg-card",
                    status === 'loading' && "opacity-50 pointer-events-none"
                  )}
                  onDragOver={handleDragOver}
                  onDragLeave={handleDragLeave}
                  onDrop={handleDrop}
                >
                  <div className="absolute top-0 right-0 w-32 h-32 bg-primary/10 rounded-full -mr-16 -mt-16 blur-3xl opacity-0 group-hover:opacity-100 transition-opacity" />
                  
                  <div className="w-20 h-20 bg-card border border-border rounded-2xl flex items-center justify-center text-primary shadow-xl mb-8 group-hover:scale-110 transition-transform">
                    {status === 'loading' ? <Loader2 className="w-10 h-10 animate-spin" /> : <Camera className="w-10 h-10" />}
                  </div>
                  
                  <h3 className="text-xl font-black text-foreground uppercase tracking-tight mb-2">
                    {status === 'loading' ? "Extracting Biometrics..." : "Upload Target Face"}
                  </h3>
                  <p className="text-[12px] text-muted-foreground font-bold uppercase tracking-widest mb-8">
                    {status === 'loading' ? "Indexing global clearweb surfaces" : "Drag and drop or click to choose"}
                  </p>

                  {status === 'idle' && (
                    <label>
                      <Button asChild className="h-14 px-10 bg-primary hover:opacity-90 text-primary-foreground rounded-xl font-black uppercase tracking-widest text-[12px] shadow-xl shadow-primary/20">
                        <span>Execute Image Search</span>
                      </Button>
                      <input type="file" className="hidden" onChange={handleFileSelect} accept="image/*" />
                    </label>
                  )}
                </div>

                <div className="mt-12 bg-card border border-border rounded-2xl p-8 max-w-2xl mx-auto text-left">
                  <div className="flex items-start gap-4">
                    <Lock className="w-5 h-5 text-primary shrink-0" />
                    <div>
                      <h4 className="font-black text-foreground text-[12px] uppercase tracking-widest mb-2">Privacy Protocol:</h4>
                      <p className="text-[12px] text-muted-foreground font-bold uppercase tracking-widest leading-relaxed">
                        Images are processed using zero-storage biometric hashing. Your photo is purged from all cache buffers immediately upon completion of the OSINT trace.
                      </p>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          )}

          {/* Results View */}
          {status === 'results' && result && (
            <div className="max-w-4xl mx-auto pt-12 px-4 space-y-12 animate-in fade-in duration-500">
              {/* Header */}
              <div className="flex items-center justify-between py-6 border-b border-border">
                <div className="flex items-center gap-4">
                  <ShieldAlert className="w-8 h-8 text-primary" />
                  <div>
                    <h2 className="text-xl font-black tracking-tight text-foreground uppercase">Exposure Findings</h2>
                    <p className="text-[12px] font-black text-muted-foreground uppercase tracking-widest">Biometric Search Result</p>
                  </div>
                </div>
                <Badge className={cn(
                  "font-black text-[12px] px-3 py-1 uppercase tracking-widest",
                  result.status === 'exposed' ? "bg-red-500/10 text-red-500 animate-pulse" : "bg-emerald-500/10 text-emerald-500"
                )}>
                  {result.status === 'exposed' ? "Face Detected Online" : "No Matches Found"}
                </Badge>
              </div>

              {/* Status Banner */}
              <div className={cn(
                "border border-border rounded-[2.5rem] p-16 text-center relative overflow-hidden shadow-2xl",
                result.status === 'exposed' ? "bg-card shadow-red-500/5" : "bg-card shadow-emerald-500/5"
              )}>
                <div className="text-[12px] font-black tracking-[0.3em] uppercase text-muted-foreground mb-8">System Analysis</div>
                <div className={cn(
                  "text-5xl font-black tracking-tight mb-6 uppercase",
                  result.status === 'exposed' ? "text-red-500" : "text-emerald-500"
                )}>
                  {result.status === 'exposed' ? "Privacy Compromised" : "Identity Secure"}
                </div>
                <p className="text-sm text-muted-foreground leading-relaxed max-w-xl mx-auto font-bold">
                  {result.message}
                </p>
              </div>

              {/* Matches List */}
              <div className="space-y-6">
                <div className="flex items-center gap-4">
                  <Globe className="w-5 h-5 text-foreground" />
                  <h3 className="text-xl font-black text-foreground uppercase tracking-tight">External Matches</h3>
                </div>
                
                <div className="grid grid-cols-1 gap-6">
                  {result.matches?.map((match, idx) => (
                    <div key={idx} className="bg-card border border-border rounded-[2rem] p-8 flex flex-col md:flex-row items-center gap-8 hover:shadow-2xl hover:shadow-primary/5 transition-all group">
                      <div className="w-28 h-28 rounded-2xl overflow-hidden bg-background border border-border shrink-0 shadow-lg group-hover:scale-105 transition-transform">
                        <img src={match.image_url} alt="Match" className="w-full h-full object-cover" />
                      </div>
                      <div className="flex-1 space-y-4">
                        <div className="flex items-center justify-between">
                          <h3 className="text-xl font-black text-foreground tracking-tight uppercase">{match.website_name}</h3>
                          <Badge className="bg-primary/10 text-primary border-none font-black text-[12px] px-2.5 py-1 uppercase">{match.percentage} Match</Badge>
                        </div>
                        <div className="space-y-1">
                          <div className="text-[12px] font-black text-muted-foreground uppercase tracking-widest">Discovery Path</div>
                          <p className="text-primary font-black break-all text-[13px]">{match.website_url}</p>
                          <p className="text-[12px] text-muted-foreground font-bold uppercase">Index Date: {new Date(match.scraped_at).toLocaleDateString()}</p>
                        </div>
                      </div>
                      <Button onClick={() => window.open(match.website_url, '_blank')} className="bg-muted/10 text-foreground border border-border hover:bg-muted/30 rounded-xl font-black uppercase tracking-widest text-[12px] px-8 h-12 shadow-sm">
                        Inspect Origin
                      </Button>
                    </div>
                  ))}
                  {result.matches?.length === 0 && (
                    <div className="bg-slate-100 border-2 border-dashed border-slate-200 rounded-[2rem] p-20 text-center">
                      <ShieldCheck className="w-12 h-12 text-slate-300 mx-auto mb-4" />
                      <p className="font-black text-slate-400 uppercase tracking-widest text-xs">No external biometric matches detected in current index</p>
                    </div>
                  )}
                </div>
              </div>

              {/* Sidebars */}
              <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
                {/* Sri Lanka Context Card */}
                <div className="bg-primary rounded-[2rem] shadow-2xl shadow-primary/20 text-primary-foreground overflow-hidden relative group">
                  <div className="absolute top-0 right-0 w-64 h-64 bg-background/20 rounded-full -mr-32 -mt-32 blur-3xl opacity-50 group-hover:opacity-100 transition-opacity duration-1000" />
                  <div className="p-8 relative z-10">
                    <div className="flex items-center gap-4 mb-6">
                      <div className="w-10 h-10 bg-white/10 rounded-xl flex items-center justify-center backdrop-blur-md border border-white/10">
                        <Globe className="w-5 h-5 text-primary-foreground" />
                      </div>
                      <h2 className="text-xl font-black tracking-tight uppercase">Sri Lanka Context</h2>
                    </div>

                    <div className="space-y-6">
                      <p className="text-primary-foreground/80 font-bold text-xs leading-relaxed">
                        In Sri Lanka, non-consensual use of facial images on "gossip" sites or fake social profiles is a violation of the PDPA (2022).
                      </p>

                      <div className="bg-white/10 rounded-xl p-5 backdrop-blur-md border border-white/10">
                        <p className="font-black text-[12px] uppercase tracking-widest text-primary-foreground mb-4">Legal Framework</p>
                        <div className="space-y-3">
                          <div className="flex items-center justify-between">
                            <span className="text-xs font-medium">PDPA Compliance</span>
                            <span className="font-black bg-white/20 px-2.5 py-1 rounded-lg text-xs">PART II</span>
                          </div>
                          <div className="flex items-center justify-between">
                            <span className="text-xs font-medium">Cyber Crimes Unit</span>
                            <span className="font-black bg-white/20 px-2.5 py-1 rounded-lg text-xs">CID</span>
                          </div>
                        </div>
                      </div>
                    </div>
                  </div>
                </div>

                {/* Recovery Checklist */}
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
                      {[
                        { text: 'Submit takedown requests to hosting providers', icon: '📩' },
                        { text: 'Update privacy filters on public profiles', icon: '👤' },
                        { text: 'Enable image metadata scrubbing', icon: '🖼️' },
                        { text: 'Report to CID Cyber Crimes if impersonated', icon: '🚔' }
                      ].map((item, i) => (
                        <label key={i} className="flex items-start gap-4 p-4 hover:bg-muted/10 rounded-xl border border-transparent hover:border-border cursor-pointer group transition-all">
                          <input type="checkbox" className="mt-1 w-4 h-4 accent-primary rounded border-border" />
                          <span className="text-xs text-muted-foreground font-bold leading-tight group-hover:translate-x-1 transition-transform flex items-center gap-2">
                            <span>{item.icon}</span> {item.text}
                          </span>
                        </label>
                      ))}
                    </div>
                  </div>
                </div>
              </div>

              {/* Action Buttons */}
              <div className="flex justify-center gap-4 no-pdf pb-10">
                <Button 
                  onClick={() => setStatus('idle')}
                  className="px-10 py-6 bg-card border border-border text-muted-foreground hover:text-foreground hover:bg-muted/20 rounded-xl font-black text-[12px] tracking-widest uppercase transition-all flex items-center justify-center gap-3 shadow-xl shadow-primary/5"
                >
                  <ArrowLeft className="w-4 h-4" /> Start New Search
                </Button>
                <Button onClick={handleExportPDF} className="px-10 py-6 bg-primary text-primary-foreground hover:opacity-90 rounded-xl font-black text-[12px] tracking-widest uppercase transition-all flex items-center justify-center gap-3 shadow-xl shadow-primary/10">
                  <Download className="h-4 w-4" /> Download PDF Report
                </Button>
              </div>
            </div>
          )}
        </div>
      </div>

      <UsageLimitModal 
        isOpen={showLimitModal} 
        onClose={() => setShowLimitModal(false)} 
        featureName="Image Privacy Search" 
      />
    </DashboardLayout>
  );
}
