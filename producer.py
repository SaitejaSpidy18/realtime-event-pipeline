import os
import json
import time
import random
from uuid import uuid4
from datetime import datetime, timezone
from kafka import KafkaProducer

bootstrap_servers = os.environ.get("KAFKA_BROKERS", "localhost:9092")

producer = KafkaProducer(
    bootstrap_servers=bootstrap_servers,
    value_serializer=lambda v: json.dumps(v).encode("utf-8"),
)

event_types = ["page_view", "add_to_cart", "purchase"]

def generate_event():
    return {
        "user_id": str(uuid4()),
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "event_type": random.choice(event_types),
        "payload": {
            "page": random.choice(["/home", "/product", "/cart", "/checkout"]),
            "session_id": str(uuid4()),
        },
    }

if __name__ == "__main__":
    while True:
        event = generate_event()
        producer.send("user-activity-events", value=event)
        producer.flush()
        time.sleep(1)
