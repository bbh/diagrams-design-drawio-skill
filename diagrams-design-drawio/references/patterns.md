# draw.io Pattern Reference

Use these as starting patterns for architecture and workflow diagrams. They are layout recipes, not mandatory schemas.

## System Overview

- Primary question: what are the main components and how do they relate.
- Default layout:
  - actors or operators on the left
  - control-plane services in the left or center-left
  - execution-plane services in the center-right
  - external systems on the far right
  - shared stores, brokers, and secret providers below the main flow
- Recommended nodes:
  - user or operator entrypoint
  - API or control service
  - engine, worker, or runner service
  - state store
  - message broker or queue
  - secret provider
  - source control and target systems, when relevant
- Recommended edges:
  - blue solid for user-facing or runtime actions
  - gray solid for dependency access
  - orange dashed for async wake-up or event paths

## Execution Flow

- Primary question: how work moves from request to completion.
- Default layout:
  - numbered steps left to right
  - one major decision or stage per box
  - short notes below for invariants such as source of truth, retries, or approval rules
- Recommended boxes:
  - request intake
  - persistence or scheduling
  - verification
  - locking or eligibility
  - dispatch
  - runtime or completion
- Recommended edges:
  - blue solid for the main flow
  - orange dashed only for async triggers or wake-ups

## Deployment View

- Primary question: where components run and what boundaries matter operationally.
- Default layout:
  - environment or trust-boundary zones as containers
  - compute nodes or hosts inside each zone
  - managed services outside compute zones when appropriate
  - storage or secret systems near the components that access them
- Recommended nodes:
  - host, VM, container runtime, cluster, or managed service
  - application service or worker
  - database, queue, secret store, ingress, or egress dependency
- Recommended edges:
  - gray solid for access or network dependency
  - blue solid for deployment-time or runtime actions
  - add labels only when the direction is not obvious
