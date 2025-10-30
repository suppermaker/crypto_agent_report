# Build and Development

> **Relevant source files**
> * [.github/PULL_REQUEST_TEMPLATE.md](https://github.com/hyperledger/fabric/blob/57e45d2e/.github/PULL_REQUEST_TEMPLATE.md)
> * [.github/workflows/broken-link-checker.yml](https://github.com/hyperledger/fabric/blob/57e45d2e/.github/workflows/broken-link-checker.yml)
> * [.github/workflows/release.yml](https://github.com/hyperledger/fabric/blob/57e45d2e/.github/workflows/release.yml)
> * [.github/workflows/verify-build.yml](https://github.com/hyperledger/fabric/blob/57e45d2e/.github/workflows/verify-build.yml)
> * [.github/workflows/vulnerability-scan.yml](https://github.com/hyperledger/fabric/blob/57e45d2e/.github/workflows/vulnerability-scan.yml)
> * [CHANGELOG.md](https://github.com/hyperledger/fabric/blob/57e45d2e/CHANGELOG.md)
> * [Makefile](https://github.com/hyperledger/fabric/blob/57e45d2e/Makefile)
> * [README.md](https://github.com/hyperledger/fabric/blob/57e45d2e/README.md)
> * [core/ledger/kvledger/txmgmt/statedb/statecouchdb/testdata/json_documents/3_sorted.json](https://github.com/hyperledger/fabric/blob/57e45d2e/core/ledger/kvledger/txmgmt/statedb/statecouchdb/testdata/json_documents/3_sorted.json)
> * [core/ledger/kvledger/txmgmt/statedb/statecouchdb/testdata/json_documents/3_unsorted.json](https://github.com/hyperledger/fabric/blob/57e45d2e/core/ledger/kvledger/txmgmt/statedb/statecouchdb/testdata/json_documents/3_unsorted.json)
> * [docs/source/dev-setup/build.rst](https://github.com/hyperledger/fabric/blob/57e45d2e/docs/source/dev-setup/build.rst)
> * [docs/source/dev-setup/devenv.rst](https://github.com/hyperledger/fabric/blob/57e45d2e/docs/source/dev-setup/devenv.rst)
> * [docs/source/install.md](https://github.com/hyperledger/fabric/blob/57e45d2e/docs/source/install.md)
> * [docs/source/prereqs.md](https://github.com/hyperledger/fabric/blob/57e45d2e/docs/source/prereqs.md)
> * [docs/source/releases.rst](https://github.com/hyperledger/fabric/blob/57e45d2e/docs/source/releases.rst)
> * [docs/source/style-guides/go-style.md](https://github.com/hyperledger/fabric/blob/57e45d2e/docs/source/style-guides/go-style.md)
> * [docs/source/whatsnew.rst](https://github.com/hyperledger/fabric/blob/57e45d2e/docs/source/whatsnew.rst)
> * [go.mod](https://github.com/hyperledger/fabric/blob/57e45d2e/go.mod)
> * [go.sum](https://github.com/hyperledger/fabric/blob/57e45d2e/go.sum)
> * [gossip/protoext/receivedmessage.go](https://github.com/hyperledger/fabric/blob/57e45d2e/gossip/protoext/receivedmessage.go)
> * [integration/README.rst](https://github.com/hyperledger/fabric/blob/57e45d2e/integration/README.rst)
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
> * [release_notes/v3.1.1.md](https://github.com/hyperledger/fabric/blob/57e45d2e/release_notes/v3.1.1.md)
> * [scripts/bootstrap.sh](https://github.com/hyperledger/fabric/blob/57e45d2e/scripts/bootstrap.sh)
> * [scripts/changelog.sh](https://github.com/hyperledger/fabric/blob/57e45d2e/scripts/changelog.sh)
> * [scripts/check_trailingspaces.sh](https://github.com/hyperledger/fabric/blob/57e45d2e/scripts/check_trailingspaces.sh)
> * [scripts/install-fabric.sh](https://github.com/hyperledger/fabric/blob/57e45d2e/scripts/install-fabric.sh)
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

This page documents the build and development infrastructure for Hyperledger Fabric. It covers the build system, development environment setup, testing, and release automation. For installation and deployment of pre-built artifacts, see page [4.2].

## Development Environment Setup

Before building or contributing to Fabric, ensure your environment meets the following requirements.

### Prerequisites

| Prerequisite | Required Version | Notes |
| --- | --- | --- |
| Go | 1.25.2 | See `go.mod` for the required version |
| Docker | Latest | Required for building and running Docker images |
| Git | Latest | Source control |
| Make | Latest | Build orchestration |
| jq | Latest | Used in scripts and tests |
| SoftHSM (optional) | 2.5.x | Required only for PKCS#11 integration tests |

Sources: [go.mod L3](https://github.com/hyperledger/fabric/blob/57e45d2e/go.mod#L3-L3)

 [docs/source/prereqs.md L76-L77](https://github.com/hyperledger/fabric/blob/57e45d2e/docs/source/prereqs.md#L76-L77)

 [docs/source/dev-setup/devenv.rst L6-L13](https://github.com/hyperledger/fabric/blob/57e45d2e/docs/source/dev-setup/devenv.rst#L6-L13)

### Development Environment and Tooling Flow

```mermaid
flowchart TD

GO["Go 1.25.2"]
DOCKER["Docker"]
MAKE["Make"]
SOFTHSM["SoftHSM v2.5.x (optional)"]
GIT["Git"]
JQ["jq"]
CLONE["git clone"]
MAKE_GOTOOLS["make gotools"]
MAKE_NATIVE["make native"]
MAKE_DOCKER["make docker"]
MAKE_UNITTEST["make unit-test"]
MAKE_INTEGRATION["make integration-test"]

GO --> MAKE_GOTOOLS
MAKE --> MAKE_GOTOOLS
GIT --> CLONE
SOFTHSM --> MAKE_INTEGRATION
JQ --> MAKE_UNITTEST

subgraph FabricDevWorkflow ["FabricDevWorkflow"]
    CLONE
    MAKE_GOTOOLS
    MAKE_NATIVE
    MAKE_DOCKER
    MAKE_UNITTEST
    MAKE_INTEGRATION
    CLONE --> MAKE_NATIVE
    CLONE --> MAKE_DOCKER
    MAKE_GOTOOLS --> MAKE_UNITTEST
    MAKE_GOTOOLS --> MAKE_INTEGRATION
    MAKE_NATIVE --> MAKE_UNITTEST
    MAKE_DOCKER --> MAKE_INTEGRATION
end

subgraph DevelopmentEnvironment ["DevelopmentEnvironment"]
    GO
    DOCKER
    MAKE
    SOFTHSM
    GIT
    JQ
end
```

Sources: [Makefile L7-L46](https://github.com/hyperledger/fabric/blob/57e45d2e/Makefile#L7-L46)

 [tools/go.mod L5-L19](https://github.com/hyperledger/fabric/blob/57e45d2e/tools/go.mod#L5-L19)

 [docs/source/dev-setup/devenv.rst L159-L169](https://github.com/hyperledger/fabric/blob/57e45d2e/docs/source/dev-setup/devenv.rst#L159-L169)

### SoftHSM Setup (Optional)

SoftHSM is only required for PKCS#11 integration tests. If not installed, those tests are skipped.

**Setup steps:**

1. Install SoftHSM v2.5.x using your OS package manager or from source.
2. Copy the configuration file to your home directory: * From `/etc/softhsm/softhsm2.conf` or `/usr/local/etc/softhsm/softhsm2.conf` * To `$HOME/.config/softhsm2/softhsm2.conf`
3. Edit `directories.tokendir` in the config file to a writable directory.
4. Initialize a token: ``` ```
5. If the library is not found, set: ``` ```

Sources: [docs/source/dev-setup/devenv.rst L21-L40](https://github.com/hyperledger/fabric/blob/57e45d2e/docs/source/dev-setup/devenv.rst#L21-L40)

 [docs/source/dev-setup/devenv.rst L92-L122](https://github.com/hyperledger/fabric/blob/57e45d2e/docs/source/dev-setup/devenv.rst#L92-L122)

## Build System Overview

Hyperledger Fabric uses a Makefile-based build system to orchestrate compilation, Docker image creation, and release packaging.

### Build System Architecture (Code-to-Artifact Mapping)

```mermaid
flowchart TD

SRC["*.go source files"]
PROTO["*.proto files"]
MAKEFILE["Makefile"]
GOMOD["go.mod"]
MAKE["make (various targets)"]
GO_BUILD["go build / go install"]
DOCKER_BUILD["docker build"]
PROTOC["protoc-gen-go"]
BIN_PEER["build/bin/peer"]
BIN_ORDERER["build/bin/orderer"]
BIN_CONFIGTXGEN["build/bin/configtxgen"]
BIN_CONFIGTXLATOR["build/bin/configtxlator"]
BIN_CRYPTOGEN["build/bin/cryptogen"]
BIN_DISCOVER["build/bin/discover"]
BIN_LEDGERUTIL["build/bin/ledgerutil"]
BIN_OSNADMIN["build/bin/osnadmin"]
IMG_PEER["fabric-peer"]
IMG_ORDERER["fabric-orderer"]
IMG_CCENV["fabric-ccenv"]
IMG_BASEOS["fabric-baseos"]

SRC --> MAKE
PROTO --> MAKE
MAKEFILE --> MAKE
GOMOD --> MAKE
GO_BUILD --> BIN_PEER
GO_BUILD --> BIN_ORDERER
GO_BUILD --> BIN_CONFIGTXGEN
GO_BUILD --> BIN_CONFIGTXLATOR
GO_BUILD --> BIN_CRYPTOGEN
GO_BUILD --> BIN_DISCOVER
GO_BUILD --> BIN_LEDGERUTIL
GO_BUILD --> BIN_OSNADMIN
DOCKER_BUILD --> IMG_PEER
DOCKER_BUILD --> IMG_ORDERER
DOCKER_BUILD --> IMG_CCENV
DOCKER_BUILD --> IMG_BASEOS

subgraph DockerImages ["DockerImages"]
    IMG_PEER
    IMG_ORDERER
    IMG_CCENV
    IMG_BASEOS
end

subgraph Binaries ["Binaries"]
    BIN_PEER
    BIN_ORDERER
    BIN_CONFIGTXGEN
    BIN_CONFIGTXLATOR
    BIN_CRYPTOGEN
    BIN_DISCOVER
    BIN_LEDGERUTIL
    BIN_OSNADMIN
end

subgraph BuildSystem ["BuildSystem"]
    MAKE
    GO_BUILD
    DOCKER_BUILD
    PROTOC
    MAKE --> GO_BUILD
    MAKE --> DOCKER_BUILD
    MAKE --> PROTOC
end

subgraph SourceAndConfig ["SourceAndConfig"]
    SRC
    PROTO
    MAKEFILE
    GOMOD
end
```

Sources: [Makefile L7-L46](https://github.com/hyperledger/fabric/blob/57e45d2e/Makefile#L7-L46)

 [Makefile L86-L98](https://github.com/hyperledger/fabric/blob/57e45d2e/Makefile#L86-L98)

 [Makefile L232-L240](https://github.com/hyperledger/fabric/blob/57e45d2e/Makefile#L232-L240)

 [Makefile L248-L267](https://github.com/hyperledger/fabric/blob/57e45d2e/Makefile#L248-L267)

### Key Makefile Targets

| Target | Description |
| --- | --- |
| `all` | Builds all targets and runs all non-integration tests/checks |
| `basic-checks` | Runs license, spelling, trailing spaces, and linter checks |
| `checks` | Runs all non-integration tests/checks |
| `native` | Builds all native binaries |
| `docker` | Builds all Docker images (baseos, ccenv, peer, orderer) |
| `unit-test` | Runs Go-based unit tests |
| `integration-test` | Runs integration tests |
| `protos` | Generates all protobuf artifacts |
| `release` | Builds release packages for the host platform |
| `release-all` | Builds release packages for all target platforms |
| `docs` | Builds documentation in HTML format |
| `clean` | Cleans the build area |
| `gotools` | Installs Go tools needed for development |

Sources: [Makefile L7-L46](https://github.com/hyperledger/fabric/blob/57e45d2e/Makefile#L7-L46)

 [Makefile L100-L101](https://github.com/hyperledger/fabric/blob/57e45d2e/Makefile#L100-L101)

 [Makefile L111-L125](https://github.com/hyperledger/fabric/blob/57e45d2e/Makefile#L111-L125)

 [Makefile L227-L240](https://github.com/hyperledger/fabric/blob/57e45d2e/Makefile#L227-L240)

## Building Hyperledger Fabric

### Building Native Binaries

To build all native binaries (peer, orderer, and tools):

```

```

This produces the following binaries in `build/bin/`:

* `peer`
* `orderer`
* `configtxgen`
* `configtxlator`
* `cryptogen`
* `discover`
* `ledgerutil`
* `osnadmin`

To build a specific binary:

```

```

Sources: [Makefile L86-L98](https://github.com/hyperledger/fabric/blob/57e45d2e/Makefile#L86-L98)

 [Makefile L226-L240](https://github.com/hyperledger/fabric/blob/57e45d2e/Makefile#L226-L240)

### Building Docker Images

To build all Docker images:

```

```

This builds:

* `fabric-baseos`
* `fabric-ccenv`
* `fabric-peer`
* `fabric-orderer`

To build a specific image:

```

```

Sources: [Makefile L242-L243](https://github.com/hyperledger/fabric/blob/57e45d2e/Makefile#L242-L243)

 [Makefile L248-L267](https://github.com/hyperledger/fabric/blob/57e45d2e/Makefile#L248-L267)

### Building for Multiple Platforms

Supported platforms:

* `linux-amd64`
* `linux-arm64`
* `darwin-amd64`
* `darwin-arm64`
* `windows-amd64`

To build release packages for all platforms:

```

```

To build for a specific platform:

```

```

Sources: [Makefile L88](https://github.com/hyperledger/fabric/blob/57e45d2e/Makefile#L88-L88)

 [Makefile L270-L274](https://github.com/hyperledger/fabric/blob/57e45d2e/Makefile#L270-L274)

 [Makefile L282-L288](https://github.com/hyperledger/fabric/blob/57e45d2e/Makefile#L282-L288)

## Testing

Fabric includes both unit and integration tests, orchestrated via Makefile targets and CI workflows.

### Test System Architecture (Code-to-Test Mapping)

```mermaid
flowchart TD

UNIT["make unit-test"]
INTEGRATION["make integration-test"]
CHECKS["make basic-checks"]
VERIFY["make verify"]
SUITE_RAFT["integration/raft/*"]
SUITE_PVTDATA["integration/pvtdata/*"]
SUITE_LIFECYCLE["integration/lifecycle/*"]
SUITE_LEDGER["integration/ledger/*"]
SUITE_SMARTBFT["integration/smartbft/*"]
SUITE_DISCOVERY["integration/discovery/*"]
SUITE_GATEWAY["integration/e2e/*"]

INTEGRATION --> SUITE_RAFT
INTEGRATION --> SUITE_PVTDATA
INTEGRATION --> SUITE_LIFECYCLE
INTEGRATION --> SUITE_LEDGER
INTEGRATION --> SUITE_SMARTBFT
INTEGRATION --> SUITE_DISCOVERY
INTEGRATION --> SUITE_GATEWAY

subgraph IntegrationTestSuites ["IntegrationTestSuites"]
    SUITE_RAFT
    SUITE_PVTDATA
    SUITE_LIFECYCLE
    SUITE_LEDGER
    SUITE_SMARTBFT
    SUITE_DISCOVERY
    SUITE_GATEWAY
end

subgraph TestTypes ["TestTypes"]
    UNIT
    INTEGRATION
    CHECKS
    VERIFY
    UNIT --> CHECKS
end
```

Sources: [Makefile L159-L160](https://github.com/hyperledger/fabric/blob/57e45d2e/Makefile#L159-L160)

 [Makefile L165-L166](https://github.com/hyperledger/fabric/blob/57e45d2e/Makefile#L165-L166)

 [.github/workflows/verify-build.yml L52-L79](https://github.com/hyperledger/fabric/blob/57e45d2e/.github/workflows/verify-build.yml#L52-L79)

### Running Unit Tests

To run all unit tests:

```

```

To run tests for a specific package:

```

```

To run a specific test function:

```

```

Sources: [Makefile L165-L170](https://github.com/hyperledger/fabric/blob/57e45d2e/Makefile#L165-L170)

### Running Integration Tests

Integration tests require Docker and, for some suites, SoftHSM.

```

```

To run a specific suite:

```

```

Available suites include: `raft`, `pvtdata`, `ledger`, `lifecycle`, `smartbft`, `discovery`, `gateway`.

Sources: [Makefile L159-L160](https://github.com/hyperledger/fabric/blob/57e45d2e/Makefile#L159-L160)

 [.github/workflows/verify-build.yml L57-L67](https://github.com/hyperledger/fabric/blob/57e45d2e/.github/workflows/verify-build.yml#L57-L67)

## Release Process

The release process is automated using GitHub Actions workflows and the Makefile.

### Release Workflow Diagram

```mermaid
flowchart TD

TAG["Git tag (vX.Y.Z)"]
GHACTION[".github/workflows/release.yml"]
BINARIES["Build binaries (all platforms)"]
DOCKERIMAGES["Build Docker images (amd64, arm64)"]
TARBALLS["Create .tar.gz packages"]
MANIFESTS["Create multi-arch image manifests"]
LINUX_AMD64["linux-amd64"]
LINUX_ARM64["linux-arm64"]
DARWIN_AMD64["darwin-amd64"]
DARWIN_ARM64["darwin-arm64"]
WINDOWS_AMD64["windows-amd64"]
GITHUBREL["GitHub Releases"]
DOCKERHUB["Docker Hub"]
GHCR["GitHub Container Registry"]

GHACTION --> BINARIES
GHACTION --> DOCKERIMAGES
BINARIES --> LINUX_AMD64
BINARIES --> LINUX_ARM64
BINARIES --> DARWIN_AMD64
BINARIES --> DARWIN_ARM64
BINARIES --> WINDOWS_AMD64
LINUX_AMD64 --> TARBALLS
LINUX_ARM64 --> TARBALLS
DARWIN_AMD64 --> TARBALLS
DARWIN_ARM64 --> TARBALLS
WINDOWS_AMD64 --> TARBALLS
TARBALLS --> GITHUBREL
MANIFESTS --> DOCKERHUB
MANIFESTS --> GHCR

subgraph Distribution ["Distribution"]
    GITHUBREL
    DOCKERHUB
    GHCR
end

subgraph Platforms ["Platforms"]
    LINUX_AMD64
    LINUX_ARM64
    DARWIN_AMD64
    DARWIN_ARM64
    WINDOWS_AMD64
end

subgraph BuildSteps ["BuildSteps"]
    BINARIES
    DOCKERIMAGES
    TARBALLS
    MANIFESTS
    DOCKERIMAGES --> MANIFESTS
end

subgraph ReleaseTrigger ["ReleaseTrigger"]
    TAG
    GHACTION
    TAG --> GHACTION
end
```

Sources: [.github/workflows/release.yml L22-L142](https://github.com/hyperledger/fabric/blob/57e45d2e/.github/workflows/release.yml#L22-L142)

 [.github/workflows/release.yml L148-L212](https://github.com/hyperledger/fabric/blob/57e45d2e/.github/workflows/release.yml#L148-L212)

 [.github/workflows/release.yml L213-L238](https://github.com/hyperledger/fabric/blob/57e45d2e/.github/workflows/release.yml#L213-L238)

### Release Artifacts

| Artifact | Description | Location |
| --- | --- | --- |
| Binary Packages | `.tar.gz` files with binaries for each platform | GitHub Releases |
| Docker Images | Images for baseos, ccenv, peer, orderer | Docker Hub, GitHub Container Registry |
| Release Notes | Documentation of changes | GitHub Releases |

Binary packages include:

* Fabric binaries (peer, orderer, tools)
* Configuration files
* CCAASBuilder components

Sources: [Makefile L86-L90](https://github.com/hyperledger/fabric/blob/57e45d2e/Makefile#L86-L90)

 [.github/workflows/release.yml L43-L42](https://github.com/hyperledger/fabric/blob/57e45d2e/.github/workflows/release.yml#L43-L42)

 [.github/workflows/release.yml L84-L94](https://github.com/hyperledger/fabric/blob/57e45d2e/.github/workflows/release.yml#L84-L94)

## Installation Tools

For users who do not need to build from source, Fabric provides scripts to download pre-built binaries and images.

### Bootstrap and Install Scripts

* `scripts/bootstrap.sh`: Original installation script
* `scripts/install-fabric.sh`: Enhanced script with argument parsing

These scripts can:

* Download platform-specific Fabric binaries
* Pull Fabric Docker images
* Clone the `fabric-samples` repository

Example usage:

```

```

Sources: [scripts/bootstrap.sh L1-L212](https://github.com/hyperledger/fabric/blob/57e45d2e/scripts/bootstrap.sh#L1-L212)

 [scripts/install-fabric.sh L1-L377](https://github.com/hyperledger/fabric/blob/57e45d2e/scripts/install-fabric.sh#L1-L377)

 [docs/source/install.md L25-L84](https://github.com/hyperledger/fabric/blob/57e45d2e/docs/source/install.md#L25-L84)

## Conclusion

This document provided a comprehensive overview of building and developing Hyperledger Fabric. By following these instructions, you should be able to set up a development environment, build the Fabric components, run tests, and understand the release process.

For more specific information on developing applications that use Fabric, refer to other documentation sections on chaincode development, network configuration, and application development using the Gateway SDK.