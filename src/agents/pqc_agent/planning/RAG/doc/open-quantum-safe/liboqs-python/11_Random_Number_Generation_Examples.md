# Random Number Generation Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/rand.py](examples/rand.py)

</details>



This document provides practical examples of using the random number generation capabilities in liboqs-python. It demonstrates how to generate random bytes, switch between different RNG algorithms, and handle platform-specific considerations.

For core API documentation of the random number generation functions, see [Random Number Generation](#3.4). For information about using random numbers within cryptographic operations like key generation, see [Key Encapsulation Examples](#4.1) and [Signature Examples](#4.2).

## RNG System Overview

The random number generation system in liboqs-python provides access to multiple underlying RNG algorithms through a unified interface. The system allows runtime algorithm switching and platform-specific optimizations.

**RNG System Architecture**
```mermaid
graph TB
    subgraph "Python Application Layer"
        APP["User Application"]
    end
    
    subgraph "oqs.rand Module"
        SWITCH["randombytes_switch_algorithm()"]
        GENERATE["randombytes()"]
        STATUS["Algorithm Status Functions"]
    end
    
    subgraph "Algorithm Backends"
        SYSTEM["system<br/>Platform Default"]
        OPENSSL["OpenSSL<br/>Cross-platform"]
        CUSTOM["Custom Algorithms<br/>liboqs specific"]
    end
    
    subgraph "Platform Layer"
        LINUX["Linux /dev/urandom"]
        WINDOWS["Windows CryptGenRandom"]
        MACOS["macOS SecRandomCopyBytes"]
    end
    
    APP --> SWITCH
    APP --> GENERATE
    APP --> STATUS
    
    SWITCH --> SYSTEM
    SWITCH --> OPENSSL
    SWITCH --> CUSTOM
    
    GENERATE --> SYSTEM
    GENERATE --> OPENSSL
    GENERATE --> CUSTOM
    
    SYSTEM --> LINUX
    SYSTEM --> WINDOWS
    SYSTEM --> MACOS
    
    OPENSSL --> LINUX
    OPENSSL --> WINDOWS
    OPENSSL --> MACOS
```

Sources: [examples/rand.py:7-29]()

## Basic Random Byte Generation

The fundamental operation for random number generation is obtaining random bytes using the `randombytes()` function. This function returns cryptographically secure random data from the currently selected algorithm.

**Basic Usage Pattern**
```mermaid
graph LR
    subgraph "Application Code"
        IMPORT["import oqs.rand as oqsrand"]
        CALL["oqsrand.randombytes(32)"]
        PROCESS["Process byte array"]
    end
    
    subgraph "Internal Flow"
        VALIDATE["Validate length parameter"]
        DELEGATE["Delegate to active algorithm"]
        RETURN["Return bytes object"]
    end
    
    subgraph "Output Processing"
        BYTES["Raw bytes"]
        HEX["Hexadecimal formatting"]
        BASE64["Base64 encoding"]
    end
    
    IMPORT --> CALL
    CALL --> VALIDATE
    VALIDATE --> DELEGATE
    DELEGATE --> RETURN
    RETURN --> PROCESS
    
    PROCESS --> BYTES
    PROCESS --> HEX
    PROCESS --> BASE64
```

The example in [examples/rand.py:20]() demonstrates generating 32 random bytes and formatting them as hexadecimal:

| Operation | Code Pattern | Example Output |
|-----------|--------------|----------------|
| Generate bytes | `oqsrand.randombytes(32)` | `b'\x1a\x2b\x3c...'` |
| Format as hex | `" ".join(f"{x:02X}" for x in bytes)` | `"1A 2B 3C ..."` |
| Specify length | `oqsrand.randombytes(16)` | 16-byte output |

Sources: [examples/rand.py:17-21]()

## Algorithm Switching

The RNG system supports switching between different algorithms at runtime using `randombytes_switch_algorithm()`. This allows applications to select the most appropriate RNG for their specific requirements.

**Algorithm Switching Workflow**
```mermaid
graph TD
    subgraph "Algorithm Selection Process"
        START["Application Start"]
        DEFAULT["system algorithm<br/>(platform default)"]
        CHECK["Platform Check"]
        SWITCH_CALL["randombytes_switch_algorithm()"]
        VERIFY["Algorithm Available?"]
        ACTIVE["Algorithm Active"]
    end
    
    subgraph "Available Algorithms"
        SYS["system<br/>Default platform RNG"]
        SSL["OpenSSL<br/>Cross-platform option"]
        OTHERS["Additional algorithms<br/>liboqs specific"]
    end
    
    subgraph "Platform Constraints"
        WINDOWS_LIMIT["Windows: No OpenSSL"]
        UNIX_FULL["Unix: All algorithms"]
        FALLBACK["Fallback to system"]
    end
    
    START --> DEFAULT
    DEFAULT --> CHECK
    CHECK --> SWITCH_CALL
    SWITCH_CALL --> VERIFY
    VERIFY -->|Yes| ACTIVE
    VERIFY -->|No| FALLBACK
    
    SWITCH_CALL --> SYS
    SWITCH_CALL --> SSL
    SWITCH_CALL --> OTHERS
    
    CHECK --> WINDOWS_LIMIT
    CHECK --> UNIX_FULL
    WINDOWS_LIMIT --> FALLBACK
```

### Supported Algorithms

| Algorithm | Identifier | Platform Support | Use Case |
|-----------|------------|------------------|----------|
| System Default | `"system"` | All platforms | General purpose, platform-optimized |
| OpenSSL | `"OpenSSL"` | Unix/Linux/macOS | Cross-platform compatibility |
| Custom | Various | Platform-dependent | Specialized requirements |

The example demonstrates algorithm switching with platform-specific handling:

```python
# Switch to system algorithm (default)
oqsrand.randombytes_switch_algorithm("system")

# Platform-specific OpenSSL usage
if platform.system() != "Windows":
    oqsrand.randombytes_switch_algorithm("OpenSSL")
```

Sources: [examples/rand.py:17](), [examples/rand.py:24-25]()

## Platform Considerations

Different platforms have varying support for RNG algorithms, requiring conditional logic in applications that target multiple operating systems.

### Windows Limitations

On Windows systems, OpenSSL RNG support is not available, as demonstrated in the example:

| Platform | System RNG | OpenSSL RNG | Notes |
|----------|------------|-------------|--------|
| Windows | ✅ Available | ❌ Not supported | Uses CryptGenRandom |
| Linux | ✅ Available | ✅ Available | Uses /dev/urandom |
| macOS | ✅ Available | ✅ Available | Uses SecRandomCopyBytes |

The example handles this with a platform check:

```python
# Platform detection for OpenSSL support
if platform.system() != "Windows":
    oqsrand.randombytes_switch_algorithm("OpenSSL")
```

Sources: [examples/rand.py:23-29]()

## Complete Example Walkthrough

The complete example in [examples/rand.py]() demonstrates a full RNG usage pattern:

**Example Execution Flow**
```mermaid
graph TD
    subgraph "Setup Phase"
        LOGGING["Configure logging"]
        VERSIONS["Display version info"]
        IMPORT["Import oqs.rand"]
    end
    
    subgraph "System RNG Demo"
        SWITCH_SYS["randombytes_switch_algorithm('system')"]
        GEN_SYS["randombytes(32)"]
        FORMAT_SYS["Format as hex string"]
        LOG_SYS["Log system RNG output"]
    end
    
    subgraph "OpenSSL RNG Demo"
        PLATFORM_CHECK["Check if not Windows"]
        SWITCH_SSL["randombytes_switch_algorithm('OpenSSL')"]
        GEN_SSL["randombytes(32)"]
        FORMAT_SSL["Format as hex string"]
        LOG_SSL["Log OpenSSL RNG output"]
    end
    
    LOGGING --> VERSIONS
    VERSIONS --> IMPORT
    IMPORT --> SWITCH_SYS
    
    SWITCH_SYS --> GEN_SYS
    GEN_SYS --> FORMAT_SYS
    FORMAT_SYS --> LOG_SYS
    
    LOG_SYS --> PLATFORM_CHECK
    PLATFORM_CHECK -->|Not Windows| SWITCH_SSL
    PLATFORM_CHECK -->|Windows| LOG_SSL
    SWITCH_SSL --> GEN_SSL
    GEN_SSL --> FORMAT_SSL
    FORMAT_SSL --> LOG_SSL
```

### Key Implementation Details

1. **Explicit Import**: The `oqs.rand` module must be explicitly imported as `oqsrand`
2. **Version Logging**: Applications should log both `oqs_version()` and `oqs_python_version()` for debugging
3. **Hex Formatting**: The standard pattern uses `f"{x:02X}"` for uppercase hex with zero-padding
4. **Platform Detection**: Use `platform.system()` to handle algorithm availability

### Expected Output Format

```
liboqs version: 0.x.x
liboqs-python version: 0.x.x
System (default): 1A 2B 3C 4D ... (32 hex bytes)
OpenSSL: 5E 6F 70 81 ... (32 hex bytes, Unix only)
```

Sources: [examples/rand.py:1-30]()