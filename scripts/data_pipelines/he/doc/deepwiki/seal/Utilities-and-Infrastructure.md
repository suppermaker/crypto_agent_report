# Utilities and Infrastructure

> **Relevant source files**
> * [NOTICE](https://github.com/pfsongzw/SEAL/blob/c9c807c3/NOTICE)
> * [native/examples/4_bgv_basics.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/4_bgv_basics.cpp)
> * [native/examples/8_performance.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/8_performance.cpp)
> * [native/src/seal/CMakeLists.txt](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/CMakeLists.txt)
> * [native/src/seal/c/modulus.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/c/modulus.cpp)
> * [native/src/seal/c/modulus.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/c/modulus.h)
> * [native/src/seal/kswitchkeys.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/kswitchkeys.cpp)
> * [native/src/seal/memorymanager.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/memorymanager.h)
> * [native/src/seal/plaintext.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/plaintext.cpp)
> * [native/src/seal/randomgen.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/randomgen.cpp)
> * [native/src/seal/randomgen.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/randomgen.h)
> * [native/src/seal/seal.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/seal.h)
> * [native/src/seal/util/common.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/common.h)
> * [native/src/seal/util/hash.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/hash.h)
> * [native/src/seal/util/pointer.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/pointer.h)
> * [native/src/seal/util/ztools.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/ztools.cpp)
> * [native/src/seal/util/ztools.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/ztools.h)

## Purpose and Scope

This page documents the supporting infrastructure components that enable SEAL's efficient and secure operation. These utilities are used throughout the library to manage memory, generate randomness, serialize objects, and provide cross-platform compatibility. For low-level polynomial arithmetic and RNS operations, see [Low-Level Implementation](/pfsongzw/SEAL/5-low-level-implementation). For benchmarking and performance optimization, see [Performance and Optimization](/pfsongzw/SEAL/7-performance-and-optimization).

## Overview

SEAL's infrastructure layer provides four major subsystems that underpin all cryptographic operations:

| Subsystem | Key Components | Primary Use Cases |
| --- | --- | --- |
| **Memory Management** | `MemoryPoolHandle`, `MemoryManager`, `Pointer<T>` | Efficient allocation for polynomial operations, thread-safe memory pools |
| **Random Number Generation** | `UniformRandomGenerator`, `Blake2xbPRNG`, `Shake256PRNG` | Cryptographically secure randomness for key generation and encryption |
| **Serialization** | `Serialization::Save/Load`, `SEALHeader`, compression | Saving/loading SEAL objects, network transmission, storage |
| **Common Utilities** | Safe arithmetic, bit manipulation, type traits | Cross-platform compatibility, overflow detection, hex conversion |

These components are designed to be transparent to most users while providing extension points for advanced customization.

---

## Memory Management System

### Architecture

SEAL uses a custom memory management system optimized for the frequent allocation patterns of homomorphic encryption. The system is built around memory pools that recycle allocations to minimize overhead.

```mermaid
flowchart TD

subgraph Smart_Pointer_System ["Smart Pointer System"]
end

subgraph Memory_Pools ["Memory Pools"]
end

subgraph Memory_Profiles ["Memory Profiles"]
end

subgraph UserFacing_API ["User-Facing API"]
end

MemoryPoolHandle["MemoryPoolHandleShared pointer wrapper"]
MemoryManager["MemoryManagerStatic factory + profile management"]
MMProfGlobal["MMProfGlobalReturns global pool"]
MMProfThreadLocal["MMProfThreadLocalReturns thread-local pool"]
MMProfNew["MMProfNewCreates new pool each time"]
MMProfFixed["MMProfFixedReturns fixed pool"]
GlobalPool["Global MemoryPoolMTShared across threads"]
TLSPool["Thread-Local MemoryPoolMTPer-thread storage"]
CustomPool["Custom MemoryPoolMTUser-created pools"]
PointerT["Pointer<T>RAII wrapper"]
PointerByte["Pointer<seal_byte>Base allocation type"]

    MemoryManager --> MMProfGlobal
    MemoryManager --> MMProfThreadLocal
    MemoryManager --> MMProfNew
    MemoryManager --> MMProfFixed
    MMProfGlobal --> GlobalPool
    MMProfThreadLocal --> TLSPool
    MMProfNew --> CustomPool
    MMProfFixed --> CustomPool
    MemoryPoolHandle --> GlobalPool
    MemoryPoolHandle --> TLSPool
    MemoryPoolHandle --> CustomPool
    GlobalPool --> PointerByte
    TLSPool --> PointerByte
    CustomPool --> PointerByte
    PointerByte --> PointerT
```

**Memory Pool Selection Flow**

Sources: [native/src/seal/memorymanager.h L1-L550](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/memorymanager.h#L1-L550)

### Core Classes

#### MemoryPoolHandle

`MemoryPoolHandle` is a shared pointer wrapper that manages access to memory pools. It provides factory methods for obtaining different types of pools:

```mermaid
flowchart TD

User["User Code"]
GlobalMethod["Returns global pool handle"]
TLSMethod["Returns thread-local pool handle"]
NewMethod["Creates new poolclear_on_destruction flag"]
GlobalInstance["global_memory_pool(singleton)"]
TLSInstance["tls_memory_pool(thread_local)"]
NewInstance["MemoryPoolMT(new instance)"]

    User --> GlobalMethod
    User --> TLSMethod
    User --> NewMethod
    GlobalMethod --> GlobalInstance
    TLSMethod --> TLSInstance
    NewMethod --> NewInstance
```

**MemoryPoolHandle Factory Methods**

The handle tracks reference counts via `std::shared_ptr` and automatically releases pools when no longer needed. Key methods:

* **`MemoryPoolHandle::Global()`** - Returns handle to global memory pool (shared across all threads)
* **`MemoryPoolHandle::ThreadLocal()`** - Returns handle to thread-local pool (Linux/macOS only, not available in C++/CLI)
* **`MemoryPoolHandle::New(bool clear_on_destruction)`** - Creates new thread-safe pool, optionally clearing memory on destruction for security
* **`pool_count()`** - Number of different allocation sizes
* **`alloc_byte_count()`** - Total bytes allocated from pool
* **`use_count()`** - Number of handles sharing this pool

Sources: [native/src/seal/memorymanager.h L71-L240](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/memorymanager.h#L71-L240)

#### MemoryManager and Profiles

`MemoryManager` is a static class that uses the **Strategy Pattern** to select memory pools based on configurable profiles. Profiles inherit from `MMProf`:

| Profile Class | Behavior | Use Case |
| --- | --- | --- |
| `MMProfGlobal` | Always returns global pool | Default, simple applications |
| `MMProfThreadLocal` | Always returns thread-local pool | High-concurrency scenarios to avoid contention |
| `MMProfNew` | Creates new pool each time | Debugging, isolation testing |
| `MMProfFixed` | Returns user-specified pool | Custom memory management strategies |

The active profile can be switched at runtime using `MemoryManager::SwitchProfile()`, which returns the previous profile for restoration:

```
// Example: Temporarily switch to thread-local profile
auto old_prof = MemoryManager::SwitchProfile(std::make_unique<MMProfThreadLocal>());
// ... do work with thread-local pools ...
MemoryManager::SwitchProfile(std::move(old_prof)); // Restore
```

`MemoryManager::GetPool()` accepts optional flags that override the current profile:

* `mm_prof_opt::mm_force_global` - Force global pool
* `mm_prof_opt::mm_force_thread_local` - Force thread-local pool
* `mm_prof_opt::mm_force_new` - Force new pool creation

Sources: [native/src/seal/memorymanager.h L242-L550](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/memorymanager.h#L242-L550)

#### Pointer Smart Pointer System

SEAL provides a custom smart pointer system optimized for memory pool interaction. The `Pointer<T>` class differs from `std::unique_ptr` in that it can either:

1. **Own** memory allocated from a pool (returns to pool on destruction)
2. **Alias** existing memory (no ownership, no cleanup)

Key features:

* **RAII semantics** - Automatic resource management
* **Non-copyable** - Move-only to prevent double-free
* **Type conversion** - `Pointer<seal_byte>` can convert to `Pointer<T>` for typed access
* **Pool integration** - Tracks `MemoryPoolHead` and `MemoryPoolItem` for efficient return

Constructors:

* Move constructor from `Pointer<seal_byte>` - Allocates from pool, constructs objects
* `Pointer<T>::Owning(T* ptr)` - Takes ownership of raw pointer
* `Pointer<T>::Aliasing(T* ptr)` - Non-owning reference

Sources: [native/src/seal/util/pointer.h L1-L526](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/pointer.h#L1-L526)

### Usage Patterns

#### Basic Pool Usage

Most SEAL objects (e.g., `Ciphertext`, `Plaintext`, `Evaluator`) accept optional `MemoryPoolHandle` parameters:

```
// Default: uses global pool
Ciphertext ct1;  

// Explicit pool specification
auto pool = MemoryPoolHandle::New();
Ciphertext ct2(pool);

// Operations with custom pool
Evaluator evaluator(context);
evaluator.add(ct1, ct2, result, pool);  // Use specific pool for this operation
```

#### Thread Safety Considerations

The global pool (`MemoryPoolMT`) is thread-safe but may experience contention under heavy multi-threaded load. For performance-critical parallel sections:

```
// Worker thread function
void worker_thread() {
    // Each thread gets its own pool to avoid contention
    auto local_pool = MemoryPoolHandle::ThreadLocal();
    Evaluator evaluator(context, local_pool);
    // ... perform computations ...
}
```

**Important**: Thread-local pools are destroyed when the thread exits, so objects allocated from them must not outlive the thread.

Sources: [native/src/seal/memorymanager.h L35-L69](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/memorymanager.h#L35-L69)

### Memory Pool Internals

Memory pools manage a collection of `MemoryPoolHead` objects, one per allocation size. Each head maintains a free list of `MemoryPoolItem` objects:

```mermaid
flowchart TD

subgraph Free_Lists ["Free Lists"]
end

subgraph Pool_Heads_by_Size ["Pool Heads by Size"]
end

MemoryPoolMT["MemoryPoolMT(Thread-safe pool)"]
Head64["MemoryPoolHead64 bytes"]
Head256["MemoryPoolHead256 bytes"]
Head1K["MemoryPoolHead1 KB"]
Head4K["MemoryPoolHead4 KB"]
Items64["MemoryPoolItem→ Item → Item → ..."]
Items256["MemoryPoolItem→ Item → Item → ..."]
Items1K["MemoryPoolItem→ Item → Item → ..."]
Items4K["MemoryPoolItem→ Item → Item → ..."]

    MemoryPoolMT --> Head64
    MemoryPoolMT --> Head256
    MemoryPoolMT --> Head1K
    MemoryPoolMT --> Head4K
    Head64 --> Items64
    Head256 --> Items256
    Head1K --> Items1K
    Head4K --> Items4K
```

**Memory Pool Internal Structure**

When `Pointer<T>` is destroyed, the memory returns to the appropriate free list rather than being deallocated, enabling fast reuse.

Sources: [native/src/seal/util/pointer.h L168-L482](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/pointer.h#L168-L482)

---

## Random Number Generation

### Architecture

SEAL's random number generation system provides cryptographically secure pseudorandom number generators (PRNGs) for key generation, encryption, and other cryptographic operations. The system uses a factory pattern with two built-in PRNG implementations.

```mermaid
flowchart TD

subgraph PRNG_Info ["PRNG Info"]
end

subgraph System_Randomness ["System Randomness"]
end

subgraph PRNG_Layer ["PRNG Layer"]
end

subgraph Factory_Layer ["Factory Layer"]
end

URGFactory["UniformRandomGeneratorFactory(Abstract base)"]
Blake2Factory["Blake2xbPRNGFactoryCreates Blake2xb PRNGs"]
ShakeFactory["Shake256PRNGFactoryCreates Shake256 PRNGs"]
DefaultFactory["DefaultFactory()Returns global Blake2xb factory"]
URG["UniformRandomGenerator(Abstract base)"]
Blake2PRNG["Blake2xbPRNGUses BLAKE2xb"]
Shake256PRNG["Shake256PRNGUses SHAKE-256"]
RandomBytes["random_bytes()OS random source"]
WindowsAPI["BCryptGenRandom(Windows)"]
UnixAPI["/dev/urandom(Unix-like)"]
URGInfo["UniformRandomGeneratorInfoSerializable PRNG state(type + seed)"]

    URGFactory --> Blake2Factory
    URGFactory --> ShakeFactory
    DefaultFactory --> Blake2Factory
    Blake2Factory --> Blake2PRNG
    ShakeFactory --> Shake256PRNG
    Blake2PRNG --> URG
    Shake256PRNG --> URG
    RandomBytes --> WindowsAPI
    RandomBytes --> UnixAPI
    Blake2Factory --> RandomBytes
    ShakeFactory --> RandomBytes
    URG --> URGInfo
    URGInfo --> Blake2PRNG
    URGInfo --> Shake256PRNG
```

**Random Number Generation System Architecture**

Sources: [native/src/seal/randomgen.h L1-L639](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/randomgen.h#L1-L639)

 [native/src/seal/randomgen.cpp L1-L225](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/randomgen.cpp#L1-L225)

### System Randomness Interface

The `random_bytes()` function provides the foundation for all randomness in SEAL, using platform-specific secure random sources:

| Platform | Implementation | Details |
| --- | --- | --- |
| **Windows** | `BCryptGenRandom()` | Uses Windows CNG (Cryptography Next Generation) API with `BCRYPT_USE_SYSTEM_PREFERRED_RNG` |
| **Unix-like** (Linux, macOS) | `/dev/urandom` | Non-blocking cryptographically secure random device |
| **Other** | `std::random_device` | Fallback (with compiler warning about potential insecurity) |

```
// Generate 64 bytes of secure random data
seal_byte buffer[64];
random_bytes(buffer, 64);

// Convenience function for single uint64_t
uint64_t random_value = random_uint64();
```

The Windows implementation includes fallback logic: if `BCryptGenRandom()` fails, it attempts to use `RtlGenRandom()` from ADVAPI32.DLL. Error codes are preserved in `last_bcrypt_error` and `last_genrandom_error` for diagnostics.

Sources: [native/src/seal/randomgen.cpp L32-L97](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/randomgen.cpp#L32-L97)

### UniformRandomGenerator Interface

`UniformRandomGenerator` is an abstract base class that defines the PRNG interface. All PRNGs maintain:

1. **Seed** - 512-bit (64-byte) seed stored as `prng_seed_type` (8 × `uint64_t`)
2. **Internal buffer** - 4096-byte buffer to amortize the cost of PRNG calls
3. **Thread safety** - Mutex-protected access to buffer

Key methods:

* **`generate(size_t byte_count, seal_byte* destination)`** - Fill buffer with random bytes
* **`generate()`** - Generate single `uint32_t`
* **`refresh()`** - Discard buffer contents and refill
* **`seed()`** - Return copy of current seed
* **`info()`** - Return serializable `UniformRandomGeneratorInfo` object
* **`refill_buffer()`** (protected, virtual) - Subclass implements this to refill internal buffer

The generator uses a pull-based model: it maintains a 4KB buffer and refills it as needed when `generate()` is called.

Sources: [native/src/seal/randomgen.h L313-L404](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/randomgen.h#L313-L404)

### PRNG Implementations

#### Blake2xbPRNG

Uses the BLAKE2xb extendable output function (XOF) for random generation. BLAKE2xb is a variant of the BLAKE2b cryptographic hash optimized for parallel architectures.

* **State**: 64-byte seed + 64-bit counter
* **Buffer refill**: `blake2xb(output, output_len, &counter, sizeof(counter), seed, seed_len)`
* **Counter increment**: Incremented after each buffer refill to generate new output

BLAKE2xb provides high performance and is the default PRNG in SEAL (`SEAL_DEFAULT_PRNG_FACTORY` macro).

Sources: [native/src/seal/randomgen.h L504-L530](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/randomgen.h#L504-L530)

 [native/src/seal/randomgen.cpp L201-L211](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/randomgen.cpp#L201-L211)

#### Shake256PRNG

Uses the SHAKE-256 extendable output function from the SHA-3 family (FIPS 202). SHAKE-256 provides 256-bit security.

* **State**: 64-byte seed + 64-bit counter
* **Buffer refill**: Concatenates seed with counter, then applies SHAKE-256
* **Counter increment**: Incremented after each buffer refill
* **Security**: Seed is zeroed after use to prevent memory leakage

```
// Shake256PRNG buffer refill logic
array<uint64_t, prng_seed_uint64_count + 1> seed_ext;
copy_n(seed_.cbegin(), prng_seed_uint64_count, seed_ext.begin());
seed_ext[prng_seed_uint64_count] = counter_;
shake256(buffer_begin_, buffer_size_, 
         reinterpret_cast<const uint8_t*>(seed_ext.data()), 
         seed_ext.size() * bytes_per_uint64);
seal_memzero(seed_ext.data(), seed_ext.size() * bytes_per_uint64);  // Clear sensitive data
counter_++;
```

Sources: [native/src/seal/randomgen.h L574-L600](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/randomgen.h#L574-L600)

 [native/src/seal/randomgen.cpp L213-L224](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/randomgen.cpp#L213-L224)

### Factory Pattern

`UniformRandomGeneratorFactory` creates PRNG instances with either random or deterministic seeds:

```
// Factory with random seeds (default, secure)
auto factory = UniformRandomGeneratorFactory::DefaultFactory();
auto prng1 = factory->create();  // Random seed
auto prng2 = factory->create();  // Different random seed

// Factory with fixed seed (for debugging/testing only!)
prng_seed_type debug_seed = { /* 8 uint64_t values */ };
auto debug_factory = std::make_shared<Blake2xbPRNGFactory>(debug_seed);
auto prng3 = debug_factory->create();  // Deterministic seed
auto prng4 = debug_factory->create();  // Same deterministic seed

// Override factory's default seed for single instance
prng_seed_type custom_seed = { /* ... */ };
auto prng5 = factory->create(custom_seed);
```

**Warning**: Deterministic seeding is insecure and should only be used for debugging.

Sources: [native/src/seal/randomgen.h L411-L498](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/randomgen.h#L411-L498)

### UniformRandomGeneratorInfo Serialization

`UniformRandomGeneratorInfo` captures the state of a PRNG for serialization and reconstruction:

```mermaid
flowchart TD

PRNG["UniformRandomGenerator(Active PRNG)"]
Info["UniformRandomGeneratorInfotype: prng_typeseed: prng_seed_type"]
Stream["Output Stream(Binary format)"]
Reconstructed["UniformRandomGenerator(Reconstructed PRNG)"]

    PRNG --> Info
    Info --> Stream
    Stream --> Info
    Info --> Reconstructed
```

**PRNG Serialization Flow**

This enables **seeded serialization** where PRNG state is saved alongside keys, allowing deterministic reconstruction of key material. The `prng_type` enum identifies which PRNG to reconstruct:

```
enum class prng_type : uint8_t {
    unknown = 0,
    blake2xb = 1,
    shake256 = 2
};
```

Sources: [native/src/seal/randomgen.h L55-L305](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/randomgen.h#L55-L305)

 [native/src/seal/randomgen.cpp L99-L174](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/randomgen.cpp#L99-L174)

---

## Serialization and Compression

### Serialization Architecture

SEAL objects implement a unified serialization interface that supports multiple compression modes. The system uses a header-based format for version compatibility and integrity checking.

```mermaid
flowchart TD

subgraph Compression_Backends ["Compression Backends"]
end

subgraph Serialization_System ["Serialization System"]
end

subgraph Serialization_Layer ["Serialization Layer"]
end

subgraph SEAL_Objects ["SEAL Objects"]
end

Ciphertext["Ciphertext"]
Plaintext["Plaintext"]
SecretKey["SecretKey"]
PublicKey["PublicKey"]
RelinKeys["RelinKeys"]
GaloisKeys["GaloisKeys"]
Serializable["Serializable<T>CRTP base class"]
SaveMember["save_members(stream)(Virtual)"]
LoadMember["load_members(stream, version)(Virtual)"]
Save["Serialization::Save()Wrapper with header"]
Load["Serialization::Load()Wrapper with header"]
SEALHeader["SEALHeadermagic, version, size,compr_mode"]
None["compr_mode_type::noneNo compression"]
ZLIB["compr_mode_type::zlibZLIB deflate"]
ZSTD["compr_mode_type::zstdZstandard"]

    Ciphertext --> Serializable
    Plaintext --> Serializable
    SecretKey --> Serializable
    PublicKey --> Serializable
    RelinKeys --> Serializable
    GaloisKeys --> Serializable
    Serializable --> SaveMember
    Serializable --> LoadMember
    SaveMember --> Save
    LoadMember --> Load
    Save --> SEALHeader
    Load --> SEALHeader
    Save --> None
    Save --> ZLIB
    Save --> ZSTD
    Load --> None
    Load --> ZLIB
    Load --> ZSTD
```

**Serialization System Architecture**

Sources: [native/src/seal/serialization.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/serialization.h)

 (not provided but referenced)

### SEALHeader Structure

Every serialized SEAL object begins with a `SEALHeader` that enables version checking and integrity validation:

| Field | Type | Purpose |
| --- | --- | --- |
| `magic` | `uint16_t` | Magic number (0xA15E) to identify SEAL objects |
| `header_size` | `uint8_t` | Size of header structure (for extensibility) |
| `version_major` | `uint8_t` | SEAL major version |
| `version_minor` | `uint8_t` | SEAL minor version |
| `version_patch` | `uint8_t` | SEAL patch version |
| `compr_mode` | `compr_mode_type` | Compression mode used |
| `size` | `uint64_t` | Total size including header |
| `reserved` | Padding | Reserved for future use |

The header enables:

1. **Format validation** - Magic number check
2. **Version compatibility** - Load implementations can handle older versions
3. **Decompression selection** - Automatic decompressor selection
4. **Size verification** - Detect truncated data

Sources: Inferred from [native/src/seal/util/ztools.cpp L390-L425](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/ztools.cpp#L390-L425)

### Compression Modes

SEAL supports three compression modes via conditional compilation:

#### compr_mode_type::none

No compression. Used for:

* Fastest serialization/deserialization
* Already compressed data
* Small objects where compression overhead exceeds benefit

#### compr_mode_type::zlib

ZLIB compression using the DEFLATE algorithm (RFC 1951):

* **Availability**: Enabled with `SEAL_USE_ZLIB` preprocessor flag
* **Compression level**: `Z_DEFAULT_COMPRESSION` (level 6)
* **Block size limit**: 4 GB per compression block (uInt maximum)
* **Implementation**: Custom allocator integrates with SEAL memory pools

The ZLIB backend uses in-place compression where possible to minimize memory allocations:

```
// ZLIB compression flow (simplified)
int zlib_deflate_array_inplace(DynArray<seal_byte>& in, MemoryPoolHandle pool) {
    z_stream zstream;
    zstream.zalloc = zlib_alloc_impl;  // Custom allocator
    zstream.zfree = zlib_free_impl;
    deflateInit(&zstream, Z_DEFAULT_COMPRESSION);
    
    // Process in blocks up to zlib_process_bytes_in_max
    // Attempt to overwrite input array when safe
    // ...
}
```

Sources: [native/src/seal/util/ztools.cpp L65-L295](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/ztools.cpp#L65-L295)

#### compr_mode_type::zstd

Zstandard compression (Facebook, RFC 8878):

* **Availability**: Enabled with `SEAL_USE_ZSTD` preprocessor flag
* **Performance**: Typically 20-30× faster than ZLIB with similar compression ratios
* **Block size limit**: 4 GB per compression block (recommended, not required)
* **Implementation**: Custom allocator, streaming compression with `ZSTD_compressStream2()`

Zstandard is the recommended compression mode for production use due to superior performance:

```
// Zstandard compression flow (simplified)
unsigned zstd_deflate_array_inplace(DynArray<seal_byte>& in, MemoryPoolHandle pool) {
    ZSTD_customMem mem = { zstd_alloc_impl, zstd_free_impl, &ptr_storage };
    ZSTD_CCtx* cctx = ZSTD_createCCtx_advanced(mem);
    
    // Stream compression with automatic buffering
    ZSTD_outBuffer output = { out_head, process_bytes_out, 0 };
    ZSTD_inBuffer input = { in.cbegin() + bytes_read, process_bytes_in, 0 };
    pending = ZSTD_compressStream2(cctx, &output, &input, flush);
    // ...
}
```

Sources: [native/src/seal/util/ztools.cpp L432-L666](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/ztools.cpp#L432-L666)

### Compression Size Estimation

SEAL provides conservative size bound functions for pre-allocating output buffers:

```
// ZLIB deflate bound: input_size + (input_size >> 12) + (input_size >> 14) + (input_size >> 25) + 17
template <typename SizeT>
SizeT zlib_deflate_size_bound(SizeT in_size);

// Zstandard deflate bound: input_size + (input_size >> 8) + conditional_overhead
template <typename SizeT>
SizeT zstd_deflate_size_bound(SizeT in_size);
```

These bounds guarantee the output buffer is large enough but may overestimate by 0.5-2%.

Sources: [native/src/seal/util/ztools.h L62-L75](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/ztools.h#L62-L75)

### Memory Pool Integration

Both compression backends use custom allocators (`zlib_alloc_impl`, `zstd_alloc_impl`) that allocate from SEAL memory pools via the `PointerStorage` helper class:

```
class PointerStorage {
public:
    PointerStorage(MemoryPoolHandle pool);
    void* allocate(size_t size);  // Returns Pointer<seal_byte>, stores mapping
    void free(void* addr);        // Looks up and releases Pointer<seal_byte>
private:
    MemoryPoolHandle pool_;
    unordered_map<void*, Pointer<seal_byte>> ptr_storage_;
};
```

This ensures compression libraries use the same memory management strategy as the rest of SEAL, enabling pool reuse and reducing fragmentation.

Sources: [native/src/seal/util/ztools.cpp L29-L60](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/ztools.cpp#L29-L60)

### Serialization API Usage

All SEAL objects provide consistent serialization methods:

```
// Save to stream with compression
std::ofstream file("ciphertext.seal", std::ios::binary);
ciphertext.save(file, compr_mode_type::zstd);

// Save to memory buffer
auto size = ciphertext.save_size(compr_mode_type::zstd);
std::vector<seal_byte> buffer(size);
ciphertext.save(buffer.data(), buffer.size(), compr_mode_type::zstd);

// Load from stream
std::ifstream file("ciphertext.seal", std::ios::binary);
ciphertext.load(context, file);

// Load from memory buffer
ciphertext.load(context, buffer.data(), buffer.size());
```

The `context` parameter is required for loading to validate that the object is compatible with the current encryption parameters.

Sources: Example usage pattern inferred from [native/src/seal/plaintext.cpp L204-L302](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/plaintext.cpp#L204-L302)

### Seeded Serialization

Keys can be serialized in "seeded" mode where only the PRNG state is saved instead of the full key data. This dramatically reduces serialization size:

```
// Regular serialization: ~hundreds of KB for large keys
public_key.save(stream, compr_mode_type::zstd);

// Seeded serialization: ~100 bytes (just PRNG info)
// Requires save_seed parameter
// Not shown in provided files but referenced in documentation
```

Seeded keys can be reconstructed deterministically from the PRNG seed, but this requires saving the `UniformRandomGeneratorInfo` alongside the key.

Sources: Inferred from [native/src/seal/randomgen.h L55-L305](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/randomgen.h#L55-L305)

---

## Common Utilities

### Safe Arithmetic Operations

SEAL provides overflow-safe arithmetic functions that throw exceptions rather than silently wrapping:

```mermaid
flowchart TD

subgraph Type_Conversion ["Type Conversion"]
end

subgraph Safe_Arithmetic_Functions ["Safe Arithmetic Functions"]
end

subgraph Comparison ["Comparison"]
end

UnsignedLT["unsigned_lt(T in1, S in2)Compare as uint64_t"]
UnsignedGEQ["unsigned_geq(T in1, S in2)Compare as uint64_t"]
UnsignedEQ["unsigned_eq(T in1, S in2)Compare as uint64_t"]
MulSafe["mul_safe(T... args)Checks overflow before multiply"]
AddSafe["add_safe(T... args)Checks overflow before add"]
SubSafe["sub_safe(T in1, T in2)Checks underflow before subtract"]
SafeCast["safe_cast<T>(S value)Checks range before cast"]
FitsIn["fits_in<T>(S value)Returns bool for range check"]
Overflow["Overflow/Underflow"]
CastFail["Cast failed"]

    MulSafe --> Overflow
    AddSafe --> Overflow
    SubSafe --> Overflow
    SafeCast --> CastFail
    FitsIn --> CastFail
```

**Safe Arithmetic Utility Functions**

#### Overflow-Checked Arithmetic

```
// Multiply with overflow check (variadic)
uint64_t result = mul_safe(a, b, c);  // Throws if a*b*c overflows

// Addition with overflow check
uint64_t sum = add_safe(x, y, z);     // Throws if x+y+z overflows

// Subtraction with underflow check  
uint64_t diff = sub_safe(a, b);       // Throws if a < b (unsigned underflow)
```

These functions work with both signed and unsigned integral types, checking appropriate overflow/underflow conditions for each.

Sources: [native/src/seal/util/common.h L131-L244](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/common.h#L131-L244)

#### Type Conversion and Range Checking

```
// Safe cast (throws on overflow)
uint32_t small = safe_cast<uint32_t>(large_value);  // Throws if large_value > 2^32-1

// Range check (returns bool)
if (fits_in<uint32_t>(large_value)) {
    // Safe to cast
}

// Combined check + operation
if (sum_fits_in<uint64_t>(a, b, c)) {
    uint64_t result = add_safe(a, b, c);  // Guaranteed not to throw
}
```

The `fits_in<T>()` function handles:

* Integer to integer (size and signedness)
* Integer to floating-point
* Floating-point to integer
* Floating-point to floating-point

Sources: [native/src/seal/util/common.h L246-L343](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/common.h#L246-L343)

#### Unsigned Comparison

SEAL provides functions to compare integers treating both operands as unsigned, regardless of their actual types:

```
// Compare signed and unsigned without warnings
int32_t signed_val = -1;
uint32_t unsigned_val = 100;

bool result = unsigned_lt(signed_val, unsigned_val);  // Treats -1 as 2^32-1, returns false
```

This is useful when dealing with bit patterns that may be interpreted as signed or unsigned depending on context.

Sources: [native/src/seal/util/common.h L83-L129](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/common.h#L83-L129)

### Bit Manipulation Utilities

#### Bit Counting and Extraction

```
// Get index of most significant bit (MSB)
unsigned long msb_index;
SEAL_MSB_INDEX_UINT64(&msb_index, value);  // Platform-specific intrinsic

// Count significant bits (1-based)
int bit_count = get_significant_bit_count(value);  // Returns 0 for value=0

// Hamming weight (population count)
int ones = hamming_weight(byte_value);  // Count set bits in a byte
```

`SEAL_MSB_INDEX_UINT64` is a macro that uses compiler intrinsics on MSVC/GCC/Clang for fast bit scanning, with a generic fallback using a de Bruijn sequence lookup table.

Sources: [native/src/seal/util/common.h L435-L469](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/common.h#L435-L469)

#### Bit Reversal

```
// Reverse all bits in a uint32_t or uint64_t
uint32_t reversed_32 = reverse_bits(value_32);
uint64_t reversed_64 = reverse_bits(value_64);

// Reverse specific number of bits
uint32_t reversed_partial = reverse_bits(value, bit_count);  // Reverse lowest bit_count bits
```

Bit reversal is implemented using bit-parallel algorithms with masks (e.g., `0xAAAAAAAA`, `0xCCCCCCCC`) for O(log n) complexity.

Sources: [native/src/seal/util/common.h L379-L433](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/common.h#L379-L433)

### String and Hex Conversion

#### Hex String Parsing

```
// Check if character is hex digit
bool is_hex = is_hex_char('A');  // true for '0'-'9', 'A'-'F', 'a'-'f'

// Convert hex character to value
int value = hex_to_nibble('F');  // Returns 15

// Convert nibble to uppercase hex character
char hex_char = nibble_to_upper_hex(10);  // Returns 'A'

// Get bit count from hex string
int bits = get_hex_string_bit_count("0F00A", 5);  // Returns 16 (0xF00A needs 16 bits)
```

These utilities support parsing of polynomials in hex string format (e.g., "1x^4 + Fx^2 + 3").

Sources: [native/src/seal/util/common.h L471-L547](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/common.h#L471-L547)

### Mathematical Utilities

#### Division with Rounding

```
// Divide and round up to nearest integer
int blocks = divide_round_up(total_size, block_size);
// Equivalent to: ceil(total_size / block_size)
```

Sources: [native/src/seal/util/common.h L549-L563](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/common.h#L549-L563)

#### Floating-Point Comparison

```
// Check if two floating-point values are close within epsilon tolerance
bool equal = are_close(3.14159, 3.14160);  // Uses scaled epsilon
```

The comparison uses `epsilon<T> * scale_factor` where `scale_factor` is the max of the absolute values being compared, making it scale-invariant.

Sources: [native/src/seal/util/common.h L565-L579](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/common.h#L565-L579)

### Memory Zeroing

```
// Secure memory zeroing (not optimized away by compiler)
seal_memzero(sensitive_data, data_size);
```

This function ensures sensitive data (e.g., secret keys, PRNG seeds) is actually cleared from memory, preventing compiler optimizations that might eliminate "dead" stores.

Sources: [native/src/seal/util/common.h

581](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/common.h#L581-L581)

### Compile-Time Constants

SEAL defines several compile-time constants for bit/byte arithmetic:

| Constant | Value | Usage |
| --- | --- | --- |
| `bytes_per_uint64` | 8 | sizeof(uint64_t) |
| `bits_per_nibble` | 4 | Bits in hex digit |
| `bits_per_byte` | 8 | Bits in byte |
| `bits_per_uint64` | 64 | Bits in uint64_t |
| `nibbles_per_byte` | 2 | Hex digits per byte |
| `nibbles_per_uint64` | 16 | Hex digits in uint64_t |

Sources: [native/src/seal/util/common.h L359-L369](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/common.h#L359-L369)

---

## Platform and Compiler Detection

### Configuration System

SEAL uses a two-level configuration system:

1. **`seal/util/defines.h`** - Platform/compiler detection, feature macros, compiler intrinsics
2. **`seal/util/config.h`** (CMake-generated) - Build-time options, enabled features

Key configuration macros:

| Macro | Purpose |
| --- | --- |
| `SEAL_COMPILER` | Set to `SEAL_COMPILER_MSVC`, `SEAL_COMPILER_GCC`, or `SEAL_COMPILER_CLANG` |
| `SEAL_SYSTEM` | Set to `SEAL_SYSTEM_WINDOWS`, `SEAL_SYSTEM_UNIX_LIKE`, or `SEAL_SYSTEM_OTHER` |
| `SEAL_USE_IF_CONSTEXPR` | Defined if C++17 `if constexpr` available |
| `SEAL_USE_MAYBE_UNUSED` | Defined if C++17 `[[maybe_unused]]` available |
| `SEAL_USE_NODISCARD` | Defined if C++17 `[[nodiscard]]` available |
| `SEAL_USE_ZLIB` | Defined if ZLIB compression enabled |
| `SEAL_USE_ZSTD` | Defined if Zstandard compression enabled |
| `SEAL_USE_INTEL_HEXL` | Defined if Intel HEXL acceleration enabled |

These macros enable conditional compilation for platform-specific features and optional dependencies.

Sources: Inferred from various `#ifdef` directives in provided files

### Compiler-Specific Intrinsics

SEAL provides unified interfaces for compiler intrinsics:

```
// Most significant bit index (fast bit scan)
#if SEAL_COMPILER == SEAL_COMPILER_MSVC
    #define SEAL_MSB_INDEX_UINT64(result, value) _BitScanReverse64(result, value)
#elif SEAL_COMPILER == SEAL_COMPILER_GCC || SEAL_COMPILER == SEAL_COMPILER_CLANG
    #define SEAL_MSB_INDEX_UINT64(result, value) \
        *result = 63UL - __builtin_clzll(value)
#else
    #define SEAL_MSB_INDEX_UINT64(result, value) \
        get_msb_index_generic(result, value)
#endif
```

This pattern is repeated for:

* Aligned memory allocation (`SEAL_MALLOC`, `SEAL_FREE`)
* Likely/unlikely branch hints (for optimization)
* Memory barriers (for thread safety)

Sources: [native/src/seal/util/common.h L435-L457](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/common.h#L435-L457)

### C++17 Feature Detection

SEAL uses C++17 features when available but provides fallbacks for C++14:

```
#ifdef SEAL_USE_IF_CONSTEXPR
    #define SEAL_IF_CONSTEXPR if constexpr
#else
    #define SEAL_IF_CONSTEXPR if
#endif

#ifdef SEAL_USE_MAYBE_UNUSED
    #define SEAL_MAYBE_UNUSED [[maybe_unused]]
#else
    #define SEAL_MAYBE_UNUSED
#endif
```

The `SEAL_IF_CONSTEXPR` macro is particularly important as it enables compile-time branch elimination in template code, improving performance and reducing code size.

Sources: Inferred from usage in [native/src/seal/util/common.h L140-L416](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/common.h#L140-L416)

---

## Integration with Other Systems

### Memory Management Integration

All major SEAL components accept optional `MemoryPoolHandle` parameters:

```
// Evaluator with custom pool
Evaluator evaluator(context, pool);

// Temporary allocations in operations
evaluator.multiply(ct1, ct2, result, pool);
```

The memory system integrates with:

* **Ciphertext/Plaintext**: Store pool handle for internal allocations
* **DynArray**: Template container that uses pools
* **Iterator system**: RNSIter, PolyIter use pool-allocated temporaries

Sources: Inferred from parameter signatures throughout codebase

### Random Generation Integration

PRNGs are used throughout SEAL for:

```
// Key generation
KeyGenerator keygen(context);  // Uses default factory
keygen.create_public_key(public_key);  // Internally uses PRNG for random polynomials

// Symmetric encryption
Encryptor encryptor(context, secret_key);  // Can accept custom PRNG factory
encryptor.encrypt_symmetric(plaintext, ciphertext);
```

Custom PRNG factories can be provided for:

* Deterministic testing
* Hardware RNG integration
* Audit/compliance requirements

Sources: [native/src/seal/randomgen.h L411-L498](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/randomgen.h#L411-L498)

### Serialization Integration

Every SEAL object that needs persistence implements the serialization interface:

```mermaid
flowchart TD

subgraph Parameter_Objects ["Parameter Objects"]
end

subgraph Key_Objects ["Key Objects"]
end

subgraph Data_Objects ["Data Objects"]
end

Serializable["Serializable<T>CRTP Pattern"]
CT["Ciphertext"]
PT["Plaintext"]
SK["SecretKey"]
PK["PublicKey"]
RLK["RelinKeys"]
GLK["GaloisKeys"]
EP["EncryptionParameters"]
URGInfo["UniformRandomGeneratorInfo"]

    Serializable --> CT
    Serializable --> PT
    Serializable --> SK
    Serializable --> PK
    Serializable --> RLK
    Serializable --> GLK
    Serializable --> EP
    Serializable --> URGInfo
```

**Serializable Object Hierarchy**

All objects follow the same pattern:

1. Implement `save_members(stream)` and `load_members(stream, version)`
2. Inherit from `Serializable<T>` (CRTP)
3. Automatically gain `save()` and `load()` overloads for streams, memory buffers, etc.

Sources: Inferred from [native/src/seal/plaintext.cpp L204-L302](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/plaintext.cpp#L204-L302)

 [native/src/seal/kswitchkeys.cpp L42-L144](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/kswitchkeys.cpp#L42-L144)

---

## Cross-Platform Considerations

### Platform-Specific Implementations

SEAL handles platform differences primarily in:

1. **Random number generation**

* Windows: `BCryptGenRandom()` API
* Unix-like: `/dev/urandom` device
* Fallback: `std::random_device` (with warning)
2. **Memory allocation**

* Windows: `_aligned_malloc()`, `_aligned_free()`
* POSIX: `posix_memalign()`, `free()`
* Generic: `new[]`, `delete[]` (no alignment)
3. **Thread-local storage**

* C++11 `thread_local` on all platforms
* Disabled for C++/CLI (.NET interop) via `_M_CEE` macro
4. **Endianness**

* SEAL assumes little-endian for serialization
* Big-endian systems not currently supported

Sources: [native/src/seal/randomgen.cpp L32-L97](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/randomgen.cpp#L32-L97)

### Security Considerations

The utility infrastructure implements several security-focused features:

1. **Memory clearing**: `seal_memzero()` prevents compiler optimization of security-critical memory clears
2. **PRNG seeding**: Uses cryptographically secure OS random sources
3. **Seed zeroing**: Shake256PRNG zeros seed buffers after use
4. **Clear-on-destruction pools**: Optional flag for `MemoryPoolHandle::New(clear_on_destruction)`
5. **Overflow detection**: Safe arithmetic prevents integer overflow bugs

Sources: [native/src/seal/util/common.h

581](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/common.h#L581-L581)

 [native/src/seal/randomgen.cpp L213-L224](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/randomgen.cpp#L213-L224)

 [native/src/seal/memorymanager.h L160-L163](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/memorymanager.h#L160-L163)