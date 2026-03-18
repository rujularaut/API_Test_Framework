import pytest
import requests
import time
from db_logger import log_result

BASE = "http://127.0.0.1:5000"

# ── Helper ──────────────────────────────────────────────
def timed_request(method, url, **kwargs):
    start = time.time()
    res   = requests.request(method, url, **kwargs)
    ms    = round((time.time() - start) * 1000, 2)
    return res, ms

# ── POST /transactions ───────────────────────────────────

def test_add_expense_transaction():
    payload = {"title": "Zomato", "amount": 250, "type": "expense", "date": "2026-03-18"}
    res, ms = timed_request("POST", f"{BASE}/transactions", json=payload)
    status  = "PASS" if res.status_code == 201 else "FAIL"
    log_result("test_add_expense_transaction", status, ms, res.status_code)
    assert res.status_code == 201
    assert res.json()["category"] == "food"

def test_add_income_transaction():
    payload = {"title": "Stipend", "amount": 50000, "type": "income", "date": "2026-03-18"}
    res, ms = timed_request("POST", f"{BASE}/transactions", json=payload)
    status  = "PASS" if res.status_code == 201 else "FAIL"
    log_result("test_add_income_transaction", status, ms, res.status_code)
    assert res.status_code == 201
    assert res.json()["category"] == "income"

def test_add_missing_title():
    payload = {"amount": 100, "type": "expense", "date": "2026-03-18"}
    res, ms = timed_request("POST", f"{BASE}/transactions", json=payload)
    status  = "PASS" if res.status_code in [400, 500] else "FAIL"
    log_result("test_add_missing_title", status, ms, res.status_code,
               "Should reject missing title")
    assert res.status_code in [400, 500]

def test_add_missing_amount():
    payload = {"title": "Netflix", "type": "expense", "date": "2026-03-18"}
    res, ms = timed_request("POST", f"{BASE}/transactions", json=payload)
    status  = "PASS" if res.status_code in [400, 500] else "FAIL"
    log_result("test_add_missing_amount", status, ms, res.status_code,
               "Should reject missing amount")
    assert res.status_code in [400, 500]

def test_add_invalid_amount_type():
    payload = {"title": "Uber", "amount": "not_a_number", "type": "expense", "date": "2026-03-18"}
    res, ms = timed_request("POST", f"{BASE}/transactions", json=payload)
    status  = "PASS" if res.status_code in [400, 500] else "FAIL"
    log_result("test_add_invalid_amount_type", status, ms, res.status_code,
               "Should reject non-numeric amount")
    assert res.status_code in [400, 500]

# ── GET /transactions ────────────────────────────────────

def test_get_all_transactions():
    res, ms = timed_request("GET", f"{BASE}/transactions")
    status  = "PASS" if res.status_code == 200 else "FAIL"
    log_result("test_get_all_transactions", status, ms, res.status_code)
    assert res.status_code == 200
    assert isinstance(res.json(), list)

def test_get_transactions_have_required_fields():
    res, ms = timed_request("GET", f"{BASE}/transactions")
    data    = res.json()
    status  = "PASS" if res.status_code == 200 else "FAIL"
    log_result("test_get_transactions_have_required_fields", status, ms, res.status_code)
    assert res.status_code == 200
    if len(data) > 0:
        for field in ["id", "title", "amount", "type", "category", "date"]:
            assert field in data[0], f"Missing field: {field}"

# ── GET /summary ─────────────────────────────────────────

def test_summary_returns_correct_keys():
    time.sleep(0.3)
    res, ms = timed_request("GET", f"{BASE}/summary")
    status  = "PASS" if res.status_code == 200 else "FAIL"
    log_result("test_summary_returns_correct_keys", status, ms, res.status_code)
    assert res.status_code == 200
    data = res.json()
    for key in ["total_income", "total_expense", "balance", "by_category"]:
        assert key in data, f"Missing key: {key}"

def test_summary_balance_is_correct():
    time.sleep(0.3)
    res, ms = timed_request("GET", f"{BASE}/summary")
    data    = res.json()
    status  = "PASS" if res.status_code == 200 else "FAIL"
    log_result("test_summary_balance_is_correct", status, ms, res.status_code)
    expected_balance = round(data["total_income"] - data["total_expense"], 2)
    assert round(data["balance"], 2) == expected_balance

# ── DELETE /transactions ─────────────────────────────────

def test_delete_valid_transaction():
    # first add one
    payload = {"title": "TestDelete", "amount": 1, "type": "expense", "date": "2026-03-18"}
    add_res = requests.post(f"{BASE}/transactions", json=payload)
    t_id    = add_res.json().get("id") or \
              requests.get(f"{BASE}/transactions").json()[-1]["id"]
    res, ms = timed_request("DELETE", f"{BASE}/transactions/{t_id}")
    status  = "PASS" if res.status_code == 200 else "FAIL"
    log_result("test_delete_valid_transaction", status, ms, res.status_code)
    assert res.status_code == 200

def test_delete_nonexistent_transaction():
    res, ms = timed_request("DELETE", f"{BASE}/transactions/99999")
    status  = "PASS" if res.status_code in [200, 404] else "FAIL"
    log_result("test_delete_nonexistent_transaction", status, ms, res.status_code,
               "Deleting non-existent ID")
    assert res.status_code in [200, 404]

# ── Auto-categorization ──────────────────────────────────

def test_categorization_food():
    payload = {"title": "Swiggy order", "amount": 300, "type": "expense", "date": "2026-03-18"}
    res, ms = timed_request("POST", f"{BASE}/transactions", json=payload)
    log_result("test_categorization_food", "PASS" if res.json()["category"] == "food" else "FAIL", ms, res.status_code)
    assert res.json()["category"] == "food"

def test_categorization_shopping():
    payload = {"title": "Amazon purchase", "amount": 999, "type": "expense", "date": "2026-03-18"}
    res, ms = timed_request("POST", f"{BASE}/transactions", json=payload)
    log_result("test_categorization_shopping", "PASS" if res.json()["category"] == "shopping" else "FAIL", ms, res.status_code)
    assert res.json()["category"] == "shopping"

def test_categorization_unknown_goes_to_other():
    payload = {"title": "RandomXYZ123", "amount": 50, "type": "expense", "date": "2026-03-18"}
    res, ms = timed_request("POST", f"{BASE}/transactions", json=payload)
    log_result("test_categorization_other", "PASS" if res.json()["category"] == "other" else "FAIL", ms, res.status_code)
    assert res.json()["category"] == "other"

# ── Response time ────────────────────────────────────────

def test_response_time_under_500ms():
    res, ms = timed_request("GET", f"{BASE}/transactions")
    status  = "PASS" if ms < 500 else "FAIL"
    log_result("test_response_time_under_500ms", status, ms, res.status_code,
               f"Response time: {ms}ms")
    assert ms < 500, f"Too slow: {ms}ms"