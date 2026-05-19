"""Gatekeeper Agent — Filters ambiguous, conversational, or gibberish user inputs."""

import logging
from core.llm_client import BaseLLMClient
from core.prompts import GATEKEEPER_AGENT_PROMPT
from core.schema_cache import get_schema
from domain.models import GatekeeperOutput

logger = logging.getLogger(__name__)


class GatekeeperAgent:
    """Gatekeeper Agent to analyze if queries are clear and database-related."""

    def __init__(self, llm_client: BaseLLMClient):
        self._llm = llm_client
        self.prompt_template = GATEKEEPER_AGENT_PROMPT

    def run(self, user_query: str, schema: str | None = None) -> GatekeeperOutput:
        """Evaluate if the user query is clear, database-related, and safe."""
        logger.info(f"[GatekeeperAgent] Filtering user input: '{user_query}'")

        prompt = self.prompt_template.format(
            schema=schema or get_schema(),
            user_query=user_query,
        )

        try:
            result = self._llm.generate_json(prompt, temperature=0.1)
            output = GatekeeperOutput(
                is_clear=result.get("is_clear", True),
                ambiguity_reason=result.get("ambiguity_reason", "none"),
                clarification_suggestions=result.get("clarification_suggestions", []),
            )
            logger.info(
                f"[GatekeeperAgent] Clear: {output.is_clear} | "
                f"Reason: {output.ambiguity_reason} | "
                f"Suggestions: {output.clarification_suggestions}"
            )
            return output
        except Exception as e:
            logger.error(f"[GatekeeperAgent] Failed: {e}")
            # Fault-tolerant fallback: if LLM call fails, let it pass to the next stage
            return GatekeeperOutput(is_clear=True)
