from app import app, boats_after


def test_only_boats_that_have_not_left():
    assert [b["time"] for b in boats_after("12:00")] == ["12:00", "17:40"]


def test_no_boat_late_at_night():
    assert boats_after("23:00") == []


def test_board_answers():
    answer = app.test_client().get("/?now=10:00")
    assert answer.status_code == 200
    assert len(answer.json["boats"]) == 2


def test_health_needs_no_database():
    assert app.test_client().get("/health").status_code == 200


def test_not_ready_without_a_database(monkeypatch):
    monkeypatch.delenv("DATABASE_URL", raising=False)
    assert app.test_client().get("/ready").status_code == 503
