"""Conservative TF-IDF nearest-neighbour model for drafts missed by the rules.

Only synthetic examples are fitted. Nothing from the tickets goes into training.
"""
from __future__ import annotations

from collections import Counter
from functools import lru_cache
import json
import math
from pathlib import Path
import re

CORPUS = Path(__file__).resolve().parents[1] / "data" / "routing.json"


def words(text: str, model: dict) -> list[str]:
    ignore = set(model["ignore"].split())
    return [w for w in re.findall("[а-я]{3,}", text.lower().replace("ё", "е"))
            if (len(w) > 3 or w in model["short"]) and w not in ignore]


def trigrams(word: str) -> set[str]:
    word = "^" + word
    return {word[i:i+3] for i in range(len(word)-2)}


def features(tokens: list[str]) -> set[str]:
    return {g for token in tokens for g in trigrams(token)}


def fit(corpus: dict) -> dict:
    """Fit a binary-TF, smoothed-IDF index. Rounding is shared with the browser."""
    df = Counter()
    rows = []
    for dept, topic, examples in corpus["groups"]:
        for sentence in examples:
            grams = features(words(sentence, corpus))
            df.update(grams)
            rows.append([dept, topic, sentence, sorted(grams)])
    # Both vectors carry the same IDF, so the scalar products use IDF squared.
    weight = {g: round((1 + math.log((1 + len(rows))/(1 + df[g])))**2, 6) for g in sorted(df)}
    return {**{k: v for k, v in corpus.items() if k != "groups"},
            "weight": weight, "rows": rows}


@lru_cache(maxsize=1)
def trained_model() -> dict:
    return fit(json.loads(CORPUS.read_text(encoding="utf-8")))


def predict(text: str) -> dict | None:
    model = trained_model()
    tokens = set(words(text, model))
    if len(tokens) < 2:
        return None
    weight = model["weight"]
    query = features(tokens) & weight.keys()
    norm_sq = sum(weight[g] for g in query)
    if not norm_sq:
        return None
    by_dept = {}
    for dept, topic, sentence, grams in model["rows"]:
        common = query.intersection(grams)
        if not common:
            continue
        score = sum(weight[g] for g in common) / math.sqrt(norm_sq * sum(weight[g] for g in grams))
        if dept not in by_dept or score > by_dept[dept][0]:
            by_dept[dept] = (score, dept, topic, sentence, common)
    ranked = sorted(by_dept.values(), reverse=True)
    score, dept, topic, sentence, common = ranked[0]
    if not dept or score < model["threshold"] or (len(ranked) > 1 and score - ranked[1][0] < model["margin"]):
        return None
    # Require evidence from two distinct words, even for a long single match.
    supported = [w for w in tokens if len(trigrams(w) & common) >= 0.5 * len(trigrams(w))]
    if len(supported) < 2:
        return None
    return {"departmentId": dept, "topic": topic, "example": sentence,
            "reason": model["reason"], "score": round(score, 6)}
