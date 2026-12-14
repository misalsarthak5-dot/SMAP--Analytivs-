import React, { useState, useEffect } from 'react';
import {
  Activity, LayoutDashboard, ChartNoAxesCombined, Users, Smile,
  MessageSquare, TrendingUp, FileText, SlidersHorizontal,
  Search, Bell, Moon, Sun, ChevronDown, Play, Menu,
  Sparkles
} from 'lucide-react';

import './App.css';
import { Routes, Route, NavLink } from './router';
import { useLocation, useNavigate } from './router/context';
import { useDashboardData } from './hooks/useDashboardData';
import { fetchHealth, searchChannels } from './api/client';

import Overview from './pages/Overview';
import ChannelAnalytics from './pages/ChannelAnalytics';
import AudienceInsights from './pages/AudienceInsights';
import SentimentAnalysis from './pages/SentimentAnalysis';
import EmotionAnalysis from './pages/EmotionAnalysis';
import CommentsIntelligence from './pages/CommentsIntelligence';
import TopicsAndTrends from './pages/TopicsAndTrends';
import Reports from './pages/Reports';
import Settings from './pages/Settings';

const navigation = [
  ['Overview', '/', LayoutDashboard],
  ['Channel Analytics', '/channel-analytics', ChartNoAxesCombined],
  ['Audience Insights', '/audience', Users],
  ['Sentiment Analysis', '/sentiment', Activity],
  ['Emotion Analysis', '/emotions', Smile],
  ['Comments Intelligence', '/comments', MessageSquare],
  ['Topics & Trends', '/topics', TrendingUp],
  ['Reports', '/reports', FileText],
  ['Settings', '/settings', SlidersHorizontal]
];

function formatNumber(num) {
  if (num === null || num === undefined) return '—';
  const val = Number(num);
  if (Number.isNaN(val)) return String(num);
  if (Math.abs(val) >= 1_000_000_000) return (val / 1_000_000_000).toFixed(1) + 'B';
  if (Math.abs(val) >= 1_000_000) return (val / 1_000_000).toFixed(1) + 'M';
  if (Math.abs(val) >= 1_000) return (val / 1_000).toFixed(1) + 'K';
  return String(Math.round(val));
}

function formatDelta(delta, deltaPct) {
  if (delta === null || delta === undefined) return '';
  const sign = delta > 0 ? '+' : '';
  const pctStr = deltaPct !== null && deltaPct !== undefined ? ` (${sign}${deltaPct}%)` : '';
  return `${sign}${formatNumber(delta)}${pctStr}`;
}

const RANGE_LABELS = {
  '24h': '24H',
  '7d': 'Last 7 Days',
  '30d': 'Last 30 Days',
  '90d': '90D'
};

const RANGE_CYCLE = ['24h', '7d', '30d', '90d'];

export default function App() {
  const [theme, setTheme] = useState('dark');
  const [menuOpen, setMenuOpen] = useState(false);
  const [sidebarCollapsed, setSidebarCollapsed] = useState(false);
  const [notification, setNotification] = useState('');

  // Dashboard parameters
  const [source, setSource] = useState(() => {
    try {
      return localStorage.getItem('smap_platform') || 'youtube';
    } catch {
      return 'youtube';
    }
  });

  const [query, setQuery] = useState(() => {
    try {
      const savedSource = localStorage.getItem('smap_platform') || 'youtube';
      return localStorage.getItem(`smap_last_channel_${savedSource}`) || '';
    } catch {
      return '';
    }
  });
  const [searchInput, setSearchInput] = useState(query);
  const [range, setRange] = useState('30d');
  const [depth, setDepth] = useState('quick');

  // Search dropdown state
  const [searchResults, setSearchResults] = useState([]);
  const [searching, setSearching] = useState(false);
  const [dropdownOpen, setDropdownOpen] = useState(false);

  const { pathname } = useLocation();
  const navigate = useNavigate();

  // Health and telemetry status
  const [health, setHealth] = useState({
    status: 'online',
    mode: 'live',
    latency_ms: null
  });

  const { data, loading, error, refresh, isMock } = useDashboardData(source, query, range, depth);

  const notify = (message) => {
    setNotification(message);
    setTimeout(() => setNotification(''), 3000);
  };

  const scrollToDashboard = () => {
    if (pathname !== '/') {
      navigate('/');
    }
    setTimeout(() => {
      document.getElementById('dashboard')?.scrollIntoView({
        behavior: 'smooth'
      });
    }, 50);
  };

  // Persist channel per source
  useEffect(() => {
    if (query && query.trim()) {
      try {
        localStorage.setItem(`smap_last_channel_${source}`, query.trim());
        localStorage.setItem('smap_last_channel', query.trim());
      } catch {
        // ignore
      }
    }
  }, [query, source]);

  // Debounced search (500ms, min 3 chars)
  useEffect(() => {
    const trimmed = searchInput.trim();
    if (trimmed.length < 3) {
      return;
    }

    // Skip dropdown if direct URL or Telegram link
    if (
      trimmed.startsWith('http://') ||
      trimmed.startsWith('https://') ||
      trimmed.includes('youtube.com') ||
      trimmed.includes('youtu.be') ||
      trimmed.includes('t.me/')
    ) {
      return;
    }

    const timer = setTimeout(async () => {
      setSearching(true);
      try {
        const matches = await searchChannels(trimmed, source);
        if (Array.isArray(matches) && matches.length > 0) {
          setSearchResults(matches.slice(0, 5));
          setDropdownOpen(true);
        } else {
          setSearchResults([]);
          setDropdownOpen(false);
        }
      } catch {
        setSearchResults([]);
        setDropdownOpen(false);
      } finally {
        setSearching(false);
      }
    }, 500);

    return () => clearTimeout(timer);
  }, [searchInput, source]);

  // Poll health status
  useEffect(() => {
    let mounted = true;
    const checkHealth = async () => {
      try {
        const res = await fetchHealth();
        if (mounted) {
          setHealth({
            status: res.status || 'online',
            mode: res.mode || 'live',
            latency_ms: res.latency_ms ?? null
          });
        }
      } catch {
        if (mounted) {
          setHealth({
            status: 'offline',
            mode: 'mock',
            latency_ms: null
          });
        }
      }
    };
    checkHealth();
    const interval = setInterval(checkHealth, 30000);
    return () => {
      mounted = false;
      clearInterval(interval);
    };
  }, []);

  // Search submission (Enter key / Submit)
  const handleSearchSubmit = (e) => {
    if (e) e.preventDefault();
    const trimmed = searchInput.trim();
    if (!trimmed) return;

    setDropdownOpen(false);
    setSearchResults([]);
    setQuery(trimmed);
    scrollToDashboard();
  };

  const handleSelectChannel = (channel) => {
    setDropdownOpen(false);
    setSearchResults([]);
    setSearchInput(channel.title || channel.channel_id);
    setQuery(channel.channel_id);
    scrollToDashboard();
  };

  // Switch source
  const handleSelectSource = (newSource) => {
    if (newSource === source) return;
    setSource(newSource);
    try {
      localStorage.setItem('smap_platform', newSource);
    } catch {
      // ignore
    }
    // Switching source clears current dashboard and shows empty state
    setQuery('');
    setSearchInput('');
    setSearchResults([]);
    setDropdownOpen(false);
    notify(`Switched source to ${newSource === 'youtube' ? 'YouTube' : 'Telegram'}`);
  };

  // Cycle range
  const handleCycleRange = () => {
    const currentIndex = RANGE_CYCLE.indexOf(range);
    const nextRange = RANGE_CYCLE[(currentIndex + 1) % RANGE_CYCLE.length];
    setRange(nextRange);
  };

  // Handle bell notification click
  const handleBellClick = () => {
    if (data?.alerts && data.alerts.length > 0) {
      const alertMsg = data.alerts.map((a) => a.message).join(' | ');
      notify(alertMsg);
    } else {
      notify('No new notifications');
    }
  };

  const sharedProps = {
    data,
    loading,
    error,
    refresh,
    isMock,
    source,
    range,
    setRange,
    depth,
    setDepth,
    notify,
    formatNumber,
    formatDelta
  };

  return (
    <div className={`app ${theme} ${sidebarCollapsed ? 'sidebar-collapsed' : ''}`}>

      <aside className={`sidebar ${menuOpen ? 'open' : ''}`}>
        <div className="brand">
          <div className="brand-icon"><Activity /></div>
          <span>SMAP</span>
        </div>

        <nav>
          {navigation.map(([name, path, Icon]) => (
            <NavLink
              key={name}
              to={path}
              className={({ isActive }) => `nav-item ${isActive ? 'active' : ''}`}
              onClick={() => setMenuOpen(false)}
            >
              <Icon size={16} />
              {name}
            </NavLink>
          ))}
        </nav>

        <div className="sidebar-status">
          <span>● {health.status === 'offline' ? 'OFFLINE' : (isMock || health.mode === 'mock') ? 'MOCK MODE' : 'ONLINE'}</span>
          <small>
            TELEMETRY PING <b>{health.latency_ms != null ? `${health.latency_ms}ms` : '—'}</b>
          </small>
        </div>
      </aside>

      <main className="main">

        <header className="topbar">
          <button
            className="mobile-menu sidebar-toggle"
            onClick={() => setSidebarCollapsed(!sidebarCollapsed)}
            title="Toggle sidebar"
          >
            <Menu size={19} />
          </button>

          <div className="platform range-tabs" style={{ padding: 2, height: 26, gap: 2 }}>
            <button
              type="button"
              className={source === 'youtube' ? 'selected' : ''}
              onClick={() => handleSelectSource('youtube')}
              title="YouTube Intel"
              style={{ display: 'flex', alignItems: 'center', gap: 4, borderRadius: 3, cursor: 'pointer', padding: '3px 7px' }}
            >
              <Play size={11} />
              YouTube
            </button>
            <button
              type="button"
              className={source === 'telegram' ? 'selected' : ''}
              onClick={() => handleSelectSource('telegram')}
              title="Telegram Intel"
              style={{ display: 'flex', alignItems: 'center', gap: 4, borderRadius: 3, cursor: 'pointer', padding: '3px 7px' }}
            >
              <MessageSquare size={11} />
              Telegram
            </button>
          </div>

          <div style={{ position: 'relative', flex: 1, maxWidth: 440 }}>
            <form className="search" onSubmit={handleSearchSubmit} style={{ maxWidth: '100%' }}>
              <Search size={15} />
              <input
                value={searchInput}
                onChange={(e) => {
                  const val = e.target.value;
                  setSearchInput(val);
                  if (val.trim().length < 3) {
                    setSearchResults([]);
                    setDropdownOpen(false);
                  }
                }}
                placeholder={
                  source === 'youtube'
                    ? 'Search YouTube channel, @handle or URL...'
                    : 'Search Telegram channel name or @username...'
                }
              />
              {searching && <span className="muted" style={{ fontSize: 9 }}>...</span>}
            </form>

            {dropdownOpen && searchResults.length > 0 && (
              <div
                className="panel"
                style={{
                  position: 'absolute',
                  top: '100%',
                  left: 0,
                  right: 0,
                  zIndex: 100,
                  marginTop: 4,
                  padding: 6,
                  boxShadow: '0 8px 24px rgba(0,0,0,0.6)',
                  maxHeight: 260,
                  overflowY: 'auto'
                }}
              >
                {searchResults.map((item) => (
                  <div
                    key={item.channel_id}
                    className="comment"
                    style={{
                      cursor: 'pointer',
                      padding: '6px 8px',
                      borderRadius: 4,
                      marginBottom: 4,
                      alignItems: 'center'
                    }}
                    onClick={() => handleSelectChannel(item)}
                  >
                    {item.avatar ? (
                      <img
                        src={item.avatar}
                        alt={item.title}
                        style={{ width: 28, height: 28, borderRadius: 14, objectFit: 'cover' }}
                      />
                    ) : (
                      <div className="comment-avatar">
                        {source === 'youtube' ? 'YT' : 'TG'}
                      </div>
                    )}
                    <div className="comment-content" style={{ flex: 1, minWidth: 0 }}>
                      <b>{item.title}</b>
                      <p className="muted" style={{ margin: 0, fontSize: 9 }}>
                        {item.handle} {item.subscribers > 0 ? `· ${formatNumber(item.subscribers)} ${source === 'telegram' ? 'members' : 'subs'}` : ''}
                      </p>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>

          <button
            className="header-button"
            onClick={handleCycleRange}
            title="Click to cycle time window"
          >
            {RANGE_LABELS[range] || range.toUpperCase()}
            <ChevronDown size={12} />
          </button>

          <button
            className="header-icon"
            onClick={handleBellClick}
            title={data?.alerts?.length ? `${data.alerts.length} active alerts` : 'Notifications'}
          >
            <Bell size={17} />
          </button>

          <button
            className="header-icon"
            onClick={() => setTheme(theme === 'dark' ? 'light' : 'dark')}
            title="Toggle theme"
          >
            {theme === 'dark' ? <Moon size={17} /> : <Sun size={17} />}
          </button>
        </header>

        {/* CINEMATIC INTRODUCTION - ONLY DISPLAYED ON OVERVIEW */}
        {pathname === '/' && (
          <section className="hero">
            <div className="hero-grid"></div>

            <div className="hero-content">
              <div className="hero-logo">
                <Activity size={38} />
              </div>

              <div className="eyebrow">[ SMAP ARCHITECTURE ]</div>

              <h1>SMAP</h1>
              <h2>Decode Conversations. Discover Intelligence.</h2>

              <p>
                AI-Powered {source === 'youtube' ? 'YouTube' : 'Telegram'} Intelligence Platform engineering
                conversational clarity and multi-dimensional audience telemetry.
              </p>

              <div className="hero-message">
                <Sparkles size={15} />
                Transforming social conversations into meaningful intelligence.
              </div>

              <button className="primary-button" onClick={scrollToDashboard}>
                INITIALIZE TELEMETRY HUD ↓
              </button>
            </div>

            <button className="scroll-indicator" onClick={scrollToDashboard}>
              SCROLL TO EXPLORE
              <span><ChevronDown size={17} /></span>
            </button>
          </section>
        )}

        {/* MAIN DASHBOARD SHELL & ROUTER VIEW */}
        <section id="dashboard" className="dashboard">
          <Routes>
            <Route path="/" element={<Overview {...sharedProps} />} />
            <Route path="/channel-analytics" element={<ChannelAnalytics {...sharedProps} />} />
            <Route path="/audience" element={<AudienceInsights {...sharedProps} />} />
            <Route path="/sentiment" element={<SentimentAnalysis {...sharedProps} />} />
            <Route path="/emotions" element={<EmotionAnalysis {...sharedProps} />} />
            <Route path="/comments" element={<CommentsIntelligence {...sharedProps} />} />
            <Route path="/topics" element={<TopicsAndTrends {...sharedProps} />} />
            <Route path="/reports" element={<Reports {...sharedProps} />} />
            <Route path="/settings" element={<Settings {...sharedProps} />} />
          </Routes>

          <footer>
            SMAP · {source === 'youtube' ? 'YOUTUBE' : 'TELEGRAM'} INTELLIGENCE
            <span>{isMock ? 'MOCK DATA' : data ? 'LIVE DATA' : 'STANDBY'}</span>
          </footer>
        </section>
      </main>

      {notification && <div className="toast">{notification}</div>}
    </div>
  );
}
