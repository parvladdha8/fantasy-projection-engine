"""Results every Wednesday (DECISIONS.md 2026-12-06): overdue alarm and download retries."""
import pandas as pd


def _sched():
    rows = [{"season": 2026, "week": 12, "game_type": "REG", "gameday": "2026-11-26"},
            {"season": 2026, "week": 12, "game_type": "REG", "gameday": "2026-11-30"},   # Monday night
            {"season": 2026, "week": 13, "game_type": "REG", "gameday": "2026-12-07"}]
    return pd.DataFrame(rows)


def test_week_is_overdue_only_after_wednesday_morning():
    from fantasy_projection_engine.grading import overdue_weeks
    s = _sched()
    assert overdue_weeks(s, [12, 13], [], 2026, "2026-12-02T11:59:00Z") == []        # Wed 3:59 am PT: still on time
    assert overdue_weeks(s, [12, 13], [], 2026, "2026-12-02T12:00:00Z") == [12]      # Wed 4 am PT: late → alarm
    assert overdue_weeks(s, [12, 13], [12], 2026, "2026-12-06T20:00:00Z") == []      # graded: no alarm; wk 13 in progress


def test_pull_retries_and_cleans_up_failed_attempt(tmp_path, monkeypatch):
    from fantasy_projection_engine import data
    monkeypatch.setattr(data, "LIVE_DIR", tmp_path)
    calls = []

    def flaky(season, out):
        calls.append(out)
        if len(calls) == 1:
            (out / "half.parquet").write_text("x")
            raise ValueError("parquet: File out of specification")
    monkeypatch.setattr(data, "_download", flaky)
    out = data.pull_live(2026, stamp="A", wait=0)
    assert len(calls) == 2 and out.exists() and not (tmp_path / "2026" / "A").exists()   # failed folder removed
