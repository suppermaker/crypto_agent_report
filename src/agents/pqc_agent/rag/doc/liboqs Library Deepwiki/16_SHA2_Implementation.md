# SHA2 Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/common/pqclean_shims/sha2.h](src/common/pqclean_shims/sha2.h)
- [tests/test_hash.c](tests/test_hash.c)

</details>



## Purpose and Scope

This document describes the SHA2 hash function implementation in liboqs, which provides secure cryptographic hash functions from the SHA2 family. The implementation serves as a fundamental cryptographic primitive used throughout the library for various post-quantum cryptographic algorithms. For related cryptographic primitives, see [AES Implementation](#2.6.1) and [SHA3 Implementation](#2.6.3).

Sources: [src/common/pqclean_shims/sha2.h]()

## Overview

The liboqs SHA2 implementation provides three hash functions from the SHA2 family:

- SHA-256: Produces a 32-byte (256-bit) digest
- SHA-384: Produces a 48-byte (384-bit) digest
- SHA-512: Produces a 64-byte (512-bit) digest

Each hash function is available through two types of APIs:
1. **One-shot API**: Processes the entire message at once
2. **Incremental API**: Allows processing a message in multiple parts

```mermaid
graph TD
    subgraph "SHA2 Implementation Architecture"
        A["SHA2 API"] --> B["One-shot API"]
        A --> C["Incremental API"]
        
        B --> D["OQS_SHA2_sha256()"]
        B --> E["OQS_SHA2_sha384()"] 
        B --> F["OQS_SHA2_sha512()"]
        
        C --> G["Context Initialization<br/>OQS_SHA2_sha256_inc_init()"]
        C --> H["Block Processing<br/>OQS_SHA2_sha256_inc_blocks()"]
        C --> I["Context Cloning<br/>OQS_SHA2_sha256_inc_ctx_clone()"]
        C --> J["Finalization<br/>OQS_SHA2_sha256_inc_finalize()"]
        C --> K["General Update<br/>OQS_SHA2_sha256_inc()"]
    end
```

Sources: [tests/test_hash.c:45-246]()

## API Design

### One-shot API

The one-shot API processes the entire message at once and produces the hash digest in a single function call. This is the simplest interface for applications that have all the data available at once.

```mermaid
flowchart LR
    subgraph "One-shot Hashing Process"
        A["Message<br/>(uint8_t *input, size_t input_len)"] --> B["OQS_SHA2_sha256/384/512()"]
        B --> C["Digest<br/>(uint8_t *output)"]
    end
```

The one-shot functions have the following signatures:

```c
void OQS_SHA2_sha256(uint8_t *output, const uint8_t *input, size_t input_len);
void OQS_SHA2_sha384(uint8_t *output, const uint8_t *input, size_t input_len);
void OQS_SHA2_sha512(uint8_t *output, const uint8_t *input, size_t input_len);
```

Where:
- `output`: Buffer where the digest will be written (32, 48, or 64 bytes)
- `input`: Message to be hashed
- `input_len`: Length of the message in bytes

Sources: [tests/test_hash.c:257-263](), [tests/test_hash.c:299-304]()

### Incremental API

The incremental API allows processing a message in multiple parts, which is useful for handling large messages or streaming data. It consists of four main operations:

1. **Initialization**: Sets up the hash context
2. **Update**: Processes chunks of the message
3. **Finalization**: Completes the hash operation and produces the digest
4. **Context Cloning**: Creates a copy of a hash context

```mermaid
flowchart TD
    subgraph "Incremental Hashing Process"
        A["Initialize Context<br/>OQS_SHA2_sha256_inc_init()"] --> B["Process Message Blocks<br/>OQS_SHA2_sha256_inc_blocks()"]
        B --> C["Process Remaining Data<br/>OQS_SHA2_sha256_inc()"]
        C --> D["Finalize & Output Digest<br/>OQS_SHA2_sha256_inc_finalize()"]
        
        E["Context Cloning<br/>OQS_SHA2_sha256_inc_ctx_clone()"] -.-> B
        E -.-> C
    end
```

The incremental API functions have the following structure (shown for SHA-256):

```c
// Context structure for storing state
typedef struct OQS_SHA2_sha256_ctx OQS_SHA2_sha256_ctx;

// Initialize a hashing context
void OQS_SHA2_sha256_inc_init(OQS_SHA2_sha256_ctx *state);

// Clone a context to create an identical state
void OQS_SHA2_sha256_inc_ctx_clone(OQS_SHA2_sha256_ctx *dest, const OQS_SHA2_sha256_ctx *src);

// Release resources associated with a context
void OQS_SHA2_sha256_inc_ctx_release(OQS_SHA2_sha256_ctx *state);

// Process full blocks (64 bytes for SHA-256, 128 bytes for SHA-384/512)
void OQS_SHA2_sha256_inc_blocks(OQS_SHA2_sha256_ctx *state, const uint8_t *in, size_t inblocks);

// Process arbitrary amounts of data
void OQS_SHA2_sha256_inc(OQS_SHA2_sha256_ctx *state, const uint8_t *in, size_t inlen);

// Finalize the hash and output the digest
void OQS_SHA2_sha256_inc_finalize(uint8_t *out, OQS_SHA2_sha256_ctx *state, const uint8_t *in, size_t inlen);
```

Similar functions exist for SHA-384 and SHA-512, with the same naming pattern.

Sources: [tests/test_hash.c:56-105](), [src/common/pqclean_shims/sha2.h:12-31]()

## Block Size and Context Details

Each SHA2 variant processes data in specific block sizes:

| Hash Function | Digest Size | Block Size | Context Structure |
|---------------|-------------|------------|-------------------|
| SHA-256       | 32 bytes    | 64 bytes   | `OQS_SHA2_sha256_ctx` |
| SHA-384       | 48 bytes    | 128 bytes  | `OQS_SHA2_sha384_ctx` |
| SHA-512       | 64 bytes    | 128 bytes  | `OQS_SHA2_sha512_ctx` |

The incremental API supports two methods for processing data:

1. **Block-oriented**: `OQS_SHA2_sha256_inc_blocks()` processes full blocks only (multiples of the block size)
2. **General-purpose**: `OQS_SHA2_sha256_inc()` processes any amount of data

The block-oriented function is optimized for performance when processing full blocks. This is particularly useful when hashing large amounts of data that can be efficiently divided into complete blocks.

```mermaid
flowchart TD
    subgraph "SHA2 Block Processing"
        A["Input Data"] --> B{"Size Multiple<br/>of Block Size?"}
        B -->|"Yes"| C["OQS_SHA2_sha256_inc_blocks()<br/>Optimized Block Processing"]
        B -->|"No"| D["OQS_SHA2_sha256_inc()<br/>General-purpose Processing"]
        C --> E["Update Context State"]
        D --> E
    end
```

Sources: [tests/test_hash.c:73-78](), [tests/test_hash.c:173-178](), [tests/test_hash.c:220-225]()

## Callback System

The SHA2 implementation includes a callback system that allows for customizing the behavior of the SHA2 functions. This is used primarily for testing and can be useful for integration with external libraries or specialized implementations.

```mermaid
flowchart LR
    subgraph "SHA2 Callback System"
        A["Application Code"] --> B["OQS_SHA2_set_callbacks()"]
        B --> C["OQS_SHA2_callbacks Structure"]
        C --> D["sha2_default_callbacks"]
        C --> E["Custom Implementation"]
        D -.-> F["SHA2 Operations<br/>SHA2_sha256_inc_init<br/>SHA2_sha256_inc_blocks<br/>etc."]
        E -.-> F
    end
```

The callback structure `OQS_SHA2_callbacks` can be used to override default implementations:

```c
struct OQS_SHA2_callbacks {
    void (*SHA2_sha256_inc_init)(OQS_SHA2_sha256_ctx *state);
    // ... other function pointers for SHA2 operations
};

// Get the default callbacks
extern struct OQS_SHA2_callbacks sha2_default_callbacks;

// Set custom callbacks
void OQS_SHA2_set_callbacks(const struct OQS_SHA2_callbacks *callbacks);
```

Sources: [tests/test_hash.c:265-270](), [tests/test_hash.c:274-277]()

## Integration with PQClean

The SHA2 implementation is integrated with the PQClean codebase through a set of shims defined in `src/common/pqclean_shims/sha2.h`. These shims provide simple aliases for the OQS SHA2 functions to make them compatible with PQClean's expected API.

```mermaid
flowchart LR
    subgraph "SHA2 Integration with PQClean"
        A["PQClean Algorithm Implementation"] --> B["PQClean Shims<br/>src/common/pqclean_shims/sha2.h"]
        B --> |"#define sha256 OQS_SHA2_sha256"| C["OQS SHA2 Implementation"]
        B --> |"#define sha256_inc_init OQS_SHA2_sha256_inc_init"| C
        B --> |"#define sha256ctx OQS_SHA2_sha256_ctx"| C
    end
```

The shims map the OQS function names to simpler names:

| OQS Function Name | PQClean Shim Name |
|-------------------|-------------------|
| OQS_SHA2_sha256 | sha256 |
| OQS_SHA2_sha384 | sha384 |
| OQS_SHA2_sha512 | sha512 |
| OQS_SHA2_sha256_inc_init | sha256_inc_init |
| ... | ... |

This allows PQClean's post-quantum algorithm implementations to use the liboqs SHA2 functions without modification.

Sources: [src/common/pqclean_shims/sha2.h:8-31]()

## Usage Examples

### One-shot API Usage

To hash a message using the one-shot API:

```c
uint8_t message[] = "Message to hash";
uint8_t digest[32];
OQS_SHA2_sha256(digest, message, sizeof(message));
```

### Incremental API Usage

To hash a message in multiple parts:

```c
OQS_SHA2_sha256_ctx ctx;
uint8_t part1[] = "First part";
uint8_t part2[] = "Second part";
uint8_t digest[32];

// Initialize the context
OQS_SHA2_sha256_inc_init(&ctx);

// Process the first part
OQS_SHA2_sha256_inc(&ctx, part1, sizeof(part1));

// Process the second part and finalize
OQS_SHA2_sha256_inc_finalize(digest, &ctx, part2, sizeof(part2));
```

### Context Cloning Example

To clone a hash context for parallel processing:

```c
OQS_SHA2_sha256_ctx ctx1, ctx2;
uint8_t part1[] = "Common prefix";
uint8_t branch1[] = "Branch A";
uint8_t branch2[] = "Branch B";
uint8_t digest1[32], digest2[32];

// Initialize and process common data
OQS_SHA2_sha256_inc_init(&ctx1);
OQS_SHA2_sha256_inc(&ctx1, part1, sizeof(part1));

// Clone the context
OQS_SHA2_sha256_inc_ctx_clone(&ctx2, &ctx1);

// Process different branches
OQS_SHA2_sha256_inc_finalize(digest1, &ctx1, branch1, sizeof(branch1));
OQS_SHA2_sha256_inc_finalize(digest2, &ctx2, branch2, sizeof(branch2));
```

Sources: [tests/test_hash.c:45-246]()

## Testing

The SHA2 implementation is tested using a dedicated test program (`tests/test_hash.c`) that verifies:

1. Correctness of the one-shot API
2. Equivalence between one-shot and incremental APIs
3. Correctness of context cloning
4. Various edge cases for the incremental API, including:
   - Processing the entire message at once
   - Processing one byte at a time
   - Processing with a mix of block and non-block sized chunks

The test framework also includes callback verification to ensure the callback system works correctly.

Sources: [tests/test_hash.c:45-322]()