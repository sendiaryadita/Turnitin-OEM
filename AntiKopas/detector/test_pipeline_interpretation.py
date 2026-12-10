from django.test import SimpleTestCase

from .services.full_pipeline import (
    CROSS_THRESHOLD, audit_similarity_evidence, select_passage_candidates,
)


class PipelineInterpretationTests(SimpleTestCase):
    def test_unvalidated_logit_is_not_a_binary_threshold(self):
        self.assertIsNone(CROSS_THRESHOLD)

    def test_conflict_flags_are_separate_from_similarity_scores(self):
        audit = audit_similarity_evidence(
            "Intervensi meningkatkan hasil pada 40 pasien.",
            "Intervensi tidak meningkatkan hasil pada 20 pasien.",
        )
        self.assertEqual(audit["claim_equivalence"], "belum_dinilai")
        self.assertEqual(audit["claim_conflicts"], ["angka", "negasi"])
        self.assertTrue(audit["review_suggested"])
        self.assertEqual(audit["claim_review_dimensions"]["populasi"], "belum_dinilai")
        self.assertEqual(audit["claim_review_dimensions"]["angka"], "indikasi_konflik")
        self.assertNotIn("score", audit)

    def test_multiple_passages_survive_bge_shortlisting(self):
        candidates = select_passage_candidates(
            [0.92, 0.81, 0.79, 0.75, 0.70, float("nan")],
            [0, 0, 0, 0, 1, 1], {0, 1}, [("a",), ("b",)],
        )
        self.assertEqual(
            candidates,
            [(0, 0.92, 0), (0, 0.81, 1), (0, 0.79, 2), (1, 0.70, 4)],
        )
