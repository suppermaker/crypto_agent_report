# Build System

> **Relevant source files**
> * [.github/workflows/approve_label.yml](https://github.com/zama-ai/tfhe-rs/blob/215ded90/.github/workflows/approve_label.yml)
> * [.github/workflows/cargo_build.yml](https://github.com/zama-ai/tfhe-rs/blob/215ded90/.github/workflows/cargo_build.yml)
> * [.github/workflows/m1_tests.yml](https://github.com/zama-ai/tfhe-rs/blob/215ded90/.github/workflows/m1_tests.yml)
> * [Makefile](https://github.com/zama-ai/tfhe-rs/blob/215ded90/Makefile)
> * [ci/ec2_products_cost.json](https://github.com/zama-ai/tfhe-rs/blob/215ded90/ci/ec2_products_cost.json)
> * [ci/slab.toml](https://github.com/zama-ai/tfhe-rs/blob/215ded90/ci/slab.toml)
> * [tfhe-zk-pok/Cargo.toml](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe-zk-pok/Cargo.toml)
> * [tfhe-zk-pok/src/curve_446/mod.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe-zk-pok/src/curve_446/mod.rs)
> * [tfhe-zk-pok/src/proofs/index.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe-zk-pok/src/proofs/index.rs)
> * [tfhe/Cargo.toml](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/Cargo.toml)
> * [utils/tfhe-versionable-derive/Cargo.toml](https://github.com/zama-ai/tfhe-rs/blob/215ded90/utils/tfhe-versionable-derive/Cargo.toml)
> * [utils/tfhe-versionable/Cargo.toml](https://github.com/zama-ai/tfhe-rs/blob/215ded90/utils/tfhe-versionable/Cargo.toml)
> * [utils/tfhe-versionable/README.md](https://github.com/zama-ai/tfhe-rs/blob/215ded90/utils/tfhe-versionable/README.md)

This document details the build system for TFHE-rs, explaining the structure of the build process, available build targets, feature flags, and how to compile the library with different configurations. For information about the overall architecture, see [Architecture Overview](/zama-ai/tfhe-rs/1.1-architecture-overview).

## Overview

TFHE-rs uses a Makefile-based build system that orchestrates the entire development workflow. The Makefile serves as the primary interface for:

1. **Tool Installation and Environment Setup** - Automated installation of Rust toolchains, development tools, and dependencies
2. **Build Orchestration** - Coordinating Cargo builds with proper feature flags and toolchain selection
3. **Quality Assurance** - Running linters, formatters, and security checks across multiple languages
4. **Testing Infrastructure** - Executing comprehensive test suites across different backends and platforms
5. **Release Management** - Building distribution artifacts for multiple platforms and language bindings

### Build System Architecture

```mermaid
flowchart TD

subgraph Build_Execution ["Build Execution"]
end

subgraph Development_Tools ["Development Tools"]
end

subgraph Toolchain_Management ["Toolchain Management"]
end

subgraph Makefile_Orchestration_Layer ["Makefile Orchestration Layer"]
end

make_targets["Makefile Targets"]
env_setup["Environment Variables"]
tool_mgmt["Tool Management"]
rs_build["RS_BUILD_TOOLCHAIN(stable)"]
rs_check["RS_CHECK_TOOLCHAIN(from toolchain.txt)"]
install_tools["install_rs_*_toolchain"]
nextest["cargo-nextest"]
wasm_pack["wasm-pack"]
tarpaulin["cargo-tarpaulin"]
browsers["Chrome/Firefox"]
cargo_build["cargo build"]
feature_flags["Feature Selection"]
target_platforms["Target Platforms"]
```

Sources: [Makefile L1-L50](https://github.com/zama-ai/tfhe-rs/blob/215ded90/Makefile#L1-L50)

 [Makefile L86-L248](https://github.com/zama-ai/tfhe-rs/blob/215ded90/Makefile#L86-L248)

## Toolchain Configuration

The build system defines two primary Rust toolchains:

1. **Build Toolchain** (`RS_BUILD_TOOLCHAIN`) - Used for building the library, defaults to `stable`
2. **Check Toolchain** (`RS_CHECK_TOOLCHAIN`) - Used for linting and testing, specified in `toolchain.txt`

```mermaid
flowchart TD

subgraph Build_Targets ["Build Targets"]
end

subgraph Toolchain_Management ["Toolchain Management"]
end

Build["RS_BUILD_TOOLCHAIN (stable)"]
Check["RS_CHECK_TOOLCHAIN (from toolchain.txt)"]
Targets["Target Platforms"]
CPU["CPU Build"]
GPU["GPU Build (CUDA)"]
WASM["WebAssembly Build"]

    Build --> CPU
    Build --> GPU
    Build --> WASM
    Check --> CPU
    Check --> GPU
    Check --> WASM
    Targets --> CPU
    Targets --> WASM
```

Sources: [Makefile L3-L7](https://github.com/zama-ai/tfhe-rs/blob/215ded90/Makefile#L3-L7)

The Makefile provides helper targets to check and install the required toolchains:

| Target | Description |
| --- | --- |
| `rs_check_toolchain` | Echo the Rust toolchain used for checks |
| `rs_build_toolchain` | Echo the Rust toolchain used for builds |
| `install_rs_check_toolchain` | Install the check toolchain |
| `install_rs_build_toolchain` | Install the build toolchain |
| `install_build_wasm32_target` | Install the WebAssembly target |

Sources: [Makefile L74-L103](https://github.com/zama-ai/tfhe-rs/blob/215ded90/Makefile#L74-L103)

## Feature Configuration

TFHE-rs uses Rust's feature flags to enable different functional modules. The main features are:

| Feature | Description | Dependencies |
| --- | --- | --- |
| `boolean` | Boolean encryption operations | - |
| `shortint` | Short integer operations | `sha3` |
| `integer` | Integer operations | `shortint`, `strum` |
| `strings` | String operations | `integer` |
| `gpu` | GPU acceleration | `tfhe-cuda-backend`, `shortint` |
| `zk-pok` | Zero-knowledge proofs | `tfhe-zk-pok` |
| `extended-types` | Additional FHE integer types | - |

Sources: [tfhe/Cargo.toml L86-L97](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/Cargo.toml#L86-L97)

 [tfhe/Cargo.toml L62-L73](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/Cargo.toml#L62-L73)

```mermaid
flowchart TD

subgraph Feature_Dependencies ["Feature Dependencies"]
end

boolean["boolean"]
shortint["shortint"]
integer["integer"]
strings["strings"]
gpu["gpu"]
zkpok["zk-pok"]
extended["extended-types"]
sha3["sha3 crate"]
strum["strum crate"]
cuda["tfhe-cuda-backend"]
zkp["tfhe-zk-pok crate"]

    shortint --> sha3
    integer --> shortint
    integer --> strum
    strings --> integer
    gpu --> shortint
    gpu --> cuda
    zkpok --> zkp
```

Sources: [tfhe/Cargo.toml L86-L97](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/Cargo.toml#L86-L97)

## Build Target Orchestration

The Makefile provides a hierarchical system of build targets that coordinate Cargo builds with proper toolchain and feature selection:

### Core Build Targets

```mermaid
flowchart TD

subgraph Cargo_Execution ["Cargo Execution"]
end

subgraph Specialized_Builds ["Specialized Builds"]
end

subgraph Core_Library_Builds ["Core Library Builds"]
end

build_core["build_core"]
build_core_experimental["build_core_experimental"]
build_boolean["build_boolean"]
build_shortint["build_shortint"]
build_integer["build_integer"]
build_tfhe_full["build_tfhe_full"]
build_c_api["build_c_api"]
build_c_api_gpu["build_c_api_gpu"]
build_web_js_api["build_web_js_api"]
build_node_js_api["build_node_js_api"]
build_tfhe_coverage["build_tfhe_coverage"]
cargo_build_stable["cargo +stable build"]
cargo_build_check["cargo +check-toolchain build"]
rustflags["RUSTFLAGS=-C target-cpu=native"]
cargo_profile["CARGO_PROFILE=release"]
```

Sources: [Makefile L518-L560](https://github.com/zama-ai/tfhe-rs/blob/215ded90/Makefile#L518-L560)

### Feature Flag Coordination

| Build Target | Cargo Features | Toolchain | Profile |
| --- | --- | --- | --- |
| `build_core` | (none) | `RS_BUILD_TOOLCHAIN` | `CARGO_PROFILE` |
| `build_core_experimental` | `experimental` | `RS_BUILD_TOOLCHAIN` | `CARGO_PROFILE` |
| `build_boolean` | `boolean` | `RS_BUILD_TOOLCHAIN` | `CARGO_PROFILE` |
| `build_shortint` | `shortint` | `RS_BUILD_TOOLCHAIN` | `CARGO_PROFILE` |
| `build_integer` | `integer` | `RS_BUILD_TOOLCHAIN` | `CARGO_PROFILE` |
| `build_tfhe_full` | `boolean,shortint,integer` | `RS_BUILD_TOOLCHAIN` | `CARGO_PROFILE` |

Sources: [Makefile L518-L554](https://github.com/zama-ai/tfhe-rs/blob/215ded90/Makefile#L518-L554)

### Language Binding Build Orchestration

```mermaid
flowchart TD

subgraph Feature_Configurations ["Feature Configurations"]
end

subgraph Tool_Dependencies ["Tool Dependencies"]
end

subgraph API_Build_Targets ["API Build Targets"]
end

build_c_api["build_c_api"]
build_c_api_gpu["build_c_api_gpu"]
build_web_js_api["build_web_js_api"]
build_node_js_api["build_node_js_api"]
build_web_js_api_parallel["build_web_js_api_parallel"]
install_wasm_pack["install_wasm_pack"]
wasm_pack_build["wasm-pack build"]
cbindgen["cbindgen"]
c_api_features["boolean-c-api,shortint-c-api,high-level-c-api,zk-pok"]
wasm_features["boolean-client-js-wasm-api,shortint-client-js-wasm-api,integer-client-js-wasm-api"]
gpu_features["c_api_features + gpu"]
parallel_features["wasm_features + parallel-wasm-api"]
```

Sources: [Makefile L561-L595](https://github.com/zama-ai/tfhe-rs/blob/215ded90/Makefile#L561-L595)

### Advanced Build Features

| Target | Special Configuration | Purpose |
| --- | --- | --- |
| `build_c_api_experimental_deterministic_fft` | `experimental-force_fft_algo_dif4` | Deterministic FFT for testing |
| `build_web_js_api_parallel` | `parallel-wasm-api`, atomics, bulk-memory | Multi-threaded WebAssembly |
| `build_tfhe_coverage` | `--cfg tarpaulin` | Code coverage instrumentation |

Sources: [Makefile L573-L595](https://github.com/zama-ai/tfhe-rs/blob/215ded90/Makefile#L573-L595)

## Build Process Architecture

The following diagram illustrates how the build process flows from Makefile targets to feature flags and ultimately compiled artifacts:

```mermaid
flowchart TD

subgraph Output_Artifacts ["Output Artifacts"]
end

subgraph Cargo_Build_System ["Cargo Build System"]
end

subgraph Build_Infrastructure ["Build Infrastructure"]
end

subgraph User_Entry_Points ["User Entry Points"]
end

make["make"]
cargo["cargo build --features=..."]
mk["Makefile"]
profile["CARGO_PROFILE(default: release)"]
rustflags["RUSTFLAGS(target-cpu=native)"]
cargotoml["tfhe/Cargo.toml"]
deps["Dependencies"]
features["Feature Configuration"]
lib["Library (.rlib)"]
staticlib["Static Library (.a)"]
dynamiclib["Dynamic Library (.so/.dll)"]
wasm["WebAssembly (.wasm)"]

    make --> mk
    mk --> cargo
    mk --> profile
    mk --> rustflags
    cargo --> cargotoml
    cargotoml --> deps
    cargotoml --> features
    features --> lib
    features --> staticlib
    features --> dynamiclib
    features --> wasm
```

Sources: [Makefile L474-L558](https://github.com/zama-ai/tfhe-rs/blob/215ded90/Makefile#L474-L558)

 [tfhe/Cargo.toml L335-L337](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/Cargo.toml#L335-L337)

## Testing Infrastructure

TFHE-rs has an extensive testing infrastructure for ensuring correctness across all modules:

```mermaid
flowchart TD

subgraph Test_Commands ["Test Commands"]
end

subgraph Module_Tests ["Module Tests"]
end

subgraph Test_Types ["Test Types"]
end

unit["Unit Tests"]
integration["Integration Tests"]
bench["Benchmarks"]
doc["Doc Tests"]
core_crypto["Core Crypto Tests"]
boolean["Boolean Tests"]
shortint["Shortint Tests"]
integer["Integer Tests"]
gpu["GPU Tests"]
c_api["C API Tests"]
wasm["WebAssembly Tests"]
test_core["test_core_crypto"]
test_boolean["test_boolean"]
test_shortint["test_shortint"]
test_integer["test_integer_ci"]
test_gpu["test_gpu"]
test_c_api["test_c_api"]

    unit --> boolean
    unit --> shortint
    unit --> integer
    unit --> gpu
    integration --> wasm
```

Sources: [Makefile L565-L724](https://github.com/zama-ai/tfhe-rs/blob/215ded90/Makefile#L565-L724)

Key test targets include:

| Target | Description |
| --- | --- |
| `test_core_crypto` | Test core cryptographic operations |
| `test_boolean` | Test boolean operations |
| `test_shortint` | Test shortint operations |
| `test_integer_ci` | Run integer tests for CI |
| `test_gpu` | Test GPU acceleration |
| `test_c_api` | Test C API |

Sources: [Makefile L565-L724](https://github.com/zama-ai/tfhe-rs/blob/215ded90/Makefile#L565-L724)

## Cross-platform and Backend Support

TFHE-rs supports multiple platforms and backends, with specialized build and test targets:

| Platform/Backend | Build Targets | Test Targets |
| --- | --- | --- |
| Linux CPU | All standard targets | All standard test targets |
| macOS CPU | All standard targets | All standard test targets |
| Windows CPU | Limited support | Limited support |
| Linux GPU (CUDA) | `build_c_api_gpu`, etc. | `test_gpu`, `test_core_crypto_gpu`, etc. |
| WebAssembly | `build_web_js_api`, `build_node_js_api` | Browser-based tests |

Sources: [Makefile L518-L635](https://github.com/zama-ai/tfhe-rs/blob/215ded90/Makefile#L518-L635)

## Tool Installation and Environment Setup

The Makefile provides comprehensive tool installation and environment management capabilities through dedicated targets:

### Rust Toolchain Installation

| Target | Description | Purpose |
| --- | --- | --- |
| `install_rs_build_toolchain` | Install stable Rust toolchain | Building release artifacts |
| `install_rs_check_toolchain` | Install toolchain from `toolchain.txt` | Linting and development checks |
| `install_build_wasm32_target` | Install WebAssembly target | Building WASM bindings |

Sources: [Makefile L86-L107](https://github.com/zama-ai/tfhe-rs/blob/215ded90/Makefile#L86-L107)

### Development Tools Installation

| Target | Description | Required For |
| --- | --- | --- |
| `install_cargo_nextest` | Install `cargo-nextest` test runner | Parallel test execution |
| `install_wasm_bindgen_cli` | Install `wasm-bindgen` CLI | WebAssembly bindings |
| `install_wasm_pack` | Install `wasm-pack` | JavaScript package building |
| `install_node` | Install Node.js via nvm | JavaScript testing |
| `install_tarpaulin` | Install code coverage tool | Coverage reporting |
| `install_dieharder` | Install randomness testing suite | Cryptographic validation |

Sources: [Makefile L109-L158](https://github.com/zama-ai/tfhe-rs/blob/215ded90/Makefile#L109-L158)

### Web Testing Infrastructure

The build system includes specialized targets for web browser testing:

| Target | Description |
| --- | --- |
| `install_chrome_browser` | Download Chrome browser for Linux |
| `install_chrome_web_driver` | Install Chrome WebDriver |
| `install_firefox_browser` | Download Firefox browser for Linux |
| `install_firefox_web_driver` | Install Firefox WebDriver (geckodriver) |

Sources: [Makefile L195-L229](https://github.com/zama-ai/tfhe-rs/blob/215ded90/Makefile#L195-L229)

### Tool Installation Architecture

```mermaid
flowchart TD

subgraph Verification_Targets ["Verification Targets"]
end

subgraph Installation_Targets ["Installation Targets"]
end

subgraph Tool_Categories ["Tool Categories"]
end

rust_tools["Rust Toolchains"]
cargo_tools["Cargo Extensions"]
web_tools["Web Testing Tools"]
system_tools["System Tools"]
install_rs_build_toolchain["install_rs_build_toolchain"]
install_rs_check_toolchain["install_rs_check_toolchain"]
install_cargo_nextest["install_cargo_nextest"]
install_wasm_pack["install_wasm_pack"]
install_chrome_browser["install_chrome_browser"]
install_node["install_node"]
install_tarpaulin["install_tarpaulin"]
check_nvm_installed["check_nvm_installed"]
check_actionlint_installed["check_actionlint_installed"]
check_linelint_installed["check_linelint_installed"]
```

Sources: [Makefile L86-L248](https://github.com/zama-ai/tfhe-rs/blob/215ded90/Makefile#L86-L248)

## Development Workflow Orchestration

The Makefile orchestrates a comprehensive development workflow spanning code quality, testing, and release preparation:

### Code Quality Pipeline

```mermaid
flowchart TD

subgraph Security ["Security"]
end

subgraph Linting ["Linting"]
end

subgraph Format_Checking ["Format Checking"]
end

subgraph Formatting ["Formatting"]
end

fmt["fmt"]
fmt_js["fmt_js"]
fmt_gpu["fmt_gpu"]
fmt_c_tests["fmt_c_tests"]
check_fmt["check_fmt"]
check_fmt_js["check_fmt_js"]
check_fmt_gpu["check_fmt_gpu"]
check_fmt_c_tests["check_fmt_c_tests"]
clippy_all["clippy_all"]
clippy_fast["clippy_fast"]
check_typos["check_typos"]
lint_workflow["lint_workflow"]
check_workflow_security["check_workflow_security"]
check_newline["check_newline"]
```

Sources: [Makefile L252-L340](https://github.com/zama-ai/tfhe-rs/blob/215ded90/Makefile#L252-L340)

### Multi-Language Support

The build system handles formatting and linting across multiple languages:

| Language | Format Target | Check Target | Tools Used |
| --- | --- | --- | --- |
| Rust | `fmt` | `check_fmt` | `cargo fmt` |
| JavaScript | `fmt_js` | `check_fmt_js` | Node.js formatters |
| CUDA | `fmt_gpu` | `check_fmt_gpu` | Custom formatting scripts |
| C/C++ | `fmt_c_tests` | `check_fmt_c_tests` | `clang-format` |

Sources: [Makefile L252-L292](https://github.com/zama-ai/tfhe-rs/blob/215ded90/Makefile#L252-L292)

### Comprehensive Linting Targets

| Target | Description | Scope |
| --- | --- | --- |
| `clippy_all` | All clippy lints | Complete codebase |
| `clippy_fast` | Essential clippy lints | Core functionality |
| `clippy_gpu` | GPU-specific lints | CUDA backend |
| `clippy_rustdoc` | Documentation lints | Doc tests |
| `clippy_c_api` | C API lints | C bindings |
| `clippy_js_wasm_api` | WebAssembly lints | JavaScript bindings |

Sources: [Makefile L486-L493](https://github.com/zama-ai/tfhe-rs/blob/215ded90/Makefile#L486-L493)

## Versioning System

TFHE-rs uses the `tfhe-versionable` crate for backward-compatible serialization across versions:

```mermaid
flowchart TD

subgraph Serialization_Process ["Serialization Process"]
end

subgraph Versioning_Components ["Versioning Components"]
end

tfhe_versionable["tfhe-versionable"]
derive["tfhe-versionable-derive"]
traits["Versionize, Version, VersionsDispatch Traits"]
serialize["Object → Serialized Data"]
deserialize["Serialized Data → Object"]
upgrade["Old Version → New Version"]

    derive --> traits
```

Sources: [utils/tfhe-versionable/README.md L1-L67](https://github.com/zama-ai/tfhe-rs/blob/215ded90/utils/tfhe-versionable/README.md#L1-L67)

 [utils/tfhe-versionable/Cargo.toml L1-L32](https://github.com/zama-ai/tfhe-rs/blob/215ded90/utils/tfhe-versionable/Cargo.toml#L1-L32)

 [utils/tfhe-versionable-derive/Cargo.toml L1-L21](https://github.com/zama-ai/tfhe-rs/blob/215ded90/utils/tfhe-versionable-derive/Cargo.toml#L1-L21)

## Development Workflow Examples

The Makefile orchestrates complete development workflows through target dependencies and environment management:

### Complete Development Setup

```
# Install all required tools
make install_rs_build_toolchain
make install_rs_check_toolchain
make install_cargo_nextest
make install_wasm_pack

# Format and check code quality
make fmt
make check_fmt
make clippy_fast

# Build and test
make build_tfhe_full
make test_core_crypto
```

### CI/CD Workflow Orchestration

```mermaid
flowchart TD

subgraph Test_Phase ["Test Phase"]
end

subgraph Build_Phase ["Build Phase"]
end

subgraph Quality_Phase ["Quality Phase"]
end

subgraph Setup_Phase ["Setup Phase"]
end

install_toolchains["install_rs_*_toolchain"]
install_tools["install_cargo_nextestinstall_wasm_packinstall_tarpaulin"]
env_setup["Environment Variables"]
check_fmt["check_fmt"]
clippy_fast["clippy_fast"]
check_typos["check_typos"]
check_workflow_security["check_workflow_security"]
build_core["build_core"]
build_tfhe_full["build_tfhe_full"]
build_c_api["build_c_api"]
build_web_js_api["build_web_js_api"]
test_core_crypto["test_core_crypto"]
test_boolean["test_boolean"]
test_shortint_ci["test_shortint_ci"]
test_integer_ci["test_integer_ci"]
```

### GPU Development Workflow

```
# GPU-specific setup and testing
make install_rs_build_toolchain
make build_c_api_gpu
make test_cuda_backend
make test_core_crypto_gpu
make test_integer_gpu_ci
```

### WebAssembly Development Workflow

```
# WebAssembly development setup
make install_wasm_pack
make install_node
make install_chrome_browser
make install_firefox_browser
make build_web_js_api_parallel
make test_wasm
```

Sources: [Makefile L86-L248](https://github.com/zama-ai/tfhe-rs/blob/215ded90/Makefile#L86-L248)

 [Makefile L518-L724](https://github.com/zama-ai/tfhe-rs/blob/215ded90/Makefile#L518-L724)

## Summary

The TFHE-rs build system provides a flexible and comprehensive framework for building, testing, and deploying the library with different feature sets, on different platforms, and with different backend optimizations. The combination of Make and Cargo allows for both high-level orchestration and fine-grained control of the build process.

For more information about specific modules, refer to:

* [Core Cryptography](/zama-ai/tfhe-rs/2-high-level-apis) for details on the cryptographic foundations
* [Data Types and Operations](/zama-ai/tfhe-rs/3-core-cryptography) for information on supported data types
* [GPU Acceleration](/zama-ai/tfhe-rs/4-gpu-acceleration) for details on CUDA-based acceleration
* [CI/CD and Development](/zama-ai/tfhe-rs/7-cicd-and-development) for information on the continuous integration process