# Kafka Streaming Platform

A hands-on, production-oriented streaming data engineering project built
with Python and Apache Kafka.

The project demonstrates event-driven ingestion, schema validation,
reliable message consumption, offset management, idempotent sink writes,
retry handling, and operational troubleshooting.

> **Project status:** This is an evolving learning and portfolio
> project. The current implementation focuses on Kafka and Python
> reliability fundamentals. S3/ECS, Airflow, Splunk, and Microsoft
> Fabric integrations are planned and should not be considered
> implemented until they are built and tested.

## 1. Objectives

-   Publish order lifecycle events to Kafka.
-   Consume and validate events using Python.
-   Understand Kafka topics, partitions, consumer groups, and offsets.
-   Manage offsets manually after processing.
-   Demonstrate at-least-once delivery and duplicate redelivery.
-   Protect a local sink from duplicate event writes using `event_id`.
-   Implement bounded retries with exponential backoff and jitter.
-   Separate transient failures from permanent failures.
-   Extend the platform with object storage, orchestration, monitoring,
    and analytics.

## 2. Architecture

### 2.1 Current local implementation

The following components are implemented in the current project:

``` mermaid
flowchart LR
    A[Order Event] --> B[Python Producer]
    B --> C[Kafka Topic: orders]
    C --> D[Python Consumer]
    D --> E[Pydantic Validation]
    E --> F[Order Processor]
    F --> G[Idempotent JSONL Sink]
    G --> H[Manual Offset Commit]
```

The consumer validates an event, writes it to the local JSONL sink (or
recognizes it as a duplicate), and then commits the Kafka offset.

### 2.2 Intended end-state architecture

This is the target learning architecture. The cloud storage, Airflow,
Splunk, and Fabric integrations are roadmap items, not current
capabilities.

``` mermaid
flowchart LR
    A[Order Applications] --> B[Python Producers]
    B --> C[Apache Kafka]
    C --> D[Python Stream Consumers]
    D --> E[Validation and Processing]
    E --> F[S3 or ECS Object Storage]
    F --> G[Airflow Workflows]
    G --> H[Microsoft Fabric Lakehouse]
    H --> I[Bronze]
    I --> J[Silver]
    J --> K[Gold]
    D --> L[Splunk Monitoring]
    G --> L
```

Kafka consumers are responsible for continuous event consumption.
Airflow is intended for supporting workflows such as scheduled
reconciliation, backfills, and recovery---not as the real-time message
consumer.

## 3. Technology stack

  Technology            Current purpose / planned role
  --------------------- ------------------------------------------------
  Python                Producer, consumer, validation, and processing
  Apache Kafka          Event streaming and message distribution
  `confluent-kafka`     Python Kafka client
  Pydantic              Event schema validation
  JSONL                 Local learning sink
  Docker Compose        Local Kafka infrastructure
  pytest / pytest-cov   Testing dependencies
  Ruff                  Linting dependency
  S3 / ECS              Planned object storage
  Apache Airflow        Planned workflow orchestration
  Splunk                Planned log monitoring and analysis
  Microsoft Fabric      Planned Lakehouse analytics

## 4. Example event

The platform uses an order lifecycle event with this shape:

``` json
{
  "event_id": "evt-001",
  "order_id": "order-001",
  "customer_id": "customer-001",
  "event_type": "ORDER_CREATED",
  "amount": "1250.50",
  "event_timestamp": "2026-12-25T12:00:00Z"
}
```

The Pydantic model validates required fields, allowed event types,
positive amounts, and timezone-aware timestamps. `amount` is represented
as a decimal string in JSON to preserve decimal precision.

## 5. Repository structure

``` text
kafka-streaming-platform/
├── config/
├── dags/
├── data/
├── logs/
├── scripts/
│   ├── test_consumer.py
│   ├── test_failure.py
│   ├── test_idempotent_consumer.py
│   ├── test_order_processor.py
│   ├── test_processor_retry.py
│   ├── test_producer.py
│   └── test_retry.py
├── src/
│   ├── consumers/
│   ├── processing/
│   ├── producers/
│   ├── reliability/
│   ├── storage/
│   └── validation/
├── tests/
├── .gitignore
├── docker-compose.yml
└── requirements.txt
```

Some directories are reserved for upcoming components and may be empty
at this stage.

## 6. Local setup

### Prerequisites

-   Python 3.11 or a compatible version.
-   Docker Desktop with WSL2 integration, or Docker Engine.
-   Git.

### Create and activate a virtual environment

``` bash
python -m venv .venv
source .venv/bin/activate
```

### Install Python dependencies

``` bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

### Start Kafka

From the project directory:

``` bash
docker compose up -d
docker compose ps
```

The local Docker Compose configuration runs a single Kafka broker in
KRaft mode and exposes the broker at `localhost:9092`.

### Run the producer

``` bash
python -m scripts.test_producer
```

### Run the consumer

In a separate terminal, with the virtual environment activated:

``` bash
python -m scripts.test_consumer
```

Use `Ctrl+C` to request graceful consumer shutdown.

> The local broker is a single-node learning setup with replication
> factor 1. It is not a highly available or fault-tolerant Kafka
> deployment.

## 7. Implementation progress

### Phase 1 --- Kafka infrastructure

-   [x] Local Kafka using Docker Compose.
-   [x] KRaft-based single-broker setup.
-   [x] `orders` topic with three partitions.
-   [x] Console producer and consumer verification.

### Phase 2 --- Python producer

-   [x] Validated order event model.
-   [x] Kafka producer implementation.
-   [x] Delivery callback and producer flush.
-   [x] Producer idempotence configuration.

### Phase 3 --- Python consumer

-   [x] Consumer group configuration.
-   [x] Automatic offset commit disabled.
-   [x] Manual offset commit after processing.
-   [x] Event validation.
-   [x] Graceful shutdown.
-   [x] Live event consumption verification.

### Phase 4 --- Reliability foundations

-   [x] Local JSONL sink.
-   [x] Event ID-based duplicate detection.
-   [x] Crash/redelivery demonstration.
-   [x] Bounded retry utility.
-   [x] Exponential backoff with jitter.
-   [x] Retryable exception hierarchy.
-   [x] Order processor abstraction.
-   [x] Simulated transient storage failure test: two failures followed
    by success on the third attempt.
-   [ ] Dead-letter queue (DLQ).
-   [ ] Poison-message handling.
-   [ ] Replay and recovery workflows.
-   [ ] Automated unit and integration test suite.

### Phase 5 --- Object storage

-   [ ] S3-compatible local storage integration.
-   [ ] S3/ECS object writes.
-   [ ] Partitioned event storage.
-   [ ] Storage failure and retry scenarios.

### Phase 6 --- Workflow orchestration

-   [ ] Airflow DAGs.
-   [ ] Scheduled reconciliation.
-   [ ] Backfill and recovery workflows.

### Phase 7 --- Monitoring

-   [ ] Structured application logging and correlation fields.
-   [ ] Splunk integration.
-   [ ] Consumer lag monitoring.
-   [ ] Failure and retry dashboards.

### Phase 8 --- Analytics

-   [ ] Microsoft Fabric Lakehouse integration.
-   [ ] Bronze, Silver, and Gold layers.
-   [ ] Data quality checks and reconciliation.

## 8. Reliability design notes

### Manual offset commits

Automatic commits are disabled in the consumer. The application commits
after the sink operation completes. This reduces the risk of
acknowledging a message before its local processing step has finished.

### Idempotent local sink

The JSONL sink loads previously written `event_id` values and skips
duplicate IDs. This is a learning implementation intended for a single
process. It is not concurrency-safe and should not be presented as a
production-grade transactional sink. A production implementation should
use durable uniqueness constraints or atomic upsert semantics.

### Retry strategy

The retry utility supports explicitly classified retryable exceptions, a
bounded number of attempts, exponential backoff, and random jitter.
Exceptions outside the configured retryable types propagate without
being retried.

### Delivery semantics

Kafka producer idempotence helps protect against duplicates caused by
producer retries. It does not prevent an application from submitting the
same business event multiple times.

Kafka offset commits and writes to an external sink are separate
operations. A consumer can therefore write an event successfully and
fail before committing its offset. The event may be delivered again;
idempotent sink behavior is used to handle that redelivery.

This project does **not** claim end-to-end exactly-once processing.

## 9. Next learning milestones

1.  Explore partition assignment, consumer rebalancing, lag, and offset
    recovery.
2.  Implement DLQ publishing and verify delivery acknowledgement before
    committing invalid-message offsets.
3.  Add retry classification and failure tests around external storage
    operations.
4.  Integrate S3/ECS-compatible object storage.
5.  Build Airflow workflows for reconciliation, backfills, and recovery.
6.  Add Splunk-based log search, monitoring, and alerting.
7.  Ingest data into Microsoft Fabric Lakehouse Bronze, Silver, and Gold
    layers.
8.  Run end-to-end failure simulations and document operational recovery
    procedures.

## 10. Project status and scope

This repository is a practical learning and portfolio project. Completed
checkboxes represent work implemented and exercised in the current local
environment. Roadmap items remain planned until their code and tests are
added. The local JSONL sink and single-broker Kafka configuration are
intentionally simplified learning components, not production deployment
recommendations.
