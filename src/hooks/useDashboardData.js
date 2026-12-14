import { useState, useEffect, useCallback, useRef } from 'react';
import { fetchDashboard, fetchDashboardAnalysis } from '../api/client';

export function useDashboardData(source = 'youtube', query = '', range = '30d', depth = 'quick') {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const refreshIntervalMs = Number(import.meta.env.VITE_REFRESH_MS) || 0;
  const abortControllerRef = useRef(null);
  const analysisControllerRef = useRef(null);

  const runAnalysis = useCallback(async (channelQuery, currentSource, currentRange, currentDepth) => {
    if (analysisControllerRef.current) {
      analysisControllerRef.current.abort();
    }
    const ac = new AbortController();
    analysisControllerRef.current = ac;

    try {
      const analysis = await fetchDashboardAnalysis({
        source: currentSource,
        query: channelQuery,
        range: currentRange,
        depth: currentDepth
      });
      if (!ac.signal.aborted) {
        setData((prev) => {
          if (!prev) return prev;
          return {
            ...prev,
            sentiment: analysis.sentiment,
            emotions: analysis.emotions,
            topics: analysis.topics,
            high_repetition_inquiry: analysis.high_repetition_inquiry,
            comments: analysis.comments,
            kpis: {
              ...prev.kpis,
              analyzed_nodes: {
                ...prev.kpis?.analyzed_nodes,
                value: analysis.analyzed_nodes ?? analysis.comments?.length ?? 0
              }
            },
            alerts: analysis.alerts || prev.alerts,
            analysis_basis: analysis.analysis_basis || prev.analysis_basis,
            analysis_pending: false
          };
        });
      }
    } catch (err) {
      if (err.name !== 'AbortError') {
        console.warn('Analysis pipeline deferred fetch error:', err);
      }
    }
  }, []);

  const executeFetch = useCallback(async (isRefresh = false, customDepth = depth) => {
    if (!query || !query.trim()) {
      setData(null);
      setLoading(false);
      setError(null);
      return;
    }

    if (abortControllerRef.current) {
      abortControllerRef.current.abort();
    }
    abortControllerRef.current = new AbortController();

    setLoading(true);
    setError(null);

    try {
      const response = await fetchDashboard({
        source,
        query,
        range,
        depth: customDepth,
        refresh: isRefresh
      });
      setData(response);
      if (query && query.trim()) {
        try {
          localStorage.setItem('smap_last_channel', query.trim());
        } catch {
          // ignore storage errors
        }
      }
      if (response?.analysis_pending) {
        runAnalysis(query, source, range, customDepth);
      }
    } catch (err) {
      if (err.name === 'AbortError') return;
      setError(err.message || 'Failed to fetch telemetry data');
    } finally {
      setLoading(false);
    }
  }, [source, query, range, depth, runAnalysis]);

  useEffect(() => {
    if (!query || !query.trim()) {
      return;
    }

    let ignore = false;
    const run = async () => {
      setLoading(true);
      setError(null);
      try {
        const response = await fetchDashboard({
          source,
          query,
          range,
          depth,
          refresh: false
        });
        if (!ignore) {
          setData(response);
          if (query && query.trim()) {
            try {
              localStorage.setItem('smap_last_channel', query.trim());
            } catch {
              // ignore storage errors
            }
          }
          if (response?.analysis_pending) {
            runAnalysis(query, source, range, depth);
          }
        }
      } catch (err) {
        if (!ignore && err.name !== 'AbortError') {
          setError(err.message || 'Failed to fetch telemetry data');
        }
      } finally {
        if (!ignore) {
          setLoading(false);
        }
      }
    };

    run();

    return () => {
      ignore = true;
      if (analysisControllerRef.current) {
        analysisControllerRef.current.abort();
      }
    };
  }, [source, query, range, depth, runAnalysis]);

  useEffect(() => {
    if (refreshIntervalMs > 0 && query && query.trim()) {
      const timer = setInterval(() => {
        executeFetch(true, depth);
      }, refreshIntervalMs);
      return () => clearInterval(timer);
    }
  }, [refreshIntervalMs, executeFetch, depth, query]);

  const refresh = useCallback((options = {}) => {
    const targetDepth = options.depth || depth;
    const forceRefresh = options.refresh !== undefined ? options.refresh : true;
    return executeFetch(forceRefresh, targetDepth);
  }, [depth, executeFetch]);

  return {
    data: (query && query.trim()) ? data : null,
    loading: (query && query.trim()) ? loading : false,
    error: (query && query.trim()) ? error : null,
    refresh,
    isMock: Boolean(data?.is_mock)
  };
}
