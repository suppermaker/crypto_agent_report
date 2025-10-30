# Core Components

> **Relevant source files**
> * [core/chaincode/chaincode_suite_test.go](https://github.com/hyperledger/fabric/blob/57e45d2e/core/chaincode/chaincode_suite_test.go)
> * [core/chaincode/chaincode_support.go](https://github.com/hyperledger/fabric/blob/57e45d2e/core/chaincode/chaincode_support.go)
> * [core/chaincode/handler.go](https://github.com/hyperledger/fabric/blob/57e45d2e/core/chaincode/handler.go)
> * [core/chaincode/handler_test.go](https://github.com/hyperledger/fabric/blob/57e45d2e/core/chaincode/handler_test.go)
> * [core/chaincode/mock/runtime.go](https://github.com/hyperledger/fabric/blob/57e45d2e/core/chaincode/mock/runtime.go)
> * [core/chaincode/runtime_launcher.go](https://github.com/hyperledger/fabric/blob/57e45d2e/core/chaincode/runtime_launcher.go)
> * [core/chaincode/runtime_launcher_test.go](https://github.com/hyperledger/fabric/blob/57e45d2e/core/chaincode/runtime_launcher_test.go)
> * [core/chaincode/transaction_context.go](https://github.com/hyperledger/fabric/blob/57e45d2e/core/chaincode/transaction_context.go)
> * [core/chaincode/transaction_contexts.go](https://github.com/hyperledger/fabric/blob/57e45d2e/core/chaincode/transaction_contexts.go)
> * [core/chaincode/transaction_contexts_test.go](https://github.com/hyperledger/fabric/blob/57e45d2e/core/chaincode/transaction_contexts_test.go)
> * [core/endorser/endorser.go](https://github.com/hyperledger/fabric/blob/57e45d2e/core/endorser/endorser.go)
> * [core/endorser/endorser_test.go](https://github.com/hyperledger/fabric/blob/57e45d2e/core/endorser/endorser_test.go)
> * [core/endorser/support.go](https://github.com/hyperledger/fabric/blob/57e45d2e/core/endorser/support.go)
> * [core/peer/config.go](https://github.com/hyperledger/fabric/blob/57e45d2e/core/peer/config.go)
> * [core/peer/config_test.go](https://github.com/hyperledger/fabric/blob/57e45d2e/core/peer/config_test.go)
> * [core/peer/configtx_test.go](https://github.com/hyperledger/fabric/blob/57e45d2e/core/peer/configtx_test.go)
> * [core/peer/mock_helpers.go](https://github.com/hyperledger/fabric/blob/57e45d2e/core/peer/mock_helpers.go)
> * [core/peer/peer.go](https://github.com/hyperledger/fabric/blob/57e45d2e/core/peer/peer.go)
> * [core/peer/peer_test.go](https://github.com/hyperledger/fabric/blob/57e45d2e/core/peer/peer_test.go)
> * [core/peer/pkg_test.go](https://github.com/hyperledger/fabric/blob/57e45d2e/core/peer/pkg_test.go)
> * [core/scc/cscc/configure.go](https://github.com/hyperledger/fabric/blob/57e45d2e/core/scc/cscc/configure.go)
> * [core/scc/cscc/configure_test.go](https://github.com/hyperledger/fabric/blob/57e45d2e/core/scc/cscc/configure_test.go)
> * [core/scc/qscc/query.go](https://github.com/hyperledger/fabric/blob/57e45d2e/core/scc/qscc/query.go)
> * [core/scc/qscc/query_test.go](https://github.com/hyperledger/fabric/blob/57e45d2e/core/scc/qscc/query_test.go)
> * [discovery/test/testdata/configtx.yaml](https://github.com/hyperledger/fabric/blob/57e45d2e/discovery/test/testdata/configtx.yaml)
> * [integration/nwo/fabricconfig/core.go](https://github.com/hyperledger/fabric/blob/57e45d2e/integration/nwo/fabricconfig/core.go)
> * [integration/nwo/fabricconfig/orderer.go](https://github.com/hyperledger/fabric/blob/57e45d2e/integration/nwo/fabricconfig/orderer.go)
> * [internal/configtxgen/genesisconfig/config.go](https://github.com/hyperledger/fabric/blob/57e45d2e/internal/configtxgen/genesisconfig/config.go)
> * [internal/configtxgen/genesisconfig/config_test.go](https://github.com/hyperledger/fabric/blob/57e45d2e/internal/configtxgen/genesisconfig/config_test.go)
> * [internal/peer/node/start.go](https://github.com/hyperledger/fabric/blob/57e45d2e/internal/peer/node/start.go)
> * [internal/peer/node/start_test.go](https://github.com/hyperledger/fabric/blob/57e45d2e/internal/peer/node/start_test.go)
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
> * [sampleconfig/core.yaml](https://github.com/hyperledger/fabric/blob/57e45d2e/sampleconfig/core.yaml)
> * [sampleconfig/orderer.yaml](https://github.com/hyperledger/fabric/blob/57e45d2e/sampleconfig/orderer.yaml)

This page provides a high-level map of the main architectural building blocks in Hyperledger Fabric, focusing on the code entities and their relationships. It serves as a parent section for detailed documentation of each subsystem. For details on specific subsystems, see the child pages (2.1–2.6).

---

## System Overview

Hyperledger Fabric is composed of several core components, each implemented as a set of Go packages, types, and interfaces. These components are responsible for transaction processing, ledger management, chaincode execution, peer-to-peer communication, and consensus.

### Diagram: Core Architectural Components and Code Entities

```

```

**Sources:**

* [core/peer/peer.go L142-L164](https://github.com/hyperledger/fabric/blob/57e45d2e/core/peer/peer.go#L142-L164)
* [internal/peer/node/start.go L297-L307](https://github.com/hyperledger/fabric/blob/57e45d2e/internal/peer/node/start.go#L297-L307)
* [core/endorser/endorser.go L96-L104](https://github.com/hyperledger/fabric/blob/57e45d2e/core/endorser/endorser.go#L96-L104)
* [core/chaincode/chaincode_support.go L60-L80](https://github.com/hyperledger/fabric/blob/57e45d2e/core/chaincode/chaincode_support.go#L60-L80)
* [orderer/common/server/main.go L68-L239](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/common/server/main.go#L68-L239)
* [orderer/common/multichannel/registrar.go L47-L69](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/common/multichannel/registrar.go#L47-L69)

## Main Code Entities and Their Roles

The following table summarizes the main code entities that serve as entry points or central managers for each core subsystem.

| Subsystem | Main Code Entity (Type) | File Path | Description |
| --- | --- | --- | --- |
| Peer Node | `Peer` (struct) | core/peer/peer.go | Central struct holding references to all peer subsystems and channels. |
| Endorsement | `Endorser` (struct) | core/endorser/endorser.go | Handles transaction proposal simulation and endorsement. |
| Chaincode Support | `ChaincodeSupport` (struct) | core/chaincode/chaincode_support.go | Manages chaincode lifecycle and execution. |
| Ledger | `LedgerMgr` (struct) | core/ledger/ledgermgmt/ledgermgmt.go | Manages per-channel ledgers. |
| Gossip | `GossipService` (struct) | gossip/service/service.go | Manages peer-to-peer communication and block dissemination. |
| Orderer Registrar | `Registrar` (struct) | orderer/common/multichannel/registrar.go | Manages channels and consensus chains in the orderer. |
| Consensus | `ChainSupport` (struct) | orderer/common/multichannel/chainsupport.go | Per-channel consensus and block creation. |

**Sources:**

* [core/peer/peer.go L142-L164](https://github.com/hyperledger/fabric/blob/57e45d2e/core/peer/peer.go#L142-L164)
* [core/endorser/endorser.go L96-L104](https://github.com/hyperledger/fabric/blob/57e45d2e/core/endorser/endorser.go#L96-L104)
* [core/chaincode/chaincode_support.go L60-L80](https://github.com/hyperledger/fabric/blob/57e45d2e/core/chaincode/chaincode_support.go#L60-L80)
* [orderer/common/multichannel/registrar.go L47-L69](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/common/multichannel/registrar.go#L47-L69)
* [orderer/common/multichannel/chainsupport.go 22](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/common/multichannel/chainsupport.go#L22-LNaN)

## High-Level System Relationships

The following diagram shows how the main code entities interact at runtime, with references to their implementation files.

### Diagram: System Relationships and Code Entry Points

```

```

**Sources:**

* [core/peer/peer.go L142-L164](https://github.com/hyperledger/fabric/blob/57e45d2e/core/peer/peer.go#L142-L164)
* [core/endorser/endorser.go L96-L104](https://github.com/hyperledger/fabric/blob/57e45d2e/core/endorser/endorser.go#L96-L104)
* [core/chaincode/chaincode_support.go L60-L80](https://github.com/hyperledger/fabric/blob/57e45d2e/core/chaincode/chaincode_support.go#L60-L80)
* [orderer/common/multichannel/registrar.go L47-L69](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/common/multichannel/registrar.go#L47-L69)
* [orderer/common/multichannel/chainsupport.go 22](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/common/multichannel/chainsupport.go#L22-LNaN)

## Component Responsibilities

* **Peer (`core/peer/peer.go`)**: Holds references to all subsystems, manages channels, and orchestrates startup and shutdown. See the `Peer` struct and its methods such as `Initialize`, `CreateChannel`, and `GetLedger`.
* **Endorser (`core/endorser/endorser.go`)**: Handles `ProcessProposal` RPCs, simulates transactions, and produces endorsements. See the `Endorser` struct and `ProcessProposal` method.
* **ChaincodeSupport (`core/chaincode/chaincode_support.go`)**: Manages chaincode lifecycle, launches chaincode containers, and provides the gRPC server for chaincode registration. See the `ChaincodeSupport` struct and `Launch`, `Register`, and `Execute` methods.
* **LedgerMgr (`core/ledger/ledgermgmt/ledgermgmt.go`)**: Manages per-channel ledgers, provides access to block storage and state database.
* **GossipService (`gossip/service/service.go`)**: Handles peer-to-peer communication, block dissemination, and membership.
* **Registrar (`orderer/common/multichannel/registrar.go`)**: Manages channel lifecycles and per-channel consensus chains in the orderer.
* **ChainSupport (`orderer/common/multichannel/chainsupport.go`)**: Per-channel consensus and block creation logic.

**Sources:**

* [core/peer/peer.go L142-L164](https://github.com/hyperledger/fabric/blob/57e45d2e/core/peer/peer.go#L142-L164)
* [core/endorser/endorser.go L96-L104](https://github.com/hyperledger/fabric/blob/57e45d2e/core/endorser/endorser.go#L96-L104)
* [core/chaincode/chaincode_support.go L60-L80](https://github.com/hyperledger/fabric/blob/57e45d2e/core/chaincode/chaincode_support.go#L60-L80)
* [orderer/common/multichannel/registrar.go L47-L69](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/common/multichannel/registrar.go#L47-L69)
* [orderer/common/multichannel/chainsupport.go 22](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/common/multichannel/chainsupport.go#L22-LNaN)

## Bridging System Names to Code Entities

The following diagram maps the high-level system names to their corresponding code entities, making it easier to search for their implementation.

### Diagram: System Names to Code Entities

```

```

**Sources:**

* [core/peer/peer.go L142-L164](https://github.com/hyperledger/fabric/blob/57e45d2e/core/peer/peer.go#L142-L164)
* [core/endorser/endorser.go L96-L104](https://github.com/hyperledger/fabric/blob/57e45d2e/core/endorser/endorser.go#L96-L104)
* [core/chaincode/chaincode_support.go L60-L80](https://github.com/hyperledger/fabric/blob/57e45d2e/core/chaincode/chaincode_support.go#L60-L80)
* [core/ledger/ledgermgmt/ledgermgmt.go](https://github.com/hyperledger/fabric/blob/57e45d2e/core/ledger/ledgermgmt/ledgermgmt.go#LNaN-LNaN)
* [gossip/service/service.go](https://github.com/hyperledger/fabric/blob/57e45d2e/gossip/service/service.go#LNaN-LNaN)
* [orderer/common/multichannel/registrar.go L47-L69](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/common/multichannel/registrar.go#L47-L69)
* [orderer/common/multichannel/chainsupport.go 22](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/common/multichannel/chainsupport.go#L22-LNaN)

## Component Interactions and Data Flow

The following sequence diagram summarizes the main interactions between core components during the transaction flow.

### Diagram: Transaction Flow Across Core Components

```mermaid
sequenceDiagram
  participant Client
  participant Endorser (core/endorser/endorser.go)
  participant ChaincodeSupport (core/chaincode/chaincode_support.go)
  participant LedgerMgr (core/ledger/ledgermgmt/ledgermgmt.go)
  participant GossipService (gossip/service/service.go)
  participant Orderer (orderer/common/server/main.go)
  participant Other Peers

  Client->>Endorser (core/endorser/endorser.go): "ProcessProposal"
  Endorser (core/endorser/endorser.go)->>ChaincodeSupport (core/chaincode/chaincode_support.go): "Simulate Transaction"
  ChaincodeSupport (core/chaincode/chaincode_support.go)->>LedgerMgr (core/ledger/ledgermgmt/ledgermgmt.go): "Query State"
  LedgerMgr (core/ledger/ledgermgmt/ledgermgmt.go)-->>ChaincodeSupport (core/chaincode/chaincode_support.go): "Return State"
  ChaincodeSupport (core/chaincode/chaincode_support.go)-->>Endorser (core/endorser/endorser.go): "Simulation Results"
  Endorser (core/endorser/endorser.go)-->>Client: "Endorsement"
  Client->>Orderer (orderer/common/server/main.go): "Submit Transaction"
  Orderer (orderer/common/server/main.go)->>LedgerMgr (core/ledger/ledgermgmt/ledgermgmt.go): "Deliver Block"
  LedgerMgr (core/ledger/ledgermgmt/ledgermgmt.go)->>GossipService (gossip/service/service.go): "Disseminate Block"
  GossipService (gossip/service/service.go)->>Other Peers: "Propagate Block"
```

**Sources:**

* [core/endorser/endorser.go L300-L367](https://github.com/hyperledger/fabric/blob/57e45d2e/core/endorser/endorser.go#L300-L367)
* [core/chaincode/chaincode_support.go L60-L80](https://github.com/hyperledger/fabric/blob/57e45d2e/core/chaincode/chaincode_support.go#L60-L80)
* [core/peer/peer.go L485-L513](https://github.com/hyperledger/fabric/blob/57e45d2e/core/peer/peer.go#L485-L513)
* [orderer/common/server/main.go L68-L239](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/common/server/main.go#L68-L239)

## Where to Find More Details

Each major subsystem is documented in its own page:

* [2.1 Peer Node Architecture](/hyperledger/fabric/2.1-peer-node-architecture): Peer internals, channel management, and service registration.
* [2.2 Orderer Node Architecture](/hyperledger/fabric/2.2-orderer-node-architecture): Orderer internals, channel management, and consensus integration.
* [2.3 Consensus Mechanisms](/hyperledger/fabric/2.3-consensus-mechanisms): Raft and BFT consensus implementations.
* [2.4 Ledger and State Database](/hyperledger/fabric/2.4-ledger-and-state-database): Ledger architecture, state database, and private data.
* [2.5 Chaincode Execution](/hyperledger/fabric/2.5-chaincode-execution): Chaincode lifecycle, container management, and execution.
* [2.6 Gossip Protocol](/hyperledger/fabric/2.6-gossip-protocol): Gossip-based peer-to-peer communication and state synchronization.

**Sources:**

* [core/peer/peer.go L142-L164](https://github.com/hyperledger/fabric/blob/57e45d2e/core/peer/peer.go#L142-L164)
* [internal/peer/node/start.go L297-L307](https://github.com/hyperledger/fabric/blob/57e45d2e/internal/peer/node/start.go#L297-L307)
* [orderer/common/server/main.go L68-L239](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/common/server/main.go#L68-L239)

## Configuration

Core component configuration is primarily managed through `core.yaml` (for peers) and `orderer.yaml` (for orderers). Key configuration sections include:

| Component | Config File Section | Example Keys |
| --- | --- | --- |
| Peer | `peer` | `listenAddress`, `chaincodeListenAddress` |
| Ledger | `ledger` | `state.stateDatabase`, `history.enableHistoryDatabase` |
| Gossip | `peer.gossip` | `bootstrap`, `endpoint`, `externalEndpoint` |
| Chaincode | `chaincode` | `executetimeout`, `mode`, `keepalive` |
| Orderer | `General` | `ListenAddress`, `TLS`, `Cluster` |

For more details, see [Configuration System (3.1)](/hyperledger/fabric/3.1-configuration-system).

**Sources:**

* [sampleconfig/core.yaml L11-L465](https://github.com/hyperledger/fabric/blob/57e45d2e/sampleconfig/core.yaml#L11-L465)
* [sampleconfig/orderer.yaml 14](https://github.com/hyperledger/fabric/blob/57e45d2e/sampleconfig/orderer.yaml#L14-LNaN)

## Key Implementation Details

### Peer Component Implementation

The Peer component is the central coordinator in the Fabric network. It's instantiated in [core/peer/peer.go](https://github.com/hyperledger/fabric/blob/57e45d2e/core/peer/peer.go)

 and initialized during node startup:

```
type Peer struct {
    ServerConfig             comm.ServerConfig
    CredentialSupport        *comm.CredentialSupport
    StoreProvider            transientstore.StoreProvider
    GossipService            *gossipservice.GossipService
    LedgerMgr                *ledgermgmt.LedgerMgr
    OrdererEndpointOverrides map[string]*orderers.Endpoint
    CryptoProvider           bccsp.BCCSP
    // Additional fields omitted
}
```

The Peer maintains channels through the `channels` map, which maps channel IDs to Channel objects. Each Channel contains channel-specific resources such as the ledger, MSP manager, and policy manager.

Sources:

* [core/peer/peer.go L142-L164](https://github.com/hyperledger/fabric/blob/57e45d2e/core/peer/peer.go#L142-L164)  Peer struct definition
* [internal/peer/node/start.go L297-L307](https://github.com/hyperledger/fabric/blob/57e45d2e/internal/peer/node/start.go#L297-L307)  Peer instance creation

### Endorser Implementation

The Endorser handles transaction proposals and coordinates the simulation:

```
type Endorser struct {
    ChannelFetcher         ChannelFetcher
    LocalMSP               msp.IdentityDeserializer
    PrivateDataDistributor PrivateDataDistributor
    Support                Support
    PvtRWSetAssembler      PvtRWSetAssembler
    Metrics                *Metrics
}
```

The `ProcessProposal` method is the entry point for transaction proposals.

Sources:

* [core/endorser/endorser.go L96-L104](https://github.com/hyperledger/fabric/blob/57e45d2e/core/endorser/endorser.go#L96-L104)  Endorser structure
* [core/endorser/endorser.go L300-L367](https://github.com/hyperledger/fabric/blob/57e45d2e/core/endorser/endorser.go#L300-L367)  ProcessProposal method

### Chaincode Support Implementation

The ChaincodeSupport component manages chaincode execution:

```
type ChaincodeSupport struct {
    ACLProvider            ACLProvider
    AppConfig              ApplicationConfigRetriever
    BuiltinSCCs            scc.BuiltinSCCs
    DeployedCCInfoProvider ledger.DeployedChaincodeInfoProvider
    ExecuteTimeout         time.Duration
    InstallTimeout         time.Duration
    HandlerMetrics         *HandlerMetrics
    HandlerRegistry        *HandlerRegistry
    Keepalive              time.Duration
    Launcher               Launcher
    Lifecycle              Lifecycle
    Peer                   *peer.Peer
    Runtime                Runtime
    // Additional fields omitted
}
```

The Handler component manages the communication stream with the chaincode:

```
type Handler struct {
    Keepalive              time.Duration
    TotalQueryLimit        int
    Invoker                Invoker
    Registry               Registry
    ACLProvider            ACLProvider
    TXContexts             ContextRegistry
    ActiveTransactions     TransactionRegistry
    BuiltinSCCs            scc.BuiltinSCCs
    QueryResponseBuilder   QueryResponseBuilder
    // Additional fields omitted
}
```

Sources:

* [core/chaincode/chaincode_support.go L60-L80](https://github.com/hyperledger/fabric/blob/57e45d2e/core/chaincode/chaincode_support.go#L60-L80)  ChaincodeSupport structure
* [core/chaincode/handler.go L100-L161](https://github.com/hyperledger/fabric/blob/57e45d2e/core/chaincode/handler.go#L100-L161)  Handler structure

### Ledger Subsystem Implementation

The Ledger Subsystem is centered around the kvLedger implementation:

```
type kvLedger struct {
    ledgerID               string
    blockStore             *blkstorage.BlockStore
    txmgr                  *txmgr.LockBasedTxMgr
    historyDB              *history.DB
    pvtdataStore           *pvtdatastorage.Store
    // Additional fields omitted
}
```

The kvLedger implements the PeerLedger interface, providing methods to access and update the ledger.

Sources:

* [core/ledger/kvledger/kv_ledger.go L50-L80](https://github.com/hyperledger/fabric/blob/57e45d2e/core/ledger/kvledger/kv_ledger.go#L50-L80)  kvLedger structure
* [core/ledger/ledger_interface.go L138-L227](https://github.com/hyperledger/fabric/blob/57e45d2e/core/ledger/ledger_interface.go#L138-L227)  PeerLedger interface

### Gossip Service Implementation

The Gossip service is implemented in the Node structure:

```
type Node struct {
    selfIdentity          api.PeerIdentityType
    includeIdentityPeriod time.Time
    certStore             *certStore
    idMapper              identity.Mapper
    presumedDead          chan common.PKIidType
    disc                  discovery.Discovery
    comm                  comm.Comm
    selfOrg               api.OrgIdentityType
    // Additional fields omitted
}
```

The gossip service handles peer-to-peer communication, block dissemination, and membership management.

Sources:

* [gossip/gossip/gossip_impl.go L45-L69](https://github.com/hyperledger/fabric/blob/57e45d2e/gossip/gossip/gossip_impl.go#L45-L69)  Node structure
* [gossip/gossip/gossip_impl.go L310-L332](https://github.com/hyperledger/fabric/blob/57e45d2e/gossip/gossip/gossip_impl.go#L310-L332)  Message handling

## Component Configuration

Hyperledger Fabric components can be configured through configuration files, predominantly through `core.yaml`. Key configuration parameters include:

| Component | Configuration Section | Key Parameters |
| --- | --- | --- |
| Peer | peer | listenAddress, chaincodeListenAddress, gossip.* |
| Ledger | ledger | state.stateDatabase, history.enableHistoryDatabase |
| Gossip | peer.gossip | bootstrap, endpoint, externalEndpoint |
| Chaincode | chaincode | executetimeout, mode, keepalive |

For detailed configuration information, see [Configuration Files](/hyperledger/fabric/3.1-configuration-system).

Sources:

* [internal/peer/node/start.go L193-L200](https://github.com/hyperledger/fabric/blob/57e45d2e/internal/peer/node/start.go#L193-L200)  Loading peer configuration

## Summary

The core components of Hyperledger Fabric form a robust distributed ledger platform with a modular architecture. The Peer component serves as the central coordinator, working with the Endorser, Chaincode Support, Ledger Subsystem, and Gossip Service to process transactions, maintain the ledger, and communicate with other peers in the network.

Understanding these core components and their interactions is essential for anyone working with Hyperledger Fabric, whether for development, deployment, or maintenance of blockchain applications.