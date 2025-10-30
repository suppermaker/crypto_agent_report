# Network Configuration and Management

> **Relevant source files**
> * [discovery/test/testdata/configtx.yaml](https://github.com/hyperledger/fabric/blob/57e45d2e/discovery/test/testdata/configtx.yaml)
> * [gossip/protoext/receivedmessage.go](https://github.com/hyperledger/fabric/blob/57e45d2e/gossip/protoext/receivedmessage.go)
> * [integration/devmode/devmode_test.go](https://github.com/hyperledger/fabric/blob/57e45d2e/integration/devmode/devmode_test.go)
> * [integration/discovery/discovery_test.go](https://github.com/hyperledger/fabric/blob/57e45d2e/integration/discovery/discovery_test.go)
> * [integration/e2e/acl_test.go](https://github.com/hyperledger/fabric/blob/57e45d2e/integration/e2e/acl_test.go)
> * [integration/e2e/e2e_test.go](https://github.com/hyperledger/fabric/blob/57e45d2e/integration/e2e/e2e_test.go)
> * [integration/gossip/gossip_test.go](https://github.com/hyperledger/fabric/blob/57e45d2e/integration/gossip/gossip_test.go)
> * [integration/idemix/idemix_test.go](https://github.com/hyperledger/fabric/blob/57e45d2e/integration/idemix/idemix_test.go)
> * [integration/lifecycle/interop_test.go](https://github.com/hyperledger/fabric/blob/57e45d2e/integration/lifecycle/interop_test.go)
> * [integration/lifecycle/lifecycle_suite_test.go](https://github.com/hyperledger/fabric/blob/57e45d2e/integration/lifecycle/lifecycle_suite_test.go)
> * [integration/lifecycle/lifecycle_test.go](https://github.com/hyperledger/fabric/blob/57e45d2e/integration/lifecycle/lifecycle_test.go)
> * [integration/msp/msp_test.go](https://github.com/hyperledger/fabric/blob/57e45d2e/integration/msp/msp_test.go)
> * [integration/nwo/channel_participation.go](https://github.com/hyperledger/fabric/blob/57e45d2e/integration/nwo/channel_participation.go)
> * [integration/nwo/commands/peer.go](https://github.com/hyperledger/fabric/blob/57e45d2e/integration/nwo/commands/peer.go)
> * [integration/nwo/configblock.go](https://github.com/hyperledger/fabric/blob/57e45d2e/integration/nwo/configblock.go)
> * [integration/nwo/deploy.go](https://github.com/hyperledger/fabric/blob/57e45d2e/integration/nwo/deploy.go)
> * [integration/nwo/fabricconfig/orderer.go](https://github.com/hyperledger/fabric/blob/57e45d2e/integration/nwo/fabricconfig/orderer.go)
> * [integration/nwo/network.go](https://github.com/hyperledger/fabric/blob/57e45d2e/integration/nwo/network.go)
> * [integration/nwo/network_test.go](https://github.com/hyperledger/fabric/blob/57e45d2e/integration/nwo/network_test.go)
> * [integration/nwo/standard_networks.go](https://github.com/hyperledger/fabric/blob/57e45d2e/integration/nwo/standard_networks.go)
> * [integration/ordererclient/envelope_creator.go](https://github.com/hyperledger/fabric/blob/57e45d2e/integration/ordererclient/envelope_creator.go)
> * [integration/ordererclient/orderer_client.go](https://github.com/hyperledger/fabric/blob/57e45d2e/integration/ordererclient/orderer_client.go)
> * [integration/pluggable/pluggable_test.go](https://github.com/hyperledger/fabric/blob/57e45d2e/integration/pluggable/pluggable_test.go)
> * [integration/pvtdata/pvtdata_test.go](https://github.com/hyperledger/fabric/blob/57e45d2e/integration/pvtdata/pvtdata_test.go)
> * [integration/pvtdatapurge/data_purge_test.go](https://github.com/hyperledger/fabric/blob/57e45d2e/integration/pvtdatapurge/data_purge_test.go)
> * [integration/raft/cft_test.go](https://github.com/hyperledger/fabric/blob/57e45d2e/integration/raft/cft_test.go)
> * [integration/raft/client.go](https://github.com/hyperledger/fabric/blob/57e45d2e/integration/raft/client.go)
> * [integration/raft/config_test.go](https://github.com/hyperledger/fabric/blob/57e45d2e/integration/raft/config_test.go)
> * [integration/raft/migration_test.go](https://github.com/hyperledger/fabric/blob/57e45d2e/integration/raft/migration_test.go)
> * [integration/sbe/sbe_test.go](https://github.com/hyperledger/fabric/blob/57e45d2e/integration/sbe/sbe_test.go)
> * [integration/smartbft/mock_orderer.go](https://github.com/hyperledger/fabric/blob/57e45d2e/integration/smartbft/mock_orderer.go)
> * [integration/smartbft/smartbft_block_deliverer_test.go](https://github.com/hyperledger/fabric/blob/57e45d2e/integration/smartbft/smartbft_block_deliverer_test.go)
> * [integration/smartbft/smartbft_test.go](https://github.com/hyperledger/fabric/blob/57e45d2e/integration/smartbft/smartbft_test.go)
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
> * [orderer/consensus/smartbft/testdata/configtx.yaml](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/consensus/smartbft/testdata/configtx.yaml)
> * [orderer/mocks/common/blockcutter/blockcutter.go](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/mocks/common/blockcutter/blockcutter.go)
> * [orderer/mocks/common/multichannel/multichannel.go](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/mocks/common/multichannel/multichannel.go)
> * [sampleconfig/orderer.yaml](https://github.com/hyperledger/fabric/blob/57e45d2e/sampleconfig/orderer.yaml)

This section covers the configuration, deployment, and operational management of Hyperledger Fabric networks. It encompasses the configuration system (page 3.1), channel management (page 3.2), and general operational procedures for maintaining a production Fabric network.

## Overview

A Hyperledger Fabric network consists of multiple organizations, each operating peer nodes, with a shared ordering service managing transaction ordering and block distribution. Network configuration and management involves:

1. **Configuration System** - Static configuration files and runtime parameters that control component behavior
2. **Channel Management** - Dynamic channel operations including creation, updates, and reconfiguration
3. **Network Topology** - Deployment patterns and organizational structure
4. **Operational Procedures** - Day-to-day management tasks

### Network Architecture Overview

```mermaid
flowchart TD

Peer1["Peer0.Org1"]
Admin1["Admin/CLI"]
Peer2["Peer0.Org2"]
Admin2["Admin/CLI"]
Orderer1["Orderer1"]
Orderer2["Orderer2"]
Orderer3["Orderer3"]
CoreYAML["core.yaml"]
OrdererYAML["orderer.yaml"]
ConfigTxYAML["configtx.yaml"]

CoreYAML --> Peer1
CoreYAML --> Peer2
OrdererYAML --> Orderer1
OrdererYAML --> Orderer2
OrdererYAML --> Orderer3
ConfigTxYAML --> Admin1
Admin1 --> Orderer1
Admin2 --> Orderer1
Peer1 --> Peer2

subgraph subGraph3 ["Configuration Files"]
    CoreYAML
    OrdererYAML
    ConfigTxYAML
end

subgraph subGraph2 ["Ordering Service"]
    Orderer1
    Orderer2
    Orderer3
    Orderer1 --> Orderer2
    Orderer2 --> Orderer3
end

subgraph subGraph1 ["Organization 2"]
    Peer2
    Admin2
end

subgraph subGraph0 ["Organization 1"]
    Peer1
    Admin1
end
```

Sources:

* [integration/nwo/network.go L146-L179](https://github.com/hyperledger/fabric/blob/57e45d2e/integration/nwo/network.go#L146-L179)
* [orderer/common/multichannel/registrar.go L47-L69](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/common/multichannel/registrar.go#L47-L69)

## Configuration System

The configuration system defines how Fabric components are initialized and operate. This includes static configuration files, environment variables, and runtime parameters. For detailed information about the configuration system, see page 3.1 Configuration System.

### Key Configuration Files

| File | Component | Purpose |
| --- | --- | --- |
| `core.yaml` | Peer | Peer behavior, gossip, ledger, chaincode settings |
| `orderer.yaml` | Orderer | Ordering service settings, consensus, clustering |
| `configtx.yaml` | CLI Tools | Template for channel configuration generation |

### Configuration Loading Hierarchy

Fabric uses a hierarchical configuration loading mechanism:

1. **Default Values** - Built into the binary
2. **Configuration Files** - Located in `FABRIC_CFG_PATH`
3. **Environment Variables** - Override file-based settings

```mermaid
flowchart TD

Defaults["Default Values"]
ConfigFiles["Configuration Files"]
EnvVars["Environment Variables"]
Runtime["Runtime Configuration"]
FABRIC_CFG_PATH["FABRIC_CFG_PATH"]

Defaults --> ConfigFiles
ConfigFiles --> EnvVars
EnvVars --> Runtime
FABRIC_CFG_PATH --> ConfigFiles
```

Sources:

* [sampleconfig/core.yaml L1-L10](https://github.com/hyperledger/fabric/blob/57e45d2e/sampleconfig/core.yaml#L1-L10)
* [sampleconfig/orderer.yaml L1-L10](https://github.com/hyperledger/fabric/blob/57e45d2e/sampleconfig/orderer.yaml#L1-L10)
* [orderer/common/localconfig/config.go L20-L32](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/common/localconfig/config.go#L20-L32)
* [orderer/common/server/main.go L78-L82](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/common/server/main.go#L78-L82)

## Network Topology and Deployment

A Fabric network consists of multiple organizations, each running their own peer nodes, with a shared ordering service. The network topology is defined through configuration and cryptographic material.

### Network Bootstrap Process

The network bootstrap process involves several steps, handled by the `Network` structure in the integration testing framework:

```mermaid
sequenceDiagram
  participant Network Admin
  participant configtxgen
  participant cryptogen
  participant Orderer Nodes
  participant Peer Nodes

  Network Admin->>configtxgen: GenerateConfigTree()
  configtxgen->>configtxgen: Generate configtx.yaml
  Network Admin->>cryptogen: core.yaml, orderer.yaml
  cryptogen->>cryptogen: Bootstrap()
  Network Admin->>configtxgen: Generate crypto materials
  configtxgen->>configtxgen: (certs, keys, MSPs)
  Network Admin->>Orderer Nodes: Generate genesis blocks
  Orderer Nodes->>Orderer Nodes: for channels
  Network Admin->>Peer Nodes: Create channel blocks
  Peer Nodes->>Peer Nodes: Start orderers
```

Sources:

* [integration/nwo/network.go L750-L800](https://github.com/hyperledger/fabric/blob/57e45d2e/integration/nwo/network.go#L750-L800)
* [integration/nwo/network.go L774-L800](https://github.com/hyperledger/fabric/blob/57e45d2e/integration/nwo/network.go#L774-L800)

### Multi-Organization Network Structure

```mermaid
flowchart TD

Peer1_0["peer0.org1"]
Peer1_1["peer1.org1"]
MSP1["Org1 MSP"]
Peer2_0["peer0.org2"]
Peer2_1["peer1.org2"]
MSP2["Org2 MSP"]
Orderer1["orderer1"]
Orderer2["orderer2"]
Orderer3["orderer3"]
MSPOrd["Orderer MSP"]
ChannelConfig["Channel Configuration"]
Ledger["Distributed Ledger"]

Peer1_0 --> ChannelConfig
Peer1_1 --> ChannelConfig
Peer2_0 --> ChannelConfig
Peer2_1 --> ChannelConfig
Orderer1 --> Ledger
Orderer2 --> Ledger
Orderer3 --> Ledger

subgraph subGraph3 ["Channel: testchannel"]
    ChannelConfig
    Ledger
end

subgraph OrdererOrg ["OrdererOrg"]
    Orderer1
    Orderer2
    Orderer3
    MSPOrd
    MSPOrd --> Orderer1
    MSPOrd --> Orderer2
    MSPOrd --> Orderer3
end

subgraph Org2 ["Org2"]
    Peer2_0
    Peer2_1
    MSP2
    MSP2 --> Peer2_0
    MSP2 --> Peer2_1
end

subgraph Org1 ["Org1"]
    Peer1_0
    Peer1_1
    MSP1
    MSP1 --> Peer1_0
    MSP1 --> Peer1_1
end
```

Sources:

* [integration/nwo/network.go L63-L90](https://github.com/hyperledger/fabric/blob/57e45d2e/integration/nwo/network.go#L63-L90)
* [integration/nwo/network.go L168-L173](https://github.com/hyperledger/fabric/blob/57e45d2e/integration/nwo/network.go#L168-L173)

## Channel Management

Channels are the primary mechanism for data isolation in Fabric. Each channel maintains its own ledger and membership. For detailed information about channel operations, see page 3.2 Channel Management.

### Channel Participation API

Modern Fabric uses the Channel Participation API for channel management, replacing the legacy system channel approach. Orderers use the `Registrar` to manage multiple channels:

```mermaid
flowchart TD

Registrar["multichannel.Registrar"]
Chains["chains map[string]*ChainSupport"]
Followers["followers map[string]*follower.Chain"]
JoinBlockRepo["joinBlockFileRepo *filerepo.Repo"]
Join["JoinChannel"]
List["ListChannels"]
Remove["RemoveChannel"]
Chain1["Channel1 Chain"]
Chain2["Channel2 Chain"]
Follower1["Channel3 Follower"]

Join --> JoinBlockRepo
Chains --> Chain1
Chains --> Chain2
Followers --> Follower1
List --> Registrar
Remove --> Registrar

subgraph subGraph2 ["Consensus Chains"]
    Chain1
    Chain2
    Follower1
end

subgraph subGraph1 ["Channel Operations"]
    Join
    List
    Remove
end

subgraph subGraph0 ["Orderer Registrar"]
    Registrar
    Chains
    Followers
    JoinBlockRepo
    JoinBlockRepo --> Registrar
    Registrar --> Chains
    Registrar --> Followers
end
```

Sources:

* [orderer/common/multichannel/registrar.go L47-L69](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/common/multichannel/registrar.go#L47-L69)
* [orderer/common/multichannel/registrar.go L125-L136](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/common/multichannel/registrar.go#L125-L136)
* [orderer/common/server/main.go L185-L194](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/common/server/main.go#L185-L194)

### Channel Lifecycle

The typical channel lifecycle includes:

1. **Creation** - Generate channel genesis block using `configtxgen`
2. **Join** - Orderers join via Channel Participation API
3. **Peer Join** - Peers join and fetch blocks from orderers
4. **Configuration Updates** - Dynamic updates to channel configuration
5. **Removal** - Optional channel removal when no longer needed

```mermaid
sequenceDiagram
  participant Admin
  participant configtxgen
  participant Orderer
  participant Peer

  Admin->>configtxgen: Generate genesis block
  configtxgen-->>Admin: channel.block
  Admin->>Orderer: POST /participation/v1/channels
  note over Orderer: Join channel using genesis block
  Orderer-->>Admin: Channel joined
  Admin->>Peer: peer channel join -b channel.block
  Peer->>Orderer: Fetch blocks
  Orderer-->>Peer: Stream blocks
  Peer-->>Admin: Channel joined
  Admin->>Peer: peer channel update
  Peer->>Orderer: Submit config update
  Orderer->>Orderer: Process & order update
  Orderer-->>Peer: Distribute updated config
```

Sources:

* [integration/nwo/network.go L984-L1007](https://github.com/hyperledger/fabric/blob/57e45d2e/integration/nwo/network.go#L984-L1007)
* [integration/nwo/network.go L1139-L1180](https://github.com/hyperledger/fabric/blob/57e45d2e/integration/nwo/network.go#L1139-L1180)

## Operational Procedures

### Network Initialization

The `Network` structure provides methods for initializing and managing test networks, which can be adapted for production use:

| Method | Purpose | File Reference |
| --- | --- | --- |
| `GenerateConfigTree()` | Generate all configuration files | [integration/nwo/network.go L750-L759](https://github.com/hyperledger/fabric/blob/57e45d2e/integration/nwo/network.go#L750-L759) |
| `Bootstrap()` | Generate crypto materials and genesis blocks | [integration/nwo/network.go L774-L800](https://github.com/hyperledger/fabric/blob/57e45d2e/integration/nwo/network.go#L774-L800) |
| `CreateAndJoinChannel()` | Create and join a channel | [integration/nwo/network.go L995-L1007](https://github.com/hyperledger/fabric/blob/57e45d2e/integration/nwo/network.go#L995-L1007) |

### Runtime Operations

Key operational tasks include:

1. **Starting Components** - Launch orderers and peers with proper configuration
2. **Monitoring** - Use operations endpoints and metrics
3. **Configuration Updates** - Apply dynamic configuration changes
4. **Certificate Management** - Handle certificate expiration and rotation
5. **Scaling** - Add or remove peers and orderers

### Component Initialization Flow

```mermaid
flowchart TD

Start["Component Start"]
LoadConfig["Load Configuration"]
InitCrypto["Initialize BCCSP & MSP"]
InitGRPC["Initialize gRPC Server"]
InitLedger["Initialize Ledger"]
InitConsensus["Initialize Consensus<br>(Orderer only)"]
StartServices["Start Services"]
Ready["Component Ready"]

Start --> LoadConfig
LoadConfig --> InitCrypto
InitCrypto --> InitGRPC
InitGRPC --> InitLedger
InitLedger --> InitConsensus
InitConsensus --> StartServices
StartServices --> Ready
```

Sources:

* [orderer/common/server/main.go L68-L239](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/common/server/main.go#L68-L239)
* [internal/peer/node/start.go](https://github.com/hyperledger/fabric/blob/57e45d2e/internal/peer/node/start.go)  (referenced in context)

## Security Considerations

Network configuration must address several security aspects:

1. **TLS/mTLS** - Encrypt all network communication
2. **MSP Configuration** - Properly configure membership service providers
3. **Access Control** - Define policies for channel and chaincode access
4. **Certificate Rotation** - Plan for certificate lifecycle management
5. **Private Data** - Configure collections for sensitive data isolation

### TLS Certificate Management

```mermaid
flowchart TD

RootCA["Root CA"]
IntermediateCA["Intermediate CA"]
TLSCert["TLS Certificates"]
SignCert["Signing Certificates"]
OrdererConfig["orderer.yaml<br>General.TLS"]
PeerConfig["core.yaml<br>peer.tls"]
ClusterConfig["Cluster TLS"]

TLSCert --> OrdererConfig
TLSCert --> PeerConfig
TLSCert --> ClusterConfig

subgraph subGraph1 ["Component Configuration"]
    OrdererConfig
    PeerConfig
    ClusterConfig
end

subgraph subGraph0 ["Certificate Hierarchy"]
    RootCA
    IntermediateCA
    TLSCert
    SignCert
    RootCA --> IntermediateCA
    IntermediateCA --> TLSCert
    IntermediateCA --> SignCert
end
```

Sources:

* [sampleconfig/orderer.yaml L21-L41](https://github.com/hyperledger/fabric/blob/57e45d2e/sampleconfig/orderer.yaml#L21-L41)
* [orderer/common/server/main.go L478-L560](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/common/server/main.go#L478-L560)
* [orderer/common/server/main.go L684-L789](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/common/server/main.go#L684-L789)

## Configuration Best Practices

1. **Security**: * Always enable TLS in production environments * Use mutual TLS for sensitive communications * Properly manage certificates and private keys
2. **Performance**: * Adjust batch size and timeout settings based on transaction patterns * Configure state database type (LevelDB/CouchDB) based on query needs * Set appropriate resource limits for chaincode execution
3. **High Availability**: * Deploy multiple peers per organization * Use Raft consensus with at least 3-5 orderers for fault tolerance * Configure gossip properly for data dissemination
4. **Monitoring**: * Enable metrics collection for operational visibility * Set up operational endpoints with appropriate security

Sources:

* [sampleconfig/core.yaml](https://github.com/hyperledger/fabric/blob/57e45d2e/sampleconfig/core.yaml)
* [sampleconfig/orderer.yaml](https://github.com/hyperledger/fabric/blob/57e45d2e/sampleconfig/orderer.yaml)
* [sampleconfig/configtx.yaml](https://github.com/hyperledger/fabric/blob/57e45d2e/sampleconfig/configtx.yaml)

## Configuration File Locations

The default locations for configuration files are:

1. The path specified by the `FABRIC_CFG_PATH` environment variable
2. Current working directory
3. `/etc/hyperledger/fabric`

For development environments, configuration files are typically found in the `fabric-samples/config` directory.

Sources:

* [common/viperutil/config_util.go L31-L39](https://github.com/hyperledger/fabric/blob/57e45d2e/common/viperutil/config_util.go#L31-L39)

## Summary

Proper network configuration is critical for a secure, performant Fabric network. Key considerations include:

* Using the appropriate consensus mechanism
* Configuring TLS security
* Setting up organizations and MSPs
* Defining proper policies
* Tuning performance parameters

By understanding the various configuration files and their settings, network administrators can create robust and efficient Fabric networks.