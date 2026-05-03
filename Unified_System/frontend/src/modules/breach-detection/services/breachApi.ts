import apiClient from '@/shared/services/api';
import { apiConfig } from '@/config/api.config';

export interface BreachSearchRequest {
  email?: string;
  username?: string;
  phone?: string;
}

export interface BreachResult {
  total_breaches: number;
  exposed_data_types: string[];
  summary: {
    total_breaches: number;
    unique_data_types: number;
    overall_risk_score: number;
    risk_level: string;
  };
  recommendations: string[];
  timeline: Array<{
    name: string;
    description: string;
    date: string;
    risk_score: number;
    affected_accounts: number;
    data_classes: string[];
  }>;
  breaches_found: any[];
}

export interface CrawlerStatus {
  running: boolean;
  progress: number;
  status_message: string;
  last_run: string | null;
  breaches_collected: number;
}

export interface BreachStats {
  total_breaches: number;
  total_searches: number;
  total_breached_accounts: number;
  unique_data_classes: number;
  average_risk: number;
  risk_distribution: Record<string, number>;
  data_class_counts: Record<string, number>;
  top_breaches: Array<{
    name: string;
    breach_date: string;
    pwn_count: number;
    risk_score: number;
    data_classes: string[];
  }>;
  database_file: string;
  last_updated: string;
}

export const breachApi = {
  /**
   * Search for personal breaches
   */
  search: async (data: BreachSearchRequest): Promise<BreachResult> => {
    const response = await apiClient.post(apiConfig.endpoints.breach.search, data);
    return response.data;
  },

  /**
   * Get breach statistics
   */
  getStats: async (): Promise<BreachStats> => {
    const response = await apiClient.get('/api/risk/api/statistics');
    return response.data;
  },

  /**
   * Bulk upload Excel for analysis
   */
  bulkUpload: async (file: File) => {
    const formData = new FormData();
    formData.append('file', file);
    const response = await apiClient.post('/api/risk/api/bulk-upload', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
    return response.data;
  },

  /**
   * Run the data crawler
   */
  runCrawler: async () => {
    const response = await apiClient.post('/api/risk/api/run-crawler');
    return response.data;
  },

  /**
   * Get current crawler status
   */
  getCrawlerStatus: async (): Promise<CrawlerStatus> => {
    const response = await apiClient.get('/api/risk/api/crawler-status');
    return response.data;
  }
};

