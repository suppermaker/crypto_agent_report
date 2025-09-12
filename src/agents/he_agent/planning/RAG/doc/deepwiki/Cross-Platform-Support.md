# Cross-Platform Support

> **Relevant source files**
> * [CHANGES.md](https://github.com/microsoft/SEAL/blob/7a931d55/CHANGES.md)
> * [CMakeLists.txt](https://github.com/microsoft/SEAL/blob/7a931d55/CMakeLists.txt)
> * [README.md](https://github.com/microsoft/SEAL/blob/7a931d55/README.md)
> * [native/bench/CMakeLists.txt](https://github.com/microsoft/SEAL/blob/7a931d55/native/bench/CMakeLists.txt)
> * [native/examples/CMakeLists.txt](https://github.com/microsoft/SEAL/blob/7a931d55/native/examples/CMakeLists.txt)
> * [native/src/seal/util/clang.h](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/clang.h)
> * [native/src/seal/util/defines.h](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/defines.h)
> * [native/src/seal/util/gcc.h](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/gcc.h)
> * [native/src/seal/util/msvc.h](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/msvc.h)
> * [native/src/seal/util/uintarith.cpp](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/uintarith.cpp)
> * [native/src/seal/util/uintarith.h](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/uintarith.h)
> * [native/tests/CMakeLists.txt](https://github.com/microsoft/SEAL/blob/7a931d55/native/tests/CMakeLists.txt)
> * [native/tests/seal/util/uintarith.cpp](https://github.com/microsoft/SEAL/blob/7a931d55/native/tests/seal/util/uintarith.cpp)

This document details the cross-platform mechanisms in Microsoft SEAL that enable the library to function consistently across different operating systems, processor architectures, and compiler environments. For details about the build system itself, see [CMake Configuration](/microsoft/SEAL/6.1-cmake-configuration).

## Platform Detection and Compiler Adaptation

Microsoft SEAL uses a platform and compiler detection system to adapt its functionality based on the target environment. This mechanism is primarily implemented in the defines.h header file, with platform-specific implementations segregated into separate headers.

```mermaid
flowchart TD

defines["defines.hPlatform & Compiler Detection"]
MSVC["MSVC (Windows)"]
Clang["Clang (macOS, Linux, iOS)"]
GCC["GCC (Linux, FreeBSD)"]
msvc_h["msvc.hMSVC-specific adaptations"]
clang_h["clang.hClang-specific adaptations"]
gcc_h["gcc.hGCC-specific adaptations"]
MSVC_Intrinsics["Windows Intrinsics_umul128_BitScanReverse64_addcarry_u64_subborrow_u64"]
MSVC_Memory["Windows Memory_aligned_malloc_aligned_free"]
Clang_Intrinsics["Clang Intrinsics__builtin_clzll__int128"]
Clang_Memory["aligned_allocstd::free"]
GCC_Intrinsics["GCC Intrinsics__builtin_clzll__int128"]
GCC_Memory["aligned_allocstd::free"]

    defines --> MSVC
    defines --> Clang
    defines --> GCC
```

Sources: [native/src/seal/util/defines.h L73-L100](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/defines.h#L73-L100)

 [native/src/seal/util/msvc.h](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/msvc.h)

 [native/src/seal/util/clang.h](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/clang.h)

 [native/src/seal/util/gcc.h](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/gcc.h)

### System Detection

The library detects the target system using preprocessor directives and sets the `SEAL_SYSTEM` macro accordingly:

| System | Condition | Macro Value |
| --- | --- | --- |
| Windows | `_WIN32` defined | `SEAL_SYSTEM_WINDOWS` |
| Unix-like | `__linux__`, `__FreeBSD__`, `EMSCRIPTEN`, `(__APPLE__ && __MACH__)` | `SEAL_SYSTEM_UNIX_LIKE` |
| Other | None of the above | `SEAL_SYSTEM_OTHER` (error) |

### Compiler Detection

Microsoft SEAL classifies compilers into three categories:

| Compiler | Condition | Macro Value |
| --- | --- | --- |
| MSVC | `_MSC_VER` defined | `SEAL_COMPILER_MSVC` |
| Clang | `__clang__` defined | `SEAL_COMPILER_CLANG` |
| GCC | `__GNUC__` defined but not `__clang__` | `SEAL_COMPILER_GCC` |

Sources: [native/src/seal/util/defines.h L73-L100](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/defines.h#L73-L100)

## Supported Platforms and Toolchains

Microsoft SEAL supports multiple platforms with specific toolchain requirements:

| System | Toolchain Requirements |
| --- | --- |
| Windows | Visual Studio 2022 with C++ CMake Tools |
| Linux | Clang++ (≥ 5.0) or GNU G++ (≥ 6.0), CMake (≥ 3.13) |
| macOS/iOS | Xcode toolchain (≥ 9.3), CMake (≥ 3.13) |
| Android | Android Studio |
| FreeBSD | CMake (≥ 3.13) |
| WebAssembly | Emscripten toolchain |

```mermaid
flowchart TD

SEAL["Microsoft SEALLibrary"]
Windows["Windows"]
Unix["Unix-like Systems"]
Mobile["Mobile Platforms"]
WASM["WebAssembly"]
MSVC["Visual Studio Build"]
Win_Static["Static Library (.lib)"]
Linux["Linux"]
macOS["macOS"]
FreeBSD["FreeBSD"]
GCC_Linux["GCC/Clang Build"]
Linux_Static["Static Library (.a)"]
Linux_Shared["Shared Library (.so)"]
AppleClang["Apple Clang Build"]
Mac_Static["Static Library (.a)"]
Mac_Shared["Shared Library (.dylib)"]
Android["Android"]
iOS["iOS"]
Android_Build["Android Studio/CMake"]
Android_ABIs["Supported ABIs:arm64-v8a, x86_64"]
iOS_Build["Xcode/CMake"]
iOS_Archs["Supported Architectures:arm64, x86_64"]
Emscripten["Emscripten Toolchain"]
WASM_Module["WebAssembly Module(.wasm + .js)"]

    SEAL --> Windows
    SEAL --> Unix
    SEAL --> Mobile
    SEAL --> WASM
    Windows --> MSVC
    Unix --> Linux
    Unix --> macOS
    Unix --> FreeBSD
    macOS --> AppleClang
    Mobile --> Android
    Mobile --> iOS
    Android --> Android
    Android --> Android
    iOS --> iOS
    iOS --> iOS
    WASM --> Emscripten
    Emscripten --> WASM
```

Sources: [README.md L247-L254](https://github.com/microsoft/SEAL/blob/7a931d55/README.md#L247-L254)

 [CMakeLists.txt L75-L82](https://github.com/microsoft/SEAL/blob/7a931d55/CMakeLists.txt#L75-L82)

## Platform-Specific Memory Management

Microsoft SEAL implements platform-specific memory management through macros, allowing consistent memory operations across different environments.

```mermaid
flowchart TD

MM["Cross-PlatformMemory Management"]
Default["Default Implementationnew/delete"]
Aligned["Aligned Memory Allocation"]
SEAL_USE_ALIGNED_ALLOC["SEAL_USE_ALIGNED_ALLOCCMake Option"]
Windows_Aligned["Windows Implementation_aligned_malloc/_aligned_free"]
Unix_Aligned["Unix Implementation::aligned_alloc/std::free"]
SEAL_MALLOC_WIN["SEAL_MALLOC(size)static_cast(_aligned_malloc((size), 64))"]
SEAL_FREE_WIN["SEAL_FREE(ptr)_aligned_free(ptr)"]
SEAL_MALLOC_UNIX["SEAL_MALLOC(size)static_cast(aligned_alloc(64, (size)))"]
SEAL_FREE_UNIX["SEAL_FREE(ptr)std::free(ptr)"]

    MM --> Default
    MM --> Aligned
```

The memory allocation macros are conditionally defined based on the platform:

1. **Windows:** Uses `_aligned_malloc` and `_aligned_free` when `SEAL_USE_ALIGNED_ALLOC` is defined
2. **Unix-like systems:** Uses `::aligned_alloc` and `std::free` when `SEAL_USE_ALIGNED_ALLOC` is defined
3. **Default fallback:** Uses standard `new seal_byte[size]` and `delete[] ptr`

Note that aligned memory allocation is only available when:

* `SEAL_USE_CXX17` is enabled (except on Android)
* The platform provides appropriate aligned allocation functions

Sources: [native/src/seal/util/defines.h L167-L179](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/defines.h#L167-L179)

 [native/src/seal/util/msvc.h L55-L58](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/msvc.h#L55-L58)

 [native/src/seal/util/clang.h L16-L21](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/clang.h#L16-L21)

 [native/src/seal/util/gcc.h L22-L27](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/gcc.h#L22-L27)

 [CMakeLists.txt

370](https://github.com/microsoft/SEAL/blob/7a931d55/CMakeLists.txt#L370-L370)

## Compiler-Specific Optimizations

Microsoft SEAL leverages compiler-specific intrinsics and optimizations when available, with fallbacks for less optimized platforms.

### Intrinsic Functions

The library detects platform-specific intrinsic functions for accelerating common operations:

| Intrinsic | MSVC (Windows) | GCC/Clang (Unix-like) |
| --- | --- | --- |
| 128-bit multiplication | `_umul128` | `__int128` |
| Leading zero count | `_BitScanReverse64` | `__builtin_clzll` |
| Addition with carry | `_addcarry_u64` | Generic implementation |
| Subtraction with borrow | `_subborrow_u64` | Generic implementation |

These functions are wrapped with consistent macro interfaces, allowing the same code to benefit from platform-specific optimizations.

### Architecture-Specific Optimizations

For supported architectures, different headers are included:

```
#if defined(__aarch64__)
#include <arm_neon.h>
#elif defined(EMSCRIPTEN)
#include <wasm_simd128.h>
#else
#include <x86intrin.h>
#endif
```

Sources: [native/src/seal/util/msvc.h L60-L87](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/msvc.h#L60-L87)

 [native/src/seal/util/gcc.h L30-L91](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/gcc.h#L30-L91)

 [native/src/seal/util/clang.h L24-L77](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/clang.h#L24-L77)

 [native/src/seal/util/uintarith.h L36-L40](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/uintarith.h#L36-L40)

## Mobile Platform Support

Microsoft SEAL supports development for mobile platforms through specific build configurations.

### Android Support

Android support is provided for 64-bit architectures:

* `arm64-v8a` (ARM64)
* `x86_64` (Intel/AMD 64-bit)

Special handling is implemented in the build system to manage multiple ABIs:

```
if(ANDROID_ABI)
    # Android compiles several targets at the same time
    # Need separate directories for separate ABIs
    set(OUTLIB_PATH "lib/${ANDROID_ABI}")
else()
    set(OUTLIB_PATH "lib")
endif()
```

To build for Android, the Android Studio project located in the `/android` directory can be used.

### iOS Support

iOS is supported through Xcode projects with specific build configurations:

* Supported architectures: `arm64` (physical devices) and `x86_64` (simulator)
* Requires special CMake flags for cross-compilation

For iOS, the following build script is recommended:

```
# Configure CMake for iOS
cmake -S . -B build -GXcode -DSEAL_BUILD_SEAL_C=ON -DSEAL_BUILD_STATIC_SEAL_C=ON \
    -DCMAKE_SYSTEM_NAME=iOS "-DCMAKE_OSX_ARCHITECTURES=arm64;x86_64" \
    -C cmake/memset_s.iOS.cmake
```

Sources: [CMakeLists.txt L75-L82](https://github.com/microsoft/SEAL/blob/7a931d55/CMakeLists.txt#L75-L82)

 [README.md L327-L349](https://github.com/microsoft/SEAL/blob/7a931d55/README.md#L327-L349)

## WebAssembly Support

Microsoft SEAL can be compiled to WebAssembly using the Emscripten toolchain, allowing the library to run in web browsers and Node.js environments.

### Build Process

The WebAssembly build requires:

1. Emscripten toolchain installation (emsdk)
2. Special CMake configuration using `emcmake`
3. Building only static libraries (shared libraries are not supported)
4. Generating the WebAssembly module with appropriate flags

Recommended build procedure:

```
# Configure CMake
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
    -DSEAL_USE_ZLIB=ON

# Make the static library
emmake make -C build -j

# Build the WebAssembly module
emcc -Wall -flto -O3 build/lib/libseal-x.x.a --bind \
    -o "build/bin/seal_wasm.js" -s WASM=1 -s ALLOW_MEMORY_GROWTH=1
```

The output consists of two files: `seal_wasm.js` and `seal_wasm.wasm`.

Sources: [README.md L354-L413](https://github.com/microsoft/SEAL/blob/7a931d55/README.md#L354-L413)

## Cross-Platform Distribution

Microsoft SEAL is distributed in various ways to support different platforms.

### NuGet Package Distribution

The primary method for distributing SEAL for .NET developers is through a multi-platform NuGet package. The package contains native binaries for all supported platforms.

```mermaid
flowchart TD

NuGet["Microsoft.Research.SEALNetNuGet Package"]
Win["Windows Binaries"]
Linux["Linux Binaries"]
MacOS["macOS Binaries"]
Android["Android Binaries"]
iOS["iOS Binaries"]
Win_x64["x64/AMD64"]
Linux_x64["x64/AMD64"]
MacOS_x64["x64/AMD64"]
MacOS_ARM64["ARM64 (Apple Silicon)"]
Android_ARM64["arm64-v8a"]
Android_x64["x86_64"]
iOS_ARM64["arm64"]
iOS_x64["x86_64"]

    NuGet --> Win
    NuGet --> Linux
    NuGet --> MacOS
    NuGet --> Android
    NuGet --> iOS
    Win --> Win
    Linux --> Linux
    MacOS --> MacOS
    MacOS --> MacOS
    Android --> Android
    Android --> Android
    iOS --> iOS
    iOS --> iOS
```

### Other Distribution Methods

Besides NuGet, Microsoft SEAL is available through:

* vcpkg package manager
* Homebrew for macOS: `brew install seal`
* FreeBSD package system: `pkg install seal`
* Manual builds using CMake

Each distribution method ensures that the library works as expected on the target platform.

Sources: [README.md L176-L197](https://github.com/microsoft/SEAL/blob/7a931d55/README.md#L176-L197)

 [CMakeLists.txt L726-L745](https://github.com/microsoft/SEAL/blob/7a931d55/CMakeLists.txt#L726-L745)

## Platform-Specific Limitations

While Microsoft SEAL aims to provide consistent functionality across platforms, some limitations exist:

* Shared libraries are not supported on Windows: ``` if(WIN32 AND BUILD_SHARED_LIBS)     message(FATAL_ERROR "On Windows only static build is supported; set `BUILD_SHARED_LIBS=OFF`") endif() ```
* The .NET wrapper works only on 64-bit platforms (unlike the C++ library)
* Some optimizations are only available on specific platforms: * Intel HEXL acceleration is CPU-specific * ARM NEON intrinsics are only available on ARM platforms * Some compiler intrinsics may not be available on all platforms

Sources: [CMakeLists.txt L242-L244](https://github.com/microsoft/SEAL/blob/7a931d55/CMakeLists.txt#L242-L244)

 [README.md L181-L182](https://github.com/microsoft/SEAL/blob/7a931d55/README.md#L181-L182)