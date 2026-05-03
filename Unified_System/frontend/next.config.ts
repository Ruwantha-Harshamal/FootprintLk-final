import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  typescript: {
    // During builds, we'll ignore type errors for now
    // You can remove this once all backend integrations are complete
    ignoreBuildErrors: true,
  },
  turbopack: {
    root: ".",
  },
  transpilePackages: ['lucide-react'],
  experimental: {
  },
  async rewrites() {
    return [
      {
        source: '/api/auth/:path*',
        destination: 'http://localhost:8005/api/auth/:path*',
      },
      {
        source: '/api/footprint/:path*',
        destination: 'http://localhost:8001/:path*',
      },
      {
        source: '/api/dfa/:path*',
        destination: 'http://localhost:8002/:path*',
      },
      {
        source: '/api/face/:path*',
        destination: 'http://localhost:8003/:path*',
      },
      {
        source: '/api/risk/:path*',
        destination: 'http://localhost:8004/:path*',
      },
      {
        source: '/api/advisor/:path*',
        destination: 'http://localhost:8006/:path*',
      },
    ];
  },
  async redirects() {

    return [
      {
        source: '/',
        destination: '/dashboard',
        permanent: true,
      },
    ];
  },
};

export default nextConfig;
