import React, { useState } from 'react';
import { Download, FileText } from 'lucide-react';
import { fetchReport } from '../api/client';
import { exportDashboardPdf } from '../utils/exportPdf';

export default function Reports({ data, source, range, notify }) {
  const [downloading, setDownloading] = useState(false);

  if (!data) {
    return (
      <div className="channel-card" style={{ padding: '42px 24px', textAlign: 'center' }}>
        <div className="eyebrow">[ TELEMETRY EXPORT CENTER ]</div>
        <h2 style={{ margin: '14px 0 8px' }}>
          {source === 'telegram' ? 'Search any Telegram channel to begin' : 'Search any YouTuber to begin'}
        </h2>
        <p className="muted" style={{ maxWidth: 520, margin: '0 auto' }}>
          Telemetry JSON dossiers, flattened CSV sheets, and rendered PDF reports can be exported once a channel is selected.
        </p>
      </div>
    );
  }

  const channel = data.channel || {};


  const handleExportJson = async () => {
    setDownloading(true);
    notify('Preparing JSON telemetry export...');
    try {
      const res = await fetchReport({
        source,
        query: channel.handle || channel.name || '',
        range,
        format: 'json'
      });
      const blob = new Blob([JSON.stringify(res, null, 2)], { type: 'application/json' });
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `smap-${channel.handle || 'telemetry'}-${new Date().toISOString().slice(0, 10)}.json`;
      a.click();
      URL.revokeObjectURL(url);
      notify('JSON export downloaded successfully');
    } catch {
      // Client-side fallback if server report endpoint unavailable
      const blob = new Blob([JSON.stringify(data, null, 2)], { type: 'application/json' });
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `smap-${channel.handle || 'telemetry'}.json`;
      a.click();
      URL.revokeObjectURL(url);
      notify('JSON export generated locally');
    } finally {
      setDownloading(false);
    }
  };

  const handleExportCsv = async () => {
    setDownloading(true);
    notify('Preparing CSV telemetry export...');
    try {
      const csvText = await fetchReport({
        source,
        query: channel.handle || channel.name || '',
        range,
        format: 'csv'
      });
      const blob = new Blob([csvText], { type: 'text/csv' });
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `smap-${channel.handle || 'telemetry'}-${new Date().toISOString().slice(0, 10)}.csv`;
      a.click();
      URL.revokeObjectURL(url);
      notify('CSV export downloaded successfully');
    } catch {
      // Client-side fallback CSV
      const rows = [
        ['Metric', 'Value'],
        ['Channel Name', channel.name || ''],
        ['Handle', channel.handle || ''],
        ['Subscribers', data?.kpis?.subscribers?.value ?? ''],
        ['Total Views', data?.kpis?.total_views?.value ?? ''],
        ['Video Count', data?.kpis?.catalog_scale?.value ?? ''],
        ['Positive Sentiment %', data?.sentiment?.positive ?? ''],
        ['Neutral Sentiment %', data?.sentiment?.neutral ?? ''],
        ['Negative Sentiment %', data?.sentiment?.negative ?? '']
      ];
      const csvContent = rows.map((r) => r.map((c) => `"${c}"`).join(',')).join('\n');
      const blob = new Blob([csvContent], { type: 'text/csv' });
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `smap-${channel.handle || 'telemetry'}.csv`;
      a.click();
      URL.revokeObjectURL(url);
      notify('CSV export generated locally');
    } finally {
      setDownloading(false);
    }
  };

  const handleExportPdf = () => {
    notify('Compiling telemetry PDF...');
    exportDashboardPdf('dashboard', `${channel.name || 'SMAP'}-Report`);
  };

  return (
    <>
      <div className="channel-card">
        <div className="channel-banner" style={{ height: 60 }}>
          <span>● COMPREHENSIVE TELEMETRY REPORTING</span>
        </div>
        <div className="channel-content" style={{ marginTop: -20, padding: '0 22px 16px' }}>
          <div className="creator-details" style={{ paddingTop: 10 }}>
            <div className="eyebrow">[ STRUCTURED DATA ARTIFACTS ]</div>
            <h2>Telemetry Reports & Data Exports</h2>
            <p>
              Generate structured JSON payloads, flattened CSV data sheets, or client-rendered PDF dossiers of the current intelligence session.
            </p>
          </div>
        </div>
      </div>

      <div className="three-column">
        <div className="panel" style={{ textAlign: 'center', padding: '24px 18px' }}>
          <div className="eyebrow">JSON DATA DOSSIER</div>
          <h3>Full REST Telemetry</h3>
          <p className="muted" style={{ minHeight: 40 }}>
            Complete uncompressed JSON payload including multi-vector affective states, topic clusters, and comment feeds.
          </p>
          <button
            className="primary-button"
            style={{ width: '100%', marginTop: 12 }}
            onClick={handleExportJson}
            disabled={downloading}
          >
            <Download size={14} /> Download JSON Payload
          </button>
        </div>

        <div className="panel" style={{ textAlign: 'center', padding: '24px 18px' }}>
          <div className="eyebrow">CSV SPREADSHEET</div>
          <h3>Flattened Tabular Data</h3>
          <p className="muted" style={{ minHeight: 40 }}>
            Tabular breakdown of subscriber deltas, engagement percentiles, video performance, and comment intent classifications.
          </p>
          <button
            className="primary-button"
            style={{ width: '100%', marginTop: 12 }}
            onClick={handleExportCsv}
            disabled={downloading}
          >
            <Download size={14} /> Download CSV Sheet
          </button>
        </div>

        <div className="panel" style={{ textAlign: 'center', padding: '24px 18px' }}>
          <div className="eyebrow">PDF HUD DOSSIER</div>
          <h3>Visual Dashboard Export</h3>
          <p className="muted" style={{ minHeight: 40 }}>
            High-fidelity client-side rendering of the cybernetic HUD dashboard formatted for presentation and archiving.
          </p>
          <button
            className="primary-button"
            style={{ width: '100%', marginTop: 12 }}
            onClick={handleExportPdf}
          >
            <FileText size={14} /> Generate PDF Dossier
          </button>
        </div>
      </div>

      <div className="panel" style={{ marginTop: 16 }}>
        <div className="eyebrow">EXPORT INVENTORY & MANIFEST</div>
        <h3>Current Telemetry Scope Summary</h3>
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))', gap: 14, marginTop: 16 }}>
          <div className="kpi-card" style={{ background: 'var(--panel2)' }}>
            <span style={{ fontSize: 9, color: 'var(--muted)' }}>TARGET CHANNEL</span>
            <strong style={{ fontSize: 14, margin: '8px 0 0' }}>{channel.name}</strong>
          </div>
          <div className="kpi-card" style={{ background: 'var(--panel2)' }}>
            <span style={{ fontSize: 9, color: 'var(--muted)' }}>TIME HORIZON</span>
            <strong style={{ fontSize: 14, margin: '8px 0 0' }}>{range.toUpperCase()}</strong>
          </div>
          <div className="kpi-card" style={{ background: 'var(--panel2)' }}>
            <span style={{ fontSize: 9, color: 'var(--muted)' }}>ANALYZED NODES</span>
            <strong style={{ fontSize: 14, margin: '8px 0 0' }}>
              {data?.sentiment?.total_analyzed != null ? `${formatNumber(data.sentiment.total_analyzed)} Comments` : '—'}
            </strong>
          </div>
          <div className="kpi-card" style={{ background: 'var(--panel2)' }}>
            <span style={{ fontSize: 9, color: 'var(--muted)' }}>STREAM INTEGRITY</span>
            <strong style={{ fontSize: 14, margin: '8px 0 0', color: 'var(--cyan)' }}>Verified Ready</strong>
          </div>
        </div>
      </div>
    </>
  );
}
