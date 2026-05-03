"use client";

import { useState } from 'react';
import { DashboardLayout } from '@/shared/components/layout/DashboardLayout';
import { Card, CardContent } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Search, Camera, AlertTriangle, Lock, Loader2, Download } from 'lucide-react';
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
      const errorMessage = error.response?.data?.error || error.message || 'Failed to upload image';
      alert(`Error: ${errorMessage}`);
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
      <div className="-mx-3 md:-mx-6 -mt-3 md:-mt-6 bg-card border-b border-border pb-24 md:pb-32 pt-12 md:pt-16 px-3 md:px-6 text-center text-foreground">
        <h1 className="text-4xl md:text-5xl font-bold mb-4 flex items-center justify-center gap-4">
          <Search className="h-10 w-10 md:h-12 md:w-12 text-primary drop-shadow-md" style={{ transform: 'rotate(-45deg)' }} />
          Check Your Privacy Exposure
        </h1>
        <p className="text-lg md:text-xl text-muted-foreground mb-6 font-light">
          Discover if your face has been exposed online without your knowledge
        </p>
      </div>

      <div className="max-w-3xl mx-auto -mt-12 md:-mt-16 relative z-10 space-y-4 md:space-y-6">
        <Card className="shadow-2xl border border-border bg-card overflow-hidden mb-6 md:mb-12">
          <CardContent className="p-4 md:p-8 lg:p-12">
            <h2 className="text-3xl font-medium text-foreground text-center mb-8">Upload Your Photo</h2>

            {(status === 'idle' || status === 'loading') ? (
              <div 
                className={cn(
                  "border-2 border-dashed rounded-xl p-6 md:p-12 flex flex-col items-center justify-center transition-all duration-300 mb-6 md:mb-8",
                  isDragging ? "border-primary bg-primary/10" : "border-border hover:border-primary/50 hover:bg-muted/50",
                  status === 'loading' && "opacity-50 pointer-events-none"
                )}
                onDragOver={handleDragOver}
                onDragLeave={handleDragLeave}
                onDrop={handleDrop}
              >
                <div className="bg-muted border border-border rounded-lg p-4 mb-6 shadow-sm">
                  {status === 'loading' ? (
                    <Loader2 className="h-8 w-8 text-primary animate-spin" />
                  ) : (
                    <Camera className="h-8 w-8 text-primary" />
                  )}
                </div>
                <h3 className="text-xl font-medium mb-2 text-foreground">
                  {status === 'loading' ? "Processing Facial Vectors..." : "Drag & Drop Your Photo Here"}
                </h3>
                <p className="text-muted-foreground mb-6 text-sm">
                  {status === 'loading' ? "Searching global data indexes..." : "or click to browse"}
                </p>
                {status === 'idle' && (
                  <label>
                    <Button asChild className="bg-primary hover:bg-primary/90 text-primary-foreground px-8 font-medium shadow-[0_0_15px_rgba(0,255,255,0.3)]">
                      <span>Choose Photo</span>
                    </Button>
                    <input type="file" className="hidden" onChange={handleFileSelect} accept="image/*" />
                  </label>
                )}
              </div>
            ) : (
              <div id="image-report-content" className="space-y-6 mb-8">
                <div className={cn(
                  "border rounded-md p-4 shadow-sm",
                  result?.status === 'exposed' ? "bg-destructive/10 border-destructive/30" : "bg-green-500/10 border-green-500/30"
                )}>
                  <div className={cn(
                    "flex items-center gap-2 font-medium mb-1 text-lg",
                    result?.status === 'exposed' ? "text-destructive" : "text-green-500"
                  )}>
                    <AlertTriangle className="h-5 w-5" />
                    {result?.status === 'exposed' ? "Privacy Alert" : "System Secure"}
                  </div>
                  <p className="text-sm opacity-80">{result?.message}</p>
                </div>

                {result?.matches?.map((match, idx) => (
                  <div key={idx} className="border border-border rounded-md border-l-4 border-l-destructive bg-muted/30 p-3 md:p-5 flex flex-col md:flex-row gap-4 md:gap-6 shadow-sm hover:border-r-primary transition-all">
                    <div className="w-24 h-24 rounded-md overflow-hidden bg-background border border-border flex-shrink-0">
                      <img 
                        src={match.image_url} 
                        alt="Match" 
                        className="w-full h-full object-cover opacity-90" 
                      />
                    </div>
                    <div className="flex-1 space-y-2">
                      <div className="flex items-center gap-3">
                        <h3 className="text-lg font-medium text-foreground">{match.website_name}</h3>
                        <Badge className="bg-destructive/20 text-destructive border-transparent text-sm px-2.5 py-0.5 rounded-sm shadow-sm font-bold">
                          {match.percentage}
                        </Badge>
                      </div>
                      <div className="space-y-1 text-sm text-foreground pt-1">
                        <p>
                          <span className="font-bold text-muted-foreground uppercase text-xs tracking-wider">Source:</span> <a href={match.website_url} target="_blank" className="text-primary hover:text-primary/80 hover:underline">{match.website_url}</a>
                        </p>
                        <p className="text-muted-foreground text-xs pt-1">
                          Scraped: {new Date(match.scraped_at).toLocaleDateString()}
                        </p>
                      </div>
                    </div>
                  </div>
                ))}

                <Button 
                  className="w-full bg-primary hover:bg-primary/90 text-primary-foreground text-base font-medium py-6 shadow-[0_0_15px_rgba(0,255,255,0.3)] transition-all"
                  onClick={() => setStatus('idle')}
                >
                  Check Another Photo
                </Button>

                <div className="flex justify-end gap-3 mt-4 no-pdf">
                  <Button 
                    onClick={() => window.location.href = '/dashboard/report'}
                    variant="outline" 
                    className="border-primary/50 text-primary bg-primary/5 hover:bg-primary/10 transition-all"
                  >
                    <Search className="h-4 w-4 mr-2" />
                    View Full Report
                  </Button>
                  <Button onClick={handleExportPDF} variant="outline" className="border-primary text-primary hover:bg-primary/10">
                    <Download className="h-4 w-4 mr-2" />
                    Download Page PDF
                  </Button>
                </div>
              </div>
            )}

            <div className="bg-primary/5 border border-primary/20 rounded-md p-5 shadow-sm">
              <h4 className="flex items-center gap-2 font-medium text-primary mb-3 text-sm tracking-wide">
                <Lock className="h-4 w-4 text-primary" />
                YOUR PRIVACY IS PROTECTED
              </h4>
              <ul className="space-y-1.5 text-xs text-muted-foreground list-disc list-inside ml-1">
                <li>Your photo is processed locally and deleted immediately after search</li>
                <li>We don't store any user photos or personal information</li>
                <li>No tracking or analytics algorithms active</li>
              </ul>
            </div>
          </CardContent>
        </Card>
      </div>

      <UsageLimitModal 
        isOpen={showLimitModal} 
        onClose={() => setShowLimitModal(false)} 
        featureName="Image Privacy Search" 
      />
    </DashboardLayout>
  );
}
