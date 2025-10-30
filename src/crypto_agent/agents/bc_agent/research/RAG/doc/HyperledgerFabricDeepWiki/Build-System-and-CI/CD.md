# Build System and CI/CD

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

This document provides a technical overview of the Hyperledger Fabric build system and its continuous integration/continuous delivery (CI/CD) pipelines. The build system is responsible for compiling, testing, packaging, and releasing the Fabric codebase, while the CI/CD infrastructure automates these processes for every code change and release.

For information about setting up the development environment, see [Installation and Deployment](/hyperledger/fabric/4.2-installation-and-deployment).

---

## System Context: Build, Test, and Release

The build system is centered around the top-level `Makefile`, which orchestrates all build, test, and packaging operations. Supporting files include `go.mod` for dependency management, `tools/go.mod` for build/test tool dependencies, and a set of GitHub Actions workflows for CI/CD automation.

### Diagram: Build System and CI/CD Code Entities

```

```

Sources: [Makefile L1-L383](https://github.com/hyperledger/fabric/blob/57e45d2e/Makefile#L1-L383)

 [go.mod L1-L121](https://github.com/hyperledger/fabric/blob/57e45d2e/go.mod#L1-L121)

 [tools/go.mod L1-L100](https://github.com/hyperledger/fabric/blob/57e45d2e/tools/go.mod#L1-L100)

 [.github/workflows/verify-build.yml L1-L91](https://github.com/hyperledger/fabric/blob/57e45d2e/.github/workflows/verify-build.yml#L1-L91)

 [.github/workflows/release.yml L1-L239](https://github.com/hyperledger/fabric/blob/57e45d2e/.github/workflows/release.yml#L1-L239)

 [.github/workflows/vulnerability-scan.yml L1-L84](https://github.com/hyperledger/fabric/blob/57e45d2e/.github/workflows/vulnerability-scan.yml#L1-L84)

## Makefile Structure and Key Code Entities

The `Makefile` is the entry point for all build, test, and packaging operations. It is organized into the following sections:

* **Variable Definitions**: Build versioning, platform, and environment variables (e.g., `FABRIC_VER`, `BUILD_DIR`, `GO_VER`, `RELEASE_PLATFORMS`).
* **Target Dependencies**: Defines dependencies between build, test, and utility targets.
* **Build Targets**: Rules for compiling native binaries and building Docker images.
* **Test Targets**: Rules for running unit tests, integration tests, and code quality checks.
* **Release Targets**: Rules for packaging binaries and images for distribution.
* **Utility Targets**: Helper targets for documentation, cleaning, and tool installation.

The `Makefile` includes:

* `gotools.mk`: Manages Go tool dependencies (e.g., `ginkgo`, `gofumpt`, `staticcheck`).
* `docker-env.mk`: Contains Docker build configuration.

### Diagram: Makefile Targets and Code Entities

```

```

Sources: [Makefile L48-L102](https://github.com/hyperledger/fabric/blob/57e45d2e/Makefile#L48-L102)

 [Makefile L7-L46](https://github.com/hyperledger/fabric/blob/57e45d2e/Makefile#L7-L46)

 [gotools.mk](https://github.com/hyperledger/fabric/blob/57e45d2e/gotools.mk)

 [docker-env.mk](https://github.com/hyperledger/fabric/blob/57e45d2e/docker-env.mk)

## Key Build Targets

The following table summarizes the main `Makefile` targets and their functions:

| Target | Description |
| --- | --- |
| `all` | Builds all targets and runs non-integration tests |
| `native` | Builds all native binaries |
| `docker` | Builds all Docker images |
| `unit-test` | Runs unit tests |
| `integration-test` | Runs integration tests |
| `basic-checks` | Runs code quality checks (lint, license, spelling) |
| `linter` | Runs all code linters |
| `gotools` | Installs required Go tools |
| `release` | Builds release packages for the host platform |
| `release-all` | Builds release packages for all platforms |
| `docs` | Builds documentation in HTML format |
| `clean`, `clean-all` | Cleans build artifacts and persistent state |

Sources: [Makefile L7-L46](https://github.com/hyperledger/fabric/blob/57e45d2e/Makefile#L7-L46)

 [Makefile L112-L382](https://github.com/hyperledger/fabric/blob/57e45d2e/Makefile#L112-L382)

## Building Native Binaries

The build system compiles the following native executables:

* `peer`
* `orderer`
* `configtxgen`
* `configtxlator`
* `cryptogen`
* `discover`
* `ledgerutil`
* `osnadmin`

All binaries are built with:

```
make native
```

To build a specific binary:

```markdown
make peer
make orderer
make configtxgen
# etc.
```

Binaries are output to the `build/bin/` directory.

### Diagram: Native Binary Build Flow

```

```

Sources: [Makefile L226-L240](https://github.com/hyperledger/fabric/blob/57e45d2e/Makefile#L226-L240)

## Docker Image Creation

The build system can create the following Docker images:

* `fabric-baseos`: Base OS image
* `fabric-ccenv`: Chaincode execution environment
* `fabric-peer`: Peer node
* `fabric-orderer`: Orderer node

To build all images:

```
make docker
```

To build a specific image:

```
make baseos-docker
make ccenv-docker
make peer-docker
make orderer-docker
```

### Diagram: Docker Image Build Targets

```

```

Sources: [Makefile L242-L266](https://github.com/hyperledger/fabric/blob/57e45d2e/Makefile#L242-L266)

 [.github/workflows/release.yml L64-L212](https://github.com/hyperledger/fabric/blob/57e45d2e/.github/workflows/release.yml#L64-L212)

## Release Process and Multi-Platform Packaging

The build system supports packaging for multiple platforms:

* `linux-amd64`
* `linux-arm64`
* `darwin-amd64`
* `darwin-arm64`
* `windows-amd64`

Release targets:

* `make release`: Builds release package for the host platform
* `make release-all`: Builds release packages for all supported platforms

Release artifacts are tarballs containing binaries and configuration files, placed in the `release/` directory.

### Diagram: Release Packaging Flow

```

```

Sources: [Makefile L269-L296](https://github.com/hyperledger/fabric/blob/57e45d2e/Makefile#L269-L296)

 [Makefile L88](https://github.com/hyperledger/fabric/blob/57e45d2e/Makefile#L88-L88)

 [.github/workflows/release.yml L22-L62](https://github.com/hyperledger/fabric/blob/57e45d2e/.github/workflows/release.yml#L22-L62)

## Testing and Quality Checks

The build system provides targets for:

* **Unit tests**: `make unit-test`
* **Integration tests**: `make integration-test`
* **Code quality checks**: `make basic-checks`, `make linter`, `make verify`

Integration test suites are parameterized via the `INTEGRATION_TEST_SUITE` variable.

### Diagram: Test and Check Targets

```

```

Sources: [Makefile L166-L186](https://github.com/hyperledger/fabric/blob/57e45d2e/Makefile#L166-L186)

 [.github/workflows/verify-build.yml L33-L79](https://github.com/hyperledger/fabric/blob/57e45d2e/.github/workflows/verify-build.yml#L33-L79)

## Continuous Integration and Delivery (CI/CD)

Fabric uses GitHub Actions workflows for CI/CD automation:

* `.github/workflows/verify-build.yml`: Runs on every push and pull request. Performs basic checks, unit tests, and integration tests.
* `.github/workflows/release.yml`: Runs on tagged releases. Builds binaries and Docker images for all platforms, and creates GitHub releases.
* `.github/workflows/vulnerability-scan.yml`: Periodically scans dependencies for vulnerabilities.

### Diagram: CI/CD Workflow and Code Entities

```

```

Sources: [.github/workflows/verify-build.yml L5-L91](https://github.com/hyperledger/fabric/blob/57e45d2e/.github/workflows/verify-build.yml#L5-L91)

 [.github/workflows/release.yml L5-L239](https://github.com/hyperledger/fabric/blob/57e45d2e/.github/workflows/release.yml#L5-L239)

 [.github/workflows/vulnerability-scan.yml L5-L84](https://github.com/hyperledger/fabric/blob/57e45d2e/.github/workflows/vulnerability-scan.yml#L5-L84)

## Build System Environment Variables

The build system uses environment variables to control build and test behavior:

| Variable | Description | Default |
| --- | --- | --- |
| `FABRIC_VER` | Fabric version | 3.1.1 |
| `UBUNTU_VER` | Ubuntu version for Docker images | 24.04 |
| `GO_TAGS` | Go build tags | (none) |
| `BUILD_DIR` | Build output directory | build |
| `DOCKER_NS` | Docker namespace | hyperledger |
| `INTEGRATION_TEST_SUITE` | Integration test suite to run | (all) |
| `TEST_PKGS` | Go packages to test | (all) |

Example usage:

```
FABRIC_VER=3.2.0 make native
INTEGRATION_TEST_SUITE="raft" make integration-test
TEST_PKGS="github.com/hyperledger/fabric/core/ledger/..." make unit-test
```

Sources: [Makefile L48-L89](https://github.com/hyperledger/fabric/blob/57e45d2e/Makefile#L48-L89)

 [docs/source/dev-setup/build.rst L47-L63](https://github.com/hyperledger/fabric/blob/57e45d2e/docs/source/dev-setup/build.rst#L47-L63)

## Build Tools and Go Toolchain

The build system manages Go-based tools for testing and code quality via `gotools.mk` and `tools/go.mod`. Key tools include:

* `ginkgo`: Integration test runner
* `gofumpt`: Code formatter
* `goimports`: Import management
* `staticcheck`: Static analysis
* `golint`: Linting
* `swagger`: API documentation
* `counterfeiter`, `mockery`: Mock generation

Install all tools with:

```
make gotools
```

### Diagram: Go Tool Installation

```

```

Sources: [gotools.mk](https://github.com/hyperledger/fabric/blob/57e45d2e/gotools.mk)

 [tools/go.mod L5-L20](https://github.com/hyperledger/fabric/blob/57e45d2e/tools/go.mod#L5-L20)

## Prerequisites

Required software for building and testing Fabric:

* **Go**: Version specified in `go.mod` (currently Go 1.25.2)
* **Docker**: For building and running images
* **GNU Make**: For running the build system
* **Git**: For source control
* **SoftHSM**: For PKCS#11 integration tests (optional)

For setup instructions, see [Installation and Deployment](/hyperledger/fabric/4.2-installation-and-deployment).

Sources: [go.mod L3](https://github.com/hyperledger/fabric/blob/57e45d2e/go.mod#L3-L3)

 [docs/source/prereqs.md L1-L161](https://github.com/hyperledger/fabric/blob/57e45d2e/docs/source/prereqs.md#L1-L161)

 [docs/source/dev-setup/devenv.rst L6-L30](https://github.com/hyperledger/fabric/blob/57e45d2e/docs/source/dev-setup/devenv.rst#L6-L30)

 [vagrant/golang.sh L8](https://github.com/hyperledger/fabric/blob/57e45d2e/vagrant/golang.sh#L8-L8)

## Common Development Workflows

Typical developer workflows:

* **Full Build and Test**: ``` make clean all make unit-test make integration-test ```
* **Quick Local Testing**: ``` make peer orderer make verify ```
* **Build Docker Images**: ``` make baseos-docker peer-docker orderer-docker ```
* **Create Release Packages**: ``` make release ```
* **Run Checks Before Commit**: ``` make basic-checks make desk-check ```

Sources: [Makefile L112-L126](https://github.com/hyperledger/fabric/blob/57e45d2e/Makefile#L112-L126)

 [docs/source/dev-setup/build.rst L8-L46](https://github.com/hyperledger/fabric/blob/57e45d2e/docs/source/dev-setup/build.rst#L8-L46)

## Troubleshooting

Common build and test issues:

* **Missing Go Tools**: Run `make gotools` to install required tools.
* **Docker Permission Issues**: Ensure your user is in the `docker` group.
* **Integration Test Failures**: Check logs in the `build/integration` directory.
* **SoftHSM Configuration**: Set environment variables for PKCS#11 tests: ```javascript export PKCS11_LIB=/path/to/libsofthsm2.so export PKCS11_PIN=98765432 export PKCS11_LABEL="ForFabric" ```

Sources: [docs/source/dev-setup/devenv.rst L81-L130](https://github.com/hyperledger/fabric/blob/57e45d2e/docs/source/dev-setup/devenv.rst#L81-L130)

## Conclusion

The Hyperledger Fabric build system provides a comprehensive set of tools and commands for building, testing, and packaging the Fabric codebase. By using the Makefile targets described in this document, developers can easily compile native binaries, create Docker images, run tests, and prepare release packages.

For more information on related topics, see:

* [Installation and Setup](/hyperledger/fabric/4.2-installation-and-deployment)
* [Testing Framework](/hyperledger/fabric/4.3-testing-framework)