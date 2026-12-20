"""Epistemic primitives for AI environments that do not substitute the human author."""

from .ledger import (
    EpistemicInvariantError,
    EpistemicLedger,
    VALID_ACTORS,
    VALID_CLAIM_KINDS,
    VALID_INQUIRY_STATES,
    VALID_METRIC_STATUSES,
)

__version__ = "0.1.0"
__all__ = [
    "EpistemicInvariantError",
    "EpistemicLedger",
    "VALID_ACTORS",
    "VALID_CLAIM_KINDS",
    "VALID_INQUIRY_STATES",
    "VALID_METRIC_STATUSES",
    "__version__",
]
