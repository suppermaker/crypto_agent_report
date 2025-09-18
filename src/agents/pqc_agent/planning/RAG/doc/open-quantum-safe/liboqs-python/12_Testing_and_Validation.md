# Testing and Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker/minitest.py](docker/minitest.py)
- [tests/test_kem.py](tests/test_kem.py)
- [tests/test_sig.py](tests/test_sig.py)
- [tests/test_stfl_sig.py](tests/test_stfl_sig.py)

</details>



This document covers the comprehensive testing framework and validation procedures for liboqs-python. It explains how to run tests, understand test results, and validate your installation of the library. For information about building and development workflows, see [Building from Source](#6.1). For CI/CD automation details, see [CI/CD and Automation](#6.3).

## Test Suite Architecture

The liboqs-python test suite is organized into focused test modules that validate different cryptographic primitives and system behaviors. The testing framework uses `nose2` as the primary test runner and employs parametric testing to validate all supported algorithms.

```mermaid
graph TB
    subgraph "Test Modules"
        SIG_TEST["test_sig.py<br/>Digital Signature Tests"]
        KEM_TEST["test_kem.py<br/>Key Encapsulation Tests"] 
        STFL_TEST["test_stfl_sig.py<br/>Stateful Signature Tests"]
        MINI_TEST["minitest.py<br/>Integration Tests"]
    end
    
    subgraph "Test Categories"
        CORRECTNESS["Correctness Tests<br/>check_correctness()"]
        ERROR_HANDLING["Error Handling<br/>test_not_supported()"]
        ATTRIBUTES["Attribute Validation<br/>test_python_attributes()"]
        WRONG_INPUT["Invalid Input Tests<br/>test_wrong_message()"]
    end
    
    subgraph "Test Infrastructure"
        NOSE2["nose2 Test Runner"]
        PARAMETRIC["Parametric Testing<br/>get_enabled_*_mechanisms()"]
        PLATFORM["Platform Handling<br/>disabled_*_patterns"]
    end
    
    subgraph "Validation Targets"
        ALG_SUPPORT["Algorithm Support<br/>MechanismNotSupportedError"]
        ALG_ENABLED["Algorithm Availability<br/>MechanismNotEnabledError"]
        CRYPTO_OPS["Cryptographic Operations<br/>sign/verify, encap/decap"]
        API_PROPS["API Properties<br/>length_*, claimed_nist_level"]
    end
    
    SIG_TEST --> CORRECTNESS
    KEM_TEST --> CORRECTNESS
    STFL_TEST --> CORRECTNESS
    
    SIG_TEST --> ERROR_HANDLING
    KEM_TEST --> ERROR_HANDLING
    STFL_TEST --> ERROR_HANDLING
    
    SIG_TEST --> ATTRIBUTES
    KEM_TEST --> ATTRIBUTES
    STFL_TEST --> ATTRIBUTES
    
    NOSE2 --> SIG_TEST
    NOSE2 --> KEM_TEST
    NOSE2 --> STFL_TEST
    
    PARAMETRIC --> SIG_TEST
    PARAMETRIC --> KEM_TEST
    PARAMETRIC --> STFL_TEST
    
    CORRECTNESS --> CRYPTO_OPS
    ERROR_HANDLING --> ALG_SUPPORT
    ERROR_HANDLING --> ALG_ENABLED
    ATTRIBUTES --> API_PROPS
```

Sources: [tests/test_sig.py:1-182](), [tests/test_kem.py:1-142](), [tests/test_stfl_sig.py:1-169](), [docker/minitest.py:1-73]()

## Running Tests

### Basic Test Execution

The test suite can be executed using the `nose2` test runner. Each test module can be run independently or as part of the complete suite:

```bash
# Run all tests
python -m nose2

# Run specific test modules
python -m tests.test_sig
python -m tests.test_kem
python -m tests.test_stfl_sig
```

### Direct Module Execution

Each test module includes a `__main__` block that automatically invokes `nose2` when run directly:

```bash
python tests/test_sig.py
python tests/test_kem.py
python tests/test_stfl_sig.py
```

The modules handle missing `nose2` dependencies gracefully, providing clear error messages for installation requirements.

Sources: [tests/test_sig.py:174-182](), [tests/test_kem.py:134-142](), [tests/test_stfl_sig.py:161-169]()

## Test Categories and Validation

### Correctness Testing

The core validation ensures that cryptographic operations work correctly across all enabled algorithms. The tests use parametric generation to validate every supported algorithm:

```mermaid
graph LR
    subgraph "Signature Correctness"
        SIG_GEN["generate_keypair()"]
        SIG_SIGN["sign(message)"]
        SIG_VERIFY["verify(message, signature, public_key)"]
    end
    
    subgraph "KEM Correctness"
        KEM_GEN["generate_keypair()"]
        KEM_ENCAP["encap_secret(public_key)"]
        KEM_DECAP["decap_secret(ciphertext)"]
    end
    
    subgraph "Validation Logic"
        MSG_RANDOM["Random 100-byte message<br/>random.getrandbits(8)"]
        ASSERT_VALID["assert verify() == True"]
        ASSERT_EQUAL["assert shared_secret_client == shared_secret_server"]
    end
    
    SIG_GEN --> SIG_SIGN
    SIG_SIGN --> SIG_VERIFY
    SIG_VERIFY --> ASSERT_VALID
    
    KEM_GEN --> KEM_ENCAP
    KEM_ENCAP --> KEM_DECAP
    KEM_DECAP --> ASSERT_EQUAL
    
    MSG_RANDOM --> SIG_SIGN
    MSG_RANDOM --> KEM_ENCAP
```

The correctness tests validate:
- **Basic Operations**: [tests/test_sig.py:30-36]() and [tests/test_kem.py:43-49]()
- **Context String Support**: [tests/test_sig.py:38-45]() for signatures that support context strings
- **Seed-based Generation**: [tests/test_kem.py:26-34]() for KEMs supporting deterministic key generation

Sources: [tests/test_sig.py:14-49](), [tests/test_kem.py:36-49](), [tests/test_stfl_sig.py:34-49]()

### Error Handling Validation

The test suite validates proper exception handling for various error conditions:

| Test Function | Validates | Expected Exception |
|---------------|-----------|-------------------|
| `test_not_supported()` | Unsupported algorithm names | `MechanismNotSupportedError` |
| `test_not_enabled()` | Disabled but supported algorithms | `MechanismNotEnabledError` |
| `test_wrong_message()` | Invalid message verification | `assert not verify()` |
| `test_wrong_signature()` | Corrupted signature data | `assert not verify()` |
| `test_wrong_public_key()` | Invalid public key usage | `assert not verify()` |

The error handling tests ensure robust behavior when:
- Using non-existent algorithm names: [tests/test_sig.py:120-132]()
- Attempting to use supported but disabled algorithms: [tests/test_sig.py:134-149]()
- Providing corrupted or wrong cryptographic inputs: [tests/test_sig.py:72-118]()

Sources: [tests/test_sig.py:120-149](), [tests/test_kem.py:73-102](), [tests/test_stfl_sig.py:106-135]()

### Attribute Validation

The test suite validates that all algorithm objects expose correct metadata and properties:

```mermaid
graph TB
    subgraph "Common Attributes"
        METHOD_NAME["method_name<br/>Algorithm identifier"]
        ALG_VERSION["alg_version<br/>Implementation version"]
        PUB_KEY_LEN["length_public_key<br/>Public key size"]
        SEC_KEY_LEN["length_secret_key<br/>Secret key size"]
    end
    
    subgraph "Signature Specific"
        SIG_LEN["length_signature<br/>Signature size"]
        NIST_LEVEL["claimed_nist_level<br/>Security level (1-5)"]
        CTX_SUPPORT["sig_with_ctx_support<br/>Context string capability"]
    end
    
    subgraph "KEM Specific"
        CIPHER_LEN["length_ciphertext<br/>Ciphertext size"]
        SHARED_LEN["length_shared_secret<br/>Shared secret size"]
        SEED_LEN["length_keypair_seed<br/>Seed generation support"]
    end
    
    subgraph "Validation Rules"
        NON_ZERO["Lengths > 0"]
        VALID_LEVEL["1 <= nist_level <= 5"]
        NAME_MATCH["method_name == algorithm_name"]
        VERSION_DEF["alg_version is not None"]
    end
    
    METHOD_NAME --> NAME_MATCH
    ALG_VERSION --> VERSION_DEF
    PUB_KEY_LEN --> NON_ZERO
    SEC_KEY_LEN --> NON_ZERO
    SIG_LEN --> NON_ZERO
    CIPHER_LEN --> NON_ZERO
    SHARED_LEN --> NON_ZERO
    NIST_LEVEL --> VALID_LEVEL
```

Sources: [tests/test_sig.py:151-172](), [tests/test_kem.py:104-132](), [tests/test_stfl_sig.py:137-159]()

### Context String Feature Testing

For signature algorithms supporting context strings, additional validation ensures proper API behavior:

- **Feature Detection**: Validates that `sig_with_ctx_support` matches the native C API: [tests/test_sig.py:47-70]()
- **Context Operations**: Tests `sign_with_ctx_str()` and `verify_with_ctx_str()` methods
- **Error Handling**: Ensures unsupported algorithms raise appropriate exceptions when context methods are called

Sources: [tests/test_sig.py:21-70]()

## Platform-Specific Testing

The test suite includes platform-specific handling to accommodate differences in algorithm availability:

```mermaid
graph LR
    subgraph "Platform Detection"
        PLATFORM_CHECK["platform.system()"]
        WINDOWS["Windows Platform"]
        OTHER["Linux/macOS/Other"]
    end
    
    subgraph "Algorithm Filtering"
        DISABLED_PATTERNS["disabled_*_patterns[]"]
        FILTER_LOGIC["Skip algorithms matching patterns"]
        TEST_EXECUTION["Execute tests on remaining algorithms"]
    end
    
    PLATFORM_CHECK --> WINDOWS
    PLATFORM_CHECK --> OTHER
    WINDOWS --> DISABLED_PATTERNS
    OTHER --> DISABLED_PATTERNS
    DISABLED_PATTERNS --> FILTER_LOGIC
    FILTER_LOGIC --> TEST_EXECUTION
```

Currently, the pattern lists are empty for all platforms, but the infrastructure supports disabling problematic algorithms when needed.

Sources: [tests/test_sig.py:7-12](), [tests/test_kem.py:7-12](), [tests/test_stfl_sig.py:17-21]()

## Integration Testing

### Minimal Validation Test

The `minitest.py` script provides a lightweight integration test that validates basic functionality and external connectivity:

| Test Component | Purpose | Validation |
|----------------|---------|------------|
| Basic Signature | Tests core signature operations | `Dilithium2` sign/verify cycle |
| TLS Integration | Validates post-quantum TLS support | Connects to test.openquantumsafe.org |
| Algorithm Coverage | Tests multiple KEM/signature combinations | Iterates through assignments.json |

The integration test performs real-world validation by:
1. Testing basic cryptographic operations: [docker/minitest.py:11-26]()
2. Retrieving and validating certificates from the OQS test server: [docker/minitest.py:29-50]()
3. Testing algorithm combinations in live TLS connections: [docker/minitest.py:51-73]()

Sources: [docker/minitest.py:1-73]()

### Stateful Signature Key Management

For stateful signatures, the test suite includes specialized key management and persistence testing:

```mermaid
graph TB
    subgraph "Key Management"
        KEY_DIR["data/xmss_xmssmt_keys/<br/>Persistent key storage"]
        LOAD_GEN["gen_or_load_stateful_signature_key()"]
        KEY_REUSE["Reuse existing keys when available"]
    end
    
    subgraph "Test Strategies"
        SKIP_LMS["Skip LMS algorithms<br/>Limited signature counts"]
        PRIVATE_KEY["Load from private_key parameter"]
        FRESH_KEY["Generate new keypair"]
    end
    
    subgraph "State Validation"
        SIG_COUNT["Signatures remaining"]
        KEY_EXPORT["Key export/import"]
        STATE_MGMT["State persistence"]
    end
    
    KEY_DIR --> LOAD_GEN
    LOAD_GEN --> KEY_REUSE
    LOAD_GEN --> FRESH_KEY
    PRIVATE_KEY --> FRESH_KEY
    SKIP_LMS --> KEY_REUSE
```

The stateful signature tests handle the complexities of limited-use keys by persisting keys between test runs and skipping certain algorithms with very limited signature counts.

Sources: [tests/test_stfl_sig.py:12-32](), [tests/test_stfl_sig.py:34-49]()

## Validation Procedures

### Installation Validation

To validate a fresh liboqs-python installation:

1. **Basic Import Test**: Verify the module loads correctly
2. **Algorithm Discovery**: Check that expected algorithms are available
3. **Functionality Test**: Run a simple cryptographic operation
4. **Full Test Suite**: Execute the complete test suite

### Performance Validation

While the test suite focuses on correctness, performance characteristics can be validated by:
- Measuring key generation times across algorithms
- Comparing signature/verification performance
- Evaluating memory usage patterns during operations

### Compatibility Validation

The test framework validates compatibility by:
- Testing against all enabled algorithms in the underlying liboqs library
- Verifying proper error handling for unsupported operations
- Ensuring consistent behavior across different platforms

Sources: [tests/test_sig.py:1-182](), [tests/test_kem.py:1-142](), [tests/test_stfl_sig.py:1-169](), [docker/minitest.py:1-73]()