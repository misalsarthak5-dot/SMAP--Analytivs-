import React from 'react';

export default function AudienceInsights({ data, formatNumber, source }) {
  if (!data) {
    return (
      <div className="channel-card" style={{ padding: '42px 24px', textAlign: 'center' }}>
        <div className="eyebrow">[ AUDIENCE TOPOLOGY ENGINE ]</div>
        <h2 style={{ margin: '14px 0 8px' }}>
          {source === 'telegram' ? 'Search any Telegram channel to begin' : 'Search any YouTuber to begin'}
        </h2>
        <p className="muted" style={{ maxWidth: 520, margin: '0 auto' }}>
          Geographic distribution, diurnal peak heat windows, and engagement density will populate once a channel is selected.
        </p>
      </div>
    );
  }

  const geography = data.geography || { estimated: true, distribution: [], peak_window: '—' };
  const topVideos = data.top_videos || [];

  return (
    <>
      <div className="channel-card">
        <div className="channel-banner" style={{ height: 60 }}>
          <span>● AUDIENCE TOPOLOGY TELEMETRY</span>
        </div>
        <div className="channel-content" style={{ marginTop: -20, padding: '0 22px 16px' }}>
          <div className="creator-details" style={{ paddingTop: 10 }}>
            <div className="eyebrow">[ GLOBAL PARTICIPATION MATRIX ]</div>
            <h2>Audience Insights & Geographic Telemetry</h2>
            <p>
              Lexical language distribution inference, diurnal audience peak windows, and engagement ratios.
            </p>
          </div>
        </div>
      </div>

      <section className="two-column">
        <div className="panel">
          <div className="eyebrow">◎ GEOGRAPHIC TOPOLOGY</div>
          <h3>Global Audience Distribution</h3>
          {source === 'telegram' || data?.geography?.geo_available === false ? (
            <p className="muted" style={{ fontSize: 11, padding: '14px 0' }}>
              Not available for Telegram
            </p>
          ) : (
            <>
              {geography.estimated && (
                <p className="muted" style={{ marginTop: -4, marginBottom: 12 }}>
                  Estimated from comment language detection & channel registration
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
                <p className="muted" style={{ fontSize: 11 }}>No geographic distribution available for this channel.</p>
              )}
            </>
          )}

          <div className="peak">
            <b>◉ PEAK HEAT WINDOW</b>
            <h4>{geography.peak_window || '—'}</h4>
            <p>
              {source === 'telegram'
                ? 'Computed from hourly UTC post and discussion timestamps.'
                : 'Computed from hourly UTC comment ingestion timestamps.'}
            </p>
          </div>
        </div>

        <div className="panel">
          <div className="eyebrow">{source === 'telegram' ? '⚡ POST ENGAGEMENT RATIOS' : '⚡ VIDEO ENGAGEMENT RATIOS'}</div>
          <h3>{source === 'telegram' ? 'Interaction Density by Post' : 'Interaction Density by Video'}</h3>
          <p className="muted">
            {source === 'telegram'
              ? 'Engagement efficiency calculated as (Reactions + Forwards) / Views'
              : 'Engagement efficiency calculated as (Likes + Comments) / Views'}
          </p>

          <div className="video-list">
            {topVideos.length > 0 ? (
              topVideos.map((video) => {
                const engRatio = video.views > 0
                  ? (((video.likes + video.comments) / video.views) * 100).toFixed(2)
                  : '0.00';
                return (
                  <div className="video-card" key={video.title}>
                    {video.thumbnail ? (
                      <img src={video.thumbnail} alt={video.title} />
                    ) : (
                      <div style={{ width: 80, height: 45, background: 'var(--panel2)', borderRadius: 3, display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: 9, color: 'var(--muted)', textAlign: 'center', padding: 2 }}>
                        {source === 'telegram' ? 'POST' : 'VIDEO'}
                      </div>
                    )}
                    <div className="video-details" style={{ width: '100%' }}>
                      <b>{video.title}</b>
                      <small>{formatNumber(video.views)} views · {engRatio}% interaction</small>
                      <div className="meter" style={{ height: 4, marginTop: 4 }}>
                        <i style={{ width: `${Math.min(100, Number(engRatio) * 10)}%` }} />
                      </div>
                    </div>
                  </div>
                );
              })
            ) : (
              <p className="muted" style={{ fontSize: 11 }}>
                {source === 'telegram' ? 'No post interaction metrics available.' : 'No video interaction metrics available.'}
              </p>
            )}
          </div>

          <div className="peak" style={{ marginTop: 16 }}>
            <b>◎ RETENTION VECTOR</b>
            <h4>Cohort Stability Analysis</h4>
            <p>Audience responsiveness tracks across community commentary interactions.</p>
          </div>
        </div>
      </section>
    </>
  );
}
