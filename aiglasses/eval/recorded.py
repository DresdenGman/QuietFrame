"""Deprecated alias for :mod:`quietframe.eval.recorded`. Import that module instead."""

import sys

from quietframe import recorded as _real

if __name__ != "__main__":
    sys.modules[__name__] = _real
