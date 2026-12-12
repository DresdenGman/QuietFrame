"""Deprecated import name for :mod:`quietframe`.

This package only forwards. It exists so existing scripts, notebooks,
deployments and forks keep working after the rename, and it is removed in 2.0.
"""

import importlib
import warnings

warnings.warn(
    "'aiglasses' is deprecated and will be removed in 2.0; import 'quietframe' instead.",
    DeprecationWarning,
    stacklevel=2,
)

_SUBMODULES = frozenset(
    {
        "adapters",
        "config",
        "guidance",
        "live",
        "pipeline",
        "ratelimit",
        "replay",
        "service",
        "speech",
        "tactile",
        "tactile_cli",
        "telemetry",
        "vision",
        "weights",
        "eval",
        "eval.harness",
        "eval.recorded",
        "eval.scenes",
    }
)


def __getattr__(name: str):
    if name in _SUBMODULES:
        return importlib.import_module(f"quietframe.{name}")
    raise AttributeError(f"module 'aiglasses' has no attribute {name!r}")
