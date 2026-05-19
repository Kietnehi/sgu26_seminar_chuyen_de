"""API Gateway orchestration service — communicates via Kafka."""

import logging
import uuid
from datetime import datetime, timezone
from typing import Optional
import httpx

from core.config import get_settings
from core.history import history_manager
from core.kafka_producer import request
from domain.models import GatewayResult

logger = logging.getLogger(__name__)
settings = get_settings()


class GatewayService:
    """Orchestrates calls between NL2SQL and Query services."""

    async def _get_connection_params(self, connection_id: Optional[str], user_id: str, user_email: Optional[str] = None) -> Optional[dict]:
        """Fetch connection parameters from import-service (source of truth for active connections)."""
        if not connection_id:
            return None
        try:
            headers = {"X-User-ID": user_id}
            if user_email:
                headers["X-User-Email"] = user_email
            async with httpx.AsyncClient(timeout=5.0) as client:
                resp = await client.get(
                    f"{settings.IMPORT_SERVICE_URL}/connections/{connection_id}",
                    headers=headers,
                )
                if resp.status_code != 200:
                    logger.warning(f"Connection {connection_id} not found in import-service")
                    return None
                data = resp.json()
                conn = data.get("connection") if isinstance(data, dict) else None
                if not conn:
                    return None
                return {
                    "host": conn.get("host"),
                    "port": conn.get("port"),
                    "database_name": conn.get("database_name", ""),
                    "username": conn.get("username"),
                    "db_type": conn.get("db_type", "postgresql"),
                    "connection_string": conn.get("connection_string"),
                    "dataset_id": conn.get("dataset_id"),
                    "mdl_manifest": data.get("mdl_manifest"),
                }
        except Exception as e:
            logger.error(f"Failed to resolve connection {connection_id}: {e}")
            return None

    async def ask(self, question: str, connection_id: Optional[str] = None, user_id: str = "public", user_email: Optional[str] = None) -> GatewayResult:
        """Full pipeline: NL → SQL → Execute → Response."""
        logger.info(f"[Gateway] Processing question: '{question}' (connection: {connection_id})")
        correlation_id = str(uuid.uuid4())

        # Resolve connection params
        connection_params = await self._get_connection_params(connection_id, user_id, user_email)

        # Step 1: NL2SQL via Kafka
        try:
            nl2sql_payload = {"correlation_id": correlation_id, "query": question}
            if connection_params:
                nl2sql_payload["connection_params"] = connection_params
                
            nl2sql_data = await request(
                topic="nl2sql.requests",
                payload=nl2sql_payload,
                timeout=60.0,
            )
        except Exception as e:
            logger.error(f"[Gateway] NL2SQL error: {e}")
            return GatewayResult(success=False, error=f"NL2SQL service unavailable: {e}")

        if not nl2sql_data.get("success"):
            error = nl2sql_data.get("error", "SQL generation failed")
            history_manager.log_query(question, "", "", False)
            return GatewayResult(
                success=False,
                error=error,
                metadata={"intermediate_steps": nl2sql_data.get("intermediate_steps", [])},
            )

        sql_query = nl2sql_data["sql_query"]
        explanation = nl2sql_data["explanation"]
        selected_tables = nl2sql_data.get("selected_tables", [])
        intermediate_steps = nl2sql_data.get("intermediate_steps", [])

        # Step 2: Execute SQL via Kafka with Self-Repair Loop
        max_attempts = 3
        attempt = 1
        
        current_sql = sql_query
        current_explanation = explanation
        db_error = ""

        while attempt <= max_attempts:
            logger.info(f"[Gateway] Execution attempt {attempt} for SQL: {current_sql[:80]}...")
            
            try:
                query_payload = {
                    "correlation_id": correlation_id, 
                    "sql_query": current_sql
                }
                if connection_params:
                    query_payload["connection_params"] = connection_params

                query_data = await request(
                    topic="query.requests",
                    payload=query_payload,
                    timeout=30.0,
                )
            except Exception as e:
                logger.error(f"[Gateway] Query service error: {e}")
                history_manager.log_query(question, current_sql, current_explanation, False)
                return GatewayResult(
                    success=False,
                    sql_query=current_sql,
                    explanation=current_explanation,
                    error=f"Query service unavailable: {e}",
                    metadata={"selected_tables": selected_tables, "intermediate_steps": intermediate_steps},
                )

            if query_data.get("success"):
                logger.info(f"[Gateway] Query execution succeeded on attempt {attempt}!")
                break
                
            db_error = query_data.get("error", "Query execution failed")
            logger.warning(f"[Gateway] DB Execution Attempt {attempt} failed: {db_error}")
            
            if attempt == max_attempts:
                break
                
            logger.info(f"[Gateway] Attempting to self-repair SQL query...")
            attempt += 1
            
            try:
                repair_payload = {
                    "correlation_id": correlation_id,
                    "action": "repair",
                    "query": question,
                    "failed_sql": current_sql,
                    "error_message": db_error,
                }
                if connection_params:
                    repair_payload["connection_params"] = connection_params
                    
                repair_res = await request(
                    topic="nl2sql.requests",
                    payload=repair_payload,
                    timeout=45.0,
                )
                
                if repair_res.get("success"):
                    current_sql = repair_res["sql_query"]
                    current_explanation = repair_res["explanation"]
                    if "intermediate_steps" in repair_res:
                        intermediate_steps.extend(repair_res["intermediate_steps"])
                else:
                    logger.warning(f"[Gateway] Self-repair failed: {repair_res.get('error')}")
                    break
                    
            except Exception as e:
                logger.error(f"[Gateway] Error during self-repair call: {e}")
                break

        if not query_data.get("success"):
            history_manager.log_query(question, current_sql, current_explanation, False)
            return GatewayResult(
                success=False,
                sql_query=current_sql,
                explanation=current_explanation,
                error=db_error,
                metadata={"selected_tables": selected_tables, "intermediate_steps": intermediate_steps},
            )

        row_count = query_data.get("row_count", 0)
        history_manager.log_query(question, current_sql, current_explanation, True, row_count)

        return GatewayResult(
            success=True,
            sql_query=current_sql,
            explanation=current_explanation,
            data={
                "columns": query_data.get("columns", []),
                "rows": query_data.get("rows", []),
                "row_count": row_count,
            },
            metadata={
                "correlation_id": correlation_id,
                "selected_tables": selected_tables,
                "intermediate_steps": intermediate_steps,
                "timestamp": datetime.now(timezone.utc).isoformat(),
            },
        )

    async def explain(self, sql_query: str, connection_id: Optional[str] = None, user_id: str = "public") -> dict:
        """Explain a SQL query — still calls NL2SQL via Kafka."""
        correlation_id = str(uuid.uuid4())
        try:
            result = await request(
                topic="nl2sql.requests",
                payload={"correlation_id": correlation_id, "action": "explain", "sql_query": sql_query},
                timeout=30.0,
            )
            return result
        except Exception as e:
            return {"success": False, "error": str(e)}

    async def manual_query(
        self,
        sql_query: str,
        question: str | None = None,
        sql_original: str | None = None,
        connection_id: Optional[str] = None,
        user_id: str = "public",
        user_email: Optional[str] = None
    ) -> GatewayResult:
        """Execute a user-edited SQL query via the Query service."""
        
        # Resolve connection params
        connection_params = await self._get_connection_params(connection_id, user_id, user_email)
        
        async with httpx.AsyncClient(timeout=60.0) as client:
            try:
                payload = {"sql_query": sql_query}
                if connection_params:
                    payload["connection_params"] = connection_params
                    
                query_resp = await client.post(
                    f"{settings.QUERY_SERVICE_URL}/execute",
                    json=payload,
                )
                query_data = query_resp.json()
            except Exception as e:
                logger.error(f"[Gateway] Query service error: {e}")
                history_manager.log_query(
                    question or "",
                    sql_query,
                    "",
                    False,
                    source="manual",
                    sql_original=sql_original,
                )
                return GatewayResult(
                    success=False,
                    sql_query=sql_query,
                    error=f"Query service unavailable: {str(e)}",
                    metadata={
                        "source": "manual",
                        "sql_original": sql_original,
                    },
                )

            if not query_data.get("success"):
                error = query_data.get("error", "Query execution failed")
                history_manager.log_query(
                    question or "",
                    sql_query,
                    "",
                    False,
                    source="manual",
                    sql_original=sql_original,
                )
                return GatewayResult(
                    success=False,
                    sql_query=sql_query,
                    error=error,
                    metadata={
                        "source": "manual",
                        "sql_original": sql_original,
                    },
                )

            row_count = query_data.get("row_count", 0)
            duration_ms = query_data.get("duration_ms", 0)
            history_manager.log_query(
                question or "",
                sql_query,
                "",
                True,
                row_count,
                source="manual",
                sql_original=sql_original,
                duration_ms=duration_ms,
            )

            return GatewayResult(
                success=True,
                sql_query=sql_query,
                data={
                    "columns": query_data.get("columns", []),
                    "rows": query_data.get("rows", []),
                    "row_count": row_count,
                },
                metadata={
                    "timestamp": datetime.now(timezone.utc).isoformat(),
                    "duration_ms": duration_ms,
                    "truncated": query_data.get("truncated", False),
                    "source": "manual",
                    "sql_original": sql_original,
                },
            )


gateway_service = GatewayService()
