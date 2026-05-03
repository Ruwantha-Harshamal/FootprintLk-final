"use client";

import { DashboardLayout } from '@/shared/components/layout/DashboardLayout';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { Alert, AlertDescription, AlertTitle } from '@/components/ui/alert';
import { ShieldCheck, Database, Globe, UserCog, ExternalLink, ShieldAlert } from 'lucide-react';
import { useAuthStore } from '@/shared/store/authStore';
import { useRouter } from 'next/navigation';
import { useEffect, useState, useCallback } from 'react';
import { InstagramLogo, FacebookLogo, LinkedinLogo } from '@phosphor-icons/react';

export default function AdminDashboardPage() {
  const { user, isAuthenticated, isLoading } = useAuthStore();
  const router = useRouter();

  useEffect(() => {
    if (!isLoading && (!isAuthenticated || user?.role !== 'admin')) {
      router.push('/dashboard');
    }
  }, [isLoading, isAuthenticated, user, router]);

  if (isLoading || !user || user.role !== 'admin') {
    return (
      <div className="flex h-screen items-center justify-center">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary"></div>
      </div>
    );
  }

  return (
    <DashboardLayout>
      <div className="space-y-6">
        <div>
          <h1 className="text-2xl font-black text-foreground uppercase tracking-tight">Centralized Admin Control Center</h1>
          <p className="text-[12px] font-black text-muted-foreground uppercase tracking-widest mt-1">
            Manage all platform microservices and system configurations from one place.
          </p>
        </div>

        <Alert className="bg-primary/10 border-primary/20 rounded-2xl">
          <ShieldCheck className="h-4 w-4 text-primary" />
          <AlertTitle className="text-primary font-black uppercase text-xs">Administrator Access Verified</AlertTitle>
          <AlertDescription className="text-[12px] font-bold text-muted-foreground uppercase tracking-wider">
            You are currently logged in with full system administrative privileges.
          </AlertDescription>
        </Alert>

        <Tabs defaultValue="overview" className="space-y-4">
          <TabsList className="bg-background/60 backdrop-blur-md border">
            <TabsTrigger value="overview">Overview</TabsTrigger>
            <TabsTrigger value="osint-sessions">OSINT Sessions</TabsTrigger>
            <TabsTrigger value="scraping">Face Scraping (Port 5001)</TabsTrigger>
            <TabsTrigger value="breaches">Breach Crawler (Port 8004)</TabsTrigger>
            <TabsTrigger value="users">User Management</TabsTrigger>
          </TabsList>

          <TabsContent value="overview" className="space-y-4">
            <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">
              <Card className="bg-card border-border">
                <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                  <CardTitle className="text-[12px] font-black uppercase tracking-widest">Auth Service</CardTitle>
                  <ShieldCheck className="h-4 w-4 text-emerald-500" />
                </CardHeader>
                <CardContent>
                  <div className="text-xl font-black text-emerald-500 uppercase tracking-tighter">ONLINE</div>
                  <p className="text-[12px] font-bold text-muted-foreground uppercase mt-1">Port: 8005</p>
                </CardContent>
              </Card>
              <Card className="bg-card border-border">
                <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                  <CardTitle className="text-[12px] font-black uppercase tracking-widest">Face Search Engine</CardTitle>
                  <Globe className="h-4 w-4 text-emerald-500" />
                </CardHeader>
                <CardContent>
                  <div className="text-xl font-black text-emerald-500 uppercase tracking-tighter">ONLINE</div>
                  <p className="text-[12px] font-bold text-muted-foreground uppercase mt-1">Port: 5001 / 8003</p>
                </CardContent>
              </Card>
              <Card className="bg-card border-border">
                <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                  <CardTitle className="text-[12px] font-black uppercase tracking-widest">Breach Detection</CardTitle>
                  <ShieldAlert className="h-4 w-4 text-emerald-500" />
                </CardHeader>
                <CardContent>
                  <div className="text-xl font-black text-emerald-500 uppercase tracking-tighter">ONLINE</div>
                  <p className="text-[12px] font-bold text-muted-foreground uppercase mt-1">Port: 8004</p>
                </CardContent>
              </Card>
            </div>

            <Card className="border-purple-500/20">
              <CardHeader>
                <CardTitle>System Health & Activity</CardTitle>
                <CardDescription>Consolidated view of all system components.</CardDescription>
              </CardHeader>
              <CardContent className="h-[300px] flex items-center justify-center border-t bg-muted/50">
                <div className="text-center space-y-2">
                  <Activity className="h-10 w-10 text-muted-foreground mx-auto" />
                  <p className="text-sm text-muted-foreground">System logs aggregation coming soon.</p>
                </div>
              </CardContent>
            </Card>
          </TabsContent>

          <TabsContent value="osint-sessions" className="space-y-4">
            <Card className="border-border bg-card shadow-2xl shadow-primary/5 rounded-[2rem] overflow-hidden">
              <CardHeader className="p-10 border-b border-border">
                <div className="flex items-center justify-between">
                  <div>
                    <CardTitle className="text-2xl font-black text-foreground uppercase tracking-tight">OSINT Session Management</CardTitle>
                    <CardDescription className="text-[12px] font-black text-muted-foreground uppercase tracking-widest mt-1">Manage authentication tokens for deep scanning</CardDescription>
                  </div>
                  <Badge className="bg-primary text-primary-foreground font-black uppercase text-[12px] px-4 py-2 rounded-full">System Critical</Badge>
                </div>
              </CardHeader>
              <CardContent className="p-10">
                <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
                  {[
                    { id: 'instagram', name: 'Instagram', icon: <InstagramLogo weight="fill" size={32} />, color: 'bg-pink-500', status: 'Active', desc: 'Used for IG Profile Discovery' },
                    { id: 'facebook', name: 'Facebook', icon: <FacebookLogo weight="fill" size={32} />, color: 'bg-blue-500', status: 'Expired', desc: 'Used for FB Scrutiny' },
                    { id: 'linkedin', name: 'LinkedIn', icon: <LinkedinLogo weight="fill" size={32} />, color: 'bg-blue-600', status: 'Not Configured', desc: 'Used for Prof. Intelligence' }
                  ].map((platform) => (
                    <div key={platform.id} className="bg-background border border-border rounded-[1.5rem] p-8 flex flex-col gap-6 relative overflow-hidden group hover:border-primary/30 transition-all duration-500">
                      <div className="flex items-center justify-between relative z-10">
                        <div className={`w-14 h-14 ${platform.color} rounded-xl flex items-center justify-center text-white shadow-lg shadow-black/20 transition-transform group-hover:scale-110`}>
                          {platform.icon}
                        </div>
                        <Badge variant="outline" className={`font-black text-[12px] uppercase px-3 py-1 rounded-full ${platform.status === 'Active' ? 'border-emerald-500/20 text-emerald-500 bg-emerald-500/5' : 'border-red-500/20 text-red-500 bg-red-500/5'}`}>
                          {platform.status}
                        </Badge>
                      </div>
                      <div className="relative z-10">
                        <h3 className="text-xl font-black text-foreground uppercase tracking-tight">{platform.name}</h3>
                        <p className="text-[12px] text-muted-foreground font-bold uppercase tracking-widest mt-1">{platform.desc}</p>
                      </div>
                      <div className="flex flex-col gap-3 relative z-10">
                        <button className="w-full py-3 bg-muted/20 border border-border text-foreground rounded-xl font-black text-[12px] uppercase tracking-widest hover:bg-muted/40 transition-all">Update Credentials</button>
                        <button className="w-full py-3 bg-muted/20 border border-border text-foreground rounded-xl font-black text-[12px] uppercase tracking-widest hover:bg-muted/40 transition-all">Upload Cookies</button>
                      </div>
                    </div>
                  ))}
                </div>

                <div className="mt-12 bg-primary rounded-[2rem] p-10 text-primary-foreground relative overflow-hidden shadow-2xl shadow-primary/20">
                  <div className="absolute top-0 right-0 w-64 h-64 bg-background/20 rounded-full -mr-32 -mt-32 blur-3xl opacity-50" />
                  <div className="relative z-10 flex flex-col md:flex-row items-center gap-8">
                    <div className="w-16 h-16 bg-white/10 rounded-2xl flex items-center justify-center backdrop-blur-md shadow-inner border border-white/20">
                      <ShieldAlert size={32} />
                    </div>
                    <div>
                      <h4 className="font-black text-lg uppercase tracking-tight mb-2">Researcher Session Protocols</h4>
                      <p className="text-[12px] text-primary-foreground/80 font-bold uppercase tracking-[0.15em] leading-relaxed max-w-2xl">
                        Authentication sessions are used only for public data extraction. Ensure you comply with Sri Lanka Cyber Crime laws and platform TOS. System logs all administrative access to these credentials.
                      </p>
                    </div>
                  </div>
                </div>
              </CardContent>
            </Card>
          </TabsContent>

          <TabsContent value="scraping" className="space-y-4">
            <Card className="overflow-hidden h-[800px]">
              <CardHeader className="flex flex-row items-center justify-between">
                <div>
                  <CardTitle>Facial Exposure Admin</CardTitle>
                  <CardDescription>Manage scraping targets and face detection pipelines.</CardDescription>
                </div>
                <a 
                  href="http://localhost:5001" 
                  target="_blank" 
                  rel="noopener noreferrer"
                  className="flex items-center text-sm text-primary hover:underline"
                >
                  Open in New Tab <ExternalLink className="ml-2 h-4 w-4" />
                </a>
              </CardHeader>
              <CardContent className="p-0 border-t">
                <iframe 
                  src="http://localhost:5001" 
                  className="w-full h-[700px] border-none"
                  title="Facial Exposure Admin"
                />
              </CardContent>
            </Card>
          </TabsContent>

          <TabsContent value="breaches" className="space-y-4">
            <Card className="overflow-hidden h-[800px]">
              <CardHeader className="flex flex-row items-center justify-between">
                <div>
                  <CardTitle>Privacy Risk Admin</CardTitle>
                  <CardDescription>Control breach data crawlers and database updates.</CardDescription>
                </div>
                <a 
                  href="http://localhost:8004/admin" 
                  target="_blank" 
                  rel="noopener noreferrer"
                  className="flex items-center text-sm text-primary hover:underline"
                >
                  Open in New Tab <ExternalLink className="ml-2 h-4 w-4" />
                </a>
              </CardHeader>
              <CardContent className="p-0 border-t">
                <iframe 
                  src="http://localhost:8004/admin" 
                  className="w-full h-[700px] border-none"
                  title="Privacy Risk Admin"
                />
              </CardContent>
            </Card>
          </TabsContent>

          <TabsContent value="users" className="space-y-4">
            <Card>
              <CardHeader>
                <div className="flex items-center justify-between">
                  <div>
                    <CardTitle>User Management</CardTitle>
                    <CardDescription>Manage system users and their access levels.</CardDescription>
                  </div>
                  <UserCog className="h-8 w-8 text-muted-foreground" />
                </div>
              </CardHeader>
              <CardContent>
                <Alert>
                  <Database className="h-4 w-4" />
                  <AlertTitle>Direct Database Connection</AlertTitle>
                  <AlertDescription>
                    User management currently requires direct access to the Auth Service database.
                    Use the <code>promote-admin.js</code> script to manage roles.
                  </AlertDescription>
                </Alert>
              </CardContent>
            </Card>
          </TabsContent>
        </Tabs>
      </div>
    </DashboardLayout>
  );
}

import { Activity } from 'lucide-react';
