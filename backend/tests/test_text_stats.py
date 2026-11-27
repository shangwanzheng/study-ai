import pytest

from src.text_stats import TextStats, analyze_text, clamp_history

def test_analyze_text():
    res = analyze_text("hello\nworld")

    assert res.line_count == 2
    assert res.char_count == 11
    assert res.non_space_char_count == 10

def test_clamp_history():
    messages = [{"role": "user", "content": "hello"}, {"role": "assistant", "content": "world"}]
    empty_messages = [];
    with pytest.raises(ValueError, match="limit must be positive"):
        clamp_history(empty_messages, 0)
    with pytest.raises(ValueError, match="limit must be positive"):
        clamp_history(messages, -1)
    res = clamp_history(messages, 1)
    assert res == [{"role": "assistant", "content": "world"}]
    
def test_empty_text_is_rejected() -> None:
    with pytest.raises(ValueError, match="must not be empty"):
        analyze_text("   ")