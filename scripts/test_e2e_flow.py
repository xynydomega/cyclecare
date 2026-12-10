import random
import string
import sys
from pathlib import Path

import httpx

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "app"))

from gui.api_client import api


def main():
    suffix = "".join(random.choices(string.digits, k=6))
    username = f"flow{suffix}"
    email = f"flow{suffix}@example.com"

    r = httpx.post(
        "http://127.0.0.1:8000/auth/register",
        json={
            "username": username,
            "email": email,
            "password": "password123",
        },
        timeout=30,
    )
    r.raise_for_status()
    data = r.json()
    api.set_token(data["access_token"])
    print("1. registered", data["user_id"])

    profile = api.get("/profile")
    assert profile["onboarding_completed"] is False
    assert profile["activation"]["state"] == "inactive"
    print("2. fresh profile inactive")

    api.patch("/profile", {"usual_cycle_length": 30})
    profile = api.get("/profile")
    assert profile["activation"]["state"] == "limited"
    print("3. cycle length only -> limited")

    api.patch(
        "/profile",
        {
            "date_of_birth": "2000-01-15",
            "menstrual_status": "having_periods",
            "menarche_age": 11,
            "usual_bleeding_duration": 5,
            "last_period_start": "2026-12-03",
            "last_period_end": "2026-12-07",
            "last_period_remembered": True,
            "pregnant_or_postpartum": "not_pregnant",
            "main_goal": "manage_symptoms",
            "onboarding_completed": True,
        },
    )
    profile = api.get("/profile")
    assert profile["activation"]["state"] == "active"
    assert profile["age"] == 26
    print("4. full profile -> active, age", profile["age"])

    tracker = api.get("/tracker/status")
    assert tracker["state"] == "active"
    assert tracker["cycle_day"] >= 1
    assert tracker["phase"] is not None
    print(
        "5. tracker active day",
        tracker["cycle_day"],
        tracker["phase"]["phase_name"],
    )

    med = api.post(
        "/profile/medications",
        {
            "name": "Vitamin D",
            "start_date": "2026-01-01",
            "end_date": "2026-02-01",
            "status": "using",
        },
    )
    assert med["needs_verification"] is True
    med = api.patch(
        f"/profile/medications/{med['id']}",
        {
            "status": "discontinued",
            "verification": "verified",
            "dosage_status": "completed",
        },
    )
    assert med["verification"] == "verified"
    print("6. medication lifecycle OK")

    api.post(
        "/profile/contraceptives",
        {"method": "Condoms", "start_date": "2026-05-01"},
    )
    profile = api.get("/profile")
    assert profile["contraceptive_status"] == "on"
    print("7. contraceptives OK")

    api.post(
        "/tracker/log-period",
        {"period_start": "2026-12-10", "period_end": "2026-12-14"},
    )
    tracker = api.get("/tracker/status")
    assert tracker["last_period_start"] == "2026-12-10"
    assert tracker["cycle_day"] == 1
    print("8. period log resets cycle day to 1")

    print("ALL FLOW CHECKS PASSED")


if __name__ == "__main__":
    main()
