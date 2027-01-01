"""With prompt=none nobody is logged in, so the client gets login_required (OpenID Connect Core 3.1.2.6)."""
import pytest

CALLBACK = "https://client.example/cb?error=login_required"
FORM = "<form action='https://client.example/cb'>"


def silent_sign_in(authlete, client, answer):
    def answers(path, body):
        if path == "/auth/authorization":
            return {"action": "NO_INTERACTION", "ticket": "t"}
        assert (path, body["ticket"], body["reason"]) == ("/auth/authorization/fail", "t", "NOT_LOGGED_IN")
        return answer

    authlete.answer = answers
    return client.get("/api/authorization?response_type=code&client_id=1&prompt=none")


def test_client_gets_login_required(authlete, client):
    answer = silent_sign_in(authlete, client, {"action": "LOCATION", "responseContent": CALLBACK})
    assert (answer.status_code, answer.headers["Location"]) == (302, CALLBACK)


def test_client_with_form_post_gets_a_form(authlete, client):
    answer = silent_sign_in(authlete, client, {"action": "FORM", "responseContent": FORM})
    assert (answer.status_code, answer.text) == (200, FORM)
    assert answer.headers["Content-Type"].startswith("text/html")


@pytest.mark.parametrize("action, status", [("BAD_REQUEST", 400), ("INTERNAL_SERVER_ERROR", 500)])
def test_refusal_is_not_a_redirect(authlete, client, action, status):
    answer = silent_sign_in(authlete, client, {"action": action, "responseContent": "{}"})
    assert answer.status_code == status
