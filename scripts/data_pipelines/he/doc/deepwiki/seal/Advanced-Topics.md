# Advanced Topics

> **Relevant source files**
> * [NOTICE](https://github.com/pfsongzw/SEAL/blob/c9c807c3/NOTICE)
> * [native/examples/4_bgv_basics.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/4_bgv_basics.cpp)
> * [native/examples/8_performance.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/8_performance.cpp)
> * [native/src/seal/c/modulus.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/c/modulus.cpp)
> * [native/src/seal/c/modulus.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/c/modulus.h)
> * [native/src/seal/memorymanager.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/memorymanager.h)
> * [native/src/seal/randomgen.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/randomgen.cpp)
> * [native/src/seal/randomgen.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/randomgen.h)
> * [native/src/seal/util/common.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/common.h)
> * [native/src/seal/util/hash.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/hash.h)
> * [native/src/seal/util/pointer.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/pointer.h)

## Purpose and Scope

This section covers advanced use cases and extension points in Microsoft SEAL for power users who need to customize or extend the library's functionality. Topics include implementing custom random number generators, understanding thread safety guarantees, and creating language bindings through the C API.

For information about low-level arithmetic implementation details, see [Low-Level Implementation](/pfsongzw/SEAL/5-low-level-implementation). For performance optimization strategies, see [Performance and Optimization](/pfsongzw/SEAL/7-performance-and-optimization).

---

## Extension Points Overview

Microsoft SEAL provides three primary extension points for advanced users:

| Extension Point | Base Class/Interface | Purpose | Key Files |
| --- | --- | --- | --- |
| **Custom PRNG** | `UniformRandomGenerator`, `UniformRandomGeneratorFactory` | Implement custom randomness sources | [native/src/seal/randomgen.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/randomgen.h) |
| **Memory Profiles** | `MMProf` | Control memory allocation strategies | [native/src/seal/memorymanager.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/memorymanager.h) |
| **Language Bindings** | C API functions | Enable non-C++ language integration | [native/src/seal/c/modulus.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/c/modulus.h) |

These extension points enable users to:

* Integrate hardware random number generators
* Optimize memory allocation for specific workloads
* Create bindings for languages like C#, Python, Java, or Rust

---

## PRNG System Architecture

### Class Hierarchy and Factory Pattern

Microsoft SEAL uses an abstract factory pattern for random number generation, allowing users to substitute custom PRNG implementations while maintaining compatibility with all SEAL operations that require randomness (key generation, encryption).

```

```

**Sources:** [native/src/seal/randomgen.h L308-L639](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/randomgen.h#L308-L639)

 [native/src/seal/randomgen.cpp L160-L224](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/randomgen.cpp#L160-L224)

### PRNG Buffer Management

Each `UniformRandomGenerator` instance maintains an internal buffer (default 4096 bytes) that is refilled on-demand. This design minimizes the overhead of cryptographic hash operations by batching randomness generation.

```mermaid
flowchart TD

subgraph Buffer_States ["Buffer States"]
end

subgraph Operations ["Operations"]
end

subgraph UniformRandomGenerator_Internal_State ["UniformRandomGenerator Internal State"]
end

buffer_begin["buffer_begin_(start of buffer)"]
buffer_head["buffer_head_(current read position)"]
buffer_end["buffer_end_(end of buffer)"]
counter["counter_(for Blake2xb/SHAKE-256)"]
generate["generate(byte_count, dest)Thread-safe with mutex"]
refill["refill_buffer()Virtual functionBlake2xb/SHAKE-256 impl"]
refresh["refresh()Discards buffer"]
Full["Buffer Fullhead == begin"]
Partial["Buffer Partialbegin < head < end"]
Empty["Buffer Emptyhead == end"]

    Empty --> refill
    refill --> counter
    refresh --> refill
    Full --> Partial
    Partial --> Empty
```

**Sources:** [native/src/seal/randomgen.h L344-L366](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/randomgen.h#L344-L366)

 [native/src/seal/randomgen.cpp L176-L224](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/randomgen.cpp#L176-L224)

### Implementing a Custom PRNG

To implement a custom PRNG, users must:

1. **Inherit from `UniformRandomGenerator`** and implement two pure virtual methods:

* `prng_type type() const noexcept` - Return a custom `prng_type` enum value
* `void refill_buffer()` - Fill `buffer_begin_` with `buffer_size_` bytes of randomness
2. **Inherit from `UniformRandomGeneratorFactory`** and implement:

* `std::shared_ptr<UniformRandomGenerator> create_impl(prng_seed_type seed)` - Instantiate your custom PRNG
3. **Register the factory** by passing it to functions that accept a `shared_ptr<UniformRandomGeneratorFactory>` parameter, or set it globally using `MemoryManager::SwitchProfile()`.

**Example Pattern:**

```
class MyCustomPRNG : public UniformRandomGenerator {
    MyCustomPRNG(prng_seed_type seed) : UniformRandomGenerator(seed) {}
protected:
    prng_type type() const noexcept override { return prng_type::unknown; }
    void refill_buffer() override {
        // Fill buffer_begin_ with buffer_size_ bytes using custom algorithm
        // Must use seed_ as entropy source
    }
};

class MyCustomPRNGFactory : public UniformRandomGeneratorFactory {
protected:
    std::shared_ptr<UniformRandomGenerator> create_impl(prng_seed_type seed) override {
        return std::make_shared<MyCustomPRNG>(seed);
    }
};
```

**Sources:** [native/src/seal/randomgen.h L313-L404](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/randomgen.h#L313-L404)

 [native/src/seal/randomgen.h L411-L498](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/randomgen.h#L411-L498)

### System Randomness Source

SEAL uses platform-specific system random number generators to seed PRNGs:

| Platform | API | Function |
| --- | --- | --- |
| **Unix-like** | `/dev/urandom` | `std::random_device rd("/dev/urandom")` |
| **Windows** | `BCryptGenRandom` or `RtlGenRandom` | System-preferred RNG with fallback |
| **Other** | `std::random_device` | With security warning |

The `random_bytes()` function ([native/src/seal/randomgen.cpp L32-L97](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/randomgen.cpp#L32-L97)

) is used to initialize seeds for all PRNG instances.

**Sources:** [native/src/seal/randomgen.cpp L32-L97](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/randomgen.cpp#L32-L97)

 [native/src/seal/randomgen.h L41-L51](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/randomgen.h#L41-L51)

---

## Memory Management Profiles

### MMProf Architecture

Microsoft SEAL uses the `MemoryManager` class with pluggable memory allocation profiles (`MMProf` implementations) to control where dynamic memory allocations occur. This enables optimization for multi-threaded scenarios and special memory requirements.

```

```

**Sources:** [native/src/seal/memorymanager.h L265-L550](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/memorymanager.h#L265-L550)

### Memory Pool Options

The `mm_prof_opt` enum provides override options for `MemoryManager::GetPool()`:

| Option | Value | Behavior |
| --- | --- | --- |
| `mm_default` | `0x0` | Use current profile's default logic |
| `mm_force_global` | `0x1` | Force global memory pool |
| `mm_force_new` | `0x2` | Force new pool allocation |
| `mm_force_thread_local` | `0x4` | Force thread-local pool (non-CLI only) |

**Usage Pattern:**

```
// Get pool according to current profile
auto pool = MemoryManager::GetPool();

// Force thread-local pool regardless of profile
auto local_pool = MemoryManager::GetPool(mm_prof_opt::mm_force_thread_local);

// Force new pool with clear-on-destruction for sensitive data
auto secure_pool = MemoryManager::GetPool(mm_prof_opt::mm_force_new, true);
```

**Sources:** [native/src/seal/memorymanager.h L242-L517](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/memorymanager.h#L242-L517)

### Thread-Safe Profile Switching

The `MMProfGuard` class provides RAII-based scoped switching of memory manager profiles with automatic lock management:

```mermaid
flowchart TD

subgraph Operations ["Operations"]
end

subgraph Lock_States ["Lock States"]
end

subgraph MMProfGuard_Lifecycle ["MMProfGuard Lifecycle"]
end

Construct["MMProfGuard constructor+lock switch_mutex_+call SwitchProfile()+store old profile"]
Locked["Profile Switched(holds lock)"]
Unlock["unlock() or destructor+restore old profile+release lock"]
DeferLock["Deferred Lock(start_locked=false)"]
ImmediateLock["Immediate Lock(start_locked=true)"]
TryLock["try_lock()Non-blocking"]
ManualUnlock["unlock()Manual release"]

    Construct --> ImmediateLock
    Construct --> DeferLock
    ImmediateLock --> Locked
    DeferLock --> TryLock
    DeferLock --> Lock
    TryLock --> Locked
    Lock --> Locked
    Locked --> ManualUnlock
    Locked --> Unlock
    ManualUnlock --> Unlock
```

**Example Usage:**

```
// Scoped switch to thread-local profile
{
    MMProfGuard guard(std::make_unique<MMProfThreadLocal>());
    // All GetPool() calls use thread-local pools
    evaluator.multiply_inplace(ct1, ct2);
}
// Automatically restored to previous profile
```

**Sources:** [native/src/seal/memorymanager.h L552-L793](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/memorymanager.h#L552-L793)

### Custom Pointer System

SEAL implements a custom `Pointer<T>` smart pointer class that integrates with memory pools for efficient reuse. Unlike `std::unique_ptr`, `Pointer<T>` returns memory to the pool on destruction rather than deallocating.

**Key Features:**

* **Pool-aware allocation**: Automatically obtains memory from `MemoryPoolHandle`
* **Type-safe casting**: Supports conversion from `Pointer<seal_byte>` to `Pointer<T>`
* **Aliasing support**: Can create non-owning pointers with `Pointer<T>::Aliasing()`
* **In-place construction**: Supports forwarding constructor arguments

**Sources:** [native/src/seal/util/pointer.h L20-L526](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/pointer.h#L20-L526)

---

## C API and Language Bindings

### C API Design Pattern

Microsoft SEAL provides a C-style API layer to enable language bindings for managed languages like C#. The C API wraps C++ classes with opaque pointers and function-based interfaces.

```mermaid
flowchart TD

subgraph Language_Binding_Layer ["Language Binding Layer"]
end

subgraph Marshaling_Utilities ["Marshaling Utilities"]
end

subgraph C_API_Layer_nativesrcsealc ["C API Layer native/src/seal/c/"]
end

subgraph C_Layer ["C++ Layer"]
end

CppClass["seal::Modulus+value()+is_prime()+reduce()"]
CppCoeffMod["seal::CoeffModulus+Create()+BFVDefault()"]
CHeader["modulus.hC function declarations"]
CImpl["modulus.cppC function implementations"]
CFunc1["Modulus_Create1(value, **ptr)"]
CFunc2["Modulus_Value(thisptr, *value)"]
CFunc3["Modulus_IsPrime(thisptr, *result)"]
CFunc4["Modulus_Destroy(thisptr)"]
CFuncCoeff["CoeffModulus_Create1(...)"]
FromVoid["FromVoid(void*)Cast opaque pointer"]
BuildPtrs["BuildModulusPointers()Create pointer array"]
ErrorCodes["SEAL_C_FUNC return codesS_OK, E_POINTER, E_INVALIDARG"]
DotNet["SEALNet C# Wrapper[DllImport]P/Invoke calls"]
OtherLang["Other Language Bindings(Python, Java, etc.)"]

    CppClass --> CFunc1
    CppClass --> CFunc2
    CppClass --> CFunc3
    CppClass --> CFunc4
    CppCoeffMod --> CFuncCoeff
    CHeader --> CImpl
    CFunc1 --> FromVoid
    CFunc2 --> FromVoid
    CFunc3 --> FromVoid
    CFuncCoeff --> BuildPtrs
    CFunc1 --> ErrorCodes
    CFunc2 --> ErrorCodes
    CImpl --> DotNet
    CImpl --> OtherLang
```

**Sources:** [native/src/seal/c/modulus.h L1-L58](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/c/modulus.h#L1-L58)

 [native/src/seal/c/modulus.cpp L1-L345](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/c/modulus.cpp#L1-L345)

### C API Function Naming Convention

All C API functions follow a consistent naming pattern:

```
<ClassName>_<MethodName>(<args>)
```

For example:

* `Modulus_Create1()` - Constructor overload 1
* `Modulus_Value()` - Get value
* `Modulus_IsPrime()` - Query method
* `CoeffModulus_BFVDefault()` - Static method

**Sources:** [native/src/seal/c/modulus.h L16-L58](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/c/modulus.h#L16-L58)

### Opaque Pointer Pattern

The C API uses `void*` pointers to represent C++ objects, maintaining object lifetime and type safety through helper functions:

```
// C API function implementation pattern
SEAL_C_FUNC Modulus_Value(void *thisptr, uint64_t *value)
{
    Modulus *sm = FromVoid<Modulus>(thisptr);  // Cast and validate
    IfNullRet(sm, E_POINTER);                   // Null check
    IfNullRet(value, E_POINTER);
    
    *value = sm->value();                       // Call C++ method
    return S_OK;                                // Return success code
}
```

**Key Functions:**

* `FromVoid<T>(void*)` - Safely cast opaque pointer to typed pointer
* `IfNullRet(ptr, error)` - Macro for null pointer validation
* `SEAL_C_FUNC` - Macro for proper C linkage and export

**Sources:** [native/src/seal/c/modulus.cpp L74-L82](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/c/modulus.cpp#L74-L82)

### Error Code System

The C API uses HRESULT-style error codes for cross-language compatibility:

| Code | Value | Meaning |
| --- | --- | --- |
| `S_OK` | `0` | Success |
| `E_POINTER` | Varies | Null pointer argument |
| `E_INVALIDARG` | Varies | Invalid argument |
| `COR_E_INVALIDOPERATION` | Varies | Invalid operation state |
| `COR_E_IO` | Varies | I/O error |

**Sources:** [native/src/seal/c/modulus.cpp L19-L261](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/c/modulus.cpp#L19-L261)

### Creating Language Bindings

To create bindings for a new language:

1. **Use the C API**: All C functions in `native/src/seal/c/*.h` are the stable interface
2. **Implement FFI layer**: Use your language's foreign function interface (FFI) to call C functions
3. **Wrap in idiomatic API**: Create language-specific wrapper classes that manage opaque pointers
4. **Handle memory management**: Ensure proper cleanup by calling `*_Destroy()` functions
5. **Map error codes**: Convert C API error codes to language-specific exceptions

**Existing Binding:**

* **SEALNet**: C# wrapper using P/Invoke for .NET Framework and .NET Core

**Sources:** [native/src/seal/c/modulus.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/c/modulus.h)

 [native/src/seal/c/modulus.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/c/modulus.cpp)

---

## Thread Safety Guarantees

### Thread-Safe Classes

The following SEAL classes are **fully thread-safe** for concurrent read operations:

| Class | Thread-Safe Operations | Notes |
| --- | --- | --- |
| `SEALContext` | All methods | Immutable after construction |
| `EncryptionParameters` | All methods | Immutable after construction |
| `PublicKey`, `SecretKey` | Read access | Immutable after generation |
| `RelinKeys`, `GaloisKeys` | Read access | Immutable after generation |
| `BatchEncoder`, `CKKSEncoder` | All methods | Stateless |
| `MemoryPoolMT` | All methods | Internal locking |

**Sources:** [native/src/seal/memorymanager.h L71-L240](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/memorymanager.h#L71-L240)

### Thread-Unsafe Classes

The following SEAL classes require **external synchronization** for thread safety:

| Class | Synchronization Required | Reason |
| --- | --- | --- |
| `Ciphertext`, `Plaintext` | Mutex per instance | Mutable internal state |
| `Encryptor`, `Decryptor` | Mutex per instance | Shared PRNG state |
| `Evaluator` | Thread-safe if different instances | Temporary allocations |
| `UniformRandomGenerator` | Internal mutex | Buffer management |
| `MemoryPoolST` | External locking | Single-threaded design |

**Sources:** [native/src/seal/randomgen.h L313-L404](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/randomgen.h#L313-L404)

 [native/src/seal/memorymanager.h L1-L794](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/memorymanager.h#L1-L794)

### Multi-Threading Best Practices

For optimal performance in multi-threaded applications:

1. **Thread-local pools**: Use `MMProfThreadLocal` profile to avoid global pool contention
2. **Per-thread Evaluators**: Create separate `Evaluator` instances per thread
3. **Shared immutable objects**: Share `SEALContext` and keys across threads
4. **Avoid shared mutable objects**: Do not share `Ciphertext` or `Plaintext` across threads without locks

**Example Pattern:**

```
// Setup (main thread)
SEALContext context(params);
KeyGenerator keygen(context);
PublicKey public_key;
keygen.create_public_key(public_key);

// Worker thread
void worker_thread() {
    // Thread-local memory pool
    MMProfGuard guard(std::make_unique<MMProfThreadLocal>());
    
    // Per-thread objects
    Encryptor encryptor(context, public_key);
    Evaluator evaluator(context);
    
    // Perform operations...
}
```

**Sources:** [native/src/seal/memorymanager.h L390-L425](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/memorymanager.h#L390-L425)

---

## Utility Functions for Extension Development

### Safe Arithmetic Operations

SEAL provides overflow-safe arithmetic utilities in [native/src/seal/util/common.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/common.h)

:

* `mul_safe()` - Checked multiplication
* `add_safe()` - Checked addition
* `sub_safe()` - Checked subtraction
* `safe_cast<T>()` - Checked type conversion
* `fits_in<T>()` - Range validation

These functions throw `std::logic_error` on overflow, ensuring correctness in extension code.

**Sources:** [native/src/seal/util/common.h L132-L357](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/common.h#L132-L357)

### Type Traits and Compile-Time Checks

SEAL uses C++17 template metaprogramming for compile-time checks:

* `is_uint64_v<T>` - Check for 64-bit unsigned integer types
* `is_uint32_v<T>` - Check for 32-bit unsigned integer types
* `unsigned_lt()`, `unsigned_geq()` - Type-safe unsigned comparisons
* `SEAL_IF_CONSTEXPR` - Portable `if constexpr` for C++14/17 compatibility

**Sources:** [native/src/seal/util/common.h L53-L129](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/common.h#L53-L129)

---

## Performance Testing Framework

For benchmarking custom extensions, SEAL provides a comprehensive performance testing example in [native/examples/8_performance.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/8_performance.cpp)

 This example demonstrates timing methodology for:

* Encoding/decoding operations
* Encryption/decryption
* Homomorphic operations (add, multiply, relinearize, rotate)
* Serialization with different compression modes

Use this as a template for benchmarking custom PRNG implementations or memory allocation strategies.

**Sources:** [native/examples/8_performance.cpp L1-L935](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/8_performance.cpp#L1-L935)