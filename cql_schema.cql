CREATE KEYSPACE IF NOT EXISTS realtime_events
WITH replication = {'class': 'SimpleStrategy', 'replication_factor': '1'};

USE realtime_events;

CREATE TABLE IF NOT EXISTS user_events_by_id (
    user_id uuid,
    timestamp timestamp,
    event_type text,
    normalized_event_type text,
    processed_at timestamp,
    payload text,
    PRIMARY KEY (user_id, timestamp)
) WITH CLUSTERING ORDER BY (timestamp DESC);
