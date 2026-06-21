import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from src.preprocessing import clean_text, tokenize, preprocess


def test_clean_text_lowercases():
    assert clean_text("PYTHON Developer") == "python developer"


def test_clean_text_removes_email():
    result = clean_text("Contact me at john.doe@email.com for details")
    assert "@" not in result
    assert "email.com" not in result


def test_clean_text_removes_phone():
    result = clean_text("Call +91-9876543210 now")
    assert "9876543210" not in result


def test_clean_text_keeps_skill_symbols():
    result = clean_text("Experience with C++ and Node.js and C#")
    assert "c++" in result
    assert "node.js" in result
    assert "c#" in result


def test_tokenize_removes_stopwords():
    tokens = tokenize("this is a test of the system")
    assert "is" not in tokens
    assert "the" not in tokens
    assert "test" in tokens


def test_preprocess_returns_expected_keys():
    result = preprocess("Python developer with 5 years experience")
    assert "cleaned_text" in result
    assert "tokens" in result
    assert "token_count" in result
    assert result["token_count"] == len(result["tokens"])


def test_preprocess_handles_empty_string():
    result = preprocess("")
    assert result["cleaned_text"] == ""
    assert result["tokens"] == []


def test_preprocess_handles_non_string():
    result = preprocess(None)
    assert result["cleaned_text"] == ""
