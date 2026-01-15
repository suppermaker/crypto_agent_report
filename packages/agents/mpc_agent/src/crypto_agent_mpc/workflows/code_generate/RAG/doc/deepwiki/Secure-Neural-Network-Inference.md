# Secure Neural Network Inference

> **Relevant source files**
> * [debug/application/neural_network/2pc/neural_network_client.py](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/debug/application/neural_network/2pc/neural_network_client.py)
> * [debug/application/neural_network/2pc/neural_network_server.py](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/debug/application/neural_network/2pc/neural_network_server.py)
> * [debug/application/neural_network/3pc/P2.py](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/debug/application/neural_network/3pc/P2.py)
> * [debug/crypto/primitives/arithmetic_secret_sharing/test_ass_client.py](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/debug/crypto/primitives/arithmetic_secret_sharing/test_ass_client.py)
> * [debug/crypto/primitives/arithmetic_secret_sharing/test_ass_server.py](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/debug/crypto/primitives/arithmetic_secret_sharing/test_ass_server.py)
> * [tutorials/Tutorial_4_Generate_Beaver_Triples_by_HE.ipynb](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/tutorials/Tutorial_4_Generate_Beaver_Triples_by_HE.ipynb)
> * [tutorials/Tutorial_7_Neural_Network_Inference.ipynb](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/tutorials/Tutorial_7_Neural_Network_Inference.ipynb)

This document covers the secure neural network inference capabilities of NssMPClib, which enable private evaluation of deep learning models using multi-party computation protocols. The system supports both 2-party semi-honest and 3-party honest majority settings for secure neural network inference.

For information about the underlying secret sharing schemes, see [Secret Sharing Schemes](/XidianNSS/NssMPClib/3-secret-sharing-schemes). For details about party management and communication infrastructure, see [Party Management System](/XidianNSS/NssMPClib/5-party-management-system).

## Overview

The secure neural network inference system provides a complete framework for privately evaluating neural networks where the model and/or input data must remain confidential. The system handles model parameter sharing, input data sharing, and secure computation of neural network layers including linear transformations, activation functions, and normalization operations.

### Architecture Overview

The neural network inference system is built on top of the core MPC infrastructure and provides specialized party classes, model conversion utilities, and integration with PyTorch neural networks.

```mermaid
flowchart TD

NN2PC["2PC Neural Network<br>Client-Server Model"]
NN3PC["3PC Neural Network<br>Honest Majority"]
TUTORIAL["Tutorial Examples<br>AlexNet Inference"]
NNCS["NeuralNetworkCS<br>2PC Client-Server"]
HM3PC["HonestMajorityNeuralNetWork3PC<br>3PC Honest Majority"]
SH3PC["SemiHonest3PCParty<br>3PC Semi-Honest"]
SHARE_MODEL["share_model()<br>Parameter distribution"]
LOAD_MODEL["load_model()<br>Model reconstruction"]
SHARE_DATA["share_data()<br>Input sharing"]
CONVERTER["converter module<br>PyTorch integration"]
ASS["ArithmeticSecretSharing<br>2PC operations"]
RSS["ReplicatedSecretSharing<br>3PC operations"]
MATMUL["MatmulTriples<br>Matrix multiplication"]
PARTY_BASE["PartyBase<br>Communication"]
ALEXNET["AlexNet<br>Example model"]
PYTORCH_MODEL["torch.nn.Module<br>Standard models"]
DATASET["torch.utils.data<br>Data loading"]

NN2PC --> NNCS
NN3PC --> HM3PC
NN3PC --> SH3PC
TUTORIAL --> NNCS
TUTORIAL --> HM3PC
NNCS --> SHARE_MODEL
NNCS --> LOAD_MODEL
NNCS --> SHARE_DATA
HM3PC --> SHARE_MODEL
HM3PC --> LOAD_MODEL
HM3PC --> SHARE_DATA
NNCS --> ASS
NNCS --> MATMUL
NNCS --> PARTY_BASE
HM3PC --> RSS
HM3PC --> MATMUL
HM3PC --> PARTY_BASE
CONVERTER --> PYTORCH_MODEL
TUTORIAL --> ALEXNET
TUTORIAL --> DATASET

subgraph subGraph4 ["PyTorch Integration"]
    ALEXNET
    PYTORCH_MODEL
    DATASET
end

subgraph subGraph3 ["Core MPC Infrastructure"]
    ASS
    RSS
    MATMUL
    PARTY_BASE
end

subgraph subGraph2 ["Model and Data Utilities"]
    SHARE_MODEL
    LOAD_MODEL
    SHARE_DATA
    CONVERTER
    SHARE_MODEL --> CONVERTER
    LOAD_MODEL --> CONVERTER
    SHARE_DATA --> CONVERTER
end

subgraph subGraph1 ["Neural Network Party Classes"]
    NNCS
    HM3PC
    SH3PC
end

subgraph subGraph0 ["Neural Network Applications"]
    NN2PC
    NN3PC
    TUTORIAL
end
```

Sources: [tutorials/Tutorial_7_Neural_Network_Inference.ipynb L1-L286](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/tutorials/Tutorial_7_Neural_Network_Inference.ipynb#L1-L286)

 [debug/application/neural_network/2pc/neural_network_client.py L1-L59](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/debug/application/neural_network/2pc/neural_network_client.py#L1-L59)

 [debug/application/neural_network/2pc/neural_network_server.py L1-L29](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/debug/application/neural_network/2pc/neural_network_server.py#L1-L29)

 [debug/application/neural_network/3pc/P2.py L1-L34](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/debug/application/neural_network/3pc/P2.py#L1-L34)

## 2-Party Neural Network Inference

The 2PC neural network inference system uses the client-server model where one party (server) holds the model parameters and the other party (client) holds the input data. Both parties collaboratively compute the inference result without revealing their private inputs.

### Client-Server Architecture

```mermaid
flowchart TD

SERVER["NeuralNetworkCS<br>type='server'"]
MODEL_PARAMS["Model Parameters<br>AlexNet weights"]
SHARED_PARAMS["Shared Parameters<br>server's share"]
CLIENT["NeuralNetworkCS<br>type='client'"]
INPUT_DATA["Input Data<br>CIFAR10/MNIST images"]
SHARED_DATA["Shared Data<br>client's share"]
SHARE_MODEL_FUNC["share_model()<br>Split parameters"]
SHARE_DATA_FUNC["share_data()<br>Split input"]
DUMMY_MODEL["dummy_model()<br>Generate aux parameters"]
INFERENCE_SERVER["server.inference()<br>Secure evaluation"]
INFERENCE_CLIENT["client.inference()<br>Secure evaluation"]
ASS_OPS["ArithmeticSecretSharing<br>Linear layers, activations"]

MODEL_PARAMS --> SHARE_MODEL_FUNC
SHARE_MODEL_FUNC --> SHARED_PARAMS
SHARE_MODEL_FUNC --> CLIENT
INPUT_DATA --> SHARE_DATA_FUNC
SHARE_DATA_FUNC --> SHARED_DATA
SHARE_DATA_FUNC --> SERVER
DUMMY_MODEL --> INFERENCE_SERVER
DUMMY_MODEL --> INFERENCE_CLIENT
SHARED_PARAMS --> INFERENCE_SERVER
SHARED_DATA --> INFERENCE_CLIENT
ASS_OPS --> CLIENT

subgraph subGraph3 ["Secure Computation"]
    INFERENCE_SERVER
    INFERENCE_CLIENT
    ASS_OPS
    INFERENCE_SERVER --> ASS_OPS
    INFERENCE_CLIENT --> ASS_OPS
end

subgraph Preprocessing ["Preprocessing"]
    SHARE_MODEL_FUNC
    SHARE_DATA_FUNC
    DUMMY_MODEL
end

subgraph subGraph1 ["Client Party"]
    CLIENT
    INPUT_DATA
    SHARED_DATA
end

subgraph subGraph0 ["Server Party"]
    SERVER
    MODEL_PARAMS
    SHARED_PARAMS
end
```

Sources: [debug/application/neural_network/2pc/neural_network_server.py L10-L28](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/debug/application/neural_network/2pc/neural_network_server.py#L10-L28)

 [debug/application/neural_network/2pc/neural_network_client.py L13-L58](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/debug/application/neural_network/2pc/neural_network_client.py#L13-L58)

 [tutorials/Tutorial_7_Neural_Network_Inference.ipynb L124-L149](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/tutorials/Tutorial_7_Neural_Network_Inference.ipynb#L124-L149)

### 2PC Workflow Implementation

The following table summarizes the key methods and their responsibilities in 2PC neural network inference:

| Method | Party | Purpose | Implementation |
| --- | --- | --- | --- |
| `share_model()` | Server | Split model parameters into shares | [NssMPC.application.neural_network.utils.converter](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC.application.neural_network.utils.converter) |
| `share_data()` | Client | Split input data into shares | [NssMPC.application.neural_network.utils.converter](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC.application.neural_network.utils.converter) |
| `dummy_model()` | Both | Generate auxiliary parameters (Beaver triples) | [neural_network_server.py L19](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/neural_network_server.py#L19-L19) <br>  [neural_network_client.py L28](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/neural_network_client.py#L28-L28) |
| `load_model()` | Both | Reconstruct shared model | [neural_network_server.py L21](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/neural_network_server.py#L21-L21) <br>  [neural_network_client.py L30](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/neural_network_client.py#L30-L30) |
| `inference()` | Both | Secure model evaluation | [neural_network_server.py L25](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/neural_network_server.py#L25-L25) <br>  [neural_network_client.py L45](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/neural_network_client.py#L45-L45) |

The server party workflow:

1. Load pre-trained model weights: [neural_network_server.py L15](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/neural_network_server.py#L15-L15)
2. Share model parameters: [neural_network_server.py L16](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/neural_network_server.py#L16-L16)
3. Send parameter shares to client: [neural_network_server.py L17](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/neural_network_server.py#L17-L17)
4. Generate auxiliary parameters: [neural_network_server.py L19](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/neural_network_server.py#L19-L19)
5. Receive shared input data: [neural_network_server.py L24](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/neural_network_server.py#L24-L24)
6. Perform secure inference: [neural_network_server.py L25](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/neural_network_server.py#L25-L25)

The client party workflow:

1. Load test dataset: [neural_network_client.py L18-L22](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/neural_network_client.py#L18-L22)
2. Receive model parameter shares: [neural_network_client.py L26](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/neural_network_client.py#L26-L26)
3. Generate auxiliary parameters: [neural_network_client.py L28](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/neural_network_client.py#L28-L28)
4. Share input data: [neural_network_client.py L42-L43](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/neural_network_client.py#L42-L43)
5. Perform secure inference: [neural_network_client.py L45](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/neural_network_client.py#L45-L45)
6. Obtain final results: [neural_network_client.py L47](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/neural_network_client.py#L47-L47)

Sources: [debug/application/neural_network/2pc/neural_network_server.py L1-L29](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/debug/application/neural_network/2pc/neural_network_server.py#L1-L29)

 [debug/application/neural_network/2pc/neural_network_client.py L1-L59](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/debug/application/neural_network/2pc/neural_network_client.py#L1-L59)

## 3-Party Neural Network Inference

The 3PC neural network inference system uses honest majority protocols where three parties collectively evaluate neural networks. This provides stronger security guarantees compared to the 2PC setting.

### 3PC Party Configuration

```mermaid
flowchart TD

P0["HonestMajorityNeuralNetWork3PC(0)"]
P0_MODEL["Model Parameters<br>or input data"]
P0_SHARE["RSS Share 0"]
P1["HonestMajorityNeuralNetWork3PC(1)"]
P1_HELPER["Helper Party"]
P1_SHARE["RSS Share 1"]
P2["HonestMajorityNeuralNetWork3PC(2)"]
P2_HELPER["Helper Party"]
P2_SHARE["RSS Share 2"]
RSS_MUL["v_mul()<br>Secure multiplication"]
RSS_TRUNC["truncate()<br>Fixed-point precision"]
RSS_CMP["v_secure_ge()<br>Secure comparison"]
RSS_RESTORE["restore()<br>Result reconstruction"]
MULT_TRIPLES["RssMulTriples<br>Multiplication"]
TRUNC_PARAMS["TruncationParameters<br>Precision management"]
MAC_KEYS["MAC Keys<br>Integrity verification"]

P0_SHARE --> RSS_MUL
P1_SHARE --> RSS_MUL
P2_SHARE --> RSS_MUL
RSS_MUL --> MULT_TRIPLES
RSS_TRUNC --> TRUNC_PARAMS
RSS_CMP --> MAC_KEYS

subgraph subGraph4 ["Auxiliary Parameters"]
    MULT_TRIPLES
    TRUNC_PARAMS
    MAC_KEYS
end

subgraph subGraph3 ["3PC Operations"]
    RSS_MUL
    RSS_TRUNC
    RSS_CMP
    RSS_RESTORE
    RSS_MUL --> RSS_TRUNC
    RSS_TRUNC --> RSS_CMP
    RSS_CMP --> RSS_RESTORE
end

subgraph subGraph2 ["Party 2 (P2)"]
    P2
    P2_HELPER
    P2_SHARE
    P2 --> P2_SHARE
end

subgraph subGraph1 ["Party 1 (P1)"]
    P1
    P1_HELPER
    P1_SHARE
    P1 --> P1_SHARE
end

subgraph subGraph0 ["Party 0 (P0)"]
    P0
    P0_MODEL
    P0_SHARE
    P0 --> P0_SHARE
end
```

Sources: [debug/application/neural_network/3pc/P2.py L8-L33](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/debug/application/neural_network/3pc/P2.py#L8-L33)

 [tutorials/Tutorial_7_Neural_Network_Inference.ipynb L7-L12](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/tutorials/Tutorial_7_Neural_Network_Inference.ipynb#L7-L12)

### 3PC Implementation Details

The 3PC system supports two security models:

* **Honest Majority**: `HonestMajorityNeuralNetWork3PC` for standard 3PC protocols
* **Semi-Honest**: `SemiHonest3PCParty` for semi-honest 3PC protocols

Key 3PC operations:

1. **Party Setup**: [P2.py L15-L19](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/P2.py#L15-L19)  - Initialize party with ID and set providers
2. **Model Distribution**: [P2.py L22](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/P2.py#L22-L22)  - Receive model shares from party 0
3. **Auxiliary Parameter Generation**: [P2.py L25](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/P2.py#L25-L25)  - Generate required parameters
4. **Model Loading**: [P2.py L26](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/P2.py#L26-L26)  - Load shared model parameters
5. **Input Sharing**: [P2.py L30](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/P2.py#L30-L30)  - Receive shared input data
6. **Secure Inference**: [P2.py L32](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/P2.py#L32-L32)  - Evaluate neural network securely
7. **Result Reconstruction**: [P2.py L33](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/P2.py#L33-L33)  - Restore final output

Sources: [debug/application/neural_network/3pc/P2.py L1-L34](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/debug/application/neural_network/3pc/P2.py#L1-L34)

## Model and Data Sharing

The neural network system provides utilities for converting PyTorch models and data into secret-shared representations that can be processed securely.

### Model Sharing Process

```mermaid
flowchart TD

PYTORCH_MODEL["torch.nn.Module<br>AlexNet, ResNet, etc."]
MODEL_PARAMS["model.state_dict()<br>Weights and biases"]
SHARE_MODEL["share_model(net)<br>Parameter splitting"]
RING_CONVERSION["RingTensor.convert_to_ring()<br>Fixed-point conversion"]
SECRET_SHARING["ArithmeticSecretSharing.share()<br>Share generation"]
LOCAL_SHARE["Local Parameter Share<br>Party's portion"]
REMOTE_SHARE["Remote Parameter Share<br>Other party's portion"]
LOAD_MODEL["load_model(net, shares)<br>Model reconstruction"]
SHARED_NET["Shared Neural Network<br>Secret-shared parameters"]
INFERENCE_OPS["Secure Operations<br>Linear, Conv2d, ReLU, etc."]

MODEL_PARAMS --> SHARE_MODEL
SECRET_SHARING --> LOCAL_SHARE
SECRET_SHARING --> REMOTE_SHARE
LOAD_MODEL --> SHARED_NET

subgraph subGraph3 ["Secure Evaluation"]
    SHARED_NET
    INFERENCE_OPS
    SHARED_NET --> INFERENCE_OPS
end

subgraph subGraph2 ["Shared Model"]
    LOCAL_SHARE
    REMOTE_SHARE
    LOAD_MODEL
    LOCAL_SHARE --> LOAD_MODEL
    REMOTE_SHARE --> LOAD_MODEL
end

subgraph subGraph1 ["Model Conversion"]
    SHARE_MODEL
    RING_CONVERSION
    SECRET_SHARING
    SHARE_MODEL --> RING_CONVERSION
    RING_CONVERSION --> SECRET_SHARING
end

subgraph subGraph0 ["Original Model"]
    PYTORCH_MODEL
    MODEL_PARAMS
    PYTORCH_MODEL --> MODEL_PARAMS
end
```

Sources: [tutorials/Tutorial_7_Neural_Network_Inference.ipynb L23-L25](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/tutorials/Tutorial_7_Neural_Network_Inference.ipynb#L23-L25)

 [debug/application/neural_network/2pc/neural_network_server.py L16](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/debug/application/neural_network/2pc/neural_network_server.py#L16-L16)

### Data Sharing Process

Input data sharing follows a similar pattern to model sharing:

| Function | Purpose | Input | Output |
| --- | --- | --- | --- |
| `share_data(images)` | Split input data into shares | `torch.Tensor` | `(local_share, remote_share)` |
| `RingTensor.convert_to_ring()` | Convert to fixed-point representation | `torch.Tensor` | `RingTensor` |
| `ArithmeticSecretSharing.share()` | Generate secret shares | `RingTensor` | Share objects |

The data sharing workflow:

1. Load input data (e.g., CIFAR10, MNIST): [neural_network_client.py L17-L22](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/neural_network_client.py#L17-L22)
2. Convert to appropriate device: [neural_network_client.py L39-L40](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/neural_network_client.py#L39-L40)
3. Share data between parties: [neural_network_client.py L42](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/neural_network_client.py#L42-L42)
4. Send shares to other party: [neural_network_client.py L43](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/neural_network_client.py#L43-L43)

Sources: [debug/application/neural_network/2pc/neural_network_client.py L37-L43](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/debug/application/neural_network/2pc/neural_network_client.py#L37-L43)

 [tutorials/Tutorial_7_Neural_Network_Inference.ipynb L228](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/tutorials/Tutorial_7_Neural_Network_Inference.ipynb#L228-L228)

## Integration with MPC Infrastructure

The neural network inference system builds upon the core MPC infrastructure and utilizes several key components:

### Required Auxiliary Parameters

```mermaid
flowchart TD

LINEAR["Linear Layers<br>torch.nn.Linear"]
CONV["Convolution Layers<br>torch.nn.Conv2d"]
ACTIVATION["Activation Functions<br>ReLU, Sigmoid"]
NORMALIZATION["Normalization<br>BatchNorm, LayerNorm"]
MATMUL["Matrix Multiplication<br>beaver_mul, v_mul"]
COMPARISON["Secure Comparison<br>ReLU activation"]
TRUNCATION["Truncation<br>Fixed-point precision"]
DIVISION["Secure Division<br>Normalization"]
BEAVER_TRIPLES["MatmulTriples<br>Linear/Conv layers"]
BOOLEAN_TRIPLES["BooleanTriples<br>Activation functions"]
TRUNC_PARAMS["TruncationParameters<br>Precision management"]
DICF_KEYS["DICF Keys<br>Comparison operations"]

LINEAR --> MATMUL
CONV --> MATMUL
ACTIVATION --> COMPARISON
NORMALIZATION --> DIVISION
NORMALIZATION --> TRUNCATION
MATMUL --> BEAVER_TRIPLES
COMPARISON --> BOOLEAN_TRIPLES
COMPARISON --> DICF_KEYS
TRUNCATION --> TRUNC_PARAMS
DIVISION --> TRUNC_PARAMS

subgraph subGraph2 ["Auxiliary Parameters"]
    BEAVER_TRIPLES
    BOOLEAN_TRIPLES
    TRUNC_PARAMS
    DICF_KEYS
end

subgraph subGraph1 ["MPC Operations Required"]
    MATMUL
    COMPARISON
    TRUNCATION
    DIVISION
end

subgraph subGraph0 ["Neural Network Operations"]
    LINEAR
    CONV
    ACTIVATION
    NORMALIZATION
end
```

Sources: [debug/application/neural_network/2pc/neural_network_server.py L15-L17](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/debug/application/neural_network/2pc/neural_network_server.py#L15-L17)

 [tutorials/Tutorial_4_Generate_Beaver_Triples_by_HE.ipynb L112-L128](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/tutorials/Tutorial_4_Generate_Beaver_Triples_by_HE.ipynb#L112-L128)

### Provider Configuration

Neural network parties must configure appropriate providers for different operations:

**2PC Configuration** ([neural_network_server.py L15-L17](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/neural_network_server.py#L15-L17)

):

* `set_multiplication_provider()` - For linear layers and convolutions
* `set_comparison_provider()` - For activation functions
* `set_nonlinear_operation_provider()` - For advanced operations

**3PC Configuration** ([P2.py L16-L18](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/P2.py#L16-L18)

):

* `set_multiplication_provider()` - RSS multiplication operations
* `set_trunc_provider()` - Fixed-point truncation
* `set_comparison_provider()` - Secure comparisons with MAC verification

### Communication and Runtime

The neural network system uses the party runtime system for proper resource management:

```markdown
with PartyRuntime(party):
    # Neural network operations
    net = load_model(net, shared_param)
    result = party.inference(net, shared_data)
```

This ensures proper setup and cleanup of communication channels, auxiliary parameter providers, and computational resources.

Sources: [tutorials/Tutorial_7_Neural_Network_Inference.ipynb L191-L238](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/tutorials/Tutorial_7_Neural_Network_Inference.ipynb#L191-L238)

 [debug/application/neural_network/2pc/neural_network_client.py L16](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/debug/application/neural_network/2pc/neural_network_client.py#L16-L16)

 [debug/application/neural_network/3pc/P2.py L15-L33](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/debug/application/neural_network/3pc/P2.py#L15-L33)

## Examples and Usage

The system includes comprehensive examples for both 2PC and 3PC neural network inference:

### Tutorial Examples

* **Tutorial 7**: Complete walkthrough of neural network inference: [tutorials/Tutorial_7_Neural_Network_Inference.ipynb L1-L286](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/tutorials/Tutorial_7_Neural_Network_Inference.ipynb#L1-L286)
* **AlexNet Training**: Model preparation and training: [tutorials/Tutorial_7_Neural_Network_Inference.ipynb L56-L58](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/tutorials/Tutorial_7_Neural_Network_Inference.ipynb#L56-L58)

### Debug Applications

* **2PC Client**: [debug/application/neural_network/2pc/neural_network_client.py L1-L59](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/debug/application/neural_network/2pc/neural_network_client.py#L1-L59)
* **2PC Server**: [debug/application/neural_network/2pc/neural_network_server.py L1-L29](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/debug/application/neural_network/2pc/neural_network_server.py#L1-L29)
* **3PC Parties**: [debug/application/neural_network/3pc/P2.py L1-L34](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/debug/application/neural_network/3pc/P2.py#L1-L34)

### Supported Models

The system has been tested and validated with:

* **AlexNet**: For CIFAR10 and MNIST datasets
* **ResNet**: Additional model architectures
* **Custom Models**: Any PyTorch-compatible neural network

Sources: [tutorials/Tutorial_7_Neural_Network_Inference.ipynb L261-L262](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/tutorials/Tutorial_7_Neural_Network_Inference.ipynb#L261-L262)

 [debug/application/neural_network/2pc/neural_network_client.py L18](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/debug/application/neural_network/2pc/neural_network_client.py#L18-L18)