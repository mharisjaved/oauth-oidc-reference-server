"""The ticket completes a pending authorization, so it must not appear in the server's output."""


def test_ticket_is_not_logged(authlete, client, capsys, caplog):
    authlete.answers["/auth/authorization"] = {"action": "INTERACTION", "ticket": "secret-ticket"}
    page = client.get("/api/authorization?response_type=code&client_id=1")
    output = capsys.readouterr()
    assert "secret-ticket" in page.text
    assert "secret-ticket" not in output.out + output.err + caplog.text
