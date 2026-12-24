"""
Evaluation module for measuring screening quality on a labeled validation dataset.

Computes precision, recall, F1-score, accuracy, and per-sample error analysis
without making unsubstantiated accuracy claims.
"""

from __future__ import annotations

from typing import Any, Dict, List


def evaluate_predictions(
    ground_truth: List[int],
    scores: List[float],
    threshold: float = 70.0,
) -> Dict[str, Any]:
    """
    Evaluate binary relevance predictions (1 = relevant, 0 = not relevant)
    using a score threshold.
    """
    if len(ground_truth) != len(scores) or not ground_truth:
        raise ValueError("ground_truth and scores must be non-empty lists of equal length.")

    tp = fp = tn = fn = 0
    errors: List[Dict[str, Any]] = []

    for idx, (yt, sc) in enumerate(zip(ground_truth, scores)):
        pred = 1 if sc >= threshold else 0
        if pred == 1 and yt == 1:
            tp += 1
        elif pred == 1 and yt == 0:
            fp += 1
            errors.append({"index": idx, "type": "false_positive", "score": sc, "label": yt})
        elif pred == 0 and yt == 1:
            fn += 1
            errors.append({"index": idx, "type": "false_negative", "score": sc, "label": yt})
        else:
            tn += 1

    precision = tp / (tp + fp) if (tp + fp) > 0 else 0.0
    recall = tp / (tp + fn) if (tp + fn) > 0 else 0.0
    f1 = (2 * precision * recall / (precision + recall)) if (precision + recall) > 0 else 0.0
    accuracy = (tp + tn) / len(ground_truth)

    return {
        "threshold": threshold,
        "total_samples": len(ground_truth),
        "tp": tp,
        "fp": fp,
        "tn": tn,
        "fn": fn,
        "precision": round(precision, 4),
        "recall": round(recall, 4),
        "f1_score": round(f1, 4),
        "accuracy": round(accuracy, 4),
        "errors": errors,
    }
