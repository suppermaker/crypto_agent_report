# Build System and Platform Support

> **Relevant source files**
> * [CHANGES.md](https://github.com/microsoft/SEAL/blob/7a931d55/CHANGES.md)
> * [CMakeLists.txt](https://github.com/microsoft/SEAL/blob/7a931d55/CMakeLists.txt)
> * [README.md](https://github.com/microsoft/SEAL/blob/7a931d55/README.md)
> * [native/bench/CMakeLists.txt](https://github.com/microsoft/SEAL/blob/7a931d55/native/bench/CMakeLists.txt)
> * [native/examples/CMakeLists.txt](https://github.com/microsoft/SEAL/blob/7a931d55/native/examples/CMakeLists.txt)
> * [native/tests/CMakeLists.txt](https://github.com/microsoft/SEAL/blob/7a931d55/native/tests/CMakeLists.txt)
> * [pipelines/android.yml](https://github.com/microsoft/SEAL/blob/7a931d55/pipelines/android.yml)
> * [pipelines/jobs.yml](https://github.com/microsoft/SEAL/blob/7a931d55/pipelines/jobs.yml)
> * [pipelines/nuget.yml](https://github.com/microsoft/SEAL/blob/7a931d55/pipelines/nuget.yml)
> * [pipelines/pipeline-CI-Release-All.yml](https://github.com/microsoft/SEAL/blob/7a931d55/pipelines/pipeline-CI-Release-All.yml)
> * [pipelines/pipeline-PR-Debug-All.yml](https://github.com/microsoft/SEAL/blob/7a931d55/pipelines/pipeline-PR-Debug-All.yml)
> * [pipelines/windows.yml](https://github.com/microsoft/SEAL/blob/7a931d55/pipelines/windows.yml)

This document provides an overview of the build system used in Microsoft SEAL and details about the cross-platform support mechanisms implemented in the library. The build system is designed to allow Microsoft SEAL to be compiled and run on multiple platforms while maintaining consistent behavior and performance.

For details on building specific components like tests or examples, see [Examples, Tests, and Benchmarks](/microsoft/SEAL/9-testing-and-performance).

## Build System Overview

Microsoft SEAL uses CMake as its primary build system, which enables cross-platform build configuration and generation. The build system is designed to produce various components including the core C++ library, optional C export library, examples, tests, and benchmarks.

```mermaid
flowchart TD

A["CMakeLists.txt"]
B["CMake Build System"]
C1["SEAL C++ Library"]
C2["SEAL C Export Library (Optional)"]
C3["SEAL C++ Examples (Optional)"]
C4["SEAL C++ Tests (Optional)"]
C5["SEAL C++ Benchmarks (Optional)"]
D1["Static Library (seal-x.y.a)"]
D2["Shared Library (libseal.so/seal.dll)"]
D3["C Export Library (sealc)"]
E[".NET Components"]
F[".NET NuGet Package"]

    B --> E
subgraph Language_Bindings ["Language Bindings"]
    E
    F
    E --> F
end

subgraph Build_System_Components ["Build System Components"]
    A
    B
    C1
    C2
    C3
    C4
    C5
    D1
    D2
    D3
    A --> B
    B --> C1
    B --> C2
    B --> C3
    B --> C4
    B --> C5
    C1 --> D1
    C1 --> D2
    C2 --> D3
end
```

Sources: [CMakeLists.txt L7-L12](https://github.com/microsoft/SEAL/blob/7a931d55/CMakeLists.txt#L7-L12)

 [CMakeLists.txt L232-L267](https://github.com/microsoft/SEAL/blob/7a931d55/CMakeLists.txt#L232-L267)

 [CMakeLists.txt L499-L507](https://github.com/microsoft/SEAL/blob/7a931d55/CMakeLists.txt#L499-L507)

## Supported Platforms

Microsoft SEAL can be built and used on the following platforms:

```mermaid
flowchart TD

A["Microsoft SEAL"]
B1["Windows"]
B2["Linux"]
B3["macOS"]
B4["Android"]
B5["iOS"]
B6["WebAssembly"]
C1["Visual Studio"]
C2["Ninja"]
C3["GCC/Clang Toolchains"]
C4["Apple Clang"]
C5["Android NDK"]
C6["Apple Clang (iOS)"]
C7["Emscripten"]
subgraph Platform_Support ["Platform Support"]
    A
    B1
    B2
    B3
    B4
    B5
    B6
    C1
    C2
    C3
    C4
    C5
    C6
    C7
    A --> B1
    A --> B2
    A --> B3
    A --> B4
    A --> B5
    A --> B6
    B1 --> C1
    B1 --> C2
    B2 --> C3
    B3 --> C4
    B4 --> C5
    B5 --> C6
    B6 --> C7
end
```

Sources: [README.md L244-L251](https://github.com/microsoft/SEAL/blob/7a931d55/README.md#L244-L251)

 [README.md L297-L319](https://github.com/microsoft/SEAL/blob/7a931d55/README.md#L297-L319)

 [README.md L354-L370](https://github.com/microsoft/SEAL/blob/7a931d55/README.md#L354-L370)

## CMake Configuration

The main CMake configuration is defined in the top-level `CMakeLists.txt` file. CMake is responsible for:

1. Detecting platform and compiler capabilities
2. Configuring build options based on user input
3. Managing dependencies
4. Generating platform-specific build files

### Basic Build Configuration

When building Microsoft SEAL, you can specify several options to customize the build. The most common options include:

| Option | Description | Default |
| --- | --- | --- |
| `CMAKE_BUILD_TYPE` | Build mode (Release, Debug, etc.) | Release |
| `SEAL_BUILD_DEPS` | Auto-download and build dependencies | ON |
| `BUILD_SHARED_LIBS` | Build shared library (not supported on Windows) | OFF |
| `SEAL_BUILD_EXAMPLES` | Build example applications | OFF |
| `SEAL_BUILD_TESTS` | Build test suite | OFF |
| `SEAL_BUILD_BENCH` | Build benchmarks | OFF |
| `SEAL_BUILD_SEAL_C` | Build C wrapper library | OFF |

Sources: [CMakeLists.txt L14-L24](https://github.com/microsoft/SEAL/blob/7a931d55/CMakeLists.txt#L14-L24)

 [CMakeLists.txt L128-L144](https://github.com/microsoft/SEAL/blob/7a931d55/CMakeLists.txt#L128-L144)

 [CMakeLists.txt L237-L244](https://github.com/microsoft/SEAL/blob/7a931d55/CMakeLists.txt#L237-L244)

 [CMakeLists.txt L671-L709](https://github.com/microsoft/SEAL/blob/7a931d55/CMakeLists.txt#L671-L709)

### Optional Dependencies

Microsoft SEAL can be built with or without the following optional dependencies:

| Dependency | Option | Purpose |
| --- | --- | --- |
| Microsoft GSL | `SEAL_USE_MSGSL` | API extensions with span support |
| ZLIB | `SEAL_USE_ZLIB` | Compressed serialization |
| Zstandard | `SEAL_USE_ZSTD` | Faster compressed serialization |
| Intel HEXL | `SEAL_USE_INTEL_HEXL` | Acceleration of low-level kernels |

When `SEAL_BUILD_DEPS` is enabled, the build system will automatically download and build the required dependencies.

Sources: [CMakeLists.txt L128-L231](https://github.com/microsoft/SEAL/blob/7a931d55/CMakeLists.txt#L128-L231)

 [README.md L132-L140](https://github.com/microsoft/SEAL/blob/7a931d55/README.md#L132-L140)

## Platform-Specific Build Processes

### Windows Build Process

On Windows, Microsoft SEAL can be built using Visual Studio or Ninja generators:

```mermaid
flowchart TD

A["CMake Configuration"]
B["Generator Selection"]
C1["Visual Studio Generator"]
C2["Ninja Generator"]
D1["Visual Studio Solution"]
E1["MSBuild"]
D2["Ninja Build Files"]
E2["Ninja Build Tool"]
F["SEAL Libraries and Binaries"]

    A --> B
    B --> C1
    B --> C2
    C1 --> D1
    D1 --> E1
    C2 --> D2
    D2 --> E2
    E1 --> F
    E2 --> F
```

Sources: [README.md L293-L324](https://github.com/microsoft/SEAL/blob/7a931d55/README.md#L293-L324)

 [pipelines/windows.yml L26-L39](https://github.com/microsoft/SEAL/blob/7a931d55/pipelines/windows.yml#L26-L39)

### Unix-like Systems (Linux/macOS)

On Linux and macOS, the build process uses standard Unix build tools:

```mermaid
flowchart TD

A["CMake Configuration"]
B["Makefile Generator"]
C["Unix Makefiles"]
D["make"]
E["SEAL Libraries and Binaries"]

    A --> B
    B --> C
    C --> D
    D --> E
```

Sources: [README.md L274-L291](https://github.com/microsoft/SEAL/blob/7a931d55/README.md#L274-L291)

### Android and iOS

Building for mobile platforms requires additional steps:

* **Android**: Uses the Android Studio project in the `android/` directory
* **iOS**: Uses Xcode with CMake to build and package libraries for different architectures

Sources: [README.md L326-L352](https://github.com/microsoft/SEAL/blob/7a931d55/README.md#L326-L352)

 [pipelines/android.yml L43-L52](https://github.com/microsoft/SEAL/blob/7a931d55/pipelines/android.yml#L43-L52)

### WebAssembly

Microsoft SEAL can be compiled for WebAssembly using the Emscripten toolchain:

```mermaid
flowchart TD

A["Emscripten Toolchain"]
B["emcmake"]
C["CMake Configuration"]
D["emmake"]
E["SEAL Static Library"]
F["emcc"]
G["WebAssembly Module (WASM)"]

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
```

Sources: [README.md L354-L413](https://github.com/microsoft/SEAL/blob/7a931d55/README.md#L354-L413)

## CI/CD Pipeline Structure

Microsoft SEAL uses CI/CD pipelines to ensure consistent builds across platforms:

```mermaid
flowchart TD

A["GitHub Repository"]
B1["Windows Pipeline"]
B2["Linux Pipeline"]
B3["macOS Pipeline"]
B4["Android Pipeline"]
B5["iOS Pipeline"]
C1["Build"]
C2["Test"]
C3["Sign (Windows)"]
D1["Build"]
D2["Test"]
E1["Build"]
E2["Test"]
F["Build Android Libraries"]
G["Build iOS Libraries"]
H["NuGet Package Generation"]
subgraph CICD_Pipeline_Flow ["CI/CD Pipeline Flow"]
    A
    B1
    B2
    B3
    B4
    B5
    C1
    C2
    C3
    D1
    D2
    E1
    E2
    F
    G
    H
    A --> B1
    A --> B2
    A --> B3
    A --> B4
    A --> B5
    B1 --> C1
    B1 --> C2
    B1 --> C3
    B2 --> D1
    B2 --> D2
    B3 --> E1
    B3 --> E2
    B4 --> F
    B5 --> G
    C3 --> H
    D1 --> H
    E1 --> H
    F --> H
    G --> H
end
```

Sources: [pipelines/jobs.yml L1-L89](https://github.com/microsoft/SEAL/blob/7a931d55/pipelines/jobs.yml#L1-L89)

 [pipelines/windows.yml L1-L329](https://github.com/microsoft/SEAL/blob/7a931d55/pipelines/windows.yml#L1-L329)

 [pipelines/android.yml L1-L76](https://github.com/microsoft/SEAL/blob/7a931d55/pipelines/android.yml#L1-L76)

 [pipelines/nuget.yml L1-L129](https://github.com/microsoft/SEAL/blob/7a931d55/pipelines/nuget.yml#L1-L129)

## Building Different Components

The build system supports building several components independently or together:

### Core Library

The core library is always built and can be configured as static or shared:

```
// Static library build
add_library(seal STATIC ${SEAL_SOURCE_FILES})

// Shared library build (not supported on Windows)
add_library(seal_shared SHARED ${SEAL_SOURCE_FILES})
```

Sources: [CMakeLists.txt L384-L396](https://github.com/microsoft/SEAL/blob/7a931d55/CMakeLists.txt#L384-L396)

 [CMakeLists.txt L445-L473](https://github.com/microsoft/SEAL/blob/7a931d55/CMakeLists.txt#L445-L473)

### C Export Library

The C export library provides a C interface that's used by language bindings like the .NET wrapper:

```
if(SEAL_BUILD_SEAL_C)
    // Static or shared based on SEAL_BUILD_STATIC_SEAL_C
    add_library(sealc ...)
endif()
```

Sources: [CMakeLists.txt L503-L562](https://github.com/microsoft/SEAL/blob/7a931d55/CMakeLists.txt#L503-L562)

### Examples, Tests, and Benchmarks

The examples, tests, and benchmarks are optional components that can be built separately:

```
if(SEAL_BUILD_EXAMPLES)
    add_subdirectory(native/examples)
endif()

if(SEAL_BUILD_TESTS)
    add_subdirectory(native/tests)
endif()

if(SEAL_BUILD_BENCH)
    add_subdirectory(native/bench)
endif()
```

Sources: [CMakeLists.txt L681-L709](https://github.com/microsoft/SEAL/blob/7a931d55/CMakeLists.txt#L681-L709)

 [native/examples/CMakeLists.txt L1-L44](https://github.com/microsoft/SEAL/blob/7a931d55/native/examples/CMakeLists.txt#L1-L44)

 [native/tests/CMakeLists.txt L1-L77](https://github.com/microsoft/SEAL/blob/7a931d55/native/tests/CMakeLists.txt#L1-L77)

 [native/bench/CMakeLists.txt L1-L74](https://github.com/microsoft/SEAL/blob/7a931d55/native/bench/CMakeLists.txt#L1-L74)

## Dependency Management

Microsoft SEAL handles dependencies in two ways:

1. **Automatic dependency management**: When `SEAL_BUILD_DEPS` is enabled, CMake automatically downloads and builds missing dependencies using the `FetchContent` module.
2. **System dependencies**: When `SEAL_BUILD_DEPS` is disabled, CMake searches for installed dependencies on the system.

```mermaid
flowchart TD

A["SEAL_BUILD_DEPS"]
B["Automatic Dependency Management"]
C["System Dependency Search"]
D1["Download Microsoft GSL"]
D2["Download ZLIB"]
D3["Download Zstandard"]
D4["Download Intel HEXL"]
D5["Download GoogleTest"]
D6["Download GoogleBenchmark"]
E1["Find Microsoft.GSL"]
E2["Find ZLIB"]
E3["Find zstd"]
E4["Find HEXL"]
E5["Find GTest"]
E6["Find benchmark"]

    A -->|ON| B
    A -->|OFF| C
    B --> D1
    B --> D2
    B -->|ON| D3
    B -->|ON| D4
    B --> D5
    B --> D6
    C --> E1
    C --> E2
    C -->|OFF| E3
    C -->|OFF| E4
    C --> E5
    C --> E6
```

Sources: [CMakeLists.txt L128-L231](https://github.com/microsoft/SEAL/blob/7a931d55/CMakeLists.txt#L128-L231)

 [CMakeLists.txt L383-L436](https://github.com/microsoft/SEAL/blob/7a931d55/CMakeLists.txt#L383-L436)

 [native/tests/CMakeLists.txt L38-L50](https://github.com/microsoft/SEAL/blob/7a931d55/native/tests/CMakeLists.txt#L38-L50)

 [native/bench/CMakeLists.txt L38-L49](https://github.com/microsoft/SEAL/blob/7a931d55/native/bench/CMakeLists.txt#L38-L49)

## Cross-Platform Support Mechanisms

Microsoft SEAL employs several mechanisms to ensure cross-platform compatibility:

1. **Conditional compilation**: Platform-specific code paths are conditionally compiled based on compiler and platform detection
2. **Feature detection**: CMake checks for available intrinsics and compiler features
3. **Unified build system**: The CMake-based build system abstracts platform differences

The build system detects platform capabilities and configures the library accordingly:

```
// Check for intrinsics availability
include(CheckCXXIntrinsicsHeader)
if(NOT SEAL_INTRIN_HEADER_FOUND)
    set(SEAL_USE_INTRIN OFF CACHE BOOL ${SEAL_USE_INTRIN_OPTION_STR} FORCE)
endif()
```

Sources: [CMakeLists.txt L275-L289](https://github.com/microsoft/SEAL/blob/7a931d55/CMakeLists.txt#L275-L289)

 [CMakeLists.txt L290-L332](https://github.com/microsoft/SEAL/blob/7a931d55/CMakeLists.txt#L290-L332)

## Build Outputs and Installation

The build process generates several outputs:

1. Static and/or shared libraries
2. Header files
3. CMake configuration files for downstream projects
4. Pkg-config files (on Unix-like systems)
5. Optional binaries (examples, tests, benchmarks)

These outputs can be installed system-wide or to a custom location:

```
# Install globally (requires admin privileges)
cmake --install build

# Install to custom location
cmake --install build --prefix /path/to/install
```

Sources: [CMakeLists.txt L573-L604](https://github.com/microsoft/SEAL/blob/7a931d55/CMakeLists.txt#L573-L604)

 [README.md L276-L291](https://github.com/microsoft/SEAL/blob/7a931d55/README.md#L276-L291)

## Conclusion

Microsoft SEAL's build system provides a flexible, cross-platform approach to building the library and its components. The CMake-based system supports a wide range of platforms and compilers, with numerous configuration options to customize the build according to specific requirements.

The support for automatic dependency management simplifies the build process, while the CI/CD pipelines ensure consistent builds across all supported platforms.

Sources: [CMakeLists.txt L1-L13](https://github.com/microsoft/SEAL/blob/7a931d55/CMakeLists.txt#L1-L13)

 [README.md L238-L243](https://github.com/microsoft/SEAL/blob/7a931d55/README.md#L238-L243)