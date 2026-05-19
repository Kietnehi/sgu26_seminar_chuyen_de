import os
import httpx
import pytest

IMPORT_URL = os.getenv("IMPORT_URL", "http://127.0.0.1:8003")

OWNER_ID = "admin_user_id_123"
OWNER_EMAIL = "admin@example.com"

MEMBER_ID = "member_user_id_456"
MEMBER_EMAIL = "member@example.com"


def test_complete_connection_sharing_flow():
    owner_headers = {
        "X-User-ID": OWNER_ID,
        "X-User-Email": OWNER_EMAIL
    }
    
    with httpx.Client(timeout=10.0) as client:
        # Clean up any existing test connections
        conns_before = client.get(f"{IMPORT_URL}/connections", headers=owner_headers).json().get("connections", [])
        for c in conns_before:
            if c["name"] in ["Owner Private DB", "Shared DB"]:
                client.delete(f"{IMPORT_URL}/connections/{c['id']}", headers=owner_headers)

        # 1. OWNER creates Private Connection A
        create_resp_a = client.post(
            f"{IMPORT_URL}/connections",
            headers=owner_headers,
            json={
                "name": "Owner Private DB",
                "db_type": "sqlite",
                "database_name": ":memory:",
            }
        )
        assert create_resp_a.status_code == 200
        conn_a_id = create_resp_a.json()["connection"]["id"]

        # 2. OWNER creates Shared Connection B
        create_resp_b = client.post(
            f"{IMPORT_URL}/connections",
            headers=owner_headers,
            json={
                "name": "Shared DB",
                "db_type": "sqlite",
                "database_name": ":memory:",
            }
        )
        assert create_resp_b.status_code == 200
        conn_b_id = create_resp_b.json()["connection"]["id"]
        
        # 3. OWNER explicitly activates Connection A
        act_resp_a = client.post(f"{IMPORT_URL}/connections/{conn_a_id}/activate", headers=owner_headers)
        assert act_resp_a.status_code == 200

        # Verify Owner's active connection is Connection A
        active_resp_o1 = client.get(f"{IMPORT_URL}/connections/active", headers=owner_headers)
        assert active_resp_o1.json()["connection"]["id"] == conn_a_id

        # 4. OWNER adds MEMBER to Shared Connection B
        add_resp = client.post(
            f"{IMPORT_URL}/connections/{conn_b_id}/members",
            headers=owner_headers,
            json={
                "email": MEMBER_EMAIL,
                "role": "viewer"
            }
        )
        assert add_resp.status_code == 200
        assert add_resp.json()["success"]

        # 5. MEMBER lists connections - they should only see Shared Connection B, role = viewer
        member_headers = {
            "X-User-ID": MEMBER_ID,
            "X-User-Email": MEMBER_EMAIL
        }
        member_list_resp = client.get(f"{IMPORT_URL}/connections", headers=member_headers)
        member_conns = member_list_resp.json()["connections"]
        assert len(member_conns) == 1
        assert member_conns[0]["id"] == conn_b_id
        assert member_conns[0]["role"] == "viewer"

        # 6. MEMBER activates Shared Connection B
        act_resp_b = client.post(f"{IMPORT_URL}/connections/{conn_b_id}/activate", headers=member_headers)
        assert act_resp_b.status_code == 200
        assert act_resp_b.json()["success"]

        # 7. MEMBER active connection must be Connection B
        active_resp_m = client.get(f"{IMPORT_URL}/connections/active", headers=member_headers)
        assert active_resp_m.json()["connection"]["id"] == conn_b_id

        # 8. OWNER active connection must STILL be Connection A (Isolated concurrent sessions!)
        active_resp_o2 = client.get(f"{IMPORT_URL}/connections/active", headers=owner_headers)
        assert active_resp_o2.json()["connection"]["id"] == conn_a_id

        # 9. Clean up and verify membership deletion cascades
        delete_resp_b = client.delete(f"{IMPORT_URL}/connections/{conn_b_id}", headers=owner_headers)
        assert delete_resp_b.status_code == 200

        member_list_resp_final = client.get(f"{IMPORT_URL}/connections", headers=member_headers)
        assert len(member_list_resp_final.json()["connections"]) == 0

        # Clean up Connection A
        client.delete(f"{IMPORT_URL}/connections/{conn_a_id}", headers=owner_headers)
