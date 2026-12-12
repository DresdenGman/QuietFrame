"""Deprecated alias: ``python -m aiglasses.eval`` still works."""

import sys

import quietframe.eval.__main__ as _real

if __name__ != "__main__":
    sys.modules[__name__] = _real

if __name__ == "__main__":
    raise SystemExit(_real.main())
