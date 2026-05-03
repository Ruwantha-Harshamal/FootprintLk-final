"use client";

import { DashboardLayout } from '@/shared/components/layout/DashboardLayout';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Alert } from '@/components/ui/alert';
import { Badge } from '@/components/ui/badge';
import { TrendingUp, Construction } from 'lucide-react';

export default function RiskScoringPage() {
  return (
    <DashboardLayout>
      <div className="space-y-6">
        {/* Header */}
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-3xl font-bold tracking-tight flex items-center gap-3">
              <TrendingUp className="h-8 w-8 text-purple-500" />
              Risk Scoring
            </h1>
            <p className="text-muted-foreground">
              Your overall privacy exposure risk score and recommendations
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
              This feature will aggregate data from all modules to provide a unified privacy risk score
              and actionable recommendations based on PDPA compliance guidelines.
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
                <span className="text-sm">Overall risk score (0-100)</span>
              </div>
              <div className="flex items-center space-x-2">
                <div className="h-2 w-2 rounded-full bg-primary" />
                <span className="text-sm">Risk breakdown by category</span>
              </div>
              <div className="flex items-center space-x-2">
                <div className="h-2 w-2 rounded-full bg-primary" />
                <span className="text-sm">Historical risk tracking</span>
              </div>
              <div className="flex items-center space-x-2">
                <div className="h-2 w-2 rounded-full bg-primary" />
                <span className="text-sm">Actionable recommendations</span>
              </div>
              <div className="flex items-center space-x-2">
                <div className="h-2 w-2 rounded-full bg-primary" />
                <span className="text-sm">PDPA compliance guidance</span>
              </div>
            </CardContent>
          </Card>
          
          <Card>
            <CardHeader>
              <CardTitle>Risk Levels</CardTitle>
              <CardDescription>How risks are categorized</CardDescription>
            </CardHeader>
            <CardContent className="space-y-3">
              <div className="flex items-center justify-between p-2 rounded bg-green-500/10">
                <span className="text-sm font-medium">Low Risk</span>
                <Badge className="bg-green-500">0-25</Badge>
              </div>
              <div className="flex items-center justify-between p-2 rounded bg-yellow-500/10">
                <span className="text-sm font-medium">Medium Risk</span>
                <Badge className="bg-yellow-500">26-50</Badge>
              </div>
              <div className="flex items-center justify-between p-2 rounded bg-orange-500/10">
                <span className="text-sm font-medium">High Risk</span>
                <Badge className="bg-orange-500">51-75</Badge>
              </div>
              <div className="flex items-center justify-between p-2 rounded bg-red-500/10">
                <span className="text-sm font-medium">Critical Risk</span>
                <Badge className="bg-red-500">76-100</Badge>
              </div>
            </CardContent>
          </Card>
        </div>
        
        {/* Risk Factors */}
        <Card>
          <CardHeader>
            <CardTitle>Risk Calculation Factors</CardTitle>
            <CardDescription>How your risk score is determined</CardDescription>
          </CardHeader>
          <CardContent className="space-y-4">
            <div>
              <div className="flex items-center justify-between mb-2">
                <span className="text-sm font-medium">Data Breach Exposure</span>
                <Badge variant="destructive">High Weight</Badge>
              </div>
              <p className="text-xs text-muted-foreground">
                Plaintext passwords, recent breaches, number of exposures
              </p>
            </div>
            
            <div>
              <div className="flex items-center justify-between mb-2">
                <span className="text-sm font-medium">Social Media Exposure</span>
                <Badge variant="secondary">Medium Weight</Badge>
              </div>
              <p className="text-xs text-muted-foreground">
                Public personal info, cross-platform correlation, sensitive data visibility
              </p>
            </div>
            
            <div>
              <div className="flex items-center justify-between mb-2">
                <span className="text-sm font-medium">Image Reuse</span>
                <Badge variant="destructive">High Weight</Badge>
              </div>
              <p className="text-xs text-muted-foreground">
                Unauthorized use, impersonation risk, number of occurrences
              </p>
            </div>
            
            <div>
              <div className="flex items-center justify-between mb-2">
                <span className="text-sm font-medium">Temporal Factors</span>
                <Badge variant="secondary">Medium Weight</Badge>
              </div>
              <p className="text-xs text-muted-foreground">
                Breach recency, exposure duration, data freshness
              </p>
            </div>
          </CardContent>
        </Card>
      </div>
    </DashboardLayout>
  );
}
