# Custom PRNG Implementation

> **Relevant source files**
> * [native/src/seal/decryptor.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/decryptor.cpp)
> * [native/src/seal/decryptor.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/decryptor.h)
> * [native/src/seal/encryptor.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/encryptor.cpp)
> * [native/src/seal/encryptor.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/encryptor.h)
> * [native/src/seal/keygenerator.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/keygenerator.cpp)
> * [native/src/seal/keygenerator.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/keygenerator.h)
> * [native/src/seal/randomgen.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/randomgen.cpp)
> * [native/src/seal/randomgen.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/randomgen.h)
> * [native/src/seal/util/hash.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/hash.h)
> * [native/src/seal/util/rlwe.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/rlwe.cpp)
> * [native/src/seal/util/rlwe.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/rlwe.h)
> * [native/src/seal/util/scalingvariant.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/scalingvariant.cpp)
> * [native/src/seal/util/scalingvariant.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/scalingvariant.h)

This page provides a guide for implementing custom pseudo-random number generators (PRNGs) in Microsoft SEAL. Users who need to integrate specific randomness sources for compliance, security, or testing purposes can extend SEAL's PRNG interfaces to use their own random number generation implementations.

For information about how randomness is used throughout SEAL's cryptographic operations, see [Random Number Generation](/pfsongzw/SEAL/6.2-random-number-generation). For details on memory management of PRNG-related objects, see [Memory Management](/pfsongzw/SEAL/6.1-memory-management).

## Purpose and Scope

This document covers:

* The PRNG class hierarchy and design pattern in SEAL
* Requirements for implementing custom `UniformRandomGenerator` and `UniformRandomGeneratorFactory` classes
* Serialization support through `UniformRandomGeneratorInfo`
* Integration of custom PRNGs with SEAL's encryption parameters
* Thread safety considerations for PRNG implementations

## PRNG Architecture Overview

SEAL uses a factory pattern to create PRNG instances. The architecture separates the PRNG implementation (`UniformRandomGenerator`), the factory that creates instances (`UniformRandomGeneratorFactory`), and the serialization metadata (`UniformRandomGeneratorInfo`).

**PRNG Class Hierarchy**

```mermaid
classDiagram
    class UniformRandomGenerator {
        «abstract»
        #seed_: DynArray<uint64_t>
        #buffer_: DynArray<seal_byte>
        #buffer_head_: seal_byte
        +UniformRandomGenerator(prng_seed_type)
        +generate(byte_count, destination)
        +generate() : uint32_t
        +refresh()
        +info() : UniformRandomGeneratorInfo
        #refill_buffer() : void
        #type() : prng_type
    }
    class UniformRandomGeneratorFactory {
        «abstract»
        #default_seed_: prng_seed_type
        #use_random_seed_: bool
        +UniformRandomGeneratorFactory()
        +UniformRandomGeneratorFactory(default_seed)
        +create() : shared_ptr<UniformRandomGenerator>
        +create(seed) : shared_ptr<UniformRandomGenerator>
        #create_impl(seed) : shared_ptr<UniformRandomGenerator>
        +DefaultFactory() : shared_ptr<UniformRandomGeneratorFactory>
    }
    class UniformRandomGeneratorInfo {
        +type_: prng_type
        +seed_: prng_seed_type
        +UniformRandomGeneratorInfo()
        +UniformRandomGeneratorInfo(type, seed)
        +make_prng() : shared_ptr<UniformRandomGenerator>
        +has_valid_prng_type() : bool
        +save(stream) : streamoff
        +load(stream) : streamoff
    }
    class Blake2xbPRNG {
        -counter_: uint64_t
        +Blake2xbPRNG(seed)
        #refill_buffer() : void
        #type() : prng_type
    }
    class Shake256PRNG {
        -counter_: uint64_t
        +Shake256PRNG(seed)
        #refill_buffer() : void
        #type() : prng_type
    }
    class Blake2xbPRNGFactory {
        +Blake2xbPRNGFactory()
        +Blake2xbPRNGFactory(default_seed)
        #create_impl(seed) : shared_ptr<UniformRandomGenerator>
    }
    class Shake256PRNGFactory {
        +Shake256PRNGFactory()
        +Shake256PRNGFactory(default_seed)
        #create_impl(seed) : shared_ptr<UniformRandomGenerator>
    }
    UniformRandomGenerator -- Blake2xbPRNG : creates
    UniformRandomGenerator -- Shake256PRNG : creates
    UniformRandomGeneratorFactory -- Blake2xbPRNGFactory : creates
    UniformRandomGeneratorFactory -- Shake256PRNGFactory
    UniformRandomGeneratorInfo --> UniformRandomGenerator
    Blake2xbPRNGFactory --> Blake2xbPRNG
    Shake256PRNGFactory --> Shake256PRNG
```

Sources: [native/src/seal/randomgen.h L313-L404](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/randomgen.h#L313-L404)

 [native/src/seal/randomgen.h L411-L498](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/randomgen.h#L411-L498)

 [native/src/seal/randomgen.h L56-L305](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/randomgen.h#L56-L305)

 [native/src/seal/randomgen.h L504-L638](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/randomgen.h#L504-L638)

## UniformRandomGenerator Interface

The `UniformRandomGenerator` class is the base class for all PRNG implementations in SEAL. It provides buffered random number generation with a 4096-byte internal buffer.

**Core Components**

| Component | Type | Purpose |
| --- | --- | --- |
| `seed_` | `DynArray<uint64_t>` | 512-bit seed stored in secure memory (cleared on destruction) |
| `buffer_` | `DynArray<seal_byte>` | Internal 4096-byte buffer for generated randomness |
| `buffer_head_` | `seal_byte*` | Current position in buffer |
| `mutex_` | `std::mutex` | Protects buffer access for thread safety |

**Key Methods**

| Method | Description |
| --- | --- |
| `generate(byte_count, destination)` | Fills destination buffer with randomness, automatically refilling internal buffer as needed |
| `generate()` | Returns a single `uint32_t` random value |
| `refresh()` | Discards current buffer contents and refills with fresh randomness |
| `info()` | Returns `UniformRandomGeneratorInfo` containing seed and type |
| `refill_buffer()` | **Abstract method**: Must be implemented to fill internal buffer with randomness |
| `type()` | **Abstract method**: Must return the `prng_type` identifier |

**Buffering Mechanism**

The `generate()` method automatically handles buffer management:

```mermaid
flowchart TD

Start["generate(byte_count, destination)"]
AcquireLock["Acquire mutex lock"]
Loop["bytes_remaining > 0?"]
CalcCopy["current_bytes = min(bytes_remaining, buffer_available)"]
CopyBytes["Copy current_bytes to destination"]
UpdatePtrs["Update buffer_head and destination"]
CheckEmpty["buffer_head == buffer_end?"]
Refill["Call refill_buffer()"]
ResetHead["buffer_head = buffer_begin"]
ReleaseLock["Release mutex lock"]
End["Return"]

    Start --> AcquireLock
    AcquireLock --> Loop
    Loop --> CalcCopy
    CalcCopy --> CopyBytes
    CopyBytes --> UpdatePtrs
    UpdatePtrs --> CheckEmpty
    CheckEmpty --> Refill
    Refill --> ResetHead
    ResetHead --> Loop
    CheckEmpty --> Loop
    Loop --> ReleaseLock
    ReleaseLock --> End
```

Sources: [native/src/seal/randomgen.h L313-L404](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/randomgen.h#L313-L404)

 [native/src/seal/randomgen.cpp L176-L193](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/randomgen.cpp#L176-L193)

## UniformRandomGeneratorFactory Interface

The `UniformRandomGeneratorFactory` class creates `UniformRandomGenerator` instances. It supports both random seeding (for production use) and fixed seeding (for deterministic testing).

**Construction Modes**

| Constructor | Behavior |
| --- | --- |
| `UniformRandomGeneratorFactory()` | Creates factory that generates random seeds via `random_bytes()` |
| `UniformRandomGeneratorFactory(default_seed)` | Creates factory that uses fixed seed for all generators (for testing only) |

**Factory Methods**

| Method | Description |
| --- | --- |
| `create()` | Creates generator with random seed (if `use_random_seed_`) or default seed |
| `create(seed)` | Creates generator with specified seed, overriding factory default |
| `create_impl(seed)` | **Abstract method**: Must create and return specific PRNG implementation |
| `DefaultFactory()` | **Static**: Returns the global default factory instance |

**Default Factory Pattern**

SEAL uses a singleton default factory:

```mermaid
flowchart TD

User["User Code"]
DefaultFactory["UniformRandomGeneratorFactory::DefaultFactory()"]
Singleton["static shared_ptrBlake2xbPRNGFactory"]
EncParams["EncryptionParameters::random_generator()"]
KeyGen["KeyGenerator"]
Encryptor["Encryptor"]
Create["factory->create()"]
Instance["shared_ptr"]

    User --> DefaultFactory
    DefaultFactory --> Singleton
    Singleton --> EncParams
    EncParams --> KeyGen
    EncParams --> Encryptor
    KeyGen --> Create
    Encryptor --> Create
    Create --> Instance
```

Sources: [native/src/seal/randomgen.h L411-L498](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/randomgen.h#L411-L498)

 [native/src/seal/randomgen.cpp L195-L199](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/randomgen.cpp#L195-L199)

## UniformRandomGeneratorInfo and Serialization

The `UniformRandomGeneratorInfo` class provides serialization support for PRNG state. It stores the PRNG type and seed, allowing reconstruction of identical PRNGs for seeded key generation and ciphertext expansion.

**Structure**

| Field | Type | Size | Purpose |
| --- | --- | --- | --- |
| `type_` | `prng_type` | 1 byte | Identifies PRNG algorithm (`blake2xb`, `shake256`, or `unknown`) |
| `seed_` | `prng_seed_type` | 64 bytes | 512-bit seed value |

**Supported PRNG Types**

```
enum class prng_type : uint8_t {
    unknown = 0,
    blake2xb = 1,
    shake256 = 2
};
```

**Key Methods**

| Method | Description |
| --- | --- |
| `make_prng()` | Creates new `UniformRandomGenerator` instance from stored type and seed |
| `has_valid_prng_type()` | Returns `true` if type is `blake2xb`, `shake256`, or `unknown` |
| `save(stream)` / `save(buffer, size)` | Serializes type and seed to stream or memory |
| `load(stream)` / `load(buffer, size)` | Deserializes type and seed from stream or memory |
| `SaveSize(compr_mode)` | Returns size of serialized representation |

**Serialization Format**

```mermaid
flowchart TD

Header["SEALHeader"]
Type["prng_type(1 byte)"]
Seed["prng_seed_type(64 bytes)"]
Optional["OptionalCompression"]

    Header --> Type
    Type --> Seed
    Seed --> Optional
```

Sources: [native/src/seal/randomgen.h L56-L305](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/randomgen.h#L56-L305)

 [native/src/seal/randomgen.cpp L99-L158](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/randomgen.cpp#L99-L158)

## Implementing a Custom PRNG

To implement a custom PRNG, create subclasses of both `UniformRandomGenerator` and `UniformRandomGeneratorFactory`.

**Step 1: Define PRNG Type**

If your PRNG needs serialization support, add a new `prng_type` enum value and update `UniformRandomGeneratorInfo::has_valid_prng_type()` and `UniformRandomGeneratorInfo::make_prng()`.

**Step 2: Implement UniformRandomGenerator Subclass**

```
class CustomPRNG : public UniformRandomGenerator {
public:
    CustomPRNG(prng_seed_type seed) 
        : UniformRandomGenerator(seed), counter_(0) {}
    
    ~CustomPRNG() = default;

protected:
    prng_type type() const noexcept override {
        return prng_type::unknown;  // or custom value
    }
    
    void refill_buffer() override {
        // Fill buffer_begin_ to buffer_end_ with randomness
        // Use seed_ as the seed value
        // Use buffer_size_ (4096) as the buffer size
        
        // Example structure:
        // 1. Combine seed_ with counter_ or other state
        // 2. Run your PRNG algorithm to fill buffer
        // 3. Update internal state (e.g., increment counter_)
        
        // Access protected members:
        // - seed_: const DynArray<uint64_t> (64 bytes / 8 uint64_t values)
        // - buffer_begin_: seal_byte* const
        // - buffer_end_: seal_byte* const  
        // - buffer_size_: const size_t (always 4096)
    }

private:
    uint64_t counter_;  // Example state
    // Add your PRNG-specific state here
};
```

**Step 3: Implement UniformRandomGeneratorFactory Subclass**

```
class CustomPRNGFactory : public UniformRandomGeneratorFactory {
public:
    CustomPRNGFactory() : UniformRandomGeneratorFactory() {}
    
    CustomPRNGFactory(prng_seed_type default_seed) 
        : UniformRandomGeneratorFactory(default_seed) {}
    
    ~CustomPRNGFactory() = default;

protected:
    auto create_impl(prng_seed_type seed) 
        -> std::shared_ptr<UniformRandomGenerator> override {
        return std::make_shared<CustomPRNG>(seed);
    }
};
```

**Step 4: Test Your Implementation**

Verify your PRNG:

1. **Randomness Quality**: Use statistical tests (e.g., TestU01, Dieharder) on output
2. **Buffer Refill**: Ensure `refill_buffer()` correctly fills entire buffer
3. **Seed Uniqueness**: Verify different seeds produce different sequences
4. **Thread Safety**: Test concurrent access via `generate()` (mutex is handled automatically)
5. **Memory Safety**: Ensure secure memory clearing (base class handles this for `seed_`)

Sources: [native/src/seal/randomgen.h L504-L638](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/randomgen.h#L504-L638)

## Integration with SEAL

Custom PRNGs integrate with SEAL through the `EncryptionParameters` class.

**Setting a Custom PRNG Factory**

```mermaid
flowchart TD

CreateFactory["Create CustomPRNGFactory instance"]
CreateEncParams["Create EncryptionParameters"]
SetFactory["parms.set_random_generator(factory)"]
CreateContext["Create SEALContext(parms)"]
UseInOps["PRNG used in:- KeyGenerator- Encryptor- Key generation- Encryption operations"]

    CreateFactory --> CreateEncParams
    CreateEncParams --> SetFactory
    SetFactory --> CreateContext
    CreateContext --> UseInOps
```

**Usage in Key Generation**

When `KeyGenerator` generates a secret key, it obtains a PRNG instance from the factory:

[native/src/seal/keygenerator.cpp

74](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/keygenerator.cpp#L74-L74)

```
sample_poly_ternary(parms.random_generator()->create(), parms, secret_key);
```

**Usage in Encryption**

The `Encryptor` uses PRNGs in two ways:

1. **Asymmetric Encryption**: Single PRNG for sampling noise and ephemeral values
[native/src/seal/util/rlwe.cpp

223](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/rlwe.cpp#L223-L223)

```
auto prng = parms.random_generator()->create();
```
2. **Symmetric Encryption with Seeding**: Two PRNGs - one for seed generation, one for uniform sampling
[native/src/seal/util/rlwe.cpp L321-L328](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/rlwe.cpp#L321-L328)

```
auto bootstrap_prng = parms.random_generator()->create();
// ... sample public seed ...
auto ciphertext_prng = UniformRandomGeneratorFactory::DefaultFactory()->create(public_prng_seed);
```

**PRNG Usage Throughout SEAL**

| Operation | Function | PRNG Usage |
| --- | --- | --- |
| Secret Key Generation | `KeyGenerator::generate_sk()` | Samples ternary polynomial via `sample_poly_ternary()` |
| Public Key Generation | `KeyGenerator::generate_pk()` | Encrypts zero using `encrypt_zero_symmetric()` |
| Relinearization Keys | `KeyGenerator::generate_one_kswitch_key()` | Encrypts zero using `encrypt_zero_symmetric()` |
| Galois Keys | `KeyGenerator::generate_one_kswitch_key()` | Encrypts zero using `encrypt_zero_symmetric()` |
| Asymmetric Encryption | `encrypt_zero_asymmetric()` | Samples ternary `u` and noise via `sample_poly_ternary()` and `SEAL_NOISE_SAMPLER` |
| Symmetric Encryption | `encrypt_zero_symmetric()` | Samples uniform `a` via `sample_poly_uniform()` and noise |

**Noise Sampling**

The `SEAL_NOISE_SAMPLER` macro (defined in [native/src/seal/util/defines.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/defines.h)

) selects the noise distribution:

* `sample_poly_normal()`: Gaussian distribution (default)
* `sample_poly_cbd()`: Centered binomial distribution (if configured)

Sources: [native/src/seal/keygenerator.cpp

74](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/keygenerator.cpp#L74-L74)

 [native/src/seal/util/rlwe.cpp

223](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/rlwe.cpp#L223-L223)

 [native/src/seal/util/rlwe.cpp L321-L328](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/rlwe.cpp#L321-L328)

 [native/src/seal/encryptor.cpp

223](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/encryptor.cpp#L223-L223)

## Built-in PRNG Implementations

SEAL provides two standard PRNG implementations based on cryptographic hash functions.

**Blake2xbPRNG**

Uses BLAKE2Xb, an extendable-output function (XOF) based on BLAKE2b.

| Property | Value |
| --- | --- |
| Algorithm | BLAKE2Xb |
| Seed Size | 512 bits (64 bytes) |
| Buffer Refill | `blake2xb(buffer, buffer_size, &counter, sizeof(counter), seed, seed_size)` |
| State | 64-bit counter incremented after each buffer refill |
| Performance | Highly optimized, good for general use |

Implementation: [native/src/seal/randomgen.cpp L201-L211](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/randomgen.cpp#L201-L211)

**Shake256PRNG**

Uses SHAKE-256, a member of the SHA-3 family with variable output length.

| Property | Value |
| --- | --- |
| Algorithm | SHAKE-256 |
| Seed Size | 512 bits (64 bytes) |
| Buffer Refill | `shake256(buffer, buffer_size, seed_extended, seed_extended_size)` |
| State | 64-bit counter appended to seed for each buffer refill |
| Performance | FIPS-approved, suitable for compliance requirements |

Implementation: [native/src/seal/randomgen.cpp L213-L224](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/randomgen.cpp#L213-L224)

**Selection Criteria**

| Criterion | Blake2xb | Shake256 |
| --- | --- | --- |
| Speed | Faster | Slower |
| Standards Compliance | Not FIPS | FIPS 202 approved |
| Default | Yes | No |
| Use Case | General purpose | Compliance-critical |

The default PRNG factory is defined by the `SEAL_DEFAULT_PRNG_FACTORY` macro, which expands to `Blake2xbPRNGFactory` by default.

Sources: [native/src/seal/randomgen.cpp L201-L224](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/randomgen.cpp#L201-L224)

 [native/src/seal/randomgen.h L504-L638](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/randomgen.h#L504-L638)

## Thread Safety Considerations

The `UniformRandomGenerator` base class provides thread-safe `generate()` methods through an internal mutex.

**Thread Safety Guarantees**

| Component | Thread Safety | Notes |
| --- | --- | --- |
| `UniformRandomGenerator::generate()` | **Thread-safe** | Protected by `std::mutex` |
| `UniformRandomGenerator::refresh()` | **Thread-safe** | Protected by `std::mutex` |
| `UniformRandomGeneratorFactory::create()` | **Thread-safe** | Creates independent instances |
| Multiple PRNG instances | **Independent** | Each has its own mutex and state |

**Concurrent Usage Patterns**

```mermaid
flowchart TD

SharedFactory["Shared UniformRandomGeneratorFactory"]
Thread1["Thread 1calls create()"]
Thread2["Thread 2calls create()"]
Thread3["Thread 3calls create()"]
Instance1["UniformRandomGeneratorInstance 1"]
Instance2["UniformRandomGeneratorInstance 2"]
Instance3["UniformRandomGeneratorInstance 3"]
Gen1["generate()(thread-safe)"]
Gen2["generate()(thread-safe)"]
Gen3["generate()(thread-safe)"]

    SharedFactory --> Thread1
    SharedFactory --> Thread2
    SharedFactory --> Thread3
    Thread1 --> Instance1
    Thread2 --> Instance2
    Thread3 --> Instance3
    Instance1 --> Gen1
    Instance2 --> Gen2
    Instance3 --> Gen3
```

**Best Practices**

1. **Shared Factory, Separate Instances**: Share one factory across threads, but create separate PRNG instances per thread for best performance
2. **Thread-Local Instances**: Store PRNG instances in thread-local storage to avoid mutex contention
3. **Avoid Shared PRNGs**: While thread-safe, sharing a single PRNG across threads creates serialization bottlenecks
4. **Memory Pool Coordination**: When using custom PRNGs with thread-local memory pools, ensure proper pool lifetime management

**Implementation Note**: The `refill_buffer()` method is always called while the mutex is held, so implementations do not need to provide additional synchronization.

For more information on multi-threaded usage of SEAL objects, see [Thread Safety and Multi-threading](/pfsongzw/SEAL/8.2-thread-safety-and-multi-threading).

Sources: [native/src/seal/randomgen.h L313-L404](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/randomgen.h#L313-L404)

 [native/src/seal/randomgen.cpp L176-L193](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/randomgen.cpp#L176-L193)