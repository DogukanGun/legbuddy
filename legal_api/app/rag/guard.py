"""Guard layer to validate queries are legal-related."""

from __future__ import annotations

import logging
import json
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from app.rag.llm.client import LegalLLMClient

logger = logging.getLogger(__name__)

LEGAL_CLASSIFIER_PROMPT = """You are a legal domain classifier. Analyze the user's query and determine if it is related to legal matters.

A legal query typically asks about:
- Laws, regulations, statutes, or legal codes
- Legal rights, obligations, or procedures
- Court cases, legal disputes, or litigation
- Contracts, agreements, or legal documents
- Legal compliance, regulations, or standards
- Intellectual property, patents, or trademarks
- Employment law, labor law, or workplace regulations
- Tax law or financial regulations
- Criminal law or civil law matters
- Other legal or compliance-related topics

Non-legal queries include general knowledge questions, technical questions, personal advice (not legal), creative writing, or other topics unrelated to law.

Respond with a JSON object containing:
{
  "is_legal": true or false,
  "confidence": 0.0 to 1.0,
  "reason": "brief explanation"
}
"""


async def validate_legal_query(message: str, llm_client: LegalLLMClient) -> tuple[bool, str]:
    """
    Validate if a query is legal-related.

    Returns:
        (is_legal, reason) - tuple of boolean and explanation message
    """
    try:
        response = await llm_client.extract_json(LEGAL_CLASSIFIER_PROMPT, f"User query: {message}")
        result = json.loads(response)

        is_legal = result.get("is_legal", False)
        confidence = result.get("confidence", 0.0)
        reason = result.get("reason", "")

        logger.info(f"Legal query validation: is_legal={is_legal}, confidence={confidence}, reason={reason}")

        if not is_legal:
            return False, (
                "This query doesn't appear to be about legal topics. "
                "Please ask questions about laws, regulations, compliance, contracts, or other legal matters. "
                "This helps us optimize token usage for legal-focused queries."
            )

        return True, reason

    except Exception as e:
        logger.error(f"Error validating legal query: {e}")
        # On validation error, allow the query to proceed (fail-open approach)
        return True, ""
