"""Deprecated alias for :mod:`quietframe.adapters`. Import that module instead."""

import sys

from quietframe import adapters as _real

if __name__ != "__main__":
    sys.modules[__name__] = _real
