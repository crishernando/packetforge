"""Closed-loop feedback: corpus runs, A/B comparison, recommended deltas."""

from packetforge_opencode.closed_loop.ab_runner import ABResult, run_ab
from packetforge_opencode.closed_loop.feedback import (
    FeedbackReport,
    derive_feedback,
)

__all__ = ["ABResult", "FeedbackReport", "derive_feedback", "run_ab"]
