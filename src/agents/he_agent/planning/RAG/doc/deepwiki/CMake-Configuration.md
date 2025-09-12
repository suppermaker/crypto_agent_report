# CMake Configuration

> **Relevant source files**
> * [CHANGES.md](https://github.com/microsoft/SEAL/blob/7a931d55/CHANGES.md)
> * [CMakeLists.txt](https://github.com/microsoft/SEAL/blob/7a931d55/CMakeLists.txt)
> * [README.md](https://github.com/microsoft/SEAL/blob/7a931d55/README.md)
> * [cmake/ExternalBenchmark.cmake](https://github.com/microsoft/SEAL/blob/7a931d55/cmake/ExternalBenchmark.cmake)
> * [cmake/ExternalGTest.cmake](https://github.com/microsoft/SEAL/blob/7a931d55/cmake/ExternalGTest.cmake)
> * [cmake/ExternalMSGSL.cmake](https://github.com/microsoft/SEAL/blob/7a931d55/cmake/ExternalMSGSL.cmake)
> * [cmake/ExternalZLIB.cmake](https://github.com/microsoft/SEAL/blob/7a931d55/cmake/ExternalZLIB.cmake)
> * [cmake/ExternalZSTD.cmake](https://github.com/microsoft/SEAL/blob/7a931d55/cmake/ExternalZSTD.cmake)
> * [cmake/SEALConfig.cmake.in](https://github.com/microsoft/SEAL/blob/7a931d55/cmake/SEALConfig.cmake.in)
> * [cmake/SEALMacros.cmake](https://github.com/microsoft/SEAL/blob/7a931d55/cmake/SEALMacros.cmake)
> * [native/bench/CMakeLists.txt](https://github.com/microsoft/SEAL/blob/7a931d55/native/bench/CMakeLists.txt)
> * [native/examples/CMakeLists.txt](https://github.com/microsoft/SEAL/blob/7a931d55/native/examples/CMakeLists.txt)
> * [native/tests/CMakeLists.txt](https://github.com/microsoft/SEAL/blob/7a931d55/native/tests/CMakeLists.txt)

This document describes the CMake build system for Microsoft SEAL, explaining available configuration options, dependencies management, and the build process for different platforms. For information about CI/CD pipelines, see [CI/CD Pipelines](/microsoft/SEAL/6.2-cicd-pipelines).

## Overview

Microsoft SEAL uses CMake as its build system, with a minimum required version of 3.13. The build system is designed to be flexible and configurable, allowing users to customize the build according to their needs. The CMake configuration defines several components:

1. SEAL C++ library (static and/or shared)
2. SEAL C export library (optional)
3. SEAL C++ examples (optional)
4. SEAL C++ tests (optional)
5. SEAL C++ benchmarks (optional)

```mermaid
flowchart TD

A["CMakeLists.txt"]
B["Global Configuration"]
C["Dependency Management"]
D["Library Build Options"]
E["Component Configuration"]
B1["CMake Minimum Version 3.13"]
B2["Position Independent Code"]
B3["Output Directories"]
C1["SEAL_BUILD_DEPS"]
C2["External Dependencies"]
C2_1["Microsoft GSL"]
C2_2["ZLIB"]
C2_3["Zstandard"]
C2_4["Intel HEXL"]
D1["BUILD_SHARED_LIBS"]
D2["SEAL_USE_CXX17"]
D3["SEAL_THROW_ON_TRANSPARENT_CIPHERTEXT"]
D4["SEAL_USE_GAUSSIAN_NOISE"]
E1["SEAL C++ Library"]
E2["SEAL C Export Library"]
E3["SEAL C++ Examples"]
E4["SEAL C++ Tests"]
E5["SEAL C++ Benchmarks"]

    A --> B
    A --> C
    A --> D
    A --> E
    B --> B1
    B --> B2
    B --> B3
    C --> C1
    C --> C2
    C2 --> C2
    C2 --> C2
    C2 --> C2
    C2 --> C2
    D --> D1
    D --> D2
    D --> D3
    D --> D4
    E --> E1
    E --> E2
    E --> E3
    E --> E4
    E --> E5
```

Sources: [CMakeLists.txt L6-L12](https://github.com/microsoft/SEAL/blob/7a931d55/CMakeLists.txt#L6-L12)

 [CMakeLists.txt L26-L126](https://github.com/microsoft/SEAL/blob/7a931d55/CMakeLists.txt#L26-L126)

## Basic Build Process

The basic process to build Microsoft SEAL is as follows:

1. Configure the build using CMake
2. Build the library
3. (Optional) Install the library

### Configuration

```
cmake -S . -B build [options]
```

### Building

```
cmake --build build
```

### Installation

```
sudo cmake --install build
```

For a local installation:

```
cmake -S . -B build -DCMAKE_INSTALL_PREFIX=~/mylibs
cmake --build build
cmake --install build
```

Sources: [CMakeLists.txt L4-L23](https://github.com/microsoft/SEAL/blob/7a931d55/CMakeLists.txt#L4-L23)

 [README.md L261-L270](https://github.com/microsoft/SEAL/blob/7a931d55/README.md#L261-L270)

 [README.md L277-L290](https://github.com/microsoft/SEAL/blob/7a931d55/README.md#L277-L290)

## Basic CMake Options

The following table lists the basic CMake options available for configuring Microsoft SEAL:

| Option | Values | Default | Description |
| --- | --- | --- | --- |
| CMAKE_BUILD_TYPE | Release, Debug, RelWithDebInfo, MinSizeRel | Release | Build mode |
| SEAL_BUILD_EXAMPLES | ON, OFF | OFF | Build C++ examples |
| SEAL_BUILD_TESTS | ON, OFF | OFF | Build C++ tests |
| SEAL_BUILD_BENCH | ON, OFF | OFF | Build C++ benchmarks |
| SEAL_BUILD_DEPS | ON, OFF | ON | Download and build missing dependencies |
| SEAL_USE_INTEL_HEXL | ON, OFF | OFF | Use Intel HEXL for low-level kernels |
| SEAL_USE_MSGSL | ON, OFF | ON | Build with Microsoft GSL support |
| SEAL_USE_ZLIB | ON, OFF | ON | Build with ZLIB support |
| SEAL_USE_ZSTD | ON, OFF | ON | Build with Zstandard support |
| BUILD_SHARED_LIBS | ON, OFF | OFF | Build shared library instead of static library |
| SEAL_BUILD_SEAL_C | ON, OFF | OFF | Build the C wrapper library |
| SEAL_USE_CXX17 | ON, OFF | ON | Build Microsoft SEAL as C++17 |
| SEAL_USE_INTRIN | ON, OFF | ON | Use compiler intrinsics for improved performance |

These options can be passed to CMake using the `-D` flag. For example:

```
cmake -S . -B build -DSEAL_BUILD_EXAMPLES=ON -DSEAL_USE_ZSTD=OFF
```

Sources: [CMakeLists.txt L14-L23](https://github.com/microsoft/SEAL/blob/7a931d55/CMakeLists.txt#L14-L23)

 [CMakeLists.txt L237-L244](https://github.com/microsoft/SEAL/blob/7a931d55/CMakeLists.txt#L237-L244)

 [CMakeLists.txt L414-L432](https://github.com/microsoft/SEAL/blob/7a931d55/CMakeLists.txt#L414-L432)

 [README.md L415-L432](https://github.com/microsoft/SEAL/blob/7a931d55/README.md#L415-L432)

## Dependencies Management

Microsoft SEAL can either download and build dependencies automatically or use pre-installed dependencies from the system. This behavior is controlled by the `SEAL_BUILD_DEPS` option.

```mermaid
flowchart TD

A["SEAL_BUILD_DEPS"]
B["Download & Build Dependencies"]
C["Find System Dependencies"]
B1["FetchContent"]
B2["Microsoft GSL"]
B3["ZLIB"]
B4["Zstandard"]
B5["Intel HEXL"]
B6["GoogleTest"]
B7["GoogleBenchmark"]
C1["find_package"]
C2["Microsoft.GSL"]
C3["ZLIB"]
C4["zstd"]
C5["HEXL"]
C6["GTest"]
C7["benchmark"]

    A -->|ON| B
    A -->|OFF| C
    B -->|ON| B1
    B1 --> B2
    B1 --> B3
    B1 -->|ON| B4
    B1 -->|ON| B5
    B1 --> B6
    B1 --> B7
    C -->|OFF| C1
    C1 --> C2
    C1 --> C3
    C1 -->|OFF| C4
    C1 -->|OFF| C5
    C1 --> C6
    C1 --> C7
```

### Optional Dependencies

Microsoft SEAL supports several optional dependencies:

1. **Intel HEXL** - Provides efficient implementations of cryptographic primitives for homomorphic encryption
2. **Microsoft GSL** - A header-only library that implements `gsl::span` for safe array access
3. **ZLIB** - A compression library for compact serialization
4. **Zstandard** - A faster alternative to ZLIB for compression

When `SEAL_BUILD_DEPS` is set to `ON`, these dependencies are automatically downloaded and built during the configuration phase. The versions of the dependencies are fixed in the CMake files:

* Microsoft GSL: 4.0.0
* ZLIB: 1.3.1
* Zstandard: 1.5.7
* Intel HEXL: 1.2.4+
* GoogleTest: 1.12.1
* GoogleBenchmark: 1.7.1

Sources: [CMakeLists.txt L127-L153](https://github.com/microsoft/SEAL/blob/7a931d55/CMakeLists.txt#L127-L153)

 [CMakeLists.txt L161-L180](https://github.com/microsoft/SEAL/blob/7a931d55/CMakeLists.txt#L161-L180)

 [CMakeLists.txt L182-L214](https://github.com/microsoft/SEAL/blob/7a931d55/CMakeLists.txt#L182-L214)

 [CMakeLists.txt L216-L231](https://github.com/microsoft/SEAL/blob/7a931d55/CMakeLists.txt#L216-L231)

 [cmake/ExternalMSGSL.cmake](https://github.com/microsoft/SEAL/blob/7a931d55/cmake/ExternalMSGSL.cmake)

 [cmake/ExternalZLIB.cmake](https://github.com/microsoft/SEAL/blob/7a931d55/cmake/ExternalZLIB.cmake)

 [cmake/ExternalZSTD.cmake](https://github.com/microsoft/SEAL/blob/7a931d55/cmake/ExternalZSTD.cmake)

 [cmake/ExternalGTest.cmake](https://github.com/microsoft/SEAL/blob/7a931d55/cmake/ExternalGTest.cmake)

 [cmake/ExternalBenchmark.cmake](https://github.com/microsoft/SEAL/blob/7a931d55/cmake/ExternalBenchmark.cmake)

## Components and Their Dependencies

Microsoft SEAL consists of several components that can be built independently. The main component is the SEAL C++ library, which can be built as either a static or shared library. Other components include examples, tests, benchmarks, and the C export library.

```mermaid
flowchart TD

A["Microsoft SEAL"]
B["SEAL C++ Library"]
C["SEAL C Export Library"]
D["SEAL C++ Examples"]
E["SEAL C++ Tests"]
F["SEAL C++ Benchmarks"]
G["seal/seal_shared"]
H["sealc"]
I["sealexamples"]
J["sealtest"]
K["sealbench"]
L["Depends on GoogleTest"]
M["Depends on GoogleBenchmark"]

    A -->|SEAL_BUILD_SEAL_C=ON| B
    A -->|SEAL_BUILD_SEAL_C=ON| C
    A -->|SEAL_BUILD_EXAMPLES=ON| D
    A -->|SEAL_BUILD_TESTS=ON| E
    A -->|SEAL_BUILD_TESTS=ON| F
    B --> G
    C -->|SEAL_BUILD_SEAL_C=ON| H
    D -->|SEAL_BUILD_EXAMPLES=ON| I
    E -->|SEAL_BUILD_TESTS=ON| J
    F -->|SEAL_BUILD_BENCH=ON| K
    E -->|SEAL_BUILD_TESTS=ON| L
    F -->|SEAL_BUILD_BENCH=ON| M
```

### SEAL C++ Library

The main library can be built as either a static library (`seal`) or a shared library (`seal_shared`), controlled by the `BUILD_SHARED_LIBS` option. On Windows, only static libraries are supported.

### SEAL C Export Library

The C export library (`sealc`) provides a C interface to the SEAL C++ library, which is used by the .NET wrapper. This component is built when `SEAL_BUILD_SEAL_C` is set to `ON`.

### Examples, Tests, and Benchmarks

These components are built when their respective options are enabled:

* `SEAL_BUILD_EXAMPLES` - Builds the examples in [native/examples](https://github.com/microsoft/SEAL/blob/7a931d55/native/examples)
* `SEAL_BUILD_TESTS` - Builds the tests using GoogleTest
* `SEAL_BUILD_BENCH` - Builds the benchmarks using GoogleBenchmark

Sources: [CMakeLists.txt L234-L489](https://github.com/microsoft/SEAL/blob/7a931d55/CMakeLists.txt#L234-L489)

 [CMakeLists.txt L499-L567](https://github.com/microsoft/SEAL/blob/7a931d55/CMakeLists.txt#L499-L567)

 [CMakeLists.txt L671-L709](https://github.com/microsoft/SEAL/blob/7a931d55/CMakeLists.txt#L671-L709)

 [native/examples/CMakeLists.txt](https://github.com/microsoft/SEAL/blob/7a931d55/native/examples/CMakeLists.txt)

 [native/tests/CMakeLists.txt](https://github.com/microsoft/SEAL/blob/7a931d55/native/tests/CMakeLists.txt)

 [native/bench/CMakeLists.txt](https://github.com/microsoft/SEAL/blob/7a931d55/native/bench/CMakeLists.txt)

## Advanced CMake Options

Besides the basic options, Microsoft SEAL provides advanced options for fine-tuning the library's behavior and performance:

| Option | Values | Default | Description |
| --- | --- | --- | --- |
| SEAL_THROW_ON_TRANSPARENT_CIPHERTEXT | ON, OFF | ON | Throw exception when evaluator outputs a transparent ciphertext |
| SEAL_USE_GAUSSIAN_NOISE | ON, OFF | OFF | Use Gaussian distribution for noise sampling instead of centered binomial |
| SEAL_DEFAULT_PRNG | Blake2xb, Shake256 | Blake2xb | Choose the default PRNG |
| SEAL_AVOID_BRANCHING | ON, OFF | OFF | Use always branching-free conditional move |
| SEAL_SECURE_COMPILE_OPTIONS | ON, OFF | OFF | Enable Control Flow Guard and Spectre mitigations (MSVC only) |

Additionally, there are options for controlling specific intrinsics and memory management functions, which are typically auto-detected based on platform capabilities:

* `SEAL_USE__UMUL128` (MSVC)
* `SEAL_USE__BITSCANREVERSE64` (MSVC)
* `SEAL_USE___INT128` (non-MSVC)
* `SEAL_USE___BUILTIN_CLZLL` (non-MSVC)
* `SEAL_USE__ADDCARRY_U64`
* `SEAL_USE__SUBBORROW_U64`
* `SEAL_USE_MEMSET_S`
* `SEAL_USE_EXPLICIT_BZERO`
* `SEAL_USE_EXPLICIT_MEMSET`
* `SEAL_USE_ALIGNED_ALLOC`

Sources: [CMakeLists.txt L246-L273](https://github.com/microsoft/SEAL/blob/7a931d55/CMakeLists.txt#L246-L273)

 [CMakeLists.txt L275-L332](https://github.com/microsoft/SEAL/blob/7a931d55/CMakeLists.txt#L275-L332)

 [CMakeLists.txt L334-L359](https://github.com/microsoft/SEAL/blob/7a931d55/CMakeLists.txt#L334-L359)

 [CMakeLists.txt L361-L371](https://github.com/microsoft/SEAL/blob/7a931d55/CMakeLists.txt#L361-L371)

 [README.md L443-L446](https://github.com/microsoft/SEAL/blob/7a931d55/README.md#L443-L446)

## Cross-Platform Support

Microsoft SEAL supports building on various platforms:

### Windows

On Windows, Microsoft SEAL can be built using the "Visual Studio 17 2022" generator or the Ninja generator. Shared libraries are not supported on Windows.

```
# Using Ninja (from x64 Native Tools Command Prompt)
cmake -S . -B build -G Ninja

# Using Visual Studio generator
cmake -S . -B build -G "Visual Studio 17 2022" -A x64
```

### Unix-like Systems (Linux, macOS)

On Unix-like systems, the standard CMake workflow is used:

```
cmake -S . -B build
cmake --build build
sudo cmake --install build
```

### Android and iOS

Microsoft SEAL can be built for Android using the Android Studio project in the `android/` directory. For iOS, specific build scripts are provided.

### WebAssembly

Microsoft SEAL can be compiled for WebAssembly using the emscripten toolchain, with appropriate flags for controlling the output.

Sources: [CMakeLists.txt L76-L82](https://github.com/microsoft/SEAL/blob/7a931d55/CMakeLists.txt#L76-L82)

 [README.md L293-L324](https://github.com/microsoft/SEAL/blob/7a931d55/README.md#L293-L324)

 [README.md L326-L353](https://github.com/microsoft/SEAL/blob/7a931d55/README.md#L326-L353)

 [README.md L355-L413](https://github.com/microsoft/SEAL/blob/7a931d55/README.md#L355-L413)

## Build System Files

The Microsoft SEAL build system consists of several CMake files:

### Main CMakeLists.txt

The main `CMakeLists.txt` file is the entry point for the build system. It configures the global settings, defines build options, manages dependencies, and sets up the library targets.

### CMake Modules

Microsoft SEAL includes several CMake modules in the `cmake/` directory:

* **SEALMacros.cmake** - Contains macros used throughout the build system
* **ExternalMSGSL.cmake** - Configures Microsoft GSL dependency
* **ExternalZLIB.cmake** - Configures ZLIB dependency
* **ExternalZSTD.cmake** - Configures Zstandard dependency
* **ExternalIntelHEXL.cmake** - Configures Intel HEXL dependency
* **ExternalGTest.cmake** - Configures GoogleTest dependency
* **ExternalBenchmark.cmake** - Configures GoogleBenchmark dependency
* **SEALConfig.cmake.in** - Template for the generated SEALConfig.cmake file

### Component CMakeLists.txt Files

Each component (examples, tests, benchmarks) has its own `CMakeLists.txt` file that defines its build configuration.

Sources: [CMakeLists.txt](https://github.com/microsoft/SEAL/blob/7a931d55/CMakeLists.txt)

 [cmake/SEALMacros.cmake](https://github.com/microsoft/SEAL/blob/7a931d55/cmake/SEALMacros.cmake)

 [cmake/SEALConfig.cmake.in](https://github.com/microsoft/SEAL/blob/7a931d55/cmake/SEALConfig.cmake.in)

 [native/examples/CMakeLists.txt](https://github.com/microsoft/SEAL/blob/7a931d55/native/examples/CMakeLists.txt)

 [native/tests/CMakeLists.txt](https://github.com/microsoft/SEAL/blob/7a931d55/native/tests/CMakeLists.txt)

 [native/bench/CMakeLists.txt](https://github.com/microsoft/SEAL/blob/7a931d55/native/bench/CMakeLists.txt)

## CMake Macros

The `SEALMacros.cmake` file defines several macros used throughout the build system:

| Macro | Description |
| --- | --- |
| `seal_set_language` | Sets the C++ language version (C++17 or C++14) |
| `seal_fetch_thirdparty_content` | Downloads and builds a third-party dependency |
| `seal_set_version` | Sets the VERSION property for a target |
| `seal_set_version_filename` | Sets the library filename to reflect version |
| `seal_set_soversion` | Sets the SOVERSION property for a shared library |
| `seal_set_include_directories` | Sets include directories for build and install interfaces |
| `seal_link_threads` | Links a thread library |
| `seal_install_target` | Installs a target and includes it in the specified export |
| `seal_combine_archives` | Manually combines static libraries |
| `seal_set_secure_compile_options` | Adds secure compile options (MSVC only) |

Sources: [cmake/SEALMacros.cmake L1-L113](https://github.com/microsoft/SEAL/blob/7a931d55/cmake/SEALMacros.cmake#L1-L113)

## Linking with Microsoft SEAL

After building and installing Microsoft SEAL, you can link it with other CMake projects using `find_package()`:

```
find_package(SEAL 4.1.2 REQUIRED)

# Link with static library
target_link_libraries(your_target PRIVATE SEAL::seal)

# OR link with shared library
target_link_libraries(your_target PRIVATE SEAL::seal_shared)
```

The installation creates a `SEALConfig.cmake` file that defines the following variables:

* `SEAL_FOUND` - If Microsoft SEAL was found
* `SEAL_STATIC_FOUND` - If static Microsoft SEAL library was found
* `SEAL_SHARED_FOUND` - If shared Microsoft SEAL library was found
* `SEAL_VERSION` - Full version number
* `SEAL_VERSION_MAJOR` - Major version number
* `SEAL_VERSION_MINOR` - Minor version number
* `SEAL_VERSION_PATCH` - Patch version number
* Various other configuration flags reflecting the build options

Sources: [cmake/SEALConfig.cmake.in

1-158](https://github.com/microsoft/SEAL/blob/7a931d55/cmake/SEALConfig.cmake.in#L1-L158)

 [CMakeLists.txt L573-L603](https://github.com/microsoft/SEAL/blob/7a931d55/CMakeLists.txt#L573-L603)

## Package Configuration

Microsoft SEAL provides support for package managers, including pkg-config for Unix-like systems:

```
# Using pkg-config
pkg-config --cflags --libs seal
```

The build system generates the following pkg-config files:

* `seal.pc` - For static library
* `seal_shared.pc` - For shared library
* `seal_msgsl.pc` - For Microsoft GSL (if used)

Sources: [CMakeLists.txt L614-L669](https://github.com/microsoft/SEAL/blob/7a931d55/CMakeLists.txt#L614-L669)

## Installation Layout

When Microsoft SEAL is installed, the following files and directories are created:

* `<prefix>/include/SEAL-<version>` - Header files
* `<prefix>/lib` - Library files (static and/or shared)
* `<prefix>/lib/cmake/SEAL-<version>` - CMake configuration files
* `<prefix>/lib/pkgconfig` - pkg-config files (Unix-like systems only)

The installation includes a CMake export file that defines the targets `SEAL::seal`, `SEAL::seal_shared`, and `SEAL::sealc` (if built).

Sources: [CMakeLists.txt L573-L603](https://github.com/microsoft/SEAL/blob/7a931d55/CMakeLists.txt#L573-L603)

 [CMakeLists.txt L614-L669](https://github.com/microsoft/SEAL/blob/7a931d55/CMakeLists.txt#L614-L669)