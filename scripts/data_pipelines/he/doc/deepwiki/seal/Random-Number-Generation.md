# Random Number Generation

> **Relevant source files**
> * [native/src/seal/decryptor.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/decryptor.cpp)
> * [native/src/seal/decryptor.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/decryptor.h)
> * [native/src/seal/encryptor.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/encryptor.cpp)
> * [native/src/seal/encryptor.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/encryptor.h)
> * [native/src/seal/keygenerator.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/keygenerator.cpp)
> * [native/src/seal/keygenerator.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/keygenerator.h)
> * [native/src/seal/randomgen.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/randomgen.cpp)
> * [native/src/seal/randomgen.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/randomgen.h)
> * [native/src/seal/util/common.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/common.cpp)
> * [native/src/seal/util/config.h.in](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/config.h.in)
> * [native/src/seal/util/croots.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/croots.cpp)
> * [native/src/seal/util/croots.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/croots.h)
> * [native/src/seal/util/galois.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/galois.cpp)
> * [native/src/seal/util/galois.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/galois.h)
> * [native/src/seal/util/hash.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/hash.cpp)
> * [native/src/seal/util/hash.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/hash.h)
> * [native/src/seal/util/mempool.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/mempool.cpp)
> * [native/src/seal/util/rlwe.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/rlwe.cpp)
> * [native/src/seal/util/rlwe.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/rlwe.h)
> * [native/src/seal/util/scalingvariant.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/scalingvariant.cpp)
> * [native/src/seal/util/scalingvariant.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/scalingvariant.h)
> * [native/src/seal/util/uintcore.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/uintcore.h)

This page documents SEAL's random number generation infrastructure, including system randomness sources, pseudo-random number generator (PRNG) implementations, and their integration into cryptographic operations. For information about memory management used by PRNGs, see [Memory Management](/pfsongzw/SEAL/6.1-memory-management). For details on how PRNGs are used during encryption and key generation, see [Encryptor and Decryptor](/pfsongzw/SEAL/4.1-encryptor-and-decryptor) and [KeyGenerator](/pfsongzw/SEAL/4.2-keygenerator).

## Purpose and Scope

Random number generation is critical to SEAL's security. This page covers:

* System-level randomness acquisition (`random_bytes`)
* PRNG interface design (`UniformRandomGenerator`)
* Concrete PRNG implementations (Blake2xb, SHAKE-256)
* Factory pattern for PRNG instantiation
* Integration with cryptographic operations (key generation, encryption, polynomial sampling)
* Seeding strategies and serialization support

## System Random Number Generation

SEAL uses platform-specific cryptographically secure random number generators to obtain true randomness for seeding PRNGs.

### random_bytes Function

```mermaid
flowchart TD

subgraph PlatformSpecific_Implementation ["Platform-Specific Implementation"]
end

App["Application Code"]
RandomBytes["random_bytes(buf, count)"]
Windows["Windows:BCryptGenRandomFallback: RtlGenRandom"]
Unix["Unix-like:/dev/urandom"]
Other["Other:std::random_device(warning issued)"]

    App --> RandomBytes
    RandomBytes --> Windows
    RandomBytes --> Unix
    RandomBytes --> Other
```

**Sources:** [native/src/seal/randomgen.cpp L32-L97](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/randomgen.cpp#L32-L97)

The `random_bytes` function provides the fundamental interface to system randomness:

| Platform | Primary Method | Fallback | Notes |
| --- | --- | --- | --- |
| Windows | `BCryptGenRandom` | `RtlGenRandom` (ADVAPI32.DLL) | Prefers modern CNG API |
| Unix-like | `/dev/urandom` | None | Standard POSIX approach |
| Other | `std::random_device` | None | Issues security warning at compile time |

**Implementation Details:**

* Windows implementation [native/src/seal/randomgen.cpp L47-L81](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/randomgen.cpp#L47-L81)

 tries `BCryptGenRandom` first, then falls back to `RtlGenRandom` if that fails
* Unix implementation [native/src/seal/randomgen.cpp L34-L46](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/randomgen.cpp#L34-L46)

 reads from `/dev/urandom` in 4-byte chunks
* Error codes preserved in `last_bcrypt_error` and `last_genrandom_error` for diagnostics

**Sources:** [native/src/seal/randomgen.cpp L32-L97](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/randomgen.cpp#L32-L97)

 [native/src/seal/randomgen.h L39-L51](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/randomgen.h#L39-L51)

## PRNG Architecture

### Core Types and Constants

```mermaid
classDiagram
    class prng_seed_type {
        «type alias»
        array<uint64_t, 8>
    }
    class prng_type {
        «enumeration»
        unknown = 0
        blake2xb = 1
        shake256 = 2
    }
    class Constants {
        prng_seed_uint64_count = 8
        prng_seed_byte_count = 64
        buffer_size_ = 4096
    }
```

**Sources:** [native/src/seal/randomgen.h L20-L36](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/randomgen.h#L20-L36)

 [native/src/seal/randomgen.h

391](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/randomgen.h#L391-L391)

### UniformRandomGenerator Class Hierarchy

```mermaid
classDiagram
    class UniformRandomGenerator {
        «abstract»
        #seed_: DynArray<uint64_t>
        #buffer_: DynArray<seal_byte>
        #buffer_size_: size_t = 4096
        #buffer_head_: seal_byte
        #mutex_: mutex
        +UniformRandomGenerator(prng_seed_type)
        +generate(byte_count, destination)
        +generate() : uint32_t
        +refresh()
        +info() : UniformRandomGeneratorInfo
        +seed() : prng_seed_type
        #refill_buffer() : void
        #type() : prng_type
    }
    class Blake2xbPRNG {
        -counter_: uint64_t
        +Blake2xbPRNG(prng_seed_type)
        #refill_buffer() : void
        #type() : prng_type
    }
    class Shake256PRNG {
        -counter_: uint64_t
        +Shake256PRNG(prng_seed_type)
        #refill_buffer() : void
        #type() : prng_type
    }
    UniformRandomGenerator -- Blake2xbPRNG
    UniformRandomGenerator -- Shake256PRNG
```

**Sources:** [native/src/seal/randomgen.h L313-L404](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/randomgen.h#L313-L404)

 [native/src/seal/randomgen.h L504-L530](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/randomgen.h#L504-L530)

 [native/src/seal/randomgen.h L574-L600](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/randomgen.h#L574-L600)

### Buffer Management and Thread Safety

The `UniformRandomGenerator` uses a buffered approach for efficiency:

1. **Initialization**: Allocates 4KB buffer using `MemoryManager` with `mm_force_new` and `clear_on_destruction` flags [native/src/seal/randomgen.h L321-L333](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/randomgen.h#L321-L333)
2. **Generation**: `generate()` method copies bytes from buffer, refilling when exhausted [native/src/seal/randomgen.cpp L176-L193](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/randomgen.cpp#L176-L193)
3. **Thread Safety**: All operations protected by `std::mutex` [native/src/seal/randomgen.cpp

178](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/randomgen.cpp#L178-L178)
4. **Memory Security**: Seed stored in secure memory pool that zeros on destruction [native/src/seal/randomgen.h L324-L330](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/randomgen.h#L324-L330)

```
#mermaid-1zt7em3x5t8{font-family:ui-sans-serif,-apple-system,system-ui,Segoe UI,Helvetica;font-size:16px;fill:#333;}@keyframes edge-animation-frame{from{stroke-dashoffset:0;}}@keyframes dash{to{stroke-dashoffset:0;}}#mermaid-1zt7em3x5t8 .edge-animation-slow{stroke-dasharray:9,5!important;stroke-dashoffset:900;animation:dash 50s linear infinite;stroke-linecap:round;}#mermaid-1zt7em3x5t8 .edge-animation-fast{stroke-dasharray:9,5!important;stroke-dashoffset:900;animation:dash 20s linear infinite;stroke-linecap:round;}#mermaid-1zt7em3x5t8 .error-icon{fill:#dddddd;}#mermaid-1zt7em3x5t8 .error-text{fill:#222222;stroke:#222222;}#mermaid-1zt7em3x5t8 .edge-thickness-normal{stroke-width:1px;}#mermaid-1zt7em3x5t8 .edge-thickness-thick{stroke-width:3.5px;}#mermaid-1zt7em3x5t8 .edge-pattern-solid{stroke-dasharray:0;}#mermaid-1zt7em3x5t8 .edge-thickness-invisible{stroke-width:0;fill:none;}#mermaid-1zt7em3x5t8 .edge-pattern-dashed{stroke-dasharray:3;}#mermaid-1zt7em3x5t8 .edge-pattern-dotted{stroke-dasharray:2;}#mermaid-1zt7em3x5t8 .marker{fill:#999;stroke:#999;}#mermaid-1zt7em3x5t8 .marker.cross{stroke:#999;}#mermaid-1zt7em3x5t8 svg{font-family:ui-sans-serif,-apple-system,system-ui,Segoe UI,Helvetica;font-size:16px;}#mermaid-1zt7em3x5t8 p{margin:0;}#mermaid-1zt7em3x5t8 defs #statediagram-barbEnd{fill:#999;stroke:#999;}#mermaid-1zt7em3x5t8 g.stateGroup text{fill:#dddddd;stroke:none;font-size:10px;}#mermaid-1zt7em3x5t8 g.stateGroup text{fill:#333;stroke:none;font-size:10px;}#mermaid-1zt7em3x5t8 g.stateGroup .state-title{font-weight:bolder;fill:#333;}#mermaid-1zt7em3x5t8 g.stateGroup rect{fill:#ffffff;stroke:#dddddd;}#mermaid-1zt7em3x5t8 g.stateGroup line{stroke:#999;stroke-width:1;}#mermaid-1zt7em3x5t8 .transition{stroke:#999;stroke-width:1;fill:none;}#mermaid-1zt7em3x5t8 .stateGroup .composit{fill:#f4f4f4;border-bottom:1px;}#mermaid-1zt7em3x5t8 .stateGroup .alt-composit{fill:#e0e0e0;border-bottom:1px;}#mermaid-1zt7em3x5t8 .state-note{stroke:#e6d280;fill:#fff5ad;}#mermaid-1zt7em3x5t8 .state-note text{fill:#333;stroke:none;font-size:10px;}#mermaid-1zt7em3x5t8 .stateLabel .box{stroke:none;stroke-width:0;fill:#ffffff;opacity:0.5;}#mermaid-1zt7em3x5t8 .edgeLabel .label rect{fill:#ffffff;opacity:0.5;}#mermaid-1zt7em3x5t8 .edgeLabel{background-color:#ffffff;text-align:center;}#mermaid-1zt7em3x5t8 .edgeLabel p{background-color:#ffffff;}#mermaid-1zt7em3x5t8 .edgeLabel rect{opacity:0.5;background-color:#ffffff;fill:#ffffff;}#mermaid-1zt7em3x5t8 .edgeLabel .label text{fill:#333;}#mermaid-1zt7em3x5t8 .label div .edgeLabel{color:#333;}#mermaid-1zt7em3x5t8 .stateLabel text{fill:#333;font-size:10px;font-weight:bold;}#mermaid-1zt7em3x5t8 .node circle.state-start{fill:#999;stroke:#999;}#mermaid-1zt7em3x5t8 .node .fork-join{fill:#999;stroke:#999;}#mermaid-1zt7em3x5t8 .node circle.state-end{fill:#dddddd;stroke:#f4f4f4;stroke-width:1.5;}#mermaid-1zt7em3x5t8 .end-state-inner{fill:#f4f4f4;stroke-width:1.5;}#mermaid-1zt7em3x5t8 .node rect{fill:#ffffff;stroke:#dddddd;stroke-width:1px;}#mermaid-1zt7em3x5t8 .node polygon{fill:#ffffff;stroke:#dddddd;stroke-width:1px;}#mermaid-1zt7em3x5t8 #statediagram-barbEnd{fill:#999;}#mermaid-1zt7em3x5t8 .statediagram-cluster rect{fill:#ffffff;stroke:#dddddd;stroke-width:1px;}#mermaid-1zt7em3x5t8 .cluster-label,#mermaid-1zt7em3x5t8 .nodeLabel{color:#333;}#mermaid-1zt7em3x5t8 .statediagram-cluster rect.outer{rx:5px;ry:5px;}#mermaid-1zt7em3x5t8 .statediagram-state .divider{stroke:#dddddd;}#mermaid-1zt7em3x5t8 .statediagram-state .title-state{rx:5px;ry:5px;}#mermaid-1zt7em3x5t8 .statediagram-cluster.statediagram-cluster .inner{fill:#f4f4f4;}#mermaid-1zt7em3x5t8 .statediagram-cluster.statediagram-cluster-alt .inner{fill:#f8f8f8;}#mermaid-1zt7em3x5t8 .statediagram-cluster .inner{rx:0;ry:0;}#mermaid-1zt7em3x5t8 .statediagram-state rect.basic{rx:5px;ry:5px;}#mermaid-1zt7em3x5t8 .statediagram-state rect.divider{stroke-dasharray:10,10;fill:#f8f8f8;}#mermaid-1zt7em3x5t8 .note-edge{stroke-dasharray:5;}#mermaid-1zt7em3x5t8 .statediagram-note rect{fill:#fff5ad;stroke:#e6d280;stroke-width:1px;rx:0;ry:0;}#mermaid-1zt7em3x5t8 .statediagram-note rect{fill:#fff5ad;stroke:#e6d280;stroke-width:1px;rx:0;ry:0;}#mermaid-1zt7em3x5t8 .statediagram-note text{fill:#333;}#mermaid-1zt7em3x5t8 .statediagram-note .nodeLabel{color:#333;}#mermaid-1zt7em3x5t8 .statediagram .edgeLabel{color:red;}#mermaid-1zt7em3x5t8 #dependencyStart,#mermaid-1zt7em3x5t8 #dependencyEnd{fill:#999;stroke:#999;stroke-width:1;}#mermaid-1zt7em3x5t8 .statediagramTitleText{text-anchor:middle;font-size:18px;fill:#333;}#mermaid-1zt7em3x5t8 :root{--mermaid-font-family:"trebuchet ms",verdana,arial,sans-serif;}Constructor calls refill_buffer()generate() consumes bytesgenerate() continuesLast bytes consumedrefill_buffer() calledDestructor (zeroes memory)BufferFullBufferPartialBufferEmpty
```

**Sources:** [native/src/seal/randomgen.h L313-L404](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/randomgen.h#L313-L404)

 [native/src/seal/randomgen.cpp L176-L193](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/randomgen.cpp#L176-L193)

## PRNG Implementations

### Blake2xbPRNG

Uses the Blake2xb extendable output function to generate randomness. Blake2xb is the default PRNG in SEAL.

**Algorithm:**

```
output = Blake2xb(
    output_length = 4096 bytes,
    input = counter (8 bytes),
    key = seed (64 bytes)
)
counter++
```

**Implementation:** [native/src/seal/randomgen.cpp L201-L211](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/randomgen.cpp#L201-L211)

The Blake2xb algorithm:

* Takes seed (512 bits) as the key parameter
* Uses incrementing counter as input
* Produces 4096 bytes per invocation
* Increments counter after each buffer refill

**Sources:** [native/src/seal/randomgen.h L504-L530](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/randomgen.h#L504-L530)

 [native/src/seal/randomgen.cpp L201-L211](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/randomgen.cpp#L201-L211)

### Shake256PRNG

Uses SHAKE-256, a SHA-3 extendable output function (XOF).

**Algorithm:**

```
extended_seed = seed || counter  // concatenate
output = SHAKE256(
    input = extended_seed (72 bytes),
    output_length = 4096 bytes
)
counter++
```

**Implementation:** [native/src/seal/randomgen.cpp L213-L224](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/randomgen.cpp#L213-L224)

The SHAKE-256 algorithm:

* Concatenates seed with counter to form extended seed
* Produces 4096 bytes per invocation
* Zeros the extended seed after use for security [native/src/seal/randomgen.cpp

222](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/randomgen.cpp#L222-L222)
* Increments counter after each buffer refill

**Sources:** [native/src/seal/randomgen.h L574-L600](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/randomgen.h#L574-L600)

 [native/src/seal/randomgen.cpp L213-L224](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/randomgen.cpp#L213-L224)

### Performance Characteristics

| PRNG | Hash Function | Buffer Refill | Security | Default |
| --- | --- | --- | --- | --- |
| Blake2xbPRNG | Blake2xb | ~4096 bytes | 256-bit | Yes (configurable) |
| Shake256PRNG | SHAKE-256 | ~4096 bytes | 256-bit | No |

The default PRNG is set at compile time via `SEAL_DEFAULT_PRNG` in [native/src/seal/util/config.h.in

26](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/config.h.in#L26-L26)

**Sources:** [native/src/seal/util/config.h.in

26](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/config.h.in#L26-L26)

## UniformRandomGeneratorInfo and Serialization

The `UniformRandomGeneratorInfo` class encapsulates PRNG state for serialization and reconstruction.

```mermaid
classDiagram
    class UniformRandomGeneratorInfo {
        +type_: prng_type
        +seed_: prng_seed_type
        +UniformRandomGeneratorInfo()
        +UniformRandomGeneratorInfo(type, seed)
        +make_prng() : shared_ptr<UniformRandomGenerator>
        +has_valid_prng_type() : bool
        +save(stream, compr_mode)
        +load(stream)
        +clear()
    }
    class UniformRandomGenerator {
        +info() : UniformRandomGeneratorInfo
    }
    UniformRandomGeneratorInfo --> UniformRandomGenerator : creates
    UniformRandomGenerator --> UniformRandomGeneratorInfo : provides
```

**Key Methods:**

* **make_prng()**: Reconstructs a PRNG instance from type and seed [native/src/seal/randomgen.cpp L160-L174](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/randomgen.cpp#L160-L174)
* **save()/load()**: Serializes PRNG state (type + seed) for deterministic reconstruction [native/src/seal/randomgen.h L225-L295](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/randomgen.h#L225-L295)
* **clear()**: Securely zeroes seed data [native/src/seal/randomgen.h L111-L115](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/randomgen.h#L111-L115)

**Use Cases:**

1. **Seeded Encryption**: Save seed instead of full ciphertext component (size reduction)
2. **Reproducible Operations**: Reconstruct exact PRNG state for debugging
3. **Key Serialization**: Include PRNG info when saving keys

**Sources:** [native/src/seal/randomgen.h L55-L305](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/randomgen.h#L55-L305)

 [native/src/seal/randomgen.cpp L99-L158](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/randomgen.cpp#L99-L158)

 [native/src/seal/randomgen.cpp L160-L174](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/randomgen.cpp#L160-L174)

## Factory Pattern

### UniformRandomGeneratorFactory Hierarchy

```mermaid
classDiagram
    class UniformRandomGeneratorFactory {
        «abstract»
        #default_seed_: prng_seed_type
        #use_random_seed_: bool
        +UniformRandomGeneratorFactory()
        +UniformRandomGeneratorFactory(default_seed)
        +create() : shared_ptr<UniformRandomGenerator>
        +create(seed) : shared_ptr<UniformRandomGenerator>
        +DefaultFactory() : shared_ptr<Factory>
        +use_random_seed() : bool
        +default_seed() : prng_seed_type
        #create_impl(seed) : shared_ptr<UniformRandomGenerator>
    }
    class Blake2xbPRNGFactory {
        +Blake2xbPRNGFactory()
        +Blake2xbPRNGFactory(default_seed)
        #create_impl(seed)
    }
    class Shake256PRNGFactory {
        +Shake256PRNGFactory()
        +Shake256PRNGFactory(default_seed)
        #create_impl(seed)
    }
    UniformRandomGeneratorFactory -- Blake2xbPRNGFactory
    UniformRandomGeneratorFactory -- Shake256PRNGFactory
```

**Sources:** [native/src/seal/randomgen.h L411-L498](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/randomgen.h#L411-L498)

 [native/src/seal/randomgen.h L532-L568](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/randomgen.h#L532-L568)

 [native/src/seal/randomgen.h L602-L638](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/randomgen.h#L602-L638)

### Factory Usage Patterns

**Pattern 1: Random Seed (Production)**

```
auto factory = UniformRandomGeneratorFactory::DefaultFactory();
auto prng = factory->create();  // Generates fresh random seed
```

**Pattern 2: Fixed Seed (Debugging)**

```
prng_seed_type debug_seed = { /* fixed values */ };
Blake2xbPRNGFactory factory(debug_seed);
auto prng = factory->create();  // Uses fixed seed (INSECURE)
```

**Pattern 3: Explicit Seed**

```
prng_seed_type explicit_seed;
random_bytes(reinterpret_cast<seal_byte*>(explicit_seed.data()), 
             prng_seed_byte_count);
auto prng = factory->create(explicit_seed);
```

**Default Factory Implementation:**

* Returns singleton instance [native/src/seal/randomgen.cpp L195-L199](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/randomgen.cpp#L195-L199)
* Type determined by `SEAL_DEFAULT_PRNG` macro at compile time
* Uses random seeding by default (`use_random_seed_ = true`)

**Sources:** [native/src/seal/randomgen.h L411-L498](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/randomgen.h#L411-L498)

 [native/src/seal/randomgen.cpp L195-L199](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/randomgen.cpp#L195-L199)

## Integration with Cryptographic Operations

### Polynomial Sampling Functions

SEAL uses PRNGs to sample polynomials with specific distributions for cryptographic operations.

```mermaid
flowchart TD

subgraph Usage_Context ["Usage Context"]
end

subgraph Polynomial_Sampling_Functions ["Polynomial Sampling Functions"]
end

Ternary["sample_poly_ternary()Uniform {-1, 0, 1}"]
Normal["sample_poly_normal()Discrete Gaussian"]
CBD["sample_poly_cbd()Centered Binomial"]
Uniform["sample_poly_uniform()Uniform mod qi"]
SecretKey["Secret Key Generation(ternary)"]
Noise["Encryption Noise(normal/CBD)"]
PublicRand["Public Randomness(uniform)"]

    Ternary --> SecretKey
    Normal --> Noise
    CBD --> Noise
    Uniform --> PublicRand
```

**Sources:** [native/src/seal/util/rlwe.h L18-L84](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/rlwe.h#L18-L84)

### Sampling Function Details

| Function | Distribution | Usage | Implementation |
| --- | --- | --- | --- |
| `sample_poly_ternary` | Uniform over {-1, 0, 1} | Secret keys | [native/src/seal/util/rlwe.cpp L21-L38](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/rlwe.cpp#L21-L38) |
| `sample_poly_normal` | Gaussian (σ=3.2, clipped) | Error terms (BFV/CKKS) | [native/src/seal/util/rlwe.cpp L40-L64](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/rlwe.cpp#L40-L64) |
| `sample_poly_cbd` | Centered Binomial Distribution | Error terms (alternative) | [native/src/seal/util/rlwe.cpp L66-L101](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/rlwe.cpp#L66-L101) |
| `sample_poly_uniform` | Uniform mod qi | Public ciphertext components | [native/src/seal/util/rlwe.cpp L103-L131](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/rlwe.cpp#L103-L131) |

**Ternary Sampling** [native/src/seal/util/rlwe.cpp L21-L38](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/rlwe.cpp#L21-L38)

:

```
For each coefficient:
  rand ← PRNG.generate() mod 3
  coeff ← rand - 1  // Maps {0,1,2} to {-1,0,1}
```

**Normal Sampling** [native/src/seal/util/rlwe.cpp L40-L64](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/rlwe.cpp#L40-L64)

:

```
If noise_max_deviation ≈ 0: return zero polynomial
Otherwise:
  For each coefficient:
    sample ← ClippedNormalDistribution(μ=0, σ=3.2, max=6σ)
    coeff ← sample (mod qi)
```

**CBD Sampling** [native/src/seal/util/rlwe.cpp L66-L101](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/rlwe.cpp#L66-L101)

:

```
Requires σ = 3.2 (enforced at line 79-83)
For each coefficient:
  Generate 6 random bytes
  coeff ← HammingWeight(bytes[0:2]) - HammingWeight(bytes[3:5])
```

**Uniform Sampling** [native/src/seal/util/rlwe.cpp L103-L131](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/rlwe.cpp#L103-L131)

:

```
For each coefficient and RNS component qi:
  Rejection sampling to ensure uniform distribution:
    max_multiple ← 2^64 - (2^64 mod qi) - 1
    do:
      rand ← PRNG.generate(8 bytes)
    while rand >= max_multiple
  coeff ← rand mod qi
```

**Sources:** [native/src/seal/util/rlwe.cpp L21-L131](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/rlwe.cpp#L21-L131)

 [native/src/seal/util/rlwe.h L18-L84](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/rlwe.h#L18-L84)

### PRNG Usage in Key Generation

```mermaid
sequenceDiagram
  participant User
  participant KeyGenerator
  participant Factory
  participant PRNG
  participant sample_poly_ternary

  User->KeyGenerator: KeyGenerator(context)
  KeyGenerator->Factory: Get PRNG from EncryptionParameters
  Factory->PRNG: Create new PRNG instance
  PRNG-->Factory: shared_ptr<UniformRandomGenerator>
  Factory-->KeyGenerator: prng
  KeyGenerator->sample_poly_ternary: sample_poly_ternary(prng, parms, secret_key)
  sample_poly_ternary->PRNG: generate()
  PRNG-->sample_poly_ternary: random uint32
  sample_poly_ternary-->KeyGenerator: Map to {-1, 0, 1}
  KeyGenerator-->User: Secret key polynomial
```

**Sources:** [native/src/seal/keygenerator.cpp L56-L91](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/keygenerator.cpp#L56-L91)

 [native/src/seal/util/rlwe.cpp L21-L38](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/rlwe.cpp#L21-L38)

The `KeyGenerator` obtains a PRNG from `EncryptionParameters::random_generator()` [native/src/seal/keygenerator.cpp

74](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/keygenerator.cpp#L74-L74)

:

1. **Secret Key Generation**:

* Calls `sample_poly_ternary()` with PRNG [native/src/seal/keygenerator.cpp

74](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/keygenerator.cpp#L74-L74)
* Samples polynomial with coefficients in {-1, 0, 1}
* Transforms to NTT form for efficiency [native/src/seal/keygenerator.cpp

78](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/keygenerator.cpp#L78-L78)
2. **Public Key Generation**:

* Uses `encrypt_zero_symmetric()` which creates its own PRNG [native/src/seal/keygenerator.cpp

114](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/keygenerator.cpp#L114-L114)
* Samples error polynomials and uniform randomness
3. **Key Switching Keys**:

* Each key switching key generated with fresh PRNG [native/src/seal/keygenerator.cpp L325-L326](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/keygenerator.cpp#L325-L326)

**Sources:** [native/src/seal/keygenerator.cpp L56-L91](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/keygenerator.cpp#L56-L91)

 [native/src/seal/keygenerator.cpp L93-L120](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/keygenerator.cpp#L93-L120)

 [native/src/seal/keygenerator.cpp L301-L334](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/keygenerator.cpp#L301-L334)

### PRNG Usage in Encryption

```mermaid
flowchart TD

subgraph Symmetric_Encryption ["Symmetric Encryption"]
end

subgraph Asymmetric_Encryption ["Asymmetric Encryption"]
end

Encrypt["Encryptor::encrypt()"]
EncryptZero["encrypt_zero_internal()"]
AsymZero["encrypt_zero_asymmetric()"]
AsymPRNG["prng = parms.random_generator()->create()"]
AsymU["u ← sample_poly_ternary(prng)"]
AsymE["ei ← NOISE_SAMPLER(prng)"]
SymZero["encrypt_zero_symmetric()"]
SymBootstrap["bootstrap_prng = parms.random_generator()->create()"]
SymSeed["public_seed ← bootstrap_prng.generate(64 bytes)"]
SymCiphertext["ciphertext_prng = Factory->create(public_seed)"]
SymA["a ← sample_poly_uniform(ciphertext_prng)"]
SymE["e ← NOISE_SAMPLER(bootstrap_prng)"]

    Encrypt --> EncryptZero
    EncryptZero --> AsymZero
    EncryptZero --> SymZero
    AsymZero --> AsymPRNG
    AsymPRNG --> AsymU
    AsymPRNG --> AsymE
    SymZero --> SymBootstrap
    SymBootstrap --> SymSeed
    SymSeed --> SymCiphertext
    SymCiphertext --> SymA
    SymBootstrap --> SymE
```

**Sources:** [native/src/seal/util/rlwe.cpp L189-L274](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/rlwe.cpp#L189-L274)

 [native/src/seal/util/rlwe.cpp L276-L406](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/rlwe.cpp#L276-L406)

**Asymmetric Encryption** [native/src/seal/util/rlwe.cpp L189-L274](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/rlwe.cpp#L189-L274)

:

1. Creates single PRNG from `EncryptionParameters` [native/src/seal/util/rlwe.cpp

223](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/rlwe.cpp#L223-L223)
2. Samples masking polynomial `u` with ternary distribution [native/src/seal/util/rlwe.cpp

227](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/rlwe.cpp#L227-L227)
3. Samples error polynomials with noise distribution [native/src/seal/util/rlwe.cpp

251](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/rlwe.cpp#L251-L251)

**Symmetric Encryption** [native/src/seal/util/rlwe.cpp L276-L406](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/rlwe.cpp#L276-L406)

:

1. **Bootstrap PRNG**: Created from `EncryptionParameters` [native/src/seal/util/rlwe.cpp

321](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/rlwe.cpp#L321-L321)
2. **Public Seed**: Sampled from bootstrap PRNG (64 bytes) [native/src/seal/util/rlwe.cpp

325](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/rlwe.cpp#L325-L325)
3. **Ciphertext PRNG**: Created from public seed [native/src/seal/util/rlwe.cpp

328](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/rlwe.cpp#L328-L328)
4. **Uniform Randomness**: `a` sampled from ciphertext PRNG [native/src/seal/util/rlwe.cpp L339-L344](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/rlwe.cpp#L339-L344)
5. **Error**: Sampled from bootstrap PRNG [native/src/seal/util/rlwe.cpp L353-L354](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/rlwe.cpp#L353-L354)

**Seeded Symmetric Encryption** [native/src/seal/util/rlwe.cpp L341-L405](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/rlwe.cpp#L341-L405)

:

* When `save_seed = true`, the ciphertext stores only the seed instead of the full `a` polynomial
* Reduces ciphertext size significantly
* Seed stored as `UniformRandomGeneratorInfo` [native/src/seal/util/rlwe.cpp L400-L404](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/rlwe.cpp#L400-L404)

**Sources:** [native/src/seal/encryptor.cpp L88-L174](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/encryptor.cpp#L88-L174)

 [native/src/seal/util/rlwe.cpp L189-L406](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/rlwe.cpp#L189-L406)

## Seeding Strategies

### Random Seeding (Production)

**Default Behavior:**

```mermaid
flowchart TD

Context["EncryptionParametersrandom_generator_factory"]
DefaultFactory["DefaultFactory()use_random_seed=true"]
RandomBytes["random_bytes()(system RNG)"]
Seed["64-byte seed"]
PRNG["UniformRandomGenerator"]

    Context --> DefaultFactory
    DefaultFactory --> RandomBytes
    RandomBytes --> Seed
    Seed --> PRNG
```

Every call to `factory->create()` generates a fresh cryptographically random seed:

```
auto factory = UniformRandomGeneratorFactory::DefaultFactory();
auto prng1 = factory->create();  // Fresh random seed
auto prng2 = factory->create();  // Different random seed
```

**Sources:** [native/src/seal/randomgen.cpp L195-L199](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/randomgen.cpp#L195-L199)

 [native/src/seal/randomgen.h L440-L448](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/randomgen.h#L440-L448)

### Fixed Seeding (Debugging Only)

**Warning**: Fixed seeds compromise security and should **only** be used for debugging or testing.

```
// INSECURE - For debugging only
prng_seed_type fixed_seed = {1, 2, 3, 4, 5, 6, 7, 8};
Blake2xbPRNGFactory debug_factory(fixed_seed);

// All PRNGs created will use the same seed
auto prng1 = debug_factory.create();  // Same seed
auto prng2 = debug_factory.create();  // Same seed
// Results are deterministic and reproducible
```

**Sources:** [native/src/seal/randomgen.h L422-L435](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/randomgen.h#L422-L435)

### Seed Serialization in Seeded Encryption

Symmetric encryption can optionally save the seed instead of the full uniform randomness component:

```mermaid
flowchart TD

subgraph Seeded_Encryption ["Seeded Encryption"]
end

subgraph Standard_Encryption ["Standard Encryption"]
end

Seed1["Ciphertext = (c0, seed)"]
Seed2["Size: N × coeff_modulus_size + 64 bytes"]
Seed3["seed → regenerate c1 on demand"]
Std1["Ciphertext = (c0, c1)"]
Std2["Size: 2 × N × coeff_modulus_size"]

    Seed1 --> Seed2
    Seed2 --> Seed3
    Std1 --> Std2
```

**Size Comparison** (for N=8192, coeff_modulus_size=3):

* Standard: 2 × 8192 × 3 × 8 = 393,216 bytes
* Seeded: 8192 × 3 × 8 + 64 = 196,672 bytes
* **Savings: ~50%**

**Implementation:**

* Enabled by passing `save_seed=true` to `encrypt_zero_symmetric()` [native/src/seal/util/rlwe.cpp L308-L311](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/rlwe.cpp#L308-L311)
* Seed stored with indicator word (0xFFFFFFFFFFFFFFFF) [native/src/seal/util/rlwe.cpp

403](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/rlwe.cpp#L403-L403)
* `UniformRandomGeneratorInfo` serialized after indicator [native/src/seal/util/rlwe.cpp

404](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/rlwe.cpp#L404-L404)

**Sources:** [native/src/seal/util/rlwe.cpp L276-L406](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/rlwe.cpp#L276-L406)

 [native/src/seal/encryptor.h L277-L306](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/encryptor.h#L277-L306)

## Thread Safety and Performance Considerations

### Thread Safety Guarantees

| Component | Thread Safety | Mechanism |
| --- | --- | --- |
| `UniformRandomGenerator` | Thread-safe | `std::mutex` protects buffer operations [native/src/seal/randomgen.cpp <br> 178](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/randomgen.cpp#L178-L178) |
| `UniformRandomGeneratorFactory` | Thread-safe | Immutable after construction |
| `random_bytes()` | Thread-safe | System RNG is thread-safe |
| Individual PRNG instances | Single-owner recommended | One PRNG per thread avoids contention |

**Best Practice for Multi-threading:**

```
// Create one factory (shared)
auto factory = UniformRandomGeneratorFactory::DefaultFactory();

// Each thread gets its own PRNG
void thread_function() {
    auto prng = factory->create();  // Thread-local PRNG
    // Use prng for this thread's operations
}
```

**Sources:** [native/src/seal/randomgen.cpp L176-L193](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/randomgen.cpp#L176-L193)

 [native/src/seal/randomgen.h L321-L333](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/randomgen.h#L321-L333)

### Performance Optimization

**Buffer Size:** The 4KB buffer size is chosen to balance:

* Cache locality (fits in L1 cache on most CPUs)
* Amortized cost of hash function calls
* Memory overhead per PRNG instance

**Refill Performance:**

* Blake2xb: ~10-15 cycles/byte on modern CPUs
* SHAKE-256: ~8-12 cycles/byte on modern CPUs
* Amortized over 4096 bytes, refill overhead is negligible

**Memory Pool Usage:**

* PRNGs use `mm_force_new` policy [native/src/seal/randomgen.h

324](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/randomgen.h#L324-L324)
* Memory cleared on destruction (`clear_on_destruction=true`)
* Seed securely zeroed to prevent leakage

**Sources:** [native/src/seal/randomgen.h L321-L333](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/randomgen.h#L321-L333)

 [native/src/seal/randomgen.h

391](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/randomgen.h#L391-L391)

## Configuration and Customization

### Compile-Time Configuration

The default PRNG type is set in [native/src/seal/util/config.h.in

26](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/config.h.in#L26-L26)

:

```
#cmakedefine SEAL_DEFAULT_PRNG @SEAL_DEFAULT_PRNG@
```

This expands to either `Blake2xbPRNGFactory` or `Shake256PRNGFactory`.

### Noise Sampling Configuration

The noise sampler used in encryption can be configured at compile time [native/src/seal/util/config.h.in

25](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/config.h.in#L25-L25)

:

```
#cmakedefine SEAL_USE_GAUSSIAN_NOISE
```

The actual sampler is selected via macro in [native/src/seal/util/rlwe.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/rlwe.cpp)

:

```
#ifdef SEAL_USE_GAUSSIAN_NOISE
    #define SEAL_NOISE_SAMPLER sample_poly_normal
#else
    #define SEAL_NOISE_SAMPLER sample_poly_cbd
#endif
```

| Mode | Distribution | Standard Deviation | Security Note |
| --- | --- | --- | --- |
| Gaussian | Discrete Gaussian | σ = 3.2, clipped at 6σ | Classical security analysis |
| CBD (default) | Centered Binomial | σ = 3.2 | Post-quantum security proofs |

**Sources:** [native/src/seal/util/config.h.in

23-26](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/config.h.in#L23-L26)

 [native/src/seal/util/rlwe.cpp L40-L101](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/rlwe.cpp#L40-L101)

### Custom PRNG Implementation

Users can implement custom PRNGs by:

1. **Subclass** `UniformRandomGenerator`:

```
class CustomPRNG : public UniformRandomGenerator {
protected:
    void refill_buffer() override {
        // Fill buffer_begin_ to buffer_end_ with randomness
    }
    prng_type type() const noexcept override {
        return prng_type::unknown;
    }
};
```
2. **Subclass** `UniformRandomGeneratorFactory`:

```
class CustomPRNGFactory : public UniformRandomGeneratorFactory {
protected:
    auto create_impl(prng_seed_type seed) 
        -> std::shared_ptr<UniformRandomGenerator> override {
        return std::make_shared<CustomPRNG>(seed);
    }
};
```
3. **Set** in `EncryptionParameters`:

```
EncryptionParameters parms(scheme_type::bfv);
auto custom_factory = std::make_shared<CustomPRNGFactory>();
parms.set_random_generator(custom_factory);
```

For more details on custom PRNG implementation, see [Custom PRNG Implementation](/pfsongzw/SEAL/8.1-custom-prng-implementation).

**Sources:** [native/src/seal/randomgen.h L313-L404](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/randomgen.h#L313-L404)

 [native/src/seal/randomgen.h L411-L498](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/randomgen.h#L411-L498)