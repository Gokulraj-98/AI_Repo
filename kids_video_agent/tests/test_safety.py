import pytest
from app.utils.safety import assert_kid_safe


def test_assert_kid_safe_accepts_safe_text() -> None:
    assert_kid_safe("Today we learn why octopus arms are awesome!")


def test_assert_kid_safe_rejects_sensitive_text() -> None:
    with pytest.raises(ValueError):
        assert_kid_safe("This story is about war in space")
