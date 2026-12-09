"""A selfie gate for your onboarding flow: accept, ask for a retake, or reject.

A poor capture (dark, eyes closed, face covered) is a retake, not a rejection, so
genuine people are not turned away by a bad photo.

Usage: python examples/gate.py [selfie.jpg ...]   (default: every liveness-*.jpg sample)
"""
import sys

from _common import SAMPLES_DIR, client, image_arg, run
from veristack import gate


def main():
    vs = client()
    files = [image_arg(p) for p in sys.argv[1:]] or sorted(SAMPLES_DIR.glob("liveness-*.jpg"))
    for file in files:
        outcome, reason = gate(vs.check_liveness(file))
        print(f"{outcome.upper():<7} {file.name:<26} {reason}")


if __name__ == "__main__":
    run(main)
