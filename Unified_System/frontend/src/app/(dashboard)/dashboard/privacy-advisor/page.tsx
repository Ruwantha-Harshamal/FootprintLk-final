"use client";

import React, { useState } from 'react';
import { Shield, Search, AlertTriangle, FileText, CheckCircle, Globe, Activity, BarChart3, Database, Sparkles, Loader2, ArrowLeft, Info, ShieldAlert, ShieldCheck, Scale, BrainCircuit, Link as LinkIcon } from 'lucide-react';
import { apiConfig } from '@/config/api.config';
import { apiClient } from '@/shared/services/api';
import { Badge } from '@/components/ui/badge';

export default function PrivacyAdvisorPage() {
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<any>(null);

  const [advisorState, setAdvisorState] = useState({
    form: {
      name: false,
      addr: false,
      impersonate: false,
      nid: false,
      dob: false,
      img_exposed: false,
      phone: false,
      username: false,
      email: false,
      location: false,
      passwords: false,
      ip: false,
      platform_text: "",
      description: "",
    },
    autoFilled: {} as Record<string, boolean>
  });

  const performAutofill = React.useCallback(() => {
    const socialData = localStorage.getItem('social_footprint_data');
    const breachData = localStorage.getItem('breach_detected_data');
    const imageData = localStorage.getItem('image_exposure_data');
    
    if (!socialData && !breachData && !imageData) return;
    
    const social = socialData ? JSON.parse(socialData) : null;
    const breach = breachData ? JSON.parse(breachData) : null;
    const image = imageData ? JSON.parse(imageData) : null;

    setAdvisorState(prev => {
      const nextForm = { ...prev.form };
      const nextAutoFilled = { ...prev.autoFilled };
      let changed = false;

      // 1. Prioritize Social Media Scan Data
      if (social) {
        // Force Full Name if targetName exists
        if (social.targetName && !prev.form.name) {
          nextForm.name = true;
          nextAutoFilled.name = true;
          changed = true;
        }

        // Map platform
        if (social.platform && !prev.form.platform_text) {
          nextForm.platform_text = social.platform.charAt(0).toUpperCase() + social.platform.slice(1);
          changed = true;
        }

        // Map Impersonation
        if ((social.impersonation_detected || social.impersonation_threats > 0) && !prev.form.impersonate) {
          nextForm.impersonate = true;
          nextAutoFilled.impersonate = true;
          changed = true;
        }

        // Map PII Findings
        const piiList = social.extractedPII || social.findings || [];
        piiList.forEach((pii: any) => {
          if (!pii?.type) return;
          const type = pii.type.toString().toUpperCase().trim();
          
          if ((type === 'FULL_NAME' || type.includes('NAME')) && !nextForm.name) {
            nextForm.name = true; nextAutoFilled.name = true; changed = true;
          }
          if ((type === 'SOCIAL_HANDLE' || type === 'USERNAME' || type.includes('HANDLE')) && !nextForm.username) {
            nextForm.username = true; nextAutoFilled.username = true; changed = true;
          }
          if (type.includes('EMAIL') && !nextForm.email) {
            nextForm.email = true; nextAutoFilled.email = true; changed = true;
          }
          if ((type.includes('PHONE') || type.includes('MOBILE')) && !nextForm.phone) {
            nextForm.phone = true; nextAutoFilled.phone = true; changed = true;
          }
          if ((type.includes('LOCATION') || type.includes('LOC')) && !nextForm.location) {
            nextForm.location = true; nextAutoFilled.location = true; changed = true;
          }
          if (type.includes('BIO') || type.includes('INTEREST')) {
            if (!nextForm.description.includes(pii.value)) {
              nextForm.description = (nextForm.description ? nextForm.description + " | " : "") + pii.value;
              changed = true;
            }
          }
        });
      }

      // 2. Map Breach Data
      if (breach) {
        const classes = breach.data_classes || [];
        classes.forEach((cls: string) => {
          const c = cls.toLowerCase();
          if (c.includes('email') && !nextForm.email) { nextForm.email = true; nextAutoFilled.email = true; changed = true; }
          if (c.includes('password') && !nextForm.passwords) { nextForm.passwords = true; nextAutoFilled.passwords = true; changed = true; }
          if (c.includes('name') && !nextForm.name) { nextForm.name = true; nextAutoFilled.name = true; changed = true; }
        });
      }

      // 3. Map Image Data
      if (image && (image.matches?.length > 0 || image.image_exposed) && !nextForm.img_exposed) {
        nextForm.img_exposed = true;
        nextAutoFilled.img_exposed = true;
        changed = true;
      }

      return changed ? { form: nextForm, autoFilled: nextAutoFilled } : prev;
    });
  }, []);

  React.useEffect(() => {
    performAutofill();
    const timer = setInterval(performAutofill, 1500);
    return () => clearInterval(timer);
  }, [performAutofill]);

  const handleCheckbox = (field: keyof typeof advisorState.form) => {
    if (advisorState.autoFilled[field]) return;
    setAdvisorState(prev => ({
      ...prev,
      form: { ...prev.form, [field]: !prev.form[field] }
    }));
  };

  const handleAnalyze = async () => {
    setLoading(true);
    try {
      // Map form booleans to tags list as expected by backend
      const tags: string[] = [];
      if (advisorState.form.name) tags.push('name');
      if (advisorState.form.email) tags.push('email');
      if (advisorState.form.phone) tags.push('phone');
      if (advisorState.form.nid) tags.push('nid');
      if (advisorState.form.addr) tags.push('addr');
      if (advisorState.form.dob) tags.push('dob');
      if (advisorState.form.username) tags.push('username');
      if (advisorState.form.location) tags.push('location');
      if (advisorState.form.passwords) tags.push('passwords');
      if (advisorState.form.ip) tags.push('ip');

      const response = await apiClient.post(apiConfig.endpoints.advisor.analyze, {
        tags,
        impersonate: advisorState.form.impersonate,
        img_exposed: advisorState.form.img_exposed,
        platform: advisorState.form.platform_text,
        description: advisorState.form.description
      });
      setResult(response.data || response);
      
      // Save for the report
      localStorage.setItem('privacy_advisor_data', JSON.stringify({
        ...response,
        timestamp: Date.now()
      }));
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  const tagLabels: Record<string, string> = {
    name: "Full Name",
    id: "ID / NIC",
    phone: "Phone Number",
    email: "Email Address",
    addr: "Physical Address",
    dob: "Date of Birth",
    username: "Username / Handle",
    location: "Live Location",
    passwords: "Passwords",
    ip: "IP Address",
  };

  const renderInputPage = () => {
    const isAnyAutoFilled = Object.values(advisorState.autoFilled).some(v => v);

    return (
      <div className="max-w-[800px] mx-auto pt-8 pb-16 text-gray-200">
        <div className="text-center mb-10">
          <div className="inline-flex h-16 w-16 items-center justify-center rounded-2xl bg-blue-500/10 border border-blue-500/20 mb-4">
            <Shield className="w-8 h-8 text-blue-400" />
          </div>
          <h1 className="text-4xl font-bold text-white mb-1 tracking-tight">Privacy Advisor</h1>
          <p className="text-gray-400 text-sm mb-4">Sri Lanka — Data Exposure Risk & Legal Guidance</p>
          
          {isAnyAutoFilled && (
            <Badge className="bg-emerald-500/10 text-emerald-400 border-emerald-500/20 py-1.5 px-4 rounded-lg animate-in fade-in zoom-in duration-500">
              <Sparkles className="w-3.5 h-3.5 mr-2" />
              Findings Auto-filled from Scans
            </Badge>
          )}
        </div>

        <div className="bg-gray-900/50 backdrop-blur-xl rounded-2xl p-8 mb-8 border border-gray-800 shadow-[0_20px_50px_rgba(0,0,0,0.3)]">
          <textarea 
            placeholder="Describe the situation (optional)"
            className="w-full bg-gray-950/50 text-gray-200 border border-gray-800 rounded-xl py-3 px-4 mb-8 focus:outline-none focus:border-blue-500/50 transition-all placeholder:text-gray-600 min-h-[100px] text-sm"
            value={advisorState.form.description}
            onChange={(e) => setAdvisorState(prev => ({ ...prev, form: { ...prev.form, description: e.target.value } }))}
          />

          <div className="flex items-center gap-3 mb-8">
            <div className="h-1 w-8 bg-blue-500 rounded-full" />
            <h2 className="text-sm font-bold tracking-[0.2em] uppercase text-blue-400">What personal data has been exposed?</h2>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6 mb-10">
            {/* Personal Data Fields */}
            <div className="space-y-4">
              <ExposureCheckbox label="📄 Full Name" checked={advisorState.form.name} autoFilled={advisorState.autoFilled.name} onChange={() => handleCheckbox('name')} />
              <ExposureCheckbox label="📍 Address" checked={advisorState.form.addr} autoFilled={advisorState.autoFilled.addr} onChange={() => handleCheckbox('addr')} />
              <ExposureCheckbox label="🔑 Passwords" checked={advisorState.form.passwords} autoFilled={advisorState.autoFilled.passwords} onChange={() => handleCheckbox('passwords')} />
            </div>
            <div className="space-y-4">
              <ExposureCheckbox label="🆔 ID / NIC" checked={advisorState.form.nid} autoFilled={advisorState.autoFilled.nid} onChange={() => handleCheckbox('nid')} />
              <ExposureCheckbox label="📅 Birth Date" checked={advisorState.form.dob} autoFilled={advisorState.autoFilled.dob} onChange={() => handleCheckbox('dob')} />
              <ExposureCheckbox label="🌐 IP Address" checked={advisorState.form.ip} autoFilled={advisorState.autoFilled.ip} onChange={() => handleCheckbox('ip')} />
            </div>
            <div className="space-y-4">
              <ExposureCheckbox label="📱 Phone" checked={advisorState.form.phone} autoFilled={advisorState.autoFilled.phone} onChange={() => handleCheckbox('phone')} />
              <ExposureCheckbox label="👤 Username" checked={advisorState.form.username} autoFilled={advisorState.autoFilled.username} onChange={() => handleCheckbox('username')} />
              <ExposureCheckbox label="💬 Email" checked={advisorState.form.email} autoFilled={advisorState.autoFilled.email} onChange={() => handleCheckbox('email')} />
              <ExposureCheckbox label="🏢 Location" checked={advisorState.form.location} autoFilled={advisorState.autoFilled.location} onChange={() => handleCheckbox('location')} />
            </div>
          </div>

          <div className="flex items-center gap-3 mb-6">
            <div className="h-1 w-8 bg-orange-500 rounded-full" />
            <h2 className="text-sm font-bold tracking-[0.2em] uppercase text-orange-400">Additional Risk Factors</h2>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-6 mb-8">
            <ExposureCheckbox
              label="⚠️ Impersonation Detected"
              checked={advisorState.form.impersonate}
              autoFilled={advisorState.autoFilled.impersonate}
              onChange={() => handleCheckbox('impersonate')}
              highlight="destructive"
            />
            <ExposureCheckbox
              label="📸 Image / Photo Exposed"
              checked={advisorState.form.img_exposed}
              autoFilled={advisorState.autoFilled.img_exposed}
              onChange={() => handleCheckbox('img_exposed')}
              highlight="warning"
            />
          </div>

          {/* Platform Input */}
          <div className="mt-8">
            <input
              type="text"
              placeholder="Instagram, Facebook, etc."
              className="w-full bg-gray-950/50 text-gray-200 border border-gray-800 rounded-xl py-3 px-4 focus:outline-none focus:border-blue-500/50 transition-all placeholder:text-gray-600 text-sm"
              value={advisorState.form.platform_text}
              onChange={(e) => setAdvisorState(prev => ({ ...prev, form: { ...prev.form, platform_text: e.target.value } }))}
            />
          </div>
        </div>

        <button
          onClick={handleAnalyze}
          disabled={loading}
          className="group relative w-full bg-blue-600 hover:bg-blue-500 text-white font-bold py-5 px-8 rounded-2xl flex items-center justify-center gap-3 transition-all shadow-[0_10px_30px_rgba(37,99,235,0.3)] disabled:opacity-50 overflow-hidden"
        >
          <div className="absolute inset-0 bg-gradient-to-r from-transparent via-white/10 to-transparent -translate-x-full group-hover:animate-[shimmer_1.5s_infinite]" />
          {loading ? (
            <><Loader2 className="w-6 h-6 animate-spin" /> <span>Synthesizing Legal Matrix...</span></>
          ) : (
            <>
              <Search className="w-6 h-6" />
              <span className="tracking-widest uppercase text-sm">Analyze My Risk</span>
            </>
          )}
        </button>
      </div>
    );
  };

  function ExposureCheckbox({ label, checked, autoFilled, onChange, highlight, disabled }: any) {
    return (
      <label className={`flex items-center justify-between p-4 rounded-xl border transition-all cursor-pointer group ${checked
          ? (highlight === 'destructive' ? 'bg-red-500/10 border-red-500/30' : highlight === 'warning' ? 'bg-orange-500/10 border-orange-500/30' : 'bg-blue-600 border-blue-600')
          : 'bg-gray-950/30 border-gray-800 hover:border-gray-700'
        } ${autoFilled || disabled ? 'opacity-80' : ''}`}>
        <div className="flex items-center gap-3">
          <div className={`w-5 h-5 rounded border flex items-center justify-center transition-all ${checked
              ? (highlight === 'destructive' ? 'bg-red-500 border-red-500' : highlight === 'warning' ? 'bg-orange-500 border-orange-500' : 'bg-white border-white')
              : 'border-gray-700 bg-gray-900'
            }`}>
            {checked && <CheckCircle className={`w-3.5 h-3.5 ${checked && !highlight ? 'text-blue-600' : 'text-white'}`} />}
          </div>
          <span className={`text-sm font-medium transition-colors ${checked ? 'text-white' : 'text-gray-400 group-hover:text-gray-300'}`}>{label}</span>
        </div>
        {autoFilled && (
          <Sparkles className="w-3.5 h-3.5 text-blue-400 opacity-50" />
        )}
        <input
          type="checkbox"
          checked={checked}
          onChange={onChange}
          className="hidden"
          disabled={autoFilled || disabled}
        />
      </label>
    );
  }

  // Tab State
  const [activeTab, setActiveTab] = useState('clauses');

  const renderResultsPage = () => {
    if (!result) return null;

    const { 
      severity, 
      matched_clauses, 
      recommendations, 
      scenario, 
      validated_input, 
      detected_scenarios,
      compliance_alert,
      incident_classification,
      pii_risk,
      supporting_clauses,
      related_clauses
    } = result;

    if (!result.valid) {
      return (
        <div className="max-w-[800px] mx-auto pt-8 pb-16 text-gray-200">
          <div className="bg-green-500/10 border border-green-500/30 rounded-2xl p-10 text-center mb-8 backdrop-blur-xl">
            <div className="text-5xl mb-4">✅</div>
            <div className="text-green-400 text-2xl font-bold mb-2">Operational Integrity Maintained</div>
            <div className="text-gray-400 text-base max-w-md mx-auto">No personal data violations or critical exposures were detected for the provided parameters.</div>
          </div>
          <button onClick={() => setResult(null)} className="w-full bg-gray-800 hover:bg-gray-700 text-white py-4 rounded-xl font-bold transition-all border border-gray-700">
            Return to Analysis Interface
          </button>
        </div>
      );
    }

    return (
      <div className="max-w-[1000px] mx-auto pt-8 pb-16 text-gray-200 space-y-8 animate-in fade-in slide-in-from-bottom-4 duration-700">
        <button onClick={() => setResult(null)} className="text-blue-400 hover:text-blue-300 text-sm font-bold flex items-center gap-2 tracking-widest uppercase transition-colors">
          <ArrowLeft className="w-4 h-4" /> RECONFIGURE PARAMETERS
        </button>

        {/* Risk Banner (LK Style) */}
        <div className="relative overflow-hidden rounded-[2.5rem] p-10 text-center border border-white/10 shadow-2xl bg-gray-950/40 backdrop-blur-xl">
          <div className="absolute inset-0 bg-gradient-to-br from-blue-600/10 via-purple-600/10 to-transparent z-0" />
          <div className="relative z-10">
            <p className="text-[10px] font-black tracking-[0.3em] text-gray-500 uppercase mb-4">Privacy Risk Score</p>
            <h1 className="text-8xl font-black mb-2 tracking-tighter" style={{ color: severity?.color || '#3b82f6' }}>
              {severity?.score || 0}
            </h1>
            <p className="text-2xl font-black uppercase tracking-[0.15em] mb-6" style={{ color: severity?.color || '#3b82f6' }}>
              {severity?.level || 'Low'}
            </p>
            <div className="max-w-2xl mx-auto p-4 bg-white/5 rounded-2xl border border-white/5 italic text-gray-400 text-sm leading-relaxed">
              "{scenario?.scenario_description}"
            </div>
          </div>
        </div>

        {/* Compliance Alert (LK Style) */}
        {compliance_alert && compliance_alert.risk_level !== 'NO_RISK' && (
          <div className="bg-red-950/20 border-l-4 border-red-500 p-6 rounded-2xl shadow-lg backdrop-blur-md flex gap-4">
            <AlertTriangle className="w-6 h-6 text-red-500 shrink-0" />
            <div>
              <h3 className="text-sm font-black tracking-wider text-red-500 uppercase mb-1">Compliance Alert</h3>
              <p className="text-gray-300 text-sm leading-relaxed">
                {compliance_alert.explainability_summary}
              </p>
            </div>
          </div>
        )}

        {/* Metrics Grid (LK Style) */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
          {/* Incident Classification */}
          {incident_classification && (
            <div className="bg-gray-900/50 border border-white/5 p-6 rounded-3xl flex items-center justify-between shadow-lg">
              <div>
                <p className="text-[10px] font-bold text-gray-500 uppercase tracking-widest mb-1">Incident Type</p>
                <h4 className="text-lg font-bold text-blue-400">
                  🎯 {incident_classification.incident_type?.replace(/_/g, ' ')}
                </h4>
              </div>
              <div className="text-right">
                <p className="text-2xl font-black text-blue-400">
                  {Math.round((incident_classification.incident_confidence || 0) * 100)}%
                </p>
                <p className="text-[10px] text-gray-500 font-bold uppercase">Confidence</p>
              </div>
            </div>
          )}

          {/* PII Risk Badge */}
          {pii_risk && pii_risk.aggregate_score > 0 && (
            <div className="bg-gray-900/50 border border-white/5 p-6 rounded-3xl col-span-1 md:col-span-2 shadow-lg">
              <div className="flex items-center justify-between mb-4">
                <p className="text-[10px] font-bold text-gray-500 uppercase tracking-widest">PII Risk Assessment</p>
                <span className="text-xs font-black uppercase tracking-wider" style={{ color: pii_risk.risk_level === 'Critical' ? '#ef4444' : pii_risk.risk_level === 'High' ? '#f97316' : '#eab308' }}>
                  {pii_risk.risk_level} — Score {pii_risk.aggregate_score.toFixed(2)}
                </span>
              </div>
              <div className="flex flex-wrap gap-2">
                {pii_risk.top_risk_factors?.slice(0, 8).map((f: any, i: number) => (
                  <span key={i} className="px-3 py-1 bg-blue-950/30 text-blue-300 text-[10px] font-bold rounded-lg border border-blue-500/20">
                    {tagLabels[f.tag] || f.tag} ({f.score.toFixed(1)})
                  </span>
                ))}
              </div>
            </div>
          )}
        </div>

        {/* Tabbed Report Interface */}
        <div className="bg-gray-900/40 border border-white/10 rounded-[2rem] overflow-hidden backdrop-blur-2xl shadow-2xl">
          <div className="flex bg-gray-950/50 p-2 border-b border-white/10 overflow-x-auto scrollbar-hide">
            <TabButton active={activeTab === 'clauses'} label={`Legal Clauses (${matched_clauses?.length || 0})`} onClick={() => setActiveTab('clauses')} />
            <TabButton active={activeTab === 'rationale'} label="Why It Applies" onClick={() => setActiveTab('rationale')} />
            <TabButton active={activeTab === 'recs'} label={`Recommendations (${recommendations?.length || 0})`} onClick={() => setActiveTab('recs')} />
            <TabButton active={activeTab === 'coverage'} label="Data Coverage" onClick={() => setActiveTab('coverage')} />
          </div>

          <div className="p-8">
            {activeTab === 'clauses' && (
              <div className="space-y-6">
                {matched_clauses?.map((clause: any, i: number) => (
                  <div key={i} className="group bg-gray-800/20 hover:bg-gray-800/40 border border-white/5 rounded-2xl p-6 transition-all duration-300 shadow-sm hover:shadow-purple-500/10 hover:border-purple-500/20">
                    <div className="flex justify-between items-start mb-4">
                      <div>
                        <div className="flex items-center gap-2 mb-2">
                          <span className="text-[10px] font-black text-purple-400 uppercase tracking-widest bg-purple-500/10 px-2 py-0.5 rounded">
                            {clause.law_code || "PDPA"} Section {clause.section}
                          </span>
                          {clause.relevance_tier === 'PRIMARY' && (
                            <span className="text-[9px] bg-blue-500 text-white px-2 py-0.5 rounded-full font-black uppercase tracking-tighter">Primary</span>
                          )}
                        </div>
                        <h4 className="text-xl font-black text-gray-100 group-hover:text-blue-300 transition-colors">{clause.title}</h4>
                      </div>
                      <div className="text-right">
                        <div className="text-2xl font-black text-gray-600 group-hover:text-blue-400 transition-colors">{Math.round(clause.relevance_score * 100)}%</div>
                        <p className="text-[9px] font-bold text-gray-700 uppercase">Match</p>
                      </div>
                    </div>
                    <p className="text-sm text-gray-400 leading-relaxed bg-gray-950/40 p-5 rounded-2xl border border-white/5 italic mb-4">
                      "{clause.explanation}"
                    </p>
                    {clause.penalty && (
                      <div className="bg-red-500/5 border border-red-500/20 p-4 rounded-xl flex items-start gap-3">
                        <AlertTriangle className="w-5 h-5 text-red-500 shrink-0 mt-0.5" />
                        <div>
                          <p className="text-[10px] font-black text-red-500 uppercase tracking-widest mb-1">Statutory Penalty</p>
                          <p className="text-xs text-red-200/80 font-medium leading-relaxed">{clause.penalty}</p>
                        </div>
                      </div>
                    )}
                  </div>
                ))}
              </div>
            )}

            {activeTab === 'rationale' && (
              <div className="space-y-6">
                {matched_clauses?.map((clause: any, i: number) => {
                  const expl = clause.explanation_text || {};
                  return (
                    <div key={i} className="bg-gray-800/20 border-l-4 border-blue-500 p-8 rounded-2xl shadow-lg">
                      <div className="flex justify-between items-center mb-4">
                        <div className="flex items-center gap-3">
                          <div className="h-1 w-6 bg-blue-500 rounded-full" />
                          <h4 className="text-xs font-black text-gray-400 uppercase tracking-[0.2em]">{expl.law_label || clause.law_name}</h4>
                        </div>
                        <span className="text-[10px] bg-blue-900/40 text-blue-400 px-3 py-1 rounded-full font-black uppercase tracking-widest">
                          {expl.impact_type || "Regulatory"}
                        </span>
                      </div>
                      <h5 className="text-lg font-bold text-white mb-4">{expl.title || clause.title}</h5>
                      <div className="grid grid-cols-1 md:grid-cols-2 gap-10">
                        <div className="space-y-3">
                          <p className="text-[10px] font-black text-blue-400 uppercase tracking-widest">Legal Reasoning</p>
                          <p className="text-sm text-gray-300 leading-relaxed">{expl.why_relevant || clause.explanation}</p>
                        </div>
                        <div className="space-y-3">
                          <p className="text-[10px] font-black text-emerald-400 uppercase tracking-widest">Practical Implication</p>
                          <p className="text-sm text-gray-300 leading-relaxed">{expl.what_this_means || "Failure to comply with this section may lead to legal action by the Data Protection Authority or law enforcement."}</p>
                        </div>
                      </div>
                    </div>
                  );
                })}
              </div>
            )}

            {activeTab === 'recs' && (
              <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                {recommendations?.map((rec: any, i: number) => (
                  <div key={i} className="bg-gray-800/20 border border-white/5 p-6 rounded-3xl hover:border-blue-500/30 transition-all group shadow-sm">
                    <div className="flex items-center gap-2 mb-4">
                      <div className={`w-2.5 h-2.5 rounded-full ${rec.priority === 'URGENT' ? 'bg-red-500' : 'bg-orange-500'}`} />
                      <span className={`text-[10px] font-black uppercase tracking-[0.2em] ${rec.priority === 'URGENT' ? 'text-red-400' : 'text-orange-400'}`}>
                        {rec.priority} PRIORITY
                      </span>
                    </div>
                    <p className="text-sm text-gray-100 font-black mb-4 leading-relaxed group-hover:text-blue-300 transition-colors">{rec.action}</p>
                    <div className="flex flex-wrap gap-2 pt-4 border-t border-white/5">
                      {rec.linked_clauses?.map((lc: any, idx: number) => (
                        <span key={idx} className="text-[9px] bg-blue-950/30 text-blue-400 px-2 py-1 rounded-md border border-blue-500/20 font-bold uppercase">
                          {lc.law_code} §{lc.section}
                        </span>
                      ))}
                    </div>
                  </div>
                ))}
              </div>
            )}

            {activeTab === 'coverage' && (
              <div className="space-y-8">
                <div className="bg-gray-950/40 border border-white/10 rounded-3xl p-8 shadow-xl">
                  <div className="flex items-center gap-3 mb-8">
                    <div className="h-1 w-10 bg-blue-500 rounded-full" />
                    <h2 className="text-xs font-black tracking-[0.3em] uppercase text-blue-400">Protected Data Matrix</h2>
                  </div>
                  <div className="flex flex-wrap gap-3">
                    {validated_input?.normalized_tags?.map((t: string) => (
                      <div key={t} className="bg-blue-600/10 text-blue-300 border border-blue-500/30 py-3 px-6 rounded-2xl text-sm font-black uppercase tracking-wider flex items-center gap-2">
                        <ShieldCheck className="w-4 h-4 text-blue-500" />
                        {tagLabels[t] || t}
                      </div>
                    ))}
                    {validated_input?.impersonate && (
                      <div className="bg-red-600/20 text-red-400 border border-red-500/30 py-3 px-6 rounded-2xl text-sm font-black uppercase tracking-wider flex items-center gap-2">
                        <AlertTriangle className="w-4 h-4 text-red-500" />
                        Impersonation Logic
                      </div>
                    )}
                  </div>
                </div>

                <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                   <div className="bg-gray-900/50 border border-white/5 p-6 rounded-3xl shadow-lg">
                      <p className="text-[10px] font-black text-gray-500 uppercase tracking-widest mb-4 flex items-center gap-2">
                        <Globe className="w-4 h-4 text-blue-400" /> Detected Environment
                      </p>
                      <p className="text-xl font-black text-white">{validated_input?.platform || "Unified Analysis Engine"}</p>
                   </div>
                   <div className="bg-gray-900/50 border border-white/5 p-6 rounded-3xl shadow-lg">
                      <p className="text-[10px] font-black text-gray-500 uppercase tracking-widest mb-4 flex items-center gap-2">
                        <ShieldCheck className="w-4 h-4 text-emerald-400" /> AI Precision Tier
                      </p>
                      <p className="text-xl font-black text-white">Full LK-Statute Compliance</p>
                   </div>
                </div>

                {/* Supporting/Related Clauses (New Section from LK) */}
                {((supporting_clauses?.length || 0) > 0 || (related_clauses?.length || 0) > 0) && (
                  <div className="space-y-4">
                    <p className="text-[10px] font-black text-gray-500 uppercase tracking-widest">Supporting & Related Provisions</p>
                    {[...(supporting_clauses || []), ...(related_clauses || [])].map((sc: any, idx: number) => (
                      <div key={idx} className="bg-white/5 border border-white/5 p-5 rounded-2xl flex items-center justify-between hover:bg-white/10 transition-colors">
                        <div>
                          <p className="text-[10px] font-black text-blue-400 uppercase tracking-widest mb-1">{sc.law_code} Section {sc.section}</p>
                          <p className="text-sm font-bold text-gray-100">{sc.title}</p>
                        </div>
                        <span className="text-[9px] font-black uppercase tracking-tighter bg-gray-950 text-gray-400 px-4 py-1.5 rounded-full border border-white/10">
                          {sc.relationship?.replace(/_/g, ' ') || "Supporting"}
                        </span>
                      </div>
                    ))}
                  </div>
                )}
              </div>
            )}
          </div>
        </div>
      </div>
    );
  };

  const TabButton = ({ active, label, onClick }: { active: boolean, label: string, onClick: () => void }) => (
    <button
      onClick={onClick}
      className={`px-6 py-3 text-xs font-bold uppercase tracking-widest transition-all rounded-lg whitespace-nowrap ${active 
        ? 'bg-blue-600 text-white shadow-[0_0_20px_rgba(37,99,235,0.3)]' 
        : 'text-gray-500 hover:text-gray-300 hover:bg-gray-800/50'}`}
    >
      {label}
    </button>
  );


  function getRealWorldExample(category: string) {
    const examples: Record<string, string> = {
      IDENTITY_IMPERSONATION: "Example: A malicious actor creates a WhatsApp profile using your real name and photo to contact your family members and request emergency financial assistance.",
      IMAGE_ABUSE: "Example: Personal photographs from your private social media are downloaded and reposted on anonymous messaging boards without your knowledge or consent.",
      DOXXING: "Example: Following an online dispute, an individual publishes your home address and National ID number on a public forum, inviting others to harass you.",
      ACCOUNT_TAKEOVER: "Example: Your primary email account is accessed using stolen credentials, allowing an attacker to reset passwords for your banking and social media accounts.",
      IDENTITY_THEFT: "Example: Your NIC number and full name are used by a third party to register for a fraudulent telecommunications service or a financial product in your name.",
      DATABASE_BREACH: "Example: A service provider you use suffers a technical failure, exposing a database containing thousands of user records, including your sensitive personal data.",
    };
    return examples[category] || "Example: Your personal data is leaked from a service provider, allowing bad actors to cross-reference your information for targeted phishing or social engineering attacks.";
  }

  function MetricItem({ label, value, icon }: any) {
    return (
      <div className="flex items-center justify-between p-3 rounded-xl bg-gray-950/30 border border-gray-800">
        <div className="flex items-center gap-3 text-gray-400">
          {icon}
          <span className="text-xs font-semibold">{label}</span>
        </div>
        <span className="text-sm font-bold text-white font-mono">{value}</span>
      </div>
    )
  }

  // Removed local placeholder functions as they are now imported from lucide-react

  // All icons are now imported from lucide-react

  return (
    <div className="min-h-screen bg-gray-900 p-4">
      {!result ? renderInputPage() : renderResultsPage()}
    </div>
  );
}
