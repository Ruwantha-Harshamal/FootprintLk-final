export const apiConfig = {
  baseURL: process.env.NEXT_PUBLIC_API_URL || "", // Empty for relative calls via Nginx
  timeout: 120000,
  
  endpoints: {
    // Authentication (MERN Service on port 8005)
    auth: {
      login: "/api/auth/login",
      register: "/api/auth/register",
      logout: "/api/auth/logout",
      refresh: "/api/auth/refresh",
      me: "/api/auth/me",
    },
    
    // Service 3: Face Detection
    imageSearch: {
      upload: "/api/face/api/upload",
      history: "/api/face/api/history",
      result: (id: string) => `/api/face/api/result/${id}`,
      delete: (id: string) => `/api/face/api/result/${id}`,
      stats: "/api/face/api/stats",
      compare: (id: string, matchId: string) => `/api/face/api/search/${id}/compare/${matchId}`,
    },
    
    // Service 4: Privacy Risk (Breach Detection)
    breach: {
      search: "/api/risk/api/search",
      history: "/api/risk/api/history",
    },
    
    // Service 2: Digital Footprint Analyzer (Social Media)
    social: {
      scan: "/api/dfa/api/osint/analyze",
      profiles: "/api/dfa/api/analyze-selected-profiles",
    },
    
    // Service 5: Privacy Compliance Advisor
    advisor: {
      analyze: "/api/advisor/analyze",
    },
  },
} as const;

export type ApiConfig = typeof apiConfig;
