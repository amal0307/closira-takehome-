import pytest

from app.services.sop_matcher import SOPS, match_sop, render_response


@pytest.mark.parametrize("message,expected_key", [
    ("I'd like to book a table for 4 on Saturday", "booking_enquiry"),
    ("Can I make a reservation for tonight?", "booking_enquiry"),
    ("What's the price for the deluxe package?", "pricing_question"),
    ("How much does it cost?", "pricing_question"),
    ("I want a refund — this is awful", "complaint"),
    ("Speak to your manager, I'm disappointed", "complaint"),
    ("Are you open right now?", "after_hours"),
    ("What time do you close?", "after_hours"),
    ("My order isn't working, need help", "support_request"),
    ("I have a problem with the app", "support_request"),
])
def test_match_sop_keywords(message, expected_key):
    sop = match_sop(message)
    assert sop is not None, f"Expected to match '{expected_key}' for: {message}"
    assert sop.key == expected_key


def test_match_sop_no_match_returns_none():
    assert match_sop("xyzqwerty nothing matches lorem ipsum dolor") is None


def test_match_sop_empty_message_returns_none():
    assert match_sop("") is None


def test_render_response_interpolates_customer_name():
    sop = SOPS[0]
    response = render_response(sop, "Alice")
    assert "Alice" in response
    assert "{customer_name}" not in response


def test_all_sops_have_required_fields():
    for sop in SOPS:
        assert sop.key, "SOP missing key"
        assert sop.label, "SOP missing label"
        assert len(sop.keywords) > 0, f"SOP {sop.key} has no keywords"
        assert "{customer_name}" in sop.suggested_response, (
            f"SOP {sop.key} response template missing {{customer_name}} placeholder"
        )


def test_match_sop_picks_higher_score_when_multiple_match():
    # 'book' appears once, 'price' / 'cost' / 'quote' appear multiple times
    msg = "Hi, can you tell me the price, cost and a quote? Also can I book?"
    sop = match_sop(msg)
    assert sop is not None
    assert sop.key == "pricing_question"