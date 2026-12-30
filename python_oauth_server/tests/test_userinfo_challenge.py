"""RFC 6750 section 3: a refused token is explained in the WWW-Authenticate header."""
import pytest

CHALLENGE = 'Bearer error="invalid_token",error_description="expired"'


@pytest.mark.parametrize("action, status", [
    ("BAD_REQUEST", 400), ("UNAUTHORIZED", 401), ("FORBIDDEN", 403), ("INTERNAL_SERVER_ERROR", 500)
])
def test_refusal_is_explained_in_the_header(authlete, client, action, status):
    authlete.answers["/auth/userinfo"] = {"action": action, "responseContent": CHALLENGE}
    answer = client.get("/api/userinfo", headers={"Authorization": "Bearer at"})
    assert (answer.status_code, answer.headers.get("WWW-Authenticate"), answer.text) == (status, CHALLENGE, "")
