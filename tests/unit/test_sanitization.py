from ai_rca_mvp.sanitization.engine import SanitizationEngine, SanitizationError
from ai_rca_mvp.sanitization.policy import SanitizationPolicy


def build_engine() -> SanitizationEngine:
    return SanitizationEngine(SanitizationPolicy())


def test_sanitize_text_redacts_and_tokenizes_stably():
    engine = build_engine()
    text = (
        "alice@example.com called from api-prod-01.internal.example.com about ACC-9912 "
        "and repeated ACC-9912"
    )

    sanitized, summary = engine.sanitize_text(text)

    assert "alice@example.com" not in sanitized
    assert "api-prod-01.internal.example.com" not in sanitized
    assert sanitized.count("[FREE_TEXT_IDENTIFIER_001]") == 2
    assert summary["email_redact"] == 1
    assert summary["hostname_tokenize"] >= 1


def test_sanitize_text_parameterizes_sql_literals():
    engine = build_engine()

    sanitized, summary = engine.sanitize_text("SELECT * FROM t WHERE email = 'alice@example.com'")

    assert "'alice@example.com'" not in sanitized
    assert "'?'" in sanitized
    assert summary["sql_literal_parameterized"] == 1


def test_assert_safe_text_rejects_unsanitized_email():
    engine = build_engine()

    try:
        engine.assert_safe_text("alice@example.com")
    except SanitizationError:
        return

    raise AssertionError("Expected SanitizationError")
