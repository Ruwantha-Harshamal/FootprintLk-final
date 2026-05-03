import apiClient from '@/shared/services/api';
import { apiConfig } from '@/config/api.config';

export interface ScanRequest {
  identifier: string;
  identifier_type?: 'username' | 'email' | 'phone' | 'name';
  use_search?: boolean;
  platforms?: string[];
}

export interface PlatformSearchRequest {
  identifier: string;
  identifier_type?: string;
  platforms?: string[];
  max_results_per_platform?: number;
}

export interface PlatformSearchResponse {
  success: boolean;
  search_id: string;
  identifier: string;
  transliterated_identifier?: string;
  transliteration_variants?: string[];
  identifier_type: string;
  total_profiles_found: number;
  platform_results: Record<string, any[]>;
  platforms_searched: string[];
  platforms_failed: Record<string, string>;
}

export interface AnalyzeSelectedRequest {
  search_id: string;
  selected_profile_ids: string[];
  analysis_options: {
    scrape_posts?: boolean;
    max_posts?: number;
    detect_impersonations?: boolean;
    extract_pii?: boolean;
    generate_report?: boolean;
  };
  // Fallback for stateless backends
  platform_results?: any;
  identifier?: string;
}

export interface DfaAnalyzeResponse {
  input: string;
  identifier_type: string;
  exposed_pii: Array<{
    type: string;
    value: string;
    platform: string;
    source_url: string;
    risk_level: string;
  }>;
  possible_impersonations: Array<{
    name: string;
    platform: string;
    similarity_score: number;
    profile_url: string;
  }>;
  platform_results: Record<string, {
    success: boolean;
    url: string;
    username?: string;
    name?: string;
    [key: string]: any;
  }>;
  overall_risk: string;
  risk_summary: Record<string, number>;
  processing_time_ms: number;
  // Legacy fields for compatibility if needed
  platform_urls?: Record<string, { name: string; url: string; icon: string }>;
  risk_score?: number;
  risk_level?: string;
  recommendations?: string[];
  extracted_pii?: any;
  ner_entities?: any;
}

export const socialMediaApi = {
  /**
   * Start a digital footprint scan (Legacy / One-phase)
   */
  startScan: async (data: ScanRequest): Promise<DfaAnalyzeResponse> => {
    return await apiClient.post(apiConfig.endpoints.social.scan, data, { timeout: 120000 });
  },

  /**
   * Phase 1: Search platforms for candidate profiles
   */
  searchPlatforms: async (data: PlatformSearchRequest) => {
    const response = await apiClient.post('/api/dfa/api/platform-search', data, { timeout: 60000 });
    return response.data || response;
  },

  /**
   * Phase 2: Analyze selected profiles in depth
   */
  analyzeSelected: async (data: AnalyzeSelectedRequest) => {
    const response = await apiClient.post('/api/dfa/api/analyze-selected-profiles', data, { timeout: 180000 });
    return response.data || response;
  },

  /**
   * Get health status of the DFA service
   */
  getHealth: async () => {
    const response = await apiClient.get('/api/dfa/api/health');
    return response.data;
  }
};
