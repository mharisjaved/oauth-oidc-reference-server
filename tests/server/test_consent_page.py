"""The user must see which client asks, and for what."""


def consent_page(authlete, browser, **answer):
    authlete.answers["/auth/authorization"] = {"action": "INTERACTION", "ticket": "t", **answer}
    page = browser.get("/api/authorization?response_type=code&client_id=1")
    assert page.status_code == 200
    return page.text


def test_page_names_client_and_scopes(authlete, client):
    page = consent_page(
        authlete, client,
        client={"clientId": 12345, "clientName": "Holiday Planner"},
        scopes=[{"name": "openid"}, {"name": "calendar.read", "description": "See your calendar"}]
    )
    for text in ("Holiday Planner", "12345", "openid", "calendar.read", "See your calendar"):
        assert text in page


def test_values_from_the_client_are_escaped(authlete, client):
    attack = "<script>alert(1)</script>"
    page = consent_page(
        authlete, client,
        client={"clientId": 1, "clientName": attack},
        scopes=[{"name": attack, "description": attack}]
    )
    assert "<script>" not in page
    assert page.count("&lt;script&gt;") == 3


def test_client_without_a_name_and_scopes(authlete, client):
    page = consent_page(authlete, client, client={"clientId": 12345})
    assert "12345" in page
    assert "None" not in page
