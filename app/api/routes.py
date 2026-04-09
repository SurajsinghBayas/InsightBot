import csv
import io
from fastapi import APIRouter, Request, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.services.slack import parse_slack_payload, format_slack_block_response, format_slack_error
from app.services.langchain_ai import ask_data, query_cache
from app.api.dependencies import verify_slack_request
import logging

logger = logging.getLogger(__name__)

router = APIRouter()

@router.post("/slack/ask-data", dependencies=[Depends(verify_slack_request)])
async def slack_ask_data(request: Request, db: Session = Depends(get_db)):
    """
    Webhook endpoint to receive the `/ask-data` slash command from Slack.
    """
    try:
        payload = await parse_slack_payload(request)
        
        if payload.get("command") != "/ask-data":
            return format_slack_error("Unknown command.")
            
        user_query = payload.get("text", "")
        if not user_query:
            return format_slack_error("Please provide a query. Usage: /ask-data show revenue by region.")
            
        try:
            result_dict = ask_data(user_query, db)
            return format_slack_block_response(result_dict)
        except Exception as query_err:
            return format_slack_error(str(query_err))

    except Exception as e:
        logger.error(f"Error processing webhook: {e}")
        return format_slack_error("Internal processing error.")

@router.get("/export-csv/{query_hash}")
async def export_csv(query_hash: str):
    """
    Endpoint for users to hit via the Slack 'Download CSV' button.
    Streams an in-memory CSV file directly using stored cache.
    """
    if query_hash not in query_cache:
        raise HTTPException(
            status_code=404, 
            detail="Query result has expired from cache. Please run the command again."
        )
        
    result_dict = query_cache[query_hash]
    columns = result_dict.get("columns", [])
    rows = result_dict.get("rows", [])
    
    # Construct CSV in memory
    stream = io.StringIO()
    csv_writer = csv.DictWriter(stream, fieldnames=columns)
    csv_writer.writeheader()
    csv_writer.writerows(rows)
    
    # Move to start of stream
    stream.seek(0)
    
    return StreamingResponse(
        iter([stream.getvalue()]), 
        media_type="text/csv",
        headers={"Content-Disposition": f"attachment; filename=insight_data_{query_hash[:8]}.csv"}
    )
