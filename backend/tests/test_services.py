from app.services.market_service import analyze, demo_quote, normalize_symbol


def test_bist_symbol_is_normalized():
    assert normalize_symbol("thyao") == "THYAO.IS"


def test_analysis_has_explainable_score():
    result = analyze(demo_quote("ASELS.IS"))
    assert 0 <= result.score <= 100
    assert result.signal in {"AL", "TUT", "SAT"}
    assert len(result.reasons) >= 3
