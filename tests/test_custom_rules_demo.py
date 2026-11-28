"""Check the custom rules file shipped for classroom demonstrations."""
from pathlib import Path

from cede.detection_rules import DetectionRules
from cede.models import Severity
from cede.scan_controller import ScanController


ROOT = Path(__file__).resolve().parents[1]


def test_custom_rules_demo_changes_safe_file_severity():
    sample = ROOT / "rust_fixtures" / "demo" / "safe.rs"
    rules = DetectionRules.load(ROOT / "custom_rules_demo.json")

    assert rules.sanitizers == []
    assert [f.severity for f in ScanController().scan_file(sample).findings] == [Severity.LOW]
    assert [f.severity for f in ScanController(rules).scan_file(sample).findings] == [Severity.HIGH]
