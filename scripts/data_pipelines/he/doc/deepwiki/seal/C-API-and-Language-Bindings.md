# C API and Language Bindings

> **Relevant source files**
> * [CHANGES.md](https://github.com/pfsongzw/SEAL/blob/c9c807c3/CHANGES.md)
> * [CMakeLists.txt](https://github.com/pfsongzw/SEAL/blob/c9c807c3/CMakeLists.txt)
> * [NOTICE](https://github.com/pfsongzw/SEAL/blob/c9c807c3/NOTICE)
> * [README.md](https://github.com/pfsongzw/SEAL/blob/c9c807c3/README.md)
> * [native/bench/CMakeLists.txt](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/bench/CMakeLists.txt)
> * [native/examples/4_bgv_basics.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/4_bgv_basics.cpp)
> * [native/examples/8_performance.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/8_performance.cpp)
> * [native/examples/CMakeLists.txt](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/CMakeLists.txt)
> * [native/src/seal/c/modulus.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/c/modulus.cpp)
> * [native/src/seal/c/modulus.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/c/modulus.h)
> * [native/src/seal/memorymanager.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/memorymanager.h)
> * [native/src/seal/util/common.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/common.h)
> * [native/src/seal/util/pointer.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/pointer.h)

## Purpose and Scope

This document describes Microsoft SEAL's C-style export library (`sealc`) and how it enables language bindings for non-C++ languages, particularly .NET. The C API provides a stable, platform-neutral interface that wraps the C++ library, allowing languages with foreign function interfaces (FFI) to interoperate with SEAL.

For information about the core C++ API, see [API Reference](/pfsongzw/SEAL/4-api-reference). For .NET-specific usage patterns, refer to the examples in the `dotnet/` directory.

---

## Architecture Overview

The C API acts as a bridge layer between the C++ core library and language bindings, particularly SEALNet for .NET/C#.

```mermaid
flowchart TD

subgraph C_Core_Layer ["C++ Core Layer"]
end

subgraph C_Export_Layer ["C Export Layer"]
end

subgraph Language_Binding_Layer ["Language Binding Layer"]
end

subgraph Application_Layer ["Application Layer"]
end

CSHARP["C# Applicationusing Microsoft.Research.SEALNet"]
JAVA["Java Application(Potential)"]
PYTHON["Python Application(Potential)"]
SEALNET["SEALNetdotnet/src/*.csP/Invoke Wrappers"]
POTENTIAL["Other LanguageBindings"]
SEALC["libsealc / sealc.dllSEAL_C LibraryC-style Functions"]
MODULUS_H["seal/c/modulus.hModulus_Create1Modulus_Destroy"]
OTHERS["seal/c/*.hOther C API Headers"]
SEAL_CPP["libsealC++ Library"]
MODULUS_CPP["seal/modulus.hModulus class"]
CORE_CLASSES["Other C++ ClassesEncryptor, Evaluator, etc."]

    CSHARP --> SEALNET
    JAVA --> POTENTIAL
    PYTHON --> POTENTIAL
    SEALNET --> SEALC
    POTENTIAL --> SEALC
    OTHERS --> SEALC
```

**Purpose of Each Layer:**

* **C++ Core Layer**: The main SEAL library with full C++ API (`seal::Modulus`, `seal::Encryptor`, etc.)
* **C Export Layer**: C-style wrapper functions using void pointers and error codes for ABI stability
* **Language Binding Layer**: Platform-specific wrappers (e.g., P/Invoke for .NET) that call the C API
* **Application Layer**: End-user applications written in managed languages

**Sources:** [CMakeLists.txt L499-L562](https://github.com/pfsongzw/SEAL/blob/c9c807c3/CMakeLists.txt#L499-L562)

 [native/src/seal/c/modulus.h L1-L58](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/c/modulus.h#L1-L58)

 [README.md L176-L182](https://github.com/pfsongzw/SEAL/blob/c9c807c3/README.md#L176-L182)

---

## C API Design Patterns

The C API follows consistent design patterns to maintain ABI stability and enable cross-language interoperability.

### Function Naming Convention

```mermaid
flowchart TD

PATTERN["ClassName_MethodName"]
EXAMPLE1["Modulus_Create1"]
EXAMPLE2["Modulus_Destroy"]
EXAMPLE3["CoeffModulus_BFVDefault"]

    PATTERN --> EXAMPLE1
    PATTERN --> EXAMPLE2
    PATTERN --> EXAMPLE3
```

All C API functions follow the format `ClassName_MethodName`, where:

* Static methods use the class name directly (e.g., `CoeffModulus_BFVDefault`)
* Instance methods require a `thisptr` parameter (e.g., `Modulus_IsZero`)
* Constructors are named `ClassName_CreateN` where N is an overload index
* Destructors are named `ClassName_Destroy`

### Object Lifetime Management Pattern

```mermaid
flowchart TD

CREATE["Modulus_Create1(value, **small_modulus)"]
CPP_NEW["new Modulus(value)"]
VOID_PTR["void* pointer returnedto caller"]
USE["Modulus_Value(thisptr, *value)"]
FROMVOID["FromVoid<Modulus>(thisptr)"]
CPP_OPS["C++ operations onModulus object"]
DESTROY["Modulus_Destroy(thisptr)"]
CPP_DELETE["delete object"]

    USE --> FROMVOID
```

**Object Lifecycle:**

1. **Creation**: `ClassName_CreateN` allocates a C++ object on the heap and returns `void*`
2. **Usage**: All methods accept `void* thisptr` as the first parameter
3. **Conversion**: Internal helper `FromVoid<T>()` casts void pointer back to typed pointer
4. **Destruction**: `ClassName_Destroy` deletes the C++ object

**Sources:** [native/src/seal/c/modulus.cpp L19-L52](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/c/modulus.cpp#L19-L52)

### Error Handling Pattern

The C API converts C++ exceptions to HRESULT-style error codes:

| Error Code | Meaning | C++ Exception |
| --- | --- | --- |
| `S_OK` | Success | No exception |
| `E_POINTER` | Null pointer parameter | N/A (validation) |
| `E_INVALIDARG` | Invalid argument | `std::invalid_argument` |
| `COR_E_INVALIDOPERATION` | Invalid operation state | `std::logic_error` |
| `COR_E_IO` | I/O error during serialization | `std::runtime_error` |

Example from `Modulus_Value`:

```
Function signature:
SEAL_C_FUNC Modulus_Value(void *thisptr, uint64_t *value)

Returns: Error code (SEAL_C_FUNC expands to HRESULT on Windows)
Parameters: thisptr = opaque object pointer, value = output parameter
```

**Sources:** [native/src/seal/c/modulus.cpp L74-L82](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/c/modulus.cpp#L74-L82)

 [native/src/seal/c/modulus.cpp L169-L189](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/c/modulus.cpp#L169-L189)

### Parameter Passing Conventions

```mermaid
flowchart TD

INPUT["Input Parameters"]
OUTPUT["Output Parameters"]
INOUT["In-Out Parameters"]
SCALAR["Scalars: Pass by valueuint64_t value"]
ARRAY["Arrays: Pass pointer + lengthint* bit_sizes, uint64_t length"]
OBJ["Objects: Pass void* pointervoid* thisptr"]
OUT_SCALAR["Scalars: Pass pointeruint64_t* value"]
OUT_ARRAY["Arrays: Pass double-pointer + length ptrvoid** coeffs, uint64_t* length"]
OUT_OBJ["Objects: Pass double-pointervoid** small_modulus"]
INOUT_OBJ["Objects: Pass void* pointerModified in place"]

    INPUT --> SCALAR
    INPUT --> ARRAY
    INPUT --> OBJ
    INOUT --> INOUT
```

**Conventions:**

* Input scalars: pass by value
* Output scalars: pass pointer to receive value
* Input objects: pass `void*` pointer
* Output objects: pass `void**` to receive allocated pointer
* Arrays: pass pointer and length as separate parameters
* Length outputs: use `uint64_t*` to return array lengths

**Sources:** [native/src/seal/c/modulus.h L16-L58](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/c/modulus.h#L16-L58)

---

## Building the C Export Library

### CMake Configuration

The C export library is controlled by the `SEAL_BUILD_SEAL_C` option:

```
cmake -S . -B build -DSEAL_BUILD_SEAL_C=ON
```

Additional build options:

| Option | Values | Description |
| --- | --- | --- |
| `SEAL_BUILD_SEAL_C` | ON / **OFF** | Build the C export library |
| `SEAL_BUILD_STATIC_SEAL_C` | ON / **OFF** | Build static C library instead of shared |
| `BUILD_SHARED_LIBS` | ON / **OFF** | Must be OFF when building SEAL_C |
| `SEAL_BUILD_DEPS` | **ON** / OFF | Must be ON for SEAL_C |

**Requirements for SEAL_C:**

* Must build SEAL as a static library (`BUILD_SHARED_LIBS=OFF`)
* Requires automatic dependency building (`SEAL_BUILD_DEPS=ON`)
* Requires 64-bit platform (`sizeof(size_t) == 8`)

**Sources:** [CMakeLists.txt L503-L562](https://github.com/pfsongzw/SEAL/blob/c9c807c3/CMakeLists.txt#L503-L562)

 [README.md

430](https://github.com/pfsongzw/SEAL/blob/c9c807c3/README.md#L430-L430)

### Build System Integration

```mermaid
flowchart TD

CMAKE_ROOT["CMakeLists.txtRoot Configuration"]
SEAL_STATIC["seal static librarynative/src/seal"]
SEALC_TARGET["sealc library target(shared or static)"]
C_SOURCES["native/src/seal/c/*.cpp, *.h files"]
LINK["target_link_librariessealc PUBLIC seal"]
DOTNET_CONFIG["dotnet/src/SEALNet.csproj.in"]
NUGET_CONFIG["dotnet/nuget/SEALNet.nuspec.in"]
```

Build outputs:

* **Windows**: `build/bin/[Debug|Release]/sealc.dll`
* **Linux**: `build/lib/libsealc.so`
* **macOS**: `build/lib/libsealc.dylib`
* **Static**: `build/lib/libsealc.a` (if `SEAL_BUILD_STATIC_SEAL_C=ON`)

**Sources:** [CMakeLists.txt L539-L562](https://github.com/pfsongzw/SEAL/blob/c9c807c3/CMakeLists.txt#L539-L562)

 [CMakeLists.txt L715-L774](https://github.com/pfsongzw/SEAL/blob/c9c807c3/CMakeLists.txt#L715-L774)

---

## C API Function Reference

### Modulus Functions

The `Modulus` class is wrapped with the following C API functions:

#### Object Lifecycle

| Function | Purpose | Parameters |
| --- | --- | --- |
| `Modulus_Create1` | Create from uint64 value | `uint64_t value, void** small_modulus` |
| `Modulus_Create2` | Copy constructor | `void* copy, void** small_modulus` |
| `Modulus_Destroy` | Destructor | `void* thisptr` |

#### Properties

| Function | Purpose | Parameters |
| --- | --- | --- |
| `Modulus_Value` | Get modulus value | `void* thisptr, uint64_t* value` |
| `Modulus_BitCount` | Get bit count | `void* thisptr, int* bit_count` |
| `Modulus_UInt64Count` | Get uint64 count | `void* thisptr, uint64_t* uint64_count` |
| `Modulus_IsZero` | Check if zero | `void* thisptr, bool* is_zero` |
| `Modulus_IsPrime` | Check if prime | `void* thisptr, bool* is_prime` |
| `Modulus_ConstRatio` | Get Barrett reduction constants | `void* thisptr, uint64_t length, uint64_t ratio[]` |

#### Operations

| Function | Purpose | Parameters |
| --- | --- | --- |
| `Modulus_Set1` | Copy assignment | `void* thisptr, void* assign` |
| `Modulus_Set2` | Value assignment | `void* thisptr, uint64_t value` |
| `Modulus_Equals1` | Compare with modulus | `void* thisptr, void* other, bool* result` |
| `Modulus_Equals2` | Compare with uint64 | `void* thisptr, uint64_t other, bool* result` |
| `Modulus_Reduce` | Reduce value modulo this modulus | `void* thisptr, uint64_t value, uint64_t* result` |

#### Serialization

| Function | Purpose | Parameters |
| --- | --- | --- |
| `Modulus_SaveSize` | Get serialization size | `void* thisptr, uint8_t compr_mode, int64_t* result` |
| `Modulus_Save` | Serialize to buffer | `void* thisptr, uint8_t* outptr, uint64_t size, uint8_t compr_mode, int64_t* out_bytes` |
| `Modulus_Load` | Deserialize from buffer | `void* thisptr, uint8_t* inptr, uint64_t size, int64_t* in_bytes` |

#### Static Methods (CoeffModulus)

| Function | Purpose | Parameters |
| --- | --- | --- |
| `CoeffModulus_MaxBitCount` | Get max bit count for security | `uint64_t poly_modulus_degree, int sec_level, int* bit_count` |
| `CoeffModulus_BFVDefault` | Get default BFV modulus | `uint64_t poly_modulus_degree, int sec_level, uint64_t* length, void** coeffs` |
| `CoeffModulus_Create1` | Create custom modulus | `uint64_t poly_modulus_degree, uint64_t length, int* bit_sizes, void** coeffs` |
| `CoeffModulus_Create2` | Create with plain modulus | `uint64_t poly_modulus_degree, uint64_t length, int* bit_sizes, void* plain_modulus, void** coeffs` |

**Sources:** [native/src/seal/c/modulus.h L16-L58](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/c/modulus.h#L16-L58)

 [native/src/seal/c/modulus.cpp L1-L345](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/c/modulus.cpp#L1-L345)

---

## Creating Language Bindings

### General Approach

To create bindings for a new language:

1. **Use FFI/Foreign Function Interface**: Most languages provide mechanisms to call C functions
2. **Wrap C API calls**: Create language-native classes that call C functions
3. **Manage object lifetimes**: Ensure proper cleanup using language-specific patterns (destructors, finalizers, `using` blocks, etc.)
4. **Convert error codes**: Translate C API error codes to language-native exceptions
5. **Handle parameter marshaling**: Convert between language types and C types

```mermaid
flowchart TD

LANG_CLASS["Language-Native Classe.g., 'Modulus' in C#"]
PTR_FIELD["Private field:IntPtr _handle"]
CTOR["Constructor calls:Modulus_Create1"]
METHOD["Method calls:Modulus_Value with _handle"]
DISPOSE["Dispose/Destructor calls:Modulus_Destroy"]
C_API1["C API:Modulus_Create1"]
C_API2["C API:Modulus_Value"]
C_API3["C API:Modulus_Destroy"]
CPP["C++ SEAL Library"]
```

### Key Considerations

**Memory Management:**

* The C API uses manual memory management (`Create`/`Destroy` pattern)
* Language bindings should wrap this in automatic memory management (RAII, garbage collection, etc.)
* Implement proper cleanup in destructors/finalizers/dispose methods

**Type Marshaling:**

* Convert between language types and C types (e.g., `ulong` ↔ `uint64_t`, `bool` ↔ C `bool`)
* Handle pointer parameters carefully (pass by reference in managed languages)
* Marshal arrays correctly (length + pointer)

**Error Handling:**

* Check C API return codes after every call
* Convert error codes to exceptions with meaningful messages
* Preserve stack traces where possible

**Thread Safety:**

* C API inherits thread safety from C++ library
* Document thread safety guarantees in binding API
* Coordinate with SEAL's memory pool behavior (see [Thread Safety and Multi-threading](/pfsongzw/SEAL/8.2-thread-safety-and-multi-threading))

**Sources:** [native/src/seal/c/modulus.cpp L19-L261](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/c/modulus.cpp#L19-L261)

---

## SEALNet: .NET Language Bindings

SEALNet is the official .NET wrapper for Microsoft SEAL, demonstrating how to build language bindings using the C API.

### SEALNet Architecture

```mermaid
flowchart TD

CSHARP_APP["C# Application Code"]
SEALNET_CLASS["SEALNet Classesdotnet/src/*.cs"]
PINVOKE["P/Invoke Declarations[DllImport('sealc')]"]
SEALC_DLL["sealc.dll / libsealc.soNative Library"]
SEAL_LIB["seal static libraryLinked into sealc"]
```

### P/Invoke Pattern

SEALNet uses P/Invoke (Platform Invoke) to call C API functions. Example pattern:

```
C# wrapper (conceptual):
public class Modulus : IDisposable
{
    private IntPtr handle;

    [DllImport("sealc", ...)]
    private static extern int Modulus_Create1(ulong value, out IntPtr modulus);

    [DllImport("sealc", ...)]
    private static extern int Modulus_Destroy(IntPtr thisptr);

    public Modulus(ulong value)
    {
        int result = Modulus_Create1(value, out handle);
        // Check result and throw if error
    }

    public void Dispose()
    {
        if (handle != IntPtr.Zero)
        {
            Modulus_Destroy(handle);
            handle = IntPtr.Zero;
        }
    }
}
```

**Sources:** [README.md L176-L182](https://github.com/pfsongzw/SEAL/blob/c9c807c3/README.md#L176-L182)

 [CMakeLists.txt L726-L744](https://github.com/pfsongzw/SEAL/blob/c9c807c3/CMakeLists.txt#L726-L744)

### Building SEALNet

SEALNet is built using the .NET SDK:

```
# Configure CMake to generate SEALNet.csproj
cmake -S . -B build -DSEAL_BUILD_SEAL_C=ON

# Build SEALNet (on Windows)
dotnet build build/dotnet/src/SEALNet.csproj

# Build SEALNet (on Unix-like systems)
dotnet build build/dotnet/src/SEALNet.csproj
```

The CMake configuration generates `SEALNet.csproj` from a template, setting the correct path to the `sealc` library.

### NuGet Package

SEALNet is distributed as a multi-platform NuGet package containing:

* Managed assemblies (`Microsoft.Research.SEALNet.dll`)
* Native libraries for each platform:
* Windows x64: `sealc.dll`
* Linux x64: `libsealc.so`
* macOS x64/arm64: `libsealc.dylib`
* Android arm64-v8a/x86_64: `libsealc.so`
* iOS arm64/x86_64: `libsealc.a` (static)

The NuGet package is built from the specification in `dotnet/nuget/SEALNet.nuspec.in`.

**Sources:** [CMakeLists.txt L751-L774](https://github.com/pfsongzw/SEAL/blob/c9c807c3/CMakeLists.txt#L751-L774)

 [README.md L176-L182](https://github.com/pfsongzw/SEAL/blob/c9c807c3/README.md#L176-L182)

### Platform Support

| Platform | Architecture | Native Library | Status |
| --- | --- | --- | --- |
| Windows | x64, x86 | `sealc.dll` | ✓ Supported |
| Linux | x64 | `libsealc.so` | ✓ Supported |
| macOS | x64, arm64 | `libsealc.dylib` | ✓ Supported |
| Android | arm64-v8a, x86_64 | `libsealc.so` | ✓ Supported |
| iOS | arm64, x86_64 | `libsealc.a` (static) | ✓ Supported |

**Note:** Only 64-bit platforms are supported due to SEAL_C's requirement that `sizeof(size_t) == 8`.

**Sources:** [CMakeLists.txt L514-L524](https://github.com/pfsongzw/SEAL/blob/c9c807c3/CMakeLists.txt#L514-L524)

 [README.md L181-L182](https://github.com/pfsongzw/SEAL/blob/c9c807c3/README.md#L181-L182)

---

## Implementation Details

### Helper Utilities

The C API implementation uses several helper utilities defined in `seal/c/utilities.h`:

**Type Conversion:**

* `FromVoid<T>(void* ptr)`: Safely casts `void*` back to typed pointer
* `ToVoid<T>(T* ptr)`: Converts typed pointer to `void*`

**Error Checking:**

* `IfNullRet(ptr, error_code)`: Macro that returns error code if pointer is null

**Array Building:**

* `BuildModulusPointers()`: Converts `std::vector<Modulus>` to array of `void*` pointers
* Other helpers for marshaling collections between C++ and C

### Error Code Mapping

```mermaid
flowchart TD

subgraph C_API_Error_Codes ["C API Error Codes"]
end

subgraph C_Exceptions ["C++ Exceptions"]
end

INVALID["std::invalid_argument"]
LOGIC["std::logic_error"]
RUNTIME["std::runtime_error"]
E_INVALIDARG["E_INVALIDARG0x80070057"]
COR_E_INVALIDOP["COR_E_INVALIDOPERATION0x80131509"]
COR_E_IO["COR_E_IO0x80131620"]
```

The error codes follow Windows HRESULT conventions for compatibility with .NET's `Marshal.ThrowExceptionForHR()`.

**Sources:** [native/src/seal/c/modulus.cpp L29-L32](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/c/modulus.cpp#L29-L32)

 [native/src/seal/c/modulus.cpp L183-L189](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/c/modulus.cpp#L183-L189)

### C API Coverage

The C API covers all major SEAL functionality:

* Parameter configuration (`EncryptionParameters`, `SEALContext`)
* Key generation (`KeyGenerator`, all key types)
* Encryption/Decryption (`Encryptor`, `Decryptor`)
* Evaluation operations (`Evaluator`)
* Encoding (`BatchEncoder`, `CKKSEncoder`)
* Serialization (all serializable objects)
* Utility types (`Modulus`, `Plaintext`, `Ciphertext`)

Each C++ class in the public API has a corresponding set of C functions following the patterns described above.

**Sources:** [native/src/seal/c/modulus.h L1-L58](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/c/modulus.h#L1-L58)

 [CMakeLists.txt

546](https://github.com/pfsongzw/SEAL/blob/c9c807c3/CMakeLists.txt#L546-L546)