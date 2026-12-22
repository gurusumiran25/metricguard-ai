from metricguard.trust import calculate_trust

def test_clean_batch_is_healthy():
    score, state, failed = calculate_trust([{"passed": True, "severity": "critical"}])
    assert (score, state, failed) == (100.0, "Healthy", [])

def test_warning_reduces_score_and_marks_at_risk():
    score, state, failed = calculate_trust([
        {"passed": False, "severity": "warning"},
        {"passed": True, "severity": "critical"},
    ])
    assert score == 92.0
    assert state == "At Risk"
    assert len(failed) == 1

def test_critical_failure_marks_untrusted():
    score, state, failed = calculate_trust([{"passed": False, "severity": "critical"}])
    assert score == 75.0
    assert state == "Untrusted"
    assert len(failed) == 1

def test_score_floors_at_zero():
    checks = [{"passed": False, "severity": "critical"} for _ in range(8)]
    score, state, _ = calculate_trust(checks)
    assert score == 0.0
    assert state == "Untrusted"
