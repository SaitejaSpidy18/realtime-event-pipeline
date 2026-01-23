import os
import json
import time
from uuid import uuid4
from datetime import datetime, timezone

import pytest
from kafka import KafkaProducer
from cassandra.cluster import Cluster


@pytest.mark.integration
def test_full_pipeline_inserts_into_cassandra():
    producer = KafkaProducer(
        bootstrap_servers=os.environ.get("KAFKA_BROKERS", "localhost:9092"),
        value_serializer=lambda v: json.dumps(v).encode("utf-8"),
    )

    event = {
        "user_id": str(uuid4()),
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "event_type": "page_view",
        "payload": {"page": "/home", "session_id": str(uuid4())},
    }

    producer.send("user-activity-events", value=event)
    producer.flush()

    time.sleep(5)

    cluster = Cluster(["localhost"])
    session = cluster.connect("realtime_events")

    rows = session.execute(
        "SELECT user_id, event_type, normalized_event_type, processed_at "
        "FROM user_events_by_id LIMIT 50"
    )

    found = False
    for row in rows:
        if str(row.user_id) == event["user_id"]:
            found = True
            assert row.event_type == "page_view"
            assert row.normalized_event_type == "view"
            assert row.processed_at is not None
            break

    cluster.shutdown()
    producer.close()

    assert found
