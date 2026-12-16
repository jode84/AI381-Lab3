"""Unit tests for the promotion decision (without contacting MLflow)."""

from scripts.promote import should_promote


def test_first_candidate_is_eligible_when_no_champion_exists():
    candidate = {"f1": 0.50}
    assert should_promote(candidate, None)


def test_candidate_without_required_improvement_is_not_promoted():
    candidate = {"f1": 0.495}
    champion = {"f1": 0.495}
    assert not should_promote(candidate, champion)


def test_candidate_is_promoted_when_it_meets_minimum_gain():
    candidate = {"f1": 0.505}
    champion = {"f1": 0.500}
    assert should_promote(candidate, champion)
