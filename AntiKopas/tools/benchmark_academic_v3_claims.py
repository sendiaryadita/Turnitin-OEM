"""Rank and classify fixed Academic V3 claim pairs offline."""
import argparse
import csv
import json
from collections import defaultdict
from importlib.metadata import version
from pathlib import Path
from time import perf_counter

from benchmark_cross_encoder import CrossEncoder, ROOT, checkpoint_info, digest, metrics, norm, score_split

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer

THRESHOLD = 2.3541
MAX_LENGTH = 512
FIXTURE = Path(__file__).resolve().parent / "fixtures" / "academic_v3_claim_pairs.csv"
CHECKPOINT = ROOT / "models" / "antikopas-cross-encoder-academic-v3"
PARAPHRASES = {"paraphrase_high_overlap", "paraphrase_low_overlap"}
POSITIVE = {"exact_copy"} | PARAPHRASES
CATEGORIES = POSITIVE | {
    "same_topic_different_claim", "contradiction_negation", "different_number",
    "different_population", "different_claim_scope",
}


def read_claims(path):
    required = {"pair_id", "claim_id", "text_a", "text_b", "label", "category"}
    with path.open(encoding="utf-8-sig", newline="") as source:
        reader = csv.DictReader(source)
        if not required <= set(reader.fieldnames or ()):
            raise ValueError("Invalid claim CSV columns")
        rows = [{field: (row[field] or "").strip() for field in required} for row in reader]
    groups = defaultdict(list)
    seen_ids, seen_pairs = set(), set()
    for row in rows:
        category = row["category"]
        pair = tuple(sorted((norm(row["text_a"]), norm(row["text_b"]))))
        if (not all(row.values()) or row["pair_id"] in seen_ids or pair in seen_pairs
                or category not in CATEGORIES or row["label"] != str(int(category in POSITIVE))
                or (pair[0] == pair[1]) != (category == "exact_copy")):
            raise ValueError(f"Invalid or duplicate diagnostic pair {row['pair_id']!r}")
        seen_ids.add(row["pair_id"])
        seen_pairs.add(pair)
        groups[row["claim_id"]].append(row)
    if len(groups) != 4 or any(
        len(group) != 8 or {row["category"] for row in group} != CATEGORIES
        or len({row["text_a"] for row in group}) != 1
        for group in groups.values()
    ):
        raise ValueError("Expected four fixed claims with one candidate per category")
    return rows, groups


def ranking_report(rows, groups):
    count = len(rows)
    vectorizer = TfidfVectorizer(ngram_range=(1, 2), token_pattern=r"(?u)\b\w+\b")
    vectors = vectorizer.fit_transform(
        [row["text_a"] for row in rows] + [row["text_b"] for row in rows]
    )
    similarities = np.asarray(vectors[:count].multiply(vectors[count:]).sum(axis=1)).ravel()
    scores = {row["pair_id"]: float(score) for row, score in zip(rows, similarities)}
    ranks = {}
    for group in groups.values():
        ordered = sorted(group, key=lambda row: (-scores[row["pair_id"]], norm(row["text_b"])))
        ranks.update({row["pair_id"]: index for index, row in enumerate(ordered, 1)})
    top_k = {}
    for k in (1, 3, 6):
        included = {category: sum(
            ranks[row["pair_id"]] <= k for row in rows if row["category"] == category
        ) for category in sorted(CATEGORIES)}
        top_k[k] = {
            "included_by_category": included,
            "positive_recall": sum(included[c] for c in POSITIVE) / 12,
            "paraphrase_recall": sum(included[c] for c in PARAPHRASES) / 8,
        }
    return {
        "method": "tfidf_lexical_proxy", "candidates_per_claim": 8, "top_k": top_k,
        "pairs": [{"pair_id": key, "score": score, "rank": ranks[key]} for key, score in scores.items()],
    }


def classification_report(rows, scores):
    scores = np.asarray(scores, dtype=float)
    if scores.shape != (len(rows),) or not np.isfinite(scores).all():
        raise ValueError("Expected one finite logit per pair")
    labels = np.array([int(row["label"]) for row in rows])
    categories = np.array([row["category"] for row in rows])
    paraphrase_mask = np.isin(categories, sorted(PARAPHRASES))
    by_category = {}
    for category in sorted(CATEGORIES):
        mask = categories == category
        by_category[category] = metrics(labels[mask], scores[mask], THRESHOLD)
    return {
        **metrics(labels, scores, THRESHOLD),
        "by_category": by_category,
        "paraphrase_recall": metrics(labels[paraphrase_mask], scores[paraphrase_mask], THRESHOLD)["recall"],
        "pairs": [{"pair_id": row["pair_id"], "raw_logit": float(score)} for row, score in zip(rows, scores)],
    }


def evaluate_checkpoint(rows, path):
    if not (path / "config.json").is_file():
        raise ValueError(f"Local checkpoint/config.json unavailable at {path}")
    info = checkpoint_info(path)
    model = CrossEncoder(str(path.resolve()), max_length=MAX_LENGTH, device="cpu",
                         local_files_only=True, trust_remote_code=False)
    if model.num_labels != 1:
        raise ValueError("Expected a single-logit checkpoint")
    pairs = [(row["text_a"], row["text_b"], int(row["label"]), row["category"]) for row in rows]
    token_ids = model.tokenizer(
        [a for a, _, _, _ in pairs], [b for _, b, _, _ in pairs], truncation=False, verbose=False,
    )["input_ids"]
    start = perf_counter()
    _, scores = score_split(model, pairs)
    elapsed = perf_counter() - start
    return {
        **classification_report(rows, scores),
        "checkpoint": info, "max_length": MAX_LENGTH, "device": "cpu",
        "pairs_over_token_limit": sum(len(ids) > MAX_LENGTH for ids in token_ids),
        "inference_seconds": elapsed, "batch_size": 16,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--checkpoint", type=Path, default=CHECKPOINT)
    parser.add_argument("--ranking-only", action="store_true")
    args = parser.parse_args()
    try:
        rows, groups = read_claims(FIXTURE)
        start = perf_counter()
        ranking = ranking_report(rows, groups)
        ranking["elapsed_seconds"] = perf_counter() - start
        output = {
            "fixture_sha256": digest(FIXTURE), "pairs": len(rows),
            "dependencies": {package: version(package) for package in (
                "torch", "sentence-transformers", "numpy", "scikit-learn",
            )},
            "ranking": ranking,
            "cross_encoder": None if args.ranking_only else evaluate_checkpoint(rows, args.checkpoint),
        }
        print(json.dumps(output, ensure_ascii=False, indent=2, allow_nan=False))
    except (OSError, RuntimeError, ValueError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
