#!/usr/bin/env python3
"""
End-to-end API test script for Manufacturing QC backend.
Run with: python test_api.py
Requires the API to be running at http://localhost:8000 (docker compose up).
"""
import sys
from datetime import datetime, timezone
from typing import Any

import requests

BASE = "http://localhost:8000"
PASS = "\033[32m✓\033[0m"
FAIL = "\033[31m✗\033[0m"
INFO = "\033[34m→\033[0m"


# ──────────────────────────────────────────────
# Helpers
# ──────────────────────────────────────────────

def ok(msg: str) -> None:
    print(f"  {PASS} {msg}")


def fail(msg: str, detail: Any = "") -> None:
    print(f"  {FAIL} {msg}")
    if detail:
        print(f"      {detail}")


def section(title: str) -> None:
    print(f"\n{INFO} {title}")


def check(condition: bool, msg: str, detail: Any = "") -> bool:
    if condition:
        ok(msg)
    else:
        fail(msg, detail)
    return condition


def post(path: str, body: dict) -> requests.Response:
    return requests.post(f"{BASE}{path}", json=body)


def get(path: str, params: dict | None = None) -> requests.Response:
    return requests.get(f"{BASE}{path}", params=params)


def patch(path: str, body: dict) -> requests.Response:
    return requests.patch(f"{BASE}{path}", json=body)


def delete(path: str) -> requests.Response:
    return requests.delete(f"{BASE}{path}")


# ──────────────────────────────────────────────
# Tests
# ──────────────────────────────────────────────

errors = 0


def run_tests() -> None:
    global errors

    # ── 1. Health ──────────────────────────────
    section("Health checks")
    r = get("/health")
    if not check(r.status_code == 200, "GET /health returns 200", r.text):
        errors += 1
    if not check(r.json().get("status") == "ok", "status == ok"):
        errors += 1

    r = get("/ready")
    if not check(r.status_code == 200, "GET /ready returns 200"):
        errors += 1

    # ── 2. Factory CRUD ────────────────────────
    section("Factory CRUD")
    r = post("/factories", {"name": "Test Factory", "location": "Chennai, India", "timezone": "Asia/Kolkata"})
    if not check(r.status_code == 201, "POST /factories → 201", r.text):
        errors += 1
        print("  Cannot continue without factory."); return
    factory = r.json()
    factory_id = factory["id"]
    ok(f"  factory_id = {factory_id[:8]}…")

    r = get(f"/factories/{factory_id}")
    if not check(r.status_code == 200, "GET /factories/{id} → 200"):
        errors += 1

    # Duplicate name → 409
    r = post("/factories", {"name": "Test Factory"})
    if not check(r.status_code == 409, "Duplicate factory name → 409"):
        errors += 1

    r = get("/factories")
    if not check(r.status_code == 200 and len(r.json()) >= 1, "GET /factories lists factories"):
        errors += 1

    # ── 3. Production Line ─────────────────────
    section("Production line")
    r = post(f"/factories/{factory_id}/lines", {"name": "Line A", "material_type": "textile"})
    if not check(r.status_code == 201, "POST /factories/{id}/lines → 201", r.text):
        errors += 1
        return
    line = r.json()
    line_id = line["id"]
    ok(f"  line_id = {line_id[:8]}…")

    r = get(f"/factories/{factory_id}/lines")
    if not check(r.status_code == 200 and len(r.json()) == 1, "GET lines returns 1 line"):
        errors += 1

    # ── 4. Camera CRUD ─────────────────────────
    section("Camera CRUD")
    r = post(f"/lines/{line_id}/cameras", {
        "name": "Cam-01",
        "location_label": "Entry point",
        "rtsp_url": "rtsp://192.168.1.100:554/stream1",
        "enabled": True,
        "sampling_interval_seconds": 5,
    })
    if not check(r.status_code == 201, "POST /lines/{id}/cameras → 201", r.text):
        errors += 1
        return
    camera = r.json()
    camera_id = camera["id"]
    ok(f"  camera_id = {camera_id[:8]}…")

    if not check(not camera.get("rtsp_url"), "rtsp_url excluded from response"):
        errors += 1
    if not check(camera.get("has_rtsp_url") is True, "has_rtsp_url == True"):
        errors += 1

    # Enable/disable
    r = post(f"/cameras/{camera_id}/disable", {})
    if not check(r.status_code == 200 and r.json()["enabled"] is False, "Disable camera"):
        errors += 1

    r = post(f"/cameras/{camera_id}/enable", {})
    if not check(r.status_code == 200 and r.json()["enabled"] is True, "Enable camera"):
        errors += 1

    # Update status
    r = patch(f"/cameras/{camera_id}", {"status": "online"})
    if not check(r.status_code == 200 and r.json()["status"] == "online", "PATCH camera status → online"):
        errors += 1

    # ── 5. Quality Thresholds ──────────────────
    section("Quality thresholds")
    r = post(f"/lines/{line_id}/thresholds", {
        "defect_type": "hole",
        "max_defects_per_hour": 5,
        "yolo_confidence_threshold": 0.6,
        "enabled": True,
    })
    if not check(r.status_code == 201, "POST /lines/{id}/thresholds → 201", r.text):
        errors += 1
    threshold = r.json()
    threshold_id = threshold["id"]

    r = get(f"/lines/{line_id}/thresholds")
    if not check(r.status_code == 200 and len(r.json()) == 1, "GET thresholds returns 1"):
        errors += 1

    r = patch(f"/thresholds/{threshold_id}", {"max_defects_per_hour": 3})
    if not check(r.status_code == 200 and r.json()["max_defects_per_hour"] == 3, "PATCH threshold"):
        errors += 1

    # ── 6. Inspection Result (YOLO stage) ──────
    section("Inspection results — YOLO stage")
    now = datetime.now(tz=timezone.utc).isoformat()
    r = post(f"/cameras/{camera_id}/inspections", {
        "captured_at": now,
        "frame_s3_key": "qc-frames/2026/05/17/cam01/frame_001.jpg",
        "yolo_confidence_max": 0.82,
        "defects": [
            {
                "defect_type": "hole",
                "yolo_confidence": 0.82,
                "bbox_x": 0.1, "bbox_y": 0.2,
                "bbox_w": 0.05, "bbox_h": 0.04,
            },
            {
                "defect_type": "stain",
                "yolo_confidence": 0.71,
                "bbox_x": 0.4, "bbox_y": 0.5,
                "bbox_w": 0.08, "bbox_h": 0.06,
            },
        ],
    })
    if not check(r.status_code == 201, "POST /cameras/{id}/inspections → 201", r.text):
        errors += 1
        return
    inspection = r.json()
    inspection_id = inspection["id"]
    ok(f"  inspection_id = {inspection_id[:8]}…")

    if not check(inspection["stage"] == "vlm_pending", "stage == vlm_pending"):
        errors += 1
    if not check(inspection["defect_count"] == 2, f"defect_count == 2 (got {inspection['defect_count']})"):
        errors += 1
    if not check(len(inspection["defects"]) == 2, "2 defects returned"):
        errors += 1

    defect_ids = [d["id"] for d in inspection["defects"]]

    # ── 7. VLM update ─────────────────────────
    section("Inspection results — VLM update")
    r = patch(f"/inspections/{inspection_id}", {
        "quality_score": 78.5,
        "passed": False,
        "defect_updates": {
            defect_ids[0]: {
                "vlm_confirmed": True,
                "vlm_severity": "critical",
                "vlm_description": "3cm horizontal tear at fabric edge",
            },
            defect_ids[1]: {
                "vlm_confirmed": False,
                "vlm_severity": None,
                "vlm_description": "False positive — shadow artifact",
            },
        },
    })
    if not check(r.status_code == 200, "PATCH /inspections/{id} VLM update → 200", r.text):
        errors += 1
    insp = r.json()
    if not check(insp["stage"] == "vlm_complete", "stage == vlm_complete"):
        errors += 1
    if not check(insp["quality_score"] == 78.5, f"quality_score == 78.5 (got {insp['quality_score']})"):
        errors += 1
    if not check(insp["defect_count"] == 1, f"defect_count == 1 after VLM dismisses 1 (got {insp['defect_count']})"):
        errors += 1

    # ── 8. Inspection list + defect summary ────
    section("Inspection list and defect summary")
    r = get(f"/cameras/{camera_id}/inspections", {"limit": 10})
    if not check(r.status_code == 200 and len(r.json()) >= 1, "GET /cameras/{id}/inspections"):
        errors += 1

    r = get(f"/inspections/{inspection_id}")
    if not check(r.status_code == 200, "GET /inspections/{id}"):
        errors += 1

    r = get(f"/cameras/{camera_id}/defects/summary", {"window": 1})
    if not check(r.status_code == 200, "GET /cameras/{id}/defects/summary"):
        errors += 1
    summary = r.json()
    if not check(summary["total_defects"] == 1, f"total confirmed defects == 1 (got {summary['total_defects']})"):
        errors += 1

    # ── 9. Alerts ──────────────────────────────
    section("Alerts")
    r = post("/alerts", {
        "camera_id": camera_id,
        "inspection_id": inspection_id,
        "alert_type": "defect_threshold",
        "severity": "critical",
        "message": "Camera Cam-01: 5 defects in the last hour (threshold: 3)",
    })
    if not check(r.status_code == 201, "POST /alerts → 201", r.text):
        errors += 1
    alert = r.json()
    alert_id = alert["id"]

    r = get("/alerts", {"acknowledged": "false"})
    if not check(r.status_code == 200 and len(r.json()) >= 1, "GET /alerts?acknowledged=false"):
        errors += 1

    r = post(f"/alerts/{alert_id}/acknowledge", {})
    if not check(r.status_code == 200 and r.json()["acknowledged"] is True, "POST /alerts/{id}/acknowledge"):
        errors += 1

    r = get("/alerts", {"acknowledged": "true"})
    if not check(r.status_code == 200 and any(a["id"] == alert_id for a in r.json()), "Acknowledged alert in list"):
        errors += 1

    # ── 10. Dashboard ──────────────────────────
    section("Dashboard")
    r = get("/dashboard/summary")
    if not check(r.status_code == 200, "GET /dashboard/summary → 200", r.text):
        errors += 1
    else:
        s = r.json()
        ok(f"  cameras_total={s['cameras_total']} online={s['cameras_online']} "
           f"defects_last_hour={s['defects_last_hour']} alerts={s['unacknowledged_alerts']}")

    r = get("/dashboard/cameras")
    if not check(r.status_code == 200 and len(r.json()) >= 1, "GET /dashboard/cameras"):
        errors += 1

    r = get(f"/dashboard/cameras/{camera_id}/stream-url")
    if not check(r.status_code == 200, "GET /dashboard/cameras/{id}/stream-url"):
        errors += 1
    else:
        ok(f"  stream_url = {r.json().get('stream_url')}")

    # ── 11. 404 handling ──────────────────────
    section("Error handling")
    r = get("/cameras/nonexistent-id")
    if not check(r.status_code == 404, "GET unknown camera → 404"):
        errors += 1

    r = get("/inspections/nonexistent-id")
    if not check(r.status_code == 404, "GET unknown inspection → 404"):
        errors += 1

    r = post(f"/alerts/nonexistent-id/acknowledge", {})
    if not check(r.status_code == 404, "Acknowledge unknown alert → 404"):
        errors += 1

    # ── 12. Cleanup ────────────────────────────
    section("Cleanup")
    r = delete(f"/thresholds/{threshold_id}")
    if not check(r.status_code == 204, "DELETE threshold → 204"):
        errors += 1

    r = delete(f"/cameras/{camera_id}")
    if not check(r.status_code == 204, "DELETE camera → 204 (cascades inspections + alerts)"):
        errors += 1

    # Confirm cascade
    r = get(f"/inspections/{inspection_id}")
    if not check(r.status_code == 404, "Deleted camera's inspection → 404 (cascade works)"):
        errors += 1


# ──────────────────────────────────────────────
# Entry
# ──────────────────────────────────────────────

if __name__ == "__main__":
    print("Manufacturing QC — API test suite")
    print("=" * 40)

    try:
        requests.get(f"{BASE}/health", timeout=3)
    except requests.exceptions.ConnectionError:
        print(f"\n{FAIL} Cannot connect to {BASE}. Is the API running?")
        print("  Run: docker compose up -d")
        sys.exit(1)

    run_tests()

    print("\n" + "=" * 40)
    if errors == 0:
        print(f"{PASS} All tests passed.")
        sys.exit(0)
    else:
        print(f"{FAIL} {errors} test(s) failed.")
        sys.exit(1)
