import React, { useState, useEffect, useCallback } from 'react';

const API_BASE = '/api/sessions';

const PLATFORM_CONFIG = {
  instagram: {
    label: 'Instagram',
    color: 'from-pink-500 to-purple-600',
    icon: '📷',
    loginField: 'username',
    loginPlaceholder: 'Username or email',
    note: 'Use a dedicated account. Sessions expire after 30 days.',
  },
  facebook: {
    label: 'Facebook',
    color: 'from-blue-600 to-blue-700',
    icon: '📘',
    loginField: 'email',
    loginPlaceholder: 'Email or phone',
    note: 'Facebook may require checkpoint verification. Use cookie upload if login fails.',
  },
  linkedin: {
    label: 'LinkedIn',
    color: 'from-blue-700 to-blue-900',
    icon: '💼',
    loginField: 'email',
    loginPlaceholder: 'Email',
    note: 'LinkedIn enforces strict bot detection. Cookie upload is recommended.',
  },
};

const SessionManagementPage = () => {
  const [sessions, setSessions] = useState({});
  const [platforms] = useState(['instagram', 'facebook', 'linkedin']);
  const [loading, setLoading] = useState(true);
  const [fetchError, setFetchError] = useState('');

  // Per-platform UI state
  const [activeTab, setActiveTab] = useState({}); // 'login' | 'cookies' | null
  const [credentials, setCredentials] = useState({});
  const [cookieText, setCookieText] = useState({});
  const [actionLoading, setActionLoading] = useState({}); // platform → 'login' | 'cookies' | 'delete' | null
  const [actionResult, setActionResult] = useState({}); // platform → { type: 'success'|'error', message }

  // ─────────────────────────────────────────────────────────────────
  // Fetch session statuses
  // ─────────────────────────────────────────────────────────────────
  const fetchSessions = useCallback(async () => {
    try {
      const res = await fetch(API_BASE);
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      const data = await res.json();
      setSessions(data.sessions || {});
      setFetchError('');
    } catch (err) {
      console.error('Failed to fetch sessions:', err);
      setFetchError('Could not reach session API. Is the backend running?');
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchSessions();
    const interval = setInterval(fetchSessions, 30000);
    return () => clearInterval(interval);
  }, [fetchSessions]);

  // ─────────────────────────────────────────────────────────────────
  // Credential login
  // ─────────────────────────────────────────────────────────────────
  const handleLogin = async (platform) => {
    const creds = credentials[platform] || {};
    if (!creds.email || !creds.password) {
      setActionResult({ ...actionResult, [platform]: { type: 'error', message: 'Please enter both email/username and password.' } });
      return;
    }

    setActionLoading({ ...actionLoading, [platform]: 'login' });
    setActionResult({ ...actionResult, [platform]: null });

    try {
      const res = await fetch(`${API_BASE}/${platform}/login`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ email: creds.email, password: creds.password }),
      });
      const data = await res.json();

      if (res.ok && data.status === 'success') {
        setActionResult({ ...actionResult, [platform]: { type: 'success', message: data.message } });
        setCredentials({ ...credentials, [platform]: {} });
        setActiveTab({ ...activeTab, [platform]: null });
        await fetchSessions();
      } else {
        const msg = data.message || data.detail || 'Login failed';
        const suggestion = data.suggestion || '';
        setActionResult({ ...actionResult, [platform]: { type: 'error', message: `${msg}${suggestion ? ' — ' + suggestion : ''}` } });
      }
    } catch (err) {
      setActionResult({ ...actionResult, [platform]: { type: 'error', message: `Network error: ${err.message}` } });
    } finally {
      setActionLoading({ ...actionLoading, [platform]: null });
    }
  };

  // ─────────────────────────────────────────────────────────────────
  // Cookie upload
  // ─────────────────────────────────────────────────────────────────
  const handleCookieUpload = async (platform) => {
    const raw = (cookieText[platform] || '').trim();
    if (!raw) {
      setActionResult({ ...actionResult, [platform]: { type: 'error', message: 'Please paste your cookies JSON.' } });
      return;
    }

    let parsed;
    try {
      parsed = JSON.parse(raw);
      if (!Array.isArray(parsed)) throw new Error('Expected a JSON array');
    } catch (e) {
      setActionResult({ ...actionResult, [platform]: { type: 'error', message: `Invalid JSON: ${e.message}` } });
      return;
    }

    setActionLoading({ ...actionLoading, [platform]: 'cookies' });
    setActionResult({ ...actionResult, [platform]: null });

    try {
      const res = await fetch(`${API_BASE}/${platform}/upload-cookies`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ cookies: parsed }),
      });
      const data = await res.json();

      if (res.ok && data.status === 'success') {
        setActionResult({ ...actionResult, [platform]: { type: 'success', message: `${data.message} (${data.cookies_count} cookies)` } });
        setCookieText({ ...cookieText, [platform]: '' });
        setActiveTab({ ...activeTab, [platform]: null });
        await fetchSessions();
      } else {
        setActionResult({ ...actionResult, [platform]: { type: 'error', message: data.detail || data.message || 'Upload failed' } });
      }
    } catch (err) {
      setActionResult({ ...actionResult, [platform]: { type: 'error', message: `Network error: ${err.message}` } });
    } finally {
      setActionLoading({ ...actionLoading, [platform]: null });
    }
  };

  // ─────────────────────────────────────────────────────────────────
  // Delete session
  // ─────────────────────────────────────────────────────────────────
  const handleDelete = async (platform) => {
    if (!window.confirm(`Delete the ${platform} session? This cannot be undone.`)) return;

    setActionLoading({ ...actionLoading, [platform]: 'delete' });
    setActionResult({ ...actionResult, [platform]: null });

    try {
      const res = await fetch(`${API_BASE}/${platform}`, { method: 'DELETE' });
      const data = await res.json();

      if (res.ok && data.status === 'success') {
        setActionResult({ ...actionResult, [platform]: { type: 'success', message: data.message } });
        await fetchSessions();
      } else {
        setActionResult({ ...actionResult, [platform]: { type: 'error', message: data.detail || 'Delete failed' } });
      }
    } catch (err) {
      setActionResult({ ...actionResult, [platform]: { type: 'error', message: `Network error: ${err.message}` } });
    } finally {
      setActionLoading({ ...actionLoading, [platform]: null });
    }
  };

  // ─────────────────────────────────────────────────────────────────
  // Helpers
  // ─────────────────────────────────────────────────────────────────
  const getStatusBadge = (session) => {
    if (!session || !session.exists) {
      return <span className="px-3 py-1 bg-red-100 text-red-800 rounded-full text-xs font-semibold">Not Configured</span>;
    }
    if (!session.valid) {
      return <span className="px-3 py-1 bg-orange-100 text-orange-800 rounded-full text-xs font-semibold">Expired</span>;
    }
    return <span className="px-3 py-1 bg-green-100 text-green-800 rounded-full text-xs font-semibold">Active</span>;
  };

  const getSessionSummary = (session) => {
    if (!session || !session.exists) return 'No session configured';
    if (session.valid) return `Valid — expires in ${session.expires_in_days} days`;
    return `Expired ${Math.abs(session.expires_in_days || 0)} days ago`;
  };

  const toggleTab = (platform, tab) => {
    setActiveTab((prev) => ({ ...prev, [platform]: prev[platform] === tab ? null : tab }));
    setActionResult((prev) => ({ ...prev, [platform]: null }));
  };

  // ─────────────────────────────────────────────────────────────────
  // RENDER
  // ─────────────────────────────────────────────────────────────────
  if (loading) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center">
          <div className="animate-spin h-10 w-10 border-4 border-blue-500 border-t-transparent rounded-full mx-auto mb-4"></div>
          <p className="text-gray-600">Loading session statuses...</p>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-50 py-8 px-4">
      <div className="max-w-5xl mx-auto">

        {/* Header */}
        <div className="mb-8">
          <h1 className="text-3xl font-bold text-gray-900 mb-1">Session Management</h1>
          <p className="text-gray-500">
            Manage authentication sessions for social media platforms. Active sessions enable profile discovery and deep analysis.
          </p>
        </div>

        {/* Global error */}
        {fetchError && (
          <div className="bg-red-50 border border-red-200 text-red-800 rounded-lg p-4 mb-6">
            <strong>Error:</strong> {fetchError}
          </div>
        )}

        {/* How-to banner */}
        <div className="bg-blue-50 border-l-4 border-blue-500 p-4 mb-8 rounded-r-lg">
          <p className="text-blue-900 text-sm">
            <strong>Two ways to set up a session:</strong>
          </p>
          <ul className="list-disc list-inside text-blue-800 text-sm mt-1 space-y-1">
            <li><strong>Automated Login</strong> — Enter your credentials and the system logs in headlessly inside the container.</li>
            <li><strong>Cookie Upload</strong> — Log in from your own browser, export cookies as JSON (e.g. via <em>Cookie-Editor</em> extension), and paste them here.</li>
          </ul>
        </div>

        {/* Platform Cards */}
        <div className="space-y-6">
          {platforms.map((platform) => {
            const cfg = PLATFORM_CONFIG[platform];
            const session = sessions[platform];
            const result = actionResult[platform];
            const busy = actionLoading[platform];
            const tab = activeTab[platform];
            const creds = credentials[platform] || {};

            return (
              <div key={platform} className="bg-white rounded-xl shadow-md overflow-hidden">

                {/* Card header */}
                <div className={`bg-gradient-to-r ${cfg.color} px-6 py-4 flex items-center justify-between`}>
                  <div className="flex items-center gap-3">
                    <span className="text-2xl">{cfg.icon}</span>
                    <h2 className="text-xl font-bold text-white">{cfg.label}</h2>
                  </div>
                  {getStatusBadge(session)}
                </div>

                {/* Card body */}
                <div className="p-6">

                  {/* Status row */}
                  <div className="flex flex-wrap items-center justify-between gap-4 mb-4">
                    <p className="text-gray-600 text-sm">{getSessionSummary(session)}</p>

                    {session && session.valid && session.age_days != null && (
                      <span className="text-xs text-blue-700 bg-blue-50 px-3 py-1 rounded-full">
                        Session age: {session.age_days} days
                      </span>
                    )}
                  </div>

                  {/* Action result */}
                  {result && (
                    <div className={`mb-4 p-3 rounded-lg text-sm ${
                      result.type === 'success' ? 'bg-green-50 text-green-800 border border-green-200' : 'bg-red-50 text-red-800 border border-red-200'
                    }`}>
                      {result.type === 'success' ? '✅ ' : '❌ '}{result.message}
                    </div>
                  )}

                  {/* Action buttons row */}
                  <div className="flex flex-wrap gap-3 mb-2">
                    <button
                      onClick={() => toggleTab(platform, 'login')}
                      className={`px-4 py-2 rounded-lg text-sm font-medium transition-all ${
                        tab === 'login'
                          ? 'bg-blue-600 text-white'
                          : 'bg-blue-50 text-blue-700 hover:bg-blue-100 border border-blue-200'
                      }`}
                    >
                      🔑 Login with Credentials
                    </button>

                    <button
                      onClick={() => toggleTab(platform, 'cookies')}
                      className={`px-4 py-2 rounded-lg text-sm font-medium transition-all ${
                        tab === 'cookies'
                          ? 'bg-blue-600 text-white'
                          : 'bg-blue-50 text-blue-700 hover:bg-blue-100 border border-blue-200'
                      }`}
                    >
                      🍪 Upload Cookies
                    </button>

                    {session && session.exists && (
                      <button
                        onClick={() => handleDelete(platform)}
                        disabled={!!busy}
                        className={`ml-auto px-4 py-2 rounded-lg text-sm font-medium transition-all ${
                          busy ? 'bg-gray-200 text-gray-500 cursor-not-allowed' : 'bg-red-50 text-red-700 hover:bg-red-100 border border-red-200'
                        }`}
                      >
                        {busy === 'delete' ? 'Deleting...' : '🗑 Delete Session'}
                      </button>
                    )}
                  </div>

                  {/* ── Login form ── */}
                  {tab === 'login' && (
                    <div className="mt-4 p-4 bg-gray-50 rounded-lg border border-gray-200">
                      <p className="text-xs text-gray-500 mb-3">
                        Credentials are used once for headless login and are <strong>never stored</strong>.
                      </p>
                      <div className="flex flex-col sm:flex-row gap-3">
                        <input
                          type="text"
                          placeholder={cfg.loginPlaceholder}
                          value={creds.email || ''}
                          onChange={(e) => setCredentials({ ...credentials, [platform]: { ...creds, email: e.target.value } })}
                          className="flex-1 px-3 py-2 border border-gray-300 rounded-lg text-sm focus:ring-2 focus:ring-blue-400 focus:border-blue-400 outline-none"
                        />
                        <input
                          type="password"
                          placeholder="Password"
                          value={creds.password || ''}
                          onChange={(e) => setCredentials({ ...credentials, [platform]: { ...creds, password: e.target.value } })}
                          className="flex-1 px-3 py-2 border border-gray-300 rounded-lg text-sm focus:ring-2 focus:ring-blue-400 focus:border-blue-400 outline-none"
                        />
                        <button
                          onClick={() => handleLogin(platform)}
                          disabled={!!busy}
                          className={`px-5 py-2 rounded-lg text-sm font-semibold transition-all ${
                            busy ? 'bg-gray-300 text-gray-500 cursor-not-allowed' : 'bg-blue-600 hover:bg-blue-700 text-white'
                          }`}
                        >
                          {busy === 'login' ? (
                            <span className="flex items-center gap-2">
                              <span className="animate-spin h-4 w-4 border-2 border-white border-t-transparent rounded-full inline-block"></span>
                              Logging in...
                            </span>
                          ) : 'Login'}
                        </button>
                      </div>
                      <p className="text-xs text-amber-700 mt-2">
                        ⚠️ May fail if the platform requires CAPTCHA or 2FA. In that case, use the Cookie Upload method.
                      </p>
                    </div>
                  )}

                  {/* ── Cookie upload form ── */}
                  {tab === 'cookies' && (
                    <div className="mt-4 p-4 bg-gray-50 rounded-lg border border-gray-200">
                      <p className="text-xs text-gray-500 mb-2">
                        <strong>Steps:</strong> 1) Log into {cfg.label} in your browser &nbsp;
                        2) Install the <em>Cookie-Editor</em> browser extension &nbsp;
                        3) Click the extension icon → <em>Export → JSON</em> &nbsp;
                        4) Paste below
                      </p>
                      <textarea
                        rows={5}
                        placeholder='Paste exported cookies here as a JSON array, e.g. [{"name":"sessionid","value":"...","domain":".instagram.com",...}]'
                        value={cookieText[platform] || ''}
                        onChange={(e) => setCookieText({ ...cookieText, [platform]: e.target.value })}
                        className="w-full px-3 py-2 border border-gray-300 rounded-lg text-xs font-mono focus:ring-2 focus:ring-blue-400 focus:border-blue-400 outline-none resize-y"
                      />
                      <div className="flex justify-end mt-2">
                        <button
                          onClick={() => handleCookieUpload(platform)}
                          disabled={!!busy}
                          className={`px-5 py-2 rounded-lg text-sm font-semibold transition-all ${
                            busy ? 'bg-gray-300 text-gray-500 cursor-not-allowed' : 'bg-green-600 hover:bg-green-700 text-white'
                          }`}
                        >
                          {busy === 'cookies' ? (
                            <span className="flex items-center gap-2">
                              <span className="animate-spin h-4 w-4 border-2 border-white border-t-transparent rounded-full inline-block"></span>
                              Uploading...
                            </span>
                          ) : '⬆ Upload Cookies'}
                        </button>
                      </div>
                    </div>
                  )}

                  {/* Platform note */}
                  <p className="text-xs text-gray-400 mt-3 italic">{cfg.note}</p>
                </div>
              </div>
            );
          })}
        </div>

        {/* Footer */}
        <div className="mt-10 bg-white rounded-xl shadow-md p-6">
          <h3 className="text-lg font-bold text-gray-900 mb-3">About Sessions</h3>
          <ul className="space-y-2 text-gray-600 text-sm">
            <li><strong>What are sessions?</strong> Saved browser cookies that let the analyser search social media without needing your password each time.</li>
            <li><strong>Security:</strong> Sessions are stored on the server only. Your credentials are used once for login and never saved.</li>
            <li><strong>Duration:</strong> Sessions typically expire after 30 days. Refresh them when they show as expired.</li>
            <li><strong>Cookie Upload:</strong> The safest method — you log in from your own browser, export cookies, and upload.</li>
          </ul>
        </div>
      </div>
    </div>
  );
};

export default SessionManagementPage;
