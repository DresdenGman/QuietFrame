"""Deprecated alias for :mod:`quietframe.telemetry`. Import that module instead."""

import sys

from quietframe import telemetry as _real

if __name__ != "__main__":
    sys.modules[__name__] = _real
