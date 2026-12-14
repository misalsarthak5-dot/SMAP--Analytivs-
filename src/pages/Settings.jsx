import React, { useState, useEffect, useCallback } from 'react';
import { SlidersHorizontal, CheckCircle2, XCircle, RefreshCw } from 'lucide-react';
import { fetchHealth } from '../api/client';

export default function Settings({ depth, setDepth, notify }) {
  const [baseUrl, setBaseUrl] = useState(() => {
    try {
      return localStorage.getItem('smap_api_base_url') || import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000';
    } catch {
      return 'http://localhost:8000';
    }
  });

  const [refreshMs, setRefreshMs] = useState(() => {
    try {
      return localStorage.getItem('smap_refresh_ms') || import.meta.env.VITE_REFRESH_MS || '0';
    } catch {
      return '0';
    }
  });

  const [health, setHealth] = useState(null);
  const [loadingHealth, setLoadingHealth] = useState(false);

  const checkHealth = useCallback(async () => {
    setLoadingHealth(true);
    try {
      const res = await fetchHealth();
      setHealth(res);
      notify('Health telemetry updated');
    } catch (err) {
      setHealth({ status: 'error', detail: err.message });
      notify('Health check failed: server unreachable');
    } finally {
      setLoadingHealth(false);
    }
  }, [notify]);

  useEffect(() => {
    let ignore = false;
    const run = async () => {
      setLoadingHealth(true);
      try {
        const res = await fetchHealth();
        if (!ignore) setHealth(res);
      } catch (err) {
        if (!ignore) setHealth({ status: 'error', detail: err.message });
      } finally {
        if (!ignore) setLoadingHealth(false);
      }
    };
    run();
    return () => {
      ignore = true;
    };
  }, []);

  const handleSaveSettings = (e) => {
    e.preventDefault();
    try {
      localStorage.setItem('smap_api_base_url', baseUrl.trim());
      localStorage.setItem('smap_refresh_ms', refreshMs.trim());
      notify('Settings successfully saved to local storage');
    } catch {
      notify('Could not save settings to local storage');
    }
  };

  return (
    <>
      <div className="channel-card">
        <div className="channel-banner" style={{ height: 60 }}>
          <span>● SYSTEM CONFIGURATION & TELEMETRY SETTINGS</span>
        </div>
        <div className="channel-content" style={{ marginTop: -20, padding: '0 22px 16px' }}>
          <div className="creator-details" style={{ paddingTop: 10 }}>
            <div className="eyebrow">[ TELEMETRY INGESTION PROFILE ]</div>
            <h2>Platform Settings & Infrastructure Health</h2>
            <p>
              Configure endpoint endpoints, comment ingestion depth, auto-refresh frequency, and review live backend API credentials.
            </p>
          </div>
        </div>
      </div>

      <section className="two-column">
        <div className="panel">
          <div className="eyebrow">⚙ INGESTION CONTROLS</div>
          <h3>API Parameters & Polling</h3>
          <p className="muted">Customise local telemetry polling and backend connectivity</p>

          <form onSubmit={handleSaveSettings} style={{ display: 'grid', gap: 16 }}>
            <div>
              <span className="eyebrow" style={{ display: 'block', marginBottom: 6 }}>API BASE URL</span>
              <div className="search" style={{ maxWidth: '100%' }}>
                <input
                  value={baseUrl}
                  onChange={(e) => setBaseUrl(e.target.value)}
                  placeholder="e.g. http://localhost:8000"
                />
              </div>
            </div>

            <div>
              <span className="eyebrow" style={{ display: 'block', marginBottom: 6 }}>AUTO-REFRESH INTERVAL (MS)</span>
              <div className="search" style={{ maxWidth: '100%' }}>
                <input
                  type="number"
                  value={refreshMs}
                  onChange={(e) => setRefreshMs(e.target.value)}
                  placeholder="0 (disabled) or milliseconds (e.g. 60000)"
                />
              </div>
            </div>

            <div>
              <span className="eyebrow" style={{ display: 'block', marginBottom: 8 }}>DEFAULT COMMENT INGESTION DEPTH</span>
              <div className="range-tabs">
                <button
                  type="button"
                  className={depth === 'quick' ? 'selected' : ''}
                  onClick={() => setDepth('quick')}
                >
                  QUICK (5 VIDEOS × 100 COMMENTS)
                </button>
                <button
                  type="button"
                  className={depth === 'deep' ? 'selected' : ''}
                  onClick={() => setDepth('deep')}
                >
                  DEEP (10 VIDEOS × 300 COMMENTS)
                </button>
              </div>
            </div>

            <button type="submit" className="primary-button" style={{ marginTop: 8, justifySelf: 'start' }}>
              Save Settings
            </button>
          </form>
        </div>

        <div className="panel">
          <div className="panel-title-row">
            <div>
              <div className="eyebrow">◉ BACKEND INFRASTRUCTURE STATUS</div>
              <h3>Service Diagnostics</h3>
            </div>
            <button
              className="secondary-button"
              onClick={checkHealth}
              disabled={loadingHealth}
              style={{ padding: '6px 10px' }}
            >
              <RefreshCw size={12} className={loadingHealth ? 'spin' : ''} /> Check
            </button>
          </div>
          <p className="muted">Live verification from {baseUrl}/api/health</p>

          <div style={{ display: 'grid', gap: 12, marginTop: 16 }}>
            <div className="kpi-card" style={{ background: 'var(--panel2)' }}>
              <div className="kpi-heading">
                SERVER STATUS
                {health?.status === 'ok' ? (
                  <CheckCircle2 size={16} color="var(--cyan)" />
                ) : (
                  <XCircle size={16} color="#ffaaa3" />
                )}
              </div>
              <strong style={{ fontSize: 16, margin: '8px 0 4px', color: health?.status === 'ok' ? 'var(--cyan)' : '#ffaaa3' }}>
                {health?.status === 'ok' ? 'Online & Healthy' : health?.status === 'error' ? 'Offline / Unreachable' : 'Checking...'}
              </strong>
              <small>Latency: {health?.latency_ms != null ? `${health.latency_ms} ms` : '—'} · Uptime: {health?.uptime_seconds ? `${Math.round(health.uptime_seconds)}s` : '—'}</small>
            </div>

            <div className="kpi-card" style={{ background: 'var(--panel2)' }}>
              <div className="kpi-heading">
                DATA SOURCE MODE
                <SlidersHorizontal size={16} />
              </div>
              <strong style={{ fontSize: 16, margin: '8px 0 4px' }}>
                {health?.mode === 'live' ? 'Live Production Mode' : 'Fallback Mock Mode'}
              </strong>
              <small>{health?.mode === 'live' ? 'Connected to live external APIs' : 'Serving sandbox telemetry'}</small>
            </div>

            <div className="kpi-card" style={{ background: 'var(--panel2)' }}>
              <div className="kpi-heading">
                API CREDENTIALS AUDIT
                <SlidersHorizontal size={16} />
              </div>
              <div style={{ display: 'grid', gap: 6, marginTop: 10, fontSize: 10 }}>
                <div style={{ display: 'flex', justifyContent: 'space-between' }}>
                  <span>YouTube Data API v3</span>
                  <b style={{ color: health?.keys_configured?.youtube ? 'var(--cyan)' : 'var(--muted)' }}>
                    {health?.keys_configured?.youtube ? 'CONFIGURED' : 'UNCONFIGURED'}
                  </b>
                </div>
                <div style={{ display: 'flex', justifyContent: 'space-between' }}>
                  <span>Telegram Telethon Session</span>
                  <b style={{ color: health?.keys_configured?.telegram ? 'var(--cyan)' : 'var(--muted)' }}>
                    {health?.keys_configured?.telegram ? 'CONFIGURED' : 'UNCONFIGURED'}
                  </b>
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>
    </>
  );
}
