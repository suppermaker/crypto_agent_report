# Overview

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
> * [docs/source/Fabric-FAQ.rst](https://github.com/hyperledger/fabric/blob/57e45d2e/docs/source/Fabric-FAQ.rst)
> * [docs/source/build_network.rst](https://github.com/hyperledger/fabric/blob/57e45d2e/docs/source/build_network.rst)
> * [docs/source/chaincode4ade.rst](https://github.com/hyperledger/fabric/blob/57e45d2e/docs/source/chaincode4ade.rst)
> * [docs/source/channel_update_tutorial.rst](https://github.com/hyperledger/fabric/blob/57e45d2e/docs/source/channel_update_tutorial.rst)
> * [docs/source/couchdb_as_state_database.rst](https://github.com/hyperledger/fabric/blob/57e45d2e/docs/source/couchdb_as_state_database.rst)
> * [docs/source/couchdb_tutorial.rst](https://github.com/hyperledger/fabric/blob/57e45d2e/docs/source/couchdb_tutorial.rst)
> * [docs/source/deploy_chaincode.md](https://github.com/hyperledger/fabric/blob/57e45d2e/docs/source/deploy_chaincode.md)
> * [docs/source/endorsement-policies.rst](https://github.com/hyperledger/fabric/blob/57e45d2e/docs/source/endorsement-policies.rst)
> * [docs/source/getting_started.rst](https://github.com/hyperledger/fabric/blob/57e45d2e/docs/source/getting_started.rst)
> * [docs/source/index.rst](https://github.com/hyperledger/fabric/blob/57e45d2e/docs/source/index.rst)
> * [docs/source/peer_event_services.rst](https://github.com/hyperledger/fabric/blob/57e45d2e/docs/source/peer_event_services.rst)
> * [docs/source/pluggable_endorsement_and_validation.rst](https://github.com/hyperledger/fabric/blob/57e45d2e/docs/source/pluggable_endorsement_and_validation.rst)
> * [docs/source/private-data-arch.rst](https://github.com/hyperledger/fabric/blob/57e45d2e/docs/source/private-data-arch.rst)
> * [docs/source/private-data/private-data.md](https://github.com/hyperledger/fabric/blob/57e45d2e/docs/source/private-data/private-data.md)
> * [docs/source/private_data_tutorial.rst](https://github.com/hyperledger/fabric/blob/57e45d2e/docs/source/private_data_tutorial.rst)
> * [docs/source/secured_asset_transfer/secured_private_asset_transfer_tutorial.md](https://github.com/hyperledger/fabric/blob/57e45d2e/docs/source/secured_asset_transfer/secured_private_asset_transfer_tutorial.md)
> * [docs/source/secured_asset_transfer/transfer_assets_1.png](https://github.com/hyperledger/fabric/blob/57e45d2e/docs/source/secured_asset_transfer/transfer_assets_1.png)
> * [docs/source/secured_asset_transfer/transfer_assets_2.png](https://github.com/hyperledger/fabric/blob/57e45d2e/docs/source/secured_asset_transfer/transfer_assets_2.png)
> * [docs/source/secured_asset_transfer/transfer_assets_3.png](https://github.com/hyperledger/fabric/blob/57e45d2e/docs/source/secured_asset_transfer/transfer_assets_3.png)
> * [docs/source/secured_asset_transfer/transfer_assets_images.pptx](https://github.com/hyperledger/fabric/blob/57e45d2e/docs/source/secured_asset_transfer/transfer_assets_images.pptx)
> * [docs/source/test_network.md](https://github.com/hyperledger/fabric/blob/57e45d2e/docs/source/test_network.md)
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

This page provides a technical introduction to Hyperledger Fabric, a permissioned blockchain platform for enterprise use. It summarizes the high-level architecture, main components, and the transaction flow, with direct references to code entities and configuration files.

**Purpose:**

* Describe the main architectural building blocks of Fabric
* Show how the core systems interact
* Map system concepts to code entities and configuration
* Provide a starting point for deeper exploration in subsequent documentation sections

For detailed documentation of individual subsystems, see the child pages under [Core Components](/hyperledger/fabric/2-core-components), [Network Configuration and Management](/hyperledger/fabric/3-network-configuration-and-management), and [Build and Development](/hyperledger/fabric/4-build-and-development).

## High-Level System Architecture

Hyperledger Fabric is organized as a set of modular, interacting subsystems. The main actors are:

* **Clients**: Applications that submit transaction proposals and receive events.
* **Peers**: Nodes that host ledgers, execute chaincode, endorse and commit transactions.
* **Orderers**: Nodes that establish total order of transactions and create blocks.
* **Chaincode**: User-defined smart contracts executed in isolated runtimes.
* **Gossip**: Peer-to-peer protocol for block and state dissemination.
* **Ledger**: Append-only blockchain and state database.
* **Configuration**: YAML files and channel config blocks.

### Diagram: Fabric Network Architecture and Code Entities

```mermaid
flowchart TD

Client["Client Application / SDK"]
Gateway["internal/pkg/gateway/server.go [Gateway Service]"]
Peer["core/peer/peer.go [Peer]"]
LedgerMgr["core/ledger/ledgermgmt/ledgermgmt.go [LedgerMgr]"]
Endorser["core/endorser/endorser.go [Endorser]"]
ChaincodeSupport["core/chaincode/chaincode_support.go [ChaincodeSupport]"]
GossipSvc["gossip/service/service.go [GossipService]"]
Orderer["orderer/common/server/main.go [Orderer]"]
Registrar["orderer/common/multichannel/registrar.go [Registrar]"]
Consensus["orderer/consensus/etcdraft/chain.go [etcdraft.Chain]"]

Gateway --> Endorser
Peer --> Orderer
Orderer --> Peer

subgraph subGraph2 ["Ordering Service"]
    Orderer
    Registrar
    Consensus
    Orderer --> Registrar
    Registrar --> Consensus
end

subgraph subGraph1 ["Peer Organization"]
    Peer
    LedgerMgr
    Endorser
    ChaincodeSupport
    GossipSvc
    Peer --> LedgerMgr
    Peer --> Endorser
    Peer --> ChaincodeSupport
    Peer --> GossipSvc
    Endorser --> ChaincodeSupport
    Peer --> GossipSvc
end

subgraph subGraph0 ["Client Layer"]
    Client
    Gateway
    Client --> Gateway
end
```

Sources:

* [core/peer/peer.go](https://github.com/hyperledger/fabric/blob/57e45d2e/core/peer/peer.go)
* [core/endorser/endorser.go](https://github.com/hyperledger/fabric/blob/57e45d2e/core/endorser/endorser.go)
* [core/chaincode/chaincode_support.go](https://github.com/hyperledger/fabric/blob/57e45d2e/core/chaincode/chaincode_support.go)
* [orderer/common/server/main.go](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/common/server/main.go)
* [orderer/common/multichannel/registrar.go](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/common/multichannel/registrar.go)
* [orderer/consensus/etcdraft/chain.go](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/consensus/etcdraft/chain.go)
* [gossip/service/service.go](https://github.com/hyperledger/fabric/blob/57e45d2e/gossip/service/service.go)

## Core Components and Code Mapping

The following diagram maps major system concepts to their primary code entities. This helps bridge the conceptual architecture to the codebase.

### Diagram: Core Components to Code Entities

```mermaid
flowchart TD

Peer["core/peer/peer.go [Peer]"]
Endorser["core/endorser/endorser.go [Endorser]"]
ChaincodeSupport["core/chaincode/chaincode_support.go [ChaincodeSupport]"]
Handler["core/chaincode/handler.go [Handler]"]
LedgerMgr["core/ledger/ledgermgmt/ledgermgmt.go [LedgerMgr]"]
GossipSvc["gossip/service/service.go [GossipService]"]
Orderer["orderer/common/server/main.go [Orderer]"]
Registrar["orderer/common/multichannel/registrar.go [Registrar]"]
Consensus["orderer/consensus/etcdraft/chain.go [etcdraft.Chain]"]

Peer --> Endorser
Peer --> ChaincodeSupport
Peer --> LedgerMgr
Peer --> GossipSvc
Endorser --> ChaincodeSupport
ChaincodeSupport --> Handler
Orderer --> Registrar
Registrar --> Consensus
Peer --> Orderer
```

Sources:

* [core/peer/peer.go](https://github.com/hyperledger/fabric/blob/57e45d2e/core/peer/peer.go)
* [core/endorser/endorser.go](https://github.com/hyperledger/fabric/blob/57e45d2e/core/endorser/endorser.go)
* [core/chaincode/chaincode_support.go](https://github.com/hyperledger/fabric/blob/57e45d2e/core/chaincode/chaincode_support.go)
* [core/chaincode/handler.go](https://github.com/hyperledger/fabric/blob/57e45d2e/core/chaincode/handler.go)
* [core/ledger/ledgermgmt/ledgermgmt.go](https://github.com/hyperledger/fabric/blob/57e45d2e/core/ledger/ledgermgmt/ledgermgmt.go)
* [gossip/service/service.go](https://github.com/hyperledger/fabric/blob/57e45d2e/gossip/service/service.go)
* [orderer/common/server/main.go](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/common/server/main.go)
* [orderer/common/multichannel/registrar.go](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/common/multichannel/registrar.go)
* [orderer/consensus/etcdraft/chain.go](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/consensus/etcdraft/chain.go)

## Transaction Flow Overview

Fabric separates transaction processing into three phases: proposal/endorsement, ordering, and validation/commit. This separation is implemented in code and is central to Fabric's architecture.

### Diagram: Transaction Flow and Code Entities

```

```

Sources:

* [core/endorser/endorser.go](https://github.com/hyperledger/fabric/blob/57e45d2e/core/endorser/endorser.go)
* [core/chaincode/chaincode_support.go](https://github.com/hyperledger/fabric/blob/57e45d2e/core/chaincode/chaincode_support.go)
* [core/chaincode/handler.go](https://github.com/hyperledger/fabric/blob/57e45d2e/core/chaincode/handler.go)
* [orderer/common/server/main.go](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/common/server/main.go)
* [orderer/consensus/etcdraft/chain.go](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/consensus/etcdraft/chain.go)
* [core/peer/peer.go](https://github.com/hyperledger/fabric/blob/57e45d2e/core/peer/peer.go)
* [core/ledger/ledgermgmt/ledgermgmt.go](https://github.com/hyperledger/fabric/blob/57e45d2e/core/ledger/ledgermgmt/ledgermgmt.go)

## Subsystems Overview

### Peer Node Internals

The peer node is the main process that hosts the ledger, chaincode execution, and network services. Its main code entry point is `core/peer/peer.go`.

#### Diagram: Peer Node Internal Structure (Code Entities)

```

```

Sources:

* [core/peer/peer.go](https://github.com/hyperledger/fabric/blob/57e45d2e/core/peer/peer.go)
* [core/endorser/endorser.go](https://github.com/hyperledger/fabric/blob/57e45d2e/core/endorser/endorser.go)
* [core/chaincode/chaincode_support.go](https://github.com/hyperledger/fabric/blob/57e45d2e/core/chaincode/chaincode_support.go)
* [core/chaincode/handler.go](https://github.com/hyperledger/fabric/blob/57e45d2e/core/chaincode/handler.go)
* [core/ledger/ledgermgmt/ledgermgmt.go](https://github.com/hyperledger/fabric/blob/57e45d2e/core/ledger/ledgermgmt/ledgermgmt.go)
* [core/ledger/kvledger/txmgmt/statedb/statecouchdb/statecouchdb.go](https://github.com/hyperledger/fabric/blob/57e45d2e/core/ledger/kvledger/txmgmt/statedb/statecouchdb/statecouchdb.go)
* [core/ledger/blkstorage/blockstore.go](https://github.com/hyperledger/fabric/blob/57e45d2e/core/ledger/blkstorage/blockstore.go)
* [gossip/service/service.go](https://github.com/hyperledger/fabric/blob/57e45d2e/gossip/service/service.go)

### Ordering Service and Consensus

The ordering service is responsible for establishing a total order of transactions and block creation. The main code entry points are `orderer/common/server/main.go` and `orderer/common/multichannel/registrar.go`. Consensus plugins such as Raft are implemented in `orderer/consensus/etcdraft/chain.go`.

#### Diagram: Orderer Node and Consensus (Code Entities)

```

```

Sources:

* [orderer/common/server/main.go](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/common/server/main.go)
* [orderer/common/multichannel/registrar.go](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/common/multichannel/registrar.go)
* [orderer/common/multichannel/chainsupport.go](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/common/multichannel/chainsupport.go)
* [orderer/consensus/etcdraft/chain.go](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/consensus/etcdraft/chain.go)
* [common/ledger/blockledger/file/file.go](https://github.com/hyperledger/fabric/blob/57e45d2e/common/ledger/blockledger/file/file.go)

### Ledger and State Database

The ledger subsystem maintains the blockchain and state. The main code entities are in `core/ledger/kvledger/` and `core/ledger/blkstorage/`.

#### Diagram: Ledger and State Database (Code Entities)

```

```

Sources:

* [core/ledger/ledgermgmt/ledgermgmt.go](https://github.com/hyperledger/fabric/blob/57e45d2e/core/ledger/ledgermgmt/ledgermgmt.go)
* [core/ledger/kvledger/kv_ledger.go](https://github.com/hyperledger/fabric/blob/57e45d2e/core/ledger/kvledger/kv_ledger.go)
* [core/ledger/blkstorage/blockstore.go](https://github.com/hyperledger/fabric/blob/57e45d2e/core/ledger/blkstorage/blockstore.go)
* [core/ledger/kvledger/txmgmt/statedb/statecouchdb/statecouchdb.go](https://github.com/hyperledger/fabric/blob/57e45d2e/core/ledger/kvledger/txmgmt/statedb/statecouchdb/statecouchdb.go)
* [core/ledger/kvledger/txmgmt/txmgr.go](https://github.com/hyperledger/fabric/blob/57e45d2e/core/ledger/kvledger/txmgmt/txmgr.go)

## Network Operation and Deployment

Hyperledger Fabric can be deployed and operated in various ways:

1. **Development Mode**: * Local deployment for development and testing * Often uses Docker Compose for orchestration * Test network provided in Fabric Samples for quick setup
2. **Production Deployment**: * Kubernetes-based deployments for production environments * HA configurations for ordering service * Multiple organizations with independent infrastructure * Certificate Authorities for identity management

### Diagram: Typical Network Deployment

```

```

Sources:

* [test_network.md](https://github.com/hyperledger/fabric/blob/57e45d2e/test_network.md)
* [build_network.rst](https://github.com/hyperledger/fabric/blob/57e45d2e/build_network.rst)
* [channel_update_tutorial.rst](https://github.com/hyperledger/fabric/blob/57e45d2e/channel_update_tutorial.rst)

## Conclusion

Hyperledger Fabric provides a modular, scalable blockchain platform for enterprise applications. Its unique architecture separates the transaction flow into distinct phases of execution, ordering, and validation, allowing for parallel processing and improved performance. The platform's support for channels, private data collections, and pluggable consensus mechanisms provides flexibility for various enterprise use cases.

Sources:

* [docs/source/index.rst](https://github.com/hyperledger/fabric/blob/57e45d2e/docs/source/index.rst)
* [docs/source/getting_started.rst](https://github.com/hyperledger/fabric/blob/57e45d2e/docs/source/getting_started.rst)