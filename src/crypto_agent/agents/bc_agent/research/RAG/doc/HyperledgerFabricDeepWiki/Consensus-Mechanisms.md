# Consensus Mechanisms

> **Relevant source files**
> * [orderer/common/cluster/deliver.go](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/common/cluster/deliver.go)
> * [orderer/common/cluster/deliver_test.go](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/common/cluster/deliver_test.go)
> * [orderer/common/cluster/util.go](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/common/cluster/util.go)
> * [orderer/common/cluster/util_test.go](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/common/cluster/util_test.go)
> * [orderer/consensus/etcdraft/chain.go](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/consensus/etcdraft/chain.go)
> * [orderer/consensus/etcdraft/chain_test.go](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/consensus/etcdraft/chain_test.go)
> * [orderer/consensus/etcdraft/consenter.go](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/consensus/etcdraft/consenter.go)
> * [orderer/consensus/etcdraft/consenter_test.go](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/consensus/etcdraft/consenter_test.go)
> * [orderer/consensus/etcdraft/node.go](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/consensus/etcdraft/node.go)
> * [orderer/consensus/etcdraft/storage.go](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/consensus/etcdraft/storage.go)
> * [orderer/consensus/etcdraft/util.go](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/consensus/etcdraft/util.go)
> * [orderer/consensus/etcdraft/util_test.go](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/consensus/etcdraft/util_test.go)
> * [orderer/consensus/etcdraft/validator_test.go](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/consensus/etcdraft/validator_test.go)

## Purpose and Scope

This document provides an in-depth technical overview of the consensus mechanisms implemented in Hyperledger Fabric, focusing on the Raft (CFT) and BFT (Byzantine Fault Tolerant) protocols as used by the ordering service. It covers the architecture, key code entities, leader election, block creation, Write-Ahead Log (WAL) persistence, crash recovery, and configuration change handling.

This page is specifically about the consensus layer in the orderer node. For details on the overall orderer node architecture and how consensus integrates with other orderer subsystems, see [Orderer Node Architecture](/hyperledger/fabric/2.2-orderer-node-architecture). For information about the ledger and state database, see [Ledger and State Database](/hyperledger/fabric/2.4-ledger-and-state-database).

---

## Overview of Consensus in Fabric

Hyperledger Fabric separates transaction execution from ordering. The ordering service is responsible for establishing a total order of transactions and packaging them into blocks. Consensus mechanisms ensure that all orderer nodes agree on the sequence of blocks, even in the presence of failures.

Fabric supports two main consensus mechanisms:

* **Raft (etcd/raft):** Crash Fault Tolerant (CFT), leader-based protocol.
* **BFT (SmartBFT):** Byzantine Fault Tolerant protocol (not covered in detail here; focus is on Raft).

Consensus is implemented as a pluggable component in the orderer node. Each channel can use its own consensus instance.

**Sources:**

* [orderer/consensus/etcdraft/chain.go L1-L1768](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/consensus/etcdraft/chain.go#L1-L1768)
* [orderer/consensus/etcdraft/consenter.go L1-L376](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/consensus/etcdraft/consenter.go#L1-L376)

---

## High-Level Architecture

### Diagram: Consensus Integration in Orderer Node

```

```

**Sources:**

* [orderer/consensus/etcdraft/consenter.go L53-L228](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/consensus/etcdraft/consenter.go#L53-L228)
* [orderer/consensus/etcdraft/chain.go L221-L358](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/consensus/etcdraft/chain.go#L221-L358)
* [orderer/consensus/etcdraft/node.go L35-L93](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/consensus/etcdraft/node.go#L35-L93)
* [orderer/common/cluster/util.go L314-L388](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/common/cluster/util.go#L314-L388)

---

## Key Code Entities

| Entity | File/Type | Description |
| --- | --- | --- |
| `Consenter` | `etcdraft.Consenter` (consenter.go) | Entry point for etcdraft consensus, manages per-channel chains. |
| `Chain` | `etcdraft.Chain` (chain.go) | Implements the consensus.Chain interface for a channel. |
| `node` | `etcdraft.node` (node.go) | Wraps etcd/raft Node, manages Raft FSM and communication. |
| `BlockPuller` | `cluster.BlockPuller` (deliver.go) | Pulls blocks from other orderers for catch-up and snapshot recovery. |
| `RaftStorage` | `etcdraft.RaftStorage` (storage.go) | Manages WAL and snapshot persistence for Raft state. |
| `Registrar` | `Registrar` | Manages channel lifecycles and chain creation. |
| `Comm` | `cluster.Comm` (cluster/util.go) | Handles gRPC communication between orderers. |

**Sources:**

* [orderer/consensus/etcdraft/consenter.go L53-L228](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/consensus/etcdraft/consenter.go#L53-L228)
* [orderer/consensus/etcdraft/chain.go L154-L219](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/consensus/etcdraft/chain.go#L154-L219)
* [orderer/consensus/etcdraft/node.go L35-L61](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/consensus/etcdraft/node.go#L35-L61)
* [orderer/consensus/etcdraft/storage.go L47-L62](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/consensus/etcdraft/storage.go#L47-L62)
* [orderer/common/cluster/util.go L314-L388](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/common/cluster/util.go#L314-L388)

---

## Raft Consensus Protocol in Fabric

### Raft Node Lifecycle

* **Initialization:** * `Consenter.HandleChain()` creates a new `Chain` for each channel. * `Chain.Start()` initializes the Raft node, restores persisted state from WAL and snapshots, and starts the main event loop. * If the node is joining an existing channel, it may use `BlockPuller` to catch up.
* **Leader Election:** * Raft nodes elect a leader using randomized timeouts. * The leader is responsible for proposing new blocks. * Leader election logic is managed in `node.start()` and `node.run()`.
* **Block Proposal and Commitment:** * The leader receives transaction batches, creates blocks, and proposes them to the Raft cluster. * Once a block is committed by a quorum, it is written to the ledger and WAL.
* **Configuration Changes:** * Membership changes (adding/removing orderers) are handled as special config blocks. * The Raft cluster applies configuration changes using Raft's `ConfChange` mechanism.
* **Crash Recovery:** * On restart, the node restores its state from WAL and snapshots. * If out of sync, it uses `BlockPuller` to fetch missing blocks.

**Sources:**

* [orderer/consensus/etcdraft/chain.go L221-L358](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/consensus/etcdraft/chain.go#L221-L358)
* [orderer/consensus/etcdraft/node.go L63-L188](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/consensus/etcdraft/node.go#L63-L188)
* [orderer/consensus/etcdraft/storage.go L64-L117](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/consensus/etcdraft/storage.go#L64-L117)

---

### Diagram: Raft Node and Chain Event Flow

```mermaid
sequenceDiagram
  participant Registrar
  participant etcdraft.Consenter
  participant etcdraft.Chain
  participant etcdraft.node
  participant RaftStorage/WAL
  participant cluster.BlockPuller

  Registrar->>etcdraft.Consenter: CreateChain(channelID)
  etcdraft.Consenter->>etcdraft.Chain: HandleChain()
  etcdraft.Chain->>etcdraft.node: start(fresh, isJoin)
  etcdraft.node->>RaftStorage/WAL: Restore state (WAL, Snapshots)
  etcdraft.node->>etcdraft.node: run(campaign)
  note over etcdraft.node: Leader election, block proposal, commit
  etcdraft.Chain->>cluster.BlockPuller: catchUp() (if needed)
  etcdraft.Chain->>RaftStorage/WAL: Persist block, snapshot
  etcdraft.Chain->>Registrar: Report status
```

**Sources:**

* [orderer/consensus/etcdraft/chain.go L221-L358](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/consensus/etcdraft/chain.go#L221-L358)
* [orderer/consensus/etcdraft/node.go L63-L188](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/consensus/etcdraft/node.go#L63-L188)
* [orderer/consensus/etcdraft/storage.go L64-L117](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/consensus/etcdraft/storage.go#L64-L117)

---

## Block Flow and Leader Responsibilities

### Block Ordering and Proposal

* Only the Raft leader can propose new blocks.
* Transaction envelopes are batched and cut into blocks using the block cutter.
* The leader calls `Node.Propose()` to submit a block to the Raft cluster.
* Followers forward client requests to the leader.

**Key Methods:**

* `Chain.Order()` and `Chain.Configure()` handle normal and config transactions, respectively. [orderer/consensus/etcdraft/chain.go L401-L410](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/consensus/etcdraft/chain.go#L401-L410)
* `Chain.run()` is the main event loop for processing proposals, applying committed entries, and handling leader changes. [orderer/consensus/etcdraft/chain.go L617-L886](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/consensus/etcdraft/chain.go#L617-L886)

### Table: Block Proposal and Commitment Flow

| Step | Role | Code Entity / Method | Description |
| --- | --- | --- | --- |
| 1 | Client | (external) | Submits transaction to orderer |
| 2 | Follower | `Chain.Submit()` | Forwards to leader if not leader |
| 3 | Leader | `Chain.Order()` / `Chain.Configure()` | Receives and batches transactions |
| 4 | Leader | `Chain.propose()` | Proposes block to Raft cluster |
| 5 | All nodes | `Chain.apply()` | Applies committed entries, writes block to ledger |
| 6 | All nodes | `Chain.writeBlock()` | Persists block and updates state |

**Sources:**

* [orderer/consensus/etcdraft/chain.go L401-L574](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/consensus/etcdraft/chain.go#L401-L574)
* [orderer/consensus/etcdraft/chain.go L617-L886](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/consensus/etcdraft/chain.go#L617-L886)

---

## WAL and Snapshot Management

### Persistence and Crash Recovery

* **WAL (Write-Ahead Log):** * All Raft log entries are persisted to disk before being applied. * WAL is managed by `RaftStorage` and etcd's `wal` package. * On startup, the node restores state from WAL and latest snapshot.
* **Snapshots:** * Periodically, the node takes a snapshot of the current state to reduce WAL size. * Snapshots are stored on disk and used for fast recovery.
* **Crash Recovery:** * On restart, the node loads the latest snapshot and WAL entries to reconstruct state. * If blocks are missing, `BlockPuller` is used to fetch them from other orderers.

**Key Code:**

* `RaftStorage` and `CreateStorage()` handle WAL and snapshot management. [orderer/consensus/etcdraft/storage.go L47-L117](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/consensus/etcdraft/storage.go#L47-L117)
* `Chain.catchUp()` and `BlockPuller.PullBlock()` handle block synchronization. [orderer/consensus/etcdraft/chain.go L1048-L1086](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/consensus/etcdraft/chain.go#L1048-L1086) [orderer/common/cluster/deliver.go L100-L118](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/common/cluster/deliver.go#L100-L118)

---

### Diagram: WAL and Snapshot Persistence

```mermaid
flowchart TD

Chain["Chain"]
Node["node"]
RaftStorage["RaftStorage"]
WAL["WAL (Write-Ahead Log)"]
Snap["Snapshot Files"]

RaftStorage --> WAL
RaftStorage --> Snap
WAL --> RaftStorage
Snap --> RaftStorage

subgraph Disk ["Disk"]
    WAL
    Snap
end

subgraph etcdraft.Chain ["etcdraft.Chain"]
    Chain
    Node
    RaftStorage
    Chain --> Node
    Node --> RaftStorage
    RaftStorage --> Node
end
```

**Sources:**

* [orderer/consensus/etcdraft/storage.go L47-L117](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/consensus/etcdraft/storage.go#L47-L117)
* [orderer/consensus/etcdraft/chain.go L1048-L1086](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/consensus/etcdraft/chain.go#L1048-L1086)

---

## Configuration Changes and Membership

* Configuration changes (adding/removing orderers) are handled as special config blocks.
* The Raft cluster uses the `ConfChange` mechanism to update membership.
* Certificate rotation and eviction are supported.
* The chain may abdicate leadership and forward config transactions as needed.

**Key Code:**

* `Chain.ordered()` handles config block processing and triggers abdication if necessary. [orderer/consensus/etcdraft/chain.go L924-L1026](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/consensus/etcdraft/chain.go#L924-L1026)
* `Chain.detectConfChange()` inspects config blocks for membership changes. [orderer/consensus/etcdraft/chain.go L1118-L1163](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/consensus/etcdraft/chain.go#L1118-L1163)
* `node.abdicateLeadership()` manages leadership transfer. [orderer/consensus/etcdraft/node.go L245-L312](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/consensus/etcdraft/node.go#L245-L312)

---

## Block Pulling and State Synchronization

* When a node falls behind, it uses `BlockPuller` to fetch missing blocks from other orderers.
* `BlockPuller` connects to remote orderers using gRPC and retrieves blocks in sequence.
* Used during catch-up after crash recovery or when joining an existing channel.

**Key Code:**

* `BlockPuller.PullBlock()` fetches blocks from remote orderers. [orderer/common/cluster/deliver.go L100-L118](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/common/cluster/deliver.go#L100-L118)
* `Chain.catchUp()` uses `BlockPuller` during snapshot recovery. [orderer/consensus/etcdraft/chain.go L1048-L1086](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/consensus/etcdraft/chain.go#L1048-L1086)

---

## Code Entity Reference Diagram

### Diagram: Mapping Consensus System Components to Code

```mermaid
flowchart TD

Consenter["Consenter (consenter.go)"]
Chain["Chain (chain.go)"]
Node["node (node.go)"]
RaftStorage["RaftStorage (storage.go)"]
BlockPuller["BlockPuller (deliver.go)"]
Comm["Comm (util.go)"]

Chain --> BlockPuller

subgraph orderer/common/cluster ["orderer/common/cluster"]
    BlockPuller
    Comm
    BlockPuller --> Comm
end

subgraph orderer/consensus/etcdraft ["orderer/consensus/etcdraft"]
    Consenter
    Chain
    Node
    RaftStorage
    Consenter --> Chain
    Chain --> Node
    Chain --> RaftStorage
    Node --> RaftStorage
end
```

**Sources:**

* [orderer/consensus/etcdraft/consenter.go L53-L228](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/consensus/etcdraft/consenter.go#L53-L228)
* [orderer/consensus/etcdraft/chain.go L154-L219](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/consensus/etcdraft/chain.go#L154-L219)
* [orderer/consensus/etcdraft/node.go L35-L61](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/consensus/etcdraft/node.go#L35-L61)
* [orderer/consensus/etcdraft/storage.go L47-L62](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/consensus/etcdraft/storage.go#L47-L62)
* [orderer/common/cluster/deliver.go L31-L59](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/common/cluster/deliver.go#L31-L59)
* [orderer/common/cluster/util.go L314-L388](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/common/cluster/util.go#L314-L388)

---

## Summary

The consensus mechanisms in Hyperledger Fabric are implemented primarily via the Raft protocol, with support for BFT in some configurations. The system is composed of well-defined code entities (`Consenter`, `Chain`, `node`, `BlockPuller`, `RaftStorage`) that manage leader election, block proposal, persistence, crash recovery, and dynamic membership. The design leverages etcd/raft for consensus logic and provides robust mechanisms for state synchronization and recovery.

For further details on how consensus integrates with the rest of the orderer node, see [Orderer Node Architecture](/hyperledger/fabric/2.2-orderer-node-architecture). For ledger and state database internals, see [Ledger and State Database](/hyperledger/fabric/2.4-ledger-and-state-database).

---

**Sources:**

* [orderer/consensus/etcdraft/chain.go L1-L1768](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/consensus/etcdraft/chain.go#L1-L1768)
* [orderer/consensus/etcdraft/consenter.go L1-L376](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/consensus/etcdraft/consenter.go#L1-L376)
* [orderer/consensus/etcdraft/node.go L1-L312](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/consensus/etcdraft/node.go#L1-L312)
* [orderer/consensus/etcdraft/storage.go L1-L117](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/consensus/etcdraft/storage.go#L1-L117)
* [orderer/common/cluster/deliver.go L1-L248](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/common/cluster/deliver.go#L1-L248)
* [orderer/common/cluster/util.go L1-L388](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/common/cluster/util.go#L1-L388)