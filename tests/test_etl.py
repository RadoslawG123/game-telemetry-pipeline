"""Tests for the ETL (D42): result tables built from raw_events in the test database.

Events are stored with the same validation and INSERT as in the API (events.py,
storage.py), so the ETL reads rows shaped exactly like real ones.
Synthetic data only (D7).
"""

from datetime import UTC, datetime
from typing import Any
from uuid import UUID, uuid4

import pytest
from pydantic import TypeAdapter
from sqlalchemy import Engine, text

from telemetry_pipeline.etl import runner
from telemetry_pipeline.etl.runner import run_etl
from telemetry_pipeline.events import Event
from telemetry_pipeline.storage import insert_event

# Validates input the same way the API does: the model is chosen by event_type.
event_adapter = TypeAdapter(Event)


def store_events(engine: Engine, *events: dict[str, Any]) -> None:
    """Validate events like the API does and insert them into raw_events."""
    with engine.begin() as connection:
        for event in events:
            insert_event(connection, event_adapter.validate_python(event))


def result_rows(engine: Engine, table: str) -> list[dict[str, Any]]:
    """All rows of one result table, each as a dictionary: column name -> value."""
    with engine.connect() as connection:
        result = connection.execute(text(f"SELECT * FROM analytics.{table}"))
        return [dict(row) for row in result.mappings()]


def test_deaths_get_payload_fields_as_columns(
    db_engine: Engine, envelope: dict[str, Any], player_died_payload: dict[str, Any]
) -> None:
    # Another event of the same session, which must not become a death.
    heartbeat = envelope | {
        "event_id": "2c5f39cb-3ab2-4e4c-b4a6-f02ac6b8744c",
        "seq": 2,
        "event_type": "heartbeat",
        "segment": 3,
        "x": 1800.0,
        "y": -700.0,
    }
    store_events(db_engine, player_died_payload, heartbeat)

    counts = run_etl(db_engine)

    assert counts["deaths"] == 1
    assert result_rows(db_engine, "deaths") == [
        {
            "event_id": UUID("1b4e28ba-2fa1-4d3b-a3f5-ef19b5a7633b"),
            "player_id": UUID("6f1c2a9e-8d4b-4c1e-9b7a-2e5d3f4a1c00"),
            "session_id": UUID("c0a8012e-7f3b-4e2a-8c1d-9a0b1c2d3e4f"),
            "seq": 1,
            "occurred_at": datetime(2026, 11, 24, 17, 40, tzinfo=UTC),
            "segment": 3,
            "x": 1750.0,
            "y": -700.0,
            "cause": "moving_block",
            "obstacle": "MB_Spikes2",
        }
    ]


def test_events_in_the_old_format_are_skipped(db_engine: Engine) -> None:
    # Events stored before D32 (schema_version 1, local databases only) have no
    # segment, cause or obstacle. Today's validation rejects them, so the row is
    # inserted with SQL directly.
    with db_engine.begin() as connection:
        connection.execute(
            text(
                """
                INSERT INTO raw_events (
                    event_id, event_type, schema_version, player_id, session_id,
                    seq, occurred_at, game_version, payload
                )
                VALUES (
                    gen_random_uuid(), 'player_died', 1, gen_random_uuid(), gen_random_uuid(),
                    0, now(), '0.1.0', '{"x": 1.0, "y": 2.0}'
                )
                """
            )
        )

    assert run_etl(db_engine)["deaths"] == 0


def test_each_run_rebuilds_the_results(
    db_engine: Engine, player_died_payload: dict[str, Any]
) -> None:
    store_events(db_engine, player_died_payload)
    assert run_etl(db_engine)["deaths"] == 1

    # A second run on the same data gives the same result, not a second copy.
    assert run_etl(db_engine)["deaths"] == 1

    # Events deleted from raw_events (e.g. on a player's request, D38)
    # disappear from the results at the next run.
    with db_engine.begin() as connection:
        connection.execute(text("DELETE FROM raw_events"))
    assert run_etl(db_engine)["deaths"] == 0


def test_failed_run_keeps_the_previous_results(
    db_engine: Engine, player_died_payload: dict[str, Any], monkeypatch: pytest.MonkeyPatch
) -> None:
    store_events(db_engine, player_died_payload)
    run_etl(db_engine)

    # The data changes, and the next run fails after deaths.sql has already
    # rebuilt its table inside the transaction (the last step does not exist).
    with db_engine.begin() as connection:
        connection.execute(text("DELETE FROM raw_events"))
    monkeypatch.setattr(runner, "STEPS", (*runner.STEPS, "missing.sql"))
    with pytest.raises(FileNotFoundError):
        run_etl(db_engine)

    # The whole run was rolled back: the results of the previous run are intact.
    assert len(result_rows(db_engine, "deaths")) == 1


def event(
    envelope: dict[str, Any], seq: int, event_type: str, at: str, **fields: Any
) -> dict[str, Any]:
    """One event built from the envelope fixture: its number, type, time (hh:mm:ss) and own fields.

    Every event gets a new random event_id. Fields given by name (e.g. session_id)
    replace the ones from the envelope.
    """
    return envelope | {
        "event_id": str(uuid4()),
        "seq": seq,
        "event_type": event_type,
        "occurred_at": f"2026-11-24T{at}Z",
    } | fields


def sessions_by_id(engine: Engine) -> dict[str, dict[str, Any]]:
    """Rows of analytics.sessions, keyed by session_id written as text."""
    return {str(row["session_id"]): row for row in result_rows(engine, "sessions")}


def test_session_summary_counts_only_playing_time(
    db_engine: Engine, envelope: dict[str, Any]
) -> None:
    # 20 s in the menu, two pieces of playing (25 s and 13 s) with a 2-minute pause
    # between them, then a pause and Main Menu.
    store_events(
        db_engine,
        event(envelope, 1, "session_started", "12:00:00"),
        event(envelope, 2, "level_started", "12:00:20", mode="new_game", segment=1),
        event(envelope, 3, "heartbeat", "12:00:35", segment=1, x=100.0, y=50.0),
        event(envelope, 4, "player_died", "12:00:41", segment=1, x=120.0, y=60.0,
              cause="tile_spikes", obstacle="TileMap"),
        event(envelope, 5, "game_paused", "12:00:45", reason="esc"),
        event(envelope, 6, "game_resumed", "12:02:45"),
        event(envelope, 7, "heartbeat", "12:02:50", segment=1, x=130.0, y=40.0),
        event(envelope, 8, "game_paused", "12:02:58", reason="window_close"),
        event(envelope, 9, "level_exited", "12:03:10", segment=1, x=135.0, y=40.0),
    )

    run_etl(db_engine)

    assert result_rows(db_engine, "sessions") == [
        {
            "session_id": UUID("c0a8012e-7f3b-4e2a-8c1d-9a0b1c2d3e4f"),
            "player_id": UUID("6f1c2a9e-8d4b-4c1e-9b7a-2e5d3f4a1c00"),
            "started_at": datetime(2026, 11, 24, 12, 0, 0, tzinfo=UTC),
            "ended_at": datetime(2026, 11, 24, 12, 3, 10, tzinfo=UTC),
            "duration_seconds": 190.0,
            "play_seconds": 38.0,  # 15 + 6 + 4 (to the first pause) + 5 + 8 (to the second)
            "events": 9,
            "missing_events": 0,
            "deaths": 1,
            "end_type": "exited",
            "end_segment": 1,
            "end_x": 135.0,
            "end_y": 40.0,
        }
    ]


def test_end_type_and_segment_come_from_the_last_events(
    db_engine: Engine, envelope: dict[str, Any]
) -> None:
    completed = "00000000-0000-4000-8000-000000000001"
    paused = "00000000-0000-4000-8000-000000000002"
    interrupted = "00000000-0000-4000-8000-000000000003"
    no_level = "00000000-0000-4000-8000-000000000004"
    store_events(
        db_engine,
        # Finished the level. coin_secured has checkpoint 8 (the end of the level),
        # which must not be taken as a segment.
        event(envelope, 1, "session_started", "12:00:00", session_id=completed),
        event(envelope, 2, "level_started", "12:00:05", session_id=completed,
              mode="continue", segment=7),
        event(envelope, 3, "coin_secured", "12:01:00", session_id=completed,
              coins=[7], checkpoint=8),
        event(envelope, 4, "level_completed", "12:01:00", session_id=completed,
              game_time=600, deaths=10, coins=3),
        # Paused, and nothing came after the pause.
        event(envelope, 1, "session_started", "13:00:00", session_id=paused),
        event(envelope, 2, "level_started", "13:00:05", session_id=paused,
              mode="continue", segment=2),
        event(envelope, 3, "game_paused", "13:00:30", session_id=paused, reason="esc"),
        # Stopped while playing, right after reaching checkpoint 4.
        event(envelope, 1, "session_started", "14:00:00", session_id=interrupted),
        event(envelope, 2, "level_started", "14:00:05", session_id=interrupted,
              mode="continue", segment=3),
        event(envelope, 3, "checkpoint_reached", "14:00:40", session_id=interrupted,
              checkpoint=4),
        # Launched the game and closed it in the menu.
        event(envelope, 1, "session_started", "15:00:00", session_id=no_level),
    )

    run_etl(db_engine)

    sessions = sessions_by_id(db_engine)
    assert {
        session_id: (row["end_type"], row["end_segment"]) for session_id, row in sessions.items()
    } == {
        completed: ("completed", 7),
        paused: ("paused", 2),
        interrupted: ("interrupted", 4),
        no_level: ("no_level", None),
    }


def test_missing_events_are_counted(db_engine: Engine, envelope: dict[str, Any]) -> None:
    # Event number 3 never reached the database.
    store_events(
        db_engine,
        event(envelope, 1, "session_started", "12:00:00"),
        event(envelope, 2, "level_started", "12:00:05", mode="new_game", segment=1),
        event(envelope, 4, "heartbeat", "12:00:35", segment=1, x=100.0, y=50.0),
        event(envelope, 5, "heartbeat", "12:00:50", segment=1, x=110.0, y=50.0),
    )

    run_etl(db_engine)

    [session] = result_rows(db_engine, "sessions")
    assert session["events"] == 4
    assert session["missing_events"] == 1

def segment_rows(engine: Engine) -> dict[tuple[str, int], dict[str, Any]]:
    """Rows of analytics.player_segments, keyed by (player_id written as text, segment)."""
    return {
        (str(row["player_id"]), row["segment"]): row
        for row in result_rows(engine, "player_segments")
    }


def test_player_segments_count_deaths_and_time_per_segment(
    db_engine: Engine, envelope: dict[str, Any]
) -> None:
    died = {"x": 100.0, "y": 50.0, "cause": "tile_spikes", "obstacle": "TileMap"}
    position = {"x": 100.0, "y": 50.0}
    store_events(
        db_engine,
        event(envelope, 1, "session_started", "12:00:00"),
        # Segment 0 at the start of the level counts as segment 1.
        event(envelope, 2, "level_started", "12:00:10", mode="new_game", segment=0),
        event(envelope, 3, "checkpoint_reached", "12:00:10", checkpoint=1),
        event(envelope, 4, "player_died", "12:00:30", segment=1, **died),
        event(envelope, 5, "heartbeat", "12:00:40", segment=1, **position),
        # From here on the player is in segment 2.
        event(envelope, 6, "checkpoint_reached", "12:00:50", checkpoint=2),
        event(envelope, 7, "player_died", "12:01:00", segment=2, **died),
        event(envelope, 8, "game_paused", "12:01:05", reason="esc"),
        # game_resumed has no segment: it gets segment 2 from the events before it.
        event(envelope, 9, "game_resumed", "12:03:05"),
        event(envelope, 10, "heartbeat", "12:03:15", segment=2, **position),
        event(envelope, 11, "game_paused", "12:03:20", reason="esc"),
        event(envelope, 12, "level_exited", "12:03:30", segment=2, **position),
    )

    run_etl(db_engine)

    player = envelope["player_id"]
    rows = segment_rows(db_engine)
    # Segment 1: 0 s (level_started -> checkpoint 1) + 20 s + 10 s + 10 s.
    # Segment 2: 10 s (checkpoint 2 -> death) + 5 s + 10 s (after Resume) + 5 s;
    # the two pauses do not count.
    assert {
        segment: (row["reached"], row["deaths"], row["play_seconds"])
        for (_, segment), row in rows.items()
    } == {
        1: (True, 1, 40.0),
        2: (True, 1, 30.0),
        3: (False, 0, 0.0),
        4: (False, 0, 0.0),
        5: (False, 0, 0.0),
        6: (False, 0, 0.0),
        7: (False, 0, 0.0),
    }
    assert {key[0] for key in rows} == {player}


def test_player_segments_count_each_coin_in_its_own_segment(
    db_engine: Engine, envelope: dict[str, Any]
) -> None:
    died = {"x": 100.0, "y": 50.0, "cause": "tile_spikes", "obstacle": "TileMap"}
    store_events(
        db_engine,
        event(envelope, 1, "level_started", "12:00:00", mode="new_game", segment=1),
        # Coin 1: picked and secured at checkpoint 2.
        event(envelope, 2, "coin_picked", "12:00:10", coin=1, segment=1),
        event(envelope, 3, "checkpoint_reached", "12:00:20", checkpoint=2),
        event(envelope, 4, "coin_secured", "12:00:20", coins=[1], checkpoint=2),
        # Coin 2 is skipped in segment 2; the player goes back for it from segment 3,
        # dies carrying coins 3 and 2, and never picks coin 2 again.
        event(envelope, 5, "checkpoint_reached", "12:00:40", checkpoint=3),
        event(envelope, 6, "coin_picked", "12:00:50", coin=3, segment=3),
        event(envelope, 7, "coin_picked", "12:01:00", coin=2, segment=3),
        event(envelope, 8, "player_died", "12:01:10", segment=3, **died),
        event(envelope, 9, "coin_lost", "12:01:10", coins=[3, 2]),
        # Coin 3: picked again and secured at checkpoint 4.
        event(envelope, 10, "coin_picked", "12:01:20", coin=3, segment=3),
        event(envelope, 11, "checkpoint_reached", "12:01:40", checkpoint=4),
        event(envelope, 12, "coin_secured", "12:01:40", coins=[3], checkpoint=4),
    )

    run_etl(db_engine)

    rows = segment_rows(db_engine)
    # Coin 2 belongs to segment 2 although it was picked while in segment 3.
    assert {
        segment: (row["coin_picked"], row["coin_losses"], row["coin_secured"])
        for (_, segment), row in rows.items()
    } == {
        1: (True, 0, True),
        2: (True, 1, False),
        3: (True, 1, True),
        4: (False, 0, False),
        5: (False, 0, False),
        6: (False, 0, False),
        7: (False, 0, False),
    }


def test_player_segments_count_play_until_the_first_completion(
    db_engine: Engine, envelope: dict[str, Any]
) -> None:
    # Player X finishes the level and later plays it again: the replay is left out.
    # Player Y presses Start again instead of Continue and never finishes: all counts.
    # Player Z only launches the game: no rows. Minimal events, only what is checked.
    x, y, z = (
        "00000000-0000-4000-8000-0000000000aa",
        "00000000-0000-4000-8000-0000000000bb",
        "00000000-0000-4000-8000-0000000000cc",
    )
    died = {"x": 100.0, "y": 50.0, "cause": "tile_spikes", "obstacle": "TileMap"}
    x1 = {"player_id": x, "session_id": "00000000-0000-4000-8000-0000000000a1"}
    x2 = {"player_id": x, "session_id": "00000000-0000-4000-8000-0000000000a2"}
    y1 = {"player_id": y, "session_id": "00000000-0000-4000-8000-0000000000b1"}
    y2 = {"player_id": y, "session_id": "00000000-0000-4000-8000-0000000000b2"}
    z1 = {"player_id": z, "session_id": "00000000-0000-4000-8000-0000000000c1"}
    store_events(
        db_engine,
        event(envelope, 1, "level_started", "10:00:00", **x1, mode="new_game", segment=0),
        event(envelope, 2, "player_died", "10:00:30", **x1, segment=2, **died),
        event(envelope, 3, "player_died", "10:05:00", **x1, segment=7, **died),
        event(envelope, 4, "level_completed", "10:06:00", **x1, game_time=360, deaths=2, coins=0),
        # X plays again an hour later.
        event(envelope, 1, "level_started", "11:00:00", **x2, mode="new_game", segment=0),
        event(envelope, 2, "player_died", "11:00:20", **x2, segment=2, **died),
        event(envelope, 3, "player_died", "11:00:40", **x2, segment=2, **died),
        # Y leaves in segment 3, then starts a new game and gets to segment 5.
        event(envelope, 1, "level_started", "10:00:00", **y1, mode="new_game", segment=0),
        event(envelope, 2, "player_died", "10:01:00", **y1, segment=3, **died),
        event(envelope, 3, "level_exited", "10:02:00", **y1, segment=3, x=100.0, y=50.0),
        event(envelope, 1, "level_started", "11:00:00", **y2, mode="new_game", segment=0),
        event(envelope, 2, "player_died", "11:01:00", **y2, segment=3, **died),
        event(envelope, 3, "player_died", "11:03:00", **y2, segment=5, **died),
        # Z only launches the game.
        event(envelope, 1, "session_started", "10:00:00", **z1),
    )

    run_etl(db_engine)

    rows = segment_rows(db_engine)
    assert {player for player, _ in rows} == {x, y}
    assert {
        key: (rows[key]["reached"], rows[key]["deaths"])
        for key in [(x, 1), (x, 2), (x, 7), (y, 3), (y, 5)]
    } == {
        (x, 1): (True, 0),  # reached through segment 0 of level_started
        (x, 2): (True, 1),  # the 2 deaths from the replay are left out
        (x, 7): (True, 1),
        (y, 3): (True, 2),  # deaths from both games count
        (y, 5): (True, 1),  # Y's progress after the new Start counts
    }

def players_by_id(engine: Engine) -> dict[str, dict[str, Any]]:
    """Rows of analytics.players, keyed by player_id written as text."""
    return {str(row["player_id"]): row for row in result_rows(engine, "players")}


def test_player_summary_counts_play_until_the_first_completion(
    db_engine: Engine, envelope: dict[str, Any]
) -> None:
    died = {"x": 100.0, "y": 50.0, "cause": "tile_spikes", "obstacle": "TileMap"}
    s1 = {"session_id": "00000000-0000-4000-8000-000000000001"}
    s2 = {"session_id": "00000000-0000-4000-8000-000000000002"}
    s3 = {"session_id": "00000000-0000-4000-8000-000000000003"}
    s4 = {"session_id": "00000000-0000-4000-8000-000000000004"}
    store_events(
        db_engine,
        # Session 1: a new game; picks coin 1, dies, loses it and leaves (30 s of playing).
        event(envelope, 1, "session_started", "12:00:00", **s1),
        event(envelope, 2, "level_started", "12:00:10", **s1, mode="new_game", segment=0),
        event(envelope, 3, "checkpoint_reached", "12:00:10", **s1, checkpoint=1),
        event(envelope, 4, "coin_picked", "12:00:20", **s1, coin=1, segment=1),
        event(envelope, 5, "player_died", "12:00:30", **s1, segment=1, **died),
        event(envelope, 6, "coin_lost", "12:00:30", **s1, coins=[1]),
        event(envelope, 7, "game_paused", "12:00:40", **s1, reason="esc"),
        event(envelope, 8, "level_exited", "12:00:50", **s1, segment=1, x=100.0, y=50.0),
        # Session 2: Continue; secures coin 1 and finishes the level (80 s of playing).
        event(envelope, 1, "session_started", "13:00:00", **s2),
        event(envelope, 2, "level_started", "13:00:05", **s2, mode="continue", segment=1),
        event(envelope, 3, "coin_picked", "13:00:15", **s2, coin=1, segment=1),
        event(envelope, 4, "checkpoint_reached", "13:00:25", **s2, checkpoint=2),
        event(envelope, 5, "coin_secured", "13:00:25", **s2, coins=[1], checkpoint=2),
        event(envelope, 6, "player_died", "13:00:35", **s2, segment=2, **died),
        event(envelope, 7, "checkpoint_reached", "13:01:05", **s2, checkpoint=7),
        event(envelope, 8, "level_completed", "13:01:25", **s2,
              game_time=110, deaths=2, coins=1),
        # Session 3: a replay after the completion; left out of the sums.
        event(envelope, 1, "level_started", "14:00:00", **s3, mode="new_game", segment=0),
        event(envelope, 2, "player_died", "14:00:10", **s3, segment=1, **died),
        event(envelope, 3, "coin_picked", "14:00:20", **s3, coin=2, segment=1),
        event(envelope, 4, "level_exited", "14:00:30", **s3, segment=1, x=100.0, y=50.0),
        # Session 4: the game launched and closed in the menu.
        event(envelope, 1, "session_started", "15:00:00", **s4),
    )

    run_etl(db_engine)

    assert result_rows(db_engine, "players") == [
        {
            "player_id": UUID("6f1c2a9e-8d4b-4c1e-9b7a-2e5d3f4a1c00"),
            "sessions": 4,            # all sessions
            "play_sessions": 3,       # sessions 1-3; session 4 has no playing
            "playthroughs": 2,        # Start in sessions 1 and 3 (session 2 is Continue)
            "max_segment": 7,
            "completed": True,
            "first_completed_at": datetime(2026, 11, 24, 13, 1, 25, tzinfo=UTC),
            "deaths": 2,              # sessions 1 and 2; the replay death is left out
            "play_seconds": 110.0,    # 30 s + 80 s; the replay is left out
            "coins_picked": 1,        # coin 1; coin 2 from the replay is left out
            "coins_secured": 1,
            "returns_after_quit": 1,  # left in session 1, came back in session 2
            "game_time": 110,
            "game_deaths": 2,
            "game_coins": 1,
        }
    ]


def test_returns_after_quit_count_every_return(
    db_engine: Engine, envelope: dict[str, Any]
) -> None:
    def game(player: str, number: int, hour: str, end: str) -> list[dict[str, Any]]:
        """One session with 15 s of playing, ending with Main Menu or the finish."""
        # Session IDs differ per player: the player ID with its last digit replaced
        # by the session number (e.g. ...a0 -> ...a1, ...a2).
        ids = {"player_id": player, "session_id": f"{player[:-1]}{number}"}
        ending = (
            event(envelope, 3, "level_exited", f"{hour}:00:20", **ids, segment=1, x=1.0, y=1.0)
            if end == "exited"
            else event(envelope, 3, "level_completed", f"{hour}:00:20", **ids,
                       game_time=15, deaths=0, coins=0)
        )
        return [
            event(envelope, 1, "level_started", f"{hour}:00:00", **ids,
                  mode="new_game", segment=1),
            event(envelope, 2, "heartbeat", f"{hour}:00:15", **ids, segment=1, x=1.0, y=1.0),
            ending,
        ]

    a, b, c, d = (f"00000000-0000-4000-8000-0000000000{n}0" for n in "abcd")
    store_events(
        db_engine,
        *game(a, 1, "10", "exited"), *game(a, 2, "11", "exited"), *game(a, 3, "12", "completed"),
        *game(b, 1, "10", "exited"), *game(b, 2, "11", "exited"),
        *game(c, 1, "10", "exited"),
        *game(d, 1, "10", "completed"), *game(d, 2, "11", "exited"), *game(d, 3, "12", "exited"),
    )

    run_etl(db_engine)

    players = players_by_id(db_engine)
    assert {player: row["returns_after_quit"] for player, row in players.items()} == {
        a: 2,  # came back after sessions 1 and 2
        b: 1,  # came back after session 1; nothing after session 2
        c: 0,  # never came back
        d: 0,  # finished first: later sessions are not returns after quitting
    }


def test_player_who_never_entered_the_level(
    db_engine: Engine, envelope: dict[str, Any]
) -> None:
    store_events(db_engine, event(envelope, 1, "session_started", "12:00:00"))

    run_etl(db_engine)

    [player] = result_rows(db_engine, "players")
    assert player == {
        "player_id": UUID("6f1c2a9e-8d4b-4c1e-9b7a-2e5d3f4a1c00"),
        "sessions": 1,
        "play_sessions": 0,
        "playthroughs": 0,
        "max_segment": None,
        "completed": False,
        "first_completed_at": None,
        "deaths": 0,
        "play_seconds": 0.0,
        "coins_picked": 0,
        "coins_secured": 0,
        "returns_after_quit": 0,
        "game_time": None,
        "game_deaths": None,
        "game_coins": None,
    }