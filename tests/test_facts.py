"""facts.yml is the single source of truth; code and docs must agree with it."""

import importlib.util
from pathlib import Path

import pytest

pytest.importorskip("yaml")

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "check_facts.py"


def _load():
    spec = importlib.util.spec_from_file_location("check_facts", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_repository_agrees_with_facts_yml():
    assert _load().run() == []


def test_a_changed_fact_is_reported():
    module = _load()
    facts = module.load_facts()
    facts["software"]["confidence_gate"] = 0.5
    assert module.run(facts)
