"""Veristack face liveness API.

    POST /face/liveness   live person vs. printed photo, screen replay or mask

The result carries a ``decision``, the ``policy`` that was applied (threshold and where
it came from) and ``warnings``. The threshold is optional: leave it out to use the API
default (0.7), or send your own once you have test data.
"""
from __future__ import annotations

import base64
from pathlib import Path
from typing import Any

from .core import Image, VeristackCore


class Veristack(VeristackCore):
    def check_liveness(self, image: Image, threshold: float | None = None) -> dict[str, Any]:
        """Selfie liveness.

        Returns ``{decision: "live" | "spoof" | "no_face", score, policy, faces_detected,
        capture_checks: {frontal, occluded, eyes_closed, ...} | None, warnings}``.
        """
        return self.multipart("/face/liveness", [("image", image)], {"threshold": threshold})

    def check_liveness_base64(self, b64: str, threshold: float | None = None) -> dict[str, Any]:
        """Same as check_liveness, with a base64 string (plain or data URL) sent as JSON."""
        body: dict[str, Any] = {"image": {"image_base64": b64}}
        if threshold is not None:
            body["threshold"] = threshold
        return self.request("POST", "/face/liveness", json=body)


def capture_issues(checks: dict | None) -> list[str]:
    """Turn a liveness result's capture_checks into readable retake reasons, so you can
    ask for a better selfie instead of rejecting someone. Returns [] when the capture
    looks fine or the API did not report capture checks."""
    if not checks:
        return []
    issues = []
    if checks.get("frontal") is False:
        issues.append("look straight at the camera")
    if checks.get("occluded"):
        issues.append("face partly covered")
    if checks.get("eyes_closed"):
        issues.append("eyes closed")
    if checks.get("mouth_open"):
        issues.append("mouth open")
    if checks.get("small_face"):
        issues.append("move closer")
    if checks.get("quality") == "Low":
        issues.append("low image quality")
    lum = checks.get("luminance")
    if lum and lum != "Normal":
        issues.append(f"{str(lum).lower()} lighting")
    return issues


def gate(result: dict) -> tuple[str, str]:
    """Turn a liveness result into an outcome for your own flow: ``(outcome, reason)``.

    "accept"  a live person
    "retake"  no face, or a poor capture: ask for a new selfie
    "reject"  a spoof on a good capture
    """
    retake = capture_issues(result.get("capture_checks"))
    if result.get("decision") == "live":
        return "accept", "A live person."
    if result.get("decision") == "no_face":
        return "retake", "No face found in the selfie."
    if retake:
        return "retake", f"Poor capture: {', '.join(retake)}."
    return "reject", "The selfie looks like a photo, screen or mask."


def file_to_base64(path: str | Path) -> str:
    """Read a file into a base64 string, e.g. for check_liveness_base64()."""
    return base64.b64encode(Path(path).read_bytes()).decode("ascii")
