# Channel Configuration

> **Relevant source files**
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

## Purpose and Scope

This document explains how channels are configured in Hyperledger Fabric, including the structure of channel configurations, how they are created, updated, and managed in the system. Channel configuration governs the rules, policies, and membership of a channel, serving as the foundation for the blockchain network's operation.

This page focuses specifically on the technical aspects of channel configuration structures and management. For information about channel creation and joining processes, see the Channel Participation API documentation.

## Channel Configuration Overview

Channel configuration in Hyperledger Fabric is stored on the channel's blockchain and defines all aspects of how the channel operates. It includes organizational membership, policies for operations, capabilities, and ordering service parameters.

```mermaid
flowchart TD

ChConfig["Channel Configuration"]
OrgDef["Organizations"]
Policies["Policies"]
AppConf["Application Configuration"]
OrdConf["Orderer Configuration"]
Caps["Capabilities"]
MSPs["MSP Definitions"]
SigPol["Signature Policies"]
ImplPol["ImplicitMeta Policies"]
AppChan["Application Channel Parameters"]
ACLs["Access Control Lists"]
ConsType["Consensus Type"]
BatchSize["Batch Size"]
BatchTimeout["Batch Timeout"]
ConsParams["Consensus Parameters"]
ChCaps["Channel Capabilities"]
OrdCaps["Orderer Capabilities"]
AppCaps["Application Capabilities"]

subgraph subGraph0 ["Channel Configuration Components"]
    ChConfig
    OrgDef
    Policies
    AppConf
    OrdConf
    Caps
    MSPs
    SigPol
    ImplPol
    AppChan
    ACLs
    ConsType
    BatchSize
    BatchTimeout
    ConsParams
    ChCaps
    OrdCaps
    AppCaps
    ChConfig --> OrgDef
    ChConfig --> Policies
    ChConfig --> AppConf
    ChConfig --> OrdConf
    ChConfig --> Caps
    OrgDef --> MSPs
    Policies --> SigPol
    Policies --> ImplPol
    AppConf --> AppChan
    AppConf --> ACLs
    OrdConf --> ConsType
    OrdConf --> BatchSize
    OrdConf --> BatchTimeout
    OrdConf --> ConsParams
    Caps --> ChCaps
    Caps --> OrdCaps
    Caps --> AppCaps
end
```

Sources:

* [sampleconfig/configtx.yaml L1-L650](https://github.com/hyperledger/fabric/blob/57e45d2e/sampleconfig/configtx.yaml#L1-L650)

## Channel Configuration Structure

The channel configuration is stored in a protobuf structure and is organized hierarchically. The following diagram illustrates the main components of a channel configuration:

```mermaid
flowchart TD

Config["Config"]
ChannelGroup["ChannelGroup"]
Groups["Groups"]
Values["Values"]
Policies["Policies"]
Orderer["Orderer Group"]
Application["Application Group"]
Consortiums["Consortiums Group<br>(deprecated)"]
OrdGroups["Groups (Orgs)"]
OrdValues["Values"]
OrdPolicies["Policies"]
AppGroups["Groups (Orgs)"]
AppValues["Values"]
AppPolicies["Policies"]
ConsGroups["Groups (Consortiums)"]

subgraph subGraph0 ["Channel Configuration Hierarchy"]
    Config
    ChannelGroup
    Groups
    Values
    Policies
    Orderer
    Application
    Consortiums
    OrdGroups
    OrdValues
    OrdPolicies
    AppGroups
    AppValues
    AppPolicies
    ConsGroups
    Config --> ChannelGroup
    ChannelGroup --> Groups
    ChannelGroup --> Values
    ChannelGroup --> Policies
    Groups --> Orderer
    Groups --> Application
    Groups --> Consortiums
    Orderer --> OrdGroups
    Orderer --> OrdValues
    Orderer --> OrdPolicies
    Application --> AppGroups
    Application --> AppValues
    Application --> AppPolicies
    Consortiums --> ConsGroups
end
```

Sources:

* [sampleconfig/configtx.yaml L15-L93](https://github.com/hyperledger/fabric/blob/57e45d2e/sampleconfig/configtx.yaml#L15-L93)
* [sampleconfig/configtx.yaml L137-L246](https://github.com/hyperledger/fabric/blob/57e45d2e/sampleconfig/configtx.yaml#L137-L246)
* [sampleconfig/configtx.yaml L255-L419](https://github.com/hyperledger/fabric/blob/57e45d2e/sampleconfig/configtx.yaml#L255-L419)

### Organizations

Organizations are the entities that participate in a Fabric network. In the channel configuration, each organization is defined with the following parameters:

| Parameter | Description |
| --- | --- |
| Name | The organization's name used in channel configuration transactions |
| ID | The MSP ID for the organization |
| MSPDir | The filesystem path containing the MSP configuration |
| Policies | Defines policies for the organization (Readers, Writers, Admins, Endorsement) |
| OrdererEndpoints | List of orderer endpoints this organization runs |

Example policy structure for an organization:

```yaml
Policies:
  Readers:
    Type: Signature
    Rule: "OR('OrgName.member')"
  Writers:
    Type: Signature
    Rule: "OR('OrgName.member')"
  Admins:
    Type: Signature
    Rule: "OR('OrgName.admin')"
  Endorsement:
    Type: Signature
    Rule: "OR('OrgName.member')"
```

Sources:

* [sampleconfig/configtx.yaml L24-L74](https://github.com/hyperledger/fabric/blob/57e45d2e/sampleconfig/configtx.yaml#L24-L74)

### Capabilities

Capabilities define features that must be supported by all network members to safely participate in the channel. They are version-dependent and help in network upgrades by preventing older versions from processing transactions that might use features they don't support.

There are three types of capabilities:

1. **Channel Capabilities**: Apply to both orderers and peers
2. **Orderer Capabilities**: Apply only to orderers
3. **Application Capabilities**: Apply only to the peer network

Sources:

* [sampleconfig/configtx.yaml L76-L127](https://github.com/hyperledger/fabric/blob/57e45d2e/sampleconfig/configtx.yaml#L76-L127)

### Application Configuration

The application section defines parameters related to the application side of the channel, including:

1. **Organizations**: List of organizations participating in the application channel
2. **Policies**: Defines policies for application operations (Endorsement, LifecycleEndorsement, Readers, Writers, Admins)
3. **ACLs**: Access Control Lists that define which resources can be accessed by which identities
4. **Capabilities**: Features required by peers on this channel

Sources:

* [sampleconfig/configtx.yaml L129-L245](https://github.com/hyperledger/fabric/blob/57e45d2e/sampleconfig/configtx.yaml#L129-L245)

### Orderer Configuration

The orderer section defines parameters related to the ordering service, including:

1. **OrdererType**: The consensus implementation (etcdraft or BFT)
2. **Addresses**: Orderer addresses for clients and peers to connect to
3. **BatchTimeout**: The amount of time to wait before creating a batch
4. **BatchSize**: Controls the number of messages batched into a block
5. **Organizations**: Organizations participating in the ordering service
6. **Policies**: Policies governing orderer operations
7. **Consensus-specific configuration**: Parameters specific to the consensus type (EtcdRaft or BFT)

Sources:

* [sampleconfig/configtx.yaml L247-L419](https://github.com/hyperledger/fabric/blob/57e45d2e/sampleconfig/configtx.yaml#L247-L419)

### Channel-Level Configuration

The channel section defines channel-wide parameters, including:

1. **Policies**: Channel-level policies (Readers, Writers, Admins)
2. **Capabilities**: Channel-wide capabilities

Sources:

* [sampleconfig/configtx.yaml L421-L451](https://github.com/hyperledger/fabric/blob/57e45d2e/sampleconfig/configtx.yaml#L421-L451)

## Channel Configuration Management

Channel configuration is managed through the Channel Participation API and internal services. The diagram below shows the key components involved in channel configuration management:

```mermaid
flowchart TD

API["Channel Participation API"]
Registrar["Registrar"]
CS["ChainSupport"]
Resources["Ledger Resources"]
Consensus["Consensus"]
ConfigTX["ConfigTX Validator"]

subgraph subGraph0 ["Channel Configuration Management"]
    API
    Registrar
    CS
    Resources
    Consensus
    ConfigTX
    API --> Registrar
    API --> CS
    Registrar --> Resources
    Registrar --> CS
    CS --> Consensus
    CS --> ConfigTX
    CS --> ConfigTX
end
```

Sources:

* [orderer/common/multichannel/registrar.go L622-L673](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/common/multichannel/registrar.go#L622-L673)
* [orderer/common/multichannel/chainsupport.go L126-L168](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/common/multichannel/chainsupport.go#L126-L168)
* [orderer/common/channelparticipation/restapi.go L79-L172](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/common/channelparticipation/restapi.go#L79-L172)

### Channel Participation API

The Channel Participation API provides HTTP endpoints for channel management:

| Endpoint | Method | Description |
| --- | --- | --- |
| `/participation/v1/channels` | GET | List all channels |
| `/participation/v1/channels` | POST | Join a channel |
| `/participation/v1/channels/{channelID}` | GET | Get information about a specific channel |
| `/participation/v1/channels/{channelID}` | DELETE | Remove a channel |

The API interacts with the Registrar to perform these operations.

Sources:

* [orderer/common/channelparticipation/restapi.go L27-L171](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/common/channelparticipation/restapi.go#L27-L171)

### Channel Join Process

When a node joins a channel, the following process occurs:

1. A join block is provided through the Channel Participation API
2. The join block is validated to ensure it's a valid configuration block
3. The Registrar creates ledger resources for the channel
4. Based on the node's role in the channel (consenter or follower), the appropriate chain type is created
5. The chain is started and begins processing blocks

```mermaid
sequenceDiagram
  participant Channel Participation API
  participant Registrar
  participant LedgerFactory
  participant Consenter
  participant Chain

  Channel Participation API->>Registrar: JoinChannel(channelID, configBlock)
  Registrar->>Registrar: ValidateJoinBlock(configBlock)
  Registrar->>Registrar: initLedgerResourcesClusterConsenter(configBlock)
  Registrar->>LedgerFactory: GetOrCreate(channelID)
  Registrar->>Consenter: IsChannelMember(configBlock)
  loop [is Member]
    Registrar->>Registrar: createAsMember()
    Registrar->>Chain: Start()
    Registrar->>Registrar: createFollower()
    Registrar->>Chain: Start()
  end
  Registrar-->>Channel Participation API: Return ChannelInfo
```

Sources:

* [orderer/common/multichannel/registrar.go L622-L698](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/common/multichannel/registrar.go#L622-L698)
* [orderer/common/multichannel/registrar.go L700-L728](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/common/multichannel/registrar.go#L700-L728)
* [orderer/common/multichannel/registrar.go L730-L772](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/common/multichannel/registrar.go#L730-L772)
* [orderer/common/channelparticipation/validator.go L20-L64](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/common/channelparticipation/validator.go#L20-L64)

## Channel Configuration Updates

Channel configuration can be updated through configuration transactions. The process involves:

1. Creating a configuration update envelope
2. Submitting the update to the ordering service
3. Validating the update against the current configuration
4. Processing the update through consensus
5. Committing the new configuration to the ledger

The `ChainSupport` component handles configuration update proposals:

```mermaid
flowchart TD

ProposeUpdate["ProposeConfigUpdate()"]
ValidatorProposeUpdate["ConfigtxValidator.ProposeConfigUpdate()"]
CreateBundle["CreateBundle()"]
CheckResources["checkResources()"]
ValidateNew["ValidateNew()"]
ValidateConsensusMetadata["ValidateConsensusMetadata()"]

subgraph subGraph0 ["Configuration Update Process"]
    ProposeUpdate
    ValidatorProposeUpdate
    CreateBundle
    CheckResources
    ValidateNew
    ValidateConsensusMetadata
    ProposeUpdate --> ValidatorProposeUpdate
    ValidatorProposeUpdate --> CreateBundle
    CreateBundle --> CheckResources
    CheckResources --> ValidateNew
    ValidateNew --> ValidateConsensusMetadata
end
```

Sources:

* [orderer/common/multichannel/chainsupport.go L126-L168](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/common/multichannel/chainsupport.go#L126-L168)

## Consensus Relation and Channel Status

Channels have different status and consensus relation types depending on the node's role:

### Consensus Relations:

| Relation | Description |
| --- | --- |
| Consenter | The orderer is in the consenters set of the channel |
| Follower | The orderer follows the cluster but is not in the consenters set |
| Config-Tracker | The orderer tracks the config block but is not in the consenters set |
| Other | For non-cluster consensus types |

### Status Types:

| Status | Description |
| --- | --- |
| Active | The orderer is actively participating with block height > join block |
| Onboarding | The orderer is catching up with block height <= join block |
| Inactive | The orderer is not storing blocks for the channel |
| Failed | The last operation against the channel failed |

These status and relation types are used for reporting channel information through the Channel Participation API.

Sources:

* [orderer/common/types/channelinfo.go L34-L86](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/common/types/channelinfo.go#L34-L86)
* [orderer/consensus/cluster_status.go L10-L32](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/consensus/cluster_status.go#L10-L32)

## Channel Removal Process

Channels can be removed using the Channel Participation API:

```mermaid
sequenceDiagram
  participant Channel Participation API
  participant Registrar
  participant Chain
  participant LedgerFactory

  Channel Participation API->>Registrar: RemoveChannel(channelID)
  loop [Channel is Consensus Chain]
    Registrar->>Chain: Halt()
    Registrar->>Registrar: removeMember(channelID)
    Registrar->>Chain: Halt()
    Registrar->>Registrar: removeFollower(channelID)
  end
  Registrar->>LedgerFactory: Remove(channelID)
  Registrar-->>Channel Participation API: Return Success/Error
```

The removal is performed asynchronously to avoid blocking the API.

Sources:

* [orderer/common/multichannel/registrar.go L776-L892](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/common/multichannel/registrar.go#L776-L892)
* [orderer/common/channelparticipation/restapi.go L359-L391](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/common/channelparticipation/restapi.go#L359-L391)

## Conclusion

Channel configuration is a central aspect of Hyperledger Fabric that governs how channels operate, who can participate, and what operations are allowed. The configuration is stored on the blockchain and can be updated through configuration transactions. The Channel Participation API provides a way to manage channels, including joining and removing channels.

Understanding the structure and management of channel configurations is essential for operating a Hyperledger Fabric network effectively.