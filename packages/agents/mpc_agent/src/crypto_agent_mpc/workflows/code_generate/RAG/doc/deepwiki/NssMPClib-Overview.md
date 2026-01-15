# NssMPClib Overview

> **Relevant source files**
> * [.gitignore](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/.gitignore)
> * [LICENSE](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/LICENSE)
> * [README.md](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/README.md)

## Purpose and Scope

This document provides a high-level overview of the NssMPClib secure multi-party computation library, its architecture, and key capabilities. NssMPClib is designed for privacy-preserving computation protocols based on arithmetic secret sharing and function secret sharing, with a focus on privacy-preserving machine learning applications.

For detailed information about specific components, see the following sections:

* Core data structures and utilities: [Core Infrastructure](/XidianNSS/NssMPClib/2-core-infrastructure)
* Secret sharing implementations: [Secret Sharing Schemes](/XidianNSS/NssMPClib/3-secret-sharing-schemes)
* Cryptographic protocols: [Core Cryptographic Protocols](/XidianNSS/NssMPClib/4-core-cryptographic-protocols)
* Application implementations: [Applications](/XidianNSS/NssMPClib/7-applications)
* Learning resources: [Tutorial System](/XidianNSS/NssMPClib/8-tutorial-system)

## Library Architecture

NssMPClib is structured as a modular secure computation framework with clear separation between infrastructure, cryptographic primitives, and applications. The library supports both 2-party semi-honest and 3-party honest majority threat models.

### System Components

```mermaid
flowchart TD

APP_NN["Neural Network Inference<br>NssMPC/application/neural_network/"]
APP_CONV["Model Conversion<br>NssMPC/application/"]
CRYPTO_ASS["ArithmeticSecretSharing<br>NssMPC/crypto/primitives/arithmetic_secret_sharing/"]
CRYPTO_RSS["ReplicatedSecretSharing<br>NssMPC/crypto/primitives/replicated_secret_sharing/"]
CRYPTO_FSS["Function Secret Sharing<br>NssMPC/crypto/primitives/function_secret_sharing/"]
COMMON_RT["RingTensor<br>NssMPC/common/ring/"]
COMMON_NET["Network Communication<br>NssMPC/common/network/"]
COMMON_PRG["Pseudo-Random Generators<br>NssMPC/common/random/"]
CONFIG["Configuration System<br>NssMPC/config/"]
MODEL_SH["Semi-Honest Model<br>NssMPC/secure_model/semi_honest/"]
MODEL_HM["Honest Majority Model<br>NssMPC/secure_model/honest_majority/"]
EXT_CSPRNG["Custom CSPRNG<br>csprng/"]
EXT_TORCH["PyTorch Integration"]
EXT_HE["Homomorphic Encryption"]

APP_NN --> CRYPTO_ASS
APP_NN --> CRYPTO_RSS
APP_CONV --> CRYPTO_ASS
CRYPTO_ASS --> COMMON_RT
CRYPTO_RSS --> COMMON_RT
CRYPTO_FSS --> COMMON_RT
CRYPTO_ASS --> MODEL_SH
CRYPTO_RSS --> MODEL_HM
COMMON_PRG --> EXT_CSPRNG
MODEL_SH --> COMMON_NET
MODEL_HM --> COMMON_NET

subgraph subGraph4 ["External Dependencies"]
    EXT_CSPRNG
    EXT_TORCH
    EXT_HE
end

subgraph subGraph3 ["Security Models Layer"]
    MODEL_SH
    MODEL_HM
end

subgraph subGraph2 ["Infrastructure Layer"]
    COMMON_RT
    COMMON_NET
    COMMON_PRG
    CONFIG
    COMMON_RT --> CONFIG
    COMMON_NET --> CONFIG
end

subgraph subGraph1 ["Cryptographic Protocols Layer"]
    CRYPTO_ASS
    CRYPTO_RSS
    CRYPTO_FSS
end

subgraph subGraph0 ["Applications Layer"]
    APP_NN
    APP_CONV
end
```

**Sources:** [README.md L58-L84](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/README.md#L58-L84)

### Core Data Flow

The library operates through a layered data transformation pipeline where plaintext data is converted to ring elements, shared using secret sharing schemes, processed through secure protocols, and finally reconstructed.

```mermaid
flowchart TD

INPUT["torch.Tensor<br>Input Data"]
CONVERT["RingTensor.convert_to_ring()<br>NssMPC/common/ring/ring_tensor.py"]
SHARE_CHOICE["Sharing Scheme Selection"]
ASS_SHARE["ArithmeticSecretSharing.share()<br>NssMPC/crypto/primitives/arithmetic_secret_sharing/"]
RSS_SHARE["ReplicatedSecretSharing.share()<br>NssMPC/crypto/primitives/replicated_secret_sharing/"]
ASS_OPS["Semi-Honest Operations<br>beaver_mul(), secure_div(), secure_ge()"]
RSS_OPS["Honest Majority Operations<br>v_mul(), v_secure_ge(), truncate()"]
RESTORE["restore_from_shares()<br>Reconstruct secret values"]
CONVERT_BACK["RingTensor.convert_to_real_field()<br>NssMPC/common/ring/ring_tensor.py"]
OUTPUT["torch.Tensor<br>Output Data"]

INPUT --> CONVERT
CONVERT --> SHARE_CHOICE
SHARE_CHOICE --> ASS_SHARE
SHARE_CHOICE --> RSS_SHARE
ASS_SHARE --> ASS_OPS
RSS_SHARE --> RSS_OPS
ASS_OPS --> RESTORE
RSS_OPS --> RESTORE
RESTORE --> CONVERT_BACK
CONVERT_BACK --> OUTPUT
```

**Sources:** [README.md L34-L56](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/README.md#L34-L56)

## Key Components

### Secret Sharing Schemes

NssMPClib implements three primary secret sharing approaches:

| Scheme | Parties | Security Model | Key Classes | Primary Use Cases |
| --- | --- | --- | --- | --- |
| Arithmetic Secret Sharing (ASS) | 2 | Semi-Honest | `ArithmeticSecretSharing`, `ArithmeticSharedRingTensor` | Client-server neural network inference |
| Replicated Secret Sharing (RSS) | 3 | Honest Majority | `ReplicatedSecretSharing`, `RingPair` | Distributed computation with integrity |
| Function Secret Sharing (FSS) | 2-3 | Various | `DPF`, `DCF`, `DICF` | Secure comparison and function evaluation |

### Core Data Structures

The library's foundation is built on specialized data structures that enable efficient secure computation:

* **`RingTensor`**: PyTorch tensor wrapper for modular arithmetic operations
* **`ArithmeticSharedRingTensor`**: 2-party additive secret sharing container
* **`ReplicatedSecretSharing`**: 3-party replicated sharing with integrity verification
* **`RingPair`**: Dual tensor container for RSS operations

### Cryptographic Protocols

Core secure computation primitives include:

* **Multiplication**: Beaver triple-based multiplication (`beaver_mul`, `v_mul`)
* **Division**: Secure division and inversion protocols (`secure_div`, `secure_inv`)
* **Comparison**: Secure greater-than and equality testing (`secure_ge`, `secure_eq`)
* **Truncation**: Fixed-point arithmetic precision management (`truncate`)

## Applications

### Neural Network Inference

The library's primary application is privacy-preserving neural network inference, supporting:

* **2PC Client-Server Model**: Semi-honest neural network evaluation
* **3PC Distributed Model**: Honest majority neural network processing
* **AlexNet Implementation**: Complete CIFAR-10 classification pipeline
* **Automatic Model Conversion**: Plaintext to secure model transformation

### Tutorial System

NssMPClib provides a comprehensive learning path through 8 progressive tutorials:

| Tutorial | Focus Area | Key Concepts |
| --- | --- | --- |
| Tutorial 0 | Configuration | System setup and parameter management |
| Tutorial 1 | RingTensor | Basic ring arithmetic operations |
| Tutorial 2 | ASS | 2-party arithmetic secret sharing |
| Tutorial 3 | RSS | 3-party replicated secret sharing |
| Tutorial 4 | HE Integration | Beaver triple generation via homomorphic encryption |
| Tutorial 5 | Parameters | Auxiliary parameter design and management |
| Tutorial 6 | FSS | Function secret sharing protocols |
| Tutorial 7 | Neural Networks | Complete privacy-preserving inference |

**Sources:** [README.md L25-L56](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/README.md#L25-L56)

## Installation and Requirements

NssMPClib requires PyTorch>=1.8.0 (recommended: PyTorch==2.3.0) and can be installed via:

```
pip install .
```

The library includes a custom CSPRNG implementation as an external dependency, requiring a C++ compiler and CUDA toolkit for full functionality.

For tutorial execution, additional Jupyter dependencies are required:

```
conda install ipython jupyter
```

**Sources:** [README.md L11-L30](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/README.md#L11-L30)

## Development and Maintenance

NssMPClib is developed and maintained by the XDU NSS Lab under the MIT License. The project provides:

* **API Documentation**: Available at [https://www.xidiannss.com/doc/NssMPClib/index.html](https://www.xidiannss.com/doc/NssMPClib/index.html)
* **Debug Framework**: Comprehensive testing suite in the `debug/` directory
* **Contact**: [xidiannss@gmail.com](mailto:xidiannss@gmail.com)

**Sources:** [README.md L85-L100](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/README.md#L85-L100)

 [LICENSE L1-L22](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/LICENSE#L1-L22)