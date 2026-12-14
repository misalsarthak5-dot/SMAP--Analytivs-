import React from 'react';
import {
  Users, Eye, Database, Zap, Brain, Gauge, RefreshCw, Download
} from 'lucide-react';
import {
  AreaChart, Area, XAxis, YAxis, CartesianGrid, Tooltip,
  ResponsiveContainer, PieChart, Pie, Cell
} from 'recharts';
import { exportDashboardPdf } from '../utils/exportPdf';

export default function Overview({
  data,
  loading,
  error,
  refresh,
  isMock,
  source,
  range,
  setRange,
  notify,
  formatNumber,
  formatDelta
}) {
  // ── 1. LOADING STATE ────────────────────────────────────────────────────────
  if (loading && !data) {
    return (
      <div className="channel-card" style={{ padding: '36px 24px', textAlign: 'center' }}>
        <div className="eyebrow">[ TELEMETRY STREAM INGESTION ]</div>
        <h2 style={{ margin: '14px 0 8px' }}>
          Ingesting & Analyzing {source === 'telegram' ? 'Telegram' : 'Channel'} Telemetry...
        </h2>
        <p className="muted" style={{ maxWidth: 540, margin: '0 auto 20px' }}>
          {source === 'telegram'
            ? 'Querying Telegram API, fetching recent messages and discussion comments, and running multi-lingual NLP models.'
            : 'Querying YouTube API, fetching video metadata, extracting comments, and running multi-lingual NLP models (sentiment, 7-vector emotion, and intent clustering).'}
        </p>
        <div className="meter" style={{ height: 4, maxWidth: 320, margin: '0 auto' }}>
          <i style={{ width: '65%' }} />
        </div>
      </div>
    );
  }

  // ── 2. ERROR STATE ──────────────────────────────────────────────────────────
  if (error && !data) {
    return (
      <div className="channel-card" style={{ borderColor: '#ffaaa3', padding: '32px 24px' }}>
        <div className="eyebrow" style={{ color: '#ffaaa3' }}>[ TELEMETRY INGESTION ERROR ]</div>
        <h2 style={{ margin: '12px 0 8px' }}>Telemetry Stream Unavailable</h2>
        <p style={{ color: 'var(--text)', marginBottom: 16 }}>{error}</p>
        <p className="muted" style={{ fontSize: 10 }}>
          {source === 'telegram'
            ? 'Verify Telegram API credentials, check that the channel username exists, or ensure the backend service is running.'
            : 'Verify your network connection, ensure the YouTube channel handle or ID is valid, or confirm your YOUTUBE_API_KEY has available quota.'}
        </p>
      </div>
    );
  }

  // ── 3. EMPTY STATE (No search yet) ─────────────────────────────────────────
  if (!data) {
    return (
      <div className="channel-card" style={{ padding: '42px 24px', textAlign: 'center' }}>
        <div className="eyebrow">[ TELEMETRY HUB STANDBY ]</div>
        <h2 style={{ margin: '14px 0 8px' }}>
          {source === 'telegram' ? 'Search any Telegram channel to begin' : 'Search any YouTuber to begin'}
        </h2>
        <p className="muted" style={{ maxWidth: 520, margin: '0 auto' }}>
          {source === 'telegram'
            ? 'Enter a Telegram channel name or @username in the search bar above to launch live telemetry ingestion.'
            : 'Enter a YouTube channel name, @handle, video/channel URL, or Channel ID in the search bar above to launch live telemetry ingestion.'}
        </p>
      </div>
    );
  }

  // ── 4. POPULATED DATA STATE ─────────────────────────────────────────────────
  const channel = data.channel || {};
  const kpis = data.kpis || {};

  const kpiCards = [
    [
      source === 'telegram' ? 'MEMBERS' : 'SUBSCRIBERS',
      formatNumber(kpis.subscribers?.value ?? channel.subscribers),
      formatDelta(kpis.subscribers?.delta, kpis.subscribers?.delta_pct),
      Users
    ],
    [
      'TOTAL VIEWS',
      formatNumber(kpis.total_views?.value ?? channel.total_views),
      formatDelta(kpis.total_views?.delta, kpis.total_views?.delta_pct),
      Eye
    ],
    [
      'CATALOG SCALE',
      channel.video_count != null ? `${channel.video_count} ${source === 'telegram' ? 'Posts' : 'Videos'}` : '—',
      kpis.catalog_scale?.cadence || '',
      Database
    ],
    [
      'ENGAGEMENT RATE',
      kpis.engagement_rate?.value != null ? `${(kpis.engagement_rate.value * 100).toFixed(2)}%` : '—',
      '',
      Zap
    ],
    [
      'ANALYZED TEXT NODES',
      formatNumber(kpis.analyzed_nodes?.value),
      kpis.analyzed_nodes?.delta != null ? `+${formatNumber(kpis.analyzed_nodes.delta)}` : '',
      Brain
    ],
    [
      source === 'telegram' ? 'AVG VIEWS / POST' : 'AVG VIEWS / UPLOAD',
      formatNumber(kpis.avg_views_per_upload?.value),
      '',
      Gauge
    ]
  ];

  const growthData = (data.audience_trajectory || []).map((point) => ({
    day: point.date ? point.date.slice(5) : '—',
    views: point.views ?? 0,
    forecast: point.forecast ?? null
  }));

  const releaseVelocity = data.release_velocity || [];
  const topVideos = data.top_videos || [];

  const sentiment = data.sentiment || { positive: 0, neutral: 0, negative: 0, total_analyzed: 0 };
  const sentimentData = [
    { name: 'Positive', value: sentiment.positive ?? 0, color: '#55dff2' },
    { name: 'Neutral', value: sentiment.neutral ?? 0, color: '#8096bd' },
    { name: 'Negative', value: sentiment.negative ?? 0, color: '#ffaaa3' }
  ];

  const emotions = data.emotions || {};
  const emotionList = [
    ['Joy / Enthusiasm', emotions.joy ?? 0],
    ['Curiosity / Surprise', emotions.curiosity ?? 0],
    ['Neutral / Informative', emotions.neutral ?? 0],
    ['Skepticism / Disgust', emotions.skepticism ?? 0],
    ['Frustration / Anger', emotions.frustration ?? 0],
    ['Sadness', emotions.sadness ?? 0],
    ['Fear / Caution', emotions.fear ?? 0]
  ];

  const topics = data.topics || [];
  const inquiry = data.high_repetition_inquiry;
  const commentsFeed = data.comments || [];
  const geography = data.geography || { estimated: true, distribution: [], peak_window: '—' };

  const relativeSync = data.fetched_at ? `${new Date(data.fetched_at).toLocaleTimeString()}` : '—';
  const activeSince = channel.published_at ? channel.published_at.slice(0, 7) : '—';

  return (
    <>
      {/* WARNING NOTIFICATION IF MOCK BACKEND DATA */}
      {isMock && (
        <div className="channel-card" style={{ borderColor: 'var(--blue)', marginBottom: 16 }}>
          <div className="channel-content" style={{ marginTop: 0, padding: 14 }}>
            <div className="creator-details" style={{ paddingTop: 0 }}>
              <div className="eyebrow" style={{ color: 'var(--blue)' }}>
                [ MOCK DATA NOTICE ]
              </div>
              <p style={{ margin: 0, fontSize: 10 }}>
                Currently displaying fallback data. Add your <code>YOUTUBE_API_KEY</code> in <code>backend/.env</code> to unlock live API intelligence.
              </p>
            </div>
          </div>
        </div>
      )}

      {/* ERROR NOTICE IF RETRY FAILED */}
      {error && (
        <div className="channel-card" style={{ borderColor: '#ffaaa3', marginBottom: 16 }}>
          <div className="channel-content" style={{ marginTop: 0, padding: 14 }}>
            <div className="creator-details" style={{ paddingTop: 0 }}>
              <div className="eyebrow" style={{ color: '#ffaaa3' }}>[ TELEMETRY ERROR ]</div>
              <p style={{ color: '#ffaaa3', margin: 0, fontSize: 10 }}>{error}</p>
            </div>
          </div>
        </div>
      )}

      {/* CHANNEL CARD */}
      <section className="channel-card">
        <div
          className="channel-banner"
          style={channel.banner_url ? { backgroundImage: `linear-gradient(90deg, #08111f66, #08111faa), url(${channel.banner_url})` } : undefined}
        >
          <span>
            ● TELEMETRY SYNC: {relativeSync} · {isMock ? 'MOCK DATA' : 'LIVE DATA'}
          </span>
        </div>

        <div className="channel-content">
          {channel.avatar_url ? (
            <img className="creator-image" src={channel.avatar_url} alt={channel.name} />
          ) : (
            <div className="creator-image" style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', background: 'var(--panel2)', fontSize: 24, fontWeight: 'bold' }}>
              {channel.name ? channel.name.slice(0, 2).toUpperCase() : 'YT'}
            </div>
          )}

          <div className="creator-details">
            <div className="verified">
              ◈ {channel.country || 'GLOBAL'} · Active since {activeSince}
            </div>

            <h2>{channel.name || 'Unnamed Channel'}</h2>

            <div className="category">
              ✣ {channel.category || 'Creator'}
            </div>

            <p>{channel.description || 'No description available for this channel.'}</p>

            <div className="channel-meta">
              <span>{source === 'telegram' ? 'Members' : 'Subscribers'} <b>{formatNumber(channel.subscribers)}</b></span>
              <span>Total Views <b>{formatNumber(channel.total_views)}</b></span>
              <span>Catalog <b>{channel.video_count != null ? `${channel.video_count} ${source === 'telegram' ? 'Posts' : 'Videos'}` : '—'}</b></span>
              <span>Telemetry Sync <b>{relativeSync}</b></span>
            </div>
          </div>

          <div className="channel-actions">
            <button
              className="primary-button"
              onClick={() => {
                notify('Deep neural rescan initiated...');
                refresh({ depth: 'deep', refresh: true });
              }}
              disabled={loading}
            >
              <RefreshCw size={14} className={loading ? 'spin' : ''} />
              {loading ? 'Processing...' : 'Deep Neural Re-scan'}
            </button>

            <button
              className="secondary-button"
              onClick={() => {
                notify('Exporting telemetry PDF...');
                exportDashboardPdf('dashboard', `${channel.name || 'SMAP'}-Telemetry`);
              }}
            >
              <Download size={14} /> Export Telemetry PDF
            </button>
          </div>
        </div>
      </section>

      {/* KPI CARDS */}
      <section className="kpi-grid">
        {kpiCards.map(([title, value, delta, Icon]) => (
          <div className="kpi-card" key={title}>
            <div className="kpi-heading">
              {title}
              <Icon size={17} />
            </div>
            <strong>{value}</strong>
            {delta ? <small>↗ {delta}</small> : <small style={{ opacity: 0 }}>—</small>}
          </div>
        ))}
      </section>

      {/* AUDIENCE AND VIDEO ANALYTICS */}
      <section className="two-column">
        <div className="panel">
          <div className="eyebrow">● STREAM HUD // VIEWERSHIP ENGINE</div>

          <div className="panel-title-row">
            <h3>Audience Trajectory</h3>
            <div className="range-tabs">
              {['24h', '7d', '30d', '90d'].map((tab) => (
                <button
                  key={tab}
                  className={range === tab ? 'selected' : ''}
                  onClick={() => setRange(tab)}
                >
                  {tab.toUpperCase()}
                </button>
              ))}
            </div>
          </div>

          <div className="chart-legend">
            <span>● Actual telemetry</span>
            <span>● AI forecast</span>
          </div>

          <div className="growth-chart">
            {growthData.length >= 2 ? (
              <ResponsiveContainer width="100%" height="100%">
                <AreaChart data={growthData}>
                  <defs>
                    <linearGradient id="blueFill" x1="0" y1="0" x2="0" y2="1">
                      <stop offset="0%" stopColor="#55dff2" stopOpacity={0.4} />
                      <stop offset="100%" stopColor="#55dff2" stopOpacity={0.01} />
                    </linearGradient>
                  </defs>
                  <CartesianGrid stroke="#26354a" strokeDasharray="3 5" />
                  <XAxis dataKey="day" stroke="#8292aa" />
                  <YAxis hide />
                  <Tooltip />
                  <Area
                    dataKey="forecast"
                    stroke="#8aa9ff"
                    strokeDasharray="5 5"
                    fill="none"
                  />
                  <Area
                    dataKey="views"
                    stroke="#55dff2"
                    fill="url(#blueFill)"
                    strokeWidth={2}
                  />
                </AreaChart>
              </ResponsiveContainer>
            ) : (
              <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', height: '100%', color: 'var(--muted)', fontSize: 11 }}>
                Insufficient upload history in selected window to render trajectory projection.
              </div>
            )}
          </div>

          <div className="release-index">
            <span>{source === 'telegram' ? 'RECENT POSTS VELOCITY' : 'RELEASE VELOCITY CHRONO-INDEX'}</span>
            <div className="release-list">
              {releaseVelocity.length > 0 ? (
                releaseVelocity.slice(0, 4).map((item) => (
                  <span key={item.number || item.title}>
                    #{item.number} <b>{item.title}</b>
                    <small>
                      {formatNumber(item.views || item.views_per_day)} views ({item.vs_avg_pct >= 0 ? '+' : ''}{item.vs_avg_pct}%)
                    </small>
                  </span>
                ))
              ) : (
                <span className="muted" style={{ fontSize: 10 }}>
                  {source === 'telegram' ? 'No recent post velocity available.' : 'No recent upload velocity available in selected range.'}
                </span>
              )}
            </div>
          </div>
        </div>

        <div className="panel">
          <div className="eyebrow">{source === 'telegram' ? 'APEX POST INTEL' : 'APEX VIDEO INTEL'}</div>
          <h3>{source === 'telegram' ? 'Top Posts' : 'Performance Index'}</h3>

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
                {source === 'telegram' ? 'No top posts available.' : 'No top videos available in selected range.'}
              </p>
            )}
          </div>
        </div>
      </section>

      {/* SENTIMENT / EMOTION / TOPICS */}
      <section className="three-column">
        <div className="panel">
          <div className="eyebrow">◉ TELEMETRY DIAGNOSTIC</div>
          <h3>Sentiment Telemetry</h3>
          <p className="muted">
            {data?.analysis_pending
              ? 'Analyzing neural sentiment...'
              : `${data?.analysis_basis === 'posts' ? 'Based on post text · ' : ''}Across ${formatNumber(sentiment.total_analyzed)} parsed nodes`}
          </p>

          {data?.analysis_pending || !data?.sentiment ? (
            <div style={{ padding: '36px 0', textAlign: 'center' }}>
              <div className="meter" style={{ height: 4, maxWidth: 200, margin: '0 auto 12px' }}>
                <i style={{ width: '45%' }} />
              </div>
              <p className="muted" style={{ fontSize: 10 }}>Inference in progress...</p>
            </div>
          ) : (
            <>
              <div className="donut-wrap">
                <ResponsiveContainer width="100%" height="100%">
                  <PieChart>
                    <Pie
                      data={sentimentData}
                      dataKey="value"
                      innerRadius="65%"
                      outerRadius="90%"
                      paddingAngle={2}
                    >
                      {sentimentData.map((item) => (
                        <Cell key={item.name} fill={item.color} />
                      ))}
                    </Pie>
                    <Tooltip />
                  </PieChart>
                </ResponsiveContainer>
                <div className="donut-label">
                  <strong>{Math.round(sentiment.positive ?? 0)}%</strong>
                  <small>POSITIVE</small>
                </div>
              </div>

              {sentimentData.map((item) => (
                <div className="legend-row" key={item.name}>
                  <span>
                    <i style={{ background: item.color }} /> {item.name}
                  </span>
                  <b>{item.value}%</b>
                </div>
              ))}
            </>
          )}
        </div>

        <div className="panel">
          <div className="eyebrow">◉ NEURAL COGNITION</div>
          <h3>Emotion Spectrum</h3>
          <p className="muted">
            {data?.analysis_pending ? 'Classifying emotion vectors...' : 'Multi-vector lexical classification'}
          </p>

          {data?.analysis_pending || !data?.emotions ? (
            <div style={{ padding: '36px 0', textAlign: 'center' }}>
              <div className="meter" style={{ height: 4, maxWidth: 200, margin: '0 auto 12px' }}>
                <i style={{ width: '60%' }} />
              </div>
              <p className="muted" style={{ fontSize: 10 }}>Mapping 7 emotion vectors...</p>
            </div>
          ) : (
            <div className="emotion-list">
              {emotionList.map(([name, value]) => (
                <div key={name}>
                  <div className="emotion-label">
                    <span>{name}</span><b>{value}%</b>
                  </div>
                  <div className="meter">
                    <i style={{ width: `${value}%` }} />
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>

        <div className="panel">
          <div className="eyebrow"># TOPICAL CLUSTERING</div>
          <h3>Community Inquiries</h3>
          <p className="muted">
            {data?.analysis_pending ? 'Clustering semantic inquiries...' : 'Semantic tags and frequent questions'}
          </p>

          {data?.analysis_pending ? (
            <div style={{ padding: '36px 0', textAlign: 'center' }}>
              <div className="meter" style={{ height: 4, maxWidth: 200, margin: '0 auto 12px' }}>
                <i style={{ width: '35%' }} />
              </div>
              <p className="muted" style={{ fontSize: 10 }}>Extracting discussion themes...</p>
            </div>
          ) : (
            <>
              <div className="topics">
                {topics.length > 0 ? (
                  topics.map((t) => (
                    <span key={t.tag || t}>{t.tag || t}</span>
                  ))
                ) : (
                  <span className="muted" style={{ fontSize: 10 }}>No topical clusters identified.</span>
                )}
              </div>

              <div className="inquiry">
                <b>◉ HIGH REPETITION INQUIRY</b>
                {inquiry?.question ? (
                  <>
                    <p>"{inquiry.question}"</p>
                    <small>✦ {inquiry.suggested_reply || 'AI SUGGESTED PINNED REPLY'}</small>
                  </>
                ) : (
                  <p className="muted" style={{ fontSize: 10 }}>No repetitive question clusters detected.</p>
                )}
              </div>
            </>
          )}
        </div>
      </section>

      {/* COMMENTS AND GEOGRAPHY */}
      <section className="two-column">
        <div className="panel">
          <div className="eyebrow">LIVE TELEMETRY STREAM</div>
          <h3>{data?.analysis_basis === 'posts' ? 'Parsed Post Intelligence' : 'Parsed Comment Intelligence'}</h3>
          {data?.analysis_basis === 'posts' && (
            <p className="muted" style={{ marginTop: -4, marginBottom: 8, fontSize: 10 }}>
              Based on post text
            </p>
          )}

          {data?.analysis_pending ? (
            <div style={{ padding: '36px 0', textAlign: 'center' }}>
              <div className="meter" style={{ height: 4, maxWidth: 240, margin: '0 auto 12px' }}>
                <i style={{ width: '50%' }} />
              </div>
              <p className="muted" style={{ fontSize: 10 }}>Ingesting and parsing audience comments...</p>
            </div>
          ) : commentsFeed.length > 0 ? (
            commentsFeed.slice(0, 6).map((c, idx) => (
              <div className="comment" key={c.handle || idx}>
                <div className="comment-avatar">{c.avatar_initials || '◈'}</div>
                <div className="comment-content">
                  <b>{c.handle || c.author}</b>
                  <p>{c.text}</p>
                </div>
                <span>{c.intent || 'NEUTRAL'}</span>
              </div>
            ))
          ) : (
            <p className="muted" style={{ fontSize: 11 }}>
              {data?.analysis_basis === 'posts' ? 'No parsed posts available.' : 'No parsed comments available.'}
            </p>
          )}
        </div>

        <div className="panel">
          <div className="eyebrow">◎ GEOGRAPHIC TOPOLOGY</div>
          <h3>Global Distribution</h3>
          {source === 'telegram' || data?.geography?.geo_available === false ? (
            <p className="muted" style={{ fontSize: 11, padding: '14px 0' }}>
              Not available for Telegram
            </p>
          ) : (
            <>
              {geography.estimated && (
                <p className="muted" style={{ marginTop: -4, marginBottom: 10 }}>
                  Estimated from comment language
                </p>
              )}

              {geography.distribution && geography.distribution.length > 0 ? (
                geography.distribution.map((item) => (
                  <div className="geo-row" key={item.region}>
                    <div><span>{item.region}</span><b>{item.pct}%</b></div>
                    <div className="meter">
                      <i style={{ width: `${item.pct}%` }} />
                    </div>
                  </div>
                ))
              ) : (
                <p className="muted" style={{ fontSize: 11 }}>No regional geographic data available.</p>
              )}
            </>
          )}

          <div className="peak">
            <b>◉ PEAK HEAT WINDOW</b>
            <h4>{geography.peak_window || '—'}</h4>
            <p>Audience activity window.</p>
          </div>
        </div>
      </section>
    </>
  );
}
