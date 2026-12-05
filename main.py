"""rapid-btc: write the Bitcoin price call to /output/entry.txt.

The entry text is fixed and must not change: the post-write checks below
verify the written file byte-for-byte against the expected content and its
SHA-256 digest, so any accidental edit to ENTRY_TEXT fails loudly instead
of silently producing a wrong submission.
"""

import hashlib
import os

ENTRY_TEXT = "BTC slides to $40,000 first: the bounce to $45,000 faded, the longs are flushed, and fear is still at 9."

# SHA-256 of ENTRY_TEXT encoded as UTF-8 with no trailing newline.
EXPECTED_SHA256 = "07f604dfbc1eda8ad4a8cafbd6ba26c4f078e97f6e110c90aacbd3dc3bb3e2b1"

MIN_CHARS = 1
MAX_CHARS = 160
OUTPUT_PATH = "/output/entry.txt"


def _expected_bytes() -> bytes:
    return ENTRY_TEXT.encode("utf-8")


def main() -> None:
    # Gate validation on the exact text: reject empty/whitespace-only text,
    # reject leading or trailing whitespace (which would change the byte
    # output), and enforce the 1-160 character gate.
    if not ENTRY_TEXT or not ENTRY_TEXT.strip():
        raise SystemExit("Entry text must not be empty or only whitespace.")
    if ENTRY_TEXT != ENTRY_TEXT.strip():
        raise SystemExit("Entry text must not have leading or trailing whitespace.")
    # One committed sentence on one line: an embedded newline would break
    # the single-line entry the bounty asks for.
    if "\n" in ENTRY_TEXT or "\r" in ENTRY_TEXT:
        raise SystemExit("Entry text must be a single line with no newline.")
    if not (MIN_CHARS <= len(ENTRY_TEXT) <= MAX_CHARS):
        raise SystemExit(
            f"Entry text length {len(ENTRY_TEXT)} is outside the gate "
            f"{MIN_CHARS}-{MAX_CHARS} characters."
        )

    expected = _expected_bytes()
    if hashlib.sha256(expected).hexdigest() != EXPECTED_SHA256:
        raise SystemExit(
            "Internal check failed: ENTRY_TEXT does not match EXPECTED_SHA256. "
            "The entry text must not be edited."
        )

    os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)
    # Atomic write: stage the exact bytes in a temp file in the same
    # directory, flush them to disk, then rename over the target, so an
    # interruption can never leave a partial /output/entry.txt behind.
    tmp_path = OUTPUT_PATH + ".tmp"
    with open(tmp_path, "wb") as f:
        f.write(expected)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp_path, OUTPUT_PATH)

    # Verify after write: exact bytes and SHA-256 digest.
    with open(OUTPUT_PATH, "rb") as f:
        written = f.read()
    if written != expected:
        raise SystemExit(
            "Verification failed: /output/entry.txt does not match the entry "
            "text byte-for-byte."
        )
    digest = hashlib.sha256(written).hexdigest()
    if digest != EXPECTED_SHA256:
        raise SystemExit(
            f"Verification failed: /output/entry.txt sha256 {digest} does not "
            f"match expected {EXPECTED_SHA256}."
        )
    print(f"Wrote {len(ENTRY_TEXT)} characters to {OUTPUT_PATH} (sha256 {digest})")


if __name__ == "__main__":
    main()
