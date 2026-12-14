import React from 'react';
import { Sparkles } from 'lucide-react';

export default function TopicsAndTrends({ data, source }) {
  if (!data) {
    return (
      <div className="channel-card" style={{ padding: '42px 24px', textAlign: 'center' }}>
        <div className="eyebrow">[ SEMANTIC CLUSTERING ENGINE ]</div>
        <h2 style={{ margin: '14px 0 8px' }}>
          {source === 'telegram' ? 'Search any Telegram channel to begin' : 'Search any YouTuber to begin'}
        </h2>
        <p className="muted" style={{ maxWidth: 520, margin: '0 auto' }}>
          Extracted keyphrase hashtags, high repetition community inquiries, and AI-suggested pinned responses will populate once a channel is selected.
        </p>
      </div>
    );
  }

  const topics = data.topics || [];
  const inquiry = data.high_repetition_inquiry;

  return (
    <>
      <div className="channel-card">
        <div className="channel-banner" style={{ height: 60 }}>
          <span>● SEMANTIC TOPIC EXTRACTION</span>
        </div>
        <div className="channel-content" style={{ marginTop: -20, padding: '0 22px 16px' }}>
          <div className="creator-details" style={{ paddingTop: 10 }}>
            <div className="eyebrow">[ CLUSTERING & THEMATIC VECTORING ]</div>
            <h2>Topics & Trends Discovery</h2>
            <p>
              Automated YAKE keyphrase mining, semantic inquiry clustering, and repeated question frequency indices.
            </p>
          </div>
        </div>
      </div>

      <section className="two-column">
        <div className="panel">
          <div className="eyebrow"># LEADING KEYPHRASE CLUSTERS</div>
          <h3>Extracted Topic Tags</h3>
          <p className="muted">Keyphrases ranked by statistical presence in conversation threads</p>

          <div className="topics" style={{ gap: 9 }}>
            {topics.length > 0 ? (
              topics.map((t) => (
                <span key={t.tag || t} style={{ padding: '8px 12px', fontSize: 10 }}>
                  {t.tag || t} {t.count != null && <b style={{ color: 'var(--blue)' }}>({t.count})</b>}
                </span>
              ))
            ) : (
              <p className="muted" style={{ fontSize: 11 }}>No extracted topic keyphrases available.</p>
            )}
          </div>
        </div>

        <div className="panel">
          <div className="eyebrow">? HIGH REPETITION INQUIRY</div>
          <h3>Dominant Community Question</h3>
          <p className="muted">Clustered via TF-IDF cosine-similarity matrix</p>

          <div className="inquiry" style={{ marginTop: 14 }}>
            {inquiry?.question ? (
              <>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 8 }}>
                  <b>◉ QUESTION CLUSTER</b>
                  {inquiry.count != null && (
                    <span style={{ fontSize: 10, color: 'var(--cyan)' }}>
                      {inquiry.count} occurrences
                    </span>
                  )}
                </div>
                <p style={{ fontSize: 13, color: 'var(--text)', lineHeight: 1.5 }}>
                  "{inquiry.question}"
                </p>
                <div style={{ marginTop: 14, padding: 12, background: 'var(--panel2)', borderRadius: 4, border: '1px solid var(--border)' }}>
                  <small style={{ display: 'flex', alignItems: 'center', gap: 6, color: 'var(--cyan)', fontWeight: 600 }}>
                    <Sparkles size={12} /> AI SUGGESTED PINNED REPLY
                  </small>
                  <p style={{ margin: '6px 0 0', fontSize: 11, color: 'var(--text)' }}>
                    {inquiry.suggested_reply || 'No suggested reply available.'}
                  </p>
                </div>
              </>
            ) : (
              <p className="muted" style={{ fontSize: 11 }}>No high-repetition question patterns detected.</p>
            )}
          </div>
        </div>
      </section>
    </>
  );
}
