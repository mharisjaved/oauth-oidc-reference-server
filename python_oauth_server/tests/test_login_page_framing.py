"""RFC 6749 section 10.13: no other site may show the login page in a frame."""


def test_login_page_cannot_be_framed(authlete, client):
    authlete.answers["/auth/authorization"] = {"action": "INTERACTION", "ticket": "t"}
    page = client.get("/api/authorization?response_type=code&client_id=1")
    assert page.status_code == 200
    assert page.headers["X-Frame-Options"] == "DENY"
    assert page.headers["Content-Security-Policy"] == "frame-ancestors 'none'"
