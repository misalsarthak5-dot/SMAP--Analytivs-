import React, { useState, useMemo } from 'react';
import { Search, ChevronLeft, ChevronRight } from 'lucide-react';

export default function CommentsIntelligence({ data, source }) {
  const [searchTerm, setSearchTerm] = useState('');
  const [intentFilter, setIntentFilter] = useState('ALL');
  const [sentimentFilter, setSentimentFilter] = useState('ALL');
  const [page, setPage] = useState(1);
  const pageSize = 8;

  const comments = data?.comments;

  const filtered = useMemo(() => {
    const list = comments || [];
    return list.filter((c) => {
      const matchSearch = searchTerm === '' ||
        (c.text && c.text.toLowerCase().includes(searchTerm.toLowerCase())) ||
        (c.author && c.author.toLowerCase().includes(searchTerm.toLowerCase())) ||
        (c.handle && c.handle.toLowerCase().includes(searchTerm.toLowerCase()));

      const matchIntent = intentFilter === 'ALL' || c.intent === intentFilter;
      const matchSentiment = sentimentFilter === 'ALL' ||
        (c.sentiment && c.sentiment.toLowerCase() === sentimentFilter.toLowerCase());

      return matchSearch && matchIntent && matchSentiment;
    });
  }, [comments, searchTerm, intentFilter, sentimentFilter]);

  if (!data) {
    return (
      <div className="channel-card" style={{ padding: '42px 24px', textAlign: 'center' }}>
        <div className="eyebrow">[ COMMENTS INTELLIGENCE ENGINE ]</div>
        <h2 style={{ margin: '14px 0 8px' }}>
          {source === 'telegram' ? 'Search any Telegram channel to begin' : 'Search any YouTuber to begin'}
        </h2>
        <p className="muted" style={{ maxWidth: 520, margin: '0 auto' }}>
          Searchable, intention-classified feed with multi-dimensional filtering across sentiment, questions, and critique will populate once a channel is selected.
        </p>
      </div>
    );
  }


  const totalPages = Math.max(1, Math.ceil(filtered.length / pageSize));
  const currentItems = filtered.slice((page - 1) * pageSize, page * pageSize);

  const intents = ['ALL', 'POSITIVE', 'INQUIRY', 'CONSTRUCTIVE', 'NEGATIVE', 'SPAM'];
  const sentiments = ['ALL', 'POSITIVE', 'NEUTRAL', 'NEGATIVE'];

  return (
    <>
      <div className="channel-card">
        <div className="channel-banner" style={{ height: 60 }}>
          <span>● {data?.analysis_basis === 'posts' ? 'PARSED POST TEXT INTELLIGENCE' : 'PARSED CONVERSATIONAL INTELLIGENCE'}</span>
        </div>
        <div className="channel-content" style={{ marginTop: -20, padding: '0 22px 16px' }}>
          <div className="creator-details" style={{ paddingTop: 10 }}>
            <div className="eyebrow">[ INTENT & TEXT MINING ]</div>
            <h2>{data?.analysis_basis === 'posts' ? 'Post Intelligence Stream' : 'Comments Intelligence Stream'}</h2>
            <p>
              {data?.analysis_basis === 'posts'
                ? 'Searchable, intention-classified feed based on channel post text.'
                : 'Searchable, intention-classified comment stream with multi-dimensional filtering across sentiment, questions, and critique.'}
            </p>
          </div>
        </div>
      </div>

      <div className="panel">
        <div className="panel-title-row" style={{ flexWrap: 'wrap', gap: 12 }}>
          <div className="search" style={{ maxWidth: 350 }}>
            <Search size={15} />
            <input
              placeholder="Search comments by keyword, author, handle..."
              value={searchTerm}
              onChange={(e) => {
                setSearchTerm(e.target.value);
                setPage(1);
              }}
            />
          </div>

          <div style={{ display: 'flex', gap: 12, flexWrap: 'wrap' }}>
            <div className="range-tabs">
              {intents.map((i) => (
                <button
                  key={i}
                  className={intentFilter === i ? 'selected' : ''}
                  onClick={() => {
                    setIntentFilter(i);
                    setPage(1);
                  }}
                >
                  {i}
                </button>
              ))}
            </div>

            <div className="range-tabs">
              {sentiments.map((s) => (
                <button
                  key={s}
                  className={sentimentFilter === s ? 'selected' : ''}
                  onClick={() => {
                    setSentimentFilter(s);
                    setPage(1);
                  }}
                >
                  {s}
                </button>
              ))}
            </div>
          </div>
        </div>

        <div style={{ marginTop: 18 }}>
          {currentItems.length > 0 ? (
            currentItems.map((c, idx) => (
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
            <p className="muted" style={{ padding: '24px 0', textAlign: 'center' }}>
              No comments match the specified search or filter criteria.
            </p>
          )}
        </div>

        {/* PAGINATION CONTROLS */}
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginTop: 18, borderTop: '1px solid var(--border)', paddingTop: 12 }}>
          <span className="muted" style={{ fontSize: 9 }}>
            Showing {filtered.length === 0 ? 0 : (page - 1) * pageSize + 1}–{Math.min(filtered.length, page * pageSize)} of {filtered.length} filtered items
          </span>

          <div style={{ display: 'flex', gap: 8 }}>
            <button
              className="secondary-button"
              disabled={page <= 1}
              onClick={() => setPage((p) => Math.max(1, p - 1))}
            >
              <ChevronLeft size={13} /> Prev
            </button>
            <button
              className="secondary-button"
              disabled={page >= totalPages}
              onClick={() => setPage((p) => Math.min(totalPages, p + 1))}
            >
              Next <ChevronRight size={13} />
            </button>
          </div>
        </div>
      </div>
    </>
  );
}
