# State Synchronization and Block Delivery

> **Relevant source files**
> * [core/deliverservice/config.go](https://github.com/hyperledger/fabric/blob/57e45d2e/core/deliverservice/config.go)
> * [core/deliverservice/config_test.go](https://github.com/hyperledger/fabric/blob/57e45d2e/core/deliverservice/config_test.go)
> * [core/deliverservice/deliveryclient.go](https://github.com/hyperledger/fabric/blob/57e45d2e/core/deliverservice/deliveryclient.go)
> * [core/deliverservice/deliveryclient_test.go](https://github.com/hyperledger/fabric/blob/57e45d2e/core/deliverservice/deliveryclient_test.go)
> * [gossip/service/gossip_service.go](https://github.com/hyperledger/fabric/blob/57e45d2e/gossip/service/gossip_service.go)
> * [gossip/service/gossip_service_test.go](https://github.com/hyperledger/fabric/blob/57e45d2e/gossip/service/gossip_service_test.go)
> * [gossip/service/integration_test.go](https://github.com/hyperledger/fabric/blob/57e45d2e/gossip/service/integration_test.go)
> * [gossip/state/payloads_buffer.go](https://github.com/hyperledger/fabric/blob/57e45d2e/gossip/state/payloads_buffer.go)
> * [gossip/state/payloads_buffer_test.go](https://github.com/hyperledger/fabric/blob/57e45d2e/gossip/state/payloads_buffer_test.go)
> * [gossip/state/state.go](https://github.com/hyperledger/fabric/blob/57e45d2e/gossip/state/state.go)
> * [gossip/state/state_test.go](https://github.com/hyperledger/fabric/blob/57e45d2e/gossip/state/state_test.go)

## Purpose and Scope

This document describes the mechanisms and code structure for state synchronization and block delivery in Hyperledger Fabric peer nodes. It covers:

* How peers synchronize their blockchain state using anti-entropy and block pulling.
* The role of the delivery service in obtaining blocks from the ordering service.
* The interaction between gossip-based state transfer and direct block delivery.
* Leader election for block delivery.
* Buffering and sequential commitment of blocks to the ledger.

This page is focused on the technical implementation and code-level details of state synchronization and block delivery. For information about the broader gossip protocol, including membership and message dissemination, see [Gossip Communication and Discovery](/hyperledger/fabric/2.6.1-gossip-communication-and-discovery). For details on the ledger and state database, see [Ledger and State Database](/hyperledger/fabric/2.4-ledger-and-state-database).

---

## Overview

In a Hyperledger Fabric network, each peer must maintain a consistent ledger state. Peers may fall behind due to downtime or network partitions. To recover, they use two main mechanisms:

1. **Block Delivery Service**: A designated peer (the "leader") pulls new blocks from the ordering service and commits them to the ledger.
2. **State Synchronization (Anti-Entropy)**: Peers detect missing blocks and request them from other peers using the gossip protocol.

Both mechanisms rely on buffering and reordering blocks to ensure sequential commitment.

---

## System Architecture

### Diagram: State Synchronization and Block Delivery Flow

```mermaid
flowchart TD

A["GossipStateProviderImpl (gossip/state/state.go)"]
B["PayloadsBuffer (gossip/state/payloads_buffer.go)"]
C["DeliverService (core/deliverservice/deliveryclient.go)"]
D["Ledger (committer/ledger)"]
E["LeaderElectionService (gossip/election)"]
O["Orderer Node"]
F["Other Peers (Gossip)"]

O --> C
A --> F
F --> A

subgraph subGraph1 ["Ordering Service"]
    O
end

subgraph subGraph0 ["Peer Node"]
    A
    B
    C
    D
    E
    C --> A
    A --> B
    B --> A
    A --> D
    E --> C
end
```

**Description**:

* `DeliverService` pulls blocks from the orderer and passes them to `GossipStateProviderImpl` via `AddPayload()`.
* `GossipStateProviderImpl` also receives blocks from other peers via gossip.
* All blocks are buffered in `PayloadsBuffer` to ensure sequential order.
* Committed blocks are written to the ledger.
* `LeaderElectionService` determines which peer should run the delivery service.

**Sources:**
[gossip/state/state.go](https://github.com/hyperledger/fabric/blob/57e45d2e/gossip/state/state.go)

 [core/deliverservice/deliveryclient.go](https://github.com/hyperledger/fabric/blob/57e45d2e/core/deliverservice/deliveryclient.go)

 [gossip/state/payloads_buffer.go](https://github.com/hyperledger/fabric/blob/57e45d2e/gossip/state/payloads_buffer.go)

 [gossip/service/gossip_service.go](https://github.com/hyperledger/fabric/blob/57e45d2e/gossip/service/gossip_service.go)

---

## Key Components and Code Entities

| Component | Code Entity / File | Description |
| --- | --- | --- |
| State Provider | `GossipStateProviderImpl` in `gossip/state/state.go` | Orchestrates block reception, anti-entropy, and commitment to ledger |
| Block Buffer | `PayloadsBuffer` in `gossip/state/payloads_buffer.go` | Buffers out-of-order blocks, signals when next block is ready |
| Delivery Service | `DeliverService` in `core/deliverservice/deliveryclient.go` | Pulls blocks from orderer, starts/stops per leader election |
| Leader Election | `LeaderElectionService` in `gossip/election` | Elects a peer to pull blocks from the orderer |
| Ledger | `committer/ledger` (interface) | Stores committed blocks |

**Sources:**
[gossip/state/state.go](https://github.com/hyperledger/fabric/blob/57e45d2e/gossip/state/state.go)

 [gossip/state/payloads_buffer.go](https://github.com/hyperledger/fabric/blob/57e45d2e/gossip/state/payloads_buffer.go)

 [core/deliverservice/deliveryclient.go](https://github.com/hyperledger/fabric/blob/57e45d2e/core/deliverservice/deliveryclient.go)

 [gossip/service/gossip_service.go](https://github.com/hyperledger/fabric/blob/57e45d2e/gossip/service/gossip_service.go)

---

## Block Delivery from Orderer

### How Block Delivery Works

* The `DeliverService` is responsible for connecting to the ordering service and streaming new blocks.
* Only one peer per organization (the "leader") runs the delivery service for a channel at a time.
* The leader is determined by either static configuration or dynamic leader election (`LeaderElectionService`).
* When a block is received, it is passed to the state provider via `AddPayload()`.

#### Relevant Code Paths

* Delivery service interface and implementation: [core/deliverservice/deliveryclient.go L31-L163](https://github.com/hyperledger/fabric/blob/57e45d2e/core/deliverservice/deliveryclient.go#L31-L163)
* Leader election and delivery service startup: [gossip/service/gossip_service.go L335-L434](https://github.com/hyperledger/fabric/blob/57e45d2e/gossip/service/gossip_service.go#L335-L434)

### Diagram: Delivery Service and Leader Election

```mermaid
flowchart TD

LE["LeaderElectionService (gossip/election)"]
DS["DeliverService (core/deliverservice/deliveryclient.go)"]
SP["GossipStateProviderImpl (gossip/state/state.go)"]

subgraph subGraph0 ["Peer Node"]
    LE
    DS
    SP
    LE --> DS
    DS --> SP
    DS --> SP
end
```

**Sources:**
[core/deliverservice/deliveryclient.go](https://github.com/hyperledger/fabric/blob/57e45d2e/core/deliverservice/deliveryclient.go)

 [gossip/service/gossip_service.go](https://github.com/hyperledger/fabric/blob/57e45d2e/gossip/service/gossip_service.go)

---

## State Synchronization (Anti-Entropy)

### Anti-Entropy Protocol

* All peers monitor their own ledger height and compare it to other peers' heights (via gossip).
* If a peer detects it is missing blocks, it requests the missing range from a peer with a higher ledger height.
* The request/response is handled by the state provider (`GossipStateProviderImpl`).
* Received blocks are validated and added to the buffer for sequential commitment.

#### Key Functions

* Anti-entropy loop: [gossip/state/state.go L584-L613](https://github.com/hyperledger/fabric/blob/57e45d2e/gossip/state/state.go#L584-L613)
* State request/response handling: [gossip/state/state.go L406-L492](https://github.com/hyperledger/fabric/blob/57e45d2e/gossip/state/state.go#L406-L492)

### Diagram: Anti-Entropy State Transfer

```mermaid
sequenceDiagram
  participant Peer A: GossipStateProviderImpl
  participant Peer B: GossipStateProviderImpl

  Peer A: GossipStateProviderImpl->>Peer B: GossipStateProviderImpl: "RemoteStateRequest (missing blocks)"
  Peer B: GossipStateProviderImpl-->>Peer A: GossipStateProviderImpl: "RemoteStateResponse (blocks payloads)"
  Peer A: GossipStateProviderImpl->>Peer A: GossipStateProviderImpl: "AddPayload() to PayloadsBuffer"
  Peer A: GossipStateProviderImpl->>Peer A: GossipStateProviderImpl: "Pop() and commit to ledger"
```

**Sources:**
[gossip/state/state.go](https://github.com/hyperledger/fabric/blob/57e45d2e/gossip/state/state.go)

---

## Block Buffering and Sequential Commitment

### Buffering Logic

* All incoming blocks (from orderer or peers) are added to the `PayloadsBuffer`.
* The buffer holds blocks until the next expected sequence number is available.
* When the next block is ready, it is popped and committed to the ledger.
* This ensures blocks are always committed in order, even if they arrive out of order.

#### Key Functions

* Buffer implementation: [gossip/state/payloads_buffer.go L18-L149](https://github.com/hyperledger/fabric/blob/57e45d2e/gossip/state/payloads_buffer.go#L18-L149)
* Adding payloads: [gossip/state/state.go L278-L525](https://github.com/hyperledger/fabric/blob/57e45d2e/gossip/state/state.go#L278-L525)

### Table: Buffer Operations

| Operation | Function Name | Description |
| --- | --- | --- |
| Add block | `Push(payload)` | Adds a block to the buffer |
| Next block number | `Next()` | Returns the next expected block sequence number |
| Pop block | `Pop()` | Removes and returns the next block if available |
| Ready signal | `Ready()` | Channel signals when next block is ready |

**Sources:**
[gossip/state/payloads_buffer.go](https://github.com/hyperledger/fabric/blob/57e45d2e/gossip/state/payloads_buffer.go)

 [gossip/state/state.go](https://github.com/hyperledger/fabric/blob/57e45d2e/gossip/state/state.go)

---

## Error Handling and Edge Cases

* If a peer's ledger height is zero at startup, the state provider panics (genesis block must exist).
* If a block cannot be validated or committed, the process logs an error and may abort chain processing.
* The buffer has limits to prevent unbounded memory usage (see `defMaxBlockDistance` and `defAntiEntropyBatchSize` in [gossip/state/state.go](https://github.com/hyperledger/fabric/blob/57e45d2e/gossip/state/state.go) ).
* Only one leader per channel is allowed; misconfiguration (both static and dynamic leader election enabled) causes a panic.

**Sources:**
[gossip/state/state.go](https://github.com/hyperledger/fabric/blob/57e45d2e/gossip/state/state.go)

 [gossip/service/gossip_service.go](https://github.com/hyperledger/fabric/blob/57e45d2e/gossip/service/gossip_service.go)

---

## Code Entity Mapping Diagram

### Diagram: Code Entities for State Synchronization and Block Delivery

```

```

**Sources:**
[gossip/service/gossip_service.go](https://github.com/hyperledger/fabric/blob/57e45d2e/gossip/service/gossip_service.go)

 [gossip/state/state.go](https://github.com/hyperledger/fabric/blob/57e45d2e/gossip/state/state.go)

 [gossip/state/payloads_buffer.go](https://github.com/hyperledger/fabric/blob/57e45d2e/gossip/state/payloads_buffer.go)

 [core/deliverservice/deliveryclient.go](https://github.com/hyperledger/fabric/blob/57e45d2e/core/deliverservice/deliveryclient.go)

---

## Summary

* State synchronization and block delivery in Fabric are handled by a combination of the delivery service (for orderer blocks) and gossip-based anti-entropy (for peer-to-peer block transfer).
* The `GossipStateProviderImpl` orchestrates block reception, buffering, and commitment.
* The `PayloadsBuffer` ensures blocks are committed in order.
* Leader election ensures only one peer per org pulls blocks from the orderer at a time.
* The system is robust to out-of-order block arrival, peer downtime, and network partitions.

**Sources:**
[gossip/state/state.go](https://github.com/hyperledger/fabric/blob/57e45d2e/gossip/state/state.go)

 [gossip/state/payloads_buffer.go](https://github.com/hyperledger/fabric/blob/57e45d2e/gossip/state/payloads_buffer.go)

 [core/deliverservice/deliveryclient.go](https://github.com/hyperledger/fabric/blob/57e45d2e/core/deliverservice/deliveryclient.go)

 [gossip/service/gossip_service.go](https://github.com/hyperledger/fabric/blob/57e45d2e/gossip/service/gossip_service.go)

 [gossip/service/gossip_service_test.go](https://github.com/hyperledger/fabric/blob/57e45d2e/gossip/service/gossip_service_test.go)

 [gossip/state/state_test.go](https://github.com/hyperledger/fabric/blob/57e45d2e/gossip/state/state_test.go)