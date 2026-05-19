"""Connection Manager router — CRUD for saved database connections."""

import logging
from typing import Optional
from fastapi import APIRouter, Header, Request, HTTPException
from schemas.connection_schemas import (
    CreateConnectionRequest, ConnectionResponse,
    ConnectionListResponse, TestConnectionResponse, SchemaResponse,
)
from services.connection_service import connection_service

router = APIRouter()
logger = logging.getLogger(__name__)


# IMPORTANT: All literal/specific routes MUST come before /{conn_id} parameterized routes.
# Starlette matches routes in registration order — /{conn_id} would shadow /active, /schema, etc.

@router.get("", response_model=ConnectionListResponse)
async def list_connections(x_user_id: str = Header(default="public"), x_user_email: Optional[str] = Header(default=None)):
    connections = connection_service.list_all(user_id=x_user_id, email=x_user_email)
    return ConnectionListResponse(success=True, connections=connections)


@router.post("", response_model=ConnectionResponse)
async def create_connection(req: CreateConnectionRequest, x_user_id: str = Header(default="public")):
    from services.connection_service import parse_connection_string

    host = req.host
    port = req.port
    database_name = req.database_name
    username = req.username
    password = req.password

    if req.connection_string:
        parsed = parse_connection_string(req.connection_string)
        if not host: host = parsed.get("host")
        if not port: port = parsed.get("port")
        if not database_name: database_name = parsed.get("database_name") or ""
        if not username: username = parsed.get("username")
        if not password: password = parsed.get("password")

    existing = connection_service.find_by_params(
        x_user_id, req.db_type, host, port, database_name,
    )
    if existing:
        return ConnectionResponse(success=True, connection=existing)

    ok, msg = connection_service.test_params(
        req.db_type, host, port,
        database_name, username, password,
        req.connection_string
    )
    if not ok:
        return ConnectionResponse(success=False, error=f"Cannot connect: {msg}")
    try:
        conn = connection_service.create(
            x_user_id, req.name, req.db_type, host, port,
            database_name, username, password,
            req.connection_string
        )
        return ConnectionResponse(success=True, connection=conn)
    except Exception as e:
        logger.error(f"create_connection error: {e}")
        return ConnectionResponse(success=False, error=str(e))


@router.post("/deactivate")
async def deactivate(x_user_id: str = Header(default="public")):
    connection_service.deactivate_all(user_id=x_user_id)
    return {"success": True, "message": "No active data source selected"}


@router.get("/active")
async def get_active(x_user_id: str = Header(default="public"), x_user_email: Optional[str] = Header(default=None)):
    active = connection_service.get_active(user_id=x_user_id, email=x_user_email)
    if not active:
        return {"success": True, "connection": None}
    return {"success": True, "connection": active}


@router.get("/active/full")
async def get_active_full(x_user_id: str = Header(default="public"), x_user_email: Optional[str] = Header(default=None)):
    """Return active connection including password and mdl_manifest (internal use by query-service)."""
    raw = connection_service.get_active_raw(user_id=x_user_id, email=x_user_email)
    if not raw:
        return {"success": True, "connection": None}
    return {"success": True, "connection": raw}


@router.get("/active/any")
async def get_active_any():
    """Return the globally active connection regardless of user_id (internal use only — called by query-service)."""
    raw = connection_service.get_any_active_raw()
    if not raw:
        return {"success": True, "connection": None}
    return {"success": True, "connection": raw}


@router.get("/schema", response_model=SchemaResponse)
async def get_active_schema(x_user_id: str = Header(default="public"), x_user_email: Optional[str] = Header(default=None)):
    """Return schema of active connection (consumed by nl2sql schema_cache)."""
    schema, active, raw_schema = connection_service.get_active_schema(user_id=x_user_id, email=x_user_email)
    return SchemaResponse(
        success=True,
        schema=schema,
        raw_schema=raw_schema,
        has_active=active is not None,
        connection_name=active.name if active else None,
        db_type=active.db_type if active else None,
    )


@router.get("/preview-data")
async def get_table_data_preview(table: str, limit: int = 10, x_user_id: str = Header(default="public"), x_user_email: Optional[str] = Header(default=None)):
    """Return data preview for a table."""
    try:
        data = connection_service.preview_table_data(x_user_id, table, limit, email=x_user_email)
        return {"success": True, "data": data}
    except Exception as e:
        logger.error(f"get_table_data_preview error: {e}")
        return {"success": False, "error": str(e)}


# ── Parameterized routes (must come LAST) ────────────────────────────────────

@router.get("/{conn_id}")
async def get_connection(conn_id: str, x_user_id: str = Header(default="public"), x_user_email: Optional[str] = Header(default=None)):
    conn = connection_service.get_by_id(conn_id, user_id=x_user_id, email=x_user_email)
    if not conn:
        raise HTTPException(status_code=404, detail="Connection not found")
    raw = connection_service.get_by_id_raw(conn_id, user_id=x_user_id, email=x_user_email)
    mdl_manifest = raw.get("mdl_manifest") if raw else None
    return {"success": True, "connection": conn, "mdl_manifest": mdl_manifest}


@router.delete("/{conn_id}")
async def delete_connection(conn_id: str, x_user_id: str = Header(default="public")):
    ok = connection_service.delete(conn_id, user_id=x_user_id)
    return {"success": ok}


@router.post("/{conn_id}/activate")
async def activate_connection(conn_id: str, x_user_id: str = Header(default="public"), x_user_email: Optional[str] = Header(default=None)):
    ok = connection_service.activate(conn_id, user_id=x_user_id, email=x_user_email)
    return {"success": ok}


@router.post("/{conn_id}/test", response_model=TestConnectionResponse)
async def test_connection(conn_id: str, x_user_id: str = Header(default="public"), x_user_email: Optional[str] = Header(default=None)):
    ok, msg = connection_service.test_by_id(conn_id, user_id=x_user_id, email=x_user_email)
    return TestConnectionResponse(success=ok, message=msg)


@router.post("/{conn_id}/members")
async def add_member(conn_id: str, request: Request, x_user_id: str = Header(default="public")):
    try:
        body = await request.json()
        email = body.get("email")
        role = body.get("role", "viewer")
        if not email:
            return {"success": False, "error": "Email is required"}
        ok = connection_service.add_member(conn_id, x_user_id, email, role)
        return {"success": ok}
    except Exception as e:
        logger.error(f"add_member error: {e}")
        return {"success": False, "error": str(e)}


@router.get("/{conn_id}/members")
async def get_members(conn_id: str, x_user_id: str = Header(default="public")):
    try:
        members = connection_service.get_members(conn_id, x_user_id)
        return {"success": True, "members": members}
    except Exception as e:
        logger.error(f"get_members error: {e}")
        return {"success": False, "error": str(e)}


@router.delete("/{conn_id}/members/{email}")
async def remove_member(conn_id: str, email: str, x_user_id: str = Header(default="public")):
    try:
        ok = connection_service.remove_member(conn_id, x_user_id, email)
        return {"success": ok}
    except Exception as e:
        logger.error(f"remove_member error: {e}")
        return {"success": False, "error": str(e)}
