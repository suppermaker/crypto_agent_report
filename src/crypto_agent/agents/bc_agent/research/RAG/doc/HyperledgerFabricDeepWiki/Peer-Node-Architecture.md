# Peer Node Architecture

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
> * [integration/nwo/fabricconfig/core.go](https://github.com/hyperledger/fabric/blob/57e45d2e/integration/nwo/fabricconfig/core.go)
> * [internal/peer/node/start.go](https://github.com/hyperledger/fabric/blob/57e45d2e/internal/peer/node/start.go)
> * [internal/peer/node/start_test.go](https://github.com/hyperledger/fabric/blob/57e45d2e/internal/peer/node/start_test.go)
> * [sampleconfig/core.yaml](https://github.com/hyperledger/fabric/blob/57e45d2e/sampleconfig/core.yaml)

This page documents the internal architecture of a Hyperledger Fabric peer node, focusing on the main subsystems, their code-level representations, and how they interact to process transactions, manage ledgers, execute chaincode, and participate in the network.

For a high-level network view, see page [1]. For orderer internals, see [2.2].

---

## Peer Node: High-Level Code Structure

The peer node is implemented as a composition of subsystems, each represented by specific structs and interfaces in the codebase. The central struct is `Peer` (`core/peer/peer.go`), which holds references to all major subsystems.

### Diagram: Peer Node Main Struct and Subsystems

```mermaid
flowchart TD

Peer["Peer (struct)"]
ServerConfig["ServerConfig"]
CredentialSupport["CredentialSupport"]
StoreProvider["StoreProvider"]
GossipService["GossipService"]
LedgerMgr["LedgerMgr"]
OrdererEndpointOverrides["OrdererEndpointOverrides"]
CryptoProvider["CryptoProvider"]
Channels["channels (map[string]*Channel)"]

subgraph core/peer/peer.go:Peer ["core/peer/peer.go:Peer"]
    Peer
    ServerConfig
    CredentialSupport
    StoreProvider
    GossipService
    LedgerMgr
    OrdererEndpointOverrides
    CryptoProvider
    Channels
    Peer --> ServerConfig
    Peer --> CredentialSupport
    Peer --> StoreProvider
    Peer --> GossipService
    Peer --> LedgerMgr
    Peer --> OrdererEndpointOverrides
    Peer --> CryptoProvider
    Peer --> Channels
end
```

Sources:

* [core/peer/peer.go L142-L164](https://github.com/hyperledger/fabric/blob/57e45d2e/core/peer/peer.go#L142-L164)
* [internal/peer/node/start.go L301-L307](https://github.com/hyperledger/fabric/blob/57e45d2e/internal/peer/node/start.go#L301-L307)

The `Peer` struct is the root object for a peer node, holding references to all major services and per-channel state.

## Peer Core (Peer struct)

The `Peer` struct is the main entry point for peer node logic. It coordinates all subsystems and manages per-channel state.

**Key fields:**

| Field | Purpose |
| --- | --- |
| `ServerConfig` | gRPC server configuration |
| `CredentialSupport` | TLS credentials and root CA management |
| `StoreProvider` | Transient store provider for private data |
| `GossipService` | Peer-to-peer communication and block dissemination |
| `LedgerMgr` | Manages ledgers for all joined channels |
| `OrdererEndpointOverrides` | Per-channel orderer endpoint overrides |
| `CryptoProvider` | Cryptographic operations (BCCSP) |
| `channels` | Map of channel IDs to `Channel` objects |

See: [core/peer/peer.go L142-L164](https://github.com/hyperledger/fabric/blob/57e45d2e/core/peer/peer.go#L142-L164)

 [internal/peer/node/start.go L301-L307](https://github.com/hyperledger/fabric/blob/57e45d2e/internal/peer/node/start.go#L301-L307)

## Endorser Service

The Endorser service is implemented as the `Endorser` struct (`core/endorser/endorser.go`). It exposes the gRPC `ProcessProposal` endpoint and is responsible for:

* Validating and pre-processing transaction proposals
* Simulating transaction execution by invoking chaincode
* Producing read/write sets and chaincode events
* Creating and signing endorsements

### Diagram: Endorser Service and Code Entities

```mermaid
flowchart TD

Endorser["Endorser (core/endorser/endorser.go:Endorser)"]
ProcessProposal["ProcessProposal(ctx, signedProp)"]
Support["Support (core/endorser/support.go:SupportImpl)"]
ChaincodeSupport["ChaincodeSupport (core/chaincode/chaincode_support.go)"]
Handler["Handler (core/chaincode/handler.go)"]
PeerLedger["PeerLedger (core/ledger/ledgermgmt)"]

Endorser --> ProcessProposal
Endorser --> Support
Support --> ChaincodeSupport
ChaincodeSupport --> Handler
Handler --> PeerLedger
```

Sources:

* [core/endorser/endorser.go L97-L104](https://github.com/hyperledger/fabric/blob/57e45d2e/core/endorser/endorser.go#L97-L104)
* [core/endorser/endorser.go L300-L476](https://github.com/hyperledger/fabric/blob/57e45d2e/core/endorser/endorser.go#L300-L476)
* [core/endorser/support.go](https://github.com/hyperledger/fabric/blob/57e45d2e/core/endorser/support.go)

### Endorsement Flow (Code-Level Sequence)

```mermaid
sequenceDiagram
  participant Client
  participant Endorser.ProcessProposal
  participant Support.Execute
  participant ChaincodeSupport.Execute
  participant Handler
  participant Chaincode
  participant PeerLedger

  Client->>Endorser.ProcessProposal: Submit Proposal
  Endorser.ProcessProposal->>Support.Execute: Simulate Proposal
  Support.Execute->>ChaincodeSupport.Execute: Execute Chaincode
  ChaincodeSupport.Execute->>Handler: Launch/communicate
  Handler->>Chaincode: gRPC
  Chaincode->>PeerLedger: Get/Put State
  Chaincode-->>Handler: Response, Event
  Handler-->>ChaincodeSupport.Execute: Response
  ChaincodeSupport.Execute-->>Support.Execute: Response, SimulationResults
  Support.Execute-->>Endorser.ProcessProposal: Results
  Endorser.ProcessProposal->>Endorser.ProcessProposal: Endorsement, Response
  Endorser.ProcessProposal-->>Client: ProposalResponse
```

Sources:

* [core/endorser/endorser.go L300-L476](https://github.com/hyperledger/fabric/blob/57e45d2e/core/endorser/endorser.go#L300-L476)
* [core/chaincode/chaincode_support.go L168-L217](https://github.com/hyperledger/fabric/blob/57e45d2e/core/chaincode/chaincode_support.go#L168-L217)
* [core/chaincode/handler.go L99-L161](https://github.com/hyperledger/fabric/blob/57e45d2e/core/chaincode/handler.go#L99-L161)

## Chaincode Support Subsystem

Chaincode execution and lifecycle management are handled by a set of tightly integrated components:

* **ChaincodeSupport** (`core/chaincode/chaincode_support.go:ChaincodeSupport`): Orchestrates chaincode invocation, simulation, and lifecycle.
* **Handler** (`core/chaincode/handler.go:Handler`): Manages the gRPC stream with each chaincode instance, transaction context, and message routing.
* **RuntimeLauncher** (`core/chaincode/runtime_launcher.go:RuntimeLauncher`): Launches and manages chaincode runtimes (Docker, external, etc).
* **System Chaincodes**: Built-in chaincodes for lifecycle, configuration, and queries (LSCC, _lifecycle, CSCC, QSCC).

### Diagram: Chaincode Support and Execution Path

```mermaid
flowchart TD

ChaincodeSupport["ChaincodeSupport (core/chaincode/chaincode_support.go)"]
Handler["Handler (core/chaincode/handler.go)"]
RuntimeLauncher["RuntimeLauncher (core/chaincode/runtime_launcher.go)"]
ContainerRuntime["ContainerRuntime"]
ChaincodeInstance["Chaincode Instance (gRPC)"]

ChaincodeSupport --> RuntimeLauncher
RuntimeLauncher --> ContainerRuntime
ContainerRuntime --> ChaincodeInstance
ChaincodeSupport --> Handler
Handler --> ChaincodeInstance
```

Sources:

* [core/chaincode/chaincode_support.go L60-L100](https://github.com/hyperledger/fabric/blob/57e45d2e/core/chaincode/chaincode_support.go#L60-L100)
* [core/chaincode/handler.go L99-L161](https://github.com/hyperledger/fabric/blob/57e45d2e/core/chaincode/handler.go#L99-L161)
* [core/chaincode/runtime_launcher.go L30-L41](https://github.com/hyperledger/fabric/blob/57e45d2e/core/chaincode/runtime_launcher.go#L30-L41)

**System Chaincodes Table:**

| Name | Code Location | Purpose |
| --- | --- | --- |
| LSCC | `core/scc/lscc/lscc.go` | Legacy chaincode lifecycle management |
| _lifecycle | `core/chaincode/lifecycle` | Modern chaincode lifecycle |
| CSCC | `core/scc/cscc/configure.go` | Channel configuration operations |
| QSCC | `core/scc/qscc/query.go` | Ledger query operations |

Sources:

* [core/scc/lscc/lscc.go L126-L156](https://github.com/hyperledger/fabric/blob/57e45d2e/core/scc/lscc/lscc.go#L126-L156)
* [core/scc/cscc/configure.go L57-L67](https://github.com/hyperledger/fabric/blob/57e45d2e/core/scc/cscc/configure.go#L57-L67)
* [core/scc/qscc/query.go](https://github.com/hyperledger/fabric/blob/57e45d2e/core/scc/qscc/query.go)

## Ledger Management

Each peer manages a ledger per channel, using the `LedgerMgr` (`core/ledger/ledgermgmt.LedgerMgr`) and per-channel `KVLedger` objects.

### Diagram: Ledger Management Code Entities

```mermaid
flowchart TD

LedgerMgr["LedgerMgr (core/ledger/ledgermgmt)"]
KVLedger["KVLedger (core/ledger/kvledger)"]
BlockStore["BlockStore (block storage)"]
StateDB["StateDB (LevelDB/CouchDB)"]
HistoryDB["HistoryDB"]
PrivateDataStore["PrivateDataStore"]
TxSimulator["TxSimulator"]
QueryExecutor["QueryExecutor"]
HistoryQueryExecutor["HistoryQueryExecutor"]

LedgerMgr --> KVLedger
KVLedger --> BlockStore
KVLedger --> StateDB
KVLedger --> HistoryDB
KVLedger --> PrivateDataStore
KVLedger --> TxSimulator
KVLedger --> QueryExecutor
KVLedger --> HistoryQueryExecutor
```

Sources:

* [core/peer/peer.go L445-L458](https://github.com/hyperledger/fabric/blob/57e45d2e/core/peer/peer.go#L445-L458)
* [internal/peer/node/start.go L445-L458](https://github.com/hyperledger/fabric/blob/57e45d2e/internal/peer/node/start.go#L445-L458)

**Ledger components:**

* Block storage: append-only file storage for blocks
* State database: current world state (LevelDB or CouchDB)
* History database: key history
* Private data store: confidential collections
* Transaction simulation and query execution

## Gossip Service

The Gossip subsystem (`gossip/service.GossipService`) is responsible for peer-to-peer communication, block dissemination, private data distribution, and membership management.

**Responsibilities:**

* State transfer (block sync)
* Block and private data dissemination
* Leader election for block pulling
* Membership and identity management

Sources:

* [internal/peer/node/start.go L467-L481](https://github.com/hyperledger/fabric/blob/57e45d2e/internal/peer/node/start.go#L467-L481)
* [core/peer/peer.go L351-L364](https://github.com/hyperledger/fabric/blob/57e45d2e/core/peer/peer.go#L351-L364)

## Channel Management

Each peer can join multiple channels. For each channel, the peer maintains a `Channel` struct containing:

* Ledger (blocks and state)
* Channel configuration resources
* MSP manager (identity)
* Policy manager

### Diagram: Channel Management and Code Entities

```mermaid
flowchart TD

Peer["Peer (core/peer/peer.go:Peer)"]
Channel1["Channel (per channel)"]
Ledger["Ledger"]
Resources["Resources"]
MSPManager["MSPManager"]
PolicyManager["PolicyManager"]
BundleSource["BundleSource"]

Peer --> Channel1
Channel1 --> Ledger
Channel1 --> Resources
Channel1 --> MSPManager
Channel1 --> PolicyManager
Channel1 --> BundleSource
```

Sources:

* [core/peer/peer.go L181-L374](https://github.com/hyperledger/fabric/blob/57e45d2e/core/peer/peer.go#L181-L374)
* [core/scc/cscc/configure.go L133-L294](https://github.com/hyperledger/fabric/blob/57e45d2e/core/scc/cscc/configure.go#L133-L294)

**Channel join methods:**

* `JoinChain` (with genesis block)
* `JoinChainBySnapshot` (with snapshot)

## Transaction Flow through a Peer

The peer processes transactions in two main phases: endorsement and validation/commit.

### Endorsement Phase

See the earlier "Endorser Service" section for a code-level sequence diagram.

Sources:

* [core/endorser/endorser.go L300-L476](https://github.com/hyperledger/fabric/blob/57e45d2e/core/endorser/endorser.go#L300-L476)
* [core/chaincode/chaincode_support.go L168-L217](https://github.com/hyperledger/fabric/blob/57e45d2e/core/chaincode/chaincode_support.go#L168-L217)

### Validation and Commit Phase

```mermaid
sequenceDiagram
  participant OrderingService
  participant DeliverService
  participant TxValidator
  participant Committer
  participant Ledger

  OrderingService->>DeliverService: Deliver Block
  DeliverService->>TxValidator: Process Block
  loop [For Each
    TxValidator->>TxValidator: Validate Endorsements
    TxValidator->>TxValidator: MVCC/ReadSet Check
    TxValidator->>TxValidator: Validation Plugin
    TxValidator->>TxValidator: Mark TxValidationCode
  end
  TxValidator->>Committer: Validated Block
  Committer->>Ledger: Commit Block
  Ledger->>Ledger: Update BlockStore/StateDB/HistoryDB/PrivateData
```

Sources:

* [core/peer/peer.go L505-L516](https://github.com/hyperledger/fabric/blob/57e45d2e/core/peer/peer.go#L505-L516)
* [core/committer/txvalidator/v20/validator.go](https://github.com/hyperledger/fabric/blob/57e45d2e/core/committer/txvalidator/v20/validator.go)

## Chaincode Execution (Detailed)

Chaincode execution involves launching the chaincode runtime, establishing a gRPC stream, and managing transaction context.

### Diagram: Chaincode Execution Path (Code Entities)

```mermaid
flowchart TD

Endorser["Endorser"]
ChaincodeSupport["ChaincodeSupport"]
RuntimeLauncher["RuntimeLauncher"]
ContainerRuntime["ContainerRuntime"]
Handler["Handler"]
ChaincodeInstance["Chaincode Instance (gRPC)"]
TxContext["TransactionContext"]
TxSimulator["TxSimulator"]
HistoryQueryExecutor["HistoryQueryExecutor"]

Endorser --> ChaincodeSupport
ChaincodeSupport --> RuntimeLauncher
RuntimeLauncher --> ContainerRuntime
ContainerRuntime --> ChaincodeInstance
ChaincodeSupport --> Handler
Handler --> ChaincodeInstance
Handler --> TxContext
TxContext --> TxSimulator
TxContext --> HistoryQueryExecutor
```

Sources:

* [core/chaincode/chaincode_support.go L85-L100](https://github.com/hyperledger/fabric/blob/57e45d2e/core/chaincode/chaincode_support.go#L85-L100)
* [core/chaincode/handler.go L164-L235](https://github.com/hyperledger/fabric/blob/57e45d2e/core/chaincode/handler.go#L164-L235)
* [core/chaincode/runtime_launcher.go L30-L41](https://github.com/hyperledger/fabric/blob/57e45d2e/core/chaincode/runtime_launcher.go#L30-L41)

## Peer Startup Sequence

The peer startup sequence is orchestrated in `internal/peer/node/start.go` and involves initializing all subsystems and loading channels.

### Diagram: Peer Startup Sequence (Code Entities)

```mermaid
sequenceDiagram
  participant main
  participant peer.GlobalConfig
  participant peer.Peer
  participant LedgerMgr
  participant GossipService
  participant ChaincodeSupport
  participant gRPCServer

  main->>peer.GlobalConfig: Load configuration
  main->>peer.Peer: Create Peer instance
  main->>LedgerMgr: Initialize Ledger Manager
  main->>GossipService: Initialize Gossip Service
  main->>ChaincodeSupport: Initialize Chaincode Support
  loop [For Each Existing Channel]
    LedgerMgr->>LedgerMgr: Open Ledger
    peer.Peer->>peer.Peer: Create Channel
    peer.Peer->>peer.Peer: Initialize Channel
  end
  main->>ChaincodeSupport: Deploy System Chaincodes
  main->>gRPCServer: Start gRPC Server
  main->>main: Wait for shutdown
```

Sources:

* [internal/peer/node/start.go L191-L934](https://github.com/hyperledger/fabric/blob/57e45d2e/internal/peer/node/start.go#L191-L934)

## System Chaincodes

System chaincodes are built-in chaincodes that provide core network and ledger functions. They are deployed and managed by the peer process.

| Name | Code Location | Purpose |
| --- | --- | --- |
| LSCC | `core/scc/lscc/lscc.go` | Legacy chaincode lifecycle management |
| _lifecycle | `core/chaincode/lifecycle` | Modern chaincode lifecycle |
| CSCC | `core/scc/cscc/configure.go` | Channel configuration operations |
| QSCC | `core/scc/qscc/query.go` | Ledger query operations |

Sources:

* [core/scc/lscc/lscc.go L126-L156](https://github.com/hyperledger/fabric/blob/57e45d2e/core/scc/lscc/lscc.go#L126-L156)
* [core/scc/cscc/configure.go L57-L67](https://github.com/hyperledger/fabric/blob/57e45d2e/core/scc/cscc/configure.go#L57-L67)
* [core/scc/qscc/query.go](https://github.com/hyperledger/fabric/blob/57e45d2e/core/scc/qscc/query.go)
* [internal/peer/node/start.go L769-L775](https://github.com/hyperledger/fabric/blob/57e45d2e/internal/peer/node/start.go#L769-L775)

## Security and Access Control

Peer nodes implement several security mechanisms:

* **TLS Communication**: All network communication is secured using TLS.
* **MSP Authentication**: Identities and signatures are validated using the Membership Service Provider.
* **ACL Provider**: Access control policies are enforced for all operations.
* **Transaction Validation**: Endorsements and signatures are checked during validation.
* **Policy Checks**: Channel and chaincode-specific policies are enforced.

Sources:

* [core/peer/peer.go L85-L107](https://github.com/hyperledger/fabric/blob/57e45d2e/core/peer/peer.go#L85-L107)
* [internal/peer/node/start.go L277-L290](https://github.com/hyperledger/fabric/blob/57e45d2e/internal/peer/node/start.go#L277-L290)

## Conclusion

The peer node architecture in Hyperledger Fabric consists of several integrated components:

1. **Peer Core**: Coordinates all subsystems and manages channels
2. **Endorser Service**: Processes transaction proposals and generates endorsements
3. **Chaincode Support**: Manages chaincode execution and lifecycle
4. **Ledger Manager**: Maintains the blockchain and state database
5. **Gossip Service**: Enables peer-to-peer communication and data dissemination

These components work together to provide a secure, private, and scalable distributed ledger platform for enterprise applications. The modular design allows for flexibility and extensibility, supporting various use cases and deployment scenarios.

Sources:

* [core/peer/peer.go L142-L164](https://github.com/hyperledger/fabric/blob/57e45d2e/core/peer/peer.go#L142-L164)
* [core/endorser/endorser.go L97-L104](https://github.com/hyperledger/fabric/blob/57e45d2e/core/endorser/endorser.go#L97-L104)
* [core/chaincode/chaincode_support.go L60-L80](https://github.com/hyperledger/fabric/blob/57e45d2e/core/chaincode/chaincode_support.go#L60-L80)
* [internal/peer/node/start.go L301-L307](https://github.com/hyperledger/fabric/blob/57e45d2e/internal/peer/node/start.go#L301-L307)