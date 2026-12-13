"""Тесты санитайзера rich-text полей."""

from app.sanitize import sanitize_rich_text, strip_html


def test_plain_text_wrapped_in_paragraph():
    assert sanitize_rich_text("hello") == "<p>hello</p>"


def test_plain_text_newlines_become_br():
    assert sanitize_rich_text("hello\nworld") == "<p>hello<br>world</p>"


def test_plain_text_angle_brackets_escaped():
    assert sanitize_rich_text("цена < 100") == "<p>цена &lt; 100</p>"


def test_empty_and_whitespace_return_none():
    assert sanitize_rich_text("") is None
    assert sanitize_rich_text("   ") is None
    assert sanitize_rich_text(None) is None


def test_color_span_preserved():
    out = sanitize_rich_text('<p>hi <span style="color: #dc2626">world</span></p>')
    assert '<span style="color: #dc2626">world</span>' in out


def test_rgb_color_preserved():
    out = sanitize_rich_text('<span style="color: rgb(220, 38, 38)">x</span>')
    assert 'style="color: rgb(220, 38, 38)"' in out


def test_non_color_style_stripped():
    out = sanitize_rich_text('<span style="background: red">x</span>')
    assert "background" not in out
    assert "<span>x</span>" in out


def test_script_removed():
    out = sanitize_rich_text("<script>alert(1)</script>hi")
    assert "script" not in out.lower()
    assert "hi" in out


def test_onclick_removed():
    out = sanitize_rich_text('<p onclick="alert(1)">hi</p>')
    assert "onclick" not in out


def test_style_tag_removed():
    out = sanitize_rich_text("<style>body{}</style>hi")
    assert "<style" not in out.lower()
    assert "hi" in out


def test_unknown_tag_unwrapped():
    out = sanitize_rich_text("<div><b>hello</b></div>")
    assert "<div" not in out
    assert "<b" not in out
    assert "hello" in out


def test_strip_html_plain_passthrough():
    assert strip_html("hello") == "hello"


def test_strip_html_removes_tags():
    assert strip_html('<p>hi <span style="color:red">w</span></p>') == "hi w"


def test_strip_html_paragraph_separator():
    assert strip_html("<p>a</p><p>b</p>") == "a\nb"


def test_strip_html_br_to_newline():
    assert strip_html("a<br>b") == "a\nb"


def test_strip_html_none():
    assert strip_html(None) is None
