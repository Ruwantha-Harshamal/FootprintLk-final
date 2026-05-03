"use client";

import { DashboardLayout } from '@/shared/components/layout/DashboardLayout';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { Button } from '@/components/ui/button';
import Link from 'next/link';
import { 
  Users, 
  Image as ImageIcon, 
  ArrowRight,
  Activity,
  ShieldAlert,
  TrendingUp,
  AlertTriangle,
  ShieldCheck,
  Globe,
  Lock,
  Eye,
  Shield,
  Fingerprint
} from 'lucide-react';
import { motion } from 'framer-motion';

export default function DashboardPage() {
  return (
    <DashboardLayout>
      <div className="max-w-7xl mx-auto space-y-12 pb-20">
        
        {/* Executive Header */}
        <div className="flex flex-col md:flex-row md:items-end justify-between gap-6 animate-in fade-in slide-in-from-top-4 duration-700">
          <div>
            <div className="flex items-center gap-3 mb-2">
              <div className="w-2 h-8 bg-primary rounded-full" />
              <h1 className="text-3xl md:text-4xl font-black tracking-tight text-foreground uppercase">Executive <span className="text-primary">Overview</span></h1>
            </div>
            <p className="text-muted-foreground font-bold uppercase tracking-[0.2em] text-[12px] ml-5">
              Sri Lanka Digital Privacy Control Center • System Version 2.4.0
            </p>
          </div>
          <div className="flex items-center gap-4 bg-card border border-border px-6 py-4 rounded-[1.5rem] shadow-sm">
            <div className="w-10 h-10 bg-primary/10 text-primary rounded-xl flex items-center justify-center">
              <ShieldCheck size={20} />
            </div>
            <div>
              <div className="text-[12px] font-black text-muted-foreground uppercase tracking-widest">Security Status</div>
              <div className="text-xs font-black text-foreground uppercase">Fully Operational</div>
            </div>
          </div>
        </div>

        {/* High-Impact Stat Grid */}
        <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
          {[
            { label: 'Privacy Score', val: '84%', color: 'text-primary', bg: 'bg-primary/5', icon: <Fingerprint size={20} />, desc: 'Overall Posture' },
            { label: 'Data Leaks', val: '0', color: 'text-foreground', bg: 'bg-card', icon: <Lock size={20} />, desc: 'Last 30 Days' },
            { label: 'Profiles Found', val: '--', color: 'text-muted-foreground', bg: 'bg-card', icon: <Users size={20} />, desc: 'Social Discovery' },
            { label: 'OSINT Threads', val: 'Active', color: 'text-emerald-500', bg: 'bg-emerald-500/5', icon: <Globe size={20} />, desc: 'System Health' }
          ].map((stat, i) => (
            <motion.div 
              key={i}
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: i * 0.1 }}
              className={`${stat.bg} border border-border rounded-[2rem] p-8 shadow-sm hover:shadow-primary/10 hover:translate-y-[-4px] transition-all duration-500 group`}
            >
              <div className="flex items-center justify-between mb-6">
                <div className={`w-10 h-10 rounded-xl flex items-center justify-center ${stat.color.includes('primary') ? 'bg-primary text-primary-foreground shadow-lg shadow-primary/20' : 'bg-muted text-muted-foreground'} transition-transform group-hover:scale-110`}>
                  {stat.icon}
                </div>
                <Badge variant="outline" className="border-border text-[12px] font-black uppercase tracking-tighter text-muted-foreground">Real-time</Badge>
              </div>
              <div className={`text-3xl font-black tracking-tight ${stat.color}`}>{stat.val}</div>
              <div className="text-[12px] font-black text-muted-foreground uppercase tracking-widest mt-1">{stat.label}</div>
              <div className="text-[12px] font-bold text-muted-foreground/50 uppercase tracking-widest mt-0.5">{stat.desc}</div>
            </motion.div>
          ))}
        </div>
        
        {/* Main Intelligence Hub */}
        <div className="space-y-8">
          <div className="flex items-center gap-4">
            <Activity className="w-5 h-5 text-foreground" />
            <h2 className="text-xl font-black text-foreground uppercase tracking-tight">Intelligence Hub</h2>
          </div>

          <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">

            {/* Module 1: Social Media Exposure */}
            <div className="bg-card border border-border rounded-[2.5rem] p-10 relative overflow-hidden group hover:border-primary/50 transition-all duration-700 shadow-2xl shadow-primary/5">
              <div className="absolute top-0 right-0 w-64 h-64 bg-primary/5 rounded-full -mr-32 -mt-32 blur-3xl group-hover:bg-primary/10 transition-colors duration-1000" />
              
              <div className="relative z-10 flex flex-col h-full">
                <div className="flex items-center justify-between mb-10">
                  <div className="w-16 h-16 bg-primary rounded-[1.5rem] flex items-center justify-center text-primary-foreground shadow-xl shadow-primary/20 group-hover:rotate-6 transition-transform">
                    <Users size={32} />
                  </div>
                  <Badge className="bg-primary/10 text-primary border-none font-black text-[12px] px-3 py-1 uppercase tracking-widest">Active OSINT</Badge>
                </div>
                
                <h3 className="text-2xl font-black text-foreground tracking-tight mb-4 uppercase">Social Footprint</h3>
                <p className="text-muted-foreground font-medium text-sm leading-relaxed mb-10 max-w-sm">
                  Discover publicly visible data across Facebook and Instagram. Detect impersonations and identify personally identifiable information leaks.
                </p>

                <div className="mt-auto">
                  <Button asChild className="h-14 px-8 bg-primary hover:opacity-90 text-primary-foreground rounded-xl font-black uppercase tracking-widest text-[12px] shadow-lg shadow-primary/10 active:scale-95 transition-all group/btn">
                    <Link href="/dashboard/social-media">
                      Initialize Scan
                      <ArrowRight className="ml-3 h-4 w-4 group-hover/btn:translate-x-2 transition-transform" />
                    </Link>
                  </Button>
                </div>
              </div>
            </div>

            {/* Module 2: Image Prediction */}
            <div className="bg-card border border-border rounded-[2.5rem] p-10 relative overflow-hidden group hover:border-emerald-500/50 transition-all duration-700 shadow-2xl shadow-emerald-500/5">
              <div className="absolute top-0 right-0 w-64 h-64 bg-emerald-500/5 rounded-full -mr-32 -mt-32 blur-3xl group-hover:bg-emerald-500/10 transition-colors duration-1000" />
              
              <div className="relative z-10 flex flex-col h-full">
                <div className="flex items-center justify-between mb-10">
                  <div className="w-16 h-16 bg-emerald-500 rounded-[1.5rem] flex items-center justify-center text-white shadow-xl shadow-emerald-500/20 group-hover:-rotate-6 transition-transform">
                    <ImageIcon size={32} />
                  </div>
                  <Badge className="bg-emerald-500/10 text-emerald-500 border-none font-black text-[12px] px-3 py-1 uppercase tracking-widest">Face AI</Badge>
                </div>
                
                <h3 className="text-2xl font-black text-foreground tracking-tight mb-4 uppercase">Face Recognition</h3>
                <p className="text-muted-foreground font-medium text-sm leading-relaxed mb-10 max-w-sm">
                  Trace where your images appear across the clear web. Our neural networks identify matches with 98.4% accuracy across regional databases.
                </p>

                <div className="mt-auto">
                  <Button asChild className="h-14 px-8 bg-emerald-500 hover:opacity-90 text-white rounded-xl font-black uppercase tracking-widest text-[12px] shadow-lg shadow-emerald-500/10 active:scale-95 transition-all group/btn">
                    <Link href="/dashboard/image-search">
                      Scan Faces
                      <ArrowRight className="ml-3 h-4 w-4 group-hover/btn:translate-x-2 transition-transform" />
                    </Link>
                  </Button>
                </div>
              </div>
            </div>

            {/* Module 3: Breach Detection */}
            <div className="bg-card border border-border rounded-[2.5rem] p-10 relative overflow-hidden group hover:border-red-500/50 transition-all duration-700 shadow-2xl shadow-red-500/5">
              <div className="absolute top-0 right-0 w-64 h-64 bg-red-500/5 rounded-full -mr-32 -mt-32 blur-3xl group-hover:bg-red-500/10 transition-colors duration-1000" />
              
              <div className="relative z-10 flex flex-col h-full">
                <div className="flex items-center justify-between mb-10">
                  <div className="w-16 h-16 bg-red-500 rounded-[1.5rem] flex items-center justify-center text-white shadow-xl shadow-red-500/20 group-hover:scale-110 transition-transform">
                    <ShieldAlert size={32} />
                  </div>
                  <Badge className="bg-red-500/10 text-red-500 border-none font-black text-[12px] px-3 py-1 uppercase tracking-widest">Global Breach</Badge>
                </div>
                
                <h3 className="text-2xl font-black text-foreground tracking-tight mb-4 uppercase">Risk Detection</h3>
                <p className="text-muted-foreground font-medium text-sm leading-relaxed mb-10 max-w-sm">
                  Search through 12B+ compromised records. Check if your phone number or email is linked to known credential leaks.
                </p>

                <div className="mt-auto">
                  <Button asChild className="h-14 px-8 bg-red-500 hover:opacity-90 text-white rounded-xl font-black uppercase tracking-widest text-[12px] shadow-lg shadow-red-500/10 active:scale-95 transition-all group/btn">
                    <Link href="/dashboard/breach-detection">
                      Audit Data
                      <ArrowRight className="ml-3 h-4 w-4 group-hover/btn:translate-x-2 transition-transform" />
                    </Link>
                  </Button>
                </div>
              </div>
            </div>

            {/* Module 4: Privacy Advisor */}
            <div className="bg-card border border-border rounded-[2.5rem] p-10 relative overflow-hidden group hover:border-amber-500/50 transition-all duration-700 shadow-2xl shadow-amber-500/5">
              <div className="absolute top-0 right-0 w-64 h-64 bg-amber-500/5 rounded-full -mr-32 -mt-32 blur-3xl group-hover:bg-amber-500/10 transition-colors duration-1000" />
              
              <div className="relative z-10 flex flex-col h-full">
                <div className="flex items-center justify-between mb-10">
                  <div className="w-16 h-16 bg-amber-500 rounded-[1.5rem] flex items-center justify-center text-white shadow-xl shadow-amber-500/20 group-hover:rotate-12 transition-transform">
                    <TrendingUp size={32} />
                  </div>
                  <Badge className="bg-amber-500/10 text-amber-500 border-none font-black text-[12px] px-3 py-1 uppercase tracking-widest">Compliance AI</Badge>
                </div>
                
                <h3 className="text-2xl font-black text-foreground tracking-tight mb-4 uppercase">AI Legal Advisor</h3>
                <p className="text-muted-foreground font-medium text-sm leading-relaxed mb-10 max-w-sm">
                  Receive personalized legal advice based on the Sri Lanka PDPA 2022. Understand your rights and remediation steps.
                </p>

                <div className="mt-auto">
                  <Button asChild className="h-14 px-8 bg-amber-500 hover:opacity-90 text-white rounded-xl font-black uppercase tracking-widest text-[12px] shadow-lg shadow-amber-500/10 active:scale-95 transition-all group/btn">
                    <Link href="/dashboard/risk-scoring">
                      Get Advice
                      <ArrowRight className="ml-3 h-4 w-4 group-hover/btn:translate-x-2 transition-transform" />
                    </Link>
                  </Button>
                </div>
              </div>
            </div>

          </div>
        </div>
        
        {/* Footer Support */}
        <div className="bg-card border border-border rounded-[2.5rem] p-12 text-foreground relative overflow-hidden shadow-2xl shadow-primary/5">
          <div className="absolute bottom-0 left-0 w-full h-full bg-gradient-to-t from-primary/5 to-transparent" />
          <div className="relative z-10 flex flex-col md:flex-row items-center justify-between gap-12">
            <div className="space-y-4 text-center md:text-left">
              <h2 className="text-3xl font-black tracking-tight uppercase leading-none">Security <span className="text-primary">Protocol</span></h2>
              <p className="text-muted-foreground font-bold uppercase tracking-widest text-[12px]">Always verify sources before engaging in remediation.</p>
            </div>
            <div className="flex items-center gap-4">
              <div className="text-right hidden md:block">
                <div className="text-[12px] font-black text-muted-foreground uppercase tracking-widest">Emergency Hotline</div>
                <div className="text-xl font-black tracking-tighter text-foreground">119</div>
              </div>
              <div className="w-[1px] h-12 bg-border hidden md:block" />
              <Button variant="outline" className="h-14 px-8 border-border bg-transparent text-foreground hover:bg-muted rounded-xl font-black uppercase tracking-widest text-[12px] transition-all">
                System Documentation
              </Button>
            </div>
          </div>
        </div>
      </div>
    </DashboardLayout>
  );
}
