"""
Emotion analysis using j-hartmann/emotion-english-distilroberta-base.

Maps raw model labels to the 7 SMAP UI labels.
Model is pre-loaded at server startup as a singleton and cached.
"""

from __future__ import annotations

import os
import re
import hashlib
import threading
from typing import Optional
from contextlib import nullcontext
from .. import cache

_pipeline = None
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
                        model="j-hartmann/emotion-english-distilroberta-base",
                        device=-1,          # CPU
                        top_k=None,
                        truncation=True,
                        max_length=128,
                    )
                except Exception as exc:
                    print(f"[Emotion] Pipeline init failed, falling back to heuristics: {exc}", flush=True)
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


# Model labels → SMAP UI labels
_LABEL_MAP = {
    "joy":      "joy",
    "surprise": "curiosity",   # "boost" for questions handled below
    "neutral":  "neutral",
    "disgust":  "skepticism",
    "anger":    "frustration",
    "sadness":  "sadness",
    "fear":     "fear",
    # aliases sometimes returned
    "love":     "joy",
    "optimism": "joy",
}

_QUESTION_RE = re.compile(
    r"\b(what|when|where|who|why|how|is|are|was|were|does|do|did|can|could|would|will)\b.*\?",
    re.IGNORECASE,
)


def _is_question(text: str) -> bool:
    return bool(_QUESTION_RE.search(text)) or text.strip().endswith("?")


_JOY_WORDS = {"great", "love", "amazing", "awesome", "happy", "excited", "congrats", "good", "best", "fire", "cool"}
_FRUST_WORDS = {"hate", "angry", "annoyed", "frustrating", "fix", "useless", "terrible", "worst", "stop"}
_SKEPTIC_WORDS = {"doubt", "fake", "skeptical", "unsure", "really", "cap", "misleading", "scam"}
_SAD_WORDS = {"sad", "unfortunate", "miss", "rip", "sorry", "depressing", "cry"}
_FEAR_WORDS = {"scared", "fear", "danger", "risky", "warning", "creepy", "worried", "anxious"}


def _heuristic_emotion(text: str) -> dict:
    if _is_question(text):
        return {"label": "curiosity", "score": 0.85}
    words = set(text.lower().split())
    if words & _JOY_WORDS:
        return {"label": "joy", "score": 0.8}
    if words & _FRUST_WORDS:
        return {"label": "frustration", "score": 0.8}
    if words & _SKEPTIC_WORDS:
        return {"label": "skepticism", "score": 0.75}
    if words & _SAD_WORDS:
        return {"label": "sadness", "score": 0.75}
    if words & _FEAR_WORDS:
        return {"label": "fear", "score": 0.75}
    return {"label": "neutral", "score": 0.7}


def analyse_batch(texts: list[str], comment_ids: list[str] = None) -> list[dict]:
    """
    Returns one dict per text with the dominant SMAP emotion label and its score.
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
        cached = cache.get_comment_nlp(f"emo:{cid}")
        if cached:
            results[i] = cached
            continue

        trimmed = (text or "").strip()
        if len(trimmed) < 3 or not any(c.isalnum() for c in trimmed):
            h = _heuristic_emotion(trimmed)
            results[i] = h
            cache.set_comment_nlp(f"emo:{cid}", h)
            continue

        to_infer_texts.append(trimmed)
        to_infer_indices.append(i)
        to_infer_cids.append(cid)

    if not to_infer_texts:
        return results

    pipe = _get_pipeline()
    if not pipe:
        for i, text, cid in zip(to_infer_indices, to_infer_texts, to_infer_cids):
            h = _heuristic_emotion(text)
            results[i] = h
            cache.set_comment_nlp(f"emo:{cid}", h)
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
            h = _heuristic_emotion(text)
            results[i] = h
            cache.set_comment_nlp(f"emo:{cid}", h)
        return results

    # Map sorted predictions back to unique texts
    unique_results: list[dict] = [None] * len(unique_texts)
    for orig_unique_idx, text, pred in zip(sorted_indices, sorted_unique_texts, raw_predictions):
        # Apply question curiosity boost
        if _is_question(text):
            for entry in pred:
                if entry["label"].lower() == "surprise":
                    entry["score"] = min(1.0, entry["score"] + 0.15)
        best = max(pred, key=lambda x: x["score"])
        mapped = _LABEL_MAP.get(best["label"].lower(), "neutral")
        unique_results[orig_unique_idx] = {
            "label": mapped,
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
            cache_batch[f"emo:{cid}"] = res

    cache.set_comment_nlp_batch(cache_batch)
    return results


def aggregate(emotion_labels: list[str]) -> dict:
    """
    Turn a list of per-comment emotion labels into 7-label percentages summing to 100.
    """
    total = len(emotion_labels)
    ui_labels = ["joy", "curiosity", "neutral", "skepticism", "frustration", "sadness", "fear"]
    if total == 0:
        return {k: 0.0 for k in ui_labels}

    counts = {k: 0 for k in ui_labels}
    for label in emotion_labels:
        mapped = _LABEL_MAP.get(label.lower(), "neutral")
        if mapped in counts:
            counts[mapped] += 1

    pcts = {k: round(v / total * 100, 1) for k, v in counts.items()}
    # Normalise so sum == 100
    total_pct = sum(pcts.values())
    if total_pct > 0 and total_pct != 100.0:
        diff = round(100.0 - total_pct, 1)
        # Add rounding difference to the dominant bucket
        dominant = max(pcts, key=pcts.get)
        pcts[dominant] = round(pcts[dominant] + diff, 1)
    return pcts
