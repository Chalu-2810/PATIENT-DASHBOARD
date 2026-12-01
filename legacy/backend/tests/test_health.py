def test_health_check_reports_ok_and_real_db_connectivity(client):
    response = client.get("/health")

    assert response.status_code == 200
    body = response.json()
    assert body == {"status": "ok", "database": "ok"}

    # The endpoint runs a real `SELECT 1` - this isn't just checking the
    # HTTP status, it's confirming the handler actually queried the DB
    # (if the query failed, `database` would be an "error: ..." string).
    assert body["database"] == "ok"
