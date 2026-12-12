"""Deprecated alias for :mod:`quietframe.vision`. Import that module instead."""

import sys

from quietframe import vision as _real

if __name__ != "__main__":
    sys.modules[__name__] = _real
