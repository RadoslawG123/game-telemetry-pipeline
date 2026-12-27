-- analytics.players: one row = one player (D42, D43).
-- Every player who sent any event of the final format, also one who never entered
-- the level. Built from raw_events and from the tables made by the earlier steps
-- (sessions, player_segments), so this file runs after them.

DROP TABLE IF EXISTS analytics.players;

CREATE TABLE analytics.players (
    player_id          uuid             PRIMARY KEY,
    -- Counted over all sessions and events, replays included: they describe how
    -- the player behaved, not how hard the level was.
    sessions           integer          NOT NULL,
    play_sessions      integer          NOT NULL,
    playthroughs       integer          NOT NULL,
    -- Empty when the player never entered the level.
    max_segment        integer,
    completed          boolean          NOT NULL,
    first_completed_at timestamptz,
    -- Counted up to the first completion of the level (D43).
    deaths             integer          NOT NULL,
    play_seconds       double precision NOT NULL,
    coins_picked       integer          NOT NULL,
    coins_secured      integer          NOT NULL,
    returns_after_quit integer          NOT NULL,
    -- The game's own counters from the first level_completed; empty without it.
    game_time          integer,
    game_deaths        integer,
    game_coins         integer
);

INSERT INTO analytics.players (
    player_id, sessions, play_sessions, playthroughs, max_segment, completed,
    first_completed_at, deaths, play_seconds, coins_picked, coins_secured,
    returns_after_quit, game_time, game_deaths, game_coins
)
WITH all_players AS (
    SELECT DISTINCT player_id
    FROM raw_events
    WHERE schema_version = 2
),
first_completion AS (
    -- The first level_completed of each player, with the counters of the game it
    -- carries (the same rule for "first" as in player_segments.sql).
    SELECT DISTINCT ON (player_id)
           player_id,
           occurred_at AS completed_at,
           (payload->>'game_time')::integer AS game_time,
           (payload->>'deaths')::integer AS game_deaths,
           (payload->>'coins')::integer AS game_coins
    FROM raw_events
    WHERE schema_version = 2
      AND event_type = 'level_completed'
    ORDER BY player_id, occurred_at, seq
),
playthroughs AS (
    -- How many times the player pressed Start (a new game), over all events.
    SELECT player_id,
           count(*) AS playthroughs
    FROM raw_events
    WHERE schema_version = 2
      AND event_type = 'level_started'
      AND payload->>'mode' = 'new_game'
    GROUP BY player_id
),
session_counts AS (
    SELECT player_id,
           count(*) AS sessions,
           count(*) FILTER (WHERE play_seconds > 0) AS play_sessions
    FROM analytics.sessions
    GROUP BY player_id
),
segment_totals AS (
    -- player_segments already counts only play up to the first completion.
    -- count(*) FILTER (WHERE coin_picked) counts the segments whose coin was picked.
    SELECT player_id,
           max(segment) FILTER (WHERE reached) AS max_segment,
           sum(deaths) AS deaths,
           sum(play_seconds) AS play_seconds,
           count(*) FILTER (WHERE coin_picked) AS coins_picked,
           count(*) FILTER (WHERE coin_secured) AS coins_secured
    FROM analytics.player_segments
    GROUP BY player_id
),
play_sessions_in_order AS (
    -- The player's sessions with playing, each with the start of his next one
    -- (empty for the last). LEAD works as in sessions.sql, here over the sessions
    -- of one player ordered by their start.
    SELECT player_id,
           end_type,
           ended_at,
           LEAD(started_at) OVER (PARTITION BY player_id ORDER BY started_at) AS next_started_at
    FROM analytics.sessions
    WHERE play_seconds > 0
),
returns AS (
    -- A return after quitting: a session with playing that ended without finishing
    -- the level, before the first completion, and was followed by another session
    -- with playing (D43). Every such session counts once.
    SELECT play_sessions_in_order.player_id,
           count(*) AS returns_after_quit
    FROM play_sessions_in_order
    LEFT JOIN first_completion USING (player_id)
    WHERE play_sessions_in_order.end_type <> 'completed'
      AND play_sessions_in_order.next_started_at IS NOT NULL
      AND (first_completion.completed_at IS NULL
           OR play_sessions_in_order.ended_at <= first_completion.completed_at)
    GROUP BY play_sessions_in_order.player_id
)
-- One row for every player. LEFT JOIN keeps players missing from a partial result
-- (e.g. no completion, no playing); COALESCE turns the missing counts into 0.
SELECT all_players.player_id,
       COALESCE(session_counts.sessions, 0),
       COALESCE(session_counts.play_sessions, 0),
       COALESCE(playthroughs.playthroughs, 0),
       segment_totals.max_segment,
       first_completion.completed_at IS NOT NULL,
       first_completion.completed_at,
       COALESCE(segment_totals.deaths, 0),
       COALESCE(segment_totals.play_seconds, 0),
       COALESCE(segment_totals.coins_picked, 0),
       COALESCE(segment_totals.coins_secured, 0),
       COALESCE(returns.returns_after_quit, 0),
       first_completion.game_time,
       first_completion.game_deaths,
       first_completion.game_coins
FROM all_players
LEFT JOIN session_counts USING (player_id)
LEFT JOIN playthroughs USING (player_id)
LEFT JOIN segment_totals USING (player_id)
LEFT JOIN first_completion USING (player_id)
LEFT JOIN returns USING (player_id);