# Architecture Overview

This project implements a simple realtime event pipeline using Kafka, Faust, and Cassandra.

## Components

- Producer (producer.py)  
  - Sends JSON user activity events to a Kafka topic (`user-activity-events`).

- Kafka + Zookeeper  
  - Kafka brokers receive events and store them in a partitioned, durable log.  
  - Zookeeper coordinates broker metadata.

- Faust App (app/)  
  - Consumes events from `user-activity-events`.  
  - Validates and normalizes the `event_type` field.  
  - Writes processed events to Cassandra.

- Cassandra  
  - Stores events in `realtime_events.user_events_by_id` keyed by `user_id` and `timestamp` for fast querying.

## Data Flow Diagram (Text Form)

User Activity Event
    ↓
Producer (producer.py)
    ↓  (Kafka JSON message)
Kafka Topic: user-activity-events
    ↓
Faust Worker (app/agents.py)
    ↓  (validated + normalized event)
Cassandra (realtime_events.user_events_by_id)
