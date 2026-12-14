import React from 'react';

export default function EmotionAnalysis({ data, source }) {
  if (!data) {
    return (
      <div className="channel-card" style={{ padding: '42px 24px', textAlign: 'center' }}>
        <div className="eyebrow">[ COGNITIVE AFFECT ENGINE ]</div>
        <h2 style={{ margin: '14px 0 8px' }}>
          {source === 'telegram' ? 'Search any Telegram channel to begin' : 'Search any YouTuber to begin'}
        </h2>
        <p className="muted" style={{ maxWidth: 520, margin: '0 auto' }}>
          7-vector cognitive affect breakdown, question curiosity metrics, and affect correlations will populate once a channel is selected.
        </p>
      </div>
    );
  }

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

  const topVideos = data.top_videos || [];

  const dominantEntry = Object.entries(emotions).reduce((a, b) => (b[1] > a[1] ? b : a), ['', 0]);
  const dominantLabel = dominantEntry[0] ? (dominantEntry[0].charAt(0).toUpperCase() + dominantEntry[0].slice(1)) : '—';
  const dominantPct = dominantEntry[1] || 0;

  return (
    <>
      <div className="channel-card">
        <div className="channel-banner" style={{ height: 60 }}>
          <span>● MULTI-VECTOR AFFECTIVE NEURAL TELEMETRY</span>
        </div>
        <div className="channel-content" style={{ marginTop: -20, padding: '0 22px 16px' }}>
          <div className="creator-details" style={{ paddingTop: 10 }}>
            <div className="eyebrow">[ COGNITIVE EMOTION SPECTRUM ]</div>
            <h2>Emotion Analysis & Cognitive Affect</h2>
            <p>
              Deep RoBERTa lexical decomposition categorizing community commentary across 7 nuanced psychological vectors.
            </p>
          </div>
        </div>
      </div>

      <section className="two-column">
        <div className="panel">
          <div className="eyebrow">◉ 7-VECTOR EMOTIONAL SPECTRUM</div>
          <h3>Aggregated Cognitive Spectrum</h3>
          <p className="muted">Multi-vector affect breakdown totaling 100%</p>

          <div className="emotion-list" style={{ marginTop: 20 }}>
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
        </div>

        <div className="panel">
          <div className="eyebrow">◈ AFFECTIVE CORRELATION BY UPLOAD</div>
          <h3>Dominant Emotion by Video</h3>
          <p className="muted">Leading uploads evaluated across comment sentiment</p>

          <div className="video-list" style={{ marginTop: 14 }}>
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
                    <small>Dominant Vector: {dominantLabel}</small>
                    <div className="meter" style={{ height: 4, marginTop: 4 }}>
                      <i style={{ width: `${Math.min(100, Math.round(dominantPct))}%` }} />
                    </div>
                  </div>
                </div>
              ))
            ) : (
              <p className="muted" style={{ fontSize: 11 }}>No upload affect correlation available.</p>
            )}
          </div>
        </div>
      </section>
    </>
  );
}
