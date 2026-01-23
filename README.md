Here is the full README content as plain text (no markdown code block):

Realtime Event Pipeline (Kafka + Faust + Cassandra)
A minimal Python-based realtime event pipeline that ingests user activity events into Kafka, processes them with Faust, and writes normalized events into Apache Cassandra using Docker Compose for local infrastructure.

Features
Python producer that sends JSON user activity events to a Kafka topic.
​

Faust worker that consumes, validates, and normalizes events.
​

Cassandra sink that stores events in a query-optimized table.
​

Docker Compose stack with Kafka, Zookeeper, and Cassandra.

Unit and integration tests using pytest.

Architecture
High-level flow:

producer.py publishes events to the user-activity-events Kafka topic.
​

The Faust app (app/) consumes the topic, validates events, and computes normalized_event_type.
​

Valid events are written into the Cassandra table realtime_events.user_events_by_id.
​

Events can be queried from Cassandra or via helper scripts for inspection.
​

Prerequisites
Python 3.10+.
​

Docker and Docker Compose installed.
​

PowerShell or a Unix-like shell for running commands.
​

Recommended: pip and virtualenv for isolation.
​

Project Structure
realtime-event-pipeline/
├── app/
│ ├── init.py
│ ├── agents.py # Faust agents and processing logic
│ ├── db.py # Cassandra session and insert helpers
│ ├── models.py # Pydantic models for events
│ └── settings.py # Configuration (topics, env vars, etc.)
├── producer.py # Local event producer to Kafka
├── docker-compose.yml # Kafka, Zookeeper, Cassandra, Faust app
├── requirements.txt
├── pytest.ini # Pytest config and markers
├── tests/
│ ├── test_agents.py # Unit tests for normalization and validation
│ └── test_integration.py# End-to-end pipeline test
└── README.md
​

Getting Started
1. Clone and set up virtual environment
git clone <this-repo-url> realtime-event-pipeline
cd realtime-event-pipeline

python -m venv .venv
(Windows PowerShell)
..venv\Scripts\Activate.ps1

(Unix/macOS)
source .venv/bin/activate

pip install -r requirements.txt
​

2. Start the Docker stack
From the project root:

docker-compose up -d

This starts:

Zookeeper

Kafka (exposed on localhost:9092)

Cassandra

Faust app container (worker)

Check that all services are running:

docker ps

You should see containers for Kafka, Zookeeper, Cassandra, and the Faust app with STATUS starting with Up.
​

3. Create Cassandra keyspace and table
Open a shell into the Cassandra container or run cqlsh on the host, then execute:

CREATE KEYSPACE IF NOT EXISTS realtime_events
WITH replication = {
'class': 'SimpleStrategy',
'replication_factor': 1
};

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

​

4. Run the producer
With the virtual environment active:

(Windows PowerShell)
$env:KAFKA_BROKERS="localhost:9092"
python producer.py

(Unix/macOS)
export KAFKA_BROKERS="localhost:9092"
python producer.py
​

Leave this running to continuously push sample events into Kafka.

5. Verify data in Cassandra
In cqlsh:

USE realtime_events;

SELECT user_id,
timestamp,
event_type,
normalized_event_type,
processed_at,
payload
FROM user_events_by_id
LIMIT 10;

You should see rows with normalized event types such as view, cart-add, or purchase.
​

Helper script (optional)
You can add a small helper to quickly inspect data from inside the Faust container:

query_cassandra.py:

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

Copy and run it:

docker cp query_cassandra.py faust-app:/query_cassandra.py
docker exec -it faust-app python query_cassandra.py
​

Running Tests
1. Unit tests
Unit tests cover the normalization function and event validation logic.

From project root, with virtual environment active:

pytest tests/test_agents.py
​

2. Integration tests
Integration tests require Docker services (Kafka, Zookeeper, Cassandra, Faust app) and the Cassandra schema to be up.
​

Ensure Docker stack is running:

docker-compose up -d

Then, from project root with virtual environment active:

pytest tests/test_integration.py -m integration
​

Pytest configuration (pytest.ini):

[pytest]
markers =
integration: marks tests that require Docker services and external systems

Configuration
Key configuration points:

Kafka brokers:

Environment variable: KAFKA_BROKERS (for example, localhost:9092).
​

Kafka topic:

Default: user-activity-events.

Cassandra:

Hostname in Docker network: cassandra.

Keyspace: realtime_events.

Table: user_events_by_id.
​

These can be centralized in app/settings.py and read via environment variables for flexibility.
​

Event Format
Sample JSON event sent by the producer:

{
"user_id": "c0f8a2e3-6b6d-4e41-bc1a-8f5b5e123456",
"timestamp": "2026-01-23T17:45:12.345678Z",
"event_type": "page_view",
"payload": {
"page": "/home",
"session_id": "c95a0b2e-1e20-4e63-8d95-c6a75c9b1b2a"
}
}

The Faust worker normalizes event_type into values such as view, cart-add, and purchase, and writes processed_at when the event is successfully handled.

Troubleshooting
No rows in Cassandra:

Check docker logs -f faust-app for errors.

Ensure producer.py is running and KAFKA_BROKERS is set correctly.

Confirm the keyspace and table exist.

Kafka connection errors:

Make sure Docker is running and docker-compose up -d completed without errors.

Verify the advertised listeners configuration for Kafka if you change ports.
​

Pytest integration failures:

Confirm containers are Up (docker ps).

Check that the schema is applied before running tests.

Inspect logs for faust-app and Cassandra.