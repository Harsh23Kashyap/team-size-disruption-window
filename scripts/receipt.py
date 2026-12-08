"""Run one command under a gzip receipt: receipt.py <receipt path> -- <command...>."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "toolkit"))
from prt.integrity import run_with_receipt  # noqa: E402

if __name__ == "__main__":
    path, cmd = sys.argv[1], sys.argv[sys.argv.index("--") + 1:]
    r = run_with_receipt(cmd, path, timeout=1800)
    sys.stdout.write(r["stdout"])
    sys.stderr.write(r["stderr"])
    sys.exit(r["returncode"] if r["returncode"] is not None else 124)
