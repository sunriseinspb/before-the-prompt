from __future__ import annotations

import json
from pathlib import Path
import tempfile
import unittest

from epistemic_primitives import EpistemicInvariantError, EpistemicLedger
from epistemic_primitives.cli import main as cli_main


class EpistemicPrimitivesTests(unittest.TestCase):
    def test_honest_gap_never_coerces_missing_to_zero(self) -> None:
        with EpistemicLedger() as ledger:
            ledger.record_metric_point("sleep_trial", "2026-12-01", 6.0)
            ledger.record_metric_point("sleep_trial", "2026-12-02", 8.0)
            ledger.record_metric_point("sleep_trial", "2026-12-03", status="skipped", note="flight")
            summary = ledger.summarize_series("sleep_trial", min_observed=3)
            self.assertEqual(summary["observed_count"], 2)
            self.assertEqual(summary["skipped_count"], 1)
            self.assertEqual(summary["gap_dates"], ["2026-12-03"])
            self.assertEqual(summary["verdict"], "abstention")
            self.assertIsNone(summary["mean"])
            self.assertFalse(summary["missing_coerced_to_zero"])

    def test_honest_gap_rejects_numeric_value_on_skipped_day(self) -> None:
        with EpistemicLedger() as ledger:
            with self.assertRaises(EpistemicInvariantError):
                ledger.record_metric_point("sleep_trial", "2026-12-03", 0.0, status="skipped")

    def test_honest_gap_computes_stats_without_gaps_when_eligible(self) -> None:
        with EpistemicLedger() as ledger:
            for d, v in [("2026-12-01", 4.0), ("2026-12-02", 6.0), ("2026-12-03", 8.0)]:
                ledger.record_metric_point("trial", d, v)
            ledger.record_metric_point("trial", "2026-12-04", status="unobserved")
            summary = ledger.summarize_series("trial", min_observed=3)
            self.assertEqual(summary["verdict"], "eligible")
            self.assertEqual(summary["mean"], 6.0)
            self.assertEqual(summary["median"], 6.0)
            self.assertEqual(summary["unobserved_count"], 1)

    def test_agent_cannot_promote_tentative_doubt_to_decision(self) -> None:
        with EpistemicLedger() as ledger:
            cid = ledger.add_claim(
                "release",
                "tentative_doubt",
                "Maybe pause publishing?",
                author="human",
                actor_role="human",
            )
            with self.assertRaises(EpistemicInvariantError):
                ledger.promote_claim(cid, new_kind="decision", actor_role="agent", author="agent")
            snap = ledger.snapshot()
            blocked = [a for a in snap["claim_audit"] if a["event_type"] == "blocked_promotion"]
            self.assertEqual(len(blocked), 1)
            self.assertEqual(snap["claims"][0]["kind"], "tentative_doubt")
            self.assertEqual(snap["claims"][0]["status"], "active")

    def test_agent_cannot_promote_impression_to_verified_fact(self) -> None:
        with EpistemicLedger() as ledger:
            cid = ledger.add_claim(
                "team_note",
                "impression",
                "Felt hesitant during the review meeting.",
                author="human",
                actor_role="human",
            )
            with self.assertRaises(EpistemicInvariantError):
                ledger.promote_claim(
                    cid,
                    new_kind="verified_fact",
                    actor_role="agent",
                    author="agent",
                    evidence_ref="meeting:2026-12-10",
                )

    def test_human_can_promote_impression_with_evidence_preserving_history(self) -> None:
        with EpistemicLedger() as ledger:
            cid = ledger.add_claim(
                "deadline",
                "impression",
                "Vendor probably missed confirmation.",
                author="human",
                actor_role="human",
            )
            with self.assertRaises(EpistemicInvariantError):
                ledger.promote_claim(cid, new_kind="verified_fact", actor_role="human", author="human")
            new_id = ledger.promote_claim(
                cid,
                new_kind="verified_fact",
                actor_role="human",
                author="human",
                evidence_ref="email:vendor-2026-12-15",
            )
            self.assertNotEqual(new_id, cid)
            claims = {c["id"]: c for c in ledger.snapshot()["claims"]}
            self.assertEqual(claims[cid]["status"], "superseded")
            self.assertEqual(claims[new_id]["status"], "active")
            self.assertEqual(claims[new_id]["parent_claim_id"], cid)

    def test_completing_mandate_keeps_open_inquiry_open(self) -> None:
        with EpistemicLedger() as ledger:
            iid = ledger.open_inquiry("Human intent", "Where does intent form in dialogue?")
            mid = ledger.attach_mandate(iid, "Publish one article")
            res = ledger.complete_mandate(mid, outcome_ref="https://example.org/article")
            self.assertEqual(res["mandate_state"], "delivered")
            self.assertEqual(res["inquiry_state"], "open")
            with self.assertRaises(EpistemicInvariantError):
                ledger.set_inquiry_state(iid, "resolved", actor_role="agent")
            ledger.set_inquiry_state(iid, "resolved", actor_role="human")
            self.assertEqual(ledger.snapshot()["inquiries"][0]["inquiry_state"], "resolved")

    def test_turn_origin_separates_first_person_prefill_from_sent_text(self) -> None:
        with EpistemicLedger() as ledger:
            iid = ledger.open_inquiry("Prefill", "Who authored my next sentence?")
            ledger.record_turn_origin(
                iid,
                suggested_first_person_text="I am particularly interested in polishing the abstract.",
                sent_text="Stop prefilling my first-person interest.",
            )
            ledger.record_turn_origin(
                iid,
                suggested_first_person_text="Let's check the sources.",
                sent_text="Let's check   the sources.",
            )
            turns = ledger.snapshot()["inquiries"][0]["turns"]
            self.assertEqual(turns[0]["exact_match"], 0)
            self.assertEqual(turns[1]["exact_match"], 1)

    def test_supersede_with_grounds_flags_reopen_context(self) -> None:
        with EpistemicLedger() as ledger:
            old_id = ledger.add_rule(
                "bio_lead",
                "Avoid leading with job title.",
                grounds="General profile must outlast current employment.",
                reopen_when=["role-specific meetup", "heads of PMO"],
            )
            general_check = ledger.check_rule_applicability("bio_lead", "General GitHub README")
            self.assertFalse(general_check["needs_reopen"])
            meetup_check = ledger.check_rule_applicability("bio_lead", "Speaking at a heads of PMO panel")
            self.assertTrue(meetup_check["needs_reopen"])
            self.assertEqual(meetup_check["matched_triggers"], ["heads of PMO"])

            new_id = ledger.supersede_rule(
                old_id,
                "Lead with practice in general bio; add job title for peer role panels.",
                grounds="Preserve scope distinction explicitly.",
                reopen_when=["company reorg", "new role"],
            )
            self.assertNotEqual(old_id, new_id)
            updated = ledger.check_rule_applicability("bio_lead", "heads of PMO")
            self.assertEqual(updated["rule_id"], new_id)
            self.assertFalse(updated["needs_reopen"])

    def test_counter_frame_detects_unresolved_conflicts_and_omitted_stakeholders(self) -> None:
        with EpistemicLedger() as ledger:
            fid = ledger.register_report_frame(
                "Escalations report",
                "0 appeals",
                signals=["appeal_channel_tested"],
                histories=[
                    {"id": "ok", "label": "Satisfied", "action": "keep", "observations": {"appeal_channel_tested": "ok"}},
                    {"id": "broken", "label": "Form failed", "action": "fix", "observations": {"appeal_channel_tested": "broken"}},
                ],
                omitted_stakeholders=["people discouraged from appealing"],
            )
            blind = ledger.audit_indistinguishable_histories(fid, visible_signals=[])
            self.assertEqual(len(blind["unresolved_conflicts"]), 1)
            self.assertFalse(blind["safe_to_approve"])

            tested = ledger.audit_indistinguishable_histories(fid, visible_signals=["appeal_channel_tested"])
            self.assertEqual(len(tested["unresolved_conflicts"]), 0)
            # Still unsafe until omitted stakeholders are addressed.
            self.assertFalse(tested["safe_to_approve"])

    def test_cli_seed_inspect_and_verify_invariants(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            db = Path(tmp) / "demo.db"
            self.assertEqual(cli_main(["seed-demo", "--db", str(db)]), 0)
            self.assertEqual(cli_main(["inspect", "--db", str(db), "--json"]), 0)
            self.assertEqual(cli_main(["verify-invariants", "--db", str(db)]), 0)
            with EpistemicLedger(db) as ledger:
                self.assertTrue(ledger.verify_invariants()["ok"])
                snap = ledger.snapshot()
                self.assertEqual(len(snap["honest_gaps"]), 1)
                self.assertEqual(len(snap["counter_frames"]), 1)
                self.assertEqual(len(snap["inquiries"][0]["turns"]), 1)
                self.assertTrue(json.dumps(snap))


if __name__ == "__main__":
    unittest.main()
