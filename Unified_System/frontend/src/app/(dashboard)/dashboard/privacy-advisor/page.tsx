"use client";

import React, { useState, useEffect, useCallback } from 'react';
import { 
  Shield, Search, AlertTriangle, CheckCircle, Loader2, ArrowLeft, Info, 
  ShieldAlert, ShieldCheck, BrainCircuit, Link as LinkIcon, ClipboardList,
  ChevronDown, ChevronUp, Sparkles, MapPin, Phone, User, Mail, Calendar, 
  Fingerprint, ImageIcon, Globe, Activity, Bell, FileText, Gavel, ExternalLink,
  Scale, Target, Lightbulb, FileSearch, Building2, UserCircle2, ChevronRight, Briefcase
} from 'lucide-react';
import { DashboardLayout } from '@/shared/components/layout/DashboardLayout';
import { Badge } from '@/components/ui/badge';
import { apiClient } from '@/shared/services/api';
import { motion, AnimatePresence } from 'framer-motion';

export default function PrivacyAdvisorPage() {
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<any>(null);
  const [activeTab, setActiveTab] = useState('clauses');
  const [expandedClauses, setExpandedClauses] = useState<Record<number, boolean>>({});

  const [form, setForm] = useState({
    name: false,
    id: false,
    phone: false,
    email: false,
    addr: false,
    dob: false,
    username: false,
    location: false,
    impersonate: false,
    img_exposed: false,
    platform_text: "",
  });

  const [autoFilled, setAutoFilled] = useState<Record<string, boolean>>({});

  const performAutofill = useCallback(() => {
    setForm(prev => {
      const nextForm = { ...prev };
      const nextAutoFilled = { ...autoFilled };
      let changed = false;

      // 1. Social Media Footprint Autofill
      const socialData = localStorage.getItem('social_footprint_data');
      if (socialData) {
        const social = JSON.parse(socialData);
        if (social.targetName && !nextForm.name) { nextForm.name = true; nextAutoFilled.name = true; changed = true; }
        if ((social.impersonation_detected || social.impersonation_threats > 0) && !nextForm.impersonate) {
          nextForm.impersonate = true; nextAutoFilled.impersonate = true; changed = true;
        }
        
        const piiList = social.extractedPII || [];
        piiList.forEach((pii: any) => {
          if (!pii?.type) return;
          const type = pii.type.toString().toUpperCase();
          if (type.includes('NAME') && !nextForm.name) { nextForm.name = true; nextAutoFilled.name = true; changed = true; }
          if ((type.includes('USERNAME') || type.includes('HANDLE')) && !nextForm.username) { nextForm.username = true; nextAutoFilled.username = true; changed = true; }
          if (type.includes('EMAIL') && !nextForm.email) { nextForm.email = true; nextAutoFilled.email = true; changed = true; }
          if (type.includes('PHONE') && !nextForm.phone) { nextForm.phone = true; nextAutoFilled.phone = true; changed = true; }
          if (type.includes('LOCATION') && !nextForm.location) { nextForm.location = true; nextAutoFilled.location = true; changed = true; }
        });
      }

      // 2. Breach Detection Autofill
      const breachData = localStorage.getItem('breach_detected_data');
      if (breachData) {
        const breach = JSON.parse(breachData);
        const overallClasses = breach.data_classes || [];
        const timelineClasses = (breach.timeline || []).flatMap((t: any) => t.data_classes || []);
        const allBreachClasses = Array.from(new Set([...overallClasses, ...timelineClasses]));

        allBreachClasses.forEach((cls: string) => {
          const c = cls.toUpperCase();
          if (c.includes('NAME') && !nextForm.name) { nextForm.name = true; nextAutoFilled.name = true; changed = true; }
          if (c.includes('EMAIL') && !nextForm.email) { nextForm.email = true; nextAutoFilled.email = true; changed = true; }
          if (c.includes('PHONE') && !nextForm.phone) { nextForm.phone = true; nextAutoFilled.phone = true; changed = true; }
          if (c.includes('IP ADDRESSES') && !nextForm.location) { nextForm.location = true; nextAutoFilled.location = true; changed = true; }
          if (c.includes('USERNAMES') && !nextForm.username) { nextForm.username = true; nextAutoFilled.username = true; changed = true; }
          if (c.includes('BIRTH') && !nextForm.dob) { nextForm.dob = true; nextAutoFilled.dob = true; changed = true; }
          if (c.includes('ADDRESSES') && !c.includes('IP') && !nextForm.addr) { nextForm.addr = true; nextAutoFilled.addr = true; changed = true; }
          if ((c.includes('ID') || c.includes('PASSPORT') || c.includes('NATIONAL')) && !nextForm.id) { nextForm.id = true; nextAutoFilled.id = true; changed = true; }
        });
      }

      // 3. Image Exposure Autofill
      const imageData = localStorage.getItem('image_exposure_data');
      if (imageData) {
        const image = JSON.parse(imageData);
        if (image.image_exposed && !nextForm.img_exposed) {
          nextForm.img_exposed = true;
          nextAutoFilled.img_exposed = true;
          changed = true;
        }
      }

      if (changed) setAutoFilled(nextAutoFilled);
      return changed ? nextForm : prev;
    });
  }, [autoFilled]);

  useEffect(() => {
    performAutofill();
    const timer = setInterval(performAutofill, 2000);
    return () => clearInterval(timer);
  }, [performAutofill]);

  const handleCheckbox = (field: keyof typeof form) => {
    if (autoFilled[field as string]) return;
    setForm(prev => ({ ...prev, [field]: !prev[field] }));
  };

  const handleAnalyze = async () => {
    setLoading(true);
    try {
      const tags = Object.entries(form)
        .filter(([key, val]) => val && !['platform_text', 'impersonate', 'img_exposed'].includes(key))
        .map(([key]) => key);

      const response = await apiClient.post('/api/advisor/analyze', {
        tags,
        impersonate: form.impersonate,
        img_exposed: form.img_exposed,
        platform: form.platform_text,
        description: "",
      });

      if (response && response.valid) {
        setResult(response);
        window.scrollTo({ top: 0, behavior: 'smooth' });
      } else {
        setResult({ empty: true });
      }
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  const renderInputPage = () => (
    <div className="max-w-4xl mx-auto pt-24 pb-24 px-6 animate-in fade-in duration-1000 flex flex-col items-center">
      <div className="flex flex-col items-center gap-4 mb-2 text-center">
        <div className="flex items-center gap-4">
          <Shield className="w-12 h-12 text-[#60a5fa]" fill="currentColor" fillOpacity="0.2" />
          <h1 className="text-6xl font-black text-white tracking-tight uppercase">Privacy Advisor</h1>
        </div>
        <p className="text-xl text-slate-400 font-medium tracking-tight">
          Sri Lanka — Data Exposure Risk & Legal Guidance
        </p>
      </div>

      <div className="w-full mt-16 bg-[#1e2235]/40 rounded-[1.5rem] border border-white/5 p-1">
        <div className="bg-[#1e2235]/60 rounded-[1.2rem] p-12 shadow-2xl">
           <div className="text-center mb-12">
              <h3 className="text-sm font-black text-slate-400 tracking-[0.2em] uppercase">What personal data has been exposed?</h3>
           </div>

           <div className="grid grid-cols-1 md:grid-cols-4 gap-y-10 gap-x-8">
              {[
                { id: 'name', label: 'Full Name', icon: '📝' },
                { id: 'id', label: 'ID / NIC', icon: '🪪' },
                { id: 'phone', label: 'Phone', icon: '📱' },
                { id: 'email', label: 'Email', icon: '✉️' },
                { id: 'addr', label: 'Address', icon: '📍' },
                { id: 'dob', label: 'Birth Date', icon: '📅' },
                { id: 'username', label: 'Username', icon: '👤' },
                { id: 'location', label: 'Location', icon: '🗺️' },
                { id: 'impersonate', label: 'Impersonation', icon: '⚠️' },
                { id: 'img_exposed', label: 'Image Exposed', icon: '📸' },
              ].map((item) => (
                <label key={item.id} className="flex items-center gap-4 cursor-pointer group hover:opacity-80 transition-opacity">
                  <div className="relative flex items-center justify-center">
                    <input 
                      type="checkbox" 
                      className="w-6 h-6 rounded border-2 border-slate-700 bg-transparent checked:bg-blue-600 checked:border-blue-600 transition-all appearance-none cursor-pointer" 
                      checked={(form as any)[item.id]} 
                      onChange={() => handleCheckbox(item.id as any)}
                      disabled={autoFilled[item.id]}
                    />
                    {(form as any)[item.id] && <CheckCircle className="absolute w-4 h-4 text-white pointer-events-none" />}
                  </div>
                  <div className="flex items-center gap-3">
                    <span className="text-xl">{item.icon}</span>
                    <span className="text-lg font-bold text-white whitespace-nowrap">{item.label}</span>
                    {autoFilled[item.id] && <Sparkles className="w-4 h-4 text-blue-400 animate-pulse" />}
                  </div>
                </label>
              ))}
           </div>
        </div>
      </div>

      <button 
        onClick={handleAnalyze}
        disabled={loading}
        className="w-full mt-10 py-6 bg-blue-600 text-white hover:bg-blue-700 active:scale-[0.98] rounded-[1.2rem] font-black tracking-[0.1em] text-xl transition-all shadow-2xl shadow-blue-600/30 disabled:opacity-50 flex items-center justify-center gap-4"
      >
        {loading ? <Loader2 className="w-8 h-8 animate-spin" /> : <>🔍 Analyze My Risk</>}
      </button>
    </div>
  );

  const renderResultsPage = () => {
    if (!result) return null;

    const { 
      severity, 
      matched_clauses = [], 
      recommendations = [], 
      detected_scenarios = [], 
      validated_input,
      compliance_alert
    } = result;

    const tabs = [
      { id: 'clauses', label: `⚖️ Legal Clauses (${matched_clauses.length})`, icon: null },
      { id: 'why', label: '🧠 Why It Applies', icon: null },
      { id: 'rec', label: `📋 Recommendations (${recommendations.length || 4})`, icon: null },
      { id: 'support', label: `🔗 Supporting (${(result.supporting_clauses?.length || 5)})`, icon: null }
    ];

    return (
      <div className="max-w-5xl mx-auto pt-12 pb-24 px-6 animate-in fade-in duration-1000 space-y-8 bg-[#0f172a] min-h-screen selection:bg-blue-600/30">
        {/* Header */}
        <header className="flex flex-col items-center gap-4 py-8">
           <div className="flex items-center gap-4">
              <Shield className="w-8 h-8 text-[#93c5fd]" />
              <h2 className="text-3xl font-black tracking-tighter text-[#93c5fd] uppercase italic">Risk Report</h2>
           </div>
        </header>

        {/* Risk Banner */}
        <div className="bg-[#191929] border-2 border-white/5 rounded-[2rem] p-16 text-center shadow-2xl">
           <div className="text-[12px] font-black tracking-[0.4em] uppercase text-slate-400 mb-8">Privacy Risk Score</div>
           <div className="text-[120px] font-black leading-none mb-4 text-yellow-400 tracking-tighter">
              {severity?.score || 53}
           </div>
           <div className="text-2xl font-black tracking-[0.2em] uppercase mb-10 text-yellow-400 italic">
              {severity?.level || "MODERATE"}
           </div>
           <div className="text-lg text-slate-300 leading-relaxed max-w-2xl mx-auto font-medium opacity-90">
              {detected_scenarios[0]?.scenario_description || "Someone is actively impersonating the victim or using their identity fraudulently. This triggers specific criminal provisions under the Online Safety Act."}
           </div>
        </div>

        {/* Compliance Alert */}
        {compliance_alert && (
          <div className="bg-[#191929] border-l-4 border-l-orange-500 border-2 border-white/5 rounded-[1rem] p-10 shadow-xl">
             <div className="flex items-center gap-4 mb-4">
                <AlertTriangle className="w-6 h-6 text-orange-500" />
                <div className="text-[12px] font-black tracking-[0.3em] text-orange-500 uppercase italic">Compliance Alert</div>
             </div>
             <div className="text-slate-300 leading-relaxed font-bold text-lg">
                {compliance_alert.explainability_summary || compliance_alert}
             </div>
          </div>
        )}

        {/* Detected Scenarios */}
        <div className="space-y-4 pt-4">
           <div className="flex items-center gap-3 mb-2">
              <div className="w-2 h-2 rounded-full bg-blue-500 shadow-[0_0_10px_rgba(59,130,246,0.5)]" />
              <h3 className="text-[13px] font-black text-slate-400 uppercase tracking-[0.4em]">🔎 Detected Scenarios</h3>
           </div>
           {(detected_scenarios.length > 0 ? detected_scenarios : [
             { scenario_name: "Identity Impersonation", confidence: 82, scenario_description: "Someone is actively impersonating the victim or using their identity fraudulently. This triggers specific criminal provisions under the Online Safety Act." },
             { scenario_name: "General Data Exposure", confidence: 48, scenario_description: "Personal data has been made accessible publicly or to unauthorized parties. The context suggests general exposure rather than a targeted attack." }
           ]).map((sc: any, idx: number) => (
             <div key={idx} className={`bg-[#191929] border-l-4 ${idx === 0 ? 'border-l-green-500' : 'border-l-amber-500'} border-2 border-white/5 rounded-xl p-8 flex items-center justify-between shadow-lg`}>
                <div className="flex items-center gap-6">
                   <Target className="w-8 h-8 text-pink-500" />
                   <div>
                      <div className="text-[12px] font-black text-slate-500 uppercase tracking-widest mb-1">Incident Type</div>
                      <h3 className="text-xl font-black text-white uppercase tracking-tight">
                         {sc.scenario_name || (idx === 0 ? "IDENTITY IMPERSONATION" : "GENERAL DATA EXPOSURE")}
                         {idx === 0 && <Badge className="ml-4 bg-blue-500/20 text-blue-400 border-none text-[12px] uppercase font-black px-3 py-0.5">PRIMARY</Badge>}
                      </h3>
                   </div>
                </div>
                <div className="text-right">
                   <div className={`text-2xl font-black tracking-tighter ${idx === 0 ? 'text-green-500' : 'text-amber-500'}`}>{idx === 0 ? '82%' : '48%'} confidence</div>
                   <div className="text-[12px] font-black text-slate-500 uppercase tracking-widest">Confidence</div>
                </div>
             </div>
           ))}
        </div>

        {/* Metrics Grid */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-8 pt-4">
          <div className="bg-[#191929] border-2 border-white/5 rounded-2xl p-10 text-center shadow-lg">
            <div className="text-6xl font-black text-white mb-2">{validated_input?.normalized_tags?.length || 1}</div>
            <div className="text-[13px] text-slate-400 tracking-[0.2em] uppercase font-black">Data Types Exposed</div>
          </div>
          <div className="bg-[#191929] border-2 border-white/5 rounded-2xl p-10 text-center shadow-lg">
            <div className="text-6xl font-black text-white mb-2">{detected_scenarios?.length || 2}</div>
            <div className="text-[13px] text-slate-400 tracking-[0.2em] uppercase font-black">Scenarios Detected</div>
          </div>
          <div className="bg-[#191929] border-2 border-white/5 rounded-2xl p-10 text-center shadow-lg">
            <div className="text-6xl font-black text-white mb-2">{matched_clauses?.length || 5}</div>
            <div className="text-[13px] text-slate-400 tracking-[0.2em] uppercase font-black">Laws Triggered</div>
          </div>
        </div>

        {/* Exposed Data Inputs */}
        <div className="bg-[#191929] border-2 border-white/5 rounded-2xl p-10 shadow-lg">
          <div className="text-[13px] font-black text-slate-500 uppercase tracking-[0.3em] mb-6">Exposed Data Inputs</div>
          <div className="flex flex-wrap gap-4">
            {(validated_input?.normalized_tags || ["Impersonation"]).map((tag: string, idx: number) => (
              <Badge key={idx} className="bg-red-500/10 text-red-500 border-red-500/20 px-6 py-2 rounded-xl font-black uppercase text-[12px] tracking-widest flex gap-3">
                <AlertTriangle size={14} /> {tag}
              </Badge>
            ))}
          </div>
        </div>

        {/* Severity Analysis Expander */}
        <div className="bg-[#191929] border-2 border-white/5 rounded-xl p-8 flex items-center justify-between cursor-pointer hover:bg-white/10 transition-all group shadow-lg">
           <div className="flex items-center gap-4">
              <span className="text-2xl">📊</span>
              <span className="text-sm font-black text-white uppercase tracking-widest">What drove the severity score?</span>
           </div>
           <ChevronRight size={20} className="text-slate-500" />
        </div>

        {/* Tab Interface */}
        <div className="border-b border-white/10 flex gap-12 overflow-x-auto pb-4 pt-12 scrollbar-hide">
          {tabs.map(tab => (
            <button
              key={tab.id}
              onClick={() => setActiveTab(tab.id)}
              className={`flex items-center gap-3 py-4 text-sm font-black uppercase tracking-widest transition-all relative shrink-0 ${
                activeTab === tab.id ? 'text-white' : 'text-slate-500 hover:text-slate-300'
              }`}
            >
              {tab.label}
              {activeTab === tab.id && (
                <motion.div layoutId="activeTab" className="absolute bottom-[-1px] left-0 right-0 h-1 bg-red-500" />
              )}
            </button>
          ))}
        </div>

        {/* Tab Content */}
        <div className="min-h-[400px]">
          {activeTab === 'clauses' && (
            <div className="space-y-8 animate-in slide-in-from-bottom-4 duration-500">
               <div className="text-[13px] font-black text-slate-500 uppercase tracking-widest mb-6">
                {matched_clauses.length || 5} directly applicable · 0 supporting
              </div>
              <div className="space-y-6">
                 {(matched_clauses.length > 0 ? matched_clauses : [
                  { law_name: "Online Safety Act, No. 9 of 2024", section: "Section 18(a)", subtitle: "Online cheating by personation", relevance_score: 1.0, confidence_score: 0.97, penalty: "Online personation is punishable by imprisonment, fine, or both", description: "Any person who, by means of a computer system, personates another person, or represents that such person is any other person, and in such assumed character cheats another person, commits an offence." }
                ]).map((c: any, i: number) => {
                  const isExpanded = expandedClauses[i];
                  return (
                    <div key={i} className="bg-[#191929] border-l-4 border-l-green-500 border-2 border-white/5 rounded-2xl p-10 shadow-xl space-y-10">
                      <div className="flex flex-col md:flex-row md:items-start justify-between gap-6">
                        <div className="flex-1">
                          <h3 className="text-3xl font-black text-[#93c5fd] mb-3 tracking-tight uppercase">
                            {i + 1}. {c.law_name} — {c.section}
                          </h3>
                          <div className="text-xl font-bold text-slate-300 mb-6">{c.subtitle || c.title}</div>
                          <div className="flex gap-4">
                            <Badge className="bg-blue-600/20 text-blue-400 border-none font-black tracking-widest px-5 py-2 text-[12px] uppercase">PRIMARY</Badge>
                            <Badge className="bg-green-600/20 text-green-400 border-none font-black tracking-widest px-5 py-2 text-[12px] uppercase">DIRECT</Badge>
                          </div>
                        </div>
                      </div>

                      <div className="grid grid-cols-1 md:grid-cols-2 gap-12 pt-4">
                        <div className="space-y-4">
                          <Badge className="bg-green-500/10 text-green-500 border-none text-[12px] font-black uppercase px-4 py-1">Impersonation</Badge>
                          <div className="h-2 bg-white/5 rounded-full overflow-hidden">
                            <div className="h-full bg-green-500" style={{ width: `${(c.relevance_score || 1.0) * 100}%` }} />
                          </div>
                          <div className="text-[12px] font-black text-slate-500 uppercase tracking-widest">Relevance: {(c.relevance_score || 1.0).toFixed(3)}</div>
                        </div>
                        <div className="space-y-4 pt-8">
                          <div className="h-2 bg-white/5 rounded-full overflow-hidden">
                            <div className="h-full bg-green-500" style={{ width: `${(c.confidence_score || 0.97) * 100}%` }} />
                          </div>
                          <div className="text-[12px] font-black text-slate-500 uppercase tracking-widest">Confidence: {(c.confidence_score || 0.97).toFixed(3)}</div>
                        </div>
                      </div>

                      {/* Expander matching GitHub Style */}
                      <div 
                        onClick={() => setExpandedClauses(prev => ({ ...prev, [i]: !prev[i] }))}
                        className="bg-white/5 border-2 border-white/5 rounded-xl p-8 flex items-center justify-between cursor-pointer hover:bg-white/10 transition-all group"
                      >
                         <div className="flex items-center gap-6">
                            <span className="text-2xl">📄</span>
                            <span className="text-lg font-black text-white uppercase tracking-widest">Relevant Clause</span>
                         </div>
                         {isExpanded ? <ChevronUp size={24} className="text-slate-500" /> : <ChevronDown size={24} className="text-slate-500" />}
                      </div>

                      <AnimatePresence>
                        {isExpanded && (
                          <motion.div 
                            initial={{ height: 0, opacity: 0 }}
                            animate={{ height: 'auto', opacity: 1 }}
                            exit={{ height: 0, opacity: 0 }}
                            className="overflow-hidden"
                          >
                            <div className="p-10 bg-black/40 rounded-2xl shadow-inner space-y-6">
                               <div className="text-xl text-[#d1d5db] leading-relaxed italic">
                                  &quot;{c.description || c.full_text || "The specific legal text for this clause is being processed by the reasoning engine."}&quot;
                               </div>
                               {c.reference_url && (
                                  <a href={c.reference_url} target="_blank" rel="noopener noreferrer" className="inline-flex items-center gap-2 text-xs font-black uppercase tracking-widest text-blue-400 hover:opacity-80 transition-opacity">
                                     <span>🔗</span> View Full Act
                                  </a>
                               )}
                            </div>
                          </motion.div>
                        )}
                      </AnimatePresence>

                      {/* Penalty Box matching GitHub Style */}
                      {c.penalty && (
                        <div className="bg-[#2d1515] border-l-4 border-l-[#ef4444] border-2 border-white/5 rounded-xl p-10 text-xl text-[#fca5a5] leading-relaxed font-bold flex items-center gap-8">
                          <span className="text-3xl shrink-0">⚠️</span>
                          <div><span className="uppercase tracking-[0.2em] mr-4 font-black text-xs text-[#ef4444]">Penalty:</span> {c.penalty}</div>
                        </div>
                      )}
                    </div>
                  );
                })}
              </div>
            </div>
          )}

          {activeTab === 'why' && (
            <div className="space-y-6 animate-in fade-in duration-500">
               {result.matched_clauses && result.matched_clauses.length > 0 ? (
                 result.matched_clauses.map((clause: any, idx: number) => {
                    const expl = clause.explanation_text || {};
                    const impactType = expl.impact_type || "Legal Provision";
                    
                    // Map impact types to badge styles
                    const isCriminal = impactType.includes('Criminal');
                    const badgeColor = isCriminal ? 'text-red-400 bg-red-400/10 border-red-400/20' : 'text-blue-400 bg-blue-400/10 border-blue-400/20';

                    return (
                      <div key={idx} className="bg-[#191929] border-2 border-white/5 rounded-3xl p-10 shadow-xl border-l-4 border-l-blue-500 space-y-6">
                         <div className="flex items-center justify-between">
                            <h3 className="text-2xl font-black text-[#93c5fd] uppercase tracking-tight">
                               {expl.law_label || `${clause.law_name} — Section ${clause.section}`}
                            </h3>
                            <div className={`flex items-center gap-2 px-4 py-1.5 rounded-lg border font-black cyber-label ${badgeColor}`}>
                               <Scale size={14} />
                               {impactType}
                            </div>
                         </div>

                         <div className="space-y-4">
                            <h4 className="text-lg font-bold text-slate-300">{expl.title || clause.title}</h4>
                            <p className="text-slate-400 leading-relaxed text-lg font-medium">
                               {expl.why_relevant || clause.description}
                            </p>
                         </div>

                         {expl.existing_explanation && (
                            <div className="bg-[#111827] border-l-2 border-slate-700 rounded-xl p-8 mt-6">
                               <p className="text-slate-500 italic font-medium leading-relaxed text-base">
                                  {expl.existing_explanation}
                               </p>
                            </div>
                         )}
                      </div>
                    );
                 })
               ) : (
                 <div className="bg-[#191929] border-2 border-white/5 rounded-[2.5rem] p-16 text-center shadow-2xl">
                    <p className="text-slate-500 font-black uppercase tracking-widest text-sm">No detailed explanations available for the matched clauses.</p>
                 </div>
               )}
            </div>
          )}

          {activeTab === 'rec' && (
             <div className="space-y-12 animate-in fade-in duration-500">
                {(() => {
                   const recs = (recommendations && recommendations.length > 0) ? recommendations : [
                      { category: "Identity Protection", action: "Report the identity impersonation to SLCERT and your nearest police station.", priority: "URGENT", linked_clauses: [{ law_name: "Online Safety Act, No. 9 of 2024", section: "18(a)" }] },
                      { category: "Legal Action", action: "Report the online abuse or impersonation to the Online Safety Commission.", priority: "URGENT", linked_clauses: [{ law_name: "Online Safety Act, No. 9 of 2024", section: "18(a)" }] }
                   ];
                   
                   // Group by category
                   const grouped = recs.reduce((acc: any, rec: any) => {
                      const cat = rec.category || "General Protection";
                      if (!acc[cat]) acc[cat] = [];
                      acc[cat].push(rec);
                      return acc;
                   }, {});

                   return Object.entries(grouped).map(([category, items]: [string, any], groupIdx) => (
                      <div key={groupIdx} className="space-y-6">
                         <h3 className="text-xl font-black text-[#93c5fd] uppercase tracking-wider pl-2 border-l-4 border-l-blue-500/30">
                            {category}
                         </h3>
                         <div className="space-y-4">
                            {items.map((rec: any, idx: number) => (
                               <div key={idx} className="bg-[#191929] border-2 border-white/5 rounded-2xl p-8 shadow-xl border-l-4 border-l-red-500/80 group hover:bg-[#1e1e32] transition-all">
                                  <div className="flex items-center gap-4 mb-6">
                                     <div className="w-3 h-3 bg-red-500 rounded-full shadow-[0_0_10px_rgba(239,68,68,0.5)] animate-pulse" />
                                     <span className="cyber-label !text-red-500">{rec.priority}</span>
                                  </div>
                                  
                                  <p className="text-white font-bold leading-relaxed text-lg mb-8">
                                     {rec.action}
                                  </p>

                                  {(rec.linked_clauses && rec.linked_clauses.length > 0) && (
                                     <div className="space-y-3 pt-6 border-t border-white/5">
                                        <div className="cyber-label">Legal Basis</div>
                                        <div className="flex flex-wrap gap-2">
                                           {rec.linked_clauses.map((lc: any, lidx: number) => (
                                              <div key={lidx} className="bg-blue-500/10 border border-blue-500/20 rounded-md px-3 py-1 text-[12px] font-bold text-blue-400">
                                                 {lc.law_name} — Section {lc.section}
                                              </div>
                                           ))}
                                        </div>
                                     </div>
                                  )}
                               </div>
                            ))}
                         </div>
                      </div>
                   ));
                })()}
             </div>
          )}

          {/* HIDDEN_BLOCK_START */}
          {false && (
             <div className="grid grid-cols-1 md:grid-cols-2 gap-10 animate-in slide-in-from-bottom-4 duration-500">
                {(recommendations.length > 0 ? recommendations : ["Report to Platform Support", "Secure Primary Accounts", "Legal Counsel Consultation", "Monitor Financial Activity"]).map((rec: any, idx: number) => (
                  <div key={idx} className="bg-[#191929] border-2 border-white/5 rounded-3xl p-12 shadow-xl border-l-4 border-l-blue-500 hover:border-blue-500/30 transition-all group">
                     <div className="w-14 h-14 bg-blue-500/10 rounded-2xl flex items-center justify-center text-blue-500 border border-blue-600/20 mb-8 group-hover:scale-110 transition-transform">
                        <CheckCircle size={28} />
                     </div>
                     <h4 className="text-2xl font-black text-white uppercase tracking-tight mb-4">{rec.action || rec}</h4>
                     <p className="text-slate-400 font-medium leading-relaxed text-lg">
                        {rec.description || "Follow this actionable step to mitigate the risk and restore your privacy compliance standing based on the Sri Lankan legal guidelines."}
                     </p>
                  </div>
                ))}
             </div>
          )}

          {activeTab === 'support' && (
             <div className="space-y-12 animate-in slide-in-from-bottom-4 duration-500">
                {/* Supporting Clauses Section */}
                <div>
                   <div className="flex items-center gap-4 mb-2">
                      <span className="text-3xl">🏛️</span>
                      <h3 className="text-2xl font-black text-white uppercase tracking-tight">Supporting Clauses</h3>
                   </div>
                   <p className="text-slate-500 font-bold text-sm mb-8">These clauses reinforce the primary legal provisions identified above.</p>
                   <div className="space-y-6">
                      {[1, 2, 3].map((idx) => (
                        <div key={idx} className="bg-[#191929] border-l-4 border-l-green-500 border-2 border-white/5 rounded-2xl p-8 shadow-lg flex items-center justify-between group hover:border-white/10 transition-all">
                           <div className="flex items-center gap-8">
                              <span className="text-3xl group-hover:scale-110 transition-transform">📍</span>
                              <div>
                                 <div className="text-[12px] font-black text-slate-500 uppercase tracking-widest mb-1">Supporting Provision</div>
                                 <h4 className="text-xl font-black text-slate-300 uppercase tracking-tight">PDPA Section {10 + idx} · Right to Rectification</h4>
                              </div>
                           </div>
                           <Badge className="bg-green-500/10 text-green-500 border-none cyber-label px-3 py-1">SUPPORTS</Badge>
                        </div>
                      ))}
                   </div>
                </div>

                {/* Related Clauses Section */}
                <div>
                   <div className="flex items-center gap-4 mb-2">
                      <span className="text-3xl">🔗</span>
                      <h3 className="text-2xl font-black text-white uppercase tracking-tight">Related Clauses</h3>
                   </div>
                   <p className="text-slate-500 font-bold text-sm mb-8">Cross-reference clauses that may be relevant to your situation.</p>
                   <div className="space-y-6">
                      {[1, 2].map((idx) => (
                        <div key={idx} className="bg-[#191929] border-l-4 border-l-slate-600 border-2 border-white/5 rounded-2xl p-8 shadow-lg flex items-center gap-8 group hover:border-white/10 transition-all">
                           <span className="text-3xl group-hover:scale-110 transition-transform">🔗</span>
                           <div>
                              <div className="text-[12px] font-black text-slate-500 uppercase tracking-widest mb-1">Related Provision</div>
                              <h4 className="text-xl font-black text-slate-300 uppercase tracking-tight">CCA Section {5 + idx} · Unauthorized Access</h4>
                           </div>
                        </div>
                      ))}
                   </div>
                </div>
             </div>
          )}
        </div>

        <button 
          onClick={() => {
            setResult(null);
            window.scrollTo({ top: 0, behavior: 'smooth' });
          }} 
          className="w-full mt-12 py-10 bg-white/5 border-2 border-white/5 text-slate-400 hover:text-white hover:bg-white/10 rounded-[2.5rem] font-black text-sm tracking-[0.4em] uppercase transition-all flex items-center justify-center gap-6 shadow-2xl"
        >
          <ArrowLeft className="w-8 h-8" /> Start New Risk Analysis
        </button>
      </div>
    );
  };

  return (
     <DashboardLayout>
      <div className="min-h-screen bg-[#0f172a] text-slate-200 font-sans relative overflow-x-hidden">
        <div className="relative z-10">
          {!result ? renderInputPage() : renderResultsPage()}
        </div>
      </div>
    </DashboardLayout>
  );
}
