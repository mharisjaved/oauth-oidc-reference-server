"""A call to Authlete blocks its thread, so it must not run on the event loop that serves everybody."""
import asyncio

import pytest

AUTHORIZATION = "/api/authorization?response_type=code&client_id=1"
DECISION = "/api/authorization/decision"
BASIC = {"Authorization": "Basic cnMwOnJzMC1zZWNyZXQ="}
BEARER = {"Authorization": "Bearer at"}

REQUESTS = {
    "authorization": ("GET", AUTHORIZATION, {}),
    "authorization, prompt=none": ("GET", AUTHORIZATION + "&prompt=none", {}),
    "decision, accepted": ("POST", DECISION, {"data": {"ticket": "t", "authorized": "true", "subject": "john", "password": "john"}}),
    "decision, wrong password": ("POST", DECISION, {"data": {"ticket": "t", "authorized": "true", "subject": "john", "password": "x"}}),
    "decision, denied": ("POST", DECISION, {"data": {"ticket": "t", "authorized": "false"}}),
    "token": ("POST", "/api/token", {"data": {"grant_type": "authorization_code"}}),
    "configuration": ("GET", "/.well-known/openid-configuration", {}),
    "jwks": ("GET", "/api/jwks", {}),
    "userinfo": ("GET", "/api/userinfo", {"headers": BEARER}),
    "introspection": ("POST", "/api/introspection", {"headers": BASIC, "data": {"token": "at"}}),
    "revocation": ("POST", "/api/revocation", {"data": {"token": "at"}}),
    "par": ("POST", "/api/par", {"data": {"client_id": "1"}}),
    "register": ("POST", "/api/register", {"json": {}}),
    "grant management": ("GET", "/api/gm/grant-1", {"headers": BEARER}),
    "federation configuration": ("GET", "/.well-known/openid-federation", {}),
    "federation registration": ("POST", "/api/federation/register", {"content": "jwt"}),
    "credential issuer": ("GET", "/.well-known/openid-credential-issuer", {}),
    "credential": ("POST", "/api/credential", {"headers": BEARER, "json": {}}),
    "jwt issuer": ("GET", "/.well-known/jwt-issuer", {}),
}
TWO_CALLS = ("authorization, prompt=none", "userinfo")


def on_the_event_loop():
    try:
        asyncio.get_running_loop()
    except RuntimeError:
        return False
    return True


@pytest.mark.parametrize("name", REQUESTS)
def test_authlete_is_called_off_the_event_loop(authlete, client, name):
    calls = []

    def answer(path, body):
        calls.append((path, on_the_event_loop()))
        if path == "/auth/authorization" and "prompt=none" in body["parameters"]:
            return {"action": "NO_INTERACTION", "ticket": "t"}
        if path == "/auth/userinfo":
            return {"action": "OK", "subject": "1001"}
        return {"action": "INTERNAL_SERVER_ERROR", "responseContent": "{}"}

    authlete.answer = answer
    method, url, options = REQUESTS[name]
    client.request(method, url, **options)
    assert len(calls) == (2 if name in TWO_CALLS else 1)
    assert [path for path, blocks in calls if blocks] == []
