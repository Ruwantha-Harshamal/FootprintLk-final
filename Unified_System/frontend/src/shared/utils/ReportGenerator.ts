import html2pdf from 'html2pdf.js';

/**
 * Generates a multi-page PDF using html2pdf.
 * It is expected that the target element uses plain inline styles (no modern Tailwind v4 oklch/color-mix)
 * to prevent html2canvas from crashing.
 */
export const exportToPDF = async (target: string | HTMLElement, filename: string) => {
  const element = typeof target === 'string' ? document.getElementById(target) : target;

  if (!element) {
    console.error(`Target for PDF export not found: ${target}`);
    return;
  }

  // Ensure element is visible enough for html2canvas to capture it if it's hidden off-screen
  const originalDisplay = element.style.display;
  const originalPosition = element.style.position;

  element.style.display = 'block';

  const opt = {
    margin: 10, // top, left, bottom, right in mm
    filename: `${filename}_${new Date().toISOString().split('T')[0]}.pdf`,
    image: { type: 'jpeg' as const, quality: 0.98 },
    html2canvas: {
      scale: 2,
      useCORS: true,
      logging: false,
      backgroundColor: '#ffffff',
      allowTaint: true,
      onclone: (clonedDoc: Document) => {
        // 1. Purge offending rules from all stylesheets
        Array.from(clonedDoc.styleSheets).forEach((sheet) => {
          purgeOffendingRules(sheet as CSSStyleSheet);
        });

        // 2. Purge inline styles from all elements surgically
        const allElements = clonedDoc.getElementsByTagName('*');
        const offendingTerms = ['oklch', 'oklab', 'lab(', 'color-mix', 'lch('];
        
        for (let i = 0; i < allElements.length; i++) {
          const el = allElements[i] as HTMLElement;
          if (el.style) {
            // Check all style properties on the element
            for (let j = el.style.length - 1; j >= 0; j--) {
              const propName = el.style[j];
              const propValue = el.style.getPropertyValue(propName).toLowerCase();
              
              if (offendingTerms.some(term => propValue.includes(term))) {
                el.style.removeProperty(propName);
              }
            }
          }
        }
      }
    },
    jsPDF: { unit: 'mm' as const, format: 'a4' as const, orientation: 'portrait' as const }
  };

  try {
    await html2pdf().set(opt).from(element).save();
  } catch (error) {
    console.error('PDF Generation failed:', error);
  } finally {
    element.style.display = originalDisplay;
    element.style.position = originalPosition;
  }
};

/**
 * Recursively purges CSS rules containing unsupported color functions (oklch, lab, oklab, color-mix)
 * from a stylesheet or grouping rule. This is required because html2canvas's internal CSS parser
 * crashes when encountering these modern CSS features used extensively by Tailwind v4.
 */
function purgeOffendingRules(container: CSSStyleSheet | CSSGroupingRule) {
  try {
    const rules = container.cssRules;
    if (!rules) return;

    for (let i = rules.length - 1; i >= 0; i--) {
      const rule = rules[i];
      const cssText = rule.cssText.toLowerCase();
      const offendingTerms = ['oklch', 'oklab', 'lab(', 'color-mix', 'lch('];

      if (offendingTerms.some(term => cssText.includes(term))) {
        if ('deleteRule' in container) {
          container.deleteRule(i);
        }
      } else if ('cssRules' in rule) {
        purgeOffendingRules(rule as CSSGroupingRule);
      }
    }
  } catch (e) {
    // Ignore security errors
  }
}
