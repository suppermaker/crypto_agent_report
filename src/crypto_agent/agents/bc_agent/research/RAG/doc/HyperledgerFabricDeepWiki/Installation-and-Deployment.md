# Installation and Deployment

> **Relevant source files**
> * [.github/PULL_REQUEST_TEMPLATE.md](https://github.com/hyperledger/fabric/blob/57e45d2e/.github/PULL_REQUEST_TEMPLATE.md)
> * [CHANGELOG.md](https://github.com/hyperledger/fabric/blob/57e45d2e/CHANGELOG.md)
> * [README.md](https://github.com/hyperledger/fabric/blob/57e45d2e/README.md)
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
> * [docs/source/install.md](https://github.com/hyperledger/fabric/blob/57e45d2e/docs/source/install.md)
> * [docs/source/peer_event_services.rst](https://github.com/hyperledger/fabric/blob/57e45d2e/docs/source/peer_event_services.rst)
> * [docs/source/pluggable_endorsement_and_validation.rst](https://github.com/hyperledger/fabric/blob/57e45d2e/docs/source/pluggable_endorsement_and_validation.rst)
> * [docs/source/private-data-arch.rst](https://github.com/hyperledger/fabric/blob/57e45d2e/docs/source/private-data-arch.rst)
> * [docs/source/private-data/private-data.md](https://github.com/hyperledger/fabric/blob/57e45d2e/docs/source/private-data/private-data.md)
> * [docs/source/private_data_tutorial.rst](https://github.com/hyperledger/fabric/blob/57e45d2e/docs/source/private_data_tutorial.rst)
> * [docs/source/releases.rst](https://github.com/hyperledger/fabric/blob/57e45d2e/docs/source/releases.rst)
> * [docs/source/secured_asset_transfer/secured_private_asset_transfer_tutorial.md](https://github.com/hyperledger/fabric/blob/57e45d2e/docs/source/secured_asset_transfer/secured_private_asset_transfer_tutorial.md)
> * [docs/source/secured_asset_transfer/transfer_assets_1.png](https://github.com/hyperledger/fabric/blob/57e45d2e/docs/source/secured_asset_transfer/transfer_assets_1.png)
> * [docs/source/secured_asset_transfer/transfer_assets_2.png](https://github.com/hyperledger/fabric/blob/57e45d2e/docs/source/secured_asset_transfer/transfer_assets_2.png)
> * [docs/source/secured_asset_transfer/transfer_assets_3.png](https://github.com/hyperledger/fabric/blob/57e45d2e/docs/source/secured_asset_transfer/transfer_assets_3.png)
> * [docs/source/secured_asset_transfer/transfer_assets_images.pptx](https://github.com/hyperledger/fabric/blob/57e45d2e/docs/source/secured_asset_transfer/transfer_assets_images.pptx)
> * [docs/source/style-guides/go-style.md](https://github.com/hyperledger/fabric/blob/57e45d2e/docs/source/style-guides/go-style.md)
> * [docs/source/test_network.md](https://github.com/hyperledger/fabric/blob/57e45d2e/docs/source/test_network.md)
> * [docs/source/whatsnew.rst](https://github.com/hyperledger/fabric/blob/57e45d2e/docs/source/whatsnew.rst)
> * [integration/README.rst](https://github.com/hyperledger/fabric/blob/57e45d2e/integration/README.rst)
> * [release_notes/v3.1.1.md](https://github.com/hyperledger/fabric/blob/57e45d2e/release_notes/v3.1.1.md)
> * [scripts/bootstrap.sh](https://github.com/hyperledger/fabric/blob/57e45d2e/scripts/bootstrap.sh)
> * [scripts/changelog.sh](https://github.com/hyperledger/fabric/blob/57e45d2e/scripts/changelog.sh)
> * [scripts/check_trailingspaces.sh](https://github.com/hyperledger/fabric/blob/57e45d2e/scripts/check_trailingspaces.sh)
> * [scripts/install-fabric.sh](https://github.com/hyperledger/fabric/blob/57e45d2e/scripts/install-fabric.sh)

This page documents the installation and deployment process for Hyperledger Fabric, including automated setup scripts, test network orchestration, and deployment patterns for both development and production. It covers the relationship between installation scripts, the `fabric-samples` repository, Docker images, binaries, and the test network automation. For production deployment, see the deployment guide in section [3] of this wiki.

## Overview

Hyperledger Fabric provides automated scripts to install all required components and to deploy a test network for development and testing. The process includes:

* Downloading the `fabric-samples` repository
* Downloading platform-specific CLI binaries and configuration files
* Downloading and tagging Docker images for Fabric components
* Orchestrating a test network using scripts in `fabric-samples/test-network`

The following diagram shows the relationship between installation scripts, code entities, and resulting artifacts:

**Diagram: Installation and Deployment Artifacts and Code Entities**

```

```

Sources: [scripts/install-fabric.sh L9-L377](https://github.com/hyperledger/fabric/blob/57e45d2e/scripts/install-fabric.sh#L9-L377)

 [scripts/bootstrap.sh L1-L213](https://github.com/hyperledger/fabric/blob/57e45d2e/scripts/bootstrap.sh#L1-L213)

 [docs/source/install.md L9-L82](https://github.com/hyperledger/fabric/blob/57e45d2e/docs/source/install.md#L9-L82)

 [docs/source/test_network.md L31-L36](https://github.com/hyperledger/fabric/blob/57e45d2e/docs/source/test_network.md#L31-L36)

## Prerequisites

Before installing Hyperledger Fabric, ensure your system has the following software installed:

| Component | Purpose |
| --- | --- |
| Git | Clone repositories |
| cURL | Download scripts and binaries |
| Docker | Run Fabric components as containers |
| Docker Compose | Orchestrate multi-container networks |
| Go | Develop and run Go chaincode |
| Node.js, npm | Develop and run JavaScript chaincode |
| Python | Utility scripts (optional) |

For required versions and installation steps, see the official prerequisites documentation.

Sources: [docs/source/install.md L3](https://github.com/hyperledger/fabric/blob/57e45d2e/docs/source/install.md#L3-L3)

 [docs/source/test_network.md L25-L27](https://github.com/hyperledger/fabric/blob/57e45d2e/docs/source/test_network.md#L25-L27)

## Installation Components

The installation process provides the following main components:

* `fabric-samples` repository: Contains sample applications, test network scripts, and configuration files.
* CLI binaries: Tools such as `peer`, `orderer`, `configtxgen`, `cryptogen`, `configtxlator`, `fabric-ca-client`, and others.
* Docker images: Container images for `fabric-peer`, `fabric-orderer`, `fabric-ca`, `fabric-ccenv`, and `fabric-baseos`.

**Diagram: Mapping Installation Artifacts to Code Entities**

```mermaid
flowchart TD

A["test-network/"]
B["network.sh"]
C["docker/"]
D["organizations/"]
E["scripts/"]
F["asset-transfer-basic/"]
G["bin/"]
H["peer"]
I["orderer"]
J["configtxgen"]
K["cryptogen"]
L["configtxlator"]
M["fabric-ca-client"]
N["config/"]
O["core.yaml"]
P["orderer.yaml"]
Q["Docker images"]
R["fabric-peer"]
S["fabric-orderer"]
T["fabric-ca"]
U["fabric-ccenv"]
V["fabric-baseos"]

G --> H
G --> I
G --> J
G --> K
G --> L
G --> M
N --> O
N --> P
Q --> R
Q --> S
Q --> T
Q --> U
Q --> V

subgraph fabric-samples/ ["fabric-samples/"]
    A
    B
    C
    D
    E
    F
    A --> B
    A --> C
    A --> D
    A --> E
end
```

Sources: [scripts/install-fabric.sh L10-L23](https://github.com/hyperledger/fabric/blob/57e45d2e/scripts/install-fabric.sh#L10-L23)

 [scripts/bootstrap.sh L40-L55](https://github.com/hyperledger/fabric/blob/57e45d2e/scripts/bootstrap.sh#L40-L55)

 [scripts/bootstrap.sh L117-L140](https://github.com/hyperledger/fabric/blob/57e45d2e/scripts/bootstrap.sh#L117-L140)

## Automated Installation Scripts

Hyperledger Fabric provides two main scripts for installation:

| Script | Location | Usage | Notes |
| --- | --- | --- | --- |
| `install-fabric.sh` | `scripts/install-fabric.sh` | Recommended | Modern, flexible syntax |
| `bootstrap.sh` | `scripts/bootstrap.sh` | Legacy, still valid | Simpler, fewer options |

### Using install-fabric.sh (Recommended)

* Downloads the `fabric-samples` repository, CLI binaries, and Docker images.
* Allows selection of components: `docker`, `podman`, `binary`, `samples`.
* Supports version selection via `--fabric-version` and `--ca-version`.

Example usage:

```
./install-fabric.sh docker samples binary
./install-fabric.sh --fabric-version 2.5.12 binary
```

### Using bootstrap.sh (Legacy)

* Performs similar actions as `install-fabric.sh`.
* Options: `-d` (skip Docker images), `-s` (skip samples), `-b` (skip binaries).

Example usage:

```
curl -sSL https://raw.githubusercontent.com/hyperledger/fabric/main/scripts/bootstrap.sh | bash -s
```

**Diagram: Script Option Mapping to Actions**

```mermaid
flowchart TD

A["install-fabric.sh"]
B["pull Docker images"]
C["download CLI binaries"]
D["clone fabric-samples"]
E["pull images with podman"]
F["fabric-samples/"]
G["bootstrap.sh"]
H["skip selected steps"]

A --> B
A --> C
A --> D
A --> E
B --> F
C --> F
D --> F
E --> F
G --> B
G --> C
G --> D
G --> H
```

Sources: [scripts/install-fabric.sh L41-L70](https://github.com/hyperledger/fabric/blob/57e45d2e/scripts/install-fabric.sh#L41-L70)

 [scripts/install-fabric.sh L310-L377](https://github.com/hyperledger/fabric/blob/57e45d2e/scripts/install-fabric.sh#L310-L377)

 [docs/source/install.md L25-L78](https://github.com/hyperledger/fabric/blob/57e45d2e/docs/source/install.md#L25-L78)

 [scripts/bootstrap.sh L24-L35](https://github.com/hyperledger/fabric/blob/57e45d2e/scripts/bootstrap.sh#L24-L35)

 [scripts/bootstrap.sh L143-L193](https://github.com/hyperledger/fabric/blob/57e45d2e/scripts/bootstrap.sh#L143-L193)

## Directory Structure After Installation

After running the installation scripts, the resulting directory structure is as follows:

| Path | Description |
| --- | --- |
| `fabric-samples/` | Main samples repository |
| `fabric-samples/bin/` | CLI binaries (`peer`, `orderer`, etc.) |
| `fabric-samples/config/` | Configuration files (`core.yaml`, etc.) |
| `fabric-samples/test-network/` | Test network scripts and configs |
| `fabric-samples/test-network/network.sh` | Main orchestration script |
| `fabric-samples/test-network/docker/` | Docker Compose files |
| `fabric-samples/test-network/organizations/` | Crypto material |
| `fabric-samples/test-network/scripts/` | Utility scripts |
| `fabric-samples/asset-transfer-basic/` | Sample chaincode and apps |

Sources: [docs/source/test_network.md L32-L36](https://github.com/hyperledger/fabric/blob/57e45d2e/docs/source/test_network.md#L32-L36)

 [docs/source/install.md L78-L82](https://github.com/hyperledger/fabric/blob/57e45d2e/docs/source/install.md#L78-L82)

## Setting Up the Development Environment

After installation, set up your environment variables to use the CLI tools and configuration:

```javascript
export PATH=${PWD}/fabric-samples/bin:$PATH
export FABRIC_CFG_PATH=${PWD}/fabric-samples/config/
```

Verify the installation:

```
peer version
```

Sources: [docs/source/deploy_chaincode.md L159-L171](https://github.com/hyperledger/fabric/blob/57e45d2e/docs/source/deploy_chaincode.md#L159-L171)

## Running and Managing the Test Network

The test network is orchestrated by `fabric-samples/test-network/network.sh`. It provides commands to bring up peers, orderers, create channels, and deploy chaincode.

**Diagram: Test Network Orchestration and Script Calls**

```

```

### Basic Workflow

1. Navigate to the test network directory: ``` cd fabric-samples/test-network ```
2. Clean up any previous network state: ``` ./network.sh down ```
3. Bring up the network: ``` ./network.sh up ```
4. Create a channel (default: `mychannel`): ``` ./network.sh createChannel ```
5. Deploy chaincode: ```go ./network.sh deployCC -ccn basic -ccp ../asset-transfer-basic/chaincode-go -ccl go ```
6. Set environment variables for CLI interaction (example for Org1): ```javascript export PATH=${PWD}/../bin:$PATH export FABRIC_CFG_PATH=$PWD/../config/ export CORE_PEER_TLS_ENABLED=true export CORE_PEER_LOCALMSPID=Org1MSP export CORE_PEER_TLS_ROOTCERT_FILE=${PWD}/organizations/peerOrganizations/org1.example.com/peers/peer0.org1.example.com/tls/ca.crt export CORE_PEER_MSPCONFIGPATH=${PWD}/organizations/peerOrganizations/org1.example.com/users/Admin@org1.example.com/msp export CORE_PEER_ADDRESS=localhost:7051 ```

Sources: [docs/source/test_network.md L90-L160](https://github.com/hyperledger/fabric/blob/57e45d2e/docs/source/test_network.md#L90-L160)

 [docs/source/test_network.md L251-L294](https://github.com/hyperledger/fabric/blob/57e45d2e/docs/source/test_network.md#L251-L294)

## Using Certificate Authorities (CAs)

By default, the test network uses `cryptogen` to generate certificates. For a more production-like setup, you can use Fabric Certificate Authorities.

To start the network with CAs:

```
./network.sh up -ca
```

This will start CA containers for each organization and the orderer, and use the Fabric CA client to register and enroll identities.

Sources: [docs/source/test_network.md L391-L505](https://github.com/hyperledger/fabric/blob/57e45d2e/docs/source/test_network.md#L391-L505)

## Troubleshooting and Platform Notes

* **Docker Issues**: Restart Docker if you encounter errors. Remove old containers and images if needed: ``` docker rm -f $(docker ps -aq) docker rmi -f $(docker images -q) ```
* **SELinux Issues**: On Linux distributions with SELinux (e.g., Fedora, RHEL), add `:z` to volume entries in Docker Compose files to avoid permission errors. See the SELinux section in the test network documentation for details.
* **Clean State**: Always run `./network.sh down` before starting a new test network to avoid conflicts from previous runs.

Sources: [docs/source/test_network.md L655-L678](https://github.com/hyperledger/fabric/blob/57e45d2e/docs/source/test_network.md#L655-L678)

 [docs/source/test_network.md L582-L645](https://github.com/hyperledger/fabric/blob/57e45d2e/docs/source/test_network.md#L582-L645)

## Sample Applications

After deploying the test network, you can run sample applications provided in `fabric-samples/asset-transfer-basic/` and other directories. These demonstrate how to connect to the network, submit transactions, and query the ledger.

Example (TypeScript application):

```
cd fabric-samples/asset-transfer-basic/application-gateway-typescript
npm install
npm start
```

Sources: [docs/source/write_first_app.rst L131-L158](https://github.com/hyperledger/fabric/blob/57e45d2e/docs/source/write_first_app.rst#L131-L158)

## Next Steps

After successfully installing Fabric and running the test network, you can proceed with:

1. Learning how to deploy chaincode to a channel - [Deploying a Smart Contract to a Channel](/hyperledger/fabric/4.3-testing-framework)
2. Writing your first application - [Running a Fabric Application](#4.4)
3. Exploring chaincode development - [Writing Your First Chaincode](/hyperledger/fabric/2.4-ledger-and-state-database)

Sources: [docs/source/test_network.md L376-L388](https://github.com/hyperledger/fabric/blob/57e45d2e/docs/source/test_network.md#L376-L388)