"""Deprecated alias for :mod:`quietframe.tactile`. Import that module instead."""

import sys

from quietframe import tactile as _real

if __name__ != "__main__":
    sys.modules[__name__] = _real
