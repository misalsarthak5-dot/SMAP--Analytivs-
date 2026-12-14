import React from 'react';
import { ResponsiveContainer, PieChart, Pie, Cell, Tooltip } from 'recharts';

export default function SentimentAnalysis({ data, formatNumber, source }) {
  if (!data) {
    return (
      <div className="channel-card" style={{ padding: '42px 24px', textAlign: 'center' }}>
        <div className="eyebrow">[ SENTIMENT COGNITION ENGINE ]</div>
        <h2 style={{ margin: '14px 0 8px' }}>
          {source === 'telegram' ? 'Search any Telegram channel to begin' : 'Search any YouTuber to begin'}
        </h2>
        <p className="muted" style={{ maxWidth: 520, margin: '0 auto' }}>
          Cross-lingual polarity breakdown, sentiment indices, and community reaction streams will populate once a channel is selected.
        </p>
      </div>
    );
  }

  const sentiment = data.sentiment || { positive: 0, neutral: 0, negative: 0, total_analyzed: 0 };
  const sentimentData = [
    { name: 'Positive', value: sentiment.positive ?? 0, color: '#55dff2' },
    { name: 'Neutral', value: sentiment.neutral ?? 0, color: '#8096bd' },
    { name: 'Negative', value: sentiment.negative ?? 0, color: '#ffaaa3' }
  ];

  const comments = data.comments || [];
  const positiveComments = comments.filter((c) => c.sentiment === 'positive' || c.intent === 'POSITIVE').slice(0, 3);
  const negativeComments = comments.filter((c) => c.sentiment === 'negative' || c.intent === 'NEGATIVE' || c.intent === 'CONSTRUCTIVE').slice(0, 3);
  const topVideos = data.top_videos || [];

  return (
    <>
      <div className="channel-card">
        <div className="channel-banner" style={{ height: 60 }}>
          <span>● MULTI-LINGUAL SENTIMENT TELEMETRY</span>
        </div>
        <div className="channel-content" style={{ marginTop: -20, padding: '0 22px 16px' }}>
          <div className="creator-details" style={{ paddingTop: 10 }}>
            <div className="eyebrow">[ ROBUST SENTIMENT TELEMETRY COCKPIT ]</div>
            <h2>Sentiment Analysis & Lexical Health</h2>
            <p>
              Neural cross-lingual sentiment extraction via cardiffnlp/twitter-xlm-roberta model with Hinglish and multilingual tokenization.
            </p>
          </div>
        </div>
      </div>

      <section className="two-column">
        <div className="panel">
          <div className="eyebrow">◉ GLOBAL POLARITY DISTRIBUTION</div>
          <h3>Aggregated Sentiment</h3>
          <p className="muted">Across {formatNumber(sentiment.total_analyzed)} parsed comments</p>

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
        </div>

        <div className="panel">
          <div className="eyebrow">⚡ VIDEO-LEVEL SENTIMENT INDEX</div>
          <h3>Sentiment by Video</h3>
          <p className="muted">Polarity dispersion across leading uploads</p>

          <div className="video-list">
            {topVideos.length > 0 ? (
              topVideos.map((video) => (
                <div className="video-card" key={video.title}>
                  {video.thumbnail ? (
                    <img src={video.thumbnail} alt={video.title} />
                  ) : (
                    <div style={{ width: 80, height: 45, background: 'var(--panel2)', borderRadius: 3 }} />
                  )}
                  <div className="video-details" style={{ width: '100%' }}>
                    <b>{video.title}</b>
                    <small>{Math.round(sentiment.positive)}% Positive · {Math.round(sentiment.negative)}% Critical</small>
                    <div className="meter" style={{ height: 5, marginTop: 4 }}>
                      <i style={{ width: `${sentiment.positive}%` }} />
                    </div>
                  </div>
                </div>
              ))
            ) : (
              <p className="muted" style={{ fontSize: 11 }}>No video sentiment data available.</p>
            )}
          </div>
        </div>
      </section>

      <section className="two-column">
        <div className="panel">
          <div className="eyebrow">✓ POSITIVE REINFORCEMENT SIGNALS</div>
          <h3>Highest Affinity Community Feedback</h3>
          <div className="comment-feed" style={{ marginTop: 14 }}>
            {positiveComments.length > 0 ? (
              positiveComments.map((c, idx) => (
                <div className="comment" key={c.handle || idx}>
                  <div className="comment-avatar">{c.avatar_initials || '◈'}</div>
                  <div className="comment-content">
                    <b>{c.handle || c.author}</b>
                    <p>{c.text}</p>
                  </div>
                  <span style={{ color: 'var(--cyan)' }}>POSITIVE</span>
                </div>
              ))
            ) : (
              <p className="muted">No positive signals captured in current comments.</p>
            )}
          </div>
        </div>

        <div className="panel">
          <div className="eyebrow">▲ CONSTRUCTIVE & CRITICAL FEEDBACK</div>
          <h3>Optimization Signals & Friction Points</h3>
          <div className="comment-feed" style={{ marginTop: 14 }}>
            {negativeComments.length > 0 ? (
              negativeComments.map((c, idx) => (
                <div className="comment" key={c.handle || idx}>
                  <div className="comment-avatar">{c.avatar_initials || '◈'}</div>
                  <div className="comment-content">
                    <b>{c.handle || c.author}</b>
                    <p>{c.text}</p>
                  </div>
                  <span style={{ color: '#ffaaa3' }}>{c.intent || 'NEGATIVE'}</span>
                </div>
              ))
            ) : (
              <p className="muted">No critical or constructive friction points captured.</p>
            )}
          </div>
        </div>
      </section>
    </>
  );
}
