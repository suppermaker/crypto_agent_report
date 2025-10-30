# Testing Framework

> **Relevant source files**
> * [.github/workflows/broken-link-checker.yml](https://github.com/hyperledger/fabric/blob/57e45d2e/.github/workflows/broken-link-checker.yml)
> * [.github/workflows/release.yml](https://github.com/hyperledger/fabric/blob/57e45d2e/.github/workflows/release.yml)
> * [.github/workflows/verify-build.yml](https://github.com/hyperledger/fabric/blob/57e45d2e/.github/workflows/verify-build.yml)
> * [.github/workflows/vulnerability-scan.yml](https://github.com/hyperledger/fabric/blob/57e45d2e/.github/workflows/vulnerability-scan.yml)
> * [Makefile](https://github.com/hyperledger/fabric/blob/57e45d2e/Makefile)
> * [core/ledger/kvledger/txmgmt/statedb/statecouchdb/testdata/json_documents/3_sorted.json](https://github.com/hyperledger/fabric/blob/57e45d2e/core/ledger/kvledger/txmgmt/statedb/statecouchdb/testdata/json_documents/3_sorted.json)
> * [core/ledger/kvledger/txmgmt/statedb/statecouchdb/testdata/json_documents/3_unsorted.json](https://github.com/hyperledger/fabric/blob/57e45d2e/core/ledger/kvledger/txmgmt/statedb/statecouchdb/testdata/json_documents/3_unsorted.json)
> * [docs/source/dev-setup/build.rst](https://github.com/hyperledger/fabric/blob/57e45d2e/docs/source/dev-setup/build.rst)
> * [docs/source/dev-setup/devenv.rst](https://github.com/hyperledger/fabric/blob/57e45d2e/docs/source/dev-setup/devenv.rst)
> * [docs/source/prereqs.md](https://github.com/hyperledger/fabric/blob/57e45d2e/docs/source/prereqs.md)
> * [go.mod](https://github.com/hyperledger/fabric/blob/57e45d2e/go.mod)
> * [go.sum](https://github.com/hyperledger/fabric/blob/57e45d2e/go.sum)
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
> * [orderer/consensus/smartbft/testdata/configtx.yaml](https://github.com/hyperledger/fabric/blob/57e45d2e/orderer/consensus/smartbft/testdata/configtx.yaml)
> * [tools/go.mod](https://github.com/hyperledger/fabric/blob/57e45d2e/tools/go.mod)
> * [tools/go.sum](https://github.com/hyperledger/fabric/blob/57e45d2e/tools/go.sum)
> * [vagrant/golang.sh](https://github.com/hyperledger/fabric/blob/57e45d2e/vagrant/golang.sh)
> * [vendor/github.com/hyperledger-labs/SmartBFT/internal/bft/controller.go](https://github.com/hyperledger/fabric/blob/57e45d2e/vendor/github.com/hyperledger-labs/SmartBFT/internal/bft/controller.go)
> * [vendor/github.com/hyperledger-labs/SmartBFT/internal/bft/requestpool.go](https://github.com/hyperledger/fabric/blob/57e45d2e/vendor/github.com/hyperledger-labs/SmartBFT/internal/bft/requestpool.go)
> * [vendor/github.com/hyperledger-labs/SmartBFT/internal/bft/state.go](https://github.com/hyperledger/fabric/blob/57e45d2e/vendor/github.com/hyperledger-labs/SmartBFT/internal/bft/state.go)
> * [vendor/github.com/hyperledger-labs/SmartBFT/internal/bft/util.go](https://github.com/hyperledger/fabric/blob/57e45d2e/vendor/github.com/hyperledger-labs/SmartBFT/internal/bft/util.go)
> * [vendor/github.com/hyperledger-labs/SmartBFT/internal/bft/view.go](https://github.com/hyperledger/fabric/blob/57e45d2e/vendor/github.com/hyperledger-labs/SmartBFT/internal/bft/view.go)
> * [vendor/github.com/hyperledger-labs/SmartBFT/internal/bft/viewchanger.go](https://github.com/hyperledger/fabric/blob/57e45d2e/vendor/github.com/hyperledger-labs/SmartBFT/internal/bft/viewchanger.go)
> * [vendor/github.com/hyperledger-labs/SmartBFT/pkg/consensus/consensus.go](https://github.com/hyperledger/fabric/blob/57e45d2e/vendor/github.com/hyperledger-labs/SmartBFT/pkg/consensus/consensus.go)
> * [vendor/github.com/hyperledger-labs/SmartBFT/pkg/types/config.go](https://github.com/hyperledger/fabric/blob/57e45d2e/vendor/github.com/hyperledger-labs/SmartBFT/pkg/types/config.go)
> * [vendor/github.com/hyperledger-labs/SmartBFT/pkg/wal/reader.go](https://github.com/hyperledger/fabric/blob/57e45d2e/vendor/github.com/hyperledger-labs/SmartBFT/pkg/wal/reader.go)
> * [vendor/github.com/hyperledger-labs/SmartBFT/pkg/wal/writeaheadlog.go](https://github.com/hyperledger/fabric/blob/57e45d2e/vendor/github.com/hyperledger-labs/SmartBFT/pkg/wal/writeaheadlog.go)
> * [vendor/github.com/hyperledger-labs/SmartBFT/smartbftprotos/logrecord.pb.go](https://github.com/hyperledger/fabric/blob/57e45d2e/vendor/github.com/hyperledger-labs/SmartBFT/smartbftprotos/logrecord.pb.go)
> * [vendor/github.com/hyperledger-labs/SmartBFT/smartbftprotos/messages.pb.go](https://github.com/hyperledger/fabric/blob/57e45d2e/vendor/github.com/hyperledger-labs/SmartBFT/smartbftprotos/messages.pb.go)
> * [vendor/golang.org/x/net/context/context.go](https://github.com/hyperledger/fabric/blob/57e45d2e/vendor/golang.org/x/net/context/context.go)
> * [vendor/golang.org/x/net/http2/http2.go](https://github.com/hyperledger/fabric/blob/57e45d2e/vendor/golang.org/x/net/http2/http2.go)
> * [vendor/golang.org/x/net/http2/server.go](https://github.com/hyperledger/fabric/blob/57e45d2e/vendor/golang.org/x/net/http2/server.go)
> * [vendor/golang.org/x/net/http2/transport.go](https://github.com/hyperledger/fabric/blob/57e45d2e/vendor/golang.org/x/net/http2/transport.go)
> * [vendor/golang.org/x/net/http2/write.go](https://github.com/hyperledger/fabric/blob/57e45d2e/vendor/golang.org/x/net/http2/write.go)
> * [vendor/modules.txt](https://github.com/hyperledger/fabric/blob/57e45d2e/vendor/modules.txt)

This page documents the testing framework for Hyperledger Fabric, focusing on integration and system-level testing. The framework is primarily implemented in the `integration/nwo` (Network Workbench Operation) package and related test suites. It enables automated, repeatable validation of Fabric networks, including peer and orderer nodes, chaincode lifecycle, and transaction flows.

For unit testing of individual components, see page [4.1]. For build and CI/CD details, see page [4.1].

## Overview

The Fabric testing framework provides:

* Programmatic creation and configuration of Fabric networks for testing
* Automated generation of cryptographic material and configuration artifacts
* Support for launching and managing peer/orderer processes (locally or in Docker)
* APIs for channel creation, chaincode deployment, and transaction invocation
* Assertion and verification utilities for network state and behavior
* Facilities for simulating failures and network reconfiguration

The framework is designed for use with the Ginkgo and Gomega Go testing libraries, and supports both local and containerized test execution.

**Sources:**

* [integration/nwo/network.go L7-L47](https://github.com/hyperledger/fabric/blob/57e45d2e/integration/nwo/network.go#L7-L47)
* [integration/nwo/deploy.go L7-L29](https://github.com/hyperledger/fabric/blob/57e45d2e/integration/nwo/deploy.go#L7-L29)
* [integration/e2e/e2e_test.go L7-L42](https://github.com/hyperledger/fabric/blob/57e45d2e/integration/e2e/e2e_test.go#L7-L42)

## Framework Architecture

**Diagram: High-Level Testing Framework Structure**

```

```

* The `Network` struct in `integration/nwo/network.go` is the main entry point for test orchestration.
* Test cases (e.g., `e2e_test.go`, `raft_test.go`) use the `Network` API to define, launch, and interact with test networks.
* The framework manages process lifecycles, configuration, and verification.

**Sources:**

* [integration/nwo/network.go L147-L179](https://github.com/hyperledger/fabric/blob/57e45d2e/integration/nwo/network.go#L147-L179)
* [integration/nwo/commands/peer.go L7-L43](https://github.com/hyperledger/fabric/blob/57e45d2e/integration/nwo/commands/peer.go#L7-L43)
* [integration/e2e/e2e_test.go L42-L90](https://github.com/hyperledger/fabric/blob/57e45d2e/integration/e2e/e2e_test.go#L42-L90)

## Network Configuration

The test framework uses a declarative configuration model to define the topology and properties of the test network. The main configuration entities are:

* `Organization`
* `Orderer`
* `Peer`
* `Channel`
* `Profile`
* `Consensus`

These are defined as Go structs in `integration/nwo/network.go`.

**Diagram: Code Entities for Network Configuration**

```mermaid
classDiagram
    class Network {
        +RootDir
        +StartPort
        +DockerClient
        +Organizations
        +Orderers
        +Peers
        +Channels
        +Profiles
        +Consensus
        +Bootstrap()
        +GenerateConfigTree()
        +Cleanup()
    }
    class Organization {
        +Name
        +MSPID
        +Domain
        +EnableNodeOUs
        +Users
    }
    class Orderer {
        +Name
        +Organization
        +ID()
    }
    class Peer {
        +Name
        +Organization
        +Channels
        +ID()
    }
    class Channel {
        +Name
        +Profile
    }
    class Profile {
        +Name
        +Orderers
        +Organizations
    }
    class Consensus {
        +Type
    }
    Network *-- Organization
    Network *-- Orderer
    Network *-- Peer
    Network *-- Channel
    Network *-- Profile
    Network *-- Consensus
```

* Predefined topologies are available via helper functions such as `nwo.BasicEtcdRaft()` and `nwo.MultiNodeEtcdRaft()` ([integration/nwo/standard_networks.go](https://github.com/hyperledger/fabric/blob/57e45d2e/integration/nwo/standard_networks.go) ).
* Custom topologies can be created by modifying the configuration structs before passing them to `nwo.New()`.

**Sources:**

* [integration/nwo/network.go L184-L257](https://github.com/hyperledger/fabric/blob/57e45d2e/integration/nwo/network.go#L184-L257)
* [integration/nwo/standard_networks.go L10-L67](https://github.com/hyperledger/fabric/blob/57e45d2e/integration/nwo/standard_networks.go#L10-L67)
* [integration/e2e/e2e_test.go L101-L108](https://github.com/hyperledger/fabric/blob/57e45d2e/integration/e2e/e2e_test.go#L101-L108)

## Network Bootstrapping and Lifecycle

The framework automates the full lifecycle of a test network, including artifact generation, process management, and teardown.

**Diagram: Network Bootstrapping Sequence**

```mermaid
sequenceDiagram
  participant TestCase
  participant Network
  participant cryptogen
  participant configtxgen
  participant OrdererProcess
  participant PeerProcess

  TestCase->>Network: GenerateConfigTree()
  Network->>cryptogen: Generate crypto material
  Network->>configtxgen: Generate channel artifacts
  TestCase->>Network: Bootstrap()
  Network->>OrdererProcess: Start orderer(s)
  Network->>PeerProcess: Start peer(s)
  TestCase->>Network: CreateAndJoinChannels()
  Network->>OrdererProcess: Create channel
  Network->>PeerProcess: Join channel
```

* `GenerateConfigTree()` creates configuration files for cryptogen and configtxgen.
* `Bootstrap()` generates cryptographic material and genesis blocks.
* `StartSingleOrdererNetwork()` or similar methods launch the network processes.
* `CreateAndJoinChannels()` creates channels and joins peers.

**Sources:**

* [integration/nwo/network.go L750-L800](https://github.com/hyperledger/fabric/blob/57e45d2e/integration/nwo/network.go#L750-L800)
* [integration/e2e/e2e_test.go L110-L126](https://github.com/hyperledger/fabric/blob/57e45d2e/integration/e2e/e2e_test.go#L110-L126)
* [integration/nwo/network_test.go L52-L59](https://github.com/hyperledger/fabric/blob/57e45d2e/integration/nwo/network_test.go#L52-L59)

## Channel Operations

The framework supports automated channel management, including creation, joining, and configuration updates.

**Key Operations:**

* `CreateAndJoinChannel(orderer, channelName)`: Creates a channel and joins specified peers.
* `CreateAndJoinChannels(orderer)`: Creates all defined channels and joins all relevant peers.
* `EnableCapabilities(network, channel, group, capability, orderer, peers...)`: Updates channel configuration to enable features.
* `UpdateOrgAnchorPeers(orderer, channel, org, peers)`: Updates anchor peers for an organization.
* `JoinOrdererJoinPeersAppChannel(network, channel, orderer, ordererRunner)`: Joins orderer and peers to a channel in system channel-less mode.

**Sources:**

* [integration/nwo/network.go L986-L1029](https://github.com/hyperledger/fabric/blob/57e45d2e/integration/nwo/network.go#L986-L1029)
* [integration/e2e/e2e_test.go L176-L179](https://github.com/hyperledger/fabric/blob/57e45d2e/integration/e2e/e2e_test.go#L176-L179)
* [integration/nwo/configblock.go L29-L62](https://github.com/hyperledger/fabric/blob/57e45d2e/integration/nwo/configblock.go#L29-L62)

## Chaincode Lifecycle Management

The framework automates the full chaincode lifecycle, including packaging, installation, approval, commit, and initialization.

**Diagram: Chaincode Lifecycle Code Entities**

```

```

* The `nwo.Chaincode` struct defines chaincode properties.
* `DeployChaincode()` orchestrates the full lifecycle.
* Command execution is performed via the `commands` package.

**Sources:**

* [integration/nwo/deploy.go L57-L92](https://github.com/hyperledger/fabric/blob/57e45d2e/integration/nwo/deploy.go#L57-L92)
* [integration/e2e/e2e_test.go L219-L227](https://github.com/hyperledger/fabric/blob/57e45d2e/integration/e2e/e2e_test.go#L219-L227)
* [integration/nwo/network_test.go L76-L106](https://github.com/hyperledger/fabric/blob/57e45d2e/integration/nwo/network_test.go#L76-L106)

## Test Assertions and Verification

The framework uses Ginkgo and Gomega for assertions and test orchestration. Common verification patterns include:

* **Ledger Height Verification**: `WaitUntilEqualLedgerHeight()`, `GetLedgerHeight()`
* **Membership Verification**: `VerifyMembership()`
* **Transaction Verification**: Use of `PeerUserSession()` and Gomega matchers to assert transaction results and error messages.

Assertions are typically performed using `Eventually()` to handle asynchronous state changes.

**Sources:**

* [integration/nwo/deploy.go L527-L569](https://github.com/hyperledger/fabric/blob/57e45d2e/integration/nwo/deploy.go#L527-L569)
* [integration/e2e/e2e_test.go L717-L745](https://github.com/hyperledger/fabric/blob/57e45d2e/integration/e2e/e2e_test.go#L717-L745)
* [integration/nwo/network_test.go L110-L144](https://github.com/hyperledger/fabric/blob/57e45d2e/integration/nwo/network_test.go#L110-L144)

## Framework Components

The main components of the testing framework are:

* **Command Builders**: The `integration/nwo/commands` package provides Go structs for building CLI command invocations (e.g., `ChaincodeInvoke`, `NodeStart`).
* **Process Runners**: The framework uses runners (e.g., `OrdererRunner`, `PeerRunner`) to manage the lifecycle of Fabric processes, using the `ifrit` process library.
* **Network Cleanup**: The `Cleanup()` method on `Network` ensures all resources and temporary files are removed after test execution.

**Diagram: Code Entities for Process and Command Management**

```

```

**Sources:**

* [integration/nwo/commands/peer.go L105-L215](https://github.com/hyperledger/fabric/blob/57e45d2e/integration/nwo/commands/peer.go#L105-L215)
* [integration/e2e/e2e_test.go L74-L89](https://github.com/hyperledger/fabric/blob/57e45d2e/integration/e2e/e2e_test.go#L74-L89)
* [integration/nwo/network.go L946-L982](https://github.com/hyperledger/fabric/blob/57e45d2e/integration/nwo/network.go#L946-L982)

## Common Testing Patterns

The framework supports a variety of integration testing patterns, including:

* **End-to-End Transaction Flow**: Deploy a network, create channels, deploy chaincode, and verify transaction execution.
* **Failure and Recovery**: Simulate process failures (e.g., kill/restart orderers or peers) and verify network resilience.
* **Reconfiguration**: Update channel or network configuration and verify correct propagation.
* **Feature-Specific Tests**: Validate features such as private data, gossip, consensus, and ACLs.

Test cases are implemented as Ginkgo `It()` blocks, using the `Network` API and Gomega assertions.

**Sources:**

* [integration/e2e/e2e_test.go L157-L247](https://github.com/hyperledger/fabric/blob/57e45d2e/integration/e2e/e2e_test.go#L157-L247)
* [integration/raft/cft_test.go L82-L143](https://github.com/hyperledger/fabric/blob/57e45d2e/integration/raft/cft_test.go#L82-L143)
* [integration/nwo/network_test.go L76-L106](https://github.com/hyperledger/fabric/blob/57e45d2e/integration/nwo/network_test.go#L76-L106)

## Testing Specific Fabric Features

The framework includes targeted support for testing advanced Fabric features:

* **Private Data Collections**: Deploy and verify chaincode with private data, using collection configuration files.
* **Gossip Protocol**: Configure and test peer gossip, state transfer, and leader election.
* **Consensus Mechanisms**: Test Raft and BFT orderer clusters, including leader election and failover.
* **Access Control Lists (ACLs)**: Set and verify ACL policies for chaincode and channel operations.

Feature-specific tests are implemented in dedicated test files (e.g., `pvtdata_test.go`, `gossip_test.go`, `raft_test.go`, `acl_test.go`).

**Sources:**

* [integration/pvtdata/pvtdata_test.go L82-L107](https://github.com/hyperledger/fabric/blob/57e45d2e/integration/pvtdata/pvtdata_test.go#L82-L107)
* [integration/gossip/gossip_test.go L92-L98](https://github.com/hyperledger/fabric/blob/57e45d2e/integration/gossip/gossip_test.go#L92-L98)
* [integration/raft/cft_test.go L82-L96](https://github.com/hyperledger/fabric/blob/57e45d2e/integration/raft/cft_test.go#L82-L96)
* [integration/e2e/acl_test.go L232-L254](https://github.com/hyperledger/fabric/blob/57e45d2e/integration/e2e/acl_test.go#L232-L254)

## Conclusion

The Hyperledger Fabric testing framework provides a comprehensive and flexible approach to integration testing. It allows developers to:

1. Configure and bootstrap Fabric networks with various topologies
2. Deploy and execute chaincode
3. Validate network behavior under different scenarios
4. Test specific features like private data, gossip, and consensus mechanisms

By using this framework, developers can ensure the reliability and correctness of Fabric components and their interactions.

Sources:

* [integration/nwo/network.go L7-L47](https://github.com/hyperledger/fabric/blob/57e45d2e/integration/nwo/network.go#L7-L47)
* [integration/nwo/deploy.go L7-L29](https://github.com/hyperledger/fabric/blob/57e45d2e/integration/nwo/deploy.go#L7-L29)
* [integration/e2e/e2e_test.go L7-L42](https://github.com/hyperledger/fabric/blob/57e45d2e/integration/e2e/e2e_test.go#L7-L42)