"""Send the selfie as base64 in a JSON body instead of a file upload. Handy when the
image already lives in memory or arrives from a browser or mobile app as a string.

Usage: python examples/base64_input.py [selfie.jpg]
"""
import sys

from _common import client, image_arg, run, show
from veristack import file_to_base64


def main():
    vs = client()
    b64 = file_to_base64(image_arg(sys.argv[1] if len(sys.argv) > 1 else None, "liveness-live-1.jpg"))
    show("POST /face/liveness (JSON)", vs.check_liveness_base64(b64))


if __name__ == "__main__":
    run(main)
