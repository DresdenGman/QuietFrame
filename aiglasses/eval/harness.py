"""Deprecated alias for :mod:`quietframe.eval.harness`. Import that module instead."""

import sys

from quietframe import harness as _real

if __name__ != "__main__":
    sys.modules[__name__] = _real
