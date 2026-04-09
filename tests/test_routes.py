import pytest
from app.main import app

def test_root_endpoint(test_client):
    response = test_client.get("/")
    assert response.status_code == 200
    assert response.json() == {"message": "Slack AI Data Bot API is running."}

def test_slack_webhook_success(test_client, mocker):
    """
    Test a valid call to the Slack webhook endpoint.
    Since dependencies are mocked in test_client, signature bypasses.
    """
    # Mock ask_data explicitly to return the new dict structure
    mock_ask_data = mocker.patch("app.api.routes.ask_data", return_value={
        "query": "show me revenue",
        "hash": "dummyhash123",
        "columns": ["region", "revenue"],
        "rows": [{"region": "North", "revenue": 1000}]
    })

    payload = "command=%2Fask-data&text=show+me+revenue"
    
    response = test_client.post(
        "/slack/ask-data",
        content=payload,
        headers={"Content-Type": "application/x-www-form-urlencoded"}
    )
    
    assert response.status_code == 200
    json_resp = response.json()
    assert json_resp["response_type"] == "in_channel"
    
    # We are returning block kit now
    assert "blocks" in json_resp
    assert len(json_resp["blocks"]) > 0
    
    mock_ask_data.assert_called_once()

def test_slack_webhook_missing_query(test_client):
    payload = "command=%2Fask-data&text="
    
    response = test_client.post(
        "/slack/ask-data",
        content=payload,
        headers={"Content-Type": "application/x-www-form-urlencoded"}
    )
    
    assert response.status_code == 200
    json_resp = response.json()
    assert json_resp["response_type"] == "ephemeral" # Should be an error
    assert "❌ Error" in json_resp["text"]
    assert "Please provide a query" in json_resp["text"]

def test_slack_webhook_internal_error(test_client, mocker):
    """
    Test what happens if LangChain or DB throws an error.
    """
    mocker.patch("app.api.routes.ask_data", side_effect=Exception("Database Timeout"))
    
    payload = "command=%2Fask-data&text=show+me+revenue"
    response = test_client.post(
        "/slack/ask-data",
        content=payload,
        headers={"Content-Type": "application/x-www-form-urlencoded"}
    )
    
    assert response.status_code == 200
    json_resp = response.json()
    assert json_resp["response_type"] == "ephemeral"
    assert "Database Timeout" in json_resp["text"]
