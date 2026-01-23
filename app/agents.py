import os
import logging
from datetime import datetime
from typing import Dict, Any

import faust_streaming as faust
from faust_streaming import Record

from app.models import UserActivityEvent, ProcessedUserActivityEvent
from app.db import cassandra_client

log = logging.getLogger(__name__)

class RawUserActivity(Record):
    user_id: str
    timestamp: datetime
    event_type: str
    payload: Dict[str, Any]

app = faust.App(
    "user-activity-processor",
    broker=f"kafka://{os.environ.get('KAFKA_BROKERS', 'kafka:29092')}",
    store="memory://",
)

raw_events_topic = app.topic("user-activity-events", value_type=RawUserActivity)

@app.agent(raw_events_topic)
async def process_user_activity(stream):
    async for raw_event in stream:
        log.info("Received raw event: %s", raw_event)
