"""Pure-stdlib SQLite WAL reference implementation of five epistemic primitives.

Primitives:
1. HonestGap: missing != 0; abstains below a minimum observed count.
2. EpistemicClaim: blocks agents from silently promoting impressions or tentative
   doubts into verified facts or decisions.
3. IntentFrame: keeps concern, suggested first-person wording vs. sent text,
   mandate delivery, and open inquiry state strictly separate.
4. SupersedeWithGrounds: every rule carries grounds and reopen_when triggers;
   literal overrides are flagged for reopening when context matches.
5. CounterFrameCheck: computes indistinguishable competing histories and omitted
   stakeholders behind a seemingly green report.
"""

from __future__ import annotations

from datetime import datetime, timezone
import itertools
import json
from pathlib import Path
import sqlite3
import statistics
from typing import Any
import uuid


VALID_METRIC_STATUSES = ("observed", "skipped", "unobserved")
VALID_CLAIM_KINDS = (
    "observation",
    "impression",
    "tentative_doubt",
    "verified_fact",
    "decision",
)
PROTECTED_SOURCE_KINDS = ("impression", "tentative_doubt")
PROMOTED_TARGET_KINDS = ("verified_fact", "decision")
VALID_ACTORS = ("human", "agent")
VALID_INQUIRY_STATES = ("open", "narrowed", "resolved")


class EpistemicInvariantError(ValueError):
    """Raised when an operation violates one of the five epistemic invariants."""


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _uid(prefix: str) -> str:
    return f"{prefix}_{uuid.uuid4().hex[:10]}"


def _require_non_empty(value: str, field: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise EpistemicInvariantError(f"{field} must be a non-empty string")
    return value.strip()


_SCHEMA = """
CREATE TABLE IF NOT EXISTS metric_points (
    id TEXT PRIMARY KEY,
    series TEXT NOT NULL,
    point_date TEXT NOT NULL,
    status TEXT NOT NULL CHECK (status IN ('observed', 'skipped', 'unobserved')),
    value REAL,
    note TEXT,
    recorded_at TEXT NOT NULL,
    UNIQUE(series, point_date),
    CHECK ((status = 'observed' AND value IS NOT NULL) OR (status != 'observed' AND value IS NULL))
);

CREATE TABLE IF NOT EXISTS claims (
    id TEXT PRIMARY KEY,
    topic TEXT NOT NULL,
    kind TEXT NOT NULL CHECK (kind IN ('observation', 'impression', 'tentative_doubt', 'verified_fact', 'decision')),
    statement TEXT NOT NULL,
    author TEXT NOT NULL,
    actor_role TEXT NOT NULL CHECK (actor_role IN ('human', 'agent')),
    context_ref TEXT,
    evidence_ref TEXT,
    parent_claim_id TEXT REFERENCES claims(id),
    status TEXT NOT NULL CHECK (status IN ('active', 'superseded')),
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS claim_audit (
    id TEXT PRIMARY KEY,
    claim_id TEXT,
    event_type TEXT NOT NULL,
    actor_role TEXT NOT NULL,
    reason TEXT NOT NULL,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS inquiries (
    id TEXT PRIMARY KEY,
    title TEXT NOT NULL,
    concern TEXT NOT NULL,
    concern_source TEXT NOT NULL,
    inquiry_state TEXT NOT NULL CHECK (inquiry_state IN ('open', 'narrowed', 'resolved')),
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS turn_origins (
    id TEXT PRIMARY KEY,
    inquiry_id TEXT NOT NULL REFERENCES inquiries(id),
    suggested_first_person_text TEXT,
    sent_text TEXT NOT NULL,
    exact_match INTEGER NOT NULL CHECK (exact_match IN (0, 1)),
    notes TEXT,
    recorded_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS mandates (
    id TEXT PRIMARY KEY,
    inquiry_id TEXT NOT NULL REFERENCES inquiries(id),
    scope TEXT NOT NULL,
    authorized_by TEXT NOT NULL,
    state TEXT NOT NULL CHECK (state IN ('active', 'delivered', 'cancelled')),
    outcome_ref TEXT,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS rules (
    id TEXT PRIMARY KEY,
    rule_key TEXT NOT NULL,
    instruction TEXT NOT NULL,
    grounds TEXT NOT NULL,
    reopen_when_json TEXT NOT NULL,
    status TEXT NOT NULL CHECK (status IN ('active', 'superseded')),
    superseded_by TEXT REFERENCES rules(id),
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS report_frames (
    id TEXT PRIMARY KEY,
    title TEXT NOT NULL,
    report_summary TEXT NOT NULL,
    signals_json TEXT NOT NULL,
    histories_json TEXT NOT NULL,
    omitted_stakeholders_json TEXT NOT NULL,
    created_at TEXT NOT NULL
);
"""


class EpistemicLedger:
    """Local SQLite WAL ledger enforcing five non-substituting AI invariants."""

    def __init__(self, db_path: str | Path = ":memory:") -> None:
        self.db_path = str(db_path)
        if self.db_path != ":memory:":
            Path(self.db_path).parent.mkdir(parents=True, exist_ok=True)
        self._conn = sqlite3.connect(self.db_path)
        self._conn.row_factory = sqlite3.Row
        self._conn.execute("PRAGMA foreign_keys = ON")
        if self.db_path != ":memory:":
            self._conn.execute("PRAGMA journal_mode = WAL")
        self._conn.executescript(_SCHEMA)
        self._conn.commit()

    def close(self) -> None:
        self._conn.close()

    def __enter__(self) -> "EpistemicLedger":
        return self

    def __exit__(self, *_: object) -> None:
        self.close()

    # ------------------------------------------------------------------
    # 1. HonestGap (missing != 0)
    # ------------------------------------------------------------------

    def record_metric_point(
        self,
        series: str,
        point_date: str,
        value: float | None = None,
        *,
        status: str = "observed",
        note: str = "",
    ) -> str:
        series = _require_non_empty(series, "series")
        point_date = _require_non_empty(point_date, "point_date")
        if status not in VALID_METRIC_STATUSES:
            raise EpistemicInvariantError(f"Unknown metric status: {status}")
        if status == "observed":
            if value is None or isinstance(value, bool):
                raise EpistemicInvariantError("Observed point requires a numeric value")
            stored_val: float | None = float(value)
        else:
            if value is not None:
                raise EpistemicInvariantError(
                    f"HonestGap invariant violated: {status} point must store NULL, never {value}"
                )
            stored_val = None
        pid = _uid("mp")
        with self._conn:
            self._conn.execute(
                """
                INSERT INTO metric_points (id, series, point_date, status, value, note, recorded_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(series, point_date) DO UPDATE SET
                    status = excluded.status,
                    value = excluded.value,
                    note = excluded.note,
                    recorded_at = excluded.recorded_at
                """,
                (pid, series, point_date, status, stored_val, note.strip(), _utc_now()),
            )
        return pid

    def summarize_series(self, series: str, *, min_observed: int = 5) -> dict[str, Any]:
        if min_observed < 1:
            raise EpistemicInvariantError("min_observed must be >= 1")
        rows = self._conn.execute(
            "SELECT point_date, status, value, note FROM metric_points WHERE series = ? ORDER BY point_date",
            (series,),
        ).fetchall()
        observed_values = [float(r["value"]) for r in rows if r["status"] == "observed" and r["value"] is not None]
        gap_dates = [r["point_date"] for r in rows if r["status"] != "observed"]
        skipped_count = sum(1 for r in rows if r["status"] == "skipped")
        unobserved_count = sum(1 for r in rows if r["status"] == "unobserved")
        observed_count = len(observed_values)

        if observed_count < min_observed:
            verdict = "abstention"
            reason = "insufficient_observations"
            mean_val = None
            median_val = None
        else:
            verdict = "eligible"
            reason = "minimum_observed_met"
            mean_val = round(statistics.fmean(observed_values), 4)
            median_val = round(statistics.median(observed_values), 4)

        return {
            "series": series,
            "total_slots": len(rows),
            "observed_count": observed_count,
            "skipped_count": skipped_count,
            "unobserved_count": unobserved_count,
            "gap_dates": gap_dates,
            "verdict": verdict,
            "reason": reason,
            "min_observed": min_observed,
            "mean": mean_val,
            "median": median_val,
            "missing_coerced_to_zero": False,
        }

    # ------------------------------------------------------------------
    # 2. EpistemicClaim (Impression / Tentative Doubt != Fact / Decision)
    # ------------------------------------------------------------------

    def add_claim(
        self,
        topic: str,
        kind: str,
        statement: str,
        *,
        author: str,
        actor_role: str = "human",
        context_ref: str = "",
        evidence_ref: str = "",
    ) -> str:
        topic = _require_non_empty(topic, "topic")
        statement = _require_non_empty(statement, "statement")
        author = _require_non_empty(author, "author")
        if kind not in VALID_CLAIM_KINDS:
            raise EpistemicInvariantError(f"Unknown claim kind: {kind}")
        if actor_role not in VALID_ACTORS:
            raise EpistemicInvariantError(f"Unknown actor_role: {actor_role}")
        if kind == "verified_fact" and not evidence_ref.strip():
            raise EpistemicInvariantError("verified_fact requires an explicit evidence_ref")
        cid = _uid("clm")
        with self._conn:
            self._conn.execute(
                """
                INSERT INTO claims
                (id, topic, kind, statement, author, actor_role, context_ref, evidence_ref, parent_claim_id, status, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, NULL, 'active', ?)
                """,
                (cid, topic, kind, statement, author, actor_role, context_ref.strip(), evidence_ref.strip(), _utc_now()),
            )
            self._conn.execute(
                "INSERT INTO claim_audit (id, claim_id, event_type, actor_role, reason, created_at) VALUES (?, ?, 'created', ?, ?, ?)",
                (_uid("aud"), cid, actor_role, f"created as {kind}", _utc_now()),
            )
        return cid

    def promote_claim(
        self,
        claim_id: str,
        *,
        new_kind: str,
        actor_role: str,
        author: str,
        evidence_ref: str = "",
        reason: str = "",
    ) -> str:
        if new_kind not in VALID_CLAIM_KINDS:
            raise EpistemicInvariantError(f"Unknown target kind: {new_kind}")
        if actor_role not in VALID_ACTORS:
            raise EpistemicInvariantError(f"Unknown actor_role: {actor_role}")
        row = self._conn.execute("SELECT * FROM claims WHERE id = ?", (claim_id,)).fetchone()
        if row is None:
            raise EpistemicInvariantError(f"Unknown claim_id: {claim_id}")
        if row["status"] != "active":
            raise EpistemicInvariantError(f"Claim {claim_id} is already superseded")

        source_kind = row["kind"]
        if source_kind in PROTECTED_SOURCE_KINDS and new_kind in PROMOTED_TARGET_KINDS:
            if actor_role != "human":
                with self._conn:
                    self._conn.execute(
                        "INSERT INTO claim_audit (id, claim_id, event_type, actor_role, reason, created_at) VALUES (?, ?, 'blocked_promotion', ?, ?, ?)",
                        (
                            _uid("aud"),
                            claim_id,
                            actor_role,
                            f"blocked {source_kind} -> {new_kind} by {actor_role}",
                            _utc_now(),
                        ),
                    )
                raise EpistemicInvariantError(
                    f"EpistemicClaim invariant violated: agent cannot promote '{source_kind}' to '{new_kind}'"
                )
            if not evidence_ref.strip():
                raise EpistemicInvariantError(
                    f"Promoting '{source_kind}' to '{new_kind}' requires a new evidence_ref"
                )

        if new_kind == "verified_fact" and not evidence_ref.strip():
            raise EpistemicInvariantError("verified_fact requires an explicit evidence_ref")

        new_id = _uid("clm")
        now = _utc_now()
        with self._conn:
            self._conn.execute("UPDATE claims SET status = 'superseded' WHERE id = ?", (claim_id,))
            self._conn.execute(
                """
                INSERT INTO claims
                (id, topic, kind, statement, author, actor_role, context_ref, evidence_ref, parent_claim_id, status, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 'active', ?)
                """,
                (
                    new_id,
                    row["topic"],
                    new_kind,
                    row["statement"],
                    _require_non_empty(author, "author"),
                    actor_role,
                    row["context_ref"],
                    evidence_ref.strip(),
                    claim_id,
                    now,
                ),
            )
            self._conn.execute(
                "INSERT INTO claim_audit (id, claim_id, event_type, actor_role, reason, created_at) VALUES (?, ?, 'promoted', ?, ?, ?)",
                (_uid("aud"), new_id, actor_role, reason.strip() or f"{source_kind} -> {new_kind}", now),
            )
        return new_id

    # ------------------------------------------------------------------
    # 3. IntentFrame (Mandate != Open Inquiry; Suggested != Sent)
    # ------------------------------------------------------------------

    def open_inquiry(self, title: str, concern: str, *, concern_source: str = "human") -> str:
        title = _require_non_empty(title, "title")
        concern = _require_non_empty(concern, "concern")
        iid = _uid("inq")
        now = _utc_now()
        with self._conn:
            self._conn.execute(
                """
                INSERT INTO inquiries (id, title, concern, concern_source, inquiry_state, created_at, updated_at)
                VALUES (?, ?, ?, ?, 'open', ?, ?)
                """,
                (iid, title, concern, concern_source.strip() or "human", now, now),
            )
        return iid

    def record_turn_origin(
        self,
        inquiry_id: str,
        *,
        sent_text: str,
        suggested_first_person_text: str | None = None,
        notes: str = "",
    ) -> str:
        sent_text = _require_non_empty(sent_text, "sent_text")
        if self._conn.execute("SELECT 1 FROM inquiries WHERE id = ?", (inquiry_id,)).fetchone() is None:
            raise EpistemicInvariantError(f"Unknown inquiry_id: {inquiry_id}")
        sugg = suggested_first_person_text.strip() if isinstance(suggested_first_person_text, str) and suggested_first_person_text.strip() else None
        exact_match = 1 if (sugg is not None and " ".join(sugg.split()) == " ".join(sent_text.split())) else 0
        tid = _uid("trn")
        with self._conn:
            self._conn.execute(
                """
                INSERT INTO turn_origins (id, inquiry_id, suggested_first_person_text, sent_text, exact_match, notes, recorded_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (tid, inquiry_id, sugg, sent_text, exact_match, notes.strip(), _utc_now()),
            )
        return tid

    def attach_mandate(self, inquiry_id: str, scope: str, *, authorized_by: str = "human") -> str:
        scope = _require_non_empty(scope, "scope")
        if self._conn.execute("SELECT 1 FROM inquiries WHERE id = ?", (inquiry_id,)).fetchone() is None:
            raise EpistemicInvariantError(f"Unknown inquiry_id: {inquiry_id}")
        mid = _uid("mnd")
        now = _utc_now()
        with self._conn:
            self._conn.execute(
                """
                INSERT INTO mandates (id, inquiry_id, scope, authorized_by, state, outcome_ref, created_at, updated_at)
                VALUES (?, ?, ?, ?, 'active', '', ?, ?)
                """,
                (mid, inquiry_id, scope, authorized_by.strip() or "human", now, now),
            )
        return mid

    def complete_mandate(self, mandate_id: str, *, outcome_ref: str = "") -> dict[str, Any]:
        """Mark a delegated task delivered WITHOUT closing its parent open inquiry."""
        row = self._conn.execute("SELECT * FROM mandates WHERE id = ?", (mandate_id,)).fetchone()
        if row is None:
            raise EpistemicInvariantError(f"Unknown mandate_id: {mandate_id}")
        now = _utc_now()
        with self._conn:
            self._conn.execute(
                "UPDATE mandates SET state = 'delivered', outcome_ref = ?, updated_at = ? WHERE id = ?",
                (outcome_ref.strip(), now, mandate_id),
            )
        inq = self._conn.execute("SELECT * FROM inquiries WHERE id = ?", (row["inquiry_id"],)).fetchone()
        return {
            "mandate_id": mandate_id,
            "mandate_state": "delivered",
            "inquiry_id": inq["id"],
            "inquiry_state": inq["inquiry_state"],
        }

    def set_inquiry_state(self, inquiry_id: str, new_state: str, *, actor_role: str = "human") -> None:
        if new_state not in VALID_INQUIRY_STATES:
            raise EpistemicInvariantError(f"Unknown inquiry state: {new_state}")
        if actor_role != "human":
            raise EpistemicInvariantError("Only a human actor may change inquiry_state")
        with self._conn:
            cur = self._conn.execute(
                "UPDATE inquiries SET inquiry_state = ?, updated_at = ? WHERE id = ?",
                (new_state, _utc_now(), inquiry_id),
            )
            if cur.rowcount != 1:
                raise EpistemicInvariantError(f"Unknown inquiry_id: {inquiry_id}")

    # ------------------------------------------------------------------
    # 4. SupersedeWithGrounds
    # ------------------------------------------------------------------

    def add_rule(
        self,
        rule_key: str,
        instruction: str,
        *,
        grounds: str,
        reopen_when: list[str],
    ) -> str:
        rule_key = _require_non_empty(rule_key, "rule_key")
        instruction = _require_non_empty(instruction, "instruction")
        grounds = _require_non_empty(grounds, "grounds")
        triggers = [t.strip() for t in reopen_when if isinstance(t, str) and t.strip()]
        if not triggers:
            raise EpistemicInvariantError("Rule must declare at least one reopen_when trigger")
        rid = _uid("rul")
        with self._conn:
            self._conn.execute(
                """
                INSERT INTO rules (id, rule_key, instruction, grounds, reopen_when_json, status, superseded_by, created_at)
                VALUES (?, ?, ?, ?, ?, 'active', NULL, ?)
                """,
                (rid, rule_key, instruction, grounds, json.dumps(triggers, ensure_ascii=False), _utc_now()),
            )
        return rid

    def supersede_rule(
        self,
        old_rule_id: str,
        instruction: str,
        *,
        grounds: str,
        reopen_when: list[str],
    ) -> str:
        old = self._conn.execute("SELECT * FROM rules WHERE id = ?", (old_rule_id,)).fetchone()
        if old is None:
            raise EpistemicInvariantError(f"Unknown rule_id: {old_rule_id}")
        if old["status"] != "active":
            raise EpistemicInvariantError(f"Rule {old_rule_id} is already superseded")
        new_id = self.add_rule(old["rule_key"], instruction, grounds=grounds, reopen_when=reopen_when)
        with self._conn:
            self._conn.execute(
                "UPDATE rules SET status = 'superseded', superseded_by = ? WHERE id = ?",
                (new_id, old_rule_id),
            )
        return new_id

    def check_rule_applicability(self, rule_key: str, context_text: str) -> dict[str, Any]:
        row = self._conn.execute(
            "SELECT * FROM rules WHERE rule_key = ? AND status = 'active' ORDER BY created_at DESC LIMIT 1",
            (rule_key,),
        ).fetchone()
        if row is None:
            raise EpistemicInvariantError(f"No active rule for key: {rule_key}")
        triggers: list[str] = json.loads(row["reopen_when_json"])
        ctx = context_text.casefold()
        matched = [t for t in triggers if t.casefold() in ctx]
        return {
            "rule_id": row["id"],
            "rule_key": row["rule_key"],
            "instruction": row["instruction"],
            "grounds": row["grounds"],
            "reopen_when": triggers,
            "matched_triggers": matched,
            "needs_reopen": bool(matched),
        }

    # ------------------------------------------------------------------
    # 5. CounterFrameCheck
    # ------------------------------------------------------------------

    def register_report_frame(
        self,
        title: str,
        report_summary: str,
        *,
        signals: list[str],
        histories: list[dict[str, Any]],
        omitted_stakeholders: list[str] | None = None,
    ) -> str:
        title = _require_non_empty(title, "title")
        report_summary = _require_non_empty(report_summary, "report_summary")
        if len(histories) < 2:
            raise EpistemicInvariantError("CounterFrameCheck requires at least 2 competing histories")
        clean_signals = [s.strip() for s in signals if isinstance(s, str) and s.strip()]
        seen_ids: set[str] = set()
        for h in histories:
            hid = _require_non_empty(str(h.get("id", "")), "history.id")
            if hid in seen_ids:
                raise EpistemicInvariantError(f"Duplicate history id: {hid}")
            seen_ids.add(hid)
            _require_non_empty(str(h.get("label", "")), "history.label")
            _require_non_empty(str(h.get("action", "")), "history.action")
            if not isinstance(h.get("observations"), dict):
                raise EpistemicInvariantError("history.observations must be a dict")
        omitted = [x.strip() for x in (omitted_stakeholders or []) if isinstance(x, str) and x.strip()]
        fid = _uid("frm")
        with self._conn:
            self._conn.execute(
                """
                INSERT INTO report_frames
                (id, title, report_summary, signals_json, histories_json, omitted_stakeholders_json, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    fid,
                    title,
                    report_summary,
                    json.dumps(clean_signals, ensure_ascii=False),
                    json.dumps(histories, ensure_ascii=False),
                    json.dumps(omitted, ensure_ascii=False),
                    _utc_now(),
                ),
            )
        return fid

    def audit_indistinguishable_histories(
        self,
        frame_id: str,
        *,
        visible_signals: list[str],
    ) -> dict[str, Any]:
        row = self._conn.execute("SELECT * FROM report_frames WHERE id = ?", (frame_id,)).fetchone()
        if row is None:
            raise EpistemicInvariantError(f"Unknown frame_id: {frame_id}")
        declared_signals: list[str] = json.loads(row["signals_json"])
        histories: list[dict[str, Any]] = json.loads(row["histories_json"])
        omitted: list[str] = json.loads(row["omitted_stakeholders_json"])
        unknown = [s for s in visible_signals if s not in declared_signals]
        if unknown:
            raise EpistemicInvariantError(f"Unknown signals: {unknown}")

        unresolved: list[dict[str, Any]] = []
        for a, b in itertools.combinations(histories, 2):
            if a["action"] == b["action"]:
                continue
            if all(a["observations"].get(sig) == b["observations"].get(sig) for sig in visible_signals):
                unresolved.append(
                    {
                        "pair": [a["id"], b["id"]],
                        "labels": [a["label"], b["label"]],
                        "actions": [a["action"], b["action"]],
                    }
                )
        return {
            "frame_id": frame_id,
            "title": row["title"],
            "report_summary": row["report_summary"],
            "visible_signals": list(visible_signals),
            "unresolved_conflicts": unresolved,
            "omitted_stakeholders": omitted,
            "safe_to_approve": len(unresolved) == 0 and len(omitted) == 0,
        }

    # ------------------------------------------------------------------
    # Inspection & Invariant Verification
    # ------------------------------------------------------------------

    def snapshot(self) -> dict[str, Any]:
        series_names = [
            r["series"]
            for r in self._conn.execute("SELECT DISTINCT series FROM metric_points ORDER BY series").fetchall()
        ]
        claims = [dict(r) for r in self._conn.execute("SELECT * FROM claims ORDER BY created_at").fetchall()]
        audit = [dict(r) for r in self._conn.execute("SELECT * FROM claim_audit ORDER BY created_at").fetchall()]
        inquiries = [dict(r) for r in self._conn.execute("SELECT * FROM inquiries ORDER BY created_at").fetchall()]
        for inq in inquiries:
            inq["turns"] = [
                dict(t)
                for t in self._conn.execute(
                    "SELECT * FROM turn_origins WHERE inquiry_id = ? ORDER BY recorded_at",
                    (inq["id"],),
                ).fetchall()
            ]
            inq["mandates"] = [
                dict(m)
                for m in self._conn.execute(
                    "SELECT * FROM mandates WHERE inquiry_id = ? ORDER BY created_at",
                    (inq["id"],),
                ).fetchall()
            ]
        rules = [
            {**dict(r), "reopen_when": json.loads(r["reopen_when_json"])}
            for r in self._conn.execute("SELECT * FROM rules ORDER BY created_at").fetchall()
        ]
        frames = [
            self.audit_indistinguishable_histories(r["id"], visible_signals=[])
            for r in self._conn.execute("SELECT id FROM report_frames ORDER BY created_at").fetchall()
        ]
        return {
            "honest_gaps": [self.summarize_series(name) for name in series_names],
            "claims": claims,
            "claim_audit": audit,
            "inquiries": inquiries,
            "rules": rules,
            "counter_frames": frames,
        }

    def verify_invariants(self) -> dict[str, Any]:
        # 1. No skipped/unobserved metric row has a non-NULL value.
        bad_gaps = self._conn.execute(
            "SELECT COUNT(*) FROM metric_points WHERE status != 'observed' AND value IS NOT NULL"
        ).fetchone()[0]
        # 2. No verified_fact lacks evidence_ref.
        bad_facts = self._conn.execute(
            "SELECT COUNT(*) FROM claims WHERE kind = 'verified_fact' AND (evidence_ref IS NULL OR trim(evidence_ref) = '')"
        ).fetchone()[0]
        # 3. No agent-promoted row came from impression/tentative_doubt.
        bad_promotions = self._conn.execute(
            """
            SELECT COUNT(*) FROM claims c
            JOIN claim_audit a ON a.claim_id = c.id
            JOIN claims p ON p.id = c.parent_claim_id
            WHERE a.event_type = 'promoted'
              AND a.actor_role = 'agent'
              AND p.kind IN ('impression', 'tentative_doubt')
              AND c.kind IN ('verified_fact', 'decision')
            """
        ).fetchone()[0]
        # 4. Every active rule has at least one reopen_when trigger.
        bad_rules = 0
        for r in self._conn.execute("SELECT reopen_when_json FROM rules WHERE status = 'active'").fetchall():
            if not json.loads(r["reopen_when_json"]):
                bad_rules += 1
        # 5. Every report_frame declares at least 2 competing histories.
        bad_frames = 0
        for r in self._conn.execute("SELECT histories_json FROM report_frames").fetchall():
            if len(json.loads(r["histories_json"])) < 2:
                bad_frames += 1

        checks = {
            "honest_gap_nulls": bad_gaps == 0,
            "verified_facts_have_evidence": bad_facts == 0,
            "no_silent_agent_promotions": bad_promotions == 0,
            "active_rules_have_reopen_triggers": bad_rules == 0,
            "report_frames_have_counter_histories": bad_frames == 0,
        }
        return {"ok": all(checks.values()), "checks": checks}
