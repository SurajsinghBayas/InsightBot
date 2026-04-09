import hmac
import hashlib
import time
from app.services.slack import verify_slack_signature

def test_verify_slack_signature_valid():
    """
    Tests that a valid Slack signature generated via HMAC-SHA256 evaluates to True.
    """
    secret = "test_signing_secret"
    body = b"command=/ask-data&text=hello"
    timestamp = str(int(time.time()))
    
    # Generate what Slack WOULD generate
    sig_basestring = f"v0:{timestamp}:{body.decode('utf-8')}"
    slack_signature = "v0=" + hmac.new(
        secret.encode("utf-8"),
        sig_basestring.encode("utf-8"),
        hashlib.sha256
    ).hexdigest()
    
    assert verify_slack_signature(body, timestamp, slack_signature, secret) == True

def test_verify_slack_signature_invalid():
    """
    Tests that an invalid mismatch signature is caught.
    """
    secret = "test_signing_secret"
    body = b"command=/ask-data&text=hello"
    timestamp = str(int(time.time()))
    
    fake_slack_signature = "v0=bad_hash_12345"
    
    assert verify_slack_signature(body, timestamp, fake_slack_signature, secret) == False

def test_verify_slack_signature_replay_attack():
    """
    Tests that signatures older than 5 minutes are rejected even if the signature matches.
    """
    secret = "test_signing_secret"
    body = b"command=/ask-data&text=hello"
    
    # Simulate a request from 10 minutes ago
    timestamp = str(int(time.time()) - (60 * 10))
    
    sig_basestring = f"v0:{timestamp}:{body.decode('utf-8')}"
    slack_signature = "v0=" + hmac.new(
        secret.encode("utf-8"),
        sig_basestring.encode("utf-8"),
        hashlib.sha256
    ).hexdigest()
    
    # Even though signature is mathematically correct based on the timestamp,
    # the timestamp is too old (> 5 min)
    assert verify_slack_signature(body, timestamp, slack_signature, secret) == False
