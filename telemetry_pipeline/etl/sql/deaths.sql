-- analytics.deaths: one row = one player death (D42).
-- Built from the player_died events of raw_events, with the fields of the
-- payload (D27) moved into ordinary columns with their own types.

DROP TABLE IF EXISTS analytics.deaths;

CREATE TABLE analytics.deaths (
    -- The same event_id as in raw_events, so every death can be traced back to its event.
    event_id    uuid             PRIMARY KEY,
    player_id   uuid             NOT NULL,
    session_id  uuid             NOT NULL,
    seq         integer          NOT NULL,
    occurred_at timestamptz      NOT NULL,
    segment     integer          NOT NULL,
    x           double precision NOT NULL,
    y           double precision NOT NULL,
    cause       text             NOT NULL,
    obstacle    text             NOT NULL
);

INSERT INTO analytics.deaths (
    event_id, player_id, session_id, seq, occurred_at,
    segment, x, y, cause, obstacle
)
SELECT event_id,
       player_id,
       session_id,
       seq,
       occurred_at,
       -- ->> returns a field of the payload as text, so numbers are cast to their types.
       (payload->>'segment')::integer,
       (payload->>'x')::double precision,
       (payload->>'y')::double precision,
       payload->>'cause',
       payload->>'obstacle'
FROM raw_events
WHERE event_type = 'player_died'
  -- Only the final event format (D32). Older development events (version 1,
  -- found only in local databases) have no segment, cause or obstacle.
  AND schema_version = 2;