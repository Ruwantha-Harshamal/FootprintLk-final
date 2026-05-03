"use client";

import { DashboardLayout } from '@/shared/components/layout/DashboardLayout';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Alert } from '@/components/ui/alert';
import { Badge } from '@/components/ui/badge';
import { Users, Construction } from 'lucide-react';

export default function SocialMediaPage() {
  return (
    <DashboardLayout>
      <div className="space-y-6">
        {/* Header */}
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-3xl font-bold tracking-tight flex items-center gap-3">
              <Users className="h-8 w-8 text-blue-500" />
              Social Media Exposure
            </h1>
            <p className="text-muted-foreground">
              Discover your public information across social platforms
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
              This feature is currently being built. It will scan major social media platforms
              to discover what personal information about you is publicly visible.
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
                <span className="text-sm">Cross-platform profile search</span>
              </div>
              <div className="flex items-center space-x-2">
                <div className="h-2 w-2 rounded-full bg-primary" />
                <span className="text-sm">Public data aggregation</span>
              </div>
              <div className="flex items-center space-x-2">
                <div className="h-2 w-2 rounded-full bg-primary" />
                <span className="text-sm">Network graph visualization</span>
              </div>
              <div className="flex items-center space-x-2">
                <div className="h-2 w-2 rounded-full bg-primary" />
                <span className="text-sm">Privacy risk assessment</span>
              </div>
              <div className="flex items-center space-x-2">
                <div className="h-2 w-2 rounded-full bg-primary" />
                <span className="text-sm">Platform-specific recommendations</span>
              </div>
            </CardContent>
          </Card>
          
          <Card>
            <CardHeader>
              <CardTitle>Supported Platforms (Planned)</CardTitle>
              <CardDescription>Social networks to be scanned</CardDescription>
            </CardHeader>
            <CardContent className="space-y-2">
              <div className="flex items-center space-x-2">
                <div className="h-2 w-2 rounded-full bg-blue-500" />
                <span className="text-sm">LinkedIn</span>
              </div>
              <div className="flex items-center space-x-2">
                <div className="h-2 w-2 rounded-full bg-blue-500" />
                <span className="text-sm">Twitter / X</span>
              </div>
              <div className="flex items-center space-x-2">
                <div className="h-2 w-2 rounded-full bg-blue-500" />
                <span className="text-sm">Instagram</span>
              </div>
              <div className="flex items-center space-x-2">
                <div className="h-2 w-2 rounded-full bg-blue-500" />
                <span className="text-sm">Facebook</span>
              </div>
              <div className="flex items-center space-x-2">
                <div className="h-2 w-2 rounded-full bg-blue-500" />
                <span className="text-sm">Reddit</span>
              </div>
              <div className="flex items-center space-x-2">
                <div className="h-2 w-2 rounded-full bg-blue-500" />
                <span className="text-sm">TikTok</span>
              </div>
            </CardContent>
          </Card>
        </div>
      </div>
    </DashboardLayout>
  );
}
