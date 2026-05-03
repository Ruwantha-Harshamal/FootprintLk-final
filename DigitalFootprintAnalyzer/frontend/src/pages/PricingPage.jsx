// =============================================================================
// PRICING PAGE
// =============================================================================

import React from 'react';
import { Link } from 'react-router-dom';

function PricingPage() {
  return (
    <div className="min-h-screen bg-slate-50 py-16">
      <div className="max-w-5xl mx-auto px-6">

        {/* Header */}
        <div className="text-center mb-14">
          <h1 className="text-4xl font-bold text-slate-900 mb-4">Simple, Transparent Pricing</h1>
          <p className="text-lg text-slate-600 max-w-xl mx-auto">
            Start for free. Upgrade when you need deeper analysis.
          </p>
        </div>

        {/* Plans */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-8">

          {/* Free */}
          <div className="bg-white rounded-2xl border border-slate-200 shadow-sm p-8 flex flex-col">
            <div className="mb-6">
              <h2 className="text-lg font-bold text-slate-900 mb-1">Free</h2>
              <p className="text-slate-500 text-sm">For personal use</p>
            </div>
            <div className="mb-6">
              <span className="text-4xl font-bold text-slate-900">$0</span>
              <span className="text-slate-500 text-sm ml-1">/ month</span>
            </div>
            <ul className="space-y-3 text-sm text-slate-600 flex-1 mb-8">
              {['5 scans per day', 'One platform search', 'Basic PII report', 'Risk scoring'].map(f => (
                <li key={f} className="flex items-center gap-2">
                  <svg className="w-4 h-4 text-green-500 flex-shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" />
                  </svg>
                  {f}
                </li>
              ))}
            </ul>
            <Link to="/analyze" className="block text-center px-4 py-2.5 rounded-xl border border-blue-600 text-blue-600 text-sm font-medium hover:bg-blue-50 transition-colors">
              Get Started Free
            </Link>
          </div>

          {/* Pro — highlighted */}
          <div className="bg-blue-600 rounded-2xl shadow-lg shadow-blue-600/20 p-8 flex flex-col relative">
            <span className="absolute -top-3.5 left-1/2 -translate-x-1/2 bg-blue-800 text-white text-xs font-semibold px-3 py-1 rounded-full">Most Popular</span>
            <div className="mb-6">
              <h2 className="text-lg font-bold text-white mb-1">Pro</h2>
              <p className="text-blue-200 text-sm">For individuals &amp; freelancers</p>
            </div>
            <div className="mb-6">
              <span className="text-4xl font-bold text-white">$12</span>
              <span className="text-blue-200 text-sm ml-1">/ month</span>
            </div>
            <ul className="space-y-3 text-sm text-blue-100 flex-1 mb-8">
              {['Unlimited scans', 'All platforms', 'Full PII deep-scan', 'Impersonation detection', 'PDF export', 'Priority support'].map(f => (
                <li key={f} className="flex items-center gap-2">
                  <svg className="w-4 h-4 text-blue-300 flex-shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" />
                  </svg>
                  {f}
                </li>
              ))}
            </ul>
            <Link to="/analyze" className="block text-center px-4 py-2.5 rounded-xl bg-white text-blue-600 text-sm font-semibold hover:bg-blue-50 transition-colors">
              Get Started
            </Link>
          </div>

          {/* Enterprise */}
          <div className="bg-white rounded-2xl border border-slate-200 shadow-sm p-8 flex flex-col">
            <div className="mb-6">
              <h2 className="text-lg font-bold text-slate-900 mb-1">Enterprise</h2>
              <p className="text-slate-500 text-sm">For teams &amp; organizations</p>
            </div>
            <div className="mb-6">
              <span className="text-4xl font-bold text-slate-900">Custom</span>
            </div>
            <ul className="space-y-3 text-sm text-slate-600 flex-1 mb-8">
              {['Everything in Pro', 'Team accounts', 'API access', 'Custom integrations', 'Dedicated support', 'SLA guarantee'].map(f => (
                <li key={f} className="flex items-center gap-2">
                  <svg className="w-4 h-4 text-green-500 flex-shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" />
                  </svg>
                  {f}
                </li>
              ))}
            </ul>
            <a href="mailto:hello@footprintlk.com" className="block text-center px-4 py-2.5 rounded-xl border border-slate-300 text-slate-700 text-sm font-medium hover:bg-slate-50 transition-colors">
              Contact Us
            </a>
          </div>

        </div>
      </div>
    </div>
  );
}

export default PricingPage;
