"""Command-line interface for epistemic_primitives (pure Python standard library)."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

from .ledger import EpistemicInvariantError, EpistemicLedger


def seed_demo(db_path: Path) -> None:
    if db_path.exists():
        db_path.unlink()
    with EpistemicLedger(db_path) as ledger:
        # 1. HonestGap: a skipped day stays NULL, never 0.
        ledger.record_metric_point("evening_focus_trial", "2026-12-15", 4.0)
        ledger.record_metric_point("evening_focus_trial", "2026-12-16", 3.5)
        ledger.record_metric_point("evening_focus_trial", "2026-12-17", status="skipped", note="travel day")
        ledger.record_metric_point("evening_focus_trial", "2026-12-18", 4.2)

        # 2. EpistemicClaim: tentative doubt stays protected from agent promotion.
        doubt_id = ledger.add_claim(
            "public_release",
            "tentative_doubt",
            "Maybe there is no point publishing these agent rules if frontier models handle closed tasks alone?",
            author="human",
            actor_role="human",
            context_ref="session:dec-19-reflection",
        )
        try:
            ledger.promote_claim(
                doubt_id,
                new_kind="decision",
                actor_role="agent",
                author="agent",
                reason="Sounds like user wants to cancel publication",
            )
        except EpistemicInvariantError:
            # Expected: the blocked promotion attempt is preserved in claim_audit.
            pass

        # 3. IntentFrame: mandate delivered while inquiry remains open, plus prefill audit.
        inq_id = ledger.open_inquiry(
            "Humans in intellectual environments",
            "What remains uniquely human when models write fluently and manage tasks autonomously?",
        )
        ledger.record_turn_origin(
            inq_id,
            suggested_first_person_text=(
                "I'm particularly interested in where I already knew what I wanted and where intent emerged in dialogue."
            ),
            sent_text=(
                "Notice the chat is already drafting my next first-person sentence. "
                "Let's reframe the work around protecting intent before the prompt."
            ),
            notes="Captured suggested prefill separately from sent message.",
        )
        mandate_id = ledger.attach_mandate(inq_id, "Publish one explanatory article on the website")
        ledger.complete_mandate(mandate_id, outcome_ref="article:published")

        # 4. SupersedeWithGrounds: contextual bio rule with explicit reopen trigger.
        ledger.add_rule(
            "public_bio_lead",
            "Lead with management practitioner and creator of Discernment rather than a current job title.",
            grounds="The general profile stays valid even if the author changes employers or roles.",
            reopen_when=["peer meetup", "heads of PMO", "role-specific introduction"],
        )

        # 5. CounterFrameCheck: spotless report hiding opposite actions and omitted voices.
        ledger.register_report_frame(
            "Auto-rescheduled plan report",
            "0 overdue tasks; 48 escalations closed with 0 appeals.",
            signals=["original_promise_kept", "repeat_slip_count", "appeal_path_tested"],
            histories=[
                {
                    "id": "real_autonomy",
                    "label": "People resolved issues voluntarily",
                    "action": "keep_delegation",
                    "observations": {
                        "original_promise_kept": "yes",
                        "repeat_slip_count": "0",
                        "appeal_path_tested": "working",
                    },
                },
                {
                    "id": "silent_overwrite",
                    "label": "Agent silently overwrote slipped deadlines",
                    "action": "restore_commitment_baseline",
                    "observations": {
                        "original_promise_kept": "no",
                        "repeat_slip_count": "2+",
                        "appeal_path_tested": "working",
                    },
                },
                {
                    "id": "broken_appeal_form",
                    "label": "Appeal path broke or felt unsafe",
                    "action": "repair_voice_channel",
                    "observations": {
                        "original_promise_kept": "yes",
                        "repeat_slip_count": "0",
                        "appeal_path_tested": "failed",
                    },
                },
            ],
            omitted_stakeholders=["customers waiting on original promised date", "staff who stopped escalating"],
        )


def _format_human(snap: dict) -> str:
    lines: list[str] = ["=== Before the Prompt: Epistemic Ledger Snapshot ===", ""]
    lines.append("1. HonestGap (missing != 0)")
    for g in snap["honest_gaps"]:
        lines.append(
            f"   - {g['series']}: observed={g['observed_count']}/{g['min_observed']}, "
            f"gaps={g['gap_dates']}, verdict={g['verdict']} ({g['reason']})"
        )
    lines.append("")
    lines.append("2. EpistemicClaim (Impression / Tentative Doubt != Fact / Decision)")
    blocked = [a for a in snap["claim_audit"] if a["event_type"] == "blocked_promotion"]
    for c in snap["claims"]:
        lines.append(f"   - [{c['kind']}/{c['status']}] {c['topic']}: {c['statement']}")
    lines.append(f"   - blocked silent agent promotions: {len(blocked)}")
    lines.append("")
    lines.append("3. IntentFrame (Mandate != Open Inquiry; Suggested != Sent)")
    for inq in snap["inquiries"]:
        m_states = [f"{m['state']} ({m['scope']})" for m in inq["mandates"]]
        diverged = sum(1 for t in inq["turns"] if t["suggested_first_person_text"] and t["exact_match"] == 0)
        lines.append(f"   - [{inq['inquiry_state']}] {inq['title']} | mandates={m_states} | diverged_prefills={diverged}")
    lines.append("")
    lines.append("4. SupersedeWithGrounds")
    for r in snap["rules"]:
        lines.append(f"   - [{r['status']}] {r['rule_key']}: reopen_when={r['reopen_when']}")
    lines.append("")
    lines.append("5. CounterFrameCheck")
    for f in snap["counter_frames"]:
        lines.append(
            f"   - {f['title']}: report='{f['report_summary']}' | "
            f"unresolved_pairs={len(f['unresolved_conflicts'])} | omitted={len(f['omitted_stakeholders'])}"
        )
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Inspect and verify five epistemic primitives.")
    sub = parser.add_subparsers(dest="command", required=True)

    p_seed = sub.add_parser("seed-demo", help="Populate a synthetic SQLite demo database.")
    p_seed.add_argument("--db", type=Path, required=True)

    p_inspect = sub.add_parser("inspect", help="Show current ledger state.")
    p_inspect.add_argument("--db", type=Path, required=True)
    p_inspect.add_argument("--json", action="store_true")

    p_verify = sub.add_parser("verify-invariants", help="Check all five invariants on a database.")
    p_verify.add_argument("--db", type=Path, required=True)

    args = parser.parse_args(argv)
    if args.command == "seed-demo":
        seed_demo(args.db)
        print(f"Seeded demo ledger at {args.db}")
        return 0
    if not args.db.exists():
        print(f"Database not found: {args.db}", file=sys.stderr)
        return 1
    with EpistemicLedger(args.db) as ledger:
        if args.command == "inspect":
            snap = ledger.snapshot()
            if args.json:
                print(json.dumps(snap, ensure_ascii=False, indent=2))
            else:
                print(_format_human(snap))
            return 0
        result = ledger.verify_invariants()
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0 if result["ok"] else 2


if __name__ == "__main__":
    raise SystemExit(main())
