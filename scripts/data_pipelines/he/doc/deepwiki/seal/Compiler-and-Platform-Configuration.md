# Compiler and Platform Configuration

> **Relevant source files**
> * [CHANGES.md](https://github.com/pfsongzw/SEAL/blob/c9c807c3/CHANGES.md)
> * [CMakeLists.txt](https://github.com/pfsongzw/SEAL/blob/c9c807c3/CMakeLists.txt)
> * [README.md](https://github.com/pfsongzw/SEAL/blob/c9c807c3/README.md)
> * [native/bench/CMakeLists.txt](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/bench/CMakeLists.txt)
> * [native/examples/CMakeLists.txt](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/CMakeLists.txt)
> * [native/src/seal/util/clang.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/clang.h)
> * [native/src/seal/util/common.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/common.cpp)
> * [native/src/seal/util/config.h.in](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/config.h.in)
> * [native/src/seal/util/croots.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/croots.cpp)
> * [native/src/seal/util/croots.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/croots.h)
> * [native/src/seal/util/defines.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/defines.h)
> * [native/src/seal/util/galois.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/galois.cpp)
> * [native/src/seal/util/galois.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/galois.h)
> * [native/src/seal/util/gcc.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/gcc.h)
> * [native/src/seal/util/hash.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/hash.cpp)
> * [native/src/seal/util/mempool.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/mempool.cpp)
> * [native/src/seal/util/msvc.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/msvc.h)
> * [native/src/seal/util/uintarith.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/uintarith.cpp)
> * [native/src/seal/util/uintcore.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/uintcore.h)

This document explains how Microsoft SEAL configures itself for different compilers, platforms, and C++ standards at build time. It covers the CMake build system options, platform/compiler detection mechanisms, conditional compilation features, compiler-specific intrinsics, memory allocation strategies, and security-related compile options.

For information about runtime dependencies and library integration, see [Getting Started](/pfsongzw/SEAL/2-getting-started). For low-level arithmetic optimizations enabled by these configurations, see [Polynomial and Modular Arithmetic](/pfsongzw/SEAL/5.3-polynomial-and-modular-arithmetic).

---

## Overview

Microsoft SEAL uses a CMake-based build system that configures compilation behavior based on the target platform, compiler, and user-specified options. The configuration process generates a `config.h` header file from a template, defining preprocessor macros that control conditional compilation throughout the codebase. Platform and compiler detection occurs at both CMake time and compile time through preprocessor macros.

**Sources:** [CMakeLists.txt L1-L775](https://github.com/pfsongzw/SEAL/blob/c9c807c3/CMakeLists.txt#L1-L775)

 [native/src/seal/util/config.h.in

1-48](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/config.h.in#L1-L48)

 [native/src/seal/util/defines.h L1-L294](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/defines.h#L1-L294)

---

## Configuration Flow

```mermaid
flowchart TD

subgraph Runtime_Code ["Runtime Code"]
end

subgraph Compile_Time_Detection ["Compile Time Detection"]
end

subgraph Build_Time_Configuration ["Build Time Configuration"]
end

CMAKE["CMakeLists.txtBuild Options"]
TEMPLATE["config.h.inConfiguration Template"]
GENERATED["config.hGenerated Header"]
DEFINES["defines.hPlatform & Compiler Macros"]
MSVC["msvc.hMSVC Settings"]
CLANG["clang.hClang Settings"]
GCC["gcc.hGCC Settings"]
MEMPOOL["mempool.cppSEAL_MALLOC/SEAL_FREE"]
GALOIS["galois.cppC++14 Compliance"]
UINTARITH["uintarith.cppIntrinsics Usage"]
COMMON["common.cppseal_memzero"]

    CMAKE --> GENERATED
    TEMPLATE --> GENERATED
    GENERATED --> DEFINES
    DEFINES --> MSVC
    DEFINES --> CLANG
    DEFINES --> GCC
    MSVC --> MEMPOOL
    CLANG --> MEMPOOL
    GCC --> MEMPOOL
    DEFINES --> GALOIS
    DEFINES --> UINTARITH
    DEFINES --> COMMON
```

**Configuration Flow Diagram:** CMake options flow through template expansion to generated headers, which are included by compiler-specific headers, ultimately controlling code compilation in core modules.

**Sources:** [CMakeLists.txt L14-L89](https://github.com/pfsongzw/SEAL/blob/c9c807c3/CMakeLists.txt#L14-L89)

 [native/src/seal/util/config.h.in

1-48](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/config.h.in#L1-L48)

 [native/src/seal/util/defines.h L1-L110](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/defines.h#L1-L110)

---

## Platform and Compiler Detection

### Platform Detection Macros

SEAL defines three platform types and automatically detects the target platform at compile time:

| Macro | Value | Detection Condition |
| --- | --- | --- |
| `SEAL_SYSTEM_OTHER` | 1 | Unsupported platform (error) |
| `SEAL_SYSTEM_WINDOWS` | 2 | `_WIN32` is defined |
| `SEAL_SYSTEM_UNIX_LIKE` | 3 | Linux, FreeBSD, macOS, Emscripten |

The current platform is stored in the `SEAL_SYSTEM` macro:

```
#if defined(_WIN32)
#define SEAL_SYSTEM SEAL_SYSTEM_WINDOWS
#elif defined(__linux__) || defined(__FreeBSD__) || defined(EMSCRIPTEN) || (defined(__APPLE__) && defined(__MACH__))
#define SEAL_SYSTEM SEAL_SYSTEM_UNIX_LIKE
#else
#define SEAL_SYSTEM SEAL_SYSTEM_OTHER
#error "Unsupported system"
#endif
```

**Sources:** [native/src/seal/util/defines.h L73-L85](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/defines.h#L73-L85)

### Compiler Detection Macros

SEAL supports three compilers and detects them using predefined compiler macros:

| Macro | Value | Detection Condition | Minimum Version |
| --- | --- | --- | --- |
| `SEAL_COMPILER_MSVC` | 1 | `_MSC_VER` defined | VS 2017 15.3 (`_MSC_VER >= 1911`) |
| `SEAL_COMPILER_CLANG` | 2 | `__clang__` defined | Clang 5 |
| `SEAL_COMPILER_GCC` | 3 | `__GNUC__` without `__clang__` | GCC 6 |

The current compiler is stored in the `SEAL_COMPILER` macro:

```
#if defined(_MSC_VER)
#define SEAL_COMPILER SEAL_COMPILER_MSVC
#elif defined(__clang__)
#define SEAL_COMPILER SEAL_COMPILER_CLANG
#elif defined(__GNUC__) && !defined(__clang__)
#define SEAL_COMPILER SEAL_COMPILER_GCC
#else
#error "Unsupported compiler"
#endif
```

After detection, compiler-specific header files are included to apply appropriate configurations.

**Sources:** [native/src/seal/util/defines.h L87-L109](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/defines.h#L87-L109)

 [native/src/seal/util/msvc.h L8-L11](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/msvc.h#L8-L11)

 [native/src/seal/util/gcc.h L8-L11](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/gcc.h#L8-L11)

 [native/src/seal/util/clang.h L8-L11](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/clang.h#L8-L11)

---

## C++17 Feature Flags

### CMake C++ Standard Selection

The `SEAL_USE_CXX17` CMake option (default: `ON`) controls whether SEAL is compiled with C++17 or C++14 compatibility:

```
# [option] SEAL_USE_CXX17 (default: ON)
# Use C++17, use C++14 otherwise.
set(SEAL_USE_CXX17_OPTION_STR "Use C++17")
option(SEAL_USE_CXX17 ${SEAL_USE_CXX17_OPTION_STR} ON)
```

The `EnableCXX17.cmake` module tests for C++17 support and sets feature flags accordingly.

**Sources:** [CMakeLists.txt L61-L68](https://github.com/pfsongzw/SEAL/blob/c9c807c3/CMakeLists.txt#L61-L68)

### C++17 Feature Macros

When C++17 is enabled, the following preprocessor macros are defined to enable modern C++ features:

| Macro | Feature | Usage |
| --- | --- | --- |
| `SEAL_USE_STD_BYTE` | `std::byte` | Uses standard byte type instead of custom `seal_byte` enum |
| `SEAL_USE_ALIGNED_ALLOC` | Aligned allocation | Enables 64-byte aligned memory allocation |
| `SEAL_USE_IF_CONSTEXPR` | `if constexpr` | Compile-time conditional branching |
| `SEAL_USE_MAYBE_UNUSED` | `[[maybe_unused]]` | Suppresses unused variable warnings |
| `SEAL_USE_NODISCARD` | `[[nodiscard]]` | Warns on discarded return values |
| `SEAL_USE_STD_FOR_EACH_N` | `std::for_each_n` | Uses standard algorithm instead of custom implementation |

These macros are defined in `config.h` and conditionally refined in compiler-specific headers based on language standard version:

```
// MSVC example
#if (_MSVC_LANG >= 201703L)
#define SEAL_USE_IF_CONSTEXPR
#define SEAL_USE_MAYBE_UNUSED
#define SEAL_USE_NODISCARD
#endif
```

**Sources:** [native/src/seal/util/config.h.in

14-21](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/config.h.in#L14-L21)

 [native/src/seal/util/msvc.h L22-L53](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/msvc.h#L22-L53)

 [native/src/seal/util/defines.h L140-L158](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/defines.h#L140-L158)

### Conditional Compilation Patterns

Code throughout SEAL uses these macros for portable conditional compilation:

```
// Example from defines.h
#ifdef SEAL_USE_IF_CONSTEXPR
#define SEAL_IF_CONSTEXPR if constexpr
#else
#define SEAL_IF_CONSTEXPR if
#endif

#ifdef SEAL_USE_NODISCARD
#define SEAL_NODISCARD [[nodiscard]]
#else
#define SEAL_NODISCARD
#endif
```

**Sources:** [native/src/seal/util/defines.h L140-L158](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/defines.h#L140-L158)

---

## Compiler-Specific Intrinsics

### Intrinsics Detection and Configuration

The `SEAL_USE_INTRIN` option (default: `ON`) enables compiler intrinsics for optimized low-level operations. CMake detects available intrinsics using `CheckCXXIntrinsicsHeader.cmake` and `CheckCXXIntrinsicsSpecific.cmake` modules.

```mermaid
flowchart TD

subgraph Generic_Fallbacks ["Generic Fallbacks"]
end

subgraph GCCClang_Intrinsics ["GCC/Clang Intrinsics"]
end

subgraph MSVC_Intrinsics ["MSVC Intrinsics"]
end

subgraph CMake_Detection ["CMake Detection"]
end

CMAKE_INTRIN["SEAL_USE_INTRIN Option"]
CHECK_HEADER["CheckCXXIntrinsicsHeader.cmake"]
CHECK_SPECIFIC["CheckCXXIntrinsicsSpecific.cmake"]
UMUL128["SEAL_USE__UMUL12864×64→128 bit multiply"]
BITSCAN["SEAL_USE__BITSCANREVERSE64Find MSB"]
ADDCARRY_MSVC["SEAL_USE__ADDCARRY_U64Add with carry"]
SUBBORROW_MSVC["SEAL_USE__SUBBORROW_U64Subtract with borrow"]
INT128["SEAL_USE___INT128128-bit integer type"]
BUILTIN_CLZ["SEAL_USE___BUILTIN_CLZLLCount leading zeros"]
ADDCARRY_GCC["SEAL_USE__ADDCARRY_U64Add with carry"]
SUBBORROW_GCC["SEAL_USE__SUBBORROW_U64Subtract with borrow"]
FALLBACK_MULTIPLY["multiply_uint64_generic"]
FALLBACK_MSB["get_msb_index_generic"]
FALLBACK_ADD["add_uint64_generic"]
FALLBACK_SUB["sub_uint64_generic"]
```

**Intrinsics Detection Flow:** CMake tests for intrinsics availability, defines macros for available intrinsics, and SEAL falls back to generic implementations when intrinsics are unavailable.

**Sources:** [CMakeLists.txt L275-L332](https://github.com/pfsongzw/SEAL/blob/c9c807c3/CMakeLists.txt#L275-L332)

 [native/src/seal/util/defines.h L192-L216](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/defines.h#L192-L216)

### MSVC-Specific Intrinsics

On MSVC for x64 platforms, the following intrinsics are available when enabled:

```
// msvc.h
#ifdef SEAL_USE__UMUL128
#pragma intrinsic(_umul128)
#define SEAL_MULTIPLY_UINT64(operand1, operand2, result128) \
    result128[0] = _umul128(operand1, operand2, result128 + 1);
#endif

#ifdef SEAL_USE__BITSCANREVERSE64
#pragma intrinsic(_BitScanReverse64)
#define SEAL_MSB_INDEX_UINT64(result, value) \
    _BitScanReverse64(result, value)
#endif

#ifdef SEAL_USE__ADDCARRY_U64
#pragma intrinsic(_addcarry_u64)
#define SEAL_ADD_CARRY_UINT64(operand1, operand2, carry, result) \
    _addcarry_u64(carry, operand1, operand2, result)
#endif
```

**Sources:** [native/src/seal/util/msvc.h L60-L87](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/msvc.h#L60-L87)

 [CMakeLists.txt L290-L303](https://github.com/pfsongzw/SEAL/blob/c9c807c3/CMakeLists.txt#L290-L303)

### GCC/Clang-Specific Intrinsics

On GCC and Clang, `__int128` support enables efficient 128-bit arithmetic:

```
// gcc.h / clang.h
#ifdef SEAL_USE___INT128
__extension__ typedef __int128 int128_t;
__extension__ typedef unsigned __int128 uint128_t;

#define SEAL_MULTIPLY_UINT64_HW64(operand1, operand2, hw64) \
    do { \
        *hw64 = static_cast<unsigned long long>( \
            ((static_cast<uint128_t>(operand1) * static_cast<uint128_t>(operand2)) >> 64)); \
    } while (false);

#define SEAL_MULTIPLY_UINT64(operand1, operand2, result128) \
    do { \
        uint128_t product = static_cast<uint128_t>(operand1) * operand2; \
        result128[0] = static_cast<unsigned long long>(product); \
        result128[1] = static_cast<unsigned long long>(product >> 64); \
    } while (false)
#endif
```

The `__builtin_clzll` intrinsic provides fast bit scanning:

```
#ifdef SEAL_USE___BUILTIN_CLZLL
#define SEAL_MSB_INDEX_UINT64(result, value) { \
    *result = 63UL - static_cast<unsigned long>(__builtin_clzll(value)); \
}
#endif
```

**Sources:** [native/src/seal/util/gcc.h L46-L76](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/gcc.h#L46-L76)

 [native/src/seal/util/clang.h L40-L70](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/clang.h#L40-L70)

 [CMakeLists.txt L305-L317](https://github.com/pfsongzw/SEAL/blob/c9c807c3/CMakeLists.txt#L305-L317)

### Intrinsics Usage in Arithmetic

Low-level arithmetic operations throughout SEAL use these intrinsics via unified macros:

| Operation | Macro | Intrinsic (if available) | Generic Fallback |
| --- | --- | --- | --- |
| Add with carry | `SEAL_ADD_CARRY_UINT64` | `_addcarry_u64` | `add_uint64_generic` |
| Subtract with borrow | `SEAL_SUB_BORROW_UINT64` | `_subborrow_u64` | `sub_uint64_generic` |
| 64×64→128 multiply | `SEAL_MULTIPLY_UINT64` | `_umul128` or `__int128` | `multiply_uint64_generic` |
| Divide 128÷64 | `SEAL_DIVIDE_UINT128_UINT64` | `__int128` | `divide_uint128_uint64_inplace_generic` |
| High 64 bits of multiply | `SEAL_MULTIPLY_UINT64_HW64` | `_umul128` or `__int128` | `multiply_uint64_hw64_generic` |
| Find MSB index | `SEAL_MSB_INDEX_UINT64` | `_BitScanReverse64` or `__builtin_clzll` | `get_msb_index_generic` |

**Sources:** [native/src/seal/util/defines.h L192-L216](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/defines.h#L192-L216)

 [native/src/seal/util/uintarith.cpp L17-L102](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/uintarith.cpp#L17-L102)

---

## Memory Allocation Strategies

### Aligned Memory Allocation

The `SEAL_USE_ALIGNED_ALLOC` option (dependent on C++17 and non-Android platforms) enables 64-byte aligned memory allocation for improved cache performance:

```
# CMake configuration
cmake_dependent_option(SEAL_USE_ALIGNED_ALLOC 
    ${SEAL_USE_ALIGNED_ALLOC_OPTION_STR} ON 
    "SEAL_USE_CXX17;NOT ANDROID_ABI" OFF)
```

When enabled, platform-specific aligned allocation functions are used:

**MSVC Implementation:**

```
#ifdef SEAL_USE_ALIGNED_ALLOC
#define SEAL_MALLOC(size) static_cast<seal_byte *>(_aligned_malloc((size), 64))
#define SEAL_FREE(ptr) _aligned_free(ptr)
#endif
```

**GCC/Clang Implementation:**

```
#ifdef SEAL_USE_ALIGNED_ALLOC
#include <cstdlib>
#define SEAL_MALLOC(size) \
    static_cast<seal_byte *>((((size)&63) == 0) ? ::aligned_alloc(64, (size)) : std::malloc((size)))
#define SEAL_FREE(ptr) std::free(ptr)
#endif
```

**Fallback Implementation:**

```
#ifndef SEAL_MALLOC
#define SEAL_MALLOC(size) (new seal_byte[size])
#endif

#ifndef SEAL_FREE
#define SEAL_FREE(ptr) (delete[] ptr)
#endif
```

**Sources:** [CMakeLists.txt L362-L371](https://github.com/pfsongzw/SEAL/blob/c9c807c3/CMakeLists.txt#L362-L371)

 [native/src/seal/util/msvc.h L55-L58](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/msvc.h#L55-L58)

 [native/src/seal/util/gcc.h L22-L27](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/gcc.h#L22-L27)

 [native/src/seal/util/clang.h L16-L21](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/clang.h#L16-L21)

 [native/src/seal/util/defines.h L168-L179](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/defines.h#L168-L179)

### Memory Pool Usage

The memory pool system uses `SEAL_MALLOC` and `SEAL_FREE` for all allocations:

```
// From mempool.cpp
new_alloc.data_ptr = SEAL_MALLOC(mul_safe(MemoryPool::first_alloc_count, item_byte_count_));
// ...
SEAL_FREE(alloc.data_ptr);
```

**Sources:** [native/src/seal/util/mempool.cpp L43-L102](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/mempool.cpp#L43-L102)

---

## Security-Related Options

### Transparent Ciphertext Handling

The `SEAL_THROW_ON_TRANSPARENT_CIPHERTEXT` option (default: `ON`) causes SEAL to throw an exception when the `Evaluator` produces a transparent (effectively zero) ciphertext, which can indicate parameter misconfiguration or security issues:

```
set(SEAL_THROW_ON_TRANSPARENT_CIPHERTEXT_STR 
    "Throw an exception when Evaluator outputs a transparent ciphertext")
option(SEAL_THROW_ON_TRANSPARENT_CIPHERTEXT 
    ${SEAL_THROW_ON_TRANSPARENT_CIPHERTEXT_STR} ON)
```

**Sources:** [CMakeLists.txt L246-L250](https://github.com/pfsongzw/SEAL/blob/c9c807c3/CMakeLists.txt#L246-L250)

### Noise Distribution Selection

The `SEAL_USE_GAUSSIAN_NOISE` option (default: `OFF`) controls whether error sampling uses a rounded Gaussian distribution or a Centered Binomial Distribution (CBD):

```
set(SEAL_USE_GAUSSIAN_NOISE_STR 
    "Use a rounded Gaussian distribution for noise sampling instead of a Centered Binomial Distribution")
option(SEAL_USE_GAUSSIAN_NOISE ${SEAL_USE_GAUSSIAN_NOISE_STR} OFF)
```

The selected sampler is defined via macro:

```
#ifdef SEAL_USE_GAUSSIAN_NOISE
#define SEAL_NOISE_SAMPLER sample_poly_normal
#else
#define SEAL_NOISE_SAMPLER sample_poly_cbd
#endif
```

CBD is the default because it provides constant-time sampling and is used by many NIST PQC finalists.

**Sources:** [CMakeLists.txt L252-L257](https://github.com/pfsongzw/SEAL/blob/c9c807c3/CMakeLists.txt#L252-L257)

 [native/src/seal/util/defines.h L184-L189](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/defines.h#L184-L189)

### Constant-Time Conditional Move

The `SEAL_AVOID_BRANCHING` option (default: `OFF`) forces constant-time execution for critical conditional operations to prevent timing side-channels:

```
set(SEAL_AVOID_BRANCHING_STR "Use an always branching-free conditional move")
option(SEAL_AVOID_BRANCHING ${SEAL_AVOID_BRANCHING_STR} OFF)
```

When enabled, conditional selection uses bitwise operations instead of branches:

```
#ifndef SEAL_AVOID_BRANCHING
#define SEAL_COND_SELECT(cond, if_true, if_false) (cond ? if_true : if_false)
#else
#define SEAL_COND_SELECT(cond, if_true, if_false) \
    ((if_false) ^ ((~static_cast<uint64_t>(cond) + 1) & ((if_true) ^ (if_false))))
#endif
```

**Sources:** [CMakeLists.txt L268-L273](https://github.com/pfsongzw/SEAL/blob/c9c807c3/CMakeLists.txt#L268-L273)

 [native/src/seal/util/defines.h L288-L293](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/defines.h#L288-L293)

### Secure Memory Zeroing

SEAL provides multiple methods for securely zeroing sensitive memory, with automatic detection and fallback:

```
set(SEAL_USE_MEMSET_S_OPTION_STR "Use memset_s")
option(SEAL_USE_MEMSET_S ${SEAL_USE_MEMSET_S_OPTION_STR} ON)

set(SEAL_USE_EXPLICIT_BZERO_OPTION_STR "Use explicit_bzero")
option(SEAL_USE_EXPLICIT_BZERO ${SEAL_USE_EXPLICIT_BZERO_OPTION_STR} ON)

set(SEAL_USE_EXPLICIT_MEMSET_OPTION_STR "Use explicit_memset")
option(SEAL_USE_EXPLICIT_MEMSET ${SEAL_USE_EXPLICIT_MEMSET_OPTION_STR} ON)
```

The `seal_memzero` function uses the best available method for each platform:

```
void seal_memzero(void *data, size_t size)
{
#if (SEAL_SYSTEM == SEAL_SYSTEM_WINDOWS)
    SecureZeroMemory(data, size);
#elif defined(SEAL_USE_MEMSET_S)
    if (size > 0U && memset_s(data, static_cast<rsize_t>(size), 0, static_cast<rsize_t>(size)) != 0)
        throw runtime_error("error calling memset_s");
#elif defined(SEAL_USE_EXPLICIT_BZERO)
    explicit_bzero(data, size);
#elif defined(SEAL_USE_EXPLICIT_MEMSET)
    explicit_memset(data, 0, size);
#else
    volatile seal_byte *data_ptr = reinterpret_cast<seal_byte *>(data);
    while (size--)
        *data_ptr++ = seal_byte{};
#endif
}
```

**Sources:** [CMakeLists.txt L334-L360](https://github.com/pfsongzw/SEAL/blob/c9c807c3/CMakeLists.txt#L334-L360)

 [native/src/seal/util/common.cpp L21-L41](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/common.cpp#L21-L41)

### MSVC Security Mitigations

The `SEAL_SECURE_COMPILE_OPTIONS` option (default: `OFF`, MSVC only) enables Control Flow Guard and Spectre mitigations:

```
set(SEAL_SECURE_COMPILE_OPTIONS_OPTIONS_STR 
    "Enable Control Flow Guard and Spectre mitigations (MSVC only)")
option(SEAL_SECURE_COMPILE_OPTIONS ${SEAL_SECURE_COMPILE_OPTIONS_OPTIONS_STR} OFF)
```

**Sources:** [CMakeLists.txt L70-L73](https://github.com/pfsongzw/SEAL/blob/c9c807c3/CMakeLists.txt#L70-L73)

 [CMakeLists.txt L439-L442](https://github.com/pfsongzw/SEAL/blob/c9c807c3/CMakeLists.txt#L439-L442)

---

## PRNG Configuration

The default Pseudo-Random Number Generator can be configured at build time:

```
set(SEAL_DEFAULT_PRNG_STR "Choose the default PRNG")
set(SEAL_DEFAULT_PRNG "Blake2xb" CACHE STRING ${SEAL_DEFAULT_PRNG_STR} FORCE)
set_property(CACHE SEAL_DEFAULT_PRNG PROPERTY STRINGS "Blake2xb" "Shake256")
```

The selected PRNG factory is defined via macro:

```
#define SEAL_DEFAULT_PRNG_FACTORY SEAL_JOIN(SEAL_DEFAULT_PRNG, PRNGFactory)
```

Blake2xb is the default due to better performance, while Shake256 (FIPS-202) is available as an alternative.

**Sources:** [CMakeLists.txt L259-L266](https://github.com/pfsongzw/SEAL/blob/c9c807c3/CMakeLists.txt#L259-L266)

 [native/src/seal/util/defines.h

182](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/defines.h#L182-L182)

---

## Configuration Header Generation

### Template to Generated Header

CMake processes `config.h.in` to generate `config.h` with all build-time decisions:

```
# Create the config file
configure_file(${SEAL_CONFIG_H_IN_FILENAME} ${SEAL_CONFIG_H_FILENAME})
```

**Template Structure (`config.h.in`):**

```
#define SEAL_VERSION "@SEAL_VERSION@"
#define SEAL_VERSION_MAJOR @SEAL_VERSION_MAJOR@
#define SEAL_VERSION_MINOR @SEAL_VERSION_MINOR@
#define SEAL_VERSION_PATCH @SEAL_VERSION_PATCH@

#cmakedefine SEAL_DEBUG
#cmakedefine SEAL_USE_STD_BYTE
#cmakedefine SEAL_USE_ALIGNED_ALLOC
#cmakedefine SEAL_THROW_ON_TRANSPARENT_CIPHERTEXT
#cmakedefine SEAL_USE_GAUSSIAN_NOISE
#cmakedefine SEAL_DEFAULT_PRNG @SEAL_DEFAULT_PRNG@
// ... additional options
```

Each `#cmakedefine` becomes either a `#define` (if the CMake variable is ON) or a comment (if OFF).

**Sources:** [CMakeLists.txt L377-L381](https://github.com/pfsongzw/SEAL/blob/c9c807c3/CMakeLists.txt#L377-L381)

 [native/src/seal/util/config.h.in

1-48](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/config.h.in#L1-L48)

### Build-Time Constants

The generated `config.h` also includes important build-time constants from `defines.h`:

| Constant | Value | Purpose |
| --- | --- | --- |
| `SEAL_MOD_BIT_COUNT_MAX` | 61 | Maximum bits in any coefficient modulus prime |
| `SEAL_MOD_BIT_COUNT_MIN` | 2 | Minimum bits in any coefficient modulus prime |
| `SEAL_USER_MOD_BIT_COUNT_MAX` | 60 | Maximum bits in user-defined modulus |
| `SEAL_COEFF_MOD_COUNT_MAX` | 256 | Maximum number of coefficient modulus primes |
| `SEAL_POLY_MOD_DEGREE_MAX` | 131072 | Maximum polynomial modulus degree |
| `SEAL_POLY_MOD_DEGREE_MIN` | 2 | Minimum polynomial modulus degree |
| `SEAL_CIPHERTEXT_SIZE_MAX` | 16 | Maximum ciphertext size |

**Sources:** [native/src/seal/util/defines.h L32-L60](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/defines.h#L32-L60)

---

## C++14 Compliance Patterns

SEAL maintains backward compatibility with C++14 by providing fallback implementations when C++17 features are unavailable:

### Constexpr Static Member Externalization

C++14 requires external definitions for `static constexpr` member variables:

```
// From galois.cpp
// Required for C++14 compliance: static constexpr member variables are not 
// necessarily inlined so need to ensure symbol is created.
constexpr uint32_t GaloisTool::generator_;
```

Similar patterns appear in `mempool.cpp`, `croots.cpp`, and `hash.cpp`.

**Sources:** [native/src/seal/util/galois.cpp L14-L16](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/galois.cpp#L14-L16)

 [native/src/seal/util/mempool.cpp L17-L27](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/mempool.cpp#L17-L27)

 [native/src/seal/util/croots.cpp L12-L15](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/croots.cpp#L12-L15)

 [native/src/seal/util/hash.cpp L12-L22](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/hash.cpp#L12-L22)

### Maybe Unused Attribute Handling

When `[[maybe_unused]]` is unavailable, SEAL disables compiler warnings for specific parameters:

```
#ifndef SEAL_USE_MAYBE_UNUSED
#if (SEAL_COMPILER == SEAL_COMPILER_GCC)
#pragma GCC diagnostic push
#pragma GCC diagnostic ignored "-Wunused-parameter"
#elif (SEAL_COMPILER == SEAL_COMPILER_CLANG)
#pragma clang diagnostic push
#pragma clang diagnostic ignored "-Wunused-parameter"
#endif
#endif

SEAL_NODISCARD inline bool is_bit_set_uint(
    const std::uint64_t *value, std::size_t uint64_count SEAL_MAYBE_UNUSED, int bit_index)
{
    // ... function body
}

#ifndef SEAL_USE_MAYBE_UNUSED
#if (SEAL_COMPILER == SEAL_COMPILER_GCC)
#pragma GCC diagnostic pop
#elif (SEAL_COMPILER == SEAL_COMPILER_CLANG)
#pragma clang diagnostic pop
#endif
#endif
```

**Sources:** [native/src/seal/util/uintcore.h L174-L233](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/uintcore.h#L174-L233)

---

## CMake Build Configuration Summary

### Essential CMake Options

| Option | Default | Purpose |
| --- | --- | --- |
| `CMAKE_BUILD_TYPE` | Release | Build mode (Release/Debug/RelWithDebInfo/MinSizeRel) |
| `SEAL_USE_CXX17` | ON | Enable C++17 features |
| `SEAL_USE_INTRIN` | ON | Enable compiler intrinsics |
| `SEAL_USE_ALIGNED_ALLOC` | ON (if C++17) | Use 64-byte aligned allocation |
| `SEAL_BUILD_DEPS` | ON | Auto-download and build dependencies |
| `BUILD_SHARED_LIBS` | OFF | Build shared library (static otherwise) |

### Security and Behavior Options

| Option | Default | Purpose |
| --- | --- | --- |
| `SEAL_THROW_ON_TRANSPARENT_CIPHERTEXT` | ON | Throw on transparent ciphertext detection |
| `SEAL_USE_GAUSSIAN_NOISE` | OFF | Use Gaussian noise (default: CBD) |
| `SEAL_DEFAULT_PRNG` | Blake2xb | Default PRNG (Blake2xb or Shake256) |
| `SEAL_AVOID_BRANCHING` | OFF | Force constant-time operations |
| `SEAL_SECURE_COMPILE_OPTIONS` | OFF | Enable MSVC security mitigations |

**Sources:** [CMakeLists.txt L14-L273](https://github.com/pfsongzw/SEAL/blob/c9c807c3/CMakeLists.txt#L14-L273)

 [README.md L414-L432](https://github.com/pfsongzw/SEAL/blob/c9c807c3/README.md#L414-L432)

---

## Cross-Platform Build Examples

### Linux/macOS with Intrinsics and C++17

```
cmake -S . -B build \
  -DCMAKE_BUILD_TYPE=Release \
  -DSEAL_USE_CXX17=ON \
  -DSEAL_USE_INTRIN=ON \
  -DSEAL_USE_ALIGNED_ALLOC=ON
cmake --build build
```

### Windows MSVC with Security Features

```
cmake -S . -B build -G "Visual Studio 17 2022" -A x64 `
  -DCMAKE_BUILD_TYPE=Release `
  -DSEAL_SECURE_COMPILE_OPTIONS=ON
cmake --build build --config Release
```

### Constant-Time Build for Security-Critical Applications

```
cmake -S . -B build \
  -DCMAKE_BUILD_TYPE=Release \
  -DSEAL_AVOID_BRANCHING=ON \
  -DSEAL_USE_GAUSSIAN_NOISE=OFF \
  -DSEAL_THROW_ON_TRANSPARENT_CIPHERTEXT=ON
cmake --build build
```

**Sources:** [README.md L258-L315](https://github.com/pfsongzw/SEAL/blob/c9c807c3/README.md#L258-L315)

 [CMakeLists.txt L14-L442](https://github.com/pfsongzw/SEAL/blob/c9c807c3/CMakeLists.txt#L14-L442)