"""Deprecated alias for :mod:`quietframe.config`. Import that module instead."""

import sys

from quietframe import config as _real

if __name__ != "__main__":
    sys.modules[__name__] = _real
