"""SQL Repair Agent — Automatically fixes database runtime execution errors."""

import logging
from core.llm_client import BaseLLMClient
from core.prompts import SQL_REPAIR_AGENT_PROMPT
from core.schema_cache import get_schema
from domain.models import GeneratorOutput

logger = logging.getLogger(__name__)


class SQLRepairAgent:
    """Agent that handles self-repair of queries using database runtime error logs."""

    def __init__(self, llm_client: BaseLLMClient):
        self._llm = llm_client
        self.prompt_template = SQL_REPAIR_AGENT_PROMPT

    def run(
        self,
        user_query: str,
        failed_sql: str,
        error_message: str,
        schema: str | None = None,
    ) -> GeneratorOutput:
        """Run the self-repair loop to generate corrected SQL."""
        logger.info(
            f"[SQLRepairAgent] Repairing failed query: {failed_sql[:100]}... "
            f"Error: {error_message}"
        )

        prompt = self.prompt_template.format(
            schema=schema or get_schema(),
            user_query=user_query,
            failed_sql=failed_sql,
            error_message=error_message,
        )

        try:
            result = self._llm.generate_json(prompt, temperature=0.1)
            output = GeneratorOutput(
                sql_query=result.get("sql_query", ""),
                explanation=result.get("explanation", ""),
            )
            logger.info(f"[SQLRepairAgent] Repaired SQL: {output.sql_query[:100]}...")
            return output
        except Exception as e:
            logger.error(f"[SQLRepairAgent] Repair failed: {e}")
            raise
