import apiClient from '@/shared/services/api';
import { apiConfig } from '@/config/api.config';

export interface ScanRequest {
  identifier: string;
  identifier_type?: 'username' | 'email' | 'phone' | 'name';
  use_search?: boolean;
  platforms?: string[];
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
   * Start a digital footprint scan
   */
  startScan: async (data: ScanRequest): Promise<DfaAnalyzeResponse> => {
    // OSINT scans take time (scraping/dorking), so we increase the timeout to 120s
    return await apiClient.post(apiConfig.endpoints.social.scan, data, { timeout: 120000 });
  },

  /**
   * Get health status of the DFA service
   */
  getHealth: async () => {
    const response = await apiClient.get('/api/dfa/api/health');
    return response.data;
  }
};
