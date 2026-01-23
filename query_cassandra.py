from cassandra.cluster import Cluster

cluster = Cluster(["cassandra"])
session = cluster.connect("realtime_events")

rows = session.execute(
    "SELECT user_id, timestamp, event_type, normalized_event_type, processed_at, payload "
    "FROM user_events_by_id LIMIT 10"
)

for row in rows:
    print(row)

cluster.shutdown()
