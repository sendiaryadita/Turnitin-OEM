"""Evaluate the synthetic V2 hard-negative fixture with a fixed V3 checkpoint."""
import argparse
import csv
import hashlib
import json
from collections import Counter, defaultdict
from pathlib import Path
from statistics import median
from time import perf_counter

import numpy as np

from benchmark_academic_v3_claims import CHECKPOINT, MAX_LENGTH, THRESHOLD, FIXTURE as V1
from benchmark_cross_encoder import CrossEncoder, checkpoint_info, digest, metrics, norm, score_split

FIXTURE = Path(__file__).resolve().parent / "fixtures" / "academic_v3_hard_negative_v2.csv"
SPLITS = ("train", "calibration", "holdout")
POSITIVE = {"paraphrase_high_overlap", "paraphrase_low_overlap"}
NEGATIVE = {"negation", "number", "unit", "population", "object", "effect_direction",
            "scope", "different_outcome"}
BASELINE = {
    "source": "user-reported Windows run on 32 synthetic V1 pairs",
    "threshold": THRESHOLD, "tp": 8, "tn": 1, "fp": 19, "fn": 4,
    "precision": 8 / 27, "recall": 8 / 12, "fpr": 19 / 20, "paraphrase_recall": 4 / 8,
    "by_category": {
        "exact_copy": {"tp": 4, "support": 4},
        "paraphrase_high_overlap": {"tp": 4, "support": 4},
        "paraphrase_low_overlap": {"tp": 0, "support": 4},
        "contradiction_negation": {"fp": 4, "support": 4},
        "different_number": {"fp": 4, "support": 4},
        "different_population": {"fp": 4, "support": 4},
        "different_claim_scope": {"fp": 4, "support": 4},
        "same_topic_different_claim": {"fp": 3, "support": 4},
    },
}


def read_rows(path):
    fields = {"pair_id", "family", "split", "text_a", "text_b", "label", "category", "rationale"}
    with path.open(encoding="utf-8-sig", newline="") as source:
        reader = csv.DictReader(source)
        if not fields <= set(reader.fieldnames or ()):
            raise ValueError("Missing V2 fixture columns")
        return [{field: (row[field] or "").strip() for field in fields} for row in reader]


def validate(rows, baseline_path=V1):
    with baseline_path.open(encoding="utf-8-sig", newline="") as source:
        baseline_text = {norm(row[key]) for row in csv.DictReader(source) for key in ("text_a", "text_b")}
    ids, pairs, text_families = set(), set(), {}
    families = defaultdict(list)
    for row in rows:
        a, b = norm(row["text_a"]), norm(row["text_b"])
        pair = tuple(sorted((a, b)))
        category = row["category"]
        if (not all(row.values()) or row["split"] not in SPLITS or category not in POSITIVE | NEGATIVE
                or row["label"] != str(int(category in POSITIVE))):
            raise ValueError(f"Invalid row: {row['pair_id']}")
        if a == b or row["pair_id"] in ids or pair in pairs:
            raise ValueError(f"Duplicate, reversed, or identical pair: {row['pair_id']}")
        for value in pair:
            if value in baseline_text or text_families.setdefault(value, row["family"]) != row["family"]:
                raise ValueError(f"Shared text across families or with V1: {row['pair_id']}")
        ids.add(row["pair_id"])
        pairs.add(pair)
        families[row["family"]].append(row)
    if len(rows) < 80:
        raise ValueError("Expected at least 80 pairs")
    counts = {split: Counter() for split in SPLITS}
    for family, group in families.items():
        categories = Counter(row["category"] for row in group)
        if len({row["split"] for row in group}) != 1 or len({norm(row["text_a"]) for row in group}) != 1:
            raise ValueError(f"Family crosses splits or has inconsistent anchors: {family}")
        if any(categories[key] != 2 for key in POSITIVE) or sum(categories[key] for key in NEGATIVE) != 4:
            raise ValueError(f"Expected four positive and four negative pairs in {family}")
        counts[group[0]["split"]].update(categories)
    if any(set(count) != POSITIVE | NEGATIVE for count in counts.values()):
        raise ValueError("Every split must cover each category")
    return {"pairs": len(rows), "families": len(families), "by_split_category": counts}


def summarize(rows, scores):
    scores = np.asarray(scores, dtype=float)
    if scores.shape != (len(rows),) or not np.isfinite(scores).all():
        raise ValueError("Expected one finite raw logit per pair")
    labels = np.array([int(row["label"]) for row in rows])
    index = np.arange(len(rows))
    overall = metrics(labels, scores, THRESHOLD)
    categories = {key: metrics(labels[subset], scores[subset], THRESHOLD)
                  for key in sorted(POSITIVE | NEGATIVE)
                  if (subset := index[[row["category"] == key for row in rows]]).size}
    for category, report in categories.items():
        values = [float(score) for row, score in zip(rows, scores) if row["category"] == category]
        report.update(min_logit=min(values), median_logit=median(values), max_logit=max(values))
    families = defaultdict(lambda: {0: [], 1: []})
    for row, score in zip(rows, scores):
        families[row["family"]][int(row["label"])].append(score)
    wins = [float(positive > negative) + .5 * float(positive == negative)
            for group in families.values() for positive in group[1] for negative in group[0]]
    return {**overall, "paraphrase_recall": overall["recall"], "within_family_order_accuracy": float(np.mean(wins)),
            "by_category": categories}


def evaluate(rows, checkpoint):
    if not (checkpoint / "config.json").is_file():
        raise ValueError(f"Local checkpoint/config.json unavailable at {checkpoint}")
    model = CrossEncoder(str(checkpoint.resolve()), max_length=MAX_LENGTH, device="cpu",
                         local_files_only=True, trust_remote_code=False)
    if model.num_labels != 1:
        raise ValueError("Expected a single-logit Academic V3 checkpoint")
    pairs = [(row["text_a"], row["text_b"], int(row["label"]), row["category"]) for row in rows]
    tokens = model.tokenizer([p[0] for p in pairs], [p[1] for p in pairs],
                             add_special_tokens=True, truncation=False, verbose=False)["input_ids"]
    oversized = [row["pair_id"] for row, ids in zip(rows, tokens) if len(ids) > MAX_LENGTH]
    if oversized:
        raise ValueError(f"Pairs exceed {MAX_LENGTH} tokens: {', '.join(oversized)}")
    start = perf_counter()
    _, scores = score_split(model, pairs)
    elapsed = perf_counter() - start
    report = summarize(rows, scores)
    by_split = {}
    for split in SPLITS:
        indices = [i for i, row in enumerate(rows) if row["split"] == split]
        by_split[split] = summarize([rows[i] for i in indices], scores[indices])
    return {**report, "by_split": by_split, "device": "cpu", "max_length": MAX_LENGTH,
            "inference_seconds": elapsed, "checkpoint": checkpoint_info(checkpoint),
            "pairs": [{"pair_id": row["pair_id"], "raw_logit": float(score)}
                      for row, score in zip(rows, scores)]}


def export_review(rows, output):
    # Stable blind order independent of category. No gold labels or rationale.
    ordered = sorted(rows, key=lambda row: hashlib.sha256(row["pair_id"].encode()).hexdigest())
    output.mkdir(exist_ok=True, parents=True)
    review_a, review_b = (output / f"review-{name}.csv" for name in ("A", "B"))
    if review_a.exists() or review_b.exists():
        raise ValueError("Review sheets already exist")
    for path in (review_a, review_b):
        with path.open("x", encoding="utf-8-sig", newline="") as file:
            writer = csv.writer(file)
            writer.writerow(("review_id", "text_a", "text_b", "decision", "reason"))
            for index, row in enumerate(ordered, 1):
                writer.writerow((f"v2-{index:03}", row["text_a"], row["text_b"], "", ""))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--checkpoint", type=Path, default=CHECKPOINT)
    parser.add_argument("--validate-only", action="store_true")
    parser.add_argument("--export-review", type=Path, help="Directory for two blank review sheets")
    args = parser.parse_args()
    try:
        rows = read_rows(FIXTURE)
        summary = validate(rows)
        if args.export_review:
            export_review(rows, args.export_review)
        result = None if args.validate_only else evaluate(rows, args.checkpoint)
        print(json.dumps({
            "v1_baseline": BASELINE,
            "v2": {**summary, "fixture_sha256": digest(FIXTURE),
                   "labels": "synthetic_design_labels_human_review_pending", "cross_encoder": result},
        }, ensure_ascii=False, indent=2, allow_nan=False))
    except (ValueError, OSError, RuntimeError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
