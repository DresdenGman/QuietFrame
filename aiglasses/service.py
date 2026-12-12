"""Deprecated alias for :mod:`quietframe.service`. Import that module instead."""

import sys

from quietframe import service as _real

if __name__ != "__main__":
    sys.modules[__name__] = _real
