import pytest
from automation_suite import email_sender


class DummySMTP:
    """A fake SMTP server to test sending emails."""

    def __init__(self):
        self.sent = []
        self.logged_in = False

    # Context manager support
    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        return False  # don't suppress exceptions

    def login(self, user, password):
        self.logged_in = True

    def send_message(self, msg):
        self.sent.append(msg)

    def quit(self):
        pass


def test_email_is_sent(monkeypatch):
    """send_email should send a message and login first."""
    dummy = DummySMTP()
    monkeypatch.setattr(email_sender.smtplib, "SMTP_SSL", lambda *a, **k: dummy)

    email_sender.send_email("receiver@example.com", "Test Subject", "Body content")

    assert dummy.logged_in, "SMTP should have logged in"
    assert len(dummy.sent) == 1, "One email should have been sent"
    assert dummy.sent[0]["To"] == "receiver@example.com"
    assert dummy.sent[0]["Subject"] == "Test Subject"



