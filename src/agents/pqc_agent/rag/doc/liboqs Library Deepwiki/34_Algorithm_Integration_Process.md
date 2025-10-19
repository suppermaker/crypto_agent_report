# Algorithm Integration Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/algorithms/kem/classic_mceliece.md](docs/algorithms/kem/classic_mceliece.md)
- [docs/algorithms/kem/classic_mceliece.yml](docs/algorithms/kem/classic_mceliece.yml)
- [docs/algorithms/kem/hqc.md](docs/algorithms/kem/hqc.md)
- [docs/algorithms/kem/hqc.yml](docs/algorithms/kem/hqc.yml)
- [docs/algorithms/kem/ntruprime.md](docs/algorithms/kem/ntruprime.md)
- [docs/algorithms/sig/falcon.md](docs/algorithms/sig/falcon.md)
- [docs/algorithms/sig/falcon.yml](docs/algorithms/sig/falcon.yml)
- [docs/algorithms/sig/sphincs.md](docs/algorithms/sig/sphincs.md)
- [docs/algorithms/sig/sphincs.yml](docs/algorithms/sig/sphincs.yml)
- [docs/cbom.json](docs/cbom.json)
- [scripts/copy_from_upstream/copy_from_upstream.yml](scripts/copy_from_upstream/copy_from_upstream.yml)
- [scripts/copy_from_upstream/requirements.in](scripts/copy_from_upstream/requirements.in)
- [scripts/copy_from_upstream/requirements.txt](scripts/copy_from_upstream/requirements.txt)
- [scripts/update_cbom.py](scripts/update_cbom.py)
- [scripts/validate_cbom.sh](scripts/validate_cbom.sh)
- [src/kem/hqc/kem_hqc_128.c](src/kem/hqc/kem_hqc_128.c)
- [src/kem/hqc/kem_hqc_192.c](src/kem/hqc/kem_hqc_192.c)
- [src/kem/hqc/kem_hqc_256.c](src/kem/hqc/kem_hqc_256.c)

</details>



This page documents the process for integrating new post-quantum cryptographic algorithms into the liboqs library. It covers the workflow, tools, and best practices for adding new Key Encapsulation Mechanisms (KEMs) and Digital Signature Algorithms (SIGs) to the codebase. For information about the library's architecture and API, see [Library Architecture](#2).

## Overview

The liboqs library incorporates implementations of post-quantum cryptographic algorithms from various upstream sources. Rather than maintaining independent implementations, liboqs uses an automated system to import code from authoritative algorithm repositories, apply necessary patches, and integrate them into a consistent API framework.

This approach ensures:
- Authoritative implementations from algorithm authors
- Consistent API across all algorithms
- Reproducible builds from specific upstream commits
- Systematic testing and documentation

### Algorithm Integration Workflow

```mermaid
flowchart TD
    subgraph "Integration Process"
        A["1. Configure Algorithm in YAML"] --> B["2. Prepare Patches if needed"]
        B --> C["3. Run copy_from_upstream Script"]
        C --> D["4. Verify and Test"]
        D --> E["5. Update Documentation"]
    end

    subgraph "Source Repositories"
        S1["PQClean Repository"] --> C
        S2["Algorithm Author Repositories"] --> C
        S3["Custom Optimized Implementations"] --> C
    end

    subgraph "Generated Outputs"
        C --> O1["Algorithm Source Files in src/{kem|sig}/{algorithm}/"]
        C --> O2["API Integration Code in src/{kem|sig}/{algorithm}.c"]
        C --> O3["Build System Updates in CMakeLists.txt"]
    end
```

Sources: [scripts/copy_from_upstream/copy_from_upstream.py](), [scripts/copy_from_upstream/copy_from_upstream.yml]()

## Configuration System Architecture

The algorithm integration process is built around the `copy_from_upstream` system, which is driven by configuration in YAML format. This system manages the entire workflow from sourcing code to generating the necessary integration files.

### Copy From Upstream System Components

```mermaid
flowchart TD
    subgraph "Configuration Components"
        YML["copy_from_upstream.yml"] --> UPSTREAMS["upstreams: Repository Definitions"]
        YML --> KEMS["kems: KEM Algorithm Definitions"]
        YML --> SIGS["sigs: Signature Algorithm Definitions"]
        YML --> PATCHES["patches: Code Modifications"]
    end

    subgraph "Python Integration System"
        UPSTREAMS --> SCRIPT["copy_from_upstream.py"]
        KEMS --> SCRIPT
        SIGS --> SCRIPT
        PATCHES --> SCRIPT
        
        SCRIPT --> CLONE["clone_git_repos(): Clone/Update Repositories"]
        CLONE --> CHECKOUT["checkout_git_repos(): Checkout Specific Commits"]
        CHECKOUT --> PATCH["apply_patches(): Apply Patches"]
        PATCH --> COPY["copy_from_upstream(): Copy Implementation Files"]
        COPY --> GENERATE["generate_wrapper(): Generate Integration Code"]
    end

    subgraph "Output Files"
        GENERATE --> SRC["Algorithm Source Files in src/{kem|sig}/{algorithm}/"]
        GENERATE --> API["C API Wrappers in src/{kem|sig}/{algorithm}_*.c"]
        GENERATE --> HEADER["Header Files in include/oqs/{kem|sig}/{algorithm}.h"]
        GENERATE --> CMAKE["CMake Build Entries in CMakeLists.txt"]
        GENERATE --> DOCS["Documentation Files in docs/algorithms/{kem|sig}/"]
    end
```

Sources: [scripts/copy_from_upstream/copy_from_upstream.py:99-128](), [scripts/copy_from_upstream/copy_from_upstream.py:129-196](), [scripts/copy_from_upstream/copy_from_upstream.yml]()

## Upstream Source Configuration

The first section of the `copy_from_upstream.yml` file defines all upstream source repositories from which algorithm implementations are imported. Each entry specifies:

- Repository URL
- Git branch
- Specific commit hash for reproducibility
- Path templates for algorithm metadata
- Patches to apply to the source code

### Upstream Repository Definition Example

```yaml
upstreams:
  - name: pqclean
    git_url: https://github.com/PQClean/PQClean.git
    git_branch: master
    git_commit: 1eacfdafc15ddc5d5759d0b85b4cef26627df181
    kem_meta_path: 'crypto_kem/{pqclean_scheme}/META.yml'
    sig_meta_path: 'crypto_sign/{pqclean_scheme}/META.yml'
    kem_scheme_path: 'crypto_kem/{pqclean_scheme}'
    sig_scheme_path: 'crypto_sign/{pqclean_scheme}'
    patches: [pqclean-sphincs.patch]
    ignore: [...] # Implementations to ignore
```

The `patches` field specifies patch files that will be applied to the source code before integration. These patches can fix bugs, improve performance, or ensure compatibility with the liboqs API.

### Upstream Repository Structure

```mermaid
classDiagram
    class UpstreamRepository {
        name: String
        git_url: String
        git_branch: String
        git_commit: String
        kem_meta_path: String
        sig_meta_path: String
        kem_scheme_path: String
        sig_scheme_path: String
        patches: List~String~
        ignore: List~String~
    }
    
    class PQClean {
        name: "pqclean"
        git_url: "https://github.com/PQClean/PQClean.git"
        structure: "crypto_kem/{scheme}/ or crypto_sign/{scheme}/"
    }
    
    class AlgorithmAuthorRepo {
        name: "pqcrystals-kyber"
        git_url: "https://github.com/pq-crystals/kyber.git"
        structure: "Flat directory with implementations"
    }
    
    UpstreamRepository <|-- PQClean
    UpstreamRepository <|-- AlgorithmAuthorRepo
```

Sources: [scripts/copy_from_upstream/copy_from_upstream.yml:1-24](), [scripts/copy_from_upstream/copy_from_upstream.yml:25-48]()

## Algorithm Definition Structure

KEM and signature algorithms are defined in separate sections of the configuration file. Each algorithm can have multiple parameter sets (schemes) and multiple implementations.

### Algorithm Configuration Structure

```mermaid
classDiagram
    class AlgorithmFamily {
        name: String
        default_implementation: String
        upstream_location: String
        arch_specific_implementations: Map
        arch_specific_upstream_locations: Map
        schemes: List~ParameterSet~
    }
    
    class ParameterSet {
        scheme: String
        pqclean_scheme: String
        pretty_name_full: String
        signed_msg_order: String
        libjade_implementation: Boolean
        libjade_implementations: List~String~
    }
    
    AlgorithmFamily "1" *-- "many" ParameterSet : contains
```

### KEM Algorithm Definition Example

```yaml
kems:
  - name: kyber
    default_implementation: ref
    libjade_implementation: True
    arch_specific_implementations:
                                  aarch64: aarch64
    upstream_location: pqcrystals-kyber
    arch_specific_upstream_locations:
                                  aarch64: oldpqclean
    schemes:
      - scheme: "512"
        pqclean_scheme: kyber512
        pretty_name_full: Kyber512
        libjade_implementation: True
        libjade_implementations:
          - ref
          - avx2
```

### Signature Algorithm Definition Example

```yaml
sigs:
  - name: dilithium
    default_implementation: ref
    upstream_location: pqcrystals-dilithium
    arch_specific_implementations:
                                  aarch64: aarch64
    arch_specific_upstream_locations:
                                  aarch64: oldpqclean
    schemes:
      - scheme: "2"
        pqclean_scheme: dilithium2
        pretty_name_full: Dilithium2
        signed_msg_order: sig_then_msg
```

Sources: [scripts/copy_from_upstream/copy_from_upstream.yml:153-183](), [scripts/copy_from_upstream/copy_from_upstream.yml:206-229]()

## Algorithm Integration Workflow

The integration process follows a well-defined sequence of steps, from configuration to testing.

### Integration Process Sequence

```mermaid
sequenceDiagram
    participant User as "Integrator"
    participant YAML as "copy_from_upstream.yml"
    participant Script as "copy_from_upstream.py"
    participant Git as "Git Repositories"
    participant Build as "Build System"
    participant Test as "Testing System"
    
    User->>YAML: 1. Add/modify algorithm configuration
    User->>Script: 2. Run script
    Script->>YAML: 3. Load configuration (load_yaml())
    Script->>Git: 4. Clone/update repositories (clone_git_repos())
    Script->>Git: 5. Checkout specific commits (checkout_git_repos())
    Script->>Git: 6. Apply patches (apply_patches())
    Script->>Script: 7. Process algorithm metadata (copy_from_upstream())
    Script->>Script: 8. Generate API wrappers (generate_wrapper())
    Script->>liboqs: 9. Copy implementation files
    User->>Build: 10. Build library with new algorithms (cmake, ninja)
    User->>Test: 11. Run tests to verify implementation (ctest)
    User->>User: 12. Update documentation (update_cbom.py)
```

Sources: [scripts/copy_from_upstream/copy_from_upstream.py:99-128](), [scripts/copy_from_upstream/copy_from_upstream.py:129-196](), [scripts/update_cbom.py:132-149]()

## Step-by-Step Integration Process

### 1. Configure Algorithm in YAML

To add a new algorithm, you need to add it to the `copy_from_upstream.yml` file in one of the following sections:

- `kems`: For Key Encapsulation Mechanisms
- `sigs`: For Digital Signature Algorithms

The minimum required fields are:

- `name`: The algorithm family name
- `default_implementation`: Which implementation to use by default
- `upstream_location`: Which upstream repository contains the implementation
- `schemes`: Array of parameter sets for the algorithm

Each scheme requires:
- `scheme`: Short identifier for the parameter set
- `pqclean_scheme`: The name used in the upstream repository
- `pretty_name_full`: Human-readable name

### 2. Prepare Patches (if needed)

If the upstream implementation requires modifications to work with liboqs, create patch files in the `scripts/copy_from_upstream/patches` directory. These patches will be automatically applied during the integration process.

Common reasons for patches include:
- API compatibility adjustments
- Bug fixes
- Optimization improvements
- Security enhancements

### 3. Run the Copy From Upstream Script

Execute the script to perform the integration:

```bash
python3 scripts/copy_from_upstream/copy_from_upstream.py copy
```

This command:
1. Clones or updates the upstream repositories
2. Checks out the specified commits
3. Applies any patches
4. Copies the implementation files to the appropriate directories
5. Generates wrapper code for the liboqs API
6. Updates build system files

### 4. Update Documentation

After integration, update or create documentation:

1. Create algorithm YAML metadata files in `docs/algorithms/{kem|sig}/`
2. Update markdown documentation with algorithm details
3. Update the Cryptography Bill of Materials (CBOM) using `scripts/update_cbom.py`

### 5. Build and Test

Build the library with the new algorithm and run tests:

```bash
mkdir build && cd build
cmake -G Ninja ..
ninja
ctest
```

Sources: [scripts/copy_from_upstream/copy_from_upstream.py:400-456](), [scripts/copy_from_upstream/copy_from_upstream.py:457-533](), [scripts/update_cbom.py]()

## Code Generation and Integration

The integration process automatically generates several files to incorporate the algorithm into the liboqs API. The `generate_wrapper()` function in `copy_from_upstream.py` is responsible for creating the necessary C code to expose the algorithm through the liboqs API.

### File Generation Process

```mermaid
flowchart TD
    subgraph "Input Files"
        YML["copy_from_upstream.yml"] --> SCRIPT["copy_from_upstream.py"]
        UPSTREAM["Upstream Algorithm Source"] --> SCRIPT
    end

    subgraph "Generated Files"
        SCRIPT --> SRC["Algorithm Implementation Files"]
        SCRIPT --> HEADER["Algorithm Header Files"]
        SCRIPT --> API["API Integration Code"]
        SCRIPT --> CMAKE["CMake Build Entries"]
        SCRIPT --> METADATA["Algorithm Metadata"]
    end

    subgraph "Location in Source Tree"
        SRC --> SRC_LOC["src/{kem|sig}/{algorithm}/"]
        HEADER --> HEADER_LOC["include/oqs/{kem|sig}/{algorithm}.h"]
        API --> API_LOC["src/{kem|sig}/{algorithm}.c"]
        API --> PARAM_LOC["src/{kem|sig}/{algorithm}_{param}.c"]
        CMAKE --> CMAKE_LOC["CMakeLists.txt"]
        METADATA --> META_LOC["docs/algorithms/{kem|sig}/{algorithm}.yml"]
    end
```

### Generated API Integration Structure

```mermaid
classDiagram
    class OQS_KEM {
        +char* method_name
        +char* alg_version
        +uint8_t claimed_nist_level
        +bool ind_cca
        +size_t length_public_key
        +size_t length_secret_key
        +size_t length_ciphertext
        +size_t length_shared_secret
        +OQS_STATUS (*keypair)(uint8_t*, uint8_t*)
        +OQS_STATUS (*encaps)(uint8_t*, uint8_t*, const uint8_t*)
        +OQS_STATUS (*decaps)(uint8_t*, const uint8_t*, const uint8_t*)
    }
    
    class OQS_SIG {
        +char* method_name
        +char* alg_version
        +uint8_t claimed_nist_level
        +bool euf_cma
        +size_t length_public_key
        +size_t length_secret_key
        +size_t length_signature
        +OQS_STATUS (*keypair)(uint8_t*, uint8_t*)
        +OQS_STATUS (*sign)(uint8_t*, size_t*, const uint8_t*, size_t, const uint8_t*)
        +OQS_STATUS (*verify)(const uint8_t*, size_t, const uint8_t*, size_t, const uint8_t*)
    }
    
    class AlgorithmImplementation {
        +int crypto_kem_keypair(uint8_t*, uint8_t*)
        +int crypto_kem_enc(uint8_t*, uint8_t*, const uint8_t*)
        +int crypto_kem_dec(uint8_t*, const uint8_t*, const uint8_t*)
    }
    
    OQS_KEM --> AlgorithmImplementation : wraps
    OQS_SIG --> AlgorithmImplementation : wraps
```

Sources: [scripts/copy_from_upstream/copy_from_upstream.py:400-456](), [scripts/copy_from_upstream/copy_from_upstream.py:457-533](), [src/kem/hqc/kem_hqc_128.c:9-33]()

## Special Handling for Platform-Specific Implementations

Some algorithms include optimized implementations for specific platforms or CPU features. The integration system handles these by:

1. Defining platform-specific implementation identifiers in the YAML configuration
2. Copying implementation files to architecture-specific directories
3. Generating code that selects the appropriate implementation at runtime based on CPU features

### Architecture-Specific Configuration

```yaml
arch_specific_implementations:
                              aarch64: aarch64
arch_specific_upstream_locations:
                              aarch64: oldpqclean
```

The liboqs runtime system will automatically select the most optimized available implementation for the current platform using CPU feature detection.

### Implementation Selection Logic

```mermaid
flowchart TD
    START["OQS_KEM_{algorithm}_new()"] --> DETECT["OQS_CPU_has_extension()"]
    DETECT --> CHECK["Check Available Implementations"]
    CHECK --> AVX2{"AVX2 Available?"}
    AVX2 -->|Yes| AVX2_IMPL["Use PQCLEAN_{ALGORITHM}_AVX2_* functions"]
    AVX2 -->|No| ARM{"ARM NEON Available?"}
    ARM -->|Yes| ARM_IMPL["Use PQCLEAN_{ALGORITHM}_AARCH64_* functions"]
    ARM -->|No| REF["Use PQCLEAN_{ALGORITHM}_CLEAN_* functions"]
    
    AVX2_IMPL --> DONE["Return Initialized OQS_KEM Object"]
    ARM_IMPL --> DONE
    REF --> DONE
```

### CPU Feature Detection System

```mermaid
classDiagram
    class OQS_CPU {
        +bool initialized
        +uint64_t cpu_extensions
        +void OQS_CPU_init()
        +bool OQS_CPU_has_extension(OQS_CPU_EXT_ID ext_id)
    }
    
    class CPU_Extensions {
        +OQS_CPU_EXT_AES
        +OQS_CPU_EXT_AVX
        +OQS_CPU_EXT_AVX2
        +OQS_CPU_EXT_AVX512
        +OQS_CPU_EXT_BMI1
        +OQS_CPU_EXT_BMI2
        +OQS_CPU_EXT_PCLMULQDQ
        +OQS_CPU_EXT_POPCNT
        +OQS_CPU_EXT_ARM_AES
        +OQS_CPU_EXT_ARM_SHA2
        +OQS_CPU_EXT_ARM_SHA3
        +OQS_CPU_EXT_ARM_NEON
    }
    
    OQS_CPU --> CPU_Extensions : detects
```

Sources: [scripts/copy_from_upstream/copy_from_upstream.yml:156-161](), [scripts/copy_from_upstream/copy_from_upstream.yml:211-213]()

## Build System Integration

The `copy_from_upstream.py` script also updates the build system to include the new algorithm. This involves:

1. Adding entries to CMakeLists.txt for each algorithm implementation
2. Creating build options to enable/disable specific algorithms
3. Setting up algorithm-specific compiler flags and dependencies

### CMake Build System Integration

```mermaid
flowchart TD
    subgraph "CMake Configuration"
        CMAKE["CMakeLists.txt"] --> OPTIONS["Algorithm Enable Options"]
        CMAKE --> SOURCES["Algorithm Source Files"]
        CMAKE --> FLAGS["Compiler Flags"]
        CMAKE --> DEPS["Dependencies"]
    end
    
    subgraph "Algorithm Options"
        OPTIONS --> KEM_OPT["OQS_ENABLE_KEM_{algorithm}"]
        OPTIONS --> SIG_OPT["OQS_ENABLE_SIG_{algorithm}"]
        OPTIONS --> IMPL_OPT["OQS_USE_{algorithm}_{implementation}"]
    end
    
    subgraph "Conditional Compilation"
        KEM_OPT --> KEM_DEF["#define OQS_ENABLE_KEM_{algorithm}"]
        SIG_OPT --> SIG_DEF["#define OQS_ENABLE_SIG_{algorithm}"]
        IMPL_OPT --> IMPL_DEF["#define OQS_USE_{algorithm}_{implementation}"]
    end
    
    subgraph "Build Targets"
        SOURCES --> LIB["liboqs Library"]
        KEM_DEF --> LIB
        SIG_DEF --> LIB
        IMPL_DEF --> LIB
        FLAGS --> LIB
        DEPS --> LIB
    end
```

### Algorithm Build Configuration

Each algorithm gets build options following this pattern:

```
OQS_ENABLE_KEM_{algorithm}
OQS_ENABLE_SIG_{algorithm}
```

For example:
- `OQS_ENABLE_KEM_KYBER`
- `OQS_ENABLE_SIG_DILITHIUM`

These options can be set when configuring the build with CMake:

```bash
cmake -DOQS_ENABLE_KEM_KYBER=ON -DOQS_ENABLE_SIG_DILITHIUM=ON ..
```

Sources: [.github/workflows/linux.yml:42-54]()

## Documentation Updates

The integration process includes updating documentation, particularly:

1. Algorithm metadata files (YAML format)
2. Markdown documentation with implementation details
3. Cryptography Bill of Materials (CBOM)

### Documentation Components

```mermaid
flowchart TD
    subgraph "Algorithm Documentation"
        YAML_META["Algorithm YAML Metadata"] --> MD_DOC["Markdown Documentation"]
        YAML_META --> CBOM["Cryptography Bill of Materials"]
    end
    
    subgraph "YAML Metadata Structure"
        YAML_META --> ALG_TYPE["Algorithm Type and Assumptions"]
        YAML_META --> AUTHORS["Authors and Submitters"]
        YAML_META --> PARAMS["Parameter Sets and Security Levels"]
        YAML_META --> IMPLS["Implementation Characteristics"]
    end
    
    subgraph "CBOM Generation"
        YAML_META --> UPDATE_CBOM["scripts/update_cbom.py"]
        UPDATE_CBOM --> CBOM_JSON["docs/cbom.json"]
    end
    
    subgraph "Documentation Files"
        MD_DOC --> MD_FILE["docs/algorithms/{kem|sig}/{algorithm}.md"]
        YAML_META --> YAML_FILE["docs/algorithms/{kem|sig}/{algorithm}.yml"]
        CBOM --> CBOM_FILE["docs/cbom.json"]
    end
```

### YAML Metadata Structure

Each algorithm has a YAML metadata file that describes:
- Algorithm types and cryptographic assumptions
- Authors and submitters
- Parameter sets and claimed security levels
- Implementation characteristics and platform support

### CBOM Generation

The Cryptography Bill of Materials (CBOM) is generated to document all cryptographic algorithms included in the library. This is updated using:

```bash
python3 scripts/update_cbom.py
```

The CBOM follows the CycloneDX specification and includes detailed information about each cryptographic algorithm, its parameter sets, and implementations.

Sources: [scripts/update_cbom.py:132-149](), [docs/cbom.json](), [docs/algorithms/kem/classic_mceliece.yml](), [docs/algorithms/sig/sphincs.yml]()

## Testing Integrated Algorithms

After integration, algorithms should be tested thoroughly using the liboqs testing framework. 

### Testing Framework Architecture

```mermaid
flowchart TD
    subgraph "Testing Framework Components"
        FUNC["Functionality Tests"] --> TEST_KEM["test_kem.c"]
        FUNC --> TEST_SIG["test_sig.c"]
        
        KAT["Known Answer Tests"] --> KAT_KEM["kat_kem.c"]
        KAT --> KAT_SIG["kat_sig.c"]
        
        PERF["Performance Tests"] --> SPEED_KEM["speed_kem.c"]
        PERF --> SPEED_SIG["speed_sig.c"]
        
        MEM["Memory Tests"] --> MEM_KEM["test_kem_mem.c"]
        MEM --> MEM_SIG["test_sig_mem.c"]
    end
    
    subgraph "Test Execution"
        TEST_KEM --> CTEST["CTest Test Runner"]
        TEST_SIG --> CTEST
        KAT_KEM --> CTEST
        KAT_SIG --> CTEST
        SPEED_KEM --> CTEST
        SPEED_SIG --> CTEST
        MEM_KEM --> CTEST
        MEM_SIG --> CTEST
    end
    
    subgraph "CI/CD Integration"
        CTEST --> CI["GitHub Actions Workflows"]
        CI --> PLATFORMS["Multiple Platform Tests"]
        CI --> COMPILERS["Multiple Compiler Tests"]
        CI --> SANITIZERS["Memory/Address Sanitizers"]
    end
```

### Key Tests Include:

1. **Functionality Tests**: Verify basic operations (keypair generation, encapsulation/decapsulation, signing/verification)
2. **Known Answer Tests (KAT)**: Check that implementations produce expected outputs for given inputs
3. **Performance Tests**: Benchmark algorithm performance
4. **Memory Tests**: Check for memory leaks and measure memory usage
5. **Cross-Platform Tests**: Verify operation on different architectures

### Running Tests

```bash
cd build
ctest -V -R {algorithm_name}
```

Sources: [.github/workflows/linux.yml:134]()

## Best Practices for Algorithm Integration

1. **Always specify exact git commits** in upstream repository references to ensure reproducibility
2. **Create clean, minimal patches** for upstream code modifications
3. **Test on multiple platforms** to ensure cross-platform compatibility
4. **Update documentation completely** with accurate implementation details
5. **Verify security properties** are maintained in the integration process
6. **Follow the existing pattern** for similar algorithms as a guide

### Integration Checklist

| Step | Action | Details |
|------|--------|---------|
| 1 | Configure upstream repository | Add entry to `upstreams` section in copy_from_upstream.yml |
| 2 | Define algorithm | Add entry to `kems` or `sigs` section with all parameter sets |
| 3 | Create patches if needed | Place in scripts/copy_from_upstream/patches/ directory |
| 4 | Run integration script | `python3 scripts/copy_from_upstream/copy_from_upstream.py copy` |
| 5 | Create documentation | Add YAML and markdown files in docs/algorithms/ |
| 6 | Update CBOM | Run `python3 scripts/update_cbom.py` |
| 7 | Build and test | Verify functionality with `ctest` |
| 8 | Test on multiple platforms | Ensure cross-platform compatibility |

## Troubleshooting Common Issues

| Issue | Possible Cause | Solution |
|-------|----------------|----------|
| Integration script fails | Missing dependencies | Install required Python packages with `pip install -r scripts/copy_from_upstream/requirements.txt` |
| Build fails with new algorithm | Incorrect paths in YAML | Double-check path templates in copy_from_upstream.yml |
| Algorithm works on some platforms but not others | Platform-specific issues | Ensure platform-specific implementations are properly configured |
| Tests fail for integrated algorithm | Patches not correctly applied | Check patch application logs and update patches as needed |
| Runtime CPU detection selects wrong implementation | CPU feature detection issue | Verify CPU feature detection code for the specific architecture |
| Memory leaks in tests | Resource management issues | Check for proper cleanup in algorithm implementation |

Sources: [scripts/copy_from_upstream/requirements.txt](), [scripts/copy_from_upstream/requirements.in]()

## Algorithm Integration Example: ML-KEM (Kyber)

As a concrete example, here's how the ML-KEM (Kyber) algorithm is integrated:

```yaml
- name: ml_kem
  default_implementation: ref
  arch_specific_implementations:
                                cuda: cuda
  arch_specific_upstream_locations:
                                cuda: cupqc
  upstream_location: mlkem-native
  derandomized_keypair: true
  schemes:
    - scheme: "512"
      pqclean_scheme: ml-kem-512
      pretty_name_full: ML-KEM-512
    - scheme: "768"
      pqclean_scheme: ml-kem-768
      pretty_name_full: ML-KEM-768
    - scheme: "1024"
      pqclean_scheme: ml-kem-1024
      pretty_name_full: ML-KEM-1024
```

This configuration:
1. Specifies `mlkem-native` as the primary upstream source
2. Adds a CUDA implementation from the `cupqc` repository
3. Defines three parameter sets: 512, 768, and 1024
4. Enables derandomized keypair generation

The integration system will:
1. Clone both repositories (mlkem-native and cupqc)
2. Copy the appropriate source files for each implementation
3. Generate API wrappers that expose the implementations through the liboqs API
4. Create documentation and update the build system

Sources: [scripts/copy_from_upstream/copy_from_upstream.yml:184-204](), [docs/algorithms/kem/kyber.md]()