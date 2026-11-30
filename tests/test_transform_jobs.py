
import pytest

from src.transformation.transform_jobs import clean_text, clean_html


def test_clean_text_removes_extra_spaces():
    result = clean_text("  Data Engineer  ")

    assert result == "Data Engineer"


def test_clean_text_returns_none_for_empty_value():
    result = clean_text("   ")

    assert result is None


def test_clean_text_handles_none():
    result = clean_text(None)

    assert result is None


def test_clean_html_removes_html_tags():
    result = clean_html("<p>Python Developer</p>")

    assert result == "Python Developer"


def test_clean_html_decodes_html_entities():
    result = clean_html("Data &amp; Engineering")

    assert result == "Data & Engineering"


def test_clean_html_removes_extra_spaces():
    result = clean_html("<p>Data</p>   <p>Engineer</p>")

    assert result == "Data Engineer"
