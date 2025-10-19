## Internal Implementation Details

### Bitsliced AES Implementation

The portable C implementation uses a bitsliced approach for AES operations, which provides both performance and security benefits:

```mermaid
flowchart TD
    A["Input Blocks"] --> B["Bitslice Transformation"]
    B --> C["Parallel Bit Operations"]
    C --> D["SubBytes (S-box)"]
    D --> E["ShiftRows"]
    E --> F["MixColumns"]
    F --> G["AddRoundKey"]
    G --> H["Inverse Bitslice"]
    H --> I["Output Blocks"]
    
    J["Key"] --> K["Key Schedule"]
    K --> G
```

The bitsliced implementation in `aes_c.c` processes multiple blocks in parallel at the bit level, making operations both efficient and resistant to timing attacks. This implementation is derived from BearSSL and optimized for 64-bit operations.

Sources: [src/common/aes/aes_c.c:106-278](), [src/common/aes/aes_c.c:374-443]()

### AES-NI and ARMv8 Hardware Acceleration

The hardware-accelerated implementations leverage specialized CPU instructions that perform entire AES rounds in a single operation:

```mermaid
flowchart TD
    subgraph "AES-NI (x86)"
        A1["Input Block"] --> B1["_mm_aesenc_si128"]
        B1 --> C1["_mm_aesenclast_si128"]
        C1 --> D1["Output Block"]
    end
    
    subgraph "ARMv8 Crypto"
        A2["Input Block"] --> B2["vaeseq_u8"]
        B2 --> C2["vaesmcq_u8"]
        C2 --> D2["Output Block"]
    end
```

These hardware implementations provide significant performance improvements by executing complex AES operations directly in hardware, reducing both CPU cycles and potential side-channel vulnerabilities.

Sources: [src/common/aes/aes128_ni.c:84-133](), [src/common/aes/aes256_armv8.c:29-70]()
# AES Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/common/aes/aes.c](src/common/aes/aes.c)
- [src/common/aes/aes128_armv8.c](src/common/aes/aes128_armv8.c)
- [src/common/aes/aes128_ni.c](src/common/aes/aes128_ni.c)
- [src/common/aes/aes256_armv8.c](src/common/aes/aes256_armv8.c)
- [src/common/aes/aes256_ni.c](src/common/aes/aes256_ni.c)
- [src/common/aes/aes_c.c](src/common/aes/aes_c.c)
- [src/common/aes/aes_local.h](src/common/aes/aes_local.h)
- [src/common/aes/aes_ossl.c](src/common/aes/aes_ossl.c)
- [src/common/sha2/sha2_ossl.c](src/common/sha2/sha2_ossl.c)

</details>



This page documents the AES (Advanced Encryption Standard) implementation in liboqs, detailing the architecture, optimizations, and platform-specific implementations. AES is used as a cryptographic primitive in several post-quantum cryptographic algorithms within the library. For SHA2 and SHA3 hash functions, please see [SHA2 Implementation](#2.6.2) and [SHA3 Implementation](#2.6.3).

## Architecture Overview

The AES implementation in liboqs is designed with flexibility and performance in mind, using a callback-based architecture that allows different implementations to be selected at runtime based on available hardware capabilities.

```mermaid
flowchart TD
    A["OQS_AES API Interface"] --> B["AES Callback System"]
    B --> C["Implementation Selection"]
    
    C --> D["Default/Fallback<br>Implementation"]
    C --> E["Hardware-Accelerated<br>Implementations"]
    
    D --> F["AES-C<br>(Portable C)"]
    E --> G["AES-NI<br>(x86 Intel/AMD)"]
    E --> H["ARMv8 Crypto<br>Extension"]
    E --> I["OpenSSL<br>(if available)"]
    
    J["Application"] --> A
    
    subgraph "Key Operations"
        K["Load Schedule"]
        L["Free Schedule"]
        M["ECB Encryption"]
        N["CTR Encryption"]
    end
    
    A -.-> K
    A -.-> L
    A -.-> M
    A -.-> N
```

Sources: [src/common/aes/aes.c:1-85](), [src/common/aes/aes_local.h:1-56]()

## Callback System Design

The AES implementation uses a callback structure that defines function pointers for various AES operations. This design allows seamless switching between different implementations based on hardware capabilities or user preferences.

```mermaid
classDiagram
    class OQS_AES_callbacks {
        +AES128_ECB_load_schedule()
        +AES128_ECB_enc()
        +AES128_ECB_enc_sch()
        +AES128_free_schedule()
        +AES128_CTR_inc_init()
        +AES128_CTR_inc_iv()
        +AES128_CTR_inc_ivu64()
        +AES128_CTR_inc_stream_iv()
        +AES256_ECB_load_schedule()
        +AES256_ECB_enc()
        +AES256_ECB_enc_sch()
        +AES256_free_schedule()
        +AES256_CTR_inc_init()
        +AES256_CTR_inc_iv()
        +AES256_CTR_inc_ivu64()
        +AES256_CTR_inc_stream_iv()
        +AES256_CTR_inc_stream_blks()
    }
    
    OQS_AES_callbacks <|-- aes_default_callbacks
    OQS_AES_callbacks -- OQS_AES_set_callbacks
```

The default implementation is set to either the portable C implementation or OpenSSL-based implementation if OpenSSL is available. Users can change the implementation at runtime using the `OQS_AES_set_callbacks()` function.

Sources: [src/common/aes/aes.c:12-16](), [src/common/aes/aes_local.h:55](), [src/common/aes/aes_ossl.c:228-246]()

## Supported Algorithms and Modes

The AES implementation supports the following variants and modes:

| Algorithm | Key Size | Block Size | Supported Modes | Available Implementations |
|-----------|----------|------------|-----------------|---------------------------|
| AES-128   | 16 bytes | 16 bytes   | ECB, CTR        | C, AES-NI, ARMv8, OpenSSL |
| AES-256   | 32 bytes | 16 bytes   | ECB, CTR        | C, AES-NI, ARMv8, OpenSSL |

### Mode Descriptions:

- **ECB (Electronic Codebook)**: Simple mode that encrypts each block independently
- **CTR (Counter)**: Converts block cipher into stream cipher using a counter

Sources: [src/common/aes/aes.c:18-84](), [src/common/aes/aes_c.c:39-43]()

## Implementation Details

### Key Schedule Handling

The AES implementation uses a two-phase approach to key handling:

1. **Load Schedule**: Prepares the expanded key (key schedule) from the original key
2. **Encryption with Schedule**: Uses the prepared schedule for encryption

This approach improves performance when encrypting multiple blocks with the same key.

```mermaid
sequenceDiagram
    participant A as "Application"
    participant K as "Key Schedule API"
    participant E as "Encryption API"
    participant I as "Implementation"
    
    A->>K: OQS_AES128_ECB_load_schedule(key, &schedule)
    K->>I: Implementation-specific key expansion
    I-->>K: Schedule created
    K-->>A: schedule pointer
    
    A->>E: OQS_AES128_ECB_enc_sch(plaintext, len, schedule, ciphertext)
    E->>I: Implementation-specific encryption using schedule
    I-->>E: Encryption complete
    E-->>A: Encrypted data
    
    A->>K: OQS_AES128_free_schedule(schedule)
    K->>I: Implementation-specific cleanup
    I-->>K: Memory securely freed
    K-->>A: Complete
```

Sources: [src/common/aes/aes_c.c:374-443](), [src/common/aes/aes_c.c:677-694]()

### Implementation Variants

#### 1. Portable C Implementation (aes_c.c)

The portable C implementation is based on BearSSL's bitsliced AES implementation. It offers:
- Constant-time operation for better resistance against timing attacks
- Efficient bitsliced implementation using 64-bit operations
- Works on all platforms

The implementation uses a bitsliced approach where operations are performed on multiple bits in parallel using 64-bit registers, making it both efficient and resistant to timing attacks.

Sources: [src/common/aes/aes_c.c:1-843]()

#### 2. AES-NI Implementation (aes128_ni.c, aes256_ni.c)

Uses Intel/AMD AES-NI instructions for hardware-accelerated AES:
- Significantly faster than software implementation (typically 10-20x)
- Uses specialized CPU instructions (`aesenc`, `aesenclast`, etc.)
- Includes optimizations for processing multiple blocks in parallel

The AES-NI implementation leverages dedicated hardware instructions that perform entire AES rounds in a single CPU instruction, providing substantial performance improvements.

Sources: [src/common/aes/aes128_ni.c:1-203](), [src/common/aes/aes256_ni.c:1-237]()

#### 3. ARMv8 Crypto Extension (aes128_armv8.c, aes256_armv8.c)

Uses ARMv8 crypto extension instructions for hardware acceleration on ARM platforms:
- Leverages ARM NEON SIMD instructions for AES operations
- Provides significant performance improvements on supported ARM processors
- Uses the `vaeseq_u8`, `vaesmcq_u8` instructions

The ARMv8 implementation is optimized for ARM processors with crypto extensions, providing similar benefits to AES-NI on x86 platforms.

Sources: [src/common/aes/aes128_armv8.c:1-138](), [src/common/aes/aes256_armv8.c:1-144]()

#### 4. OpenSSL-based Implementation (aes_ossl.c)

When compiled with OpenSSL support:
- Delegates AES operations to OpenSSL's implementation
- Leverages OpenSSL's hardware-accelerated implementations when available
- Provides consistency with other OpenSSL-using components

The OpenSSL implementation acts as a wrapper around OpenSSL's AES functions, which themselves may use hardware acceleration when available.

Sources: [src/common/aes/aes_ossl.c:1-246]()

### Memory Management

The AES implementation takes security precautions with sensitive key material:
- Secure memory allocation using `OQS_MEM_malloc`
- Secure memory wiping using `OQS_MEM_cleanse` and `OQS_MEM_secure_free`
- Key schedule structures include appropriate padding and alignment

```mermaid
flowchart TD
    A["AES Key Schedule Creation"] --> B["OQS_MEM_malloc"]
    B --> C["Store Key Material"]
    C --> D["Use for Encryption/Decryption"]
    D --> E["Cleanup"]
    E --> F["OQS_MEM_cleanse"]
    F --> G["OQS_MEM_secure_free"]
```

Sources: [src/common/aes/aes_c.c:819-843](), [src/common/aes/aes_ossl.c:42-50]()

## AES Operation Flow

The diagram below illustrates the typical flow of AES encryption operations in the library:

```mermaid
flowchart TD
    subgraph "Key Setup Phase"
        A["Input Key"] --> B["Key Expansion"]
        B --> C["Create Key Schedule"]
    end
    
    subgraph "ECB Mode"
        D["Plaintext Blocks"] --> E["Block 1"]
        D --> F["Block 2"]
        D --> G["..."]
        D --> H["Block n"]
        
        E --> I["AES Block Encryption"]
        F --> I
        G --> I
        H --> I
        
        C --> I
        
        I --> J["Ciphertext Blocks"]
    end
    
    subgraph "CTR Mode"
        K["IV + Counter"] --> L["Block 1: IV+0"]
        K --> M["Block 2: IV+1"]
        K --> N["..."]
        K --> O["Block n: IV+n-1"]
        
        L --> P["AES Block Encryption"]
        M --> P
        N --> P
        O --> P
        
        C --> P
        
        P --> Q["Keystream Blocks"]
        Q --> R["XOR with Plaintext"]
        S["Plaintext"] --> R
        R --> T["Ciphertext"]
    end
```

Sources: [src/common/aes/aes_c.c:509-676](), [src/common/aes/aes_c.c:787-817]()

## Platform-Based Implementation Selection

The AES implementation in liboqs selects the most efficient implementation based on the platform:

```mermaid
flowchart TD
    A["AES Operation Request"] --> B{"OpenSSL Available?"}
    B -->|Yes| C{"Use OpenSSL?"}
    B -->|No| D{"CPU Features Check"}
    
    C -->|Yes| E["Use OpenSSL Implementation"]
    C -->|No| D
    
    D -->|"x86 with AES-NI"| F["Use AES-NI Implementation"]
    D -->|"ARMv8 with Crypto"| G["Use ARMv8 Crypto Implementation"]
    D -->|"Other CPU"| H["Use Portable C Implementation"]
    
    E --> I["Execute AES Operation"]
    F --> I
    G --> I
    H --> I
```

The selection logic is primarily handled through CMake's configuration and the CPU feature detection subsystem, which sets up the appropriate implementation during build or at runtime. The `OQS_AES_set_callbacks()` function allows for manual override of the implementation selection.

Sources: [src/common/aes/aes.c:12-16](), [src/common/aes/aes_local.h:5-53]()

## Usage Examples

### Basic AES-128 ECB Encryption

```c
// Key and data
uint8_t key[16] = {...};  // 128-bit key
uint8_t plaintext[16] = {...};  // One AES block
uint8_t ciphertext[16];

// Single-shot encryption
OQS_AES128_ECB_enc(plaintext, 16, key, ciphertext);
```

### AES-256 CTR Mode with Schedule Reuse

```c
// Key, IV, and data
uint8_t key[32] = {...};  // 256-bit key
uint8_t iv[12] = {...};   // 96-bit IV
uint8_t plaintext[64] = {...};
uint8_t ciphertext[64];
void *schedule = NULL;

// Create and use the key schedule
OQS_AES256_CTR_inc_init(key, &schedule);
OQS_AES256_CTR_inc_iv(iv, 12, schedule);
OQS_AES256_CTR_inc_stream_iv(iv, 12, schedule, ciphertext, 64);

// Clean up
OQS_AES256_free_schedule(schedule);
```

Sources: [src/common/aes/aes.c:18-84]()

## Performance Considerations

The performance of AES operations varies significantly based on the implementation:

| Implementation | Relative Performance | Platform Support |
|----------------|---------------------|------------------|
| Portable C     | 1x (baseline)       | All platforms    |
| AES-NI         | 10-20x faster       | x86 with AES-NI  |
| ARMv8 Crypto   | 8-15x faster        | ARMv8 with Crypto|
| OpenSSL        | Varies (often uses hardware acceleration) | All platforms with OpenSSL |

The liboqs library automatically selects the most efficient implementation based on the available hardware capabilities when built with the appropriate flags.

Sources: [src/common/aes/aes_c.c:106-278](), [src/common/aes/aes128_ni.c:84-167](), [src/common/aes/aes256_armv8.c:29-70]()