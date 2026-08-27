from app.config import settings
from app.ml.risk import classify_risk


def test_risk_thresholds():
    assert classify_risk(0.10) == "LOW"
    assert classify_risk(0.24) == "LOW"
    assert classify_risk(0.25) == "MODERATE"
    assert classify_risk(0.49) == "MODERATE"
    assert classify_risk(0.50) == "HIGH"
    assert classify_risk(0.74) == "HIGH"
    assert classify_risk(0.75) == "EXTREME"
    assert classify_risk(1.0) == "EXTREME"


def test_thresholds_match_config():
    assert classify_risk(settings.risk_low_max - 0.001) == "LOW"
    assert classify_risk(settings.risk_low_max) == "MODERATE"
    assert classify_risk(settings.risk_moderate_max) == "HIGH"
    assert classify_risk(settings.risk_high_max) == "EXTREME"


def test_out_of_range_clamped():
    assert classify_risk(-5) == "LOW"
    assert classify_risk(3) == "EXTREME"
