# Language Bindings

> **Relevant source files**
> * [tfhe/c_api_tests/test_high_level_integers.c](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/c_api_tests/test_high_level_integers.c)
> * [tfhe/src/c_api/high_level_api/booleans.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/c_api/high_level_api/booleans.rs)
> * [tfhe/src/c_api/high_level_api/integers.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/c_api/high_level_api/integers.rs)
> * [tfhe/src/c_api/high_level_api/mod.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/c_api/high_level_api/mod.rs)
> * [tfhe/src/c_api/high_level_api/utils.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/c_api/high_level_api/utils.rs)
> * [tfhe/src/high_level_api/integers/mod.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/high_level_api/integers/mod.rs)
> * [tfhe/src/high_level_api/integers/signed/mod.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/high_level_api/integers/signed/mod.rs)
> * [tfhe/src/high_level_api/integers/signed/static_.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/high_level_api/integers/signed/static_.rs)
> * [tfhe/src/high_level_api/integers/unsigned/mod.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/high_level_api/integers/unsigned/mod.rs)
> * [tfhe/src/high_level_api/integers/unsigned/static_.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/high_level_api/integers/unsigned/static_.rs)
> * [tfhe/src/high_level_api/mod.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/high_level_api/mod.rs)

## Purpose and Scope

This document covers the external language bindings that enable non-Rust applications to use tfhe-rs functionality. The bindings provide access to the high-level FHE operations through C APIs, WebAssembly interfaces, and JavaScript wrappers.

For information about the underlying Rust high-level APIs that these bindings expose, see [High-Level APIs](/zama-ai/tfhe-rs/2-high-level-apis). For details about the core cryptographic operations, see [Core Cryptography](/zama-ai/tfhe-rs/3-core-cryptography).

## Architecture Overview

The language bindings form a layered architecture that exposes tfhe-rs functionality to multiple target languages and environments:

```mermaid
flowchart TD

subgraph Target_Applications ["Target Applications"]
end

subgraph Language_Bindings_Layer ["Language Bindings Layer"]
end

subgraph Core_Rust_Library ["Core Rust Library"]
end

CORE["tfhe-rs Core"]
HLAPI["High-Level APIFheUint/FheInt/FheBool"]
CAPI["C API Bindingsc_api::high_level_api"]
WASMAPI["WebAssembly API"]
JSAPI["JavaScript API"]
CAPP["C/C++ Applications"]
WEBAPP["Web Applications"]
NODEJS["Node.js Applications"]
NATIVE["Native Applications"]

    CORE --> HLAPI
    HLAPI --> CAPI
    HLAPI --> WASMAPI
    WASMAPI --> JSAPI
    CAPI --> CAPP
    CAPI --> NATIVE
    WASMAPI --> WEBAPP
    JSAPI --> NODEJS
```

Sources: [tfhe/src/c_api/high_level_api/mod.rs L1-L23](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/c_api/high_level_api/mod.rs#L1-L23)

 [tfhe/src/high_level_api/mod.rs L1-L273](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/high_level_api/mod.rs#L1-L273)

## C API Implementation

### Type System and Wrapper Architecture

The C API uses opaque wrapper types to encapsulate Rust FHE types, providing memory safety and ABI stability:

```mermaid
flowchart TD

subgraph C_Functions ["C Functions"]
end

subgraph C_API_Wrapper_Types ["C API Wrapper Types"]
end

subgraph Rust_Types ["Rust Types"]
end

RUSTBOOL["crate::high_level_api::FheBool"]
RUSTUINT8["crate::high_level_api::FheUint8"]
RUSTINT8["crate::high_level_api::FheInt8"]
CBOOL["FheBool"]
CUINT8["FheUint8"]
CINT8["FheInt8"]
CADD["fhe_uint8_add"]
CDECRYPT["fhe_uint8_decrypt"]
CDESTROY["fhe_uint8_destroy"]

    RUSTBOOL --> CBOOL
    RUSTUINT8 --> CUINT8
    RUSTINT8 --> CINT8
    CUINT8 --> CADD
    CUINT8 --> CDECRYPT
    CUINT8 --> CDESTROY
```

The wrapper types are defined as opaque structs containing the Rust types:

* `FheBool(pub(in crate::c_api) crate::high_level_api::FheBool)`
* `FheUint8(pub(in crate::c_api) crate::high_level_api::FheUint8)`
* Similar patterns for all integer types from 2 to 2048 bits

Sources: [tfhe/src/c_api/high_level_api/booleans.rs

5](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/c_api/high_level_api/booleans.rs#L5-L5)

 [tfhe/src/c_api/high_level_api/integers.rs

313](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/c_api/high_level_api/integers.rs#L313-L313)

### Code Generation System

The C API uses an extensive macro system to generate consistent bindings across all FHE types:

```mermaid
flowchart TD

subgraph Type_Instantiations ["Type Instantiations"]
end

subgraph Generated_Functions ["Generated Functions"]
end

subgraph Macro_Definitions ["Macro Definitions"]
end

CREATETYPE["create_integer_wrapper_type!"]
IMPLOPS["impl_operations_for_integer_type!"]
IMPLBINARY["impl_binary_fn_on_type!"]
IMPLDESTROY["impl_destroy_on_type!"]
UINT8ADD["fhe_uint8_add"]
UINT8SUB["fhe_uint8_sub"]
UINT8MUL["fhe_uint8_mul"]
UINT8DESTROY["fhe_uint8_destroy"]
UINT16ADD["fhe_uint16_add"]
UINT32ADD["fhe_uint32_add"]
UINT8TYPE["FheUint8 wrapper"]
UINT16TYPE["FheUint16 wrapper"]
UINT32TYPE["FheUint32 wrapper"]

    CREATETYPE --> UINT8TYPE
    CREATETYPE --> UINT16TYPE
    CREATETYPE --> UINT32TYPE
    IMPLOPS --> IMPLBINARY
    IMPLOPS --> IMPLDESTROY
    IMPLBINARY --> UINT8ADD
    IMPLBINARY --> UINT8SUB
    IMPLBINARY --> UINT8MUL
    IMPLBINARY --> UINT16ADD
    IMPLBINARY --> UINT32ADD
    IMPLDESTROY --> UINT8DESTROY
```

Key macro categories:

| Macro Category | Purpose | Example Functions |
| --- | --- | --- |
| `impl_destroy_on_type!` | Memory management | `fhe_uint8_destroy` |
| `impl_binary_fn_on_type!` | Arithmetic operations | `fhe_uint8_add`, `fhe_uint8_mul` |
| `impl_comparison_fn_on_type!` | Comparison operations | `fhe_uint8_eq`, `fhe_uint8_lt` |
| `impl_serialize_deserialize_on_type!` | Serialization | `fhe_uint8_serialize` |
| `impl_try_encrypt_*_on_type!` | Encryption | `fhe_uint8_try_encrypt_with_client_key_u8` |

Sources: [tfhe/src/c_api/high_level_api/utils.rs L52-L747](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/c_api/high_level_api/utils.rs#L52-L747)

 [tfhe/src/c_api/high_level_api/integers.rs L292-L460](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/c_api/high_level_api/integers.rs#L292-L460)

### Function Categories and Operations

The C API provides comprehensive coverage of FHE operations through systematically generated function families:

| Operation Category | Function Pattern | Example |
| --- | --- | --- |
| Arithmetic | `{type}_{op}` | `fhe_uint8_add(lhs, rhs, &result)` |
| Scalar Arithmetic | `{type}_scalar_{op}` | `fhe_uint8_scalar_add(ct, 5, &result)` |
| Comparison | `{type}_{cmp}` | `fhe_uint8_eq(lhs, rhs, &bool_result)` |
| Assignment | `{type}_{op}_assign` | `fhe_uint8_add_assign(&mut lhs, rhs)` |
| Bitwise | `{type}_{bitop}` | `fhe_uint8_bitand(lhs, rhs, &result)` |
| Overflow-aware | `{type}_overflowing_{op}` | `fhe_uint8_overflowing_add(lhs, rhs, &result, &overflow)` |

The API supports extensive type coverage:

* Boolean: `FheBool`
* Unsigned integers: `FheUint2`, `FheUint4`, ..., `FheUint256`, `FheUint512`, `FheUint1024`, `FheUint2048`
* Signed integers: `FheInt2`, `FheInt4`, ..., `FheInt256`, `FheInt512`, `FheInt1024`, `FheInt2048`
* Extended types (conditional): Additional bit sizes like `FheUint24`, `FheUint40`, etc.

Sources: [tfhe/src/c_api/high_level_api/integers.rs L49-L291](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/c_api/high_level_api/integers.rs#L49-L291)

 [tfhe/src/c_api/high_level_api/integers.rs L463-L710](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/c_api/high_level_api/integers.rs#L463-L710)

### Memory Management and Error Handling

The C API implements RAII-style memory management with explicit destruction:

```
// Allocation through encryption
FheUint8 *encrypted_value = NULL;
int status = fhe_uint8_try_encrypt_with_client_key_u8(123, client_key, &encrypted_value);
if (status != 0) {
    // Handle error
}

// Operations
FheUint8 *result = NULL;
status = fhe_uint8_add(encrypted_value, other_value, &result);

// Explicit cleanup required
fhe_uint8_destroy(encrypted_value);
fhe_uint8_destroy(result);
```

Error handling uses return codes:

* `0`: Success
* Non-zero: Error occurred
* All functions use `catch_panic` to convert Rust panics to error codes

Sources: [tfhe/c_api_tests/test_high_level_integers.c L17-L64](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/c_api_tests/test_high_level_integers.c#L17-L64)

 [tfhe/src/c_api/high_level_api/utils.rs L52-L69](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/c_api/high_level_api/utils.rs#L52-L69)

### Testing Infrastructure

The C API includes comprehensive test coverage demonstrating usage patterns:

```mermaid
flowchart TD

subgraph Test_Functions ["Test Functions"]
end

subgraph C_Test_Categories ["C Test Categories"]
end

BASIC["Basic Operationsuint8_client_key"]
OVERFLOW["Overflow Operationstest_uint8_overflowing_*"]
SERIALIZATION["Serializationuint8_serialization"]
COMPRESSION["Compressionuint8_compressed"]
TRIVIAL["Trivial Operationstest_try_decrypt_trivial"]
TESTMAIN["main()"]
KEYGEN["generate_keys()"]
SETUP["set_server_key()"]

    TESTMAIN --> KEYGEN
    KEYGEN --> SETUP
    SETUP --> BASIC
    SETUP --> OVERFLOW
    SETUP --> SERIALIZATION
    SETUP --> COMPRESSION
    SETUP --> TRIVIAL
```

Key test scenarios include:

* Basic arithmetic operations with client key encryption
* Public key encryption workflows
* Overflow detection for addition, subtraction, multiplication
* Serialization and deserialization (both safe and unsafe variants)
* Compression and decompression of ciphertexts
* Trivial ciphertext operations
* Oblivious pseudo-random number function (OPRF) usage

Sources: [tfhe/c_api_tests/test_high_level_integers.c L590-L686](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/c_api_tests/test_high_level_integers.c#L590-L686)

## WebAssembly and JavaScript Bindings

The architecture includes WebAssembly and JavaScript bindings that enable tfhe-rs usage in web browsers and Node.js environments. These bindings follow a similar pattern to the C API but are optimized for web deployment:

```mermaid
flowchart TD

subgraph Testing ["Testing"]
end

subgraph JavaScript_API_Surface ["JavaScript API Surface"]
end

subgraph Build_Targets ["Build Targets"]
end

WASMPACK["wasm-pack build"]
NPMPACKAGE["npm package"]
BROWSERTEST["Browser Testing"]
JSTYPES["FheUint8, FheUint16, etc."]
JSOPS["add(), sub(), mul()"]
JSKEYS["ClientKey, ServerKey"]
CHROMETEST["Chrome Tests"]
FIREFOXTEST["Firefox Tests"]
JSTEST["test-hlapi-*.js"]

    WASMPACK --> NPMPACKAGE
    NPMPACKAGE --> JSTYPES
    JSTYPES --> JSOPS
    JSOPS --> JSKEYS
    BROWSERTEST --> CHROMETEST
    BROWSERTEST --> FIREFOXTEST
    BROWSERTEST --> JSTEST
```

The WebAssembly bindings provide:

* Direct access to FHE operations from JavaScript
* Memory-efficient ciphertext handling
* Browser-compatible cryptographic operations
* npm package distribution for easy integration

Sources: Architecture diagrams from system overview

## Type System Integration

The language bindings maintain type correspondence across all supported languages:

| Rust Type | C API Type | WASM/JS Type | Purpose |
| --- | --- | --- | --- |
| `FheBool` | `FheBool` | `FheBool` | Encrypted boolean |
| `FheUint8` | `FheUint8` | `FheUint8` | 8-bit unsigned integer |
| `FheUint16` | `FheUint16` | `FheUint16` | 16-bit unsigned integer |
| `FheInt8` | `FheInt8` | `FheInt8` | 8-bit signed integer |
| `ClientKey` | `ClientKey` | `ClientKey` | Client-side key |
| `ServerKey` | `ServerKey` | `ServerKey` | Server-side key |
| `CompressedFheUint8` | `CompressedFheUint8` | N/A | Compressed ciphertext |

The bindings ensure consistent behavior across languages while adapting to each platform's memory management and error handling conventions.

Sources: [tfhe/src/c_api/high_level_api/mod.rs L24-L119](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/c_api/high_level_api/mod.rs#L24-L119)

 [tfhe/src/high_level_api/mod.rs L171-L273](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/high_level_api/mod.rs#L171-L273)