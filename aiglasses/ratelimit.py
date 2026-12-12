"""Deprecated alias for :mod:`quietframe.ratelimit`. Import that module instead."""

import sys

from quietframe import ratelimit as _real

if __name__ != "__main__":
    sys.modules[__name__] = _real
