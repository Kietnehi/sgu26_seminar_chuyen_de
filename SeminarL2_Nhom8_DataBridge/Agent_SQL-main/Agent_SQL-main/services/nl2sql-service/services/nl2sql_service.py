"""NL2SQL orchestration service — runs the multi-agent pipeline."""

import json
import logging
from core.llm_client import create_llm_client, BaseLLMClient
from core.prompts import SQL_EXPLAIN_PROMPT, DATABASE_SCHEMA, MONGO_VALIDATOR_AGENT_PROMPT
from core.schema_cache import get_schema
from core.config import get_settings
from services.agents.architect_agent import ArchitectAgent
from services.agents.sql_generator_agent import SQLGeneratorAgent
from services.agents.validator_agent import ValidatorAgent
from services.agents.gatekeeper_agent import GatekeeperAgent
from services.agents.sql_repair_agent import SQLRepairAgent
from core.schema_retriever import SchemaRetriever
from domain.models import PipelineResult

logger = logging.getLogger(__name__)

class NL2SQLService:
    """Orchestrates the multi-agent NL2SQL pipeline."""

    def __init__(self):
        self._llm: BaseLLMClient | None = None
        self._architect: ArchitectAgent | None = None
        self._generator: SQLGeneratorAgent | None = None
        self._validator: ValidatorAgent | None = None
        self._gatekeeper: GatekeeperAgent | None = None
        self._repair_agent: SQLRepairAgent | None = None

    def _ensure_initialized(self):
        """Lazy initialization of LLM client and agents."""
        if self._llm is None:
            self._llm = create_llm_client()
            self._architect = ArchitectAgent(self._llm)
            self._generator = SQLGeneratorAgent(self._llm)
            self._validator = ValidatorAgent(self._llm)
            self._gatekeeper = GatekeeperAgent(self._llm)
            self._repair_agent = SQLRepairAgent(self._llm)
            logger.info("NL2SQL pipeline initialized")

    def _get_dynamic_schema(self, connection_params: dict | None) -> str:
        """Fetch schema from Query Service if available."""
        if not connection_params:
            return DATABASE_SCHEMA
            
        db_type = connection_params.get("db_type", "postgresql")
        try:
            import httpx
            settings = get_settings()
            resp = httpx.post(
                f"{settings.QUERY_SERVICE_URL}/schema", 
                json={"connection_params": connection_params}, 
                timeout=15.0
            )
            data = resp.json()
            if data.get("success") and data.get("schema_text"):
                logger.info(f"Dynamic schema fetched successfully for {db_type}")
                return data["schema_text"]
            else:
                error_msg = data.get("error", "Unknown error")
                logger.warning(f"Query Service failed to return schema for {db_type}: {error_msg}")
        except Exception as e:
            logger.warning(f"Failed to fetch dynamic schema for {db_type}: {e}")
            
        # Fallback: use MDL manifest from the stored connection if available
        mdl_manifest = connection_params.get("mdl_manifest")
        if mdl_manifest:
            import json as _json
            try:
                schema_str = _json.dumps(mdl_manifest, indent=2) if isinstance(mdl_manifest, dict) else str(mdl_manifest)
                logger.info(f"Using stored MDL manifest as schema for {db_type}")
                return schema_str
            except Exception:
                pass

        if db_type == "mongodb":
            return "## Database Schema (MongoDB)\n\n(Dynamic schema discovery failed. Please ensure your connection is correct.)"

        return DATABASE_SCHEMA

    def generate_sql(self, user_query: str, connection_params: dict | None = None) -> PipelineResult:
        """Run the full multi-agent pipeline to convert NL to SQL or MQL."""
        self._ensure_initialized()
        steps = []
        logger.info(f"=== Pipeline Start: '{user_query}' ===")

        # Determine DB Type and Prompts
        db_type = connection_params.get("db_type") if connection_params else "postgresql"
        is_mongo = db_type == "mongodb"

        try:
            if connection_params:
                raw_schema = self._get_dynamic_schema(connection_params)
            else:
                raw_schema = get_schema()
                if not raw_schema.strip():
                    return PipelineResult(
                        success=False,
                        error="No active dataset schema found. Please import or select a data source before asking a question.",
                        intermediate_steps=steps,
                    )
            # Prune schema dynamically using SchemaRetriever
            schema = SchemaRetriever.retrieve_schema(raw_schema, user_query)
            # ── Agent 0: Gatekeeper ──
            logger.info("── Step 0: Gatekeeper Agent ──")
            gatekeeper_output = self._gatekeeper.run(user_query, schema=schema)
            steps.append({
                "agent": "Gatekeeper Agent",
                "input_summary": f"User query: '{user_query}'",
                "output_summary": f"Is clear: {gatekeeper_output.is_clear} | Reason: {gatekeeper_output.ambiguity_reason}",
                "raw_output": {
                    "is_clear": gatekeeper_output.is_clear,
                    "ambiguity_reason": gatekeeper_output.ambiguity_reason,
                    "clarification_suggestions": gatekeeper_output.clarification_suggestions,
                },
            })

            if not gatekeeper_output.is_clear:
                logger.warning(f"Pipeline stopped by Gatekeeper: {gatekeeper_output.ambiguity_reason}")
                return PipelineResult(
                    success=False,
                    error=f"Câu hỏi chưa rõ ràng hoặc không hợp lệ: {gatekeeper_output.ambiguity_reason}",
                    clarification_suggestions=gatekeeper_output.clarification_suggestions,
                    intermediate_steps=steps,
                )

            # ── Agent 1: Architect ──
            logger.info("── Step 1: Architect Agent ──")
            architect_output = self._architect.run(user_query, schema=schema)
            steps.append({
                "agent": "Architect Agent",
                "input_summary": f"User query: '{user_query}'",
                "output_summary": f"Intent: {architect_output.intent} | Tables: {architect_output.selected_tables}",
                "raw_output": {
                    "intent": architect_output.intent,
                    "selected_tables": architect_output.selected_tables,
                    "join_needed": architect_output.join_needed,
                    "aggregation": architect_output.aggregation,
                    "query_plan": architect_output.query_plan,
                },
            })

            # ── Agent 2: SQL Generator ──
            logger.info("── Step 2: SQL Generator Agent ──")
            generator_output = self._generator.run(user_query, architect_output, schema=schema)
            steps.append({
                "agent": "Generator Agent",
                "input_summary": f"Query + Architect plan for tables: {architect_output.selected_tables}",
                "output_summary": f"Generated {'MQL' if is_mongo else 'SQL'}: {generator_output.sql_query[:80]}...",
                "raw_output": {
                    "sql_query": generator_output.sql_query,
                    "explanation": generator_output.explanation,
                },
            })

            # ── Agent 3: Validator ──
            logger.info("── Step 3: Validator Agent ──")
            if is_mongo:
                self._validator.prompt_template = MONGO_VALIDATOR_AGENT_PROMPT
                
            self._validator.schema = schema
            
            validator_output = self._validator.run(
                user_query,
                generator_output.sql_query,
                generator_output.explanation,
                schema=schema,
            )
            
            steps.append({
                "agent": "Validator Agent",
                "input_summary": f"Query to validate: {generator_output.sql_query[:80]}...",
                "output_summary": f"Valid: {validator_output.is_valid}, Safe: {validator_output.is_safe}",
                "raw_output": {
                    "is_valid": validator_output.is_valid,
                    "is_safe": validator_output.is_safe,
                    "issues": validator_output.issues,
                    "suggestions": validator_output.suggestions,
                    "safety_check": validator_output.safety_check,
                },
            })

            # ── Check validation result ──
            if not validator_output.is_safe:
                issues_str = "; ".join(validator_output.issues) if validator_output.issues else "Unknown"
                logger.warning(f"Pipeline rejected query for safety: {issues_str}")
                return PipelineResult(
                    success=False,
                    error=f"Query validation failed (Unsafe): {issues_str}",
                    intermediate_steps=steps,
                    selected_tables=architect_output.selected_tables,
                )

            # If the original query is invalid but we have a corrected version, we can recover
            can_recover = not validator_output.is_valid and validator_output.corrected_sql
            
            if not validator_output.is_valid and not can_recover:
                issues_str = "; ".join(validator_output.issues) if validator_output.issues else "Unknown"
                logger.warning(f"Pipeline rejected query (Invalid and could not correct): {issues_str}")
                return PipelineResult(
                    success=False,
                    error=f"Query validation failed: {issues_str}",
                    intermediate_steps=steps,
                    selected_tables=architect_output.selected_tables,
                )

            # Use corrected SQL if available, otherwise fallback to generator's SQL
            final_sql = validator_output.corrected_sql or generator_output.sql_query
            final_explanation = validator_output.corrected_explanation or generator_output.explanation

            if can_recover:
                logger.info(f"Pipeline successfully recovered using corrected SQL: {final_sql[:80]}...")


            logger.info(f"=== Pipeline Complete ===")
            return PipelineResult(
                success=True,
                sql_query=final_sql,
                explanation=final_explanation,
                selected_tables=architect_output.selected_tables,
                intermediate_steps=steps,
            )

        except Exception as e:
            logger.error(f"Pipeline error: {e}", exc_info=True)
            return PipelineResult(
                success=False,
                error=f"Pipeline execution failed: {str(e)}",
                intermediate_steps=steps,
            )

    def explain_sql(self, sql_query: str) -> str:
        """Explain a SQL query in natural language."""
        self._ensure_initialized()
        prompt = SQL_EXPLAIN_PROMPT.format(
            sql_query=sql_query,
            schema=get_schema(),
        )
        return self._llm.generate(prompt, temperature=0.3)

    def repair_sql(
        self,
        user_query: str,
        failed_sql: str,
        error_message: str,
        connection_params: dict | None = None,
    ) -> PipelineResult:
        """Automatically repair a query that failed execution on the database."""
        self._ensure_initialized()
        steps = []
        logger.info(f"=== Repair Pipeline Start: '{user_query}' (Failed: {failed_sql[:80]}) ===")

        try:
            if connection_params:
                raw_schema = self._get_dynamic_schema(connection_params)
            else:
                raw_schema = get_schema()
                if not raw_schema.strip():
                    return PipelineResult(
                        success=False,
                        error="No active dataset schema found for repair.",
                        intermediate_steps=steps,
                    )
            # Prune schema dynamically using SchemaRetriever
            schema = SchemaRetriever.retrieve_schema(raw_schema, user_query)

            # ── SQL Repair Agent ──
            logger.info("── SQL Repair Agent ──")
            repaired_output = self._repair_agent.run(
                user_query, failed_sql, error_message, schema=schema
            )
            steps.append({
                "agent": "SQL Repair Agent",
                "input_summary": f"Failed SQL: {failed_sql[:80]} | Error: {error_message[:80]}",
                "output_summary": f"Repaired SQL: {repaired_output.sql_query[:80]}...",
                "raw_output": {
                    "sql_query": repaired_output.sql_query,
                    "explanation": repaired_output.explanation,
                },
            })

            # Run through Validator to be absolutely sure the repaired SQL is correct & safe
            logger.info("── Step 3: Validator Agent (Post-Repair) ──")
            self._validator.schema = schema
            validator_output = self._validator.run(
                user_query,
                repaired_output.sql_query,
                repaired_output.explanation,
                schema=schema,
            )

            steps.append({
                "agent": "Validator Agent",
                "input_summary": f"Query to validate: {repaired_output.sql_query[:80]}...",
                "output_summary": f"Valid: {validator_output.is_valid}, Safe: {validator_output.is_safe}",
                "raw_output": {
                    "is_valid": validator_output.is_valid,
                    "is_safe": validator_output.is_safe,
                    "issues": validator_output.issues,
                    "suggestions": validator_output.suggestions,
                    "safety_check": validator_output.safety_check,
                },
            })

            if not validator_output.is_safe:
                return PipelineResult(
                    success=False,
                    error="Repaired query rejected for safety reasons.",
                    intermediate_steps=steps,
                )

            final_sql = validator_output.corrected_sql or repaired_output.sql_query
            final_explanation = validator_output.corrected_explanation or repaired_output.explanation

            logger.info(f"=== Repair Pipeline Complete ===")
            return PipelineResult(
                success=True,
                sql_query=final_sql,
                explanation=final_explanation,
                intermediate_steps=steps,
            )

        except Exception as e:
            logger.error(f"Repair pipeline error: {e}", exc_info=True)
            return PipelineResult(
                success=False,
                error=f"Repair pipeline execution failed: {str(e)}",
                intermediate_steps=steps,
            )

nl2sql_service = NL2SQLService()
