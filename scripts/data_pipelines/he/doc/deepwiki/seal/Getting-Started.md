# Getting Started

> **Relevant source files**
> * [CHANGES.md](https://github.com/pfsongzw/SEAL/blob/c9c807c3/CHANGES.md)
> * [CMakeLists.txt](https://github.com/pfsongzw/SEAL/blob/c9c807c3/CMakeLists.txt)
> * [README.md](https://github.com/pfsongzw/SEAL/blob/c9c807c3/README.md)
> * [native/bench/CMakeLists.txt](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/bench/CMakeLists.txt)
> * [native/examples/1_bfv_basics.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/1_bfv_basics.cpp)
> * [native/examples/2_encoders.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/2_encoders.cpp)
> * [native/examples/3_levels.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/3_levels.cpp)
> * [native/examples/CMakeLists.txt](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/CMakeLists.txt)
> * [native/examples/examples.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/examples.cpp)
> * [native/examples/examples.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/examples.h)

This page provides an overview of how to install Microsoft SEAL and begin using the library. It covers the available installation methods, optional dependencies, and the recommended learning path through the provided examples.

For detailed build instructions including CMake configuration options and platform-specific guidance, see [Building and Installing SEAL](/pfsongzw/SEAL/2.1-building-and-installing-seal). For a hands-on walkthrough of your first SEAL program, see [Quick Start Tutorial](/pfsongzw/SEAL/2.2-quick-start-tutorial).

## Installation Options

Microsoft SEAL can be installed through several methods, each suited to different platforms and use cases:

```mermaid
flowchart TD

subgraph Output ["Output"]
end

subgraph Manual_Build ["Manual Build"]
end

subgraph Package_Managers ["Package Managers"]
end

USER["User Needs SEAL"]
NUGET["NuGet PackageMicrosoft.Research.SEALNet.NET/Windows/Linux/macOS/iOS/Android"]
VCPKG["vcpkgC++ LibraryCross-platform"]
HOMEBREW["HomebrewmacOS"]
FREEBSD["FreeBSD Portssecurity/seal"]
CMAKE["CMake Build Systemnative/CMakeLists.txtFull control over options"]
STATIC["libseal.a / seal.libStatic Library"]
SHARED["libseal.so / seal.dllShared Library (optional)"]
DOTNET["SEALNet.dll.NET Wrapper"]
EXAMPLES["Example Executablessealexamples"]

    USER --> NUGET
    USER --> VCPKG
    USER --> HOMEBREW
    USER --> FREEBSD
    USER --> CMAKE
    NUGET --> DOTNET
    VCPKG --> STATIC
    HOMEBREW --> STATIC
    FREEBSD --> STATIC
    CMAKE --> STATIC
    CMAKE --> SHARED
    CMAKE --> DOTNET
    CMAKE --> EXAMPLES
```

**Sources:** [README.md L112-L196](https://github.com/pfsongzw/SEAL/blob/c9c807c3/README.md#L112-L196)

 [CMakeLists.txt L1-L27](https://github.com/pfsongzw/SEAL/blob/c9c807c3/CMakeLists.txt#L1-L27)

### Quick Installation Methods

| Method | Platforms | Best For | Command |
| --- | --- | --- | --- |
| **NuGet** | Windows, Linux, macOS, Android, iOS | .NET developers | Add `Microsoft.Research.SEALNet` package to project |
| **vcpkg** | Windows, Linux, macOS | C++ developers | `./vcpkg install seal` |
| **Homebrew** | macOS | macOS C++ developers | `brew install seal` |
| **FreeBSD Ports** | FreeBSD | FreeBSD users | `pkg install seal` |
| **Manual CMake** | All platforms | Custom configuration, contributors | `cmake -S . -B build && cmake --build build` |

The NuGet package is pre-built and requires no compilation. Package managers like vcpkg and Homebrew automatically download, build, and install SEAL with default options. Manual CMake builds provide full control over [optional dependencies](https://github.com/pfsongzw/SEAL/blob/c9c807c3/optional dependencies)

 and build configuration.

**Sources:** [README.md L114-L196](https://github.com/pfsongzw/SEAL/blob/c9c807c3/README.md#L114-L196)

## Optional Dependencies

Microsoft SEAL has no required dependencies but supports several optional third-party libraries that enhance functionality or performance. When building manually, these can be automatically downloaded and built by CMake (when `SEAL_BUILD_DEPS=ON`, the default) or sourced from system installations.

### Dependency Overview

| Dependency | CMake Option | Default | Purpose | Performance Impact |
| --- | --- | --- | --- | --- |
| **[Intel HEXL](https://github.com/pfsongzw/SEAL/blob/c9c807c3/Intel HEXL)** | `SEAL_USE_INTEL_HEXL` | OFF | Accelerates low-level NTT and modular arithmetic | Significant on AVX512-IFMA52 processors |
| **[Microsoft GSL](https://github.com/pfsongzw/SEAL/blob/c9c807c3/Microsoft GSL)** | `SEAL_USE_MSGSL` | ON | Provides `gsl::span` for bounds-checked array views | Improved API ergonomics, potential performance gains |
| **[ZLIB](https://github.com/pfsongzw/SEAL/blob/c9c807c3/ZLIB)** | `SEAL_USE_ZLIB` | ON | Compressed serialization | ~50% size reduction for ciphertexts |
| **[Zstandard](https://github.com/pfsongzw/SEAL/blob/c9c807c3/Zstandard)** | `SEAL_USE_ZSTD` | ON | Compressed serialization (much faster) | ~50% size reduction, 20-30× faster than ZLIB |

**Sources:** [README.md L122-L169](https://github.com/pfsongzw/SEAL/blob/c9c807c3/README.md#L122-L169)

 [CMakeLists.txt L128-L232](https://github.com/pfsongzw/SEAL/blob/c9c807c3/CMakeLists.txt#L128-L232)

### Intel HEXL

Intel HEXL provides hardware-accelerated implementations of cryptographic primitives, particularly beneficial on Intel processors with the AVX512-IFMA52 instruction set. It accelerates Number Theoretic Transform (NTT) operations and modular arithmetic, which are the performance bottleneck in homomorphic encryption operations.

**Sources:** [README.md L141-L143](https://github.com/pfsongzw/SEAL/blob/c9c807c3/README.md#L141-L143)

### Microsoft GSL

Microsoft GSL (Guidelines Support Library) is a header-only library providing `gsl::span`, a view type for safe array access. When available, SEAL's `BatchEncoder` and `CKKSEncoder` can encode from and decode to `gsl::span` instead of `std::vector`, which can improve performance by avoiding memory copies.

**Sources:** [README.md L145-L149](https://github.com/pfsongzw/SEAL/blob/c9c807c3/README.md#L145-L149)

### Compression Libraries (ZLIB and Zstandard)

While ciphertext data is indistinguishable from random, SEAL serializes polynomial coefficients as 64-bit integers modulo specific prime numbers. In CKKS, these primes can be small (e.g., 30 bits), leaving nearly half of each 64-bit word as zeros. Compression libraries eliminate this wasted space.

If both ZLIB and Zstandard support are enabled, Zstandard is used by default (`Serialization::compr_mode_default`) due to its superior performance (20-30× faster). Compression can be disabled explicitly by passing `compr_mode_type::none` to serialization methods.

**Note:** Compressed `SecretKey` sizes could theoretically leak information. If this is a concern, save secret keys in uncompressed form.

**Sources:** [README.md L151-L168](https://github.com/pfsongzw/SEAL/blob/c9c807c3/README.md#L151-L168)

 [native/src/seal/serialization.h

162](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/serialization.h#L162-L162)

## Installation Paths

### NuGet Package Installation (.NET)

For .NET developers, the multiplatform NuGet package is the easiest installation method:

1. Add the `Microsoft.Research.SEALNet` package to your .NET project
2. The package includes native binaries for Windows (x64, x86), Linux (x64), macOS (x64, arm64), Android (arm64-v8a, x86_64), and iOS (arm64, x86_64)
3. Begin using SEAL classes in C# immediately

The .NET wrapper requires 64-bit platforms only.

**Sources:** [README.md L176-L181](https://github.com/pfsongzw/SEAL/blob/c9c807c3/README.md#L176-L181)

### vcpkg Installation (C++)

```
git clone https://github.com/Microsoft/vcpkg.git
cd vcpkg
./bootstrap-vcpkg.sh  # Windows: ./bootstrap-vcpkg.bat
./vcpkg integrate install
./vcpkg install seal
```

The vcpkg port is maintained by Microsoft team members and community contributors. It builds SEAL with default options and C++17 enabled.

**Sources:** [README.md L183-L196](https://github.com/pfsongzw/SEAL/blob/c9c807c3/README.md#L183-L196)

### Manual CMake Build (All Platforms)

For custom configurations or to build examples and tests:

```
# Basic build
cmake -S . -B build
cmake --build build

# With options
cmake -S . -B build -DSEAL_BUILD_EXAMPLES=ON -DSEAL_USE_INTEL_HEXL=ON
cmake --build build

# Install (optional)
sudo cmake --install build
```

After building, output files are located in:

* Libraries: `build/lib/` (static library `libseal.a` or `seal.lib`)
* Executables: `build/bin/` (examples, tests if enabled)

For detailed build instructions, platform-specific guidance, and all CMake configuration options, see [Building and Installing SEAL](/pfsongzw/SEAL/2.1-building-and-installing-seal).

**Sources:** [README.md L258-L290](https://github.com/pfsongzw/SEAL/blob/c9c807c3/README.md#L258-L290)

 [CMakeLists.txt L97-L99](https://github.com/pfsongzw/SEAL/blob/c9c807c3/CMakeLists.txt#L97-L99)

## Learning Path: The Examples

Microsoft SEAL includes eight heavily commented examples that progressively teach homomorphic encryption concepts and the SEAL API. **These examples are essential** - it is impossible to use SEAL correctly without studying examples 1-6. They provide the necessary conceptual background and demonstrate correct usage patterns.

```mermaid
flowchart TD

subgraph Advanced_Features ["Advanced Features"]
end

subgraph SchemeSpecific_Examples ["Scheme-Specific Examples"]
end

subgraph Foundational_Examples ["Foundational Examples"]
end

EX1["1_bfv_basics.cppBFV encryption schemeBasic workflowNoise budget"]
EX2["2_encoders.cppBatchEncoder (BFV/BGV)CKKSEncoder (CKKS)Data packing"]
EX3["3_levels.cppModulus switching chainParameter managementChain traversal"]
EX4["4_bgv_basics.cppBGV schemeCorrection factorsSimilar to BFV"]
EX5["5_ckks_basics.cppCKKS schemeReal/complex numbersScale managementRescaling"]
EX6["6_rotation.cppGalois keysCyclic rotationsSIMD operations"]
EX7["7_serialization.cppSave/load objectsCompressionSeeded encryption"]
EX8["8_performance.cppBenchmarkingPerformance testing"]
RUNNER["examples.cppExample RunnerInteractive Menu"]

    RUNNER --> EX1
    EX1 --> EX2
    EX2 --> EX3
    EX3 --> EX4
    EX3 --> EX5
    EX4 --> EX6
    EX5 --> EX6
    EX6 --> EX7
    EX7 --> EX8
```

**Sources:** [README.md L198-L223](https://github.com/pfsongzw/SEAL/blob/c9c807c3/README.md#L198-L223)

 [native/examples/examples.cpp L10-L105](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/examples.cpp#L10-L105)

### Example Overview

| File | Purpose | Key Concepts |
| --- | --- | --- |
| `examples.cpp` | Interactive example runner with menu selection | Entry point |
| `1_bfv_basics.cpp` | Introduction to BFV scheme | `EncryptionParameters`, `SEALContext`, `KeyGenerator`, `Encryptor`, `Evaluator`, `Decryptor`, noise budget, relinearization |
| `2_encoders.cpp` | Encoding data for efficient computation | `BatchEncoder` (N slots for integers), `CKKSEncoder` (N/2 slots for reals/complex), SIMD parallelism |
| `3_levels.cpp` | Understanding the modulus switching chain | `parms_id`, chain index, levels, modulus switching for performance |
| `4_bgv_basics.cpp` | BGV scheme for modular arithmetic | Similar to BFV, correction factors, NTT form |
| `5_ckks_basics.cpp` | CKKS scheme for approximate arithmetic | Scale management, rescaling, approximate computations |
| `6_rotation.cpp` | Performing rotations on encrypted vectors | `GaloisKeys`, cyclic rotations, automorphisms |
| `7_serialization.cpp` | Saving and loading SEAL objects | `Serializable<T>`, compression options, seeded encryption |
| `8_performance.cpp` | Performance benchmarking | Timing different operations and parameter sets |

**Sources:** [README.md L204-L214](https://github.com/pfsongzw/SEAL/blob/c9c807c3/README.md#L204-L214)

 [native/examples/examples.h L23-L37](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/examples.h#L23-L37)

### Building the Examples

The examples are built by enabling `SEAL_BUILD_EXAMPLES`:

```
cmake -S . -B build -DSEAL_BUILD_EXAMPLES=ON
cmake --build build
```

This produces the `sealexamples` executable in `build/bin/`. Running it presents an interactive menu for selecting examples.

**Sources:** [native/examples/CMakeLists.txt L20-L43](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/CMakeLists.txt#L20-L43)

 [native/examples/examples.cpp L11-L28](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/examples.cpp#L11-L28)

### Example Execution Flow

The example runner (`examples.cpp`) provides an interactive loop:

1. Displays a menu of available examples
2. Shows current memory pool allocation
3. Accepts user input (1-8 to run an example, 0 to exit)
4. Calls the corresponding example function
5. Returns to the menu

Each example function is self-contained and includes extensive inline comments explaining:

* What parameters are being set and why
* What each operation does
* What the output means
* Common pitfalls and best practices

**Sources:** [native/examples/examples.cpp L10-L105](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/examples.cpp#L10-L105)

## Basic Workflow Overview

The standard SEAL workflow follows this pattern across all schemes:

```mermaid
flowchart TD

subgraph Computation_Phase ["Computation Phase"]
end

subgraph Setup_Phase ["Setup Phase"]
end

PARAMS[""]
CONTEXT[""]
KEYGEN[""]
KEYS[""]
OBJECTS[""]
ENCODER[""]
ENCODE[""]
ENCRYPT[""]
COMPUTE[""]
DECRYPT[""]
DECODE[""]

    PARAMS --> CONTEXT
    CONTEXT --> KEYGEN
    KEYGEN --> KEYS
    KEYS --> OBJECTS
    OBJECTS --> ENCODER
    ENCODER --> ENCODE
    ENCODE --> ENCRYPT
    ENCRYPT --> COMPUTE
    COMPUTE --> DECRYPT
    DECRYPT --> DECODE
```

**Sources:** [native/examples/1_bfv_basics.cpp L43-L187](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/1_bfv_basics.cpp#L43-L187)

### Core Classes and Their Roles

| Class | Header | Purpose | Key Methods |
| --- | --- | --- | --- |
| `EncryptionParameters` | `seal/encryptionparams.h` | Defines scheme and parameters | `set_poly_modulus_degree()`, `set_coeff_modulus()`, `set_plain_modulus()` |
| `SEALContext` | `seal/context.h` | Validates parameters, builds chain | `key_context_data()`, `first_context_data()`, `parameter_error_message()` |
| `KeyGenerator` | `seal/keygenerator.h` | Generates all keys | `secret_key()`, `create_public_key()`, `create_relin_keys()`, `create_galois_keys()` |
| `Encryptor` | `seal/encryptor.h` | Encrypts plaintexts | `encrypt()`, `encrypt_symmetric()` |
| `Evaluator` | `seal/evaluator.h` | Homomorphic operations | `add()`, `multiply()`, `relinearize()`, `rotate_rows()` |
| `Decryptor` | `seal/decryptor.h` | Decrypts ciphertexts | `decrypt()`, `invariant_noise_budget()` |
| `BatchEncoder` | `seal/batchencoder.h` | Integer encoding (BFV/BGV) | `encode()`, `decode()`, `slot_count()` |
| `CKKSEncoder` | `seal/ckksencoder.h` | Real/complex encoding (CKKS) | `encode()`, `decode()`, `slot_count()` |

**Sources:** [native/examples/1_bfv_basics.cpp L43-L187](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/1_bfv_basics.cpp#L43-L187)

 [native/examples/examples.h L1-L6](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/examples.h#L1-L6)

## First Steps

To begin using Microsoft SEAL:

1. **Choose your installation method**: NuGet for .NET, vcpkg for C++, or manual CMake build
2. **Review optional dependencies**: Decide if you need Intel HEXL (performance), compression (serialization size), or Microsoft GSL (API convenience)
3. **Build and run the examples**: Start with example 1 and progress through example 6 at minimum
4. **Study example 1 thoroughly**: It introduces all core concepts including parameter selection, key generation, encryption, evaluation, and decryption
5. **Understand the modulus switching chain**: Example 3 explains this critical concept needed for efficient computation

**Warning:** Reusing code directly from examples without understanding the underlying concepts will result in vulnerable, malfunctioning, or extremely slow code. The examples demonstrate individual features, not optimized production patterns. Study the comments and explanations carefully.

**Sources:** [README.md L216-L223](https://github.com/pfsongzw/SEAL/blob/c9c807c3/README.md#L216-L223)

## Next Steps

* For detailed platform-specific build instructions, CMake options, and dependency configuration, see [Building and Installing SEAL](/pfsongzw/SEAL/2.1-building-and-installing-seal)
* For a hands-on tutorial walking through your first SEAL program with detailed explanations, see [Quick Start Tutorial](/pfsongzw/SEAL/2.2-quick-start-tutorial)
* To understand the three schemes (BFV, BGV, CKKS) and when to use each, see [Homomorphic Encryption Schemes](/pfsongzw/SEAL/3.2-homomorphic-encryption-schemes)
* For parameter selection guidance and understanding the modulus switching chain, see [Encryption Parameters and SEALContext](/pfsongzw/SEAL/3.1-encryption-parameters-and-sealcontext)

**Sources:** [README.md L1-L237](https://github.com/pfsongzw/SEAL/blob/c9c807c3/README.md#L1-L237)