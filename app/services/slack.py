import json
import urllib.parse
import hmac
import hashlib
import time
from fastapi import Request
from app.core.config import settings

async def parse_slack_payload(request: Request) -> dict:
    body = await request.body()
    parsed = urllib.parse.parse_qs(body.decode("utf-8"))
    payload = {k: v[0] for k, v in parsed.items()}
    return payload

def verify_slack_signature(
    body: bytes, request_timestamp: str, slack_signature: str, signing_secret: str
) -> bool:
    if not request_timestamp or not slack_signature:
        return False
    if abs(time.time() - int(request_timestamp)) > 60 * 5:
        return False

    sig_basestring = f"v0:{request_timestamp}:{body.decode('utf-8')}"
    my_signature = "v0=" + hmac.new(
        signing_secret.encode("utf-8"),
        sig_basestring.encode("utf-8"),
        hashlib.sha256
    ).hexdigest()
    
    return hmac.compare_digest(my_signature, slack_signature)

def generate_quickchart_url(columns: list, rows: list) -> str:
    """
    Attempts to generate a quickchart API url from the results if appropriate.
    Returns the URL string if successful, else None.
    """
    if not rows or len(columns) < 2:
        return None
        
    # We need exactly two columns that map to label -> value
    # Try finding one categorical/date column, and one numeric
    label_col = None
    data_col = None
    
    sample_row = rows[0]
    for col in columns:
        val = sample_row[col]
        # Detect numeric
        if isinstance(val, (int, float)):
            data_col = col
        elif isinstance(val, str) or hasattr(val, "isoformat"):
            # Text/Date
            label_col = col
            
    if label_col and data_col:
        labels = [str(r[label_col]) for r in rows]
        data = [r[data_col] for r in rows]
        
        # Determine chart type
        chart_type = 'line' if "date" in label_col.lower() or hasattr(sample_row[label_col], "isoformat") else 'bar'
        
        chart_config = {
            "type": chart_type,
            "data": {
                "labels": labels,
                "datasets": [{
                    "label": data_col.capitalize(),
                    "data": data,
                    "backgroundColor": "rgba(54, 162, 235, 0.5)",
                    "borderColor": "rgb(54, 162, 235)",
                    "borderWidth": 1
                }]
            }
        }
        
        encoded_config = urllib.parse.quote(json.dumps(chart_config))
        return f"https://quickchart.io/chart?c={encoded_config}&w=500&h=300"
    
    return None

def format_slack_block_response(result_dict: dict) -> dict:
    """
    Formats the raw SQL results into a Slack Block Kit JSON with optional
    Chart representation and CSV export button.
    """
    query = result_dict.get("query", "")
    q_hash = result_dict.get("hash", "")
    rows = result_dict.get("rows", [])
    
    if not rows:
        return {
            "response_type": "in_channel",
            "text": f"No data found for query: *{query}*"
        }

    # Format textual row data
    formatted_text = ""
    for row in rows:
        formatted_row = " | ".join([f"*{k}*: {v}" for k, v in row.items()])
        formatted_text += f"• {formatted_row}\n"
        
    blocks = [
        {
            "type": "section",
            "text": {
                "type": "mrkdwn",
                "text": f"📊 *Results for*: `{query}`\n\n{formatted_text}"
            }
        }
    ]
    
    # Add Optional Chart Image Block
    chart_url = generate_quickchart_url(result_dict.get("columns", []), rows)
    if chart_url:
        blocks.append({
            "type": "image",
            "title": {
                "type": "plain_text",
                "text": "Data Visualization"
            },
            "image_url": chart_url,
            "alt_text": "Visualization for query"
        })
        
    # Add Optional CSV Export Button Block
    export_url = f"{settings.APP_BASE_URL}/export-csv/{q_hash}"
    blocks.append({
        "type": "actions",
        "elements": [
            {
                "type": "button",
                "text": {
                    "type": "plain_text",
                    "text": "📥 Download CSV"
                },
                "url": export_url,
                "style": "primary"
            }
        ]
    })
    
    return {
        "response_type": "in_channel",
        "blocks": blocks,
        "text": f"Results for: {query}" # Fallback text
    }

def format_slack_error(error_msg: str) -> dict:
    return {
        "response_type": "ephemeral",
        "text": f"❌ Error:\n```\n{error_msg}\n```"
    }
