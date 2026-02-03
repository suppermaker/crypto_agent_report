# Overview

> **Relevant source files**
> * [.github/workflows/hpu_hlapi_tests.yml](https://github.com/zama-ai/tfhe-rs/blob/215ded90/.github/workflows/hpu_hlapi_tests.yml)
> * [tfhe/docs/README.md](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/docs/README.md)
> * [tfhe/docs/SUMMARY.md](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/docs/SUMMARY.md)
> * [tfhe/docs/_static/tfhe-rs-doc-home.png](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/docs/_static/tfhe-rs-doc-home.png)
> * [tfhe/docs/fhe-computation/operations/dot-product.md](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/docs/fhe-computation/operations/dot-product.md)
> * [tfhe/docs/fhe-computation/operations/ternary-conditional-operations.md](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/docs/fhe-computation/operations/ternary-conditional-operations.md)
> * [tfhe/docs/getting_started/README.md](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/docs/getting_started/README.md)
> * [tfhe/src/test_user_docs.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/test_user_docs.rs)

This document provides a high-level introduction to the tfhe-rs repository, summarizing its purpose as a fully homomorphic encryption library and providing architectural orientation. It covers the system's core purpose, major components, API layers, and development infrastructure.

For detailed information about specific API layers, see [High-Level APIs](/zama-ai/tfhe-rs/2-high-level-apis). For cryptographic implementation details, see [Core Cryptography](/zama-ai/tfhe-rs/3-core-cryptography). For GPU acceleration specifics, see [GPU Acceleration](/zama-ai/tfhe-rs/4-gpu-acceleration).

## System Purpose

**tfhe-rs** is a pure Rust implementation of Fully Homomorphic Encryption over the Torus (TFHE) that enables Boolean and integer arithmetic operations on encrypted data. The library provides multiple abstraction levels, from high-level developer-friendly APIs to low-level cryptographic primitives, along with language bindings for C, JavaScript, and WebAssembly environments.

The system implements Zama's variant of TFHE, supporting homomorphic operations through programmable bootstrapping and providing GPU acceleration capabilities for performance-critical applications.

Sources: [tfhe/docs/README.md L1-L79](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/docs/README.md#L1-L79)

 [tfhe/docs/getting_started/README.md L1-L49](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/docs/getting_started/README.md#L1-L49)

## System Architecture Overview

The tfhe-rs system is organized in a layered architecture spanning from high-level user APIs down to core cryptographic primitives, with extensive testing and CI/CD infrastructure.

### Core Architecture Layers

```mermaid
flowchart TD

subgraph Specialized_Components ["Specialized Components"]
end

subgraph Core_Cryptographic_Layer ["Core Cryptographic Layer"]
end

subgraph FineGrained_APIs ["Fine-Grained APIs"]
end

subgraph UserFacing_APIs ["User-Facing APIs"]
end

subgraph Development_Infrastructure ["Development Infrastructure"]
end

BUILD_SYSTEM["Makefile Build System"]
CI_CD["GitHub Actions Workflows"]
TESTING["Testing Framework"]
BENCHMARKS["Benchmarking System"]
HL_API["High-Level APIFheUint/FheInt/FheBool"]
COMPACT["CompactCiphertextList"]
C_API["C API Bindings"]
WASM_API["WASM/JS APIs"]
INTEGER_API["Integer Operations"]
SHORTINT_API["Shortint Operations"]
BOOLEAN_API["Boolean Operations"]
CORE_CRYPTO["Core Crypto Primitives"]
FFT["FFT Implementations"]
PBS["Programmable Bootstrapping"]
PARAMS["Parameter Management"]
GPU_BACKEND["CUDA Backend"]
ZK_PROOFS["Zero-Knowledge Proofs"]
HPU_BACKEND["HPU Backend"]
```

Sources: [tfhe/docs/SUMMARY.md L1-L116](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/docs/SUMMARY.md#L1-L116)

 [tfhe/src/test_user_docs.rs L1-L257](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/test_user_docs.rs#L1-L257)

### API Ecosystem and Language Bindings

```

```

Sources: [tfhe/docs/SUMMARY.md L75-L77](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/docs/SUMMARY.md#L75-L77)

 [tfhe/src/test_user_docs.rs L213-L257](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/test_user_docs.rs#L213-L257)

## Key System Components

### High-Level API Types

The primary user interface consists of encrypted type wrappers that provide intuitive operations while maintaining cryptographic security:

| Component | Purpose | Key Types |
| --- | --- | --- |
| Integer Types | Encrypted integer arithmetic | `FheUint8`, `FheUint16`, `FheUint32`, `FheUint64`, `FheInt8`, `FheInt16`, `FheInt32`, `FheInt64` |
| Boolean Type | Encrypted boolean operations | `FheBool` |
| Compact Storage | Efficient ciphertext batching | `CompactCiphertextList`, `ProvenCompactCiphertextList` |
| Key Management | Cryptographic key handling | `ClientKey`, `ServerKey`, `ConfigBuilder` |

### Core Cryptographic Components

The underlying cryptographic implementation provides the mathematical foundations:

| Layer | Purpose | Key Components |
| --- | --- | --- |
| Parameter Management | Cryptographic parameter sets | `ShortintParameterSet`, key caching system |
| Core Primitives | Low-level TFHE operations | FFT implementations, decomposition algorithms |
| Programmable Bootstrapping | Homomorphic function evaluation | Multi-bit PBS, bootstrap key conversion |
| Server Operations | Encrypted computation execution | `ServerKey` operations, carry propagation |

### Acceleration Backends

Performance-critical operations are accelerated through specialized backends:

| Backend | Purpose | Key Features |
| --- | --- | --- |
| CUDA GPU | GPU-accelerated operations | `CudaServerKey`, device memory management, multi-GPU support |
| HPU | Habana Gaudi acceleration | HPU-specific optimizations |
| CPU Parallel | Multi-threaded CPU execution | Rayon-based parallelization |

Sources: [tfhe/docs/fhe-computation/operations/ternary-conditional-operations.md L1-L70](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/docs/fhe-computation/operations/ternary-conditional-operations.md#L1-L70)

 [tfhe/docs/fhe-computation/operations/dot-product.md L1-L38](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/docs/fhe-computation/operations/dot-product.md#L1-L38)

 [.github/workflows/hpu_hlapi_tests.yml

1-74](https://github.com/zama-ai/tfhe-rs/blob/215ded90/.github/workflows/hpu_hlapi_tests.yml#L1-L74)

## Development Infrastructure

### Build and CI/CD System

```mermaid
flowchart TD

subgraph Test_Execution ["Test Execution"]
end

subgraph Cloud_Infrastructure ["Cloud Infrastructure"]
end

subgraph GitHub_Actions ["GitHub Actions"]
end

subgraph Development ["Development"]
end

MAKEFILE["MakefilePrimary build orchestration"]
JUSTFILE["JustfileTask automation"]
CARGO["Cargo.tomlRust package management"]
WORKFLOWS["Workflow files.github/workflows/"]
SHOULD_RUN["should-run jobChange detection"]
SETUP_INSTANCE["setup-instance jobRunner provisioning"]
AWS_INSTANCES["AWS EC2m6i.32xlarge, hpc7a.96xlarge"]
HYPERSTACK["Hyperstack GPUH100, L40 instances"]
MACOS_RUNNERS["macOS runnersM1 self-hosted"]
CPU_TESTS["CPU test suiteFast/Full/Integer modes"]
GPU_TESTS["GPU test suiteCUDA backend validation"]
WASM_TESTS["WASM test suiteBrowser compatibility"]
DOC_TESTS["Documentation teststest_user_docs.rs"]

    MAKEFILE --> WORKFLOWS
    JUSTFILE --> WORKFLOWS
```

Sources: [tfhe/src/test_user_docs.rs L1-L257](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/test_user_docs.rs#L1-L257)

 [.github/workflows/hpu_hlapi_tests.yml

1-74](https://github.com/zama-ai/tfhe-rs/blob/215ded90/.github/workflows/hpu_hlapi_tests.yml#L1-L74)

### Documentation and Testing Framework

The system maintains comprehensive documentation through executable tests and examples:

| Component | Purpose | Implementation |
| --- | --- | --- |
| Documentation Tests | Validate code examples in docs | `test_user_docs.rs` with `doctest!` macros |
| API Documentation | Generated Rust documentation | docs.rs integration |
| Tutorial System | Step-by-step learning guides | Markdown files with executable examples |
| Benchmark Suite | Performance validation | Criterion-based benchmarking framework |

The documentation system ensures all examples in the markdown documentation files are automatically tested for correctness, covering areas from basic FHE operations to advanced features like GPU acceleration and zero-knowledge proofs.

Sources: [tfhe/src/test_user_docs.rs L1-L212](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/test_user_docs.rs#L1-L212)

 [tfhe/docs/SUMMARY.md L78-L84](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/docs/SUMMARY.md#L78-L84)

## Release and Distribution

The system supports multi-target distribution through automated release workflows:

* **Rust Ecosystem**: Primary distribution via crates.io for the core `tfhe` crate
* **JavaScript Ecosystem**: WebAssembly bindings distributed via npm
* **C Integration**: Header files and libraries for C/C++ integration
* **SLSA Provenance**: Supply chain security through provenance generation

The release system coordinates across multiple package registries while maintaining cryptographic signatures and build reproducibility.

Sources: [tfhe/docs/README.md L67-L71](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/docs/README.md#L67-L71)

 [tfhe/docs/SUMMARY.md L113-L116](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/docs/SUMMARY.md#L113-L116)