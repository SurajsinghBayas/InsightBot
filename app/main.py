from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.routes import router as api_router
import logging

# Configure basic structured logging for production visibility
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)

logger = logging.getLogger(__name__)

app = FastAPI(
    title="Slack AI Data Bot",
    description="A FastAPI backend MVP integrating LangChain and Slack.",
    version="1.0.0"
)

# Add CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # In strict production, allow only specific domains
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include the endpoints matching the /slack prefixes
app.include_router(api_router, tags=["slack"])

@app.on_event("startup")
async def startup_event():
    logger.info("Starting up Slack AI Data Bot API...")

@app.get("/")
def read_root():
    return {"message": "Slack AI Data Bot API is running."}

# To run the app locally, you can use:
# uvicorn app.main:app --reload
