"""Deprecated alias for :mod:`quietframe.weights`. Import that module instead."""

import sys

from quietframe import weights as _real

if __name__ != "__main__":
    sys.modules[__name__] = _real

if __name__ == "__main__":
    raise SystemExit(_real.main())
