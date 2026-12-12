"""Deprecated alias for :mod:`quietframe.eval.scenes`. Import that module instead."""

import sys

from quietframe import scenes as _real

if __name__ != "__main__":
    sys.modules[__name__] = _real
