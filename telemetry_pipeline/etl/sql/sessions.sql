-- analytics.sessions: one row = one session, i.e. one launch of the game (D42).
-- A session is the set of events with the same session_id, set by the game.

DROP TABLE IF EXISTS analytics.sessions;

CREATE TABLE analytics.sessions (
    session_id       uuid             PRIMARY KEY,
    player_id        uuid             NOT NULL,
    -- Times from the player's clock (occurred_at). received_at is not used:
    -- it moves when the game sends events again after a failure (D34).
    started_at       timestamptz      NOT NULL,
    ended_at         timestamptz      NOT NULL,
    duration_seconds double precision NOT NULL,
    -- Time spent playing the level: without the menu, pauses and the end screen.
    play_seconds     double precision NOT NULL,
    events           integer          NOT NULL,
    -- Numbers missing in seq: events lost on the way or rejected by the API (D32).
    missing_events   integer          NOT NULL,
    deaths           integer          NOT NULL,
    -- completed, exited, paused, interrupted or no_level (see the CASE below).
    end_type         text             NOT NULL,
    -- Segment and position at the end; empty when no event in the session has them.
    end_segment      integer,
    end_x            double precision,
    end_y            double precision
);

INSERT INTO analytics.sessions (
    session_id, player_id, started_at, ended_at, duration_seconds, play_seconds,
    events, missing_events, deaths, end_type, end_segment, end_x, end_y
)
-- WITH names partial results (common table expressions), so the query can be
-- read step by step, like temporary tables that exist only during this INSERT.
WITH events AS (
    -- Events of the final format (D32), each with the time until the next event
    -- of the same session. LEAD takes a value from the next row; the window
    -- (PARTITION BY ... ORDER BY ...) keeps rows of each session apart, ordered by seq.
    -- The last event of a session has no next one, so its gap is NULL.
    SELECT session_id,
           player_id,
           seq,
           event_type,
           occurred_at,
           payload,
           LEAD(occurred_at) OVER (PARTITION BY session_id ORDER BY seq) - occurred_at AS gap
    FROM raw_events
    WHERE schema_version = 2
),
totals AS (
    -- Values that need all events of a session.
    SELECT session_id,
           min(occurred_at) AS started_at,
           max(occurred_at) AS ended_at,
           count(*) AS events,
           max(seq) - count(DISTINCT seq) AS missing_events,
           count(*) FILTER (WHERE event_type = 'player_died') AS deaths,
           -- A gap is playing time unless the player is in the menu, in pause or on
           -- the end screen after the event that starts it. EXTRACT(EPOCH ...) turns
           -- an interval into seconds; SUM skips the NULL gap of the last event, and
           -- COALESCE gives 0 for a session without any playing.
           COALESCE(
               SUM(EXTRACT(EPOCH FROM gap)) FILTER (
                   WHERE event_type NOT IN
                       ('session_started', 'game_paused', 'level_exited', 'level_completed')
               ),
               0
           ) AS play_seconds
    FROM events
    GROUP BY session_id
),
last_event AS (
    -- The last event of each session (DISTINCT ON keeps the first row of each
    -- session in the given order, here the highest seq). The game sends no event
    -- when it is closed (D32), so the last event tells how the session ended.
    -- All events of a session come from one player; the player is taken from this event.
    SELECT DISTINCT ON (session_id)
           session_id,
           player_id,
           event_type
    FROM events
    ORDER BY session_id, seq DESC
),
last_segment AS (
    -- The last event that tells the segment: a segment field, or the number of a
    -- checkpoint just reached. coin_secured is left out: its checkpoint field
    -- can be 8, the end of the level, which is not a segment.
    SELECT DISTINCT ON (session_id)
           session_id,
           COALESCE((payload->>'segment')::integer, (payload->>'checkpoint')::integer) AS segment
    FROM events
    WHERE payload->>'segment' IS NOT NULL
       OR event_type = 'checkpoint_reached'
    ORDER BY session_id, seq DESC
),
last_position AS (
    -- The last event with a position: level_exited, heartbeat or player_died.
    SELECT DISTINCT ON (session_id)
           session_id,
           (payload->>'x')::double precision AS x,
           (payload->>'y')::double precision AS y
    FROM events
    WHERE payload->>'x' IS NOT NULL
    ORDER BY session_id, seq DESC
)
SELECT totals.session_id,
       last_event.player_id,
       totals.started_at,
       totals.ended_at,
       EXTRACT(EPOCH FROM totals.ended_at - totals.started_at),
       totals.play_seconds,
       totals.events,
       totals.missing_events,
       totals.deaths,
       CASE last_event.event_type
           WHEN 'level_completed' THEN 'completed'   -- finished the level, then stopped playing
           WHEN 'level_exited'    THEN 'exited'      -- left the level for the menu
           WHEN 'game_paused'     THEN 'paused'      -- nothing after a pause
           WHEN 'session_started' THEN 'no_level'    -- never entered the level
           ELSE 'interrupted'                        -- stopped while playing, without a pause
       END,
       last_segment.segment,
       last_position.x,
       last_position.y
FROM totals
JOIN last_event USING (session_id)
-- LEFT JOIN: sessions without a segment or a position (e.g. no_level) stay,
-- with empty values in those columns.
LEFT JOIN last_segment USING (session_id)
LEFT JOIN last_position USING (session_id);