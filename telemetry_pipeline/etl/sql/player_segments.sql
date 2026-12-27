-- analytics.player_segments: one row = one player in one segment of the level (D42, D43).
-- Every player who entered the level gets 7 rows (segments 1-7), also for the
-- segments he never reached. Only play up to the player's first completion of
-- the level is counted; replays after it are left out (D43).

DROP TABLE IF EXISTS analytics.player_segments;

CREATE TABLE analytics.player_segments (
    player_id    uuid             NOT NULL,
    segment      integer          NOT NULL,
    reached      boolean          NOT NULL,
    deaths       integer          NOT NULL,
    -- Time spent playing in this segment, without pauses (the same rule as in sessions).
    play_seconds double precision NOT NULL,
    -- Coin N lies in segment N (D32), so the coin of this segment.
    coin_picked  boolean          NOT NULL,
    coin_losses  integer          NOT NULL,
    coin_secured boolean          NOT NULL,
    PRIMARY KEY (player_id, segment)
);

INSERT INTO analytics.player_segments (
    player_id, segment, reached, deaths, play_seconds,
    coin_picked, coin_losses, coin_secured
)
WITH first_completion AS (
    -- When each player finished the level for the first time (players who never
    -- finished it have no row here).
    SELECT player_id,
           min(occurred_at) AS completed_at
    FROM raw_events
    WHERE schema_version = 2
      AND event_type = 'level_completed'
    GROUP BY player_id
),
all_events AS (
    -- Events of the final format (D32), each with the time until the next event of
    -- the same session, as in sessions.sql.
    SELECT player_id,
           session_id,
           seq,
           event_type,
           occurred_at,
           payload,
           LEAD(occurred_at) OVER (PARTITION BY session_id ORDER BY seq) - occurred_at AS gap
    FROM raw_events
    WHERE schema_version = 2
),
events AS (
    -- Only events up to the player's first completion; all events of players who
    -- never finished the level (D43). The LEFT JOIN keeps those players: their
    -- completed_at is empty (NULL).
    SELECT all_events.*
    FROM all_events
    LEFT JOIN first_completion USING (player_id)
    WHERE first_completion.completed_at IS NULL
       OR all_events.occurred_at <= first_completion.completed_at
),
known_segments AS (
    -- The segment an event tells directly: the number of a checkpoint just reached,
    -- or the segment field. Segment 0, before the first checkpoint is activated at
    -- the start of the level, counts as segment 1 (D43). Events without a segment
    -- (e.g. game_resumed, coin_lost) get NULL: no WHEN matches and there is no ELSE.
    SELECT *,
           CASE
               WHEN event_type = 'checkpoint_reached' THEN (payload->>'checkpoint')::integer
               WHEN (payload->>'segment')::integer = 0 THEN 1
               WHEN payload->>'segment' IS NOT NULL THEN (payload->>'segment')::integer
           END AS known_segment
    FROM events
),
segment_groups AS (
    -- Running count of known segments in the session, up to and including this
    -- row (count() skips NULL). An event without a known segment gets the same
    -- number as the last event before it that had one, so they form one group.
    SELECT *,
           count(known_segment) OVER (PARTITION BY session_id ORDER BY seq) AS segment_group
    FROM known_segments
),
located AS (
    -- Every event gets the segment the player was in: the only known segment in
    -- its group (max() skips NULL). Events before the first known segment of the
    -- session (e.g. session_started) stay without a segment.
    SELECT player_id,
           event_type,
           gap,
           max(known_segment) OVER (PARTITION BY session_id, segment_group) AS segment
    FROM segment_groups
),
segment_stats AS (
    -- One row for each segment in which the player had any event, so a row here
    -- means the segment was reached. Events before the level (menu) have no
    -- segment and are left out.
    SELECT player_id,
           segment,
           true AS reached,
           count(*) FILTER (WHERE event_type = 'player_died') AS deaths,
           -- The same rule for playing time as in sessions.sql: a gap counts unless
           -- it starts in the menu, in pause or on the end screen.
           COALESCE(
               SUM(EXTRACT(EPOCH FROM gap)) FILTER (
                   WHERE event_type NOT IN
                       ('session_started', 'game_paused', 'level_exited', 'level_completed')
               ),
               0
           ) AS play_seconds
    FROM located
    WHERE segment IS NOT NULL
    GROUP BY player_id, segment
),
coin_events AS (
    -- One row for each coin in each coin event: coin_picked names one coin, while
    -- coin_lost and coin_secured carry a list. jsonb_array_elements_text turns the
    -- list into rows (e.g. [3, 2] gives two rows), one for each element.
    SELECT player_id,
           event_type,
           (payload->>'coin')::integer AS coin
    FROM events
    WHERE event_type = 'coin_picked'
    UNION ALL
    SELECT events.player_id,
           events.event_type,
           listed.coin::integer
    FROM events
    CROSS JOIN LATERAL jsonb_array_elements_text(events.payload->'coins') AS listed(coin)
    WHERE events.event_type IN ('coin_lost', 'coin_secured')
),
coins AS (
    -- One row for each player and coin. bool_or() is true if the condition holds
    -- for at least one row of the group.
    SELECT player_id,
           coin,
           bool_or(event_type = 'coin_picked') AS picked,
           count(*) FILTER (WHERE event_type = 'coin_lost') AS losses,
           bool_or(event_type = 'coin_secured') AS secured
    FROM coin_events
    GROUP BY player_id, coin
),
players_in_level AS (
    -- Players who entered the level at least once.
    SELECT DISTINCT player_id
    FROM events
    WHERE event_type = 'level_started'
)
-- Every player who entered the level times the 7 segments (generate_series gives the
-- numbers 1-7). LEFT JOIN keeps segments without any data; COALESCE fills them with
-- "not reached", zeros and "no coin".
SELECT players_in_level.player_id,
       segments.segment,
       COALESCE(segment_stats.reached, false),
       COALESCE(segment_stats.deaths, 0),
       COALESCE(segment_stats.play_seconds, 0),
       COALESCE(coins.picked, false),
       COALESCE(coins.losses, 0),
       COALESCE(coins.secured, false)
FROM players_in_level
CROSS JOIN generate_series(1, 7) AS segments(segment)
LEFT JOIN segment_stats
       ON segment_stats.player_id = players_in_level.player_id
      AND segment_stats.segment = segments.segment
LEFT JOIN coins
       ON coins.player_id = players_in_level.player_id
      AND coins.coin = segments.segment;