"use client";

import { DashboardLayout } from '@/shared/components/layout/DashboardLayout';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { Image as ImageIcon } from 'lucide-react';

export default function ImageSearchPage() {
  return (
    <DashboardLayout>
      <div className="space-y-6">
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-3xl font-bold tracking-tight flex items-center gap-3">
              <ImageIcon className="h-8 w-8 text-green-500" />
              Image Prediction
            </h1>
            <p className="text-muted-foreground">
              Find where your images appear online using face recognition
            </p>
          </div>
          <Badge className="text-lg px-4 py-2 bg-green-600">
            Active
          </Badge>
        </div>

        <Card>
          <CardHeader>
            <CardTitle>Image Search Module</CardTitle>
            <CardDescription>
              Module is loading... This is a simplified version for testing.
            </CardDescription>
          </CardHeader>
          <CardContent>
            <p className="text-sm text-muted-foreground">
              The complete module with upload, results, and history will load once all dependencies are resolved.
            </p>
          </CardContent>
        </Card>
      </div>
    </DashboardLayout>
  );
}
