import os
import logging
from cassandra.cluster import Cluster, Session
from cassandra.concurrent import ResultSetFuture
from cassandra.query import PreparedStatement

log = logging.getLogger(__name__)

class CassandraClient:
    _cluster: Cluster | None = None
    _session: Session | None = None
    _prepared_insert: PreparedStatement | None = None

    def __init__(self, contact_points: list[str], keyspace: str = "realtime_events"):
        self.contact_points = contact_points
        self.keyspace = keyspace

    async def connect(self) -> None:
        if not self._cluster:
            self._cluster = Cluster(self.contact_points)
            log.info(f"Connecting to Cassandra cluster at {self.contact_points}")
            self._session = self._cluster.connect(self.keyspace)
            self._prepared_insert = self._session.prepare(
                """
                INSERT INTO user_events_by_id
                (user_id, timestamp, event_type, normalized_event_type, processed_at, payload)
                VALUES (?, ?, ?, ?, ?, ?)
                """
            )
            log.info("Cassandra connected and prepared statement ready.")

    async def insert_event(self, event) -> ResultSetFuture:
        if not self._session:
            await self.connect()
        try:
            future = self._session.execute_async(
                self._prepared_insert,
                (
                    event.user_id,
                    event.timestamp,
                    event.event_type,
                    event.normalized_event_type,
                    event.processed_at,
                    str(event.payload),
                ),
            )
            return future
        except Exception as exc:
            log.error(f"Failed to insert event {event.user_id} - {event.event_type}: {exc}")
            raise

    async def close(self) -> None:
        if self._cluster:
            self._cluster.shutdown()
            self._cluster = None
            self._session = None
            log.info("Cassandra connection closed.")

cassandra_client = CassandraClient(
    os.environ.get("CASSANDRA_CONTACT_POINTS", "cassandra").split(",")
)
