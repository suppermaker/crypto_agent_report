# Chaincode Execution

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
> * [internal/peer/node/start.go](https://github.com/hyperledger/fabric/blob/57e45d2e/internal/peer/node/start.go)
> * [internal/peer/node/start_test.go](https://github.com/hyperledger/fabric/blob/57e45d2e/internal/peer/node/start_test.go)
> * [sampleconfig/core.yaml](https://github.com/hyperledger/fabric/blob/57e45d2e/sampleconfig/core.yaml)

This page documents the execution model for chaincode (smart contracts) in Hyperledger Fabric, focusing on the runtime architecture, container/external service management, transaction simulation, and endorsement. It is intended for technical readers who need to understand how chaincode is launched, invoked, and managed by the peer node.

For information about chaincode lifecycle management (installation, approval, commit), see the relevant lifecycle documentation.

---

## Chaincode Execution Model Overview

Chaincode in Fabric is user-defined business logic that runs in an isolated environment, either as a container or as an external service. Chaincode execution is triggered by transaction proposals, which are simulated and endorsed by peers before being ordered and committed.

**Key properties:**

* Chaincode runs outside the peer process, communicating via gRPC.
* Each chaincode instance is managed by the peer's `ChaincodeSupport` subsystem.
* Chaincode can be launched in Docker containers, as external services, or in-process (for system chaincodes).
* Transaction simulation and endorsement are performed by the peer's endorser service.

---

### Diagram: Chaincode Execution Flow and Code Entities

```mermaid
flowchart TD

A["Endorser (core/endorser/endorser.go)"]
B["ChaincodeSupport (core/chaincode/chaincode_support.go)"]
C["ContainerRuntime (core/chaincode/runtime_launcher.go)"]
D["DockerVM / ExternalBuilder (core/container/dockercontroller.go, core/container/externalbuilder/)"]
E["Chaincode Handler (core/chaincode/handler.go)"]
F["Chaincode Container/Service"]

F --> E
E --> F

subgraph subGraph0 ["Peer Node"]
    A
    B
    C
    D
    E
    A --> B
    B --> C
    C --> D
    D --> E
    A --> B
    B --> E
end
```

**Sources:**

* [core/endorser/endorser.go](https://github.com/hyperledger/fabric/blob/57e45d2e/core/endorser/endorser.go)
* [core/chaincode/chaincode_support.go](https://github.com/hyperledger/fabric/blob/57e45d2e/core/chaincode/chaincode_support.go)
* [core/chaincode/handler.go](https://github.com/hyperledger/fabric/blob/57e45d2e/core/chaincode/handler.go)
* [internal/peer/node/start.go](https://github.com/hyperledger/fabric/blob/57e45d2e/internal/peer/node/start.go)

---

## Chaincode Launch and Runtime Management

Chaincode execution is managed by the `ChaincodeSupport` component, which is responsible for launching, tracking, and communicating with chaincode instances.

### Launch Process

1. **Launch Request**: When a transaction proposal requires chaincode execution, `ChaincodeSupport.Launch(ccid)` is called.
2. **Runtime Selection**: The peer determines whether to launch the chaincode in a Docker container, as an external service, or in-process (for system chaincodes).
3. **Container/Service Startup**: The appropriate runtime (e.g., `DockerVM`, `ExternalBuilder`) is invoked to start the chaincode.
4. **gRPC Registration**: The chaincode process connects back to the peer via gRPC and registers itself.
5. **Handler Establishment**: A `Handler` instance is created to manage the bidirectional gRPC stream.

#### Key Code Entities

| Component | File/Type | Role |
| --- | --- | --- |
| ChaincodeSupport | `core/chaincode/chaincode_support.go` | Main entry point for chaincode execution |
| ContainerRuntime | `core/chaincode/runtime_launcher.go` | Launches chaincode containers/services |
| DockerVM | `core/container/dockercontroller.go` | Manages Docker-based chaincode |
| ExternalBuilder | `core/container/externalbuilder/` | Manages external chaincode services |
| Handler | `core/chaincode/handler.go` | Manages gRPC stream with chaincode |

**Sources:**

* [core/chaincode/chaincode_support.go L59-L100](https://github.com/hyperledger/fabric/blob/57e45d2e/core/chaincode/chaincode_support.go#L59-L100)
* [core/chaincode/handler.go L99-L161](https://github.com/hyperledger/fabric/blob/57e45d2e/core/chaincode/handler.go#L99-L161)
* [internal/peer/node/start.go L639-L700](https://github.com/hyperledger/fabric/blob/57e45d2e/internal/peer/node/start.go#L639-L700)

---

### Diagram: Chaincode Launch Sequence (Code-Centric)

```mermaid
sequenceDiagram
  participant Endorser.ProcessProposal
  participant ChaincodeSupport.Launch
  participant ContainerRuntime/Launcher
  participant Handler
  participant Chaincode Process

  Endorser.ProcessProposal->>ChaincodeSupport.Launch: Launch(ccid)
  ChaincodeSupport.Launch->>ContainerRuntime/Launcher: Start(ccid)
  ContainerRuntime/Launcher->>Chaincode Process: Start process/container
  Chaincode Process->>ChaincodeSupport.Launch: gRPC Register()
  ChaincodeSupport.Launch->>Handler: Create Handler
  Handler-->>Chaincode Process: gRPC stream established
  ChaincodeSupport.Launch-->>Endorser.ProcessProposal: Handler ready
```

**Sources:**

* [core/chaincode/chaincode_support.go L82-L100](https://github.com/hyperledger/fabric/blob/57e45d2e/core/chaincode/chaincode_support.go#L82-L100)
* [core/chaincode/handler.go L382-L451](https://github.com/hyperledger/fabric/blob/57e45d2e/core/chaincode/handler.go#L382-L451)
* [internal/peer/node/start.go L639-L700](https://github.com/hyperledger/fabric/blob/57e45d2e/internal/peer/node/start.go#L639-L700)

---

## Transaction Simulation and Endorsement

When a client submits a transaction proposal, the peer's endorser service simulates the transaction by invoking the target chaincode. The simulation produces a read-write set (RWSet) and an endorsement signature.

### Execution Path

1. **Proposal Reception**: The endorser receives a proposal via `Endorser.ProcessProposal`.
2. **Simulation Context**: A transaction simulator is created for the proposal.
3. **Chaincode Invocation**: The chaincode is invoked via `ChaincodeSupport.Execute`.
4. **gRPC Communication**: The peer and chaincode communicate over the gRPC stream managed by `Handler`.
5. **RWSet Generation**: The chaincode executes and returns a response, including any state changes.
6. **Endorsement**: The peer signs the response and returns it to the client.

#### Key Functions

* `Endorser.ProcessProposal` ([core/endorser/endorser.go L304-L367](https://github.com/hyperledger/fabric/blob/57e45d2e/core/endorser/endorser.go#L304-L367) )
* `ChaincodeSupport.Execute` ([core/chaincode/chaincode_support.go L168-L171](https://github.com/hyperledger/fabric/blob/57e45d2e/core/chaincode/chaincode_support.go#L168-L171) )
* `Handler.ProcessStream` ([core/chaincode/handler.go L382-L451](https://github.com/hyperledger/fabric/blob/57e45d2e/core/chaincode/handler.go#L382-L451) )

**Sources:**

* [core/endorser/endorser.go L304-L367](https://github.com/hyperledger/fabric/blob/57e45d2e/core/endorser/endorser.go#L304-L367)
* [core/chaincode/chaincode_support.go L168-L171](https://github.com/hyperledger/fabric/blob/57e45d2e/core/chaincode/chaincode_support.go#L168-L171)
* [core/chaincode/handler.go L382-L451](https://github.com/hyperledger/fabric/blob/57e45d2e/core/chaincode/handler.go#L382-L451)

---

### Diagram: Transaction Simulation and Endorsement (Code Entities)

```mermaid
flowchart TD

A["Endorser.ProcessProposal"]
B["ChaincodeSupport.Execute"]
C["Handler (gRPC stream)"]
D["Chaincode Process"]
E["RWSet, Response"]
F["Endorsement (signature)"]

A --> B
B --> C
C --> D
D --> C
C --> B
B --> E
E --> F
```

**Sources:**

* [core/endorser/endorser.go L304-L367](https://github.com/hyperledger/fabric/blob/57e45d2e/core/endorser/endorser.go#L304-L367)
* [core/chaincode/chaincode_support.go L168-L171](https://github.com/hyperledger/fabric/blob/57e45d2e/core/chaincode/chaincode_support.go#L168-L171)
* [core/chaincode/handler.go L382-L451](https://github.com/hyperledger/fabric/blob/57e45d2e/core/chaincode/handler.go#L382-L451)

---

## Chaincode Handler and gRPC Stream

The `Handler` in `core/chaincode/handler.go` manages the lifecycle of the gRPC stream between the peer and the chaincode process. It is responsible for:

* Dispatching messages (invocations, queries, state updates)
* Managing transaction contexts
* Handling keepalive and error conditions
* Enforcing access control for chaincode-to-chaincode calls

**Key Methods:**

* `Handler.ProcessStream` ([core/chaincode/handler.go L382-L451](https://github.com/hyperledger/fabric/blob/57e45d2e/core/chaincode/handler.go#L382-L451) )
* `Handler.handleMessage` ([core/chaincode/handler.go L164-L183](https://github.com/hyperledger/fabric/blob/57e45d2e/core/chaincode/handler.go#L164-L183) )
* `Handler.HandleTransaction` ([core/chaincode/handler.go L247-L287](https://github.com/hyperledger/fabric/blob/57e45d2e/core/chaincode/handler.go#L247-L287) )

**Sources:**

* [core/chaincode/handler.go L99-L161](https://github.com/hyperledger/fabric/blob/57e45d2e/core/chaincode/handler.go#L99-L161)
* [core/chaincode/handler.go L382-L451](https://github.com/hyperledger/fabric/blob/57e45d2e/core/chaincode/handler.go#L382-L451)

---

## Chaincode Execution Configuration

Chaincode execution is configurable via `core.yaml`:

* `chaincode.runtime` and `chaincode.externalBuilders` control the runtime environment.
* `chaincode.executetimeout`, `chaincode.startuptimeout`, and `chaincode.installtimeout` set timeouts for execution, startup, and installation.
* `peer.chaincodeListenAddress` and `peer.chaincodeAddress` define the gRPC endpoints for chaincode connections.

**Example Configuration:**

```yaml
chaincode:
  executetimeout: 30s
  startuptimeout: 300s
  installtimeout: 300s
  externalBuilders:
    - name: ccaas_builder
      path: /opt/hyperledger/ccaas_builder
peer:
  chaincodeListenAddress: 0.0.0.0:7052
  chaincodeAddress: 0.0.0.0:7052
```

**Sources:**

* [sampleconfig/core.yaml L567-L633](https://github.com/hyperledger/fabric/blob/57e45d2e/sampleconfig/core.yaml#L567-L633)

---

## Chaincode Execution Modes

Fabric supports multiple chaincode execution modes:

| Mode | Description | Code Path(s) |
| --- | --- | --- |
| Docker Container | Default mode, chaincode runs in a Docker container | `core/container/dockercontroller.go` |
| External Service | Chaincode runs as an external process, managed by an external builder | `core/container/externalbuilder/` |
| In-Process | Used for system chaincodes (e.g., QSCC, CSCC, _lifecycle) | `core/scc/` |

**Sources:**

* [internal/peer/node/start.go L545-L600](https://github.com/hyperledger/fabric/blob/57e45d2e/internal/peer/node/start.go#L545-L600)
* [core/chaincode/chaincode_support.go L59-L100](https://github.com/hyperledger/fabric/blob/57e45d2e/core/chaincode/chaincode_support.go#L59-L100)

---

## Access Control and Security

* Chaincode execution is subject to access control via the peer's ACL provider.
* Only authorized users can invoke, install, or manage chaincode.
* Chaincode-to-chaincode calls are checked for permissions in `Handler.checkACL`.

**Sources:**

* [core/chaincode/handler.go L351-L370](https://github.com/hyperledger/fabric/blob/57e45d2e/core/chaincode/handler.go#L351-L370)
* [core/chaincode/chaincode_support.go L61-L62](https://github.com/hyperledger/fabric/blob/57e45d2e/core/chaincode/chaincode_support.go#L61-L62)

---

## Summary Table: Main Code Entities

| Symbol/Type | File Path | Description |
| --- | --- | --- |
| `ChaincodeSupport` | core/chaincode/chaincode_support.go | Manages chaincode execution and lifecycle |
| `Handler` | core/chaincode/handler.go | Manages gRPC stream with chaincode |
| `ContainerRuntime` | core/chaincode/runtime_launcher.go | Launches chaincode containers/services |
| `DockerVM` | core/container/dockercontroller.go | Docker-based chaincode runtime |
| `ExternalBuilder` | core/container/externalbuilder/ | External service chaincode runtime |
| `Endorser` | core/endorser/endorser.go | Handles transaction proposals |

**Sources:**

* [core/chaincode/chaincode_support.go L59-L100](https://github.com/hyperledger/fabric/blob/57e45d2e/core/chaincode/chaincode_support.go#L59-L100)
* [core/chaincode/handler.go L99-L161](https://github.com/hyperledger/fabric/blob/57e45d2e/core/chaincode/handler.go#L99-L161)
* [internal/peer/node/start.go L639-L700](https://github.com/hyperledger/fabric/blob/57e45d2e/internal/peer/node/start.go#L639-L700)
* [core/endorser/endorser.go L304-L367](https://github.com/hyperledger/fabric/blob/57e45d2e/core/endorser/endorser.go#L304-L367)

---

## Conclusion

Chaincode (Smart Contracts) in Hyperledger Fabric represents a sophisticated system for deploying, managing, and executing business logic on the blockchain. The chaincode lifecycle provides a decentralized governance model that enables organizations to collaboratively manage chaincode definitions while maintaining isolated execution environments for secure and deterministic transaction processing.

The chaincode system's components work together to provide:

1. Secure installation and execution of chaincode packages
2. Decentralized governance of chaincode definitions
3. Efficient validation of transactions using appropriate policies
4. Proper isolation between different organizations' private data

Understanding the chaincode lifecycle and its components is essential for properly administering a Hyperledger Fabric network and developing effective blockchain applications.