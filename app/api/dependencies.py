from fastapi import Request, HTTPException, Security
from fastapi.security.api_key import APIKeyHeader
from app.core.config import settings
from app.services.slack import verify_slack_signature

async def verify_slack_request(request: Request):
    """
    FastAPI dependency to verify Slack requests via X-Slack-Signature.
    """
    # Specifically check if we are bypass validation for local/test (if required)
    # But usually we mock it from the tests instead.
    
    timestamp = request.headers.get("X-Slack-Request-Timestamp")
    slack_signature = request.headers.get("X-Slack-Signature")
    
    if not timestamp or not slack_signature:
        raise HTTPException(status_code=401, detail="Missing Slack verification headers")
        
    body = await request.body()
    
    is_valid = verify_slack_signature(
        body=body,
        request_timestamp=timestamp,
        slack_signature=slack_signature,
        signing_secret=settings.SLACK_SIGNING_SECRET
    )
    
    if not is_valid:
        raise HTTPException(status_code=401, detail="Invalid Slack Signature")
    
    return True
