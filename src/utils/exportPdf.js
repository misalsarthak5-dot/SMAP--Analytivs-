/**
 * Client-side PDF export of dashboard telemetry.
 * Dynamically loads html2canvas and jsPDF if not present, and captures the dashboard element.
 * Falls back gracefully to window.print() if canvas capture fails or environment is offline.
 */

function loadExternalScript(src) {
  return new Promise((resolve, reject) => {
    if (typeof document === 'undefined') {
      resolve();
      return;
    }
    if (document.querySelector(`script[src="${src}"]`)) {
      resolve();
      return;
    }
    const script = document.createElement('script');
    script.src = src;
    script.async = true;
    script.onload = () => resolve();
    script.onerror = () => reject(new Error(`Failed to load ${src}`));
    document.head.appendChild(script);
  });
}

export async function exportDashboardPdf(elementId = 'dashboard', title = 'SMAP-Telemetry-Report') {
  if (typeof window === 'undefined') return;

  const element = document.getElementById(elementId);
  if (!element) {
    window.print();
    return;
  }

  try {
    // 1. Ensure html2canvas is available on window
    if (!window.html2canvas) {
      await loadExternalScript('https://cdnjs.cloudflare.com/ajax/libs/html2canvas/1.4.1/html2canvas.min.js');
    }

    // 2. Ensure jsPDF is available on window
    if (!window.jspdf && !window.jsPDF) {
      await loadExternalScript('https://cdnjs.cloudflare.com/ajax/libs/jspdf/2.5.1/jspdf.umd.min.js');
    }

    const html2canvas = window.html2canvas;
    const jsPdfConstructor = window.jspdf?.jsPDF || window.jsPDF;

    if (html2canvas && jsPdfConstructor) {
      const canvas = await html2canvas(element, {
        scale: 1.5,
        useCORS: true,
        logging: false,
        backgroundColor: '#080f1c'
      });

      const imgData = canvas.toDataURL('image/png');
      const pdf = new jsPdfConstructor({
        orientation: 'portrait',
        unit: 'px',
        format: [canvas.width, canvas.height]
      });

      pdf.addImage(imgData, 'PNG', 0, 0, canvas.width, canvas.height);
      pdf.save(`${title}-${new Date().toISOString().slice(0, 10)}.pdf`);
      return;
    }
  } catch (err) {
    console.warn('Dynamic PDF export could not complete; falling back to window.print():', err);
  }

  // Graceful standard print fallback
  window.print();
}
