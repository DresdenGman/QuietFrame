"""Deprecated alias for :mod:`quietframe.pipeline`. Import that module instead."""

import sys

from quietframe import pipeline as _real

if __name__ != "__main__":
    sys.modules[__name__] = _real
