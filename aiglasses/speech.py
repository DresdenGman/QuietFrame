"""Deprecated alias for :mod:`quietframe.speech`. Import that module instead."""

import sys

from quietframe import speech as _real

if __name__ != "__main__":
    sys.modules[__name__] = _real
