from __future__ import annotations

import json


def test_health(client):
    r = client.get("/api/health")
    assert r.status_code == 200
    assert json.loads(r.data)["ok"] is True


def test_admin_login_and_me(client, api):
    r = api.post_json("/api/admin/auth/login", {"username": "admin", "password": "admin123"})
    assert r.status_code == 200
    body = json.loads(r.data)
    assert body["ok"] is True
    token = body["data"]["token"]

    r2 = api.get("/api/admin/me", auth=token)
    assert r2.status_code == 200
    me = json.loads(r2.data)
    assert me["data"]["admin"]["username"] == "admin"


def test_student_register_login_dashboard(client, api):
    reg = api.post_json(
        "/api/auth/register/student",
        {
            "username": "stu1",
            "email": "stu1@test.local",
            "password": "pw12345",
            "full_name": "Stu One",
            "roll_number": "R99",
            "cgpa": 8.0,
            "branch": "CSE",
            "graduation_year": 2027,
        },
    )
    assert reg.status_code == 201

    login = api.post_json("/api/auth/login", {"username": "stu1", "password": "pw12345"})
    assert login.status_code == 200
    token = json.loads(login.data)["data"]["token"]

    stats = api.get("/api/student/stats", auth=token)
    assert stats.status_code == 200
    s = json.loads(stats.data)["data"]
    assert s["full_name"] == "Stu One"
    assert s["applications_total"] == 0
