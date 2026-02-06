# Building and Installing SEAL

> **Relevant source files**
> * [.gitignore](https://github.com/pfsongzw/SEAL/blob/c9c807c3/.gitignore)
> * [CHANGES.md](https://github.com/pfsongzw/SEAL/blob/c9c807c3/CHANGES.md)
> * [CMakeLists.txt](https://github.com/pfsongzw/SEAL/blob/c9c807c3/CMakeLists.txt)
> * [README.md](https://github.com/pfsongzw/SEAL/blob/c9c807c3/README.md)
> * [native/bench/CMakeLists.txt](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/bench/CMakeLists.txt)
> * [native/examples/CMakeLists.txt](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/CMakeLists.txt)
> * [native/src/seal/util/CMakeLists.txt](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/CMakeLists.txt)
> * [native/src/seal/util/clang.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/clang.h)
> * [native/src/seal/util/defines.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/defines.h)
> * [native/src/seal/util/fips202.c](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/fips202.c)
> * [native/src/seal/util/gcc.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/gcc.h)
> * [native/src/seal/util/msvc.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/msvc.h)
> * [native/src/seal/util/uintarith.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/uintarith.cpp)

This page covers the build system, dependencies, configuration options, and installation procedures for Microsoft SEAL. It explains how to build the library from source using CMake on various platforms (Windows, Linux, macOS, Android, iOS, WebAssembly) and how to integrate SEAL into downstream projects.

For instructions on running your first SEAL program after installation, see [Quick Start Tutorial](/pfsongzw/SEAL/2.2-quick-start-tutorial). For details on optional dependencies and their purposes, see the dependency subsections below.

---

## Overview of the Build System

Microsoft SEAL uses **CMake** (minimum version 3.13) as its build system. The build produces static libraries by default, with optional shared library support on Unix-like systems. The build system handles:

* **Compiler detection and configuration** (MSVC, GCC, Clang)
* **Optional dependency management** via `FetchContent` or system search
* **Platform-specific optimizations** (intrinsics, aligned memory allocation)
* **Multiple build targets**: library, examples, tests, benchmarks, C API

### Build System Architecture

```mermaid
flowchart TD

subgraph Dependencies_Optional ["Dependencies [Optional]"]
end

subgraph Optional_Components ["Optional Components"]
end

subgraph Library_Build ["Library Build"]
end

subgraph Configuration_Phase ["Configuration Phase"]
end

ROOT["CMakeLists.txt[Root Build Script]"]
DETECT["Compiler & Platform Detectiondefines.h, msvc.h, gcc.h, clang.h"]
OPTS["CMake Options ProcessingSEAL_USE_*, SEAL_BUILD_*"]
DEPS["Dependency ResolutionSEAL_BUILD_DEPS=ON/OFF"]
CONFIG["Generate config.hfrom config.h.in"]
SEAL_SRC["native/src/seal/Source Files"]
SEAL_UTIL["native/src/seal/util/Utility Sources"]
SEAL_LIB["seal[Static Library Target]"]
SEAL_SHARED["seal_shared[Shared Library Target]"]
SEAL_C["sealc[C Export Library]"]
EXAMPLES["native/examples/CMakeLists.txtSEAL_BUILD_EXAMPLES"]
TESTS["native/tests/CMakeLists.txtSEAL_BUILD_TESTS"]
BENCH["native/bench/CMakeLists.txtSEAL_BUILD_BENCH"]
GSL["Microsoft GSLgsl::span support"]
ZLIB["ZLIBCompression"]
ZSTD["ZstandardFast compression"]
HEXL["Intel HEXLLow-level acceleration"]

    ROOT --> DETECT
    ROOT --> OPTS
    ROOT --> DEPS
    ROOT --> CONFIG
    OPTS --> EXAMPLES
    OPTS --> TESTS
    OPTS --> BENCH
    DEPS --> GSL
    DEPS --> ZLIB
    DEPS --> ZSTD
    DEPS --> HEXL
```

**Sources:** [CMakeLists.txt L1-L775](https://github.com/pfsongzw/SEAL/blob/c9c807c3/CMakeLists.txt#L1-L775)

 [native/src/seal/util/CMakeLists.txt L1-L71](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/CMakeLists.txt#L1-L71)

 [native/examples/CMakeLists.txt L1-L44](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/CMakeLists.txt#L1-L44)

---

## System Requirements

### Supported Platforms

| Platform | Compiler/Toolchain | Notes |
| --- | --- | --- |
| **Windows** | Visual Studio 2022 with C++ CMake Tools | 64-bit only; shared libraries not supported |
| **Linux** | GCC ≥ 6.0 or Clang ≥ 5.0 | Clang recommended for better performance |
| **macOS** | Xcode ≥ 9.3 | ARM64 and x86_64 supported |
| **FreeBSD** | CMake ≥ 3.13 |  |
| **Android** | Android Studio | ARM64-v8a and x86_64 ABIs |
| **iOS** | Xcode | arm64 and x86_64 architectures |
| **WebAssembly** | Emscripten | Requires emscripten toolchain |

### CMake Version

* **Minimum:** 3.13
* **Features used:** `FetchContent`, `target_link_libraries`, modern target properties

### Compiler Configuration and Feature Detection

SEAL detects the compiler at build time and configures features accordingly:

```mermaid
flowchart TD

subgraph Platform_Macros ["Platform Macros"]
end

subgraph Feature_Probes ["Feature Probes"]
end

subgraph CompilerSpecific_Configuration ["Compiler-Specific Configuration"]
end

subgraph Compiler_Detection ["Compiler Detection"]
end

CMAKE["CMake Compiler Detection"]
MSVC_CHECK["_MSC_VER defined?"]
CLANG_CHECK["clang defined?"]
GCC_CHECK["GNUC defined?"]
MSVC_H["msvc.hVisual Studio ≥ 2017 v15.3"]
GCC_H["gcc.hGCC ≥ 6"]
CLANG_H["clang.hClang ≥ 5"]
INTRIN["Intrinsics DetectionSEAL_USE_INTRIN"]
CXX17["C++17 FeaturesSEAL_USE_CXX17"]
ALIGN["Aligned AllocationSEAL_USE_ALIGNED_ALLOC"]
MEMSET["Secure MemsetSEAL_USE_MEMSET_S"]
DEFINES["defines.hSEAL_SYSTEM_*SEAL_COMPILER_*"]

    INTRIN --> DEFINES
    CXX17 --> DEFINES
    ALIGN --> DEFINES
    MEMSET --> DEFINES
```

**MSVC-specific intrinsics** ([native/src/seal/util/msvc.h L1-L98](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/msvc.h#L1-L98)

):

* `_umul128`: 64×64→128-bit multiplication ([msvc.h L66-L71](https://github.com/pfsongzw/SEAL/blob/c9c807c3/msvc.h#L66-L71)

)
* `_BitScanReverse64`: Most significant bit index ([msvc.h L73-L76](https://github.com/pfsongzw/SEAL/blob/c9c807c3/msvc.h#L73-L76)

)
* `_addcarry_u64`, `_subborrow_u64`: Multi-precision arithmetic ([msvc.h L78-L86](https://github.com/pfsongzw/SEAL/blob/c9c807c3/msvc.h#L78-L86)

)

**GCC/Clang intrinsics** ([native/src/seal/util/gcc.h L1-L97](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/gcc.h#L1-L97)

 [native/src/seal/util/clang.h L1-L83](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/clang.h#L1-L83)

):

* `__int128`: 128-bit integer type ([gcc.h L46-L76](https://github.com/pfsongzw/SEAL/blob/c9c807c3/gcc.h#L46-L76)

 [clang.h L40-L70](https://github.com/pfsongzw/SEAL/blob/c9c807c3/clang.h#L40-L70)

)
* `__builtin_clzll`: Count leading zeros ([gcc.h L39-L44](https://github.com/pfsongzw/SEAL/blob/c9c807c3/gcc.h#L39-L44)

 [clang.h L33-L38](https://github.com/pfsongzw/SEAL/blob/c9c807c3/clang.h#L33-L38)

)
* ARM NEON and WebAssembly SIMD support ([gcc.h L31-L37](https://github.com/pfsongzw/SEAL/blob/c9c807c3/gcc.h#L31-L37)

 [clang.h L24-L31](https://github.com/pfsongzw/SEAL/blob/c9c807c3/clang.h#L24-L31)

)

**Sources:** [native/src/seal/util/defines.h L73-L100](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/defines.h#L73-L100)

 [native/src/seal/util/msvc.h L1-L98](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/msvc.h#L1-L98)

 [native/src/seal/util/gcc.h L1-L97](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/gcc.h#L1-L97)

 [native/src/seal/util/clang.h L1-L83](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/clang.h#L1-L83)

---

## Dependencies

### Core Dependencies

Microsoft SEAL has **no required dependencies**. However, several optional dependencies enhance functionality:

| Dependency | Tested Version | Purpose | Default |
| --- | --- | --- | --- |
| **Microsoft GSL** | 4.0.0 | Provides `gsl::span` for safe array access in `BatchEncoder` and `CKKSEncoder` | `ON` |
| **ZLIB** | 1.3.1 | Compressed serialization of ciphertexts and keys | `ON` |
| **Zstandard** | 1.5.7 | Fast compressed serialization (20-30× faster than ZLIB) | `ON` |
| **Intel HEXL** | 1.2.5 | Hardware-accelerated low-level kernels (especially on AVX512-IFMA52) | `OFF` |

### Dependency Management Flow

```mermaid
flowchart TD

subgraph System_Mode_OFF ["System Mode [OFF]"]
end

subgraph AutoFetch_Mode_ON ["Auto-Fetch Mode [ON]"]
end

START["CMake Configure"]
BUILD_DEPS["SEAL_BUILD_DEPS?"]
USE_DEP["SEAL_USE_[DEP]?"]
FETCH["FetchContent_DeclareDownload from GitHub"]
BUILD["Build dependencyin thirdparty/"]
LINK["Link to SEAL"]
FIND["find_package([DEP])"]
FOUND["Found?"]
ERROR["FATAL_ERROR"]
LINK_SYS["Link system library"]

    START --> BUILD
    FETCH --> BUILD
    BUILD --> LINK
    FIND --> FOUND
    FOUND --> LINK
    FOUND --> ERROR
```

**Auto-fetch configuration** ([CMakeLists.txt L128-L232](https://github.com/pfsongzw/SEAL/blob/c9c807c3/CMakeLists.txt#L128-L232)

):

* `SEAL_BUILD_DEPS=ON` (default): CMake downloads and builds dependencies using `FetchContent`
* Dependencies are built in `${CMAKE_CURRENT_BINARY_DIR}/thirdparty/`
* For static SEAL library, dependencies are combined via `seal_combine_archives()` ([CMakeLists.txt L406-L437](https://github.com/pfsongzw/SEAL/blob/c9c807c3/CMakeLists.txt#L406-L437)

)

**Microsoft GSL** ([CMakeLists.txt L142-L159](https://github.com/pfsongzw/SEAL/blob/c9c807c3/CMakeLists.txt#L142-L159)

):

* Provides `gsl::span<T>` for bounds-checked array views
* Headers installed to `${SEAL_INCLUDES_INSTALL_DIR}/gsl/` when `SEAL_BUILD_DEPS=ON` ([CMakeLists.txt L606-L613](https://github.com/pfsongzw/SEAL/blob/c9c807c3/CMakeLists.txt#L606-L613)

)
* Enables encoding/decoding from `gsl::span` instead of `std::vector` for performance

**Compression libraries** ([CMakeLists.txt L161-L214](https://github.com/pfsongzw/SEAL/blob/c9c807c3/CMakeLists.txt#L161-L214)

):

* **ZLIB**: Standard compression, moderate performance
* **Zstandard**: Preferred when both enabled; much faster (20-30× speedup)
* Default compression mode: `Serialization::compr_mode_default` uses Zstandard if available
* Compression helps when `coeff_modulus` primes are small (e.g., 30-bit in CKKS), leaving many zero bytes in 64-bit serialization

**Intel HEXL** ([CMakeLists.txt L216-L232](https://github.com/pfsongzw/SEAL/blob/c9c807c3/CMakeLists.txt#L216-L232)

):

* Accelerates NTT operations, modular arithmetic
* Particularly effective on Intel CPUs with AVX512-IFMA52
* Version ≥ 1.2.4 required
* Integrated via `HEXL::hexl` target

**Sources:** [CMakeLists.txt L122-L232](https://github.com/pfsongzw/SEAL/blob/c9c807c3/CMakeLists.txt#L122-L232)

 [README.md L122-L169](https://github.com/pfsongzw/SEAL/blob/c9c807c3/README.md#L122-L169)

---

## Build Configuration Options

### Basic CMake Options

Configure with `-D<OPTION>=<VALUE>` when running `cmake -S . -B build`:

| Option | Values | Default | Description |
| --- | --- | --- | --- |
| `CMAKE_BUILD_TYPE` | Release / Debug / RelWithDebInfo / MinSizeRel | **Release** | Build mode; Debug adds assertions and debug symbols |
| `SEAL_BUILD_DEPS` | ON / OFF | **ON** | Auto-download and build dependencies vs. search system |
| `SEAL_USE_CXX17` | ON / OFF | **ON** | Build as C++17 for performance improvements |
| `SEAL_USE_MSGSL` | ON / OFF | **ON** | Enable Microsoft GSL (`gsl::span`) support |
| `SEAL_USE_ZLIB` | ON / OFF | **ON** | Enable ZLIB compression for serialization |
| `SEAL_USE_ZSTD` | ON / OFF | **ON** | Enable Zstandard compression (faster than ZLIB) |
| `SEAL_USE_INTEL_HEXL` | ON / OFF | **OFF** | Enable Intel HEXL acceleration |
| `SEAL_USE_INTRIN` | ON / OFF | **ON** | Use compiler intrinsics for performance |
| `BUILD_SHARED_LIBS` | ON / OFF | **OFF** | Build shared library (not supported on Windows) |
| `SEAL_BUILD_EXAMPLES` | ON / OFF | **OFF** | Build C++ examples |
| `SEAL_BUILD_TESTS` | ON / OFF | **OFF** | Build unit tests (requires GoogleTest) |
| `SEAL_BUILD_BENCH` | ON / OFF | **OFF** | Build benchmarks (requires GoogleBenchmark) |
| `SEAL_BUILD_SEAL_C` | ON / OFF | **OFF** | Build C export library (used by .NET wrapper) |

### Advanced CMake Options

These options are marked as advanced in CMake and control security/cryptographic details:

| Option | Values | Default | Description |
| --- | --- | --- | --- |
| `SEAL_THROW_ON_TRANSPARENT_CIPHERTEXT` | ON / OFF | **ON** | Throw exception when `Evaluator` produces transparent ciphertext |
| `SEAL_USE_GAUSSIAN_NOISE` | ON / OFF | **OFF** | Use Gaussian noise sampling instead of Centered Binomial Distribution (CBD) |
| `SEAL_DEFAULT_PRNG` | Blake2xb / Shake256 | **Blake2xb** | Default pseudo-random number generator |
| `SEAL_AVOID_BRANCHING` | ON / OFF | **OFF** | Use constant-time conditional moves (security hardening) |
| `SEAL_SECURE_COMPILE_OPTIONS` | ON / OFF | **OFF** | Enable Control Flow Guard and Spectre mitigations (MSVC only) |
| `SEAL_USE_ALIGNED_ALLOC` | ON / OFF | **ON** | Use 64-byte aligned memory allocation (requires C++17) |

**Security considerations:**

* **CBD vs. Gaussian** ([CMakeLists.txt L252-L257](https://github.com/pfsongzw/SEAL/blob/c9c807c3/CMakeLists.txt#L252-L257)

): CBD is constant-time and faster; Gaussian is not constant-time but theoretically more secure
* **PRNG selection** ([CMakeLists.txt L259-L266](https://github.com/pfsongzw/SEAL/blob/c9c807c3/CMakeLists.txt#L259-L266)

): Blake2xb (default) is faster; Shake256 is FIPS-202 standard
* **Constant-time operations** ([native/src/seal/util/defines.h L286-L293](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/defines.h#L286-L293)

): `SEAL_AVOID_BRANCHING` forces branchless conditional moves to prevent timing attacks

**Sources:** [CMakeLists.txt L14-L332](https://github.com/pfsongzw/SEAL/blob/c9c807c3/CMakeLists.txt#L14-L332)

 [README.md L414-L433](https://github.com/pfsongzw/SEAL/blob/c9c807c3/README.md#L414-L433)

---

## Building SEAL

### Basic Build Commands

**Linux/macOS/FreeBSD:**

```
# Out-of-source build (recommended)
cmake -S . -B build
cmake --build build

# In-source build (works but not recommended)
cmake .
make
```

**Windows (Visual Studio):**

```
# Using Ninja generator (x64 Native Tools Command Prompt)
cmake -S . -B build -G Ninja
cmake --build build

# Using Visual Studio generator (Developer Command Prompt)
cmake -S . -B build -G "Visual Studio 17 2022" -A x64
cmake --build build --config Release
```

**Build outputs** ([CMakeLists.txt L97-L99](https://github.com/pfsongzw/SEAL/blob/c9c807c3/CMakeLists.txt#L97-L99)

):

* Static library: `build/lib/seal-<version>.lib` (Windows) or `build/lib/libseal.a` (Unix)
* Examples: `build/bin/sealexamples`
* Tests: `build/bin/sealtest`
* Benchmarks: `build/bin/sealbench`

### Platform-Specific Build Instructions

#### Windows with Visual Studio

**Using CMake GUI or Visual Studio 2022:**

1. Open Visual Studio 2022
2. Select `File > Open > Folder...` and navigate to SEAL repository
3. Visual Studio detects CMake project and enables `Project > CMake Settings for SEAL`
4. Configure options in CMake Settings editor
5. Build from `Build > Build All` menu

**Command-line with different generators:**

```
# Ninja (faster, single-configuration)
# Use x64 Native Tools Command Prompt for x64
cmake -S . -B build -G Ninja
cmake --build build

# Ninja for x86
# Use x86 Native Tools Command Prompt for x86
cmake -S . -B build -G Ninja
cmake --build build

# Visual Studio (multi-configuration)
cmake -S . -B build -G "Visual Studio 17 2022" -A x64
cmake --build build --config Release

# Visual Studio for x86
cmake -S . -B build -G "Visual Studio 17 2022" -A Win32
cmake --build build --config Release
```

**Notes:**

* Windows only supports static libraries (`BUILD_SHARED_LIBS` must be `OFF`)
* Output directory depends on generator: `build/lib/Release/` for Visual Studio, `build/lib/` for Ninja

**Sources:** [README.md L292-L324](https://github.com/pfsongzw/SEAL/blob/c9c807c3/README.md#L292-L324)

 [CMakeLists.txt L237-L244](https://github.com/pfsongzw/SEAL/blob/c9c807c3/CMakeLists.txt#L237-L244)

#### Linux/macOS with GCC or Clang

**Standard build:**

```
cmake -S . -B build
cmake --build build -j$(nproc)  # Linux
cmake --build build -j$(sysctl -n hw.ncpu)  # macOS
```

**Clang is recommended over GCC** for better runtime performance ([README.md

256](https://github.com/pfsongzw/SEAL/blob/c9c807c3/README.md#L256-L256)

):

```
# Force Clang
CC=clang CXX=clang++ cmake -S . -B build
cmake --build build
```

**Build with all dependencies enabled:**

```
cmake -S . -B build \
    -DSEAL_USE_MSGSL=ON \
    -DSEAL_USE_ZLIB=ON \
    -DSEAL_USE_ZSTD=ON \
    -DSEAL_USE_INTEL_HEXL=ON
cmake --build build
```

**Sources:** [README.md L246-L273](https://github.com/pfsongzw/SEAL/blob/c9c807c3/README.md#L246-L273)

 [CMakeLists.txt L1-L775](https://github.com/pfsongzw/SEAL/blob/c9c807c3/CMakeLists.txt#L1-L775)

#### Android

Use the Android Studio project located at [android/](https://github.com/pfsongzw/SEAL/blob/c9c807c3/android/)

:

1. Open Android Studio
2. Open the `android/` directory as a project
3. Build generates native libraries for supported ABIs: `arm64-v8a`, `x86_64`
4. Libraries are meant to be called through the .NET wrapper (SEALNet), not directly from Java

**CMake configuration for Android** ([CMakeLists.txt L76-L82](https://github.com/pfsongzw/SEAL/blob/c9c807c3/CMakeLists.txt#L76-L82)

):

```
if(ANDROID_ABI)
    set(OUTLIB_PATH "lib/${ANDROID_ABI}")
else()
    set(OUTLIB_PATH "lib")
endif()
```

**Sources:** [README.md L326-L353](https://github.com/pfsongzw/SEAL/blob/c9c807c3/README.md#L326-L353)

 [CMakeLists.txt L76-L82](https://github.com/pfsongzw/SEAL/blob/c9c807c3/CMakeLists.txt#L76-L82)

#### iOS

Build universal (multi-architecture) libraries for iOS simulator and device:

```
# Configure for iOS
cmake -S . -B build -GXcode \
    -DSEAL_BUILD_SEAL_C=ON \
    -DSEAL_BUILD_STATIC_SEAL_C=ON \
    -DCMAKE_SYSTEM_NAME=iOS \
    -DCMAKE_OSX_ARCHITECTURES="arm64;x86_64" \
    -C cmake/memset_s.iOS.cmake

# Build for x86_64 (simulator)
xcodebuild -project build/SEAL.xcodeproj \
    -sdk iphonesimulator \
    -arch x86_64 \
    -configuration Release clean build
mkdir -p build/lib/x86_64
cp build/lib/Release/libseal*.a build/lib/x86_64/

# Build for arm64 (device)
xcodebuild -project build/SEAL.xcodeproj \
    -sdk iphoneos \
    -arch arm64 \
    -configuration Release clean build
mkdir -p build/lib/arm64
cp build/lib/Release/libseal*.a build/lib/arm64/

# Create universal libraries
lipo -create -output build/lib/libseal.a \
    build/lib/x86_64/libseal-*.a \
    build/lib/arm64/libseal-*.a
lipo -create -output build/lib/libsealc.a \
    build/lib/x86_64/libsealc-*.a \
    build/lib/arm64/libsealc-*.a
```

**Sources:** [README.md L326-L353](https://github.com/pfsongzw/SEAL/blob/c9c807c3/README.md#L326-L353)

#### WebAssembly

Build for WebAssembly using Emscripten toolchain:

**1. Install and activate Emscripten:**

```
# Clone emsdk
git clone https://github.com/emscripten-core/emsdk.git
cd emsdk
./emsdk install latest
./emsdk activate latest
source ./emsdk_env.sh  # Linux/macOS
# emsdk_env.bat on Windows
```

**2. Configure and build SEAL:**

```
emcmake cmake -S . -B build \
    -DBUILD_SHARED_LIBS=OFF \
    -DCMAKE_BUILD_TYPE=Release \
    -DCMAKE_CXX_FLAGS_RELEASE="-DNDEBUG -flto -O3" \
    -DCMAKE_C_FLAGS_RELEASE="-DNDEBUG -flto -O3" \
    -DSEAL_BUILD_BENCH=OFF \
    -DSEAL_BUILD_EXAMPLES=OFF \
    -DSEAL_BUILD_TESTS=OFF \
    -DSEAL_USE_CXX17=ON \
    -DSEAL_USE_INTRIN=ON \
    -DSEAL_USE_MSGSL=OFF \
    -DSEAL_USE_ZLIB=ON \
    -DSEAL_THROW_ON_TRANSPARENT_CIPHERTEXT=ON

emmake make -C build -j
```

**3. Build WebAssembly module with JavaScript bindings:**

```
emcc -Wall -flto -O3 \
    build/lib/libseal-4.1.a \
    --bind \
    -o "build/bin/seal_wasm.js" \
    -s WASM=1 \
    -s ALLOW_MEMORY_GROWTH=1
```

**Notes:**

* Generates `seal_wasm.js` and `seal_wasm.wasm`
* `--bind` expects Embind definitions (not included in SEAL; users must define bindings)
* Dead code elimination produces small artifacts without bindings
* `emcmake` does not work with Visual Studio generators; use Ninja or MinGW Makefiles on Windows

**Sources:** [README.md L354-L413](https://github.com/pfsongzw/SEAL/blob/c9c807c3/README.md#L354-L413)

---

## Installation

### Global Installation (System-Wide)

Install SEAL to system directories (requires elevated privileges):

```
# Linux/macOS
cmake -S . -B build
cmake --build build
sudo cmake --install build

# Windows (run as Administrator)
cmake -S . -B build -G "Visual Studio 17 2022" -A x64
cmake --build build --config Release
cmake --install build
```

**Default install locations:**

* **Linux/macOS:** `/usr/local/`
* **Windows:** `C:\Program Files (x86)\SEAL\`

**Installed files** ([CMakeLists.txt L106-L109](https://github.com/pfsongzw/SEAL/blob/c9c807c3/CMakeLists.txt#L106-L109)

):

* Headers: `${CMAKE_INSTALL_PREFIX}/include/SEAL-4.1/seal/`
* Library: `${CMAKE_INSTALL_PREFIX}/lib/`
* CMake config: `${CMAKE_INSTALL_PREFIX}/lib/cmake/SEAL-4.1/`
* pkg-config (Unix): `${CMAKE_INSTALL_PREFIX}/lib/pkgconfig/seal.pc`

### Local Installation (User Directory)

Install to custom location without elevated privileges:

```
cmake -S . -B build -DCMAKE_INSTALL_PREFIX=~/mylibs
cmake --build build
cmake --install build
```

**Install tree structure:**

```
~/mylibs/
├── include/SEAL-4.1/seal/
│   ├── batchencoder.h
│   ├── ciphertext.h
│   ├── context.h
│   ├── decryptor.h
│   ├── encryptionparams.h
│   ├── encryptor.h
│   ├── evaluator.h
│   ├── keygenerator.h
│   ├── modulus.h
│   ├── plaintext.h
│   ├── util/
│   │   ├── config.h
│   │   ├── defines.h
│   │   └── ...
│   └── ...
├── lib/
│   ├── libseal.a (or seal.lib on Windows)
│   └── cmake/SEAL-4.1/
│       ├── SEALConfig.cmake
│       ├── SEALConfigVersion.cmake
│       └── SEALTargets.cmake
└── lib/pkgconfig/
    └── seal.pc (Unix only)
```

**Sources:** [CMakeLists.txt L274-L291](https://github.com/pfsongzw/SEAL/blob/c9c807c3/CMakeLists.txt#L274-L291)

 [CMakeLists.txt L573-L613](https://github.com/pfsongzw/SEAL/blob/c9c807c3/CMakeLists.txt#L573-L613)

### pkg-config Support (Unix Only)

On Unix-like systems, SEAL installs pkg-config files for dependency management:

**Generated files** ([CMakeLists.txt L615-L670](https://github.com/pfsongzw/SEAL/blob/c9c807c3/CMakeLists.txt#L615-L670)

):

* `seal.pc`: Static library configuration
* `seal_shared.pc`: Shared library configuration (if `BUILD_SHARED_LIBS=ON`)
* `seal_msgsl.pc`: Microsoft GSL information (if using system GSL)

**Usage example:**

```
# Compile with SEAL
g++ myapp.cpp $(pkg-config --cflags --libs seal) -o myapp

# Check SEAL version
pkg-config --modversion seal
```

**Sources:** [CMakeLists.txt L615-L670](https://github.com/pfsongzw/SEAL/blob/c9c807c3/CMakeLists.txt#L615-L670)

---

## Linking with SEAL in Downstream Projects

### Using CMake (Recommended)

SEAL exports CMake targets for easy integration:

**Method 1: Installed SEAL**

```
cmake_minimum_required(VERSION 3.13)
project(MyApp CXX)

# Find SEAL package
find_package(SEAL 4.1.2 EXACT REQUIRED)

add_executable(myapp main.cpp)

# Link with SEAL::seal (static) or SEAL::seal_shared
target_link_libraries(myapp PRIVATE SEAL::seal)
```

**Method 2: Build-tree export (no install required)**

SEAL exports targets from the build directory ([CMakeLists.txt L598-L604](https://github.com/pfsongzw/SEAL/blob/c9c807c3/CMakeLists.txt#L598-L604)

):

```
# In downstream project
list(APPEND CMAKE_PREFIX_PATH "/path/to/SEAL/build")
find_package(SEAL 4.1.2 EXACT REQUIRED)
target_link_libraries(myapp PRIVATE SEAL::seal)
```

**Available CMake targets:**

* `SEAL::seal` - Static library
* `SEAL::seal_shared` - Shared library (Unix only, if `BUILD_SHARED_LIBS=ON`)
* `SEAL::sealc` - C export library (if `SEAL_BUILD_SEAL_C=ON`)

### CMake Integration Flow

```mermaid
flowchart TD

subgraph Downstream_Project ["Downstream Project"]
end

subgraph Upstream_SEAL_Build ["Upstream [SEAL Build]"]
end

SEAL_CMAKE["SEAL CMakeLists.txt"]
SEAL_BUILD["Build seal library"]
EXPORT["export(EXPORT SEALTargets)"]
INSTALL["install(EXPORT SEALTargets)"]
CONFIG["SEALConfig.cmakeSEALConfigVersion.cmakeSEALTargets.cmake"]
FIND["find_package(SEAL 4.1.2 EXACT REQUIRED)"]
TARGET_AVAIL["SEAL::seal target available"]
LINK["target_link_libraries(myapp PRIVATE SEAL::seal)"]

    EXPORT --> CONFIG
    INSTALL --> CONFIG
    CONFIG --> FIND
```

**Example projects using SEAL:**

* [native/examples/CMakeLists.txt L1-L44](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/CMakeLists.txt#L1-L44)

 - Shows standalone example project
* [native/tests/CMakeLists.txt](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/tests/CMakeLists.txt)

 - Test suite integration
* [native/bench/CMakeLists.txt L1-L74](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/bench/CMakeLists.txt#L1-L74)

 - Benchmark suite integration

**Sources:** [CMakeLists.txt L573-L604](https://github.com/pfsongzw/SEAL/blob/c9c807c3/CMakeLists.txt#L573-L604)

 [native/examples/CMakeLists.txt L1-L44](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/CMakeLists.txt#L1-L44)

 [README.md L414-L442](https://github.com/pfsongzw/SEAL/blob/c9c807c3/README.md#L414-L442)

### Manual Linking (Not Recommended)

If not using CMake, manually specify include directories and link libraries:

**Include directories:**

* `native/src/` - For SEAL headers
* `build/native/src/` - For generated `config.h`

**Link libraries (Windows):**

* `build/lib/seal-4.1.2.lib` or `build/lib/Release/seal-4.1.2.lib`

**Link libraries (Unix):**

* `build/lib/libseal.a` (static)
* `build/lib/libseal.so` (shared, if built)

---

## Build Artifacts and Output Structure

### Build Directory Layout

After running `cmake --build build`, the build directory contains:

```
build/
├── lib/                          # Libraries
│   ├── libseal.a                # Static library (Unix)
│   ├── seal-4.1.2.lib           # Static library (Windows)
│   └── (libseal.so)             # Shared library (Unix, optional)
├── bin/                          # Executables
│   ├── sealexamples             # Examples (if SEAL_BUILD_EXAMPLES=ON)
│   ├── sealtest                 # Tests (if SEAL_BUILD_TESTS=ON)
│   └── sealbench                # Benchmarks (if SEAL_BUILD_BENCH=ON)
├── native/src/seal/util/
│   └── config.h                 # Generated configuration header
├── cmake/
│   ├── SEALConfig.cmake         # CMake package config
│   ├── SEALConfigVersion.cmake  # Version info
│   └── SEALTargets.cmake        # Exported targets
└── thirdparty/                  # Downloaded dependencies (if SEAL_BUILD_DEPS=ON)
    ├── msgsl-src/
    ├── zlib-src/
    ├── zstd-src/
    └── hexl-src/
```

**Generated configuration header** ([CMakeLists.txt L377-L381](https://github.com/pfsongzw/SEAL/blob/c9c807c3/CMakeLists.txt#L377-L381)

):

The file `build/native/src/seal/util/config.h` is generated from [native/src/seal/util/config.h.in](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/config.h.in)

 and contains preprocessor definitions based on CMake options:

```
// Example generated content
#define SEAL_VERSION "4.1.2"
#define SEAL_USE_CXX17
#define SEAL_USE_MSGSL
#define SEAL_USE_ZLIB
#define SEAL_USE_ZSTD
// #undef SEAL_USE_INTEL_HEXL  // Not enabled
```

**Sources:** [CMakeLists.txt L84-L109](https://github.com/pfsongzw/SEAL/blob/c9c807c3/CMakeLists.txt#L84-L109)

 [CMakeLists.txt L377-L381](https://github.com/pfsongzw/SEAL/blob/c9c807c3/CMakeLists.txt#L377-L381)

---

## Configuration Examples

### Minimal Build (No Dependencies)

Build SEAL with no optional dependencies:

```
cmake -S . -B build \
    -DSEAL_USE_MSGSL=OFF \
    -DSEAL_USE_ZLIB=OFF \
    -DSEAL_USE_ZSTD=OFF \
    -DSEAL_USE_INTEL_HEXL=OFF
cmake --build build
```

### Development Build with Tests and Examples

```
cmake -S . -B build \
    -DCMAKE_BUILD_TYPE=Debug \
    -DSEAL_BUILD_EXAMPLES=ON \
    -DSEAL_BUILD_TESTS=ON \
    -DSEAL_BUILD_BENCH=ON \
    -DSEAL_USE_INTEL_HEXL=ON
cmake --build build
```

### Production Build with Maximum Performance

```
cmake -S . -B build \
    -DCMAKE_BUILD_TYPE=Release \
    -DSEAL_USE_CXX17=ON \
    -DSEAL_USE_INTRIN=ON \
    -DSEAL_USE_ZSTD=ON \
    -DSEAL_USE_INTEL_HEXL=ON \
    -DSEAL_SECURE_COMPILE_OPTIONS=ON
cmake --build build
```

### Shared Library Build (Unix Only)

```
cmake -S . -B build \
    -DBUILD_SHARED_LIBS=ON
cmake --build build
```

**Note:** Shared libraries are **not supported on Windows** ([CMakeLists.txt L242-L244](https://github.com/pfsongzw/SEAL/blob/c9c807c3/CMakeLists.txt#L242-L244)

).

**Sources:** [CMakeLists.txt L14-L332](https://github.com/pfsongzw/SEAL/blob/c9c807c3/CMakeLists.txt#L14-L332)

 [README.md L414-L442](https://github.com/pfsongzw/SEAL/blob/c9c807c3/README.md#L414-L442)

---

## Troubleshooting Common Build Issues

### CMake Version Too Old

**Error:** `CMake 3.13 or higher is required`

**Solution:** Update CMake:

```
# Linux (Ubuntu/Debian)
sudo apt-get install cmake

# macOS
brew upgrade cmake

# Or download from https://cmake.org/download/
```

### Dependency Not Found (SEAL_BUILD_DEPS=OFF)

**Error:** `Could NOT find Microsoft.GSL` or similar

**Solution:** Either:

1. Enable auto-fetch: `-DSEAL_BUILD_DEPS=ON` (default)
2. Install dependency system-wide before building SEAL
3. Disable the dependency: `-DSEAL_USE_MSGSL=OFF`

### Windows Shared Library Build Fails

**Error:** Build fails when `BUILD_SHARED_LIBS=ON` on Windows

**Solution:** Windows only supports static builds ([CMakeLists.txt L242-L244](https://github.com/pfsongzw/SEAL/blob/c9c807c3/CMakeLists.txt#L242-L244)

):

```
cmake -S . -B build -DBUILD_SHARED_LIBS=OFF
```

### Clang/GCC Version Too Old

**Error:** Compiler version check fails

**Solution:**

* GCC: Upgrade to ≥ 6.0 ([native/src/seal/util/gcc.h L8-L11](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/gcc.h#L8-L11)

)
* Clang: Upgrade to ≥ 5.0 ([native/src/seal/util/clang.h L8-L11](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/clang.h#L8-L11)

)
* MSVC: Upgrade to Visual Studio 2017 v15.3 or newer ([native/src/seal/util/msvc.h L8-L11](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/msvc.h#L8-L11)

)

### C++17 Not Supported

**Error:** Compiler does not support C++17

**Solution:** Disable C++17 features (with performance penalty):

```
cmake -S . -B build -DSEAL_USE_CXX17=OFF
```

**Sources:** [native/src/seal/util/gcc.h L8-L18](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/gcc.h#L8-L18)

 [native/src/seal/util/clang.h L8-L11](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/clang.h#L8-L11)

 [native/src/seal/util/msvc.h L8-L11](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/msvc.h#L8-L11)