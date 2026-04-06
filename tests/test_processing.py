"""Processing service unit tests."""

from app.services.processing_service import clean_text


def test_clean_text_removes_html():
    raw = "<p>Hello <b>world</b></p>"
    assert clean_text(raw) == "Hello world"


def test_clean_text_normalizes_whitespace():
    raw = "  too   many    spaces  "
    assert clean_text(raw) == "too many spaces"


def test_clean_text_handles_empty():
    assert clean_text("") == ""
