"""
Sentiment analysis using cardiffnlp/twitter-xlm-roberta-base-sentiment.

Supports multilingual comments (Hindi/Hinglish, English, etc.).
Model is pre-loaded at server startup as a singleton and cached.
"""

from __future__ import annotations

import os
import hashlib
import threading
from typing import Optional
from contextlib import nullcontext
from .. import cache

_pipeline = None  # cached pipeline singleton
_pipeline_lock = threading.Lock()


def _get_pipeline():
    global _pipeline
    if _pipeline is None:
        with _pipeline_lock:
            if _pipeline is None:
                try:
                    import torch
                    torch.set_num_threads(os.cpu_count() or 4)
                    from transformers import pipeline
                    _pipeline = pipeline(
                        "text-classification",
                        model="cardiffnlp/twitter-xlm-roberta-base-sentiment",
                        tokenizer="cardiffnlp/twitter-xlm-roberta-base-sentiment",
                        device=-1,          # CPU
                        top_k=None,         # return all labels with scores
                        truncation=True,
                        max_length=128,
                    )
                except Exception as exc:
                    print(f"[Sentiment] Pipeline init failed, falling back to heuristics: {exc}", flush=True)
                    _pipeline = False
    return _pipeline


def warmup() -> None:
    """Pre-load model at server startup and run a dummy warm-up inference."""
    try:
        import torch
        torch.set_num_threads(os.cpu_count() or 4)
    except Exception:
        pass
    pipe = _get_pipeline()
    if pipe:
        try:
            import torch
            with torch.inference_mode():
                pipe(["Warmup inference initialization"], batch_size=1, truncation=True, max_length=128)
        except Exception:
            pass


LABEL_MAP = {
    "positive": "positive",
    "neutral": "neutral",
    "negative": "negative",
    "LABEL_0": "negative",
    "LABEL_1": "neutral",
    "LABEL_2": "positive",
    "Negative": "negative",
    "Neutral": "neutral",
    "Positive": "positive",
}


def _normalise(lbl: str) -> str:
    return LABEL_MAP.get(lbl, LABEL_MAP.get(lbl.lower(), "neutral"))


_POS_WORDS = {"great", "good", "love", "amazing", "awesome", "excellent", "fascinating", "helpful", "thanks", "best"}
_NEG_WORDS = {"bad", "terrible", "worst", "hate", "issue", "bug", "broken", "poor", "boring", "wrong", "fail"}


def _heuristic_sentiment(text: str) -> dict:
    words = set(text.lower().split())
    pos_count = len(words & _POS_WORDS)
    neg_count = len(words & _NEG_WORDS)
    if pos_count > neg_count:
        return {"label": "positive", "score": 0.8}
    elif neg_count > pos_count:
        return {"label": "negative", "score": 0.8}
    return {"label": "neutral", "score": 0.6}


def analyse_batch(texts: list[str], comment_ids: list[str] = None) -> list[dict]:
    """
    Returns a list of dicts, one per text:
        {"label": "positive"|"neutral"|"negative", "score": float}
    """
    if not texts:
        return []

    if comment_ids is None or len(comment_ids) != len(texts):
        comment_ids = [hashlib.md5(t.encode("utf-8", errors="ignore")).hexdigest() for t in texts]

    results = [None] * len(texts)
    to_infer_texts: list[str] = []
    to_infer_indices: list[int] = []
    to_infer_cids: list[str] = []

    # 1. Check cache and filter out trivially short/empty comments
    for i, (text, cid) in enumerate(zip(texts, comment_ids)):
        cached = cache.get_comment_nlp(f"sent:{cid}")
        if cached:
            results[i] = cached
            continue

        trimmed = (text or "").strip()
        if len(trimmed) < 3 or not any(c.isalnum() for c in trimmed):
            h = _heuristic_sentiment(trimmed)
            results[i] = h
            cache.set_comment_nlp(f"sent:{cid}", h)
            continue

        to_infer_texts.append(trimmed)
        to_infer_indices.append(i)
        to_infer_cids.append(cid)

    if not to_infer_texts:
        return results

    pipe = _get_pipeline()
    if not pipe:
        for i, text, cid in zip(to_infer_indices, to_infer_texts, to_infer_cids):
            h = _heuristic_sentiment(text)
            results[i] = h
            cache.set_comment_nlp(f"sent:{cid}", h)
        return results

    # 2. Deduplicate unique texts before running inference
    unique_text_to_orig: dict[str, list[int]] = {}
    for local_idx, txt in enumerate(to_infer_texts):
        unique_text_to_orig.setdefault(txt, []).append(local_idx)

    unique_texts = list(unique_text_to_orig.keys())

    # 3. Sort by length before batching to minimize batch padding overhead
    sorted_pairs = sorted(enumerate(unique_texts), key=lambda x: len(x[1]))
    sorted_unique_texts = [p[1] for p in sorted_pairs]
    sorted_indices = [p[0] for p in sorted_pairs]

    try:
        import torch
        ctx = torch.inference_mode()
    except Exception:
        ctx = nullcontext()

    try:
        with ctx:
            raw_predictions = pipe(
                sorted_unique_texts,
                batch_size=64,
                truncation=True,
                max_length=128,
            )
    except Exception:
        for i, text, cid in zip(to_infer_indices, to_infer_texts, to_infer_cids):
            h = _heuristic_sentiment(text)
            results[i] = h
            cache.set_comment_nlp(f"sent:{cid}", h)
        return results

    # Map sorted predictions back to unique texts
    unique_results: list[dict] = [None] * len(unique_texts)
    for orig_unique_idx, pred in zip(sorted_indices, raw_predictions):
        best = max(pred, key=lambda x: x["score"])
        unique_results[orig_unique_idx] = {
            "label": _normalise(best["label"]),
            "score": round(best["score"], 4),
        }

    # Map unique results back to original indices and cache
    cache_batch = {}
    for orig_unique_idx, res in enumerate(unique_results):
        txt = unique_texts[orig_unique_idx]
        for local_idx in unique_text_to_orig[txt]:
            global_idx = to_infer_indices[local_idx]
            cid = to_infer_cids[local_idx]
            results[global_idx] = res
            cache_batch[f"sent:{cid}"] = res

    cache.set_comment_nlp_batch(cache_batch)
    return results


def aggregate(sentiment_labels: list[str]) -> dict:
    """
    Given a list of "positive"/"neutral"/"negative" labels,
    return percentage breakdown summing to 100.
    """
    total = len(sentiment_labels)
    if total == 0:
        return {"positive": 0.0, "neutral": 0.0, "negative": 0.0, "total_analyzed": 0}
    pos = round(sentiment_labels.count("positive") / total * 100, 1)
    neg = round(sentiment_labels.count("negative") / total * 100, 1)
    neu = round(100 - pos - neg, 1)
    return {
        "positive": pos,
        "neutral": neu,
        "negative": neg,
        "total_analyzed": total,
    }
