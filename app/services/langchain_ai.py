from langchain_openai import ChatOpenAI
from langchain.prompts import PromptTemplate
from app.core.config import settings
from sqlalchemy.orm import Session
from sqlalchemy import text
import traceback
import hashlib
from cachetools import TTLCache

# Cache up to 100 queries for 10 minutes (600 seconds)
query_cache = TTLCache(maxsize=100, ttl=600)

def get_query_hash(query: str) -> str:
    """Generate a consistent hex hash for a query."""
    return hashlib.md5(query.lower().strip().encode("utf-8")).hexdigest()

def ask_data(query: str, db: Session) -> dict:
    """
    Takes a natural language query, generates SQL using LangChain, executes it.
    Uses TTLCache to avoid duplicate processing.
    Returns a dictionary with query, columns, and rows.
    """
    q_hash = get_query_hash(query)
    
    # Check Cache
    if q_hash in query_cache:
        return query_cache[q_hash]

    try:
        llm = ChatOpenAI(
            temperature=0, 
            api_key=settings.OPENAI_API_KEY, 
            model_name="gpt-4o-mini"
        )

        prompt_template = """
        You are a SQL generator for a PostgreSQL database.
        
        Table: public.sales_daily
        Columns:
        - date (date) NOT NULL
        - region (text) NOT NULL
        - category (text) NOT NULL
        - revenue (numeric) NOT NULL
        - orders (integer) NOT NULL
        - created_at (timestamptz)
        
        User Query: {query}

        Return ONLY a valid PostgreSQL SELECT query. Do not wrap it in markdown block quotes (no ```sql). Just return the plain SQL text.
        """
        
        prompt = PromptTemplate(
            input_variables=["query"],
            template=prompt_template
        )
        
        chain = prompt | llm
        response = chain.invoke({"query": query})
        
        sql_query = response.content.replace("```sql", "").replace("```", "").strip()

        result_proxy = db.execute(text(sql_query))
        rows = result_proxy.fetchall()
        columns = list(result_proxy.keys())

        result_dict = {
            "query": query,
            "hash": q_hash,
            "columns": columns,
            "rows": [dict(zip(columns, row)) for row in rows]
        }
        
        # Save to Cache
        query_cache[q_hash] = result_dict
        
        return result_dict
        
    except Exception as e:
        raise ValueError(str(e))
