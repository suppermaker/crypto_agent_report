# Semi-Honest Client-Server Model

> **Relevant source files**
> * [debug/application/neural_network/2pc/neural_network_client.py](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/debug/application/neural_network/2pc/neural_network_client.py)
> * [debug/application/neural_network/2pc/neural_network_server.py](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/debug/application/neural_network/2pc/neural_network_server.py)
> * [debug/crypto/primitives/arithmetic_secret_sharing/test_ass_client.py](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/debug/crypto/primitives/arithmetic_secret_sharing/test_ass_client.py)
> * [debug/crypto/primitives/arithmetic_secret_sharing/test_ass_server.py](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/debug/crypto/primitives/arithmetic_secret_sharing/test_ass_server.py)

This document covers the 2-party semi-honest client-server implementation in NssMPClib, which enables secure computation between two parties under the semi-honest adversarial model. The implementation supports arithmetic secret sharing protocols and neural network applications where one party acts as a server (typically holding the model) and another as a client (providing input data).

For 3-party honest majority protocols, see [Honest Majority Model](/XidianNSS/NssMPClib/5.2-honest-majority-model). For the foundational party management system, see [Party Base Classes](/XidianNSS/NssMPClib/5.1-party-base-classes).

## Architecture Overview

The semi-honest client-server model is built around the `SemiHonestCS` class, which manages 2-party computation protocols using arithmetic secret sharing. The architecture supports both cryptographic primitive testing and real-world applications like secure neural network inference.

```mermaid
flowchart TD

CLIENT["SemiHonestCS(type='client')"]
CLIENT_APP["Client Application"]
CLIENT_DATA["Input Data/Shares"]
SERVER["SemiHonestCS(type='server')"]
SERVER_APP["Server Application"]
SERVER_MODEL["Model/Parameters"]
SEND["send()"]
RECEIVE["receive()"]
ONLINE["online()"]
CLOSE["close()"]
MUL_PROVIDER["Multiplication Provider"]
CMP_PROVIDER["Comparison Provider"]
NONLIN_PROVIDER["Nonlinear Operation Provider"]
ASS["ArithmeticSecretSharing"]
BEAVER["Beaver Triples"]
FSS_KEYS["FSS Keys"]

CLIENT --> SEND
SERVER --> RECEIVE
CLIENT --> RECEIVE
SERVER --> SEND
CLIENT --> MUL_PROVIDER
SERVER --> MUL_PROVIDER
CLIENT --> CMP_PROVIDER
SERVER --> CMP_PROVIDER
CLIENT --> NONLIN_PROVIDER
SERVER --> NONLIN_PROVIDER
MUL_PROVIDER --> BEAVER
CMP_PROVIDER --> FSS_KEYS
ASS --> MUL_PROVIDER
ASS --> CMP_PROVIDER
CLIENT_DATA --> ASS
SERVER_MODEL --> ASS

subgraph subGraph4 ["Secret Sharing Operations"]
    ASS
    BEAVER
    FSS_KEYS
end

subgraph subGraph3 ["Provider System"]
    MUL_PROVIDER
    CMP_PROVIDER
    NONLIN_PROVIDER
end

subgraph subGraph2 ["Communication Layer"]
    SEND
    RECEIVE
    ONLINE
    CLOSE
end

subgraph subGraph1 ["Server Side"]
    SERVER
    SERVER_APP
    SERVER_MODEL
    SERVER_APP --> SERVER
end

subgraph subGraph0 ["Client Side"]
    CLIENT
    CLIENT_APP
    CLIENT_DATA
    CLIENT_APP --> CLIENT
end
```

Sources: [debug/crypto/primitives/arithmetic_secret_sharing/test_ass_client.py L13-L17](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/debug/crypto/primitives/arithmetic_secret_sharing/test_ass_client.py#L13-L17)

 [debug/crypto/primitives/arithmetic_secret_sharing/test_ass_server.py L15-L19](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/debug/crypto/primitives/arithmetic_secret_sharing/test_ass_server.py#L15-L19)

 [debug/application/neural_network/2pc/neural_network_client.py L14-L16](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/debug/application/neural_network/2pc/neural_network_client.py#L14-L16)

## SemiHonestCS Implementation

The `SemiHonestCS` class serves as the core party implementation for 2-party semi-honest protocols. Each party is instantiated with a specific type ('client' or 'server') and configured with the necessary cryptographic providers.

### Party Initialization and Configuration

```mermaid
sequenceDiagram
  participant Application
  participant SemiHonestCS
  participant Provider System
  participant Network Layer

  Application->>SemiHonestCS: "SemiHonestCS(type='client/server')"
  SemiHonestCS->>Provider System: "set_multiplication_provider()"
  SemiHonestCS->>Provider System: "set_comparison_provider()"
  SemiHonestCS->>Provider System: "set_nonlinear_operation_provider()"
  SemiHonestCS->>Network Layer: "online()"
  note over SemiHonestCS: Ready for computation
  Application->>SemiHonestCS: "PartyRuntime(party)"
  note over SemiHonestCS: Runtime context established
```

The initialization process involves:

* Creating a party instance with specified type
* Setting up cryptographic operation providers
* Establishing network connections
* Creating a runtime context for secure operations

Sources: [debug/crypto/primitives/arithmetic_secret_sharing/test_ass_client.py L13-L17](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/debug/crypto/primitives/arithmetic_secret_sharing/test_ass_client.py#L13-L17)

 [debug/crypto/primitives/arithmetic_secret_sharing/test_ass_server.py L15-L19](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/debug/crypto/primitives/arithmetic_secret_sharing/test_ass_server.py#L15-L19)

### Communication Protocol

The communication between client and server follows a structured protocol for sharing data and coordinating computations:

| Operation | Client Role | Server Role | Data Flow |
| --- | --- | --- | --- |
| **Data Sharing** | Receives shares | Sends shares | Server → Client |
| **Computation** | Participates in protocols | Coordinates protocols | Bidirectional |
| **Result Restoration** | Receives final results | Computes final results | Server → Client |

The communication primitives include:

* `send()`: Transmit data to the other party
* `receive()`: Receive data from the other party
* `online()`: Establish network connections
* `close()`: Terminate connections

Sources: [debug/crypto/primitives/arithmetic_secret_sharing/test_ass_client.py L19-L25](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/debug/crypto/primitives/arithmetic_secret_sharing/test_ass_client.py#L19-L25)

 [debug/crypto/primitives/arithmetic_secret_sharing/test_ass_server.py L28-L35](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/debug/crypto/primitives/arithmetic_secret_sharing/test_ass_server.py#L28-L35)

## Arithmetic Secret Sharing Operations

The semi-honest client-server model supports a comprehensive set of arithmetic secret sharing operations through the `ArithmeticSecretSharing` class:

### Basic Operations

```mermaid
flowchart TD

PLAIN["Plain Data"]
RING["RingTensor.convert_to_ring()"]
SHARE["ArithmeticSecretSharing.share()"]
ADD["Addition (+)"]
MUL["Multiplication (*)"]
MATMUL["Matrix Multiplication (@)"]
DIV["Division (/)"]
CMP["Comparisons (>=, <=, ==, >, <)"]
EXP["Exponential"]
RSQRT["Inverse Square Root"]
RESTORE["restore()"]
CONVERT["convert_to_real_field()"]
RESULT["Final Result"]

SHARE --> ADD
SHARE --> MUL
SHARE --> MATMUL
SHARE --> DIV
SHARE --> CMP
SHARE --> EXP
SHARE --> RSQRT
ADD --> RESTORE
MUL --> RESTORE
MATMUL --> RESTORE
DIV --> RESTORE
CMP --> RESTORE
EXP --> RESTORE
RSQRT --> RESTORE

subgraph subGraph2 ["Output Processing"]
    RESTORE
    CONVERT
    RESULT
    RESTORE --> CONVERT
    CONVERT --> RESULT
end

subgraph subGraph1 ["Secure Operations"]
    ADD
    MUL
    MATMUL
    DIV
    CMP
    EXP
    RSQRT
end

subgraph subGraph0 ["Input Processing"]
    PLAIN
    RING
    SHARE
    PLAIN --> RING
    RING --> SHARE
end
```

### Operation Implementation Details

The operations are implemented with the following characteristics:

* **Addition**: Local operation, no communication required
* **Multiplication**: Uses Beaver triples via `MatmulTriples` provider
* **Comparisons**: Utilizes Function Secret Sharing (FSS) keys
* **Division**: Implements secure division protocols
* **Advanced Functions**: Supports `exp()` and `rsqrt()` operations

Sources: [debug/crypto/primitives/arithmetic_secret_sharing/test_ass_client.py L46-L113](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/debug/crypto/primitives/arithmetic_secret_sharing/test_ass_client.py#L46-L113)

 [debug/crypto/primitives/arithmetic_secret_sharing/test_ass_server.py L66-L178](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/debug/crypto/primitives/arithmetic_secret_sharing/test_ass_server.py#L66-L178)

## Neural Network Application

The semi-honest client-server model supports secure neural network inference through the `NeuralNetworkCS` class, demonstrating a practical application of the cryptographic protocols.

### Application Architecture

```mermaid
sequenceDiagram
  participant neural_network_client.py
  participant NeuralNetworkCS(client)
  participant NeuralNetworkCS(server)
  participant neural_network_server.py

  neural_network_server.py->>NeuralNetworkCS(server): "Load AlexNet model"
  neural_network_server.py->>NeuralNetworkCS(server): "share_model(net)"
  NeuralNetworkCS(server)->>NeuralNetworkCS(client): "Send shared parameters"
  NeuralNetworkCS(client)->>neural_network_client.py: "receive()"
  neural_network_client.py->>neural_network_client.py: "Load test data (CIFAR10)"
  neural_network_client.py->>neural_network_client.py: "share_data(images)"
  NeuralNetworkCS(client)->>NeuralNetworkCS(server): "Send shared data"
  neural_network_client.py->>NeuralNetworkCS(client): "inference(net, shared_data)"
  NeuralNetworkCS(client)-->>NeuralNetworkCS(server): "Secure computation protocols"
  NeuralNetworkCS(client)->>neural_network_client.py: "Return results"
  neural_network_client.py->>neural_network_client.py: "Compute accuracy"
```

### Implementation Components

The neural network application consists of several key components:

| Component | File | Purpose |
| --- | --- | --- |
| **Client Application** | `neural_network_client.py` | Handles input data and receives model parameters |
| **Server Application** | `neural_network_server.py` | Manages pre-trained model and coordinates inference |
| **Data Sharing** | `nn.utils.share_data()` | Splits input data into secret shares |
| **Model Sharing** | `nn.utils.share_model()` | Distributes model parameters securely |
| **Secure Inference** | `client.inference()` | Performs forward pass on shared data |

### Key Features

* **Model Privacy**: Server's model parameters remain secret
* **Data Privacy**: Client's input data remains secret
* **Batch Processing**: Supports processing multiple test samples
* **Accuracy Validation**: Computes and reports classification accuracy
* **CIFAR10 Integration**: Uses standard dataset for evaluation

Sources: [debug/application/neural_network/2pc/neural_network_client.py L13-L58](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/debug/application/neural_network/2pc/neural_network_client.py#L13-L58)

 [debug/application/neural_network/2pc/neural_network_server.py L10-L28](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/debug/application/neural_network/2pc/neural_network_server.py#L10-L28)

## Provider System Integration

The semi-honest client-server model integrates with the auxiliary parameter provider system to enable secure operations:

```mermaid
flowchart TD

MUL_PROV["Multiplication Provider"]
CMP_PROV["Comparison Provider"]
NONLIN_PROV["Nonlinear Provider"]
BEAVER_GEN["Beaver Triple Generation"]
FSS_GEN["FSS Key Generation"]
HE_GEN["Homomorphic Encryption"]
MAT_TRIPLES["MatmulTriples"]
FSS_KEYS["FSS Keys"]
MAC_KEYS["MAC Keys"]
ASS_MUL["Matrix Multiplication (@)"]
ASS_CMP["Secure Comparisons"]

MUL_PROV --> MAT_TRIPLES
CMP_PROV --> FSS_KEYS
CMP_PROV --> MAC_KEYS
BEAVER_GEN --> MAT_TRIPLES
FSS_GEN --> FSS_KEYS
HE_GEN --> MAT_TRIPLES
MAT_TRIPLES --> ASS_MUL
FSS_KEYS --> ASS_CMP

subgraph subGraph2 ["Runtime Parameters"]
    MAT_TRIPLES
    FSS_KEYS
    MAC_KEYS
end

subgraph subGraph1 ["Parameter Sources"]
    BEAVER_GEN
    FSS_GEN
    HE_GEN
end

subgraph subGraph0 ["Provider Types"]
    MUL_PROV
    CMP_PROV
    NONLIN_PROV
end
```

### Provider Configuration

Each `SemiHonestCS` party must configure its providers before participating in secure computations:

1. **Multiplication Provider**: Manages Beaver triples for secure multiplication
2. **Comparison Provider**: Handles FSS keys for secure comparisons
3. **Nonlinear Operation Provider**: Supports advanced mathematical functions

The provider system enables offline parameter generation and online computation phases, optimizing performance for repeated operations.

Sources: [debug/crypto/primitives/arithmetic_secret_sharing/test_ass_client.py L14-L16](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/debug/crypto/primitives/arithmetic_secret_sharing/test_ass_client.py#L14-L16)

 [debug/crypto/primitives/arithmetic_secret_sharing/test_ass_server.py L16-L18](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/debug/crypto/primitives/arithmetic_secret_sharing/test_ass_server.py#L16-L18)

 [debug/crypto/primitives/arithmetic_secret_sharing/test_ass_client.py L61-L62](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/debug/crypto/primitives/arithmetic_secret_sharing/test_ass_client.py#L61-L62)

 [debug/crypto/primitives/arithmetic_secret_sharing/test_ass_server.py L89-L92](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/debug/crypto/primitives/arithmetic_secret_sharing/test_ass_server.py#L89-L92)

## Runtime Management

The semi-honest client-server model uses the `PartyRuntime` context manager to coordinate party lifecycles and ensure proper resource management:

```mermaid
stateDiagram-v2
    [*] --> Initialized : "SemiHonestCS(type)"
    Initialized --> ProvidersSet : "set_*_provider()"
    ProvidersSet --> Online : "online()"
    Online --> RuntimeActive : "PartyRuntime(party)"
    RuntimeActive --> Computing : "Secure operations"
    Computing --> Cleanup : "Runtime context exit"
    Cleanup --> Closed : "close()"
    Closed --> [*] : "close()"
```

The runtime management ensures:

* Proper initialization sequence
* Resource allocation and cleanup
* Network connection management
* Provider synchronization

Sources: [debug/crypto/primitives/arithmetic_secret_sharing/test_ass_client.py L26](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/debug/crypto/primitives/arithmetic_secret_sharing/test_ass_client.py#L26-L26)

 [debug/crypto/primitives/arithmetic_secret_sharing/test_ass_server.py L37](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/debug/crypto/primitives/arithmetic_secret_sharing/test_ass_server.py#L37-L37)

 [debug/application/neural_network/2pc/neural_network_client.py L16](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/debug/application/neural_network/2pc/neural_network_client.py#L16-L16)