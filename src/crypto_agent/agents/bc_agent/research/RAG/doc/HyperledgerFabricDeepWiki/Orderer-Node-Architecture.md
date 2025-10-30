# Orderer Node Architecture

> **Relevant source files**
> * [discovery/test/testdata/configtx.yaml](https://github.com/hyperledger/fabric/blob/57e45d2e/discovery/test/testdata/configtx.yaml)
> * [integration/nwo/fabricconfig/orderer.go](https://github.com/hyperledger/fabric/blob/57e45d2e/integration/nwo/fabricconfig/orderer.go)
> * [internal/configtxgen/genesisconfig/config.go](https://github.com/hyperledger/fabric/blob/57e45d2e/internal/configtxgen/genesisconfig/config.go)
> * [internal/configtxgen/genesisconfig/config_test.go](https://github.com/hyperledger/fabric/blob/57e45d2e/internal/configtxgen/genesisconfig/config_test.go)
> * [orderer/common/localconfig/config.go](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/common/localconfig/config.go)
> * [orderer/common/localconfig/config_test.go](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/common/localconfig/config_test.go)
> * [orderer/common/multichannel/chainsupport.go](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/common/multichannel/chainsupport.go)
> * [orderer/common/multichannel/chainsupport_test.go](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/common/multichannel/chainsupport_test.go)
> * [orderer/common/multichannel/registrar.go](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/common/multichannel/registrar.go)
> * [orderer/common/multichannel/registrar_test.go](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/common/multichannel/registrar_test.go)
> * [orderer/common/multichannel/util_test.go](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/common/multichannel/util_test.go)
> * [orderer/common/server/etcdraft_test.go](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/common/server/etcdraft_test.go)
> * [orderer/common/server/main.go](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/common/server/main.go)
> * [orderer/common/server/main_test.go](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/common/server/main_test.go)
> * [orderer/consensus/consensus.go](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/consensus/consensus.go)
> * [orderer/consensus/mocks/mock_consenter_support.go](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/consensus/mocks/mock_consenter_support.go)
> * [orderer/mocks/common/blockcutter/blockcutter.go](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/mocks/common/blockcutter/blockcutter.go)
> * [orderer/mocks/common/multichannel/multichannel.go](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/mocks/common/multichannel/multichannel.go)
> * [sampleconfig/orderer.yaml](https://github.com/hyperledger/fabric/blob/57e45d2e/sampleconfig/orderer.yaml)

This page provides a technical overview of the internal architecture of the orderer node in Hyperledger Fabric. It describes the main code entities, their relationships, and the flow of transaction ordering and block creation. For consensus algorithm details, see [2.3]. For configuration and deployment, see [3].

## Architectural Overview

The orderer node is responsible for establishing a total order of transactions and packaging them into blocks for distribution to peers. It supports multiple channels, each with its own ledger and consensus state. The orderer is modular, supporting pluggable consensus mechanisms (e.g., etcdraft, SmartBFT).

### Diagram: Orderer Node High-Level Architecture (Code Entity Mapping)

```mermaid
flowchart TD

Main["Main()"]
NewServer["NewServer()"]
Registrar["Registrar"]
ChainSupport["ChainSupport"]
Consenter["Consenter (interface)"]
ClusterConsenter["ClusterConsenter (interface)"]
Chain["Chain (interface)"]
EtcdRaftChain["etcdraft.Chain"]
FileLedger["FileLedger"]

NewServer --> Registrar
ChainSupport --> Consenter
Consenter --> EtcdRaftChain
ChainSupport --> FileLedger

subgraph orderer/common/ledger/blockledger ["orderer/common/ledger/blockledger"]
    FileLedger
end

subgraph orderer/consensus/etcdraft/chain.go ["orderer/consensus/etcdraft/chain.go"]
    EtcdRaftChain
end

subgraph orderer/consensus/consensus.go ["orderer/consensus/consensus.go"]
    Consenter
    ClusterConsenter
    Chain
end

subgraph orderer/common/multichannel/registrar.go ["orderer/common/multichannel/registrar.go"]
    Registrar
    ChainSupport
    Registrar --> ChainSupport
end

subgraph subGraph0 ["orderer/common/server/main.go [Main Process]"]
    Main
    NewServer
    Main --> NewServer
end
```

**Sources:**

* [orderer/common/server/main.go L68-L239](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/common/server/main.go#L68-L239)
* [orderer/common/multichannel/registrar.go L47-L69](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/common/multichannel/registrar.go#L47-L69)
* [orderer/common/multichannel/chainsupport.go L22-L41](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/common/multichannel/chainsupport.go#L22-L41)
* [orderer/consensus/consensus.go L18-L91](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/consensus/consensus.go#L18-L91)
* [orderer/consensus/etcdraft/chain.go](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/consensus/etcdraft/chain.go)
* [orderer/common/ledger/blockledger](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/common/ledger/blockledger)

## Main Orderer Process

The main process (`Main()` in `orderer/common/server/main.go`) is responsible for:

* Loading configuration (`localconfig.Load`)
* Initializing cryptographic providers
* Setting up gRPC servers for client and cluster communication
* Creating the ledger factory
* Initializing the multichannel registrar
* Registering and starting gRPC and admin services

### Diagram: Orderer Startup Sequence (Code Entity Mapping)

```

```

**Sources:**

* [orderer/common/server/main.go L68-L239](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/common/server/main.go#L68-L239)
* [orderer/common/server/main.go L347-L583](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/common/server/main.go#L347-L583)
* [orderer/common/multichannel/registrar.go L92-L135](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/common/multichannel/registrar.go#L92-L135)

## Multichannel Registrar

The `Registrar` (`orderer/common/multichannel/registrar.go`) is the central manager for all channels on the orderer node. It:

* Discovers and loads existing ledgers and join blocks at startup
* Initializes per-channel resources (via `ChainSupport`)
* Manages the lifecycle of channels (creation, retrieval, removal)
* Provides APIs for channel participation and block fetching

### Diagram: Registrar and Channel Management (Code Entity Mapping)

```

```

**Sources:**

* [orderer/common/multichannel/registrar.go L47-L69](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/common/multichannel/registrar.go#L47-L69)
* [orderer/common/multichannel/registrar.go L137-L296](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/common/multichannel/registrar.go#L137-L296)
* [orderer/common/multichannel/registrar.go L348-L746](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/common/multichannel/registrar.go#L348-L746)

## ChainSupport

`ChainSupport` (`orderer/common/multichannel/chainsupport.go`) encapsulates all per-channel resources and logic. It:

* Holds references to the ledger, block writer, and blockcutter
* Implements the `msgprocessor.Processor` interface for message validation
* Manages the consensus.Chain instance for the channel
* Provides access to the channel's cryptographic signer

### Diagram: ChainSupport Structure (Code Entity Mapping)

```

```

**Sources:**

* [orderer/common/multichannel/chainsupport.go L22-L41](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/common/multichannel/chainsupport.go#L22-L41)
* [orderer/common/multichannel/chainsupport.go L43-L106](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/common/multichannel/chainsupport.go#L43-L106)

## Consensus Integration

The orderer supports pluggable consensus mechanisms via the `Consenter` interface (`orderer/consensus/consensus.go`). The most common implementation is `etcdraft`, which provides crash fault tolerance using the Raft protocol.

### Etcdraft Chain

The `etcdraft.Chain` struct implements the `consensus.Chain` interface. It manages:

* The Raft node lifecycle
* Transaction ordering and batching
* Block proposal and commitment
* WAL and snapshot storage for crash recovery

#### Diagram: etcdraft.Chain Structure and Flow (Code Entity Mapping)

```

```

**Sources:**

* [orderer/consensus/etcdraft/chain.go](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/consensus/etcdraft/chain.go)
* [orderer/consensus/consensus.go L18-L91](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/consensus/consensus.go#L18-L91)

## Transaction Processing Flow

The orderer processes transactions in the following steps:

1. Client submits a transaction via the gRPC Broadcast service.
2. The orderer routes the request to the `Registrar`, which locates the appropriate `ChainSupport` for the channel.
3. `ChainSupport` validates and forwards the transaction to the consensus `Chain` (e.g., `etcdraft.Chain`).
4. If the node is the leader, it batches transactions, proposes blocks, and replicates them via Raft.
5. Once consensus is reached, the block is committed to the ledger and delivered to peers.

### Diagram: Transaction Flow Through Orderer (Code Entity Mapping)

```

```

**Sources:**

* [orderer/common/server/main.go L233-L237](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/common/server/main.go#L233-L237)
* [orderer/common/multichannel/registrar.go L304-L332](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/common/multichannel/registrar.go#L304-L332)
* [orderer/common/multichannel/chainsupport.go L46-L106](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/common/multichannel/chainsupport.go#L46-L106)
* [orderer/consensus/etcdraft/chain.go L401-L915](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/consensus/etcdraft/chain.go#L401-L915)

## Configuration

Orderer node configuration is managed via the `orderer.yaml` file and loaded by `localconfig.Load()`.

### Diagram: Configuration Structure (Code Entity Mapping)

```

```

**Sources:**

* [orderer/common/localconfig/config.go L22-L74](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/common/localconfig/config.go#L22-L74)
* [sampleconfig/orderer.yaml L14-L145](https://github.com/hyperledger/fabric/blob/57e45d2e/sampleconfig/orderer.yaml#L14-L145)

### Cluster Configuration

The `Cluster` section in `orderer.yaml` configures intra-orderer communication for consensus protocols like etcdraft and SmartBFT.

```

```

**Sources:**

* [orderer/common/localconfig/config.go L57-L74](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/common/localconfig/config.go#L57-L74)
* [sampleconfig/orderer.yaml L86-L128](https://github.com/hyperledger/fabric/blob/57e45d2e/sampleconfig/orderer.yaml#L86-L128)
* [orderer/common/server/main.go L349-L397](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/common/server/main.go#L349-L397)

## Etcdraft Consensus: Node States and Storage

The etcdraft implementation provides a crash fault-tolerant consensus mechanism. Each orderer node can be in one of several Raft states.

### Diagram: Raft Node States

```

```

**Sources:**

* [orderer/consensus/etcdraft/chain.go L618-L785](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/consensus/etcdraft/chain.go#L618-L785)

### Block Production and Replication

Only the leader node proposes blocks. Followers replicate and apply committed entries.

```

```

**Sources:**

* [orderer/consensus/etcdraft/chain.go L616-L915](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/consensus/etcdraft/chain.go#L616-L915)

### Storage: WAL and Snapshots

Etcdraft uses a Write-Ahead Log (WAL) and periodic snapshots for durability and recovery.

```

```

**Sources:**

* [orderer/consensus/etcdraft/chain.go L110-L869](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/consensus/etcdraft/chain.go#L110-L869)

## Communication

### Client-Orderer Communication

Clients interact with the orderer via the AtomicBroadcast gRPC service, which exposes:

* `Broadcast`: Submit transactions
* `Deliver`: Receive ordered blocks

```

```

**Sources:**

* [orderer/common/server/main.go L233-L237](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/common/server/main.go#L233-L237)

### Orderer-Orderer Communication

Orderers use a cluster gRPC transport for consensus message exchange (e.g., Raft, BFT).

```

```

**Sources:**

* [orderer/consensus/etcdraft/chain.go L86-L88](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/consensus/etcdraft/chain.go#L86-L88)
* [orderer/common/cluster/util.go L47-L74](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/common/cluster/util.go#L47-L74)
* [orderer/common/server/main.go L138-L145](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/common/server/main.go#L138-L145)

## Initialization and Startup

Orderer startup sequence:

1. Load configuration (`orderer.yaml`)
2. Initialize cryptography and logging
3. Create gRPC servers (client and cluster)
4. Create ledger factory
5. Initialize `Registrar` and per-channel `ChainSupport`
6. Start consensus chains (e.g., etcdraft.Chain)
7. Start gRPC and admin servers

```mermaid
sequenceDiagram
  participant Main()
  participant localconfig.Load()
  participant Registrar
  participant ChainSupport
  participant etcdraft.Chain
  participant gRPC Servers

  Main()->>localconfig.Load(): "Load orderer.yaml"
  Main()->>Registrar: "initializeMultichannelRegistrar()"
  Registrar->>ChainSupport: "initAppChannels()"
  ChainSupport->>etcdraft.Chain: "HandleChain()"
  etcdraft.Chain->>etcdraft.Chain: "Start()"
  Main()->>gRPC Servers: "Start"
```

**Sources:**

* [orderer/common/server/main.go L68-L239](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/common/server/main.go#L68-L239)
* [orderer/common/multichannel/registrar.go L137-L175](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/common/multichannel/registrar.go#L137-L175)
* [orderer/consensus/etcdraft/chain.go](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/consensus/etcdraft/chain.go)

## Error Handling and Recovery

The orderer node, especially with etcdraft, implements several recovery mechanisms:

* **WAL and Snapshots**: Durable storage for crash recovery
* **Leadership Transfer**: Graceful leader handoff
* **Eviction Detection**: Detects and handles removal from the cluster
* **Timeouts and Heartbeats**: Detect node failures

**Sources:**

* [orderer/consensus/etcdraft/chain.go L59-L1005](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/consensus/etcdraft/chain.go#L59-L1005)

## Conclusion

The orderer node architecture is designed around the principles of modularity, configurability, and resilience. The etcdraft consensus implementation provides crash fault tolerance, with clear separation of leader and follower responsibilities. The multichannel design allows a single orderer node to participate in multiple channels simultaneously, each with its own ledger and consensus state.

Understanding the orderer node architecture is essential for troubleshooting, optimizing, and extending the Hyperledger Fabric network.