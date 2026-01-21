# Applications

> **Relevant source files**
> * [debug/application/neural_network/2pc/neural_network_client.py](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/debug/application/neural_network/2pc/neural_network_client.py)
> * [debug/application/neural_network/2pc/neural_network_server.py](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/debug/application/neural_network/2pc/neural_network_server.py)
> * [debug/crypto/primitives/arithmetic_secret_sharing/test_ass_client.py](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/debug/crypto/primitives/arithmetic_secret_sharing/test_ass_client.py)
> * [debug/crypto/primitives/arithmetic_secret_sharing/test_ass_server.py](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/debug/crypto/primitives/arithmetic_secret_sharing/test_ass_server.py)

NssMPClib provides a comprehensive suite of applications demonstrating secure multiparty computation capabilities. The library supports three main categories of applications: production-ready secure neural network inference, debug applications for testing cryptographic primitives, and tutorial applications for learning MPC concepts.

## Application Categories

| Application Type | Purpose | Key Components | Security Model |
| --- | --- | --- | --- |
| Neural Network Inference | Production secure ML inference | `NeuralNetworkCS`, `AlexNet` | 2PC Semi-Honest |
| Debug Applications | Testing cryptographic primitives | `SemiHonestCS`, `ArithmeticSecretSharing` | 2PC/3PC Testing |
| Tutorial Applications | Learning MPC concepts | Progressive examples | Educational |

For detailed information about secure neural network inference implementations, see [Secure Neural Network Inference](/XidianNSS/NssMPClib/7.1-secure-neural-network-inference).

## Application Architecture Overview

Applications in NssMPClib are built on a layered architecture that abstracts cryptographic protocols from application logic. The architecture enables developers to implement secure applications using familiar PyTorch-like interfaces while leveraging sophisticated MPC protocols underneath.

Diagram: Application Layer Architecture

```mermaid
flowchart TD

NN_CLIENT["neural_network_client.py"]
NN_SERVER["neural_network_server.py"]
ASS_CLIENT["test_ass_client.py"]
ASS_SERVER["test_ass_server.py"]
NNCS["NeuralNetworkCS"]
SHCS["SemiHonestCS"]
ASS["ArithmeticSecretSharing"]
RSS["ReplicatedSecretSharing"]
SHARE_MODEL["nn.utils.share_model"]
SHARE_DATA["nn.utils.share_data"]
LOAD_MODEL["nn.utils.load_model"]
RING_TENSOR["RingTensor"]
PARTY_RUNTIME["PartyRuntime"]

NN_CLIENT --> NNCS
NN_SERVER --> NNCS
ASS_CLIENT --> SHCS
ASS_SERVER --> SHCS
NNCS --> ASS
SHCS --> ASS
NN_CLIENT --> SHARE_DATA
NN_SERVER --> SHARE_MODEL
NN_CLIENT --> LOAD_MODEL
NN_SERVER --> LOAD_MODEL
ASS --> RING_TENSOR
ASS --> PARTY_RUNTIME
RSS --> RING_TENSOR
RSS --> PARTY_RUNTIME

subgraph subGraph4 ["Core Infrastructure"]
    RING_TENSOR
    PARTY_RUNTIME
end

subgraph subGraph3 ["Utility Functions"]
    SHARE_MODEL
    SHARE_DATA
    LOAD_MODEL
end

subgraph subGraph2 ["Secret Sharing Interface"]
    ASS
    RSS
end

subgraph subGraph1 ["Party Management"]
    NNCS
    SHCS
end

subgraph subGraph0 ["Application Layer"]
    NN_CLIENT
    NN_SERVER
    ASS_CLIENT
    ASS_SERVER
end
```

Sources: [debug/application/neural_network/2pc/neural_network_client.py L1-L59](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/debug/application/neural_network/2pc/neural_network_client.py#L1-L59)

 [debug/application/neural_network/2pc/neural_network_server.py L1-L29](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/debug/application/neural_network/2pc/neural_network_server.py#L1-L29)

 [debug/crypto/primitives/arithmetic_secret_sharing/test_ass_client.py L1-L114](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/debug/crypto/primitives/arithmetic_secret_sharing/test_ass_client.py#L1-L114)

 [debug/crypto/primitives/arithmetic_secret_sharing/test_ass_server.py L1-L179](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/debug/crypto/primitives/arithmetic_secret_sharing/test_ass_server.py#L1-L179)

## Secure Neural Network Inference

NssMPClib's primary application is secure neural network inference, which enables privacy-preserving machine learning where neither the model owner nor the data owner needs to reveal their private information. The implementation uses a client-server model with `NeuralNetworkCS` party management.

Diagram: Neural Network Application Code Flow

```mermaid
sequenceDiagram
  participant neural_network_server.py
  participant neural_network_client.py
  participant NeuralNetworkCS
  participant nn.utils

  neural_network_server.py->>NeuralNetworkCS: NeuralNetworkCS(type='server')
  neural_network_client.py->>NeuralNetworkCS: NeuralNetworkCS(type='client')
  neural_network_server.py->>neural_network_server.py: AlexNet().load_state_dict()
  neural_network_server.py->>nn.utils: share_model(net)
  nn.utils-->>neural_network_server.py: shared_param, shared_param_for_other
  neural_network_server.py->>neural_network_client.py: send(shared_param_for_other)
  neural_network_client.py->>neural_network_client.py: torchvision.datasets.CIFAR10()
  neural_network_client.py->>nn.utils: share_data(images)
  nn.utils-->>neural_network_client.py: shared_data, shared_data_for_other
  neural_network_client.py->>neural_network_server.py: send(shared_data_for_other)
  neural_network_client.py->>NeuralNetworkCS: client.inference(net, shared_data)
  neural_network_server.py->>NeuralNetworkCS: server.inference(net, shared_data)
  NeuralNetworkCS-->>neural_network_client.py: inference_result
  neural_network_client.py->>neural_network_client.py: torch.max(res, 1)
```

Sources: [debug/application/neural_network/2pc/neural_network_client.py L14-L59](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/debug/application/neural_network/2pc/neural_network_client.py#L14-L59)

 [debug/application/neural_network/2pc/neural_network_server.py L11-L27](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/debug/application/neural_network/2pc/neural_network_server.py#L11-L27)

The diagram illustrates the high-level workflow of secure neural network inference in NssMPClib. The client and server each possess part of the computation inputs: the client has the input data, and the server has the pretrained model. Through secret sharing, they can compute the inference without revealing their private information to each other.

## Client-Server Model for 2-Party Computation

NssMPClib implements a client-server model for 2-party secure neural network inference using the `NeuralNetworkCS` class. The interaction follows these steps:

1. The server loads a pretrained neural network model
2. The server splits the model parameters and sends the client's share
3. The client loads input data (e.g., an image for classification)
4. The client splits the input data and sends the server's share
5. Both parties compute inference on their respective shares
6. The client reconstructs the output to obtain the final prediction

Diagram: Client-Server Interaction for 2-Party Neural Network Inference

```mermaid
sequenceDiagram
  participant Server
  participant Client

  Server->>Server: Load pretrained model
  Server->>Server: Split model
  Server-->>Client: Send client's model share
  Client->>Client: Load input data
  Client->>Client: Split input data
  Client-->>Server: Send server's data share
  Server->>Server: Compute inference on shares
  Client->>Client: Compute inference on shares
  Client->>Client: Reconstruct result
  Client->>Client: Get final prediction
```

Sources: [debug/application/neural_network/2pc/neural_network_client.py L14-L59](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/debug/application/neural_network/2pc/neural_network_client.py#L14-L59)

 [debug/application/neural_network/2pc/neural_network_server.py L9-L27](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/debug/application/neural_network/2pc/neural_network_server.py#L9-L27)

## Example: AlexNet Inference on CIFAR10

NssMPClib includes a complete implementation of secure neural network inference using AlexNet architecture. The example demonstrates cross-dataset inference where the model is trained on MNIST but tested on CIFAR10, showcasing the flexibility of the secure inference framework.

Diagram: AlexNet Implementation Components

```mermaid
flowchart TD

CIFAR10["torchvision.datasets.CIFAR10"]
SUBSET["Subset"]
LOADER["torch.utils.data.DataLoader"]
ALEXNET["AlexNet"]
MNIST_PKL["AlexNet_MNIST.pkl"]
LOAD_STATE["load_state_dict"]
SHARE_MODEL["nn.utils.share_model"]
SHARE_DATA["nn.utils.share_data"]
LOAD_MODEL["nn.utils.load_model"]
CLIENT_INFERENCE["client.inference"]
SERVER_INFERENCE["server.inference"]
TORCH_MAX["torch.max"]
ACCURACY_CALC["Accuracy Calculation"]

LOADER --> SHARE_DATA
LOAD_STATE --> SHARE_MODEL
SHARE_DATA --> CLIENT_INFERENCE
SHARE_DATA --> SERVER_INFERENCE
LOAD_MODEL --> CLIENT_INFERENCE
LOAD_MODEL --> SERVER_INFERENCE
TORCH_MAX --> ACCURACY_CALC

subgraph subGraph3 ["Secure Computation"]
    CLIENT_INFERENCE
    SERVER_INFERENCE
    TORCH_MAX
    CLIENT_INFERENCE --> TORCH_MAX
end

subgraph subGraph2 ["Sharing Operations"]
    SHARE_MODEL
    SHARE_DATA
    LOAD_MODEL
    SHARE_MODEL --> LOAD_MODEL
end

subgraph subGraph1 ["Model Pipeline"]
    ALEXNET
    MNIST_PKL
    LOAD_STATE
    ALEXNET --> LOAD_STATE
    MNIST_PKL --> LOAD_STATE
end

subgraph subGraph0 ["Data Pipeline"]
    CIFAR10
    SUBSET
    LOADER
    CIFAR10 --> SUBSET
    SUBSET --> LOADER
end
```

Sources: [debug/application/neural_network/2pc/neural_network_client.py L17-L56](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/debug/application/neural_network/2pc/neural_network_client.py#L17-L56)

 [debug/application/neural_network/2pc/neural_network_server.py L14-L21](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/debug/application/neural_network/2pc/neural_network_server.py#L14-L21)

## Debug Applications for Cryptographic Primitives

NssMPClib provides comprehensive debug applications for testing and validating cryptographic primitives. These applications demonstrate how to use the library's core secret sharing operations and serve as integration tests for the cryptographic protocols.

Diagram: Debug Application Structure

```mermaid
flowchart TD

CLIENT_PARTY["SemiHonestCS.type='client'"]
CLIENT_RECEIVE["client.receive"]
CLIENT_TESTS["unittest.TestCase"]
SERVER_PARTY["SemiHonestCS.type='server'"]
SERVER_SEND["server.send"]
SERVER_TESTS["unittest.TestCase"]
ASS_SHARE["ArithmeticSecretSharing.share"]
ASS_RESTORE["share.restore"]
RING_CONVERT["RingTensor.convert_to_ring"]
REAL_CONVERT["convert_to_real_field"]
TEST_ADD["test_addition"]
TEST_MUL["test_multiplication"]
TEST_MATMUL["test_matrix_multiplication"]
TEST_CMP["test_greater_equal"]
TEST_DIV["test_div"]
TEST_EXP["test_exp"]

SERVER_PARTY --> ASS_SHARE
CLIENT_TESTS --> TEST_ADD
CLIENT_TESTS --> TEST_MUL
CLIENT_TESTS --> TEST_MATMUL
CLIENT_TESTS --> TEST_CMP
CLIENT_TESTS --> TEST_DIV
CLIENT_TESTS --> TEST_EXP
SERVER_TESTS --> TEST_ADD
SERVER_TESTS --> TEST_MUL
SERVER_TESTS --> TEST_MATMUL
SERVER_TESTS --> TEST_CMP
SERVER_TESTS --> TEST_DIV
SERVER_TESTS --> TEST_EXP

subgraph subGraph3 ["Test Operations"]
    TEST_ADD
    TEST_MUL
    TEST_MATMUL
    TEST_CMP
    TEST_DIV
    TEST_EXP
end

subgraph subGraph2 ["Shared Operations"]
    ASS_SHARE
    ASS_RESTORE
    RING_CONVERT
    REAL_CONVERT
    ASS_SHARE --> RING_CONVERT
    ASS_RESTORE --> REAL_CONVERT
end

subgraph subGraph1 ["Server Side (test_ass_server.py)"]
    SERVER_PARTY
    SERVER_SEND
    SERVER_TESTS
    SERVER_PARTY --> SERVER_SEND
end

subgraph subGraph0 ["Client Side (test_ass_client.py)"]
    CLIENT_PARTY
    CLIENT_RECEIVE
    CLIENT_TESTS
    CLIENT_PARTY --> CLIENT_RECEIVE
end
```

Sources: [debug/crypto/primitives/arithmetic_secret_sharing/test_ass_client.py L13-L114](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/debug/crypto/primitives/arithmetic_secret_sharing/test_ass_client.py#L13-L114)

 [debug/crypto/primitives/arithmetic_secret_sharing/test_ass_server.py L15-L179](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/debug/crypto/primitives/arithmetic_secret_sharing/test_ass_server.py#L15-L179)

### Supported Primitive Operations

The debug applications test the following cryptographic operations:

| Operation | Method | Client Test | Server Test |
| --- | --- | --- | --- |
| Addition | `share_x + share_y` | `test_addition` | `test_addition` |
| Multiplication | `share_x * share_y` | `test_multiplication` | `test_multiplication` |
| Matrix Multiplication | `share_x @ share_y` | `test_matrix_multiplication` | `test_matrix_multiplication` |
| Comparison | `share_x >= share_y` | `test_greater_equal` | `test_greater_equal` |
| Division | `share_x / share_y` | `test_div` | `test_div` |
| Exponential | `ArithmeticSecretSharing.exp` | `test_exp` | `test_exp` |
| Inverse Square Root | `ArithmeticSecretSharing.rsqrt` | `test_inv_sqrt` | `test_inv_sqrt` |

Sources: [debug/crypto/primitives/arithmetic_secret_sharing/test_ass_client.py L46-L114](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/debug/crypto/primitives/arithmetic_secret_sharing/test_ass_client.py#L46-L114)

 [debug/crypto/primitives/arithmetic_secret_sharing/test_ass_server.py L66-L179](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/debug/crypto/primitives/arithmetic_secret_sharing/test_ass_server.py#L66-L179)

### Neural Network Application Implementation

The neural network application consists of coordinated client and server implementations that perform secure inference without revealing private data or model parameters.

#### Server Implementation Details

The server manages the pretrained model and participates in secure computation:

* **Party Initialization**: Creates `NeuralNetworkCS(type='server')` instance
* **Model Loading**: Loads pretrained `AlexNet` from `AlexNet_MNIST.pkl`
* **Model Sharing**: Uses `nn.utils.share_model()` to split model parameters
* **Secure Inference**: Processes client data shares through `server.inference()`

Key implementation pattern:

```
server = nn.party.NeuralNetworkCS(type='server')
net = AlexNet()
net.load_state_dict(torch.load(NN_path + 'AlexNet_MNIST.pkl'))
shared_param, shared_param_for_other = nn.utils.share_model(net)
server.send(shared_param_for_other)
```

Sources: [debug/application/neural_network/2pc/neural_network_server.py L11-L17](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/debug/application/neural_network/2pc/neural_network_server.py#L11-L17)

#### Client Implementation Details

The client manages input data and coordinates the secure inference process:

* **Party Initialization**: Creates `NeuralNetworkCS(type='client')` instance
* **Data Loading**: Loads CIFAR10 dataset with `torchvision.datasets.CIFAR10`
* **Data Sharing**: Uses `nn.utils.share_data()` to split input data
* **Result Reconstruction**: Reconstructs final predictions from secure computation

Key implementation pattern:

```
client = nn.party.NeuralNetworkCS(type='client')
test_set = torchvision.datasets.CIFAR10(root=NN_path, train=False, download=True)
shared_data, shared_data_for_other = nn.utils.share_data(images)
client.send(shared_data_for_other)
res = client.inference(net, shared_data)
```

Sources: [debug/application/neural_network/2pc/neural_network_client.py L14-L45](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/debug/application/neural_network/2pc/neural_network_client.py#L14-L45)

## Debug Application Usage

The debug applications provide comprehensive testing for arithmetic secret sharing operations. These applications use the `SemiHonestCS` party management system and demonstrate proper setup of cryptographic providers.

### Provider Configuration

Both client and server applications configure multiple cryptographic providers:

* **Multiplication Provider**: Handles secure multiplication operations
* **Comparison Provider**: Manages secure comparison protocols
* **Nonlinear Operation Provider**: Supports operations like exponential and square root

Implementation pattern:

```markdown
party = SemiHonestCS(type='client')  # or 'server'
party.set_multiplication_provider()
party.set_comparison_provider()
party.set_nonlinear_operation_provider()
party.online()
```

Sources: [debug/crypto/primitives/arithmetic_secret_sharing/test_ass_client.py L13-L17](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/debug/crypto/primitives/arithmetic_secret_sharing/test_ass_client.py#L13-L17)

 [debug/crypto/primitives/arithmetic_secret_sharing/test_ass_server.py L15-L19](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/debug/crypto/primitives/arithmetic_secret_sharing/test_ass_server.py#L15-L19)

### Test Execution Pattern

The debug applications follow a consistent pattern for testing secure operations:

1. **Data Preparation**: Server generates test data and converts to `RingTensor`
2. **Secret Sharing**: Uses `ArithmeticSecretSharing.share()` to split data
3. **Secure Computation**: Performs operations on shared data
4. **Result Verification**: Compares secure results with plaintext operations

Example test verification:

```markdown
# Server side: plaintext operation
result_plain = x @ y

# Both sides: secure operation  
share_z = share_x @ share_y
result_secure = share_z.restore().convert_to_real_field()

# Verification
assert torch.allclose(result_plain, result_secure, atol=1e-3, rtol=1e-3)
```

Sources: [debug/crypto/primitives/arithmetic_secret_sharing/test_ass_server.py L94-L98](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/debug/crypto/primitives/arithmetic_secret_sharing/test_ass_server.py#L94-L98)

## Performance Considerations

Secure neural network inference is more computationally expensive than traditional inference due to the overhead of secret sharing and secure computation protocols. NssMPClib implements several optimizations to improve performance:

1. **Matrix Beaver Triples**: NssMPClib provides efficient implementations of matrix Beaver triples for both ASS and RSS, which are essential for secure matrix multiplication: * `MatrixBeaverProvider` for ASS: [NssMPC/secure_model/utils/param_provider/matrix_beaver_provider.py L17-L106](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/secure_model/utils/param_provider/matrix_beaver_provider.py#L17-L106) * `RssMatrixBeaverProvider` for RSS: [NssMPC/secure_model/utils/param_provider/matrix_beaver_provider.py L109-L192](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/secure_model/utils/param_provider/matrix_beaver_provider.py#L109-L192)
2. **Offline Parameter Generation**: Auxiliary parameters like Beaver triples can be generated offline to improve online performance.
3. **CUDA Acceleration**: NssMPClib supports CUDA acceleration for tensor operations, which can significantly improve performance, especially for large neural network models.
4. **Optimized Protocols**: NssMPClib implements optimized protocols for secure operations such as comparison and truncation, which are essential for neural network inference. The replicated secret sharing protocols include efficient implementations of operations like secure open, random generation, and multiplication.

When using NssMPClib for secure neural network inference, it's important to consider the tradeoffs between security, performance, and accuracy. For applications with strict privacy requirements, the additional computational overhead of secure inference may be justified by the privacy guarantees provided.

Sources: [NssMPC/crypto/protocols/replicated_secret_sharing/honest_majority_functional/base.py L11-L205](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/crypto/protocols/replicated_secret_sharing/honest_majority_functional/base.py#L11-L205)