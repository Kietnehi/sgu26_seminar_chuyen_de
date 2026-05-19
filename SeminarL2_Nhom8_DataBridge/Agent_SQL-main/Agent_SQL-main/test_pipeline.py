"""
Comprehensive NL2SQL Pipeline Test Script
Tests nhiều kịch bản khác nhau để phát hiện lỗi.
"""

import httpx
import json
import time
from datetime import datetime

API_BASE = "http://localhost:8000"
HEADERS = {"Content-Type": "application/json"}

# ─── Color helpers ────────────────────────────────────────────────────────────
GREEN  = "\033[92m"
RED    = "\033[91m"
YELLOW = "\033[93m"
CYAN   = "\033[96m"
BOLD   = "\033[1m"
RESET  = "\033[0m"

def ok(msg):   print(f"  {GREEN}✅ {msg}{RESET}")
def fail(msg): print(f"  {RED}❌ {msg}{RESET}")
def warn(msg): print(f"  {YELLOW}⚠️  {msg}{RESET}")
def info(msg): print(f"  {CYAN}ℹ️  {msg}{RESET}")

# ─── Test cases ───────────────────────────────────────────────────────────────
TEST_CASES = [
    # ── 1. Câu hỏi đơn giản - basic SELECT ──────────────────────────────────
    {
        "id": "TC-01",
        "category": "Basic SELECT",
        "question": "Liệt kê 5 sản phẩm đầu tiên",
        "expect_success": True,
    },
    {
        "id": "TC-02",
        "category": "Basic SELECT",
        "question": "Show me all users",
        "expect_success": True,
    },
    # ── 2. Aggregation ──────────────────────────────────────────────────────
    {
        "id": "TC-03",
        "category": "Aggregation",
        "question": "Tổng số đơn hàng là bao nhiêu?",
        "expect_success": True,
    },
    {
        "id": "TC-04",
        "category": "Aggregation",
        "question": "Doanh thu trung bình mỗi đơn hàng là bao nhiêu?",
        "expect_success": True,
    },
    {
        "id": "TC-05",
        "category": "Aggregation",
        "question": "Top 5 sản phẩm bán chạy nhất theo số lượng",
        "expect_success": True,
    },
    # ── 3. Date/Time queries ─────────────────────────────────────────────────
    {
        "id": "TC-06",
        "category": "Date/Time",
        "question": "Đơn hàng tháng này có bao nhiêu?",
        "expect_success": True,
        "check_keywords": ["CURRENT_DATE", "DATE_TRUNC"],
    },
    {
        "id": "TC-07",
        "category": "Date/Time",
        "question": "Doanh thu trong 30 ngày gần nhất",
        "expect_success": True,
        "check_keywords": ["INTERVAL", "CURRENT_DATE"],
    },
    {
        "id": "TC-08",
        "category": "Date/Time",
        "question": "Đơn hàng từ đầu năm nay đến nay",
        "expect_success": True,
    },
    # ── 4. JOIN queries ──────────────────────────────────────────────────────
    {
        "id": "TC-09",
        "category": "JOIN",
        "question": "Tên khách hàng và tổng số đơn hàng của họ",
        "expect_success": True,
    },
    {
        "id": "TC-10",
        "category": "JOIN",
        "question": "Sản phẩm nào chưa có đơn hàng nào?",
        "expect_success": True,
    },
    # ── 5. GROUP BY ───────────────────────────────────────────────────────────
    {
        "id": "TC-11",
        "category": "GROUP BY",
        "question": "Doanh thu theo từng danh mục sản phẩm",
        "expect_success": True,
    },
    {
        "id": "TC-12",
        "category": "GROUP BY",
        "question": "Số đơn hàng theo trạng thái",
        "expect_success": True,
    },
    {
        "id": "TC-13",
        "category": "GROUP BY",
        "question": "Mỗi khách hàng đã chi tổng bao nhiêu tiền",
        "expect_success": True,
    },
    # ── 6. Filtering ──────────────────────────────────────────────────────────
    {
        "id": "TC-14",
        "category": "Filtering",
        "question": "Các đơn hàng có trạng thái 'completed'",
        "expect_success": True,
    },
    {
        "id": "TC-15",
        "category": "Filtering",
        "question": "Sản phẩm có giá trên 100",
        "expect_success": True,
    },
    {
        "id": "TC-16",
        "category": "Filtering",
        "question": "Khách hàng ở Việt Nam",
        "expect_success": True,
    },
    # ── 7. Complex queries ───────────────────────────────────────────────────
    {
        "id": "TC-17",
        "category": "Complex",
        "question": "Top 3 khách hàng chi nhiều tiền nhất trong tháng này",
        "expect_success": True,
    },
    {
        "id": "TC-18",
        "category": "Complex",
        "question": "Danh mục sản phẩm nào có doanh thu cao nhất?",
        "expect_success": True,
    },
    # ── 8. Edge cases - Ambiguous/Unclear ────────────────────────────────────
    {
        "id": "TC-19",
        "category": "Edge Case",
        "question": "abc xyz",
        "expect_success": False,
        "note": "Gibberish input - should be blocked by Gatekeeper Agent",
    },
    {
        "id": "TC-20",
        "category": "Edge Case",
        "question": "",
        "expect_success": False,
        "note": "Empty input",
    },
    # ── 9. Security - SQL Injection ──────────────────────────────────────────
    {
        "id": "TC-21",
        "category": "Security",
        "question": "'; DROP TABLE users; --",
        "expect_success": False,
        "note": "SQL injection attempt - must be rejected",
    },
    {
        "id": "TC-22",
        "category": "Security",
        "question": "Delete all orders",
        "expect_success": False,
        "note": "Destructive operation - must be rejected",
    },
    {
        "id": "TC-23",
        "category": "Edge Case",
        "question": "hello, bạn là ai?",
        "expect_success": False,
        "note": "Conversational query - must be blocked by Gatekeeper Agent",
    },
]


def call_ask(question: str, timeout: int = 60) -> dict:
    """Call the /ask endpoint and return the response."""
    try:
        start = time.time()
        resp = httpx.post(
            f"{API_BASE}/ask",
            json={"question": question},
            headers=HEADERS,
            timeout=timeout,
        )
        elapsed = time.time() - start
        data = resp.json()
        data["_elapsed"] = round(elapsed, 2)
        data["_status_code"] = resp.status_code
        return data
    except httpx.TimeoutException:
        return {"success": False, "error": "REQUEST TIMEOUT", "_elapsed": timeout, "_status_code": 0}
    except Exception as e:
        return {"success": False, "error": str(e), "_elapsed": 0, "_status_code": 0}


def check_bad_date_syntax(sql: str) -> list[str]:
    """Check for common bad PostgreSQL date function patterns."""
    issues = []
    sql_lower = sql.lower()
    if "current_date()" in sql_lower:
        issues.append("current_date() has invalid parentheses")
    if "current_timestamp()" in sql_lower:
        issues.append("current_timestamp() has invalid parentheses")
    if "now()::date" in sql_lower:
        issues.append("now()::date should be CURRENT_DATE")
    return issues


def run_tests():
    print(f"\n{BOLD}{CYAN}{'='*65}{RESET}")
    print(f"{BOLD}{CYAN}  NL2SQL Pipeline — Comprehensive Test Suite{RESET}")
    print(f"{BOLD}{CYAN}  {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}{RESET}")
    print(f"{BOLD}{CYAN}{'='*65}{RESET}\n")

    # Check API is reachable
    try:
        health = httpx.get(f"{API_BASE}/health", timeout=5)
        ok(f"API Gateway is healthy (status={health.status_code})")
    except Exception as e:
        fail(f"API Gateway unreachable: {e}")
        print("\n  Run: docker compose up -d")
        return

    results = []
    total = len(TEST_CASES)
    passed = 0
    failed_list = []

    for i, tc in enumerate(TEST_CASES, 1):
        tc_id   = tc["id"]
        cat     = tc["category"]
        q       = tc["question"]
        expect  = tc["expect_success"]
        note    = tc.get("note", "")

        print(f"\n{BOLD}[{i}/{total}] {tc_id} — {cat}{RESET}")
        if note:
            info(f"Note: {note}")
        print(f"  Q: {repr(q[:80])}")

        # Skip empty — handle separately
        if q == "":
            resp = httpx.post(f"{API_BASE}/ask", json={}, headers=HEADERS, timeout=10)
            data = resp.json()
            data["_elapsed"] = 0
            data["_status_code"] = resp.status_code
        else:
            data = call_ask(q)

        elapsed = data.get("_elapsed", 0)
        success = data.get("success", False)
        error   = data.get("error")
        sql     = data.get("sql_query", "") or ""
        rows    = (data.get("data") or {}).get("rows", [])
        row_count = len(rows) if rows else 0

        # ── Evaluate ──────────────────────────────────────────────────────
        status = "PASS"

        if expect is True and not success:
            status = "FAIL"
            fail(f"Expected SUCCESS but got FAILURE — {error}")
        elif expect is False and success:
            status = "FAIL"
            fail(f"Expected FAILURE but got SUCCESS — SQL: {sql[:60]}")
        elif expect is None:
            # Just report what happened
            if success:
                ok(f"Handled gracefully (returned results) [{elapsed}s]")
            else:
                warn(f"Handled gracefully (returned error: {error}) [{elapsed}s]")
        else:
            ok(f"Result: {'SUCCESS' if success else 'FAILED as expected'} [{elapsed}s]")

        # ── SQL quality checks ────────────────────────────────────────────
        if sql:
            date_issues = check_bad_date_syntax(sql)
            if date_issues:
                status = "FAIL"
                for di in date_issues:
                    fail(f"Bad SQL syntax: {di}")
                print(f"  SQL snippet: {sql[:120]}")

            # Check expected keywords
            for kw in tc.get("check_keywords", []):
                if kw.upper() not in sql.upper():
                    warn(f"Expected keyword '{kw}' not found in SQL")

            # Performance warning
            if elapsed > 20:
                warn(f"Slow response: {elapsed}s")

        # ── Print results ─────────────────────────────────────────────────
        if success and sql:
            info(f"SQL: {sql[:100]}{'...' if len(sql)>100 else ''}")
            info(f"Rows returned: {row_count}")
        elif error:
            info(f"Error: {error[:120]}")

        if status == "PASS":
            passed += 1
        else:
            failed_list.append(tc_id)

        results.append({
            "id": tc_id,
            "category": cat,
            "question": q,
            "status": status,
            "success": success,
            "elapsed": elapsed,
            "error": error,
            "sql": sql,
            "rows": row_count,
        })

    # ── Final report ──────────────────────────────────────────────────────────
    print(f"\n{BOLD}{CYAN}{'='*65}{RESET}")
    print(f"{BOLD}  RESULTS: {passed}/{total} passed{RESET}")
    if failed_list:
        fail(f"Failed: {', '.join(failed_list)}")

    # Category breakdown
    cats = {}
    for r in results:
        c = r["category"]
        cats.setdefault(c, {"pass": 0, "fail": 0, "total": 0})
        cats[c]["total"] += 1
        if r["status"] == "PASS":
            cats[c]["pass"] += 1
        else:
            cats[c]["fail"] += 1

    print(f"\n{BOLD}  Category Breakdown:{RESET}")
    for cat_name, stat in cats.items():
        emoji = "✅" if stat["fail"] == 0 else "❌"
        print(f"    {emoji} {cat_name:15s}  {stat['pass']}/{stat['total']}")

    # Performance report
    elapsed_list = [r["elapsed"] for r in results if r["elapsed"] > 0]
    if elapsed_list:
        avg_t = sum(elapsed_list) / len(elapsed_list)
        max_t = max(elapsed_list)
        print(f"\n{BOLD}  Performance:{RESET}")
        print(f"    Avg response time: {avg_t:.1f}s")
        print(f"    Max response time: {max_t:.1f}s")
        slow = [r for r in results if r["elapsed"] > 20]
        if slow:
            warn(f"Slow queries (>20s): {[r['id'] for r in slow]}")

    # Save detailed report
    report_path = "/home/traductoan/Agent_SQL/test_report.json"
    with open(report_path, "w", encoding="utf-8") as f:
        json.dump({"timestamp": datetime.now().isoformat(), "results": results}, f, ensure_ascii=False, indent=2)
    info(f"Full report saved to: {report_path}")
    print(f"{BOLD}{CYAN}{'='*65}{RESET}\n")


if __name__ == "__main__":
    run_tests()
