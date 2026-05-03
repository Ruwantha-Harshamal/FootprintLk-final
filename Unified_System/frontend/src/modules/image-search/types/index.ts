// Image Search Module Types

export interface FaceMatch {
  face_id: number;
  similarity: number; // 0.0 - 1.0
  percentage: string; // e.g., "94.2%"
  detection_confidence: number;
  image_url: string;
  website_url: string;
  website_name: string;
  scraped_at: string;
}

export interface SearchResult {
  success: boolean;
  status: 'processing' | 'completed' | 'failed' | 'exposed' | 'safe';
  message?: string;
  matches: FaceMatch[];
  total_searched: number;
  processing_time_ms?: number;
}

export interface SearchHistory {
  searches: SearchResult[];
  totalSearches: number;
  lastSearchAt?: string;
}

export interface ImageUploadOptions {
  file: File;
  onProgress?: (progress: number) => void;
  onSuccess?: (result: SearchResult) => void;
  onError?: (error: Error) => void;
}

export interface ImageSearchFilters {
  minSimilarity?: number; // 0-100
  dateFrom?: string;
  dateTo?: string;
  websites?: string[];
  limit?: number;
}

export interface ImageSearchStats {
  totalSearches: number;
  totalMatches: number;
  averageSimilarity: number;
  mostSearchedDate: string;
  uniqueWebsites: number;
}
