"""Unit Tests for ANPR"""
import pytest
import sys
from pathlib import Path

backend_path = Path(__file__).parent.parent / "backend"
sys.path.insert(0, str(backend_path))


@pytest.mark.skip(reason="OCR backend required")
def test_plate_detection():
    """Test license plate detection"""
    pass


def test_plate_validation():
    """Test plate number validation"""
    import re
    pattern = r'[A-Z]{2}\s?\d{1,2}\s?[A-Z]{1,2}\s?\d{1,4}'
    
    assert re.match(pattern, "DL01AB1234")
    assert re.match(pattern, "MH02CD5678")
    assert not re.match(pattern, "INVALID")
