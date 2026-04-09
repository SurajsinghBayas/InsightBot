import pytest
from fastapi.testclient import TestClient
from unittest.mock import MagicMock
from app.main import app
from app.db.database import get_db
from app.api.dependencies import verify_slack_request

@pytest.fixture
def mock_db_session():
    """Mock the SQLAlchemy DB session."""
    session = MagicMock()
    return session

@pytest.fixture
def test_client(mock_db_session):
    """
    TestClient with mocked DB session and bypassed Slack validation, 
    so we can run tests without needing real Slack webhook signatures unless we specifically test for it.
    """
    def override_get_db():
        yield mock_db_session

    async def override_verify_slack_request():
        return True

    app.dependency_overrides[get_db] = override_get_db
    app.dependency_overrides[verify_slack_request] = override_verify_slack_request
    
    yield TestClient(app)
    
    # Cleanup
    app.dependency_overrides.clear()
    
@pytest.fixture
def mock_langchain_openai(mocker):
    """
    Mocks the LangChain OpenAI invocation in app.services.langchain_ai wrapper
    so we don't spend actual API credits.
    """
    # This mocks the ask_data function entirely to isolate the route testing.
    # We could also mock ChatOpenAI, but mocking ask_data is better for simple route tests.
    return mocker.patch("app.api.routes.ask_data", return_value="Mocked LangChain SQL Output")
