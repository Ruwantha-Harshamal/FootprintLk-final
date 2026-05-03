"use client";

import { useState, useEffect } from 'react';
import { DashboardLayout } from '@/shared/components/layout/DashboardLayout';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { Image as ImageIcon, Upload, History, BarChart3 } from 'lucide-react';

// Module components
import { ImageUploader } from '@/modules/image-search/components/ImageUploader';
import { SearchResults } from '@/modules/image-search/components/SearchResults';
import { SearchHistory } from '@/modules/image-search/components/SearchHistory';
import { ImagePreview } from '@/modules/image-search/components/ImagePreview';

// Module hooks
import { useImageUpload } from '@/modules/image-search/hooks/useImageUpload';
import { useImageSearch } from '@/modules/image-search/hooks/useImageSearch';

export default function ImageSearchPage() {
  const [activeTab, setActiveTab] = useState('upload');

  // Upload hook
  const {
    uploadImage,
    isUploading,
    uploadProgress,
    error: uploadError,
    resetUpload,
  } = useImageUpload();

  // Search hook
  const {
    searchHistory,
    currentResult,
    stats,
    isLoading,
    fetchHistory,
    fetchResult,
    fetchStats,
    deleteResult,
    setCurrentResult,
  } = useImageSearch();

  // Load initial data
  useEffect(() => {
    fetchHistory();
    fetchStats();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  // Handle image upload
  const handleUpload = async (file: File) => {
    const result = await uploadImage(file);
    if (result) {
      setCurrentResult(result);
      setActiveTab('results');
      // Refresh history
      fetchHistory();
      fetchStats();
    }
  };

  // Handle view from history
  const handleViewHistory = async (searchId: string) => {
    await fetchResult(searchId);
    setActiveTab('results');
  };

  // Handle delete from history
  const handleDeleteHistory = async (searchId: string) => {
    if (confirm('Are you sure you want to delete this search result?')) {
      await deleteResult(searchId);
      fetchStats();
    }
  };

  // Handle new search
  const handleNewSearch = () => {
    setCurrentResult(null);
    resetUpload();
    setActiveTab('upload');
  };

  return (
    <DashboardLayout>
      <div className="space-y-6">
        {/* Header */}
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

        {/* Stats Cards */}
        {stats && (
          <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
            <Card>
              <CardHeader className="pb-3">
                <CardDescription>Total Searches</CardDescription>
                <CardTitle className="text-3xl">{stats.totalSearches}</CardTitle>
              </CardHeader>
            </Card>
            <Card>
              <CardHeader className="pb-3">
                <CardDescription>Total Matches</CardDescription>
                <CardTitle className="text-3xl">{stats.totalMatches}</CardTitle>
              </CardHeader>
            </Card>
            <Card>
              <CardHeader className="pb-3">
                <CardDescription>Avg Similarity</CardDescription>
                <CardTitle className="text-3xl">{stats.averageSimilarity.toFixed(1)}%</CardTitle>
              </CardHeader>
            </Card>
            <Card>
              <CardHeader className="pb-3">
                <CardDescription>Unique Websites</CardDescription>
                <CardTitle className="text-3xl">{stats.uniqueWebsites}</CardTitle>
              </CardHeader>
            </Card>
          </div>
        )}

        {/* Main Content */}
        <Tabs value={activeTab} onValueChange={setActiveTab}>
          <TabsList className="grid w-full grid-cols-3">
            <TabsTrigger value="upload">
              <Upload className="mr-2 h-4 w-4" />
              Upload
            </TabsTrigger>
            <TabsTrigger value="results" disabled={!currentResult}>
              <BarChart3 className="mr-2 h-4 w-4" />
              Results
            </TabsTrigger>
            <TabsTrigger value="history">
              <History className="mr-2 h-4 w-4" />
              History
            </TabsTrigger>
          </TabsList>

          {/* Upload Tab */}
          <TabsContent value="upload" className="space-y-6">
            <Card>
              <CardHeader>
                <CardTitle>Upload Your Image</CardTitle>
                <CardDescription>
                  Upload a photo to search for similar faces across the web
                </CardDescription>
              </CardHeader>
              <CardContent>
                <ImageUploader
                  onUpload={handleUpload}
                  isUploading={isUploading}
                  uploadProgress={uploadProgress}
                  error={uploadError}
                />
              </CardContent>
            </Card>

            {/* How it works */}
            <Card>
              <CardHeader>
                <CardTitle>How It Works</CardTitle>
              </CardHeader>
              <CardContent className="space-y-3 text-sm text-muted-foreground">
                <div className="flex gap-3">
                  <div className="flex-shrink-0 w-6 h-6 rounded-full bg-primary/20 text-primary flex items-center justify-center font-bold">
                    1
                  </div>
                  <div>
                    <p className="font-medium text-foreground">Upload Your Photo</p>
                    <p>Select a clear photo with visible faces</p>
                  </div>
                </div>
                <div className="flex gap-3">
                  <div className="flex-shrink-0 w-6 h-6 rounded-full bg-primary/20 text-primary flex items-center justify-center font-bold">
                    2
                  </div>
                  <div>
                    <p className="font-medium text-foreground">Face Detection</p>
                    <p>Our AI detects and extracts faces from your image</p>
                  </div>
                </div>
                <div className="flex gap-3">
                  <div className="flex-shrink-0 w-6 h-6 rounded-full bg-primary/20 text-primary flex items-center justify-center font-bold">
                    3
                  </div>
                  <div>
                    <p className="font-medium text-foreground">Similarity Search</p>
                    <p>We search our database using advanced face recognition (FAISS + FaceNet)</p>
                  </div>
                </div>
                <div className="flex gap-3">
                  <div className="flex-shrink-0 w-6 h-6 rounded-full bg-primary/20 text-primary flex items-center justify-center font-bold">
                    4
                  </div>
                  <div>
                    <p className="font-medium text-foreground">Get Results</p>
                    <p>View matches with similarity scores and source websites</p>
                  </div>
                </div>
              </CardContent>
            </Card>
          </TabsContent>

          {/* Results Tab */}
          <TabsContent value="results" className="space-y-6">
            {currentResult && (
              <>
                {/* Image Preview */}
                <ImagePreview
                  imageUrl={currentResult.uploadedImage}
                  facesDetected={currentResult.facesDetected}
                  uploadedAt={currentResult.uploadedAt}
                  onClose={handleNewSearch}
                />

                {/* Search Results */}
                <SearchResults result={currentResult} />

                {/* New Search Button */}
                <div className="flex justify-center">
                  <Button size="lg" onClick={handleNewSearch}>
                    <Upload className="mr-2 h-4 w-4" />
                    Upload New Image
                  </Button>
                </div>
              </>
            )}
          </TabsContent>

          {/* History Tab */}
          <TabsContent value="history">
            {searchHistory && (
              <SearchHistory
                history={searchHistory}
                onView={handleViewHistory}
                onDelete={handleDeleteHistory}
                isLoading={isLoading}
              />
            )}
          </TabsContent>
        </Tabs>
      </div>
    </DashboardLayout>
  );
}
