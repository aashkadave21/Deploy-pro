"""FinnacleDesk's MCP server, built with FastMCP.

Each @mcp.tool() function becomes a tool the AI model can ask for. The model sees
the tool's name, its description (the docstring) and its inputs (the parameters),
so write the description for the model: what the tool returns, and in what format.
"""

import csv
import json
import logging
from pathlib import Path
from typing import Annotated

from dotenv import load_dotenv
from mcp.server.fastmcp import Context, FastMCP
from pydantic import BaseModel, Field

import handbook_search

load_dotenv()  # this server runs in its own process, so it loads .env itself
logger = logging.getLogger(__name__)

mcp = FastMCP("finnacle")


def asker_id_from(ctx: Context) -> str | None:
    """Who is asking. The desk puts it in the request's _meta; the model never sees it.

    _meta is an object, not a dictionary, so read it with getattr().
    """
    return getattr(ctx.request_context.meta, "asker_id", None)


class SearchHandbookInput(BaseModel):
    """The checked input of search_handbook."""
    question: str = Field(min_length=1, max_length=500)


class GetMyExpenseClaimsInput(BaseModel):
    """The checked input of get_my_expense_claims. No fields: the tool takes no input."""
    pass


@mcp.tool()
def search_handbook(
    question: Annotated[str, Field(min_length=1, max_length=500,
                                   description="The Finance policy question, as plain text of 1 to 500 characters.")],
    ctx: Context,
) -> str:
    """Search the FinWorks Finance Policy handbook.

    Input: question, plain text of 1 to 500 characters, for example "What is the meal limit for Grade 3?".
    Returns: a JSON list of up to 5 passages, best match first. Each passage has rule_id
    (for example FIN-001), title, text, source, and score (0 to 1). Cite rule IDs only from these passages.
    """
    logger.info("search_handbook called by %s", asker_id_from(ctx))
    checked = SearchHandbookInput(question=question)
    return json.dumps(handbook_search.search(checked.question), ensure_ascii=False)


# Module 3a: add the get_my_expense_claims tool below this line.

@mcp.tool()
def get_my_expense_claims(ctx: Context) -> str:
    """Get the expense claims of the employee who is asking.
    
    Takes no input. Returns a JSON list of the asker's expense claims, newest first.
    Each claim has these fields:
    - claim_id: string, the claim identifier (e.g., "EXP-0033")
    - employee_id: string, the employee who submitted it
    - expense_date: string, date of the expense in YYYY-MM-DD format
    - vendor: string, vendor or merchant name
    - category: string, expense category (e.g., "meal", "local_conveyance", "client_entertainment")
    - amount: number, amount in rupees
    - status: string, claim status (e.g., "approved", "pending", "rejected")
    - decided_by: string, who approved or rejected (may be empty for pending claims)
    - submitted_on: string, submission date in YYYY-MM-DD format
    
    Claims are sorted by submitted_on descending (newest first), with ties broken by expense_date descending.
    """
    # Step 3: Read and validate the asker
    asker_id = getattr(ctx.request_context.meta, "asker_id", None)
    if asker_id is None:
        raise ValueError("Asker ID is required to retrieve expense claims")
    
    logger.info("get_my_expense_claims called by %s", asker_id)
    
    # Step 4: Read the CSV file
    csv_path = Path(__file__).parent.parent / "data" / "expense_claims.csv"
    with open(csv_path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        all_claims = list(reader)
    
    # Step 5: Filter claims by employee
    my_claims = [claim for claim in all_claims if claim["employee_id"] == asker_id]
    
    # Step 6: Sort the claims (submitted_on desc, then expense_date desc)
    my_claims.sort(key=lambda c: (c["submitted_on"], c["expense_date"]), reverse=True)
    
    # Step 7: Convert amount to number
    for claim in my_claims:
        claim["amount"] = int(claim["amount"])
    
    # Step 8: Return as JSON
    return json.dumps(my_claims, ensure_ascii=False)
