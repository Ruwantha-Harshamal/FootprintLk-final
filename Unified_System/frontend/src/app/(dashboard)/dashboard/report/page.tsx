"use client";

import { useEffect, useRef, useState } from 'react';
import { DashboardLayout } from '@/shared/components/layout/DashboardLayout';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import { Progress } from '@/components/ui/progress';
import { Separator } from '@/components/ui/separator';
import {
  FileText, Download, Shield, ShieldAlert, Activity, Loader2
} from 'lucide-react';

import { exportToPDF } from '@/shared/utils/ReportGenerator';
import { PrintableReport } from '@/shared/components/reports/PrintableReport';

export default function ReportPage() {
  const printableReportRef = useRef<HTMLDivElement>(null);
  const [exporting, setExporting] = useState(false);
  const reportDate = new Date().toLocaleDateString('en-US', {
    year: 'numeric', month: 'long', day: 'numeric'
  });
  const reportTime = new Date().toLocaleTimeString('en-US', {
    hour: '2-digit', minute: '2-digit'
  });

  const [reportData, setReportData] = useState<any>({
    risk: null
  });

  useEffect(() => {
    // Only load Risk Assessment data as per user request
    const risk = JSON.parse(localStorage.getItem('risk_assessment_data') || 'null');
    setReportData({ risk });
  }, []);

  const handleExportPDF = async () => {
    if (!printableReportRef.current) return;
    setExporting(true);
    try {
      await exportToPDF(printableReportRef.current, `FootprintLK_Risk_Report_${new Date().getTime()}`);
    } catch (error) {
      console.error('PDF export failed:', error);
    } finally {
      setExporting(false);
    }
  };

  const hasAnyData = reportData.risk;

  return (
    <DashboardLayout>
      {/* Header with Export Button */}
      <div className="-mx-3 md:-mx-6 -mt-3 md:-mt-6 bg-[#121212cc] backdrop-blur-md border-b border-[#262626] pb-6 pt-6 md:pt-8 px-3 md:px-6 sticky top-0 z-10 print:hidden">
        <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 max-w-5xl mx-auto">
          <div>
            <h1 className="text-2xl md:text-3xl font-black flex items-center gap-3 text-[#00f2ff]">
              <FileText className="w-7 h-7 text-[#00f2ff]" />
              Privacy Risk & Legal Report
            </h1>
            <p className="text-sm text-[#a1a1aa] mt-1 font-mono">
              Generated on {reportDate} at {reportTime}
            </p>
          </div>
          <Button
            onClick={handleExportPDF}
            disabled={exporting || !hasAnyData}
            className="bg-[#00f2ff33] hover:bg-[#00f2ff66] border border-[#00f2ff80] text-[#00f2ff] hover:text-[#ffffff] transition-all duration-300 shadow-[0_0_20px_rgba(0,242,255,0.3)] px-6"
          >
            {exporting ? (
              <><Loader2 className="w-4 h-4 mr-2 animate-spin" /> Generating PDF...</>
            ) : (
              <><Download className="w-4 h-4 mr-2" /> Export as PDF</>
            )}
          </Button>
        </div>
      </div>

      {/* Report Content */}
      <div className="max-w-5xl mx-auto mt-8 space-y-8 pb-12 print:mt-0 print:p-0 bg-[#0a0a0a] text-[#e2e8f0] p-6 rounded-xl" style={{ backgroundColor: '#0a0a0a' }}>

        {!hasAnyData ? (
          <Card className="border-dashed border-[#262626] bg-[#00000033] backdrop-blur-md">
            <CardContent className="py-20 text-center">
              <div className="flex flex-col items-center gap-4">
                <div className="p-4 bg-[#1a1a1a] rounded-full shadow-[0_0_30px_rgba(255,255,255,0.05)]">
                  <ShieldAlert className="h-10 w-10 text-[#a1a1aa] animate-pulse" />
                </div>
                <h2 className="text-xl font-semibold text-[#a1a1aa]">No Risk Assessment Data Found</h2>
                <p className="text-sm text-[#a1a1aa] max-w-md mx-auto">
                  Run a Risk & Legal Assessment to generate your specialized privacy risk report.
                </p>
                <div className="flex gap-4 mt-4">
                  <Button variant="outline" className="border-[#fbbf2480] text-[#fbbf24] hover:bg-[#fbbf241a] hover:text-[#fbbf24] transition-all shadow-[0_0_15px_rgba(251,191,36,0.1)]" asChild>
                    <a href="/dashboard/risk-scoring">Run Risk Assessment</a>
                  </Button>
                </div>
              </div>
            </CardContent>
          </Card>
        ) : (
          <>
            {/* ============ COVER SECTION ============ */}
            <Card className="border-[#00f2ff4d] bg-[#00f2ff1a] backdrop-blur-xl overflow-hidden relative shadow-[0_0_30px_rgba(0,0,0,0.5)]">
              <CardContent className="py-12 md:py-16 text-center space-y-4 relative z-10">
                <div className="flex justify-center mb-4">
                  <div className="flex h-20 w-20 items-center justify-center rounded-2xl bg-[#00f2ff33] border border-[#00f2ff80] shadow-[0_0_30px_rgba(0,242,255,0.3)] animate-pulse">
                    <Shield className="h-10 w-10 text-[#00f2ff]" />
                  </div>
                </div>
                <h2 className="text-4xl md:text-5xl font-black text-[#ffffff] tracking-tight drop-shadow-md">FootprintLK</h2>
                <p className="text-sm text-[#00f2ff] tracking-[0.3em] uppercase font-bold">Privacy Risk & Legal Report</p>
                <Separator className="max-w-xs mx-auto my-6 bg-[#00f2ff33]" />
                <div className="text-sm text-[#a1a1aa] space-y-2 font-mono">
                  <p><strong className="text-[#ffffff]">Target:</strong> {reportData.risk.targetName || 'User'}</p>
                  <p><strong className="text-[#ffffff]">Report ID:</strong> FLK-RISK-{Date.now().toString(36).toUpperCase()}</p>
                  <p><strong className="text-[#ffffff]">Date:</strong> {reportDate}</p>
                </div>
              </CardContent>
            </Card>

            {/* ============ RISK SUMMARY ============ */}
            <Card className="border-[#ffffff1a] bg-[#00000066] backdrop-blur-md shadow-xl transition-all duration-300 hover:border-[#ffffff33]">
              <CardHeader>
                <CardTitle className="flex items-center gap-2 text-xl text-[#ffffff] font-bold">
                  <Activity className="w-6 h-6 text-[#00f2ff]" />
                  Risk Summary
                </CardTitle>
              </CardHeader>
              <CardContent className="space-y-6">
                <p className="text-sm text-[#d1d5db] leading-relaxed">
                  This report summarizes the legal and privacy risks identified through our AI-driven risk assessment engine, 
                  referencing the Sri Lankan Personal Data Protection Act (PDPA).
                </p>
                <div className="flex justify-center">
                  <div className="bg-[#451a034d] border border-[#f59e0b4d] rounded-xl p-8 text-center shadow-[inset_0_0_20px_rgba(245,158,11,0.05)] transition-all hover:scale-105 w-full max-w-sm">
                    <p className="text-sm text-[#fbbf24cc] uppercase tracking-widest font-bold mb-2">Overall Risk Score</p>
                    <p className="text-6xl font-black text-[#fbbf24] drop-shadow-[0_0_10px_rgba(245,158,11,0.5)]">{reportData.risk.overallScore}</p>
                    <p className="text-xl font-bold text-[#fbbf24] mt-2 uppercase tracking-[0.2em]">{reportData.risk.riskLevel} RISK</p>
                  </div>
                </div>
              </CardContent>
            </Card>

            {/* ============ RISK DETAILS ============ */}
            <Card className="border-[#f59e0b4d] bg-[#00000066] backdrop-blur-md shadow-[0_0_25px_rgba(245,158,11,0.05)] overflow-hidden transition-all duration-300 hover:border-[#f59e0b80] hover:shadow-[0_0_30px_rgba(245,158,11,0.1)]">
              <CardHeader className="bg-[#f59e0b1a] border-b border-[#f59e0b33]">
                <CardTitle className="flex items-center gap-2 text-xl text-[#fbbf24] font-bold">
                  <Shield className="w-6 h-6" />
                  Legal Analysis
                </CardTitle>
              </CardHeader>
              <CardContent className="p-4 md:p-8 space-y-8">
                <div className="mt-6 inline-block bg-[#ffffff0d] border border-[#ffffff1a] rounded-xl px-6 py-4 max-w-2xl text-left shadow-lg">
                  <p className="text-xs uppercase tracking-widest text-[#00f2ff] font-bold mb-1">Inferred Scenario</p>
                  <p className="text-sm text-[#d1d5db] leading-relaxed">
                    {reportData.risk.inferredScenario}
                  </p>
                </div>

                <Separator className="bg-[#ffffff1a]" />

                <div>
                  <h4 className="text-xs font-bold uppercase tracking-[0.2em] text-[#fbbf24cc] border-b border-[#f59e0b33] pb-2 mb-4">Matched Clauses (SL-PDPA)</h4>
                  <div className="space-y-4">
                    {reportData.risk.matchedClauses?.map((clause: any, i: number) => (
                      <div key={i} className="border border-[#ffffff1a] rounded-xl p-6 bg-[#ffffff05]">
                        <div className="flex justify-between items-start mb-2">
                          <Badge className="bg-[#00f2ff33] text-[#00f2ff] border border-[#00f2ff4d]">{clause.code}</Badge>
                          <span className="text-[#fbbf24] font-bold">{clause.relevanceScore}% Relevance</span>
                        </div>
                        <h5 className="text-lg font-bold text-white mb-2">{clause.description}</h5>
                        <p className="text-sm text-[#9ca3af] italic mb-4">"{clause.fullText}"</p>
                        <p className="text-sm text-[#d1d5db]">{clause.explanation}</p>
                      </div>
                    ))}
                  </div>
                </div>
              </CardContent>
            </Card>

            {/* ============ FOOTER ============ */}
            <div className="text-center space-y-3 pt-8 pb-12 opacity-80 print:pt-4">
              <Separator className="max-w-md mx-auto bg-[#ffffff1a]" />
              <p className="text-sm text-[#9ca3af] mt-6 font-mono">
                Generated by <span className="text-[#00f2ff] font-bold">FootprintLK</span>
              </p>
            </div>
          </>
        )}
      </div>

      {/* Hidden printable report for PDF Generation */}
      <div style={{ position: 'absolute', left: '-9999px', top: '-9999px' }}>
        <PrintableReport ref={printableReportRef} reportData={reportData} />
      </div>
    </DashboardLayout>
  );
}
