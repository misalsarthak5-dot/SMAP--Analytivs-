import React, { useState, useEffect } from 'react';
import { Database, Eye, Users, Gauge, Play } from 'lucide-react';
import {
  AreaChart, Area, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer
} from 'recharts';
import { fetchChannelHistory } from '../api/client';

export default function ChannelAnalytics({ data, formatNumber, formatDelta, source }) {
  const [history, setHistory] = useState([]);
  const channel = data?.channel || {};
  const kpis = data?.kpis || {};
  const topVideos = data?.top_videos || [];
  const releaseVelocity = data?.release_velocity || [];

  useEffect(() => {
    let ignore = false;
    if (channel.id) {
      fetchChannelHistory(channel.id)
        .then((res) => {
          if (!ignore && res?.snapshots?.length > 0) {
            setHistory(
              res.snapshots.map((s) => ({
                date: s.timestamp ? s.timestamp.slice(5, 10) : 'Snap',
                subscribers: s.subscribers || 0,
                views: s.total_views || 0
              }))
            );
          }
        })
        .catch(() => {
          // offline
        });
    }
    return () => {
      ignore = true;
    };
  }, [channel.id]);

  if (!data) {
    return (
      <div className="channel-card" style={{ padding: '42px 24px', textAlign: 'center' }}>
        <div className="eyebrow">[ CHANNEL ARCHIVAL ENGINE ]</div>
        <h2 style={{ margin: '14px 0 8px' }}>
          {source === 'telegram' ? 'Search any Telegram channel to begin' : 'Search any YouTuber to begin'}
        </h2>
        <p className="muted" style={{ maxWidth: 520, margin: '0 auto' }}>
          {source === 'telegram'
            ? 'Historical snapshots, post cadence benchmarking, and lifetime viewership trajectory will populate once a channel is selected.'
            : 'Historical snapshots, upload cadence benchmarking, and lifetime viewership trajectory will populate once a channel is selected.'}
        </p>
      </div>
    );
  }


  const chartData = history.length > 0
    ? history
    : (data.audience_trajectory || []).map((t) => ({
        date: t.date ? t.date.slice(5) : 'Day',
        subscribers: channel.subscribers || 0,
        views: t.views || 0
      }));

  return (
    <>
      <div className="channel-card">
        <div className="channel-banner" style={{ height: 60 }}>
          <span>● CHANNEL ARCHIVAL TELEMETRY</span>
        </div>
        <div className="channel-content" style={{ marginTop: -20, padding: '0 22px 16px' }}>
          <div className="creator-details" style={{ paddingTop: 10 }}>
            <div className="eyebrow">[ LONGITUDINAL ANALYTICS ENGINE ]</div>
            <h2>{channel.name || 'Channel Analytics'}</h2>
            <p>
              High-resolution snapshot history, upload cadence benchmarking, and lifetime viewership trajectory.
            </p>
          </div>
        </div>
      </div>

      <section className="kpi-grid">
        <div className="kpi-card">
          <div className="kpi-heading">
            {source === 'telegram' ? 'LIFETIME MEMBERS' : 'LIFETIME SUBSCRIBERS'}
            <Users size={17} />
          </div>
          <strong>{formatNumber(channel.subscribers)}</strong>
          {kpis.subscribers?.delta != null ? <small>↗ {formatDelta(kpis.subscribers.delta, kpis.subscribers.delta_pct)}</small> : <small style={{ opacity: 0 }}>—</small>}
        </div>

        <div className="kpi-card">
          <div className="kpi-heading">
            LIFETIME VIEWS
            <Eye size={17} />
          </div>
          <strong>{formatNumber(channel.total_views)}</strong>
          {kpis.total_views?.delta != null ? <small>↗ {formatDelta(kpis.total_views.delta, kpis.total_views.delta_pct)}</small> : <small style={{ opacity: 0 }}>—</small>}
        </div>

        <div className="kpi-card">
          <div className="kpi-heading">
            {source === 'telegram' ? 'POST CADENCE' : 'UPLOAD CADENCE'}
            <Database size={17} />
          </div>
          <strong>{kpis.catalog_scale?.cadence || '—'}</strong>
          <small>{channel.video_count != null ? `${channel.video_count} ${source === 'telegram' ? 'Total Posts' : 'Total Uploads'}` : '—'}</small>
        </div>

        <div className="kpi-card">
          <div className="kpi-heading">
            ENGAGEMENT BENCHMARK
            <Gauge size={17} />
          </div>
          <strong>{kpis.engagement_rate?.value != null ? `${(kpis.engagement_rate.value * 100).toFixed(2)}%` : '—'}</strong>
          <small style={{ opacity: 0 }}>—</small>
        </div>

        <div className="kpi-card">
          <div className="kpi-heading">
            {source === 'telegram' ? 'AVG VIEWS / POST' : 'AVG VIEWS / UPLOAD'}
            <Play size={17} />
          </div>
          <strong>{formatNumber(kpis.avg_views_per_upload?.value)}</strong>
          <small style={{ opacity: 0 }}>—</small>
        </div>

        <div className="kpi-card">
          <div className="kpi-heading">
            NODE IDENTITY
            <Database size={17} />
          </div>
          <strong>{channel.country || 'GLOBAL'}</strong>
          <small>{channel.category || 'Creator'}</small>
        </div>
      </section>

      <section className="two-column">
        <div className="panel">
          <div className="eyebrow">● SNAPSHOT TRAJECTORY HISTORY</div>
          <h3>Historical Telemetry Trend</h3>
          <p className="muted">Tracked subscriber and viewership expansion across SQLite telemetry snapshots</p>

          <div className="growth-chart">
            {chartData.length >= 2 ? (
              <ResponsiveContainer width="100%" height="100%">
                <AreaChart data={chartData}>
                  <defs>
                    <linearGradient id="viewsFill" x1="0" y1="0" x2="0" y2="1">
                      <stop offset="0%" stopColor="#438cf9" stopOpacity={0.4} />
                      <stop offset="100%" stopColor="#438cf9" stopOpacity={0.01} />
                    </linearGradient>
                  </defs>
                  <CartesianGrid stroke="#26354a" strokeDasharray="3 5" />
                  <XAxis dataKey="date" stroke="#8292aa" />
                  <YAxis hide />
                  <Tooltip />
                  <Area dataKey="views" stroke="#438cf9" fill="url(#viewsFill)" strokeWidth={2} />
                </AreaChart>
              </ResponsiveContainer>
            ) : (
              <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', height: '100%', color: 'var(--muted)', fontSize: 11 }}>
                Awaiting multiple snapshots to render longitudinal trend line.
              </div>
            )}
          </div>
        </div>

        <div className="panel">
          <div className="eyebrow">{source === 'telegram' ? 'APEX POST INTEL' : 'APEX VIDEO INTEL'}</div>
          <h3>{source === 'telegram' ? 'Top Performing Posts' : 'Top Performing Uploads'}</h3>
          <div className="video-list">
            {topVideos.length > 0 ? (
              topVideos.map((video) => (
                <div className="video-card" key={video.title}>
                  {video.thumbnail ? (
                    <img src={video.thumbnail} alt={video.title} />
                  ) : (
                    <div style={{ width: 80, height: 45, background: 'var(--panel2)', borderRadius: 3, display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: 9, color: 'var(--muted)', textAlign: 'center', padding: 2 }}>
                      {source === 'telegram' ? 'POST' : 'VIDEO'}
                    </div>
                  )}
                  <div className="video-details">
                    <b>{video.title}</b>
                    <small>{formatNumber(video.views)} views · {formatNumber(video.likes)} {source === 'telegram' ? 'reactions' : 'likes'}</small>
                    <small>{formatNumber(video.comments)} {source === 'telegram' ? 'forwards/replies' : 'comments'}</small>
                  </div>
                </div>
              ))
            ) : (
              <p className="muted" style={{ fontSize: 11 }}>
                {source === 'telegram' ? 'No top posts available.' : 'No top videos available.'}
              </p>
            )}
          </div>
        </div>
      </section>

      <div className="panel">
        <div className="eyebrow">CHRONO-VELOCITY BREAKDOWN</div>
        <h3>{source === 'telegram' ? 'Recent Posts Velocity Analysis' : 'Recent Uploads Velocity Analysis'}</h3>
        <div className="release-list" style={{ marginTop: 16 }}>
          {releaseVelocity.length > 0 ? (
            releaseVelocity.map((item) => (
              <span key={item.number || item.title}>
                #{item.number} <b>{item.title}</b>
                <small>
                  {formatNumber(item.views || item.views_per_day)} views ({item.vs_avg_pct >= 0 ? '+' : ''}{item.vs_avg_pct}% vs avg)
                </small>
              </span>
            ))
          ) : (
            <span className="muted" style={{ fontSize: 10 }}>
              {source === 'telegram' ? 'No post velocity data available.' : 'No upload velocity data available.'}
            </span>
          )}
        </div>
      </div>
    </>
  );
}
