"""Runs the server in front of a stand-in for Authlete: no account, no credentials file, no network."""
import importlib
import json
from pathlib import Path

import pytest
import requests
from authlete.conf.authlete_configuration import AuthleteConfiguration
from authlete.conf.authlete_ini_configuration import AuthleteIniConfiguration
from fastapi.testclient import TestClient

SERVER = Path(__file__).resolve().parents[2] / "python_oauth_server"
SETTINGS = {
    "apiVersion": "V3",
    "baseUrl": "https://authlete.test",
    "serviceApiKey": "4711",
    "serviceAccessToken": "made-up-token",
}


class Authlete:
    def __init__(self):
        self.answers = {}  # API path, such as "/auth/token" -> the JSON that Authlete answers

    def answer(self, path, body):
        return self.answers[path]

    def send(self, request):
        path = request.path_url.removeprefix("/api/4711")
        response = requests.Response()
        response.status_code = 200
        response._content = json.dumps(self.answer(path, json.loads(request.body or "{}"))).encode()
        return response


@pytest.fixture
def authlete(monkeypatch):
    stand_in = Authlete()
    # A real authlete.properties is never read, also when there is one.
    monkeypatch.setattr(
        AuthleteIniConfiguration, "__init__",
        lambda self, *args: AuthleteConfiguration.__init__(self, SETTINGS)
    )
    monkeypatch.setattr(
        requests.adapters.HTTPAdapter, "send",
        lambda self, request, **options: stand_in.send(request)
    )
    return stand_in


@pytest.fixture
def client(authlete, monkeypatch):
    monkeypatch.chdir(SERVER)
    monkeypatch.syspath_prepend(str(SERVER))
    app = importlib.import_module("main").app
    return TestClient(app, raise_server_exceptions=False, follow_redirects=False)
