# Configuration System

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

This page documents the configuration system in Hyperledger Fabric, including the structure and loading of configuration files, runtime configuration objects, and the mechanisms for overriding configuration values. It covers both peer and orderer node configuration, and how these settings are mapped into code at runtime.

For information about channel configuration and dynamic updates, see page [3.2].

## Configuration Loading and Override Mechanism

Hyperledger Fabric uses the Viper library, with custom extensions, to load configuration files and environment variables. The configuration system is responsible for:

* Locating and loading configuration files (`core.yaml`, `orderer.yaml`)
* Parsing and unmarshaling configuration into Go structs
* Applying environment variable overrides
* Providing runtime access to configuration values

### Configuration File Search Order

When a Fabric process starts, it searches for configuration files in the following order:

1. The directory specified by the `FABRIC_CFG_PATH` environment variable
2. The current working directory (`.`)
3. `/etc/hyperledger/fabric`

If a configuration file is not found in the first location, the search continues to the next.

### Configuration Loading Flow

**Diagram: Configuration File Loading and Override**

```

```

* The `viperutil.ReadInConfig()` function loads the YAML file.
* The `EnhancedExactUnmarshal()` function unmarshals YAML into Go structs, applying environment variable overrides.
* The resulting configuration is cached in memory for fast access.

**Key Code Entities:**

| Code Symbol | Description | File |
| --- | --- | --- |
| `viperutil.ReadInConfig()` | Loads configuration file | [common/viperutil/config_util.go L79-L136](https://github.com/hyperledger/fabric/blob/57e45d2e/common/viperutil/config_util.go#L79-L136) |
| `EnhancedExactUnmarshal()` | Unmarshals YAML with env overrides | [common/viperutil/config_util.go L139-L147](https://github.com/hyperledger/fabric/blob/57e45d2e/common/viperutil/config_util.go#L139-L147) |
| `peer.GlobalConfig()` | Loads peer config into `Config` struct | [core/peer/config.go L222-L335](https://github.com/hyperledger/fabric/blob/57e45d2e/core/peer/config.go#L222-L335) |
| `localconfig.Load()` | Loads orderer config into `TopLevel` struct | [orderer/common/localconfig/config.go L226-L282](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/common/localconfig/config.go#L226-L282) |

Sources: [common/viperutil/config_util.go L79-L147](https://github.com/hyperledger/fabric/blob/57e45d2e/common/viperutil/config_util.go#L79-L147)

 [core/peer/config.go L222-L335](https://github.com/hyperledger/fabric/blob/57e45d2e/core/peer/config.go#L222-L335)

 [orderer/common/localconfig/config.go L226-L282](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/common/localconfig/config.go#L226-L282)

### Environment Variable Overrides

Configuration values can be overridden at runtime using environment variables. This allows for deployment-specific customization without editing configuration files.

**Naming Convention:**

* For `core.yaml`: `CORE_<SECTION>_<SUBSECTION>_<KEY>`
* For `orderer.yaml`: `ORDERER_<SECTION>_<SUBSECTION>_<KEY>`

Periods (`.`) in keys are replaced by underscores (`_`). All variable names must be uppercase.

**Example:**

To override `peer.listenAddress` in `core.yaml`:

```
CORE_PEER_LISTENADDRESS=0.0.0.0:9051
```

**Diagram: Environment Variable Override Path**

```

```

Sources: [common/viperutil/config_util.go L139-L147](https://github.com/hyperledger/fabric/blob/57e45d2e/common/viperutil/config_util.go#L139-L147)

 [orderer/common/server/main_test.go L87-L92](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/common/server/main_test.go#L87-L92)

## Peer Node Configuration (core.yaml)

The `core.yaml` file defines the configuration for peer nodes. It controls networking, chaincode execution, ledger storage, gossip, and more.

### Structure Overview

**Diagram: `core.yaml` Structure and Code Mapping**

```

```

* The `peer.Config` struct in [core/peer/config.go L51-L221](https://github.com/hyperledger/fabric/blob/57e45d2e/core/peer/config.go#L51-L221)  is the main in-memory representation.
* Each section in `core.yaml` maps to a field in this struct.

Sources: [sampleconfig/core.yaml L11-L819](https://github.com/hyperledger/fabric/blob/57e45d2e/sampleconfig/core.yaml#L11-L819)

 [core/peer/config.go L51-L221](https://github.com/hyperledger/fabric/blob/57e45d2e/core/peer/config.go#L51-L221)

### Key Peer Configuration Settings

The `peer` section in `core.yaml` configures the main peer node parameters.

| Setting | Description | Default |
| --- | --- | --- |
| `peer.id` | Peer instance name | jdoe |
| `peer.networkId` | Network identifier for resource naming | dev |
| `peer.listenAddress` | Address to listen for peer services | 0.0.0.0:7051 |
| `peer.chaincodeListenAddress` | Address for chaincode connections | (derived) |
| `peer.chaincodeAddress` | Address for chaincode to connect to peer | (derived) |
| `peer.address` | Advertised endpoint to other peers | (auto-detect or set) |
| `peer.addressAutoDetect` | Enable address auto-detection | false |
| `peer.localMspId` | Local MSP ID | SampleOrg |
| `peer.mspConfigPath` | Path to MSP config | msp |
| `peer.fileSystemPath` | Data storage path | /var/hyperledger/production |

**Mapping to Code:**

* These fields are loaded into the `peer.Config` struct ([core/peer/config.go L51-L221](https://github.com/hyperledger/fabric/blob/57e45d2e/core/peer/config.go#L51-L221) ).
* Accessed via `peer.GlobalConfig()` ([core/peer/config.go L224-L235](https://github.com/hyperledger/fabric/blob/57e45d2e/core/peer/config.go#L224-L235) ).

Sources: [sampleconfig/core.yaml L11-L67](https://github.com/hyperledger/fabric/blob/57e45d2e/sampleconfig/core.yaml#L11-L67)

 [core/peer/config.go L51-L221](https://github.com/hyperledger/fabric/blob/57e45d2e/core/peer/config.go#L51-L221)

### Gossip Configuration

The `peer.gossip` section configures the peer-to-peer gossip protocol for block and state dissemination.

| Setting | Description | Default |
| --- | --- | --- |
| `peer.gossip.bootstrap` | Initial peer endpoints for gossip | 127.0.0.1:7051 |
| `peer.gossip.useLeaderElection` | Enable leader election for delivery | false |
| `peer.gossip.orgLeader` | Set this peer as org leader | true |
| `peer.gossip.endpoint` | Internal endpoint for org peers | (empty) |
| `peer.gossip.externalEndpoint` | Endpoint for cross-org peers | (empty) |
| `peer.gossip.state.enabled` | Enable state transfer | false |

**Code Mapping:**

* Loaded into `peer.Config.Gossip` ([core/peer/config.go L51-L221](https://github.com/hyperledger/fabric/blob/57e45d2e/core/peer/config.go#L51-L221) ).
* Used by gossip service initialization ([internal/peer/node/start.go L299-L477](https://github.com/hyperledger/fabric/blob/57e45d2e/internal/peer/node/start.go#L299-L477) ).

Sources: [sampleconfig/core.yaml L94-L267](https://github.com/hyperledger/fabric/blob/57e45d2e/sampleconfig/core.yaml#L94-L267)

 [core/peer/config.go L51-L221](https://github.com/hyperledger/fabric/blob/57e45d2e/core/peer/config.go#L51-L221)

### Chaincode Configuration

The `chaincode` section configures the chaincode execution environment and system chaincodes.

| Setting | Description | Default |
| --- | --- | --- |
| `chaincode.mode` | Chaincode execution mode (`dev` or `net`) | net |
| `chaincode.installTimeout` | Timeout for install | 300s |
| `chaincode.startupTimeout` | Timeout for startup | 300s |
| `chaincode.executeTimeout` | Timeout for invoke/init | 30s |
| `chaincode.externalBuilders` | List of external builders | [] |
| `chaincode.system` | Enabled system chaincodes | _lifecycle, cscc, lscc, qscc |

**Code Mapping:**

* Loaded into `peer.Config.Chaincode` ([core/peer/config.go L51-L221](https://github.com/hyperledger/fabric/blob/57e45d2e/core/peer/config.go#L51-L221) ).
* Used by chaincode support initialization ([internal/peer/node/start.go L545-L700](https://github.com/hyperledger/fabric/blob/57e45d2e/internal/peer/node/start.go#L545-L700) ).

Sources: [sampleconfig/core.yaml L567-L671](https://github.com/hyperledger/fabric/blob/57e45d2e/sampleconfig/core.yaml#L567-L671)

 [core/peer/config.go L51-L221](https://github.com/hyperledger/fabric/blob/57e45d2e/core/peer/config.go#L51-L221)

### Ledger Configuration

The `ledger` section configures the peer's ledger, state database, and private data store.

| Setting | Description | Default |
| --- | --- | --- |
| `ledger.state.stateDatabase` | World state DB type | goleveldb |
| `ledger.state.couchDBConfig` | CouchDB settings | (various) |
| `ledger.history.enableHistoryDatabase` | Enable history DB | true |
| `ledger.pvtdataStore.purgeInterval` | Private data purge interval | 100 |

**Code Mapping:**

* Loaded into `peer.Config.Ledger` ([core/peer/config.go L51-L221](https://github.com/hyperledger/fabric/blob/57e45d2e/core/peer/config.go#L51-L221) ).
* Used by ledger manager initialization ([internal/peer/node/start.go L445-L458](https://github.com/hyperledger/fabric/blob/57e45d2e/internal/peer/node/start.go#L445-L458) ).

Sources: [sampleconfig/core.yaml L680-L757](https://github.com/hyperledger/fabric/blob/57e45d2e/sampleconfig/core.yaml#L680-L757)

 [core/peer/config.go L51-L221](https://github.com/hyperledger/fabric/blob/57e45d2e/core/peer/config.go#L51-L221)

## Orderer Node Configuration (orderer.yaml)

The `orderer.yaml` file configures ordering service nodes, including network, TLS, clustering, consensus, and channel participation.

### Structure Overview

**Diagram: `orderer.yaml` Structure and Code Mapping**

```

```

* The `localconfig.TopLevel` struct in [orderer/common/localconfig/config.go L22-L32](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/common/localconfig/config.go#L22-L32)  is the main in-memory representation.
* Each section in `orderer.yaml` maps to a field in this struct.

Sources: [sampleconfig/orderer.yaml L14-L339](https://github.com/hyperledger/fabric/blob/57e45d2e/sampleconfig/orderer.yaml#L14-L339)

 [orderer/common/localconfig/config.go L22-L32](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/common/localconfig/config.go#L22-L32)

### Key Orderer Configuration Settings

The `General` section in `orderer.yaml` configures the main orderer node parameters.

| Setting | Description | Default |
| --- | --- | --- |
| `General.ListenAddress` | Address to listen for orderer services | 127.0.0.1 |
| `General.ListenPort` | Port for orderer services | 7050 |
| `General.BootstrapMethod` | Bootstrapping method | none |
| `General.LocalMSPDir` | Path to MSP config | msp |
| `General.LocalMSPID` | Local MSP ID | SampleOrg |
| `General.TLS.Enabled` | Enable TLS | false |
| `General.TLS.PrivateKey` | TLS private key path | tls/server.key |
| `General.TLS.Certificate` | TLS certificate path | tls/server.crt |
| `General.Authentication.TimeWindow` | Message time window | 15m |

**Code Mapping:**

* Loaded into `localconfig.TopLevel.General` ([orderer/common/localconfig/config.go L35-L55](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/common/localconfig/config.go#L35-L55) ).
* Accessed via `localconfig.Load()` ([orderer/common/localconfig/config.go L226-L282](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/common/localconfig/config.go#L226-L282) ).

Sources: [sampleconfig/orderer.yaml L14-L86](https://github.com/hyperledger/fabric/blob/57e45d2e/sampleconfig/orderer.yaml#L14-L86)

 [orderer/common/localconfig/config.go L35-L55](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/common/localconfig/config.go#L35-L55)

### Cluster Configuration

The `General.Cluster` section configures inter-orderer communication for Raft/BFT consensus.

| Setting | Description | Default |
| --- | --- | --- |
| `General.Cluster.ListenAddress` | Cluster listener address | (empty) |
| `General.Cluster.ListenPort` | Cluster listener port | (empty) |
| `General.Cluster.ServerCertificate` | TLS cert for cluster server | (empty) |
| `General.Cluster.ServerPrivateKey` | TLS key for cluster server | (empty) |
| `General.Cluster.ClientCertificate` | TLS cert for cluster client | (empty) |
| `General.Cluster.ClientPrivateKey` | TLS key for cluster client | (empty) |
| `General.Cluster.RootCAs` | Root CAs for cluster | (empty) |

**Code Mapping:**

* Loaded into `localconfig.TopLevel.General.Cluster` ([orderer/common/localconfig/config.go L57-L85](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/common/localconfig/config.go#L57-L85) ).

Sources: [sampleconfig/orderer.yaml L86-L128](https://github.com/hyperledger/fabric/blob/57e45d2e/sampleconfig/orderer.yaml#L86-L128)

 [orderer/common/localconfig/config.go L57-L85](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/common/localconfig/config.go#L57-L85)

### Channel Participation

The `ChannelParticipation` section enables the channel participation API for dynamic channel join/leave.

| Setting | Description | Default |
| --- | --- | --- |
| `ChannelParticipation.Enabled` | Enable channel participation API | true |
| `ChannelParticipation.MaxRequestBodySize` | Max request body size | 1 MB |

**Code Mapping:**

* Loaded into `localconfig.TopLevel.ChannelParticipation` ([orderer/common/localconfig/config.go L30-L31](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/common/localconfig/config.go#L30-L31) ).

Sources: [sampleconfig/orderer.yaml L313-L318](https://github.com/hyperledger/fabric/blob/57e45d2e/sampleconfig/orderer.yaml#L313-L318)

 [orderer/common/localconfig/config.go L30-L31](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/common/localconfig/config.go#L30-L31)

### Consensus Configuration

The `Consensus` section contains plugin-specific settings for Raft or BFT.

| Setting | Description | Default |
| --- | --- | --- |
| `Consensus.WALDir` | Write-ahead log directory (etcd/raft) | /var/hyperledger/production/orderer/etcdraft/wal |
| `Consensus.SnapDir` | Snapshot directory (etcd/raft) | /var/hyperledger/production/orderer/etcdraft/snapshot |

**Code Mapping:**

* Loaded into `localconfig.TopLevel.Consensus` ([orderer/common/localconfig/config.go L27-L28](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/common/localconfig/config.go#L27-L28) ).

Sources: [sampleconfig/orderer.yaml L320-L339](https://github.com/hyperledger/fabric/blob/57e45d2e/sampleconfig/orderer.yaml#L320-L339)

 [orderer/common/localconfig/config.go L27-L28](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/common/localconfig/config.go#L27-L28)

## Channel Configuration (configtx.yaml)

The `configtx.yaml` file is used by the `configtxgen` tool to generate channel configuration transactions and genesis blocks. It defines organizations, policies, capabilities, and channel profiles.

### Structure Overview

**Diagram: `configtx.yaml` Structure**

```

```

* Used only at channel creation or update time, not at peer/orderer runtime.

Sources: [sampleconfig/configtx.yaml L16-L649](https://github.com/hyperledger/fabric/blob/57e45d2e/sampleconfig/configtx.yaml#L16-L649)

### Organizations

The `Organizations` section defines the organizations participating in the network:

| Setting | Description | Example |
| --- | --- | --- |
| `Name` | Organization name | SampleOrg |
| `ID` | Organization MSP ID | SampleOrg |
| `MSPDir` | Path to MSP configuration | msp |
| `Policies` | Map of policy definitions | Readers, Writers, Admins, Endorsement |
| `OrdererEndpoints` | List of orderer endpoints | 127.0.0.1:7050 |

Sources: [sampleconfig/configtx.yaml L24-L74](https://github.com/hyperledger/fabric/blob/57e45d2e/sampleconfig/configtx.yaml#L24-L74)

### Capabilities

The `Capabilities` section defines the required fabric capabilities:

| Setting | Description | Example |
| --- | --- | --- |
| `Channel` | Channel-level capabilities | V3_0: true |
| `Orderer` | Orderer-level capabilities | V2_0: true |
| `Application` | Application-level capabilities | V2_5: true |

Sources: [sampleconfig/configtx.yaml L95-L127](https://github.com/hyperledger/fabric/blob/57e45d2e/sampleconfig/configtx.yaml#L95-L127)

### Orderer Configuration

The `Orderer` section configures orderer parameters for the channel:

| Setting | Description | Default |
| --- | --- | --- |
| `OrdererType` | Type of ordering service | etcdraft |
| `Addresses` | List of orderer addresses | [] |
| `BatchTimeout` | Time to wait before creating a batch | 2s |
| `BatchSize.MaxMessageCount` | Maximum messages per block | 500 |
| `BatchSize.AbsoluteMaxBytes` | Maximum block size | 10 MB |
| `BatchSize.PreferredMaxBytes` | Preferred block size | 2 MB |
| `EtcdRaft.Consenters` | List of Raft consenters | [] |
| `ConsenterMapping` | BFT consenter mapping | [] |

Sources: [sampleconfig/configtx.yaml L255-L414](https://github.com/hyperledger/fabric/blob/57e45d2e/sampleconfig/configtx.yaml#L255-L414)

### Profiles

The `Profiles` section defines templates for different channel configurations:

| Profile | Description |
| --- | --- |
| `SampleAppChannelEtcdRaft` | Application channel with etcd/raft ordering service |
| `SampleAppChannelSmartBft` | Application channel with SmartBFT ordering service |
| `SampleSingleMSPChannel` | Simple channel with a single organization |

Profiles combine elements from other sections like `Organizations`, `Orderer`, and `Application`.

Sources: [sampleconfig/configtx.yaml L465-L649](https://github.com/hyperledger/fabric/blob/57e45d2e/sampleconfig/configtx.yaml#L465-L649)

## Configuration Loading in Code

The following diagram shows the mapping from configuration files and environment variables to runtime Go structs and their usage in the codebase.

**Diagram: Configuration System Code Entities**

```

```

Sources: [core/peer/config.go L224-L235](https://github.com/hyperledger/fabric/blob/57e45d2e/core/peer/config.go#L224-L235)

 [orderer/common/localconfig/config.go L226-L282](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/common/localconfig/config.go#L226-L282)

 [internal/peer/node/start.go L190-L934](https://github.com/hyperledger/fabric/blob/57e45d2e/internal/peer/node/start.go#L190-L934)

 [orderer/common/server/main.go L68-L239](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/common/server/main.go#L68-L239)

## Common Configuration Patterns

### TLS Configuration

TLS settings are structured similarly for both peer and orderer nodes.

**Diagram: TLS Configuration Fields**

```

```

Sources: [sampleconfig/core.yaml L272-L306](https://github.com/hyperledger/fabric/blob/57e45d2e/sampleconfig/core.yaml#L272-L306)

 [sampleconfig/orderer.yaml L22-L41](https://github.com/hyperledger/fabric/blob/57e45d2e/sampleconfig/orderer.yaml#L22-L41)

### MSP Configuration

MSP (Membership Service Provider) configuration is used for identity and signing.

**Diagram: MSP Configuration Fields**

```

```

Sources: [sampleconfig/core.yaml L353-L364](https://github.com/hyperledger/fabric/blob/57e45d2e/sampleconfig/core.yaml#L353-L364)

 [sampleconfig/orderer.yaml L130-L139](https://github.com/hyperledger/fabric/blob/57e45d2e/sampleconfig/orderer.yaml#L130-L139)

## Default Configuration File Locations

When Fabric components start, they look for their configuration files in the following locations:

1. The directory specified by the `FABRIC_CFG_PATH` environment variable
2. Current working directory (`.`)
3. `/etc/hyperledger/fabric`

It's recommended to explicitly set `FABRIC_CFG_PATH` to ensure consistent behavior across environments.

Sources: [common/viperutil/config_util.go L31-L39](https://github.com/hyperledger/fabric/blob/57e45d2e/common/viperutil/config_util.go#L31-L39)

 [orderer/common/localconfig/config.go L243-L255](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/common/localconfig/config.go#L243-L255)