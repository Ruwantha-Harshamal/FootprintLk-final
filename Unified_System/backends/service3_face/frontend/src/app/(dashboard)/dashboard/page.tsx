"use client";

import { DashboardLayout } from '@/shared/components/layout/DashboardLayout';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { Button } from '@/components/ui/button';
import Link from 'next/link';
import { 
  ShieldAlert, 
  Users, 
  Image as ImageIcon, 
  TrendingUp,
  ArrowRight,
  Activity,
  AlertTriangle
} from 'lucide-react';

export default function DashboardPage() {
  return (
    <DashboardLayout>
      <div className="space-y-6">
        {/* Header */}
        <div>
          <h1 className="text-3xl font-bold tracking-tight">Dashboard</h1>
          <p className="text-muted-foreground">
            Welcome to FootprintLK - Your Privacy Exposure Detection Platform
          </p>
        </div>
        
        {/* Quick Stats */}
        <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
          <Card>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">
                Overall Risk Score
              </CardTitle>
              <TrendingUp className="h-4 w-4 text-muted-foreground" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">--/100</div>
              <p className="text-xs text-muted-foreground">
                Run a scan to calculate
              </p>
            </CardContent>
          </Card>
          
          <Card>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">
                Data Breaches
              </CardTitle>
              <ShieldAlert className="h-4 w-4 text-red-500" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">--</div>
              <p className="text-xs text-muted-foreground">
                <Badge variant="secondary" className="text-xs">Coming Soon</Badge>
              </p>
            </CardContent>
          </Card>
          
          <Card>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">
                Social Profiles
              </CardTitle>
              <Users className="h-4 w-4 text-blue-500" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">--</div>
              <p className="text-xs text-muted-foreground">
                <Badge variant="secondary" className="text-xs">Coming Soon</Badge>
              </p>
            </CardContent>
          </Card>
          
          <Card>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">
                Image Matches
              </CardTitle>
              <ImageIcon className="h-4 w-4 text-green-500" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">0</div>
              <p className="text-xs text-muted-foreground">
                Upload an image to search
              </p>
            </CardContent>
          </Card>
        </div>
        
        {/* Modules Grid */}
        <div>
          <h2 className="text-2xl font-bold tracking-tight mb-4">Privacy Scan Modules</h2>
          <div className="grid gap-4 md:grid-cols-2">
            {/* Module 1: Data Breach */}
            <Card className="relative overflow-hidden">
              <div className="absolute top-0 right-0 w-32 h-32 bg-red-500/10 rounded-full -mr-16 -mt-16" />
              <CardHeader>
                <div className="flex items-center justify-between">
                  <ShieldAlert className="h-8 w-8 text-red-500" />
                  <Badge variant="secondary">Coming Soon</Badge>
                </div>
                <CardTitle>Data Breach Detection</CardTitle>
                <CardDescription>
                  Check if your email, phone, or passwords have been exposed in data breaches
                </CardDescription>
              </CardHeader>
              <CardContent>
                <Button disabled className="w-full">
                  <AlertTriangle className="mr-2 h-4 w-4" />
                  Start Breach Scan
                </Button>
              </CardContent>
            </Card>
            
            {/* Module 2: Social Media */}
            <Card className="relative overflow-hidden">
              <div className="absolute top-0 right-0 w-32 h-32 bg-blue-500/10 rounded-full -mr-16 -mt-16" />
              <CardHeader>
                <div className="flex items-center justify-between">
                  <Users className="h-8 w-8 text-blue-500" />
                  <Badge variant="secondary">Coming Soon</Badge>
                </div>
                <CardTitle>Social Media Exposure</CardTitle>
                <CardDescription>
                  Discover what personal information is publicly visible across social platforms
                </CardDescription>
              </CardHeader>
              <CardContent>
                <Button disabled className="w-full">
                  <Activity className="mr-2 h-4 w-4" />
                  Scan Social Media
                </Button>
              </CardContent>
            </Card>
            
            {/* Module 3: Image Search - ACTIVE */}
            <Card className="relative overflow-hidden border-green-500/50">
              <div className="absolute top-0 right-0 w-32 h-32 bg-green-500/10 rounded-full -mr-16 -mt-16" />
              <CardHeader>
                <div className="flex items-center justify-between">
                  <ImageIcon className="h-8 w-8 text-green-500" />
                  <Badge className="bg-green-500">Active</Badge>
                </div>
                <CardTitle>Image Prediction</CardTitle>
                <CardDescription>
                  Find where your images appear online using advanced face recognition
                </CardDescription>
              </CardHeader>
              <CardContent>
                <Button asChild className="w-full bg-green-600 hover:bg-green-700">
                  <Link href="/dashboard/image-search">
                    Search Images
                    <ArrowRight className="ml-2 h-4 w-4" />
                  </Link>
                </Button>
              </CardContent>
            </Card>
            
            {/* Module 4: Risk Scoring */}
            <Card className="relative overflow-hidden">
              <div className="absolute top-0 right-0 w-32 h-32 bg-purple-500/10 rounded-full -mr-16 -mt-16" />
              <CardHeader>
                <div className="flex items-center justify-between">
                  <TrendingUp className="h-8 w-8 text-purple-500" />
                  <Badge variant="secondary">Coming Soon</Badge>
                </div>
                <CardTitle>Risk Scoring</CardTitle>
                <CardDescription>
                  View your overall privacy exposure risk score and get actionable recommendations
                </CardDescription>
              </CardHeader>
              <CardContent>
                <Button disabled className="w-full">
                  <TrendingUp className="mr-2 h-4 w-4" />
                  View Risk Score
                </Button>
              </CardContent>
            </Card>
          </div>
        </div>
        
        {/* Getting Started */}
        <Card>
          <CardHeader>
            <CardTitle>Getting Started</CardTitle>
            <CardDescription>
              Follow these steps to protect your digital privacy
            </CardDescription>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="flex items-start space-x-4">
              <div className="flex h-8 w-8 items-center justify-center rounded-full bg-primary text-primary-foreground">
                1
              </div>
              <div>
                <h4 className="font-semibold">Upload Your Image</h4>
                <p className="text-sm text-muted-foreground">
                  Start with the Image Prediction module to see where your photos appear online
                </p>
              </div>
            </div>
            
            <div className="flex items-start space-x-4">
              <div className="flex h-8 w-8 items-center justify-center rounded-full bg-muted text-muted-foreground">
                2
              </div>
              <div>
                <h4 className="font-semibold text-muted-foreground">Check for Breaches (Coming Soon)</h4>
                <p className="text-sm text-muted-foreground">
                  Scan your email and phone for data breach exposures
                </p>
              </div>
            </div>
            
            <div className="flex items-start space-x-4">
              <div className="flex h-8 w-8 items-center justify-center rounded-full bg-muted text-muted-foreground">
                3
              </div>
              <div>
                <h4 className="font-semibold text-muted-foreground">Review Your Risk Score (Coming Soon)</h4>
                <p className="text-sm text-muted-foreground">
                  Get a comprehensive privacy risk assessment and recommendations
                </p>
              </div>
            </div>
          </CardContent>
        </Card>
      </div>
    </DashboardLayout>
  );
}
