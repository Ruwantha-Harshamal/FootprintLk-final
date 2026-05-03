"use client";

import { DashboardLayout } from '@/shared/components/layout/DashboardLayout';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Alert } from '@/components/ui/alert';
import { Badge } from '@/components/ui/badge';
import { ShieldAlert, Construction } from 'lucide-react';

export default function BreachDetectionPage() {
  return (
    <DashboardLayout>
      <div className="space-y-6">
        {/* Header */}
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-3xl font-bold tracking-tight flex items-center gap-3">
              <ShieldAlert className="h-8 w-8 text-red-500" />
              Data Breach Detection
            </h1>
            <p className="text-muted-foreground">
              Check if your credentials have been exposed in data breaches
            </p>
          </div>
          <Badge variant="secondary" className="text-lg px-4 py-2">
            Coming Soon
          </Badge>
        </div>
        
        {/* Coming Soon Notice */}
        <Alert>
          <Construction className="h-4 w-4" />
          <div className="ml-2">
            <h3 className="font-semibold">Module Under Development</h3>
            <p className="text-sm text-muted-foreground mt-1">
              This feature is currently being built. It will allow you to check if your email addresses,
              phone numbers, or passwords have been exposed in known data breaches.
            </p>
          </div>
        </Alert>
        
        {/* Feature Preview */}
        <div className="grid gap-4 md:grid-cols-2">
          <Card>
            <CardHeader>
              <CardTitle>Planned Features</CardTitle>
              <CardDescription>What this module will offer</CardDescription>
            </CardHeader>
            <CardContent className="space-y-2">
              <div className="flex items-center space-x-2">
                <div className="h-2 w-2 rounded-full bg-primary" />
                <span className="text-sm">Email breach checking (HaveIBeenPwned)</span>
              </div>
              <div className="flex items-center space-x-2">
                <div className="h-2 w-2 rounded-full bg-primary" />
                <span className="text-sm">Phone number leak detection</span>
              </div>
              <div className="flex items-center space-x-2">
                <div className="h-2 w-2 rounded-full bg-primary" />
                <span className="text-sm">Password exposure scanning</span>
              </div>
              <div className="flex items-center space-x-2">
                <div className="h-2 w-2 rounded-full bg-primary" />
                <span className="text-sm">Breach timeline visualization</span>
              </div>
              <div className="flex items-center space-x-2">
                <div className="h-2 w-2 rounded-full bg-primary" />
                <span className="text-sm">Dark web monitoring (optional)</span>
              </div>
            </CardContent>
          </Card>
          
          <Card>
            <CardHeader>
              <CardTitle>Backend Requirements</CardTitle>
              <CardDescription>What needs to be implemented</CardDescription>
            </CardHeader>
            <CardContent className="space-y-2">
              <div className="flex items-center space-x-2">
                <div className="h-2 w-2 rounded-full bg-muted" />
                <span className="text-sm text-muted-foreground">HaveIBeenPwned API integration</span>
              </div>
              <div className="flex items-center space-x-2">
                <div className="h-2 w-2 rounded-full bg-muted" />
                <span className="text-sm text-muted-foreground">Dehashed API integration</span>
              </div>
              <div className="flex items-center space-x-2">
                <div className="h-2 w-2 rounded-full bg-muted" />
                <span className="text-sm text-muted-foreground">Database for breach history</span>
              </div>
              <div className="flex items-center space-x-2">
                <div className="h-2 w-2 rounded-full bg-muted" />
                <span className="text-sm text-muted-foreground">Risk scoring algorithm</span>
              </div>
              <div className="flex items-center space-x-2">
                <div className="h-2 w-2 rounded-full bg-muted" />
                <span className="text-sm text-muted-foreground">TOR integration (optional)</span>
              </div>
            </CardContent>
          </Card>
        </div>
      </div>
    </DashboardLayout>
  );
}
