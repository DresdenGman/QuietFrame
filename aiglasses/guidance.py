"""Deprecated alias for :mod:`quietframe.guidance`. Import that module instead."""

import sys

from quietframe import guidance as _real

if __name__ != "__main__":
    sys.modules[__name__] = _real
