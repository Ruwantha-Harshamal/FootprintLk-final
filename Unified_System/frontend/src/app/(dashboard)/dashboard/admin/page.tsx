"use client";

import { DashboardLayout } from '@/shared/components/layout/DashboardLayout';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { Alert, AlertDescription, AlertTitle } from '@/components/ui/alert';
import { ShieldCheck, Database, Globe, UserCog, ExternalLink, ShieldAlert } from 'lucide-react';
import { useAuthStore } from '@/shared/store/authStore';
import { useRouter } from 'next/navigation';
import { useEffect } from 'react';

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
          <h1 className="text-3xl font-bold tracking-tight">Centralized Admin Control Center</h1>
          <p className="text-muted-foreground">
            Manage all platform microservices and system configurations from one place.
          </p>
        </div>

        <Alert className="bg-purple-500/10 border-purple-500/50">
          <ShieldCheck className="h-4 w-4 text-purple-500" />
          <AlertTitle className="text-purple-500">Administrator Access Verified</AlertTitle>
          <AlertDescription>
            You are currently logged in with full system administrative privileges.
          </AlertDescription>
        </Alert>

        <Tabs defaultValue="overview" className="space-y-4">
          <TabsList className="bg-background/60 backdrop-blur-md border">
            <TabsTrigger value="overview">Overview</TabsTrigger>
            <TabsTrigger value="scraping">Face Scraping (Port 5001)</TabsTrigger>
            <TabsTrigger value="breaches">Breach Crawler (Port 8004)</TabsTrigger>
            <TabsTrigger value="users">User Management</TabsTrigger>
          </TabsList>

          <TabsContent value="overview" className="space-y-4">
            <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">
              <Card>
                <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                  <CardTitle className="text-sm font-medium">Auth Service</CardTitle>
                  <ShieldCheck className="h-4 w-4 text-green-500" />
                </CardHeader>
                <CardContent>
                  <div className="text-2xl font-bold text-green-500">ONLINE</div>
                  <p className="text-xs text-muted-foreground">Port: 8005</p>
                </CardContent>
              </Card>
              <Card>
                <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                  <CardTitle className="text-sm font-medium">Face Search Engine</CardTitle>
                  <Globe className="h-4 w-4 text-green-500" />
                </CardHeader>
                <CardContent>
                  <div className="text-2xl font-bold text-green-500">ONLINE</div>
                  <p className="text-xs text-muted-foreground">Port: 5001 / 8003</p>
                </CardContent>
              </Card>
              <Card>
                <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                  <CardTitle className="text-sm font-medium">Breach Detection</CardTitle>
                  <ShieldAlert className="h-4 w-4 text-green-500" />
                </CardHeader>
                <CardContent>
                  <div className="text-2xl font-bold text-green-500">ONLINE</div>
                  <p className="text-xs text-muted-foreground">Port: 8004</p>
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
