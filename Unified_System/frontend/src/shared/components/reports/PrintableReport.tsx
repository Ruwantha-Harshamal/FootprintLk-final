"use client";

import React from 'react';

// Using inline styles to guarantee perfectly robust PDF generation
// bypassing any Tailwind v4 CSS parsing issues in html2canvas.
// These styles are curated to look extremely premium and professional.
const styles = {
  container: {
    fontFamily: '"Helvetica Neue", Helvetica, Arial, sans-serif',
    color: '#1a202c',
    backgroundColor: '#ffffff',
    width: '800px', 
    padding: '0',
    margin: '0',
    boxSizing: 'border-box' as const,
  },
  contentWrapper: {
    padding: '60px 50px',
  },
  coverPage: {
    height: '1100px', // Forces page break
    display: 'flex',
    flexDirection: 'column' as const,
    justifyContent: 'space-between',
    alignItems: 'center',
    textAlign: 'center' as const,
    padding: '100px 50px',
    backgroundColor: '#f8fafc',
    borderBottom: '8px solid #0f172a',
  },
  logoContainer: {
    padding: '40px',
    border: '2px solid #0f172a',
    backgroundColor: '#ffffff',
    boxShadow: '10px 10px 0px #0f172a',
    marginBottom: '20px',
  },
  title: {
    fontSize: '48px',
    fontWeight: '900',
    letterSpacing: '-1px',
    color: '#0f172a',
    margin: 0,
    textTransform: 'uppercase' as const,
  },
  subtitle: {
    fontSize: '22px',
    color: '#475569',
    marginTop: '20px',
    fontWeight: '300',
    letterSpacing: '4px',
    textTransform: 'uppercase' as const,
  },
  coverFooter: {
    width: '100%',
    maxWidth: '500px',
    textAlign: 'left' as const,
    padding: '40px',
    backgroundColor: '#ffffff',
    border: '1px solid #e2e8f0',
    borderRadius: '4px',
  },
  coverDetail: {
    fontSize: '13px',
    color: '#64748b',
    margin: '10px 0',
    fontFamily: 'monospace',
    borderBottom: '1px solid #f1f5f9',
    paddingBottom: '8px',
  },
  pageBreak: {
    pageBreakBefore: 'always' as const,
  },
  sectionHeader: {
    display: 'flex',
    alignItems: 'center',
    gap: '15px',
    marginBottom: '30px',
    marginTop: '20px',
  },
  sectionNumber: {
    backgroundColor: '#0f172a',
    color: '#ffffff',
    width: '40px',
    height: '40px',
    display: 'flex',
    alignItems: 'center',
    justifyContent: 'center',
    fontSize: '18px',
    fontWeight: 'bold',
  },
  sectionTitle: {
    fontSize: '28px',
    fontWeight: 'bold',
    color: '#0f172a',
    textTransform: 'uppercase' as const,
    letterSpacing: '1px',
  },
  card: {
    border: '1px solid #e2e8f0',
    borderRadius: '2px',
    padding: '30px',
    marginBottom: '30px',
    backgroundColor: '#ffffff',
    boxShadow: '0 1px 2px rgba(0,0,0,0.05)',
  },
  cardTitle: {
    fontSize: '18px',
    fontWeight: 'bold',
    color: '#0f172a',
    marginBottom: '10px',
  },
  riskCardLarge: {
    backgroundColor: '#0f172a',
    color: '#ffffff',
    padding: '40px',
    textAlign: 'center' as const,
    borderRadius: '2px',
    marginBottom: '40px',
  },
  riskValue: {
    fontSize: '84px',
    fontWeight: '900',
    margin: '10px 0',
    color: '#00f2ff', // Cyan highlight for contrast
  },
  riskLabel: {
    fontSize: '20px',
    fontWeight: 'bold',
    letterSpacing: '5px',
    textTransform: 'uppercase' as const,
  },
  text: {
    fontSize: '15px',
    color: '#334155',
    lineHeight: '1.8',
  },
  clauseHeader: {
    display: 'flex',
    justifyContent: 'space-between',
    alignItems: 'flex-start',
    marginBottom: '15px',
    borderBottom: '1px solid #f1f5f9',
    paddingBottom: '15px',
  },
  clauseTitle: {
    fontSize: '18px',
    fontWeight: 'bold',
    color: '#0f172a',
  },
  clauseCode: {
    backgroundColor: '#f1f5f9',
    color: '#475569',
    padding: '4px 8px',
    fontSize: '12px',
    fontWeight: 'bold',
    fontFamily: 'monospace',
    borderRadius: '2px',
  },
  quoteBlock: {
    borderLeft: '4px solid #cbd5e1',
    padding: '15px 20px',
    backgroundColor: '#f8fafc',
    margin: '20px 0',
    fontStyle: 'italic' as const,
    color: '#475569',
    fontSize: '14px',
  },
  badge: {
    padding: '6px 12px',
    borderRadius: '2px',
    fontSize: '11px',
    fontWeight: 'bold',
    textTransform: 'uppercase' as const,
    letterSpacing: '1px',
  },
  footer: {
    marginTop: '80px',
    padding: '40px 50px',
    backgroundColor: '#f8fafc',
    borderTop: '1px solid #e2e8f0',
    textAlign: 'center' as const,
  }
};

export const PrintableReport = React.forwardRef<HTMLDivElement, { reportData: any }>(
  ({ reportData }, ref) => {
    if (!reportData || !reportData.risk) return null;

    const risk = reportData.risk;
    const reportDate = new Date().toLocaleDateString('en-US', {
      year: 'numeric', month: 'long', day: 'numeric'
    });
    const reportTime = new Date().toLocaleTimeString('en-US', {
      hour: '2-digit', minute: '2-digit'
    });
    const reportId = `FLK-RISK-${Date.now().toString(36).toUpperCase()}`;

    return (
      <div ref={ref} style={styles.container}>
        {/* Cover Page */}
        <div style={styles.coverPage}>
          <div style={{ marginTop: '150px' }}>
            <div style={styles.logoContainer}>
              <h1 style={styles.title}>FOOTPRINT LK</h1>
            </div>
            <h2 style={styles.subtitle}>Privacy Risk & Legal Report</h2>
          </div>
          
          <div style={styles.coverFooter}>
            <p style={styles.coverDetail}><strong>Reference ID:</strong> {reportId}</p>
            <p style={styles.coverDetail}><strong>Assessment Date:</strong> {reportDate}</p>
            <p style={styles.coverDetail}><strong>Jurisdiction:</strong> Sri Lanka (PDPA 2024)</p>
            <p style={styles.coverDetail}><strong>Security Level:</strong> CONFIDENTIAL</p>
          </div>
        </div>

        <div style={styles.contentWrapper}>
          {/* Executive Summary */}
          <div style={styles.pageBreak}>
            <div style={styles.sectionHeader}>
              <div style={styles.sectionNumber}>01</div>
              <h2 style={styles.sectionTitle}>Executive Summary</h2>
            </div>
            
            <div style={styles.riskCardLarge}>
              <p style={{ opacity: 0.8, fontSize: '14px', letterSpacing: '2px', textTransform: 'uppercase' }}>Consolidated Risk Index</p>
              <div style={styles.riskValue}>{risk.overallScore}</div>
              <p style={styles.riskLabel}>{risk.riskLevel} POTENTIAL</p>
            </div>

            <div style={styles.card}>
              <h3 style={{ ...styles.cardTitle, fontSize: '16px', textTransform: 'uppercase', color: '#64748b' }}>AI Inference Intelligence</h3>
              <p style={{ ...styles.text, fontSize: '18px', fontWeight: 'bold', marginTop: '10px' }}>
                {risk.inferredScenario}
              </p>
              <p style={{ ...styles.text, marginTop: '15px', color: '#64748b' }}>
                The cyber-intelligence engine has cross-referenced identified data artifacts against known adversarial exploitation 
                chains to produce this high-probability scenario.
              </p>
            </div>
          </div>

          {/* Legal Analysis */}
          <div style={styles.pageBreak}>
            <div style={styles.sectionHeader}>
              <div style={styles.sectionNumber}>02</div>
              <h2 style={styles.sectionTitle}>Statutory Provisions</h2>
            </div>
            
            <p style={{ ...styles.text, marginBottom: '30px' }}>
              The following clauses from the <strong>Personal Data Protection Act (PDPA) No. 9 of 2022</strong> have been flagged 
              as relevant to the current exposure profile.
            </p>

            {risk.matchedClauses?.map((clause: any, index: number) => (
              <div key={index} style={styles.card}>
                <div style={styles.clauseHeader}>
                  <div>
                    <span style={styles.clauseCode}>{clause.code}</span>
                    <h4 style={{ ...styles.clauseTitle, marginTop: '10px' }}>{clause.description}</h4>
                  </div>
                  <div style={{ textAlign: 'right' }}>
                    <div style={{ fontSize: '20px', fontWeight: '900' }}>{clause.relevanceScore}%</div>
                    <div style={{ fontSize: '10px', color: '#64748b', fontWeight: 'bold' }}>RELEVANCE</div>
                  </div>
                </div>

                <div style={styles.quoteBlock}>
                  "{clause.fullText}"
                </div>

                <div style={{ marginTop: '20px' }}>
                  <p style={{ fontSize: '12px', fontWeight: 'bold', color: '#94a3b8', textTransform: 'uppercase', marginBottom: '8px' }}>Impact Analysis:</p>
                  <p style={styles.text}>{clause.explanation}</p>
                </div>

                <div style={{ display: 'flex', gap: '40px', marginTop: '25px', paddingTop: '20px', borderTop: '1px solid #f1f5f9' }}>
                  <div>
                    <p style={{ fontSize: '10px', fontWeight: 'bold', color: '#ef4444', textTransform: 'uppercase' }}>Statutory Penalty</p>
                    <p style={{ fontSize: '14px', fontWeight: 'bold', color: '#0f172a', marginTop: '4px' }}>{clause.penalty}</p>
                  </div>
                  <div>
                    <p style={{ fontSize: '10px', fontWeight: 'bold', color: '#64748b', textTransform: 'uppercase' }}>Confidence</p>
                    <p style={{ fontSize: '14px', fontWeight: 'bold', color: '#0f172a', marginTop: '4px' }}>{clause.confidenceLevel?.toUpperCase()}</p>
                  </div>
                </div>
              </div>
            ))}
          </div>

          {/* Recommendations */}
          <div style={styles.pageBreak}>
            <div style={styles.sectionHeader}>
              <div style={styles.sectionNumber}>03</div>
              <h2 style={styles.sectionTitle}>Mitigation Roadmap</h2>
            </div>
            
            <p style={{ ...styles.text, marginBottom: '30px' }}>
              Immediate operational countermeasures required to align with statutory compliance standards and minimize digital footprint.
            </p>

            {risk.recommendations?.map((rec: any, idx: number) => (
              <div key={idx} style={{ ...styles.card, borderLeft: `8px solid ${rec.severity === 'critical' ? '#0f172a' : '#cbd5e1'}` }}>
                 <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '10px' }}>
                    <span style={{ fontSize: '12px', fontWeight: 'bold', color: '#64748b' }}>{rec.category.toUpperCase()}</span>
                    <span style={{ 
                      ...styles.badge, 
                      backgroundColor: rec.severity === 'critical' ? '#fee2e2' : '#f1f5f9',
                      color: rec.severity === 'critical' ? '#991b1b' : '#475569'
                    }}>{rec.severity}</span>
                 </div>
                 <p style={{ ...styles.text, fontWeight: '500', fontSize: '16px' }}>{rec.text}</p>
              </div>
            ))}
          </div>
        </div>

        {/* Footer */}
        <div style={styles.footer}>
          <p style={{ fontSize: '12px', fontWeight: 'bold', letterSpacing: '2px', color: '#0f172a', marginBottom: '10px' }}>
            OFFICIAL ASSESSMENT | FOOTPRINT LK
          </p>
          <p style={{ fontSize: '10px', color: '#94a3b8', maxWidth: '500px', margin: '0 auto', lineHeight: '1.6' }}>
            This document is generated via automated AI heuristic analysis. It does not constitute legal advice. 
            For formal compliance matters, refer to the Data Protection Authority of Sri Lanka.
          </p>
        </div>
      </div>
    );
  }
);

PrintableReport.displayName = 'PrintableReport';
