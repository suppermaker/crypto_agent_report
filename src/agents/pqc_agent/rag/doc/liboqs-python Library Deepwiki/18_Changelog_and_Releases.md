# Changelog and Releases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGES.md](CHANGES.md)
- [RELEASE.md](RELEASE.md)

</details>



This page documents the complete release history of liboqs-python, version migration guidance, and the relationship between liboqs-python releases and the underlying liboqs C library. It covers versioning strategy, major API changes, and upgrade considerations for each release.

For information about project configuration and build settings, see [Project Configuration](#7.2). For development workflows and CI/CD processes, see [CI/CD and Automation](#6.3).

## Current Release Status

The current release is **version 0.14.0**, released on July 10, 2025. This represents the 11th major release of liboqs-python and includes significant new functionality for stateful signatures.

**Release Timeline for Version 0.14.0**
```mermaid
timeline
    title "liboqs-python 0.14.0 Release Process"
    
    section "Development"
        "Stateful Signatures" : "Added StatefulSignature class"
        "ML-KEM Seeds" : "Added generate_keypair_seed() support"
        
    section "Dependencies"
        "liboqs 0.14.0" : "Updated underlying C library"
        "Algorithm Support" : "New enumeration helpers added"
        
    section "Release"
        "July 10, 2025" : "Version 0.14.0 published"
        "GitHub Release" : "Tag 0.14.0 created"
```

**Sources:** [RELEASE.md:1-45]()

## Release Process and Versioning Strategy

liboqs-python follows a semantic versioning approach tied to the underlying liboqs C library major and minor versions, with independent patch versions for Python-specific fixes.

**Version Compatibility Strategy**
```mermaid
graph TB
    subgraph "Version Checking Process"
        PY_VER["liboqs-python Version<br/>oqs_python_version()"]
        C_VER["liboqs C Library Version<br/>oqs_version()"]
        VERSION_PARSE["version() Function<br/>oqs.py:parse major.minor.patch"]
    end
    
    subgraph "Compatibility Rules"
        MAJOR_MINOR["Major.Minor Must Match<br/>Between Python and C versions"]
        PATCH_IGNORE["Patch Versions<br/>Can Differ Independently"]
        WARNING["Warning Issued<br/>If major/minor mismatch"]
    end
    
    subgraph "Release Components"
        RELEASE_MD["RELEASE.md<br/>Current version details"]
        CHANGES_MD["CHANGES.md<br/>Complete changelog"]
        GITHUB_TAG["GitHub Release Tag<br/>Automated via CI/CD"]
    end
    
    PY_VER --> VERSION_PARSE
    C_VER --> VERSION_PARSE
    VERSION_PARSE --> MAJOR_MINOR
    VERSION_PARSE --> PATCH_IGNORE
    MAJOR_MINOR --> WARNING
    
    WARNING --> RELEASE_MD
    CHANGES_MD --> GITHUB_TAG
    RELEASE_MD --> GITHUB_TAG
```

**Sources:** [CHANGES.md:4-9](), [RELEASE.md:35-37]()

## Major Version History

The following table summarizes the significant releases and their key changes:

| Version | Release Date | Key Changes | liboqs Version |
|---------|--------------|-------------|----------------|
| 0.14.0 | July 10, 2025 | Stateful signatures, ML-KEM seed generation | 0.14.0 |
| 0.12.0 | January 15, 2025 | Context string support, ML-DSA/ML-KEM defaults | 0.12.0 |
| 0.10.0 | April 1, 2024 | Automatic liboqs installation, Markdown changelog | 0.10.0 |
| 0.9.0 | October 30, 2023 | Function name conventions, Python 3.8 minimum | 0.9.0 |
| 0.8.0 | July 5, 2023 | Docker support, pyproject.toml migration | 0.8.0 |
| 0.7.2 | August 27, 2022 | Version retrieval functions | 0.7.2 |
| 0.7.1 | January 5, 2022 | Version numbering alignment with liboqs | 0.7.1 |

**API Evolution Across Versions**
```mermaid
graph LR
    subgraph "Version 0.1.0 - 0.7.1"
        V1_API["Basic KEM/Signature<br/>• KeyEncapsulation<br/>• Signature<br/>• Basic RNG support"]
    end
    
    subgraph "Version 0.8.0 - 0.9.0"
        V2_API["Infrastructure Updates<br/>• pyproject.toml<br/>• Function naming conventions<br/>• is_kem_enabled()"]
    end
    
    subgraph "Version 0.10.0 - 0.12.0"
        V3_API["Enhanced Functionality<br/>• Automatic liboqs install<br/>• Context string support<br/>• sign_with_ctx_str()"]
    end
    
    subgraph "Version 0.14.0"
        V4_API["Stateful Signatures<br/>• StatefulSignature class<br/>• generate_keypair_seed()<br/>• State management"]
    end
    
    V1_API --> V2_API
    V2_API --> V3_API
    V3_API --> V4_API
```

**Sources:** [CHANGES.md:10-92]()

## Key API Changes by Version

### Version 0.14.0 - Stateful Signatures
- **New Class:** `StatefulSignature` for hash-based signatures with state management
- **New Functions:** 
  - `get_enabled_stateful_sig_mechanisms()`
  - `get_supported_stateful_sig_mechanisms()`
  - `KeyEncapsulation.generate_keypair_seed()` for ML-KEM

### Version 0.12.0 - Context String Support
- **New Methods:**
  - `Signature.sign_with_ctx_str(message, context)`
  - `Signature.verify_with_ctx_str(message, signature, context, public_key)`
- **Error Handling:** `RuntimeError` now raised instead of returning 0 on failures
- **Platform Fix:** Buffer size types corrected from `c_int` to `c_size_t`

### Version 0.10.0 - Automatic Dependencies
- **Dependency Management:** Automatic liboqs installation when not detected
- **Documentation:** Migrated from plain text to Markdown format
- **NIST PRNG:** Removed due to liboqs API changes

### Version 0.9.0 - Naming Conventions
- **Function Renaming:** Updated to follow Python conventions
  - `is_KEM_enabled()` → `is_kem_enabled()`
  - `get_enabled_KEM_mechanisms()` → `get_enabled_kem_mechanisms()`
  - `get_supported_KEM_mechanisms()` → `get_supported_kem_mechanisms()`

**Sources:** [CHANGES.md:1-42]()

## Migration Guidelines

### Upgrading to Version 0.14.0

**New Stateful Signature Usage:**
```python
# Check for stateful signature support
if oqs.is_sig_enabled("LMS"):
    stateful_sig = oqs.StatefulSignature("LMS")
    # Use new state management features
```

**ML-KEM Seed Generation:**
```python
# New seed-based key generation
kem = oqs.KeyEncapsulation("ML-KEM-512")
public_key, secret_key = kem.generate_keypair_seed(seed)
```

### Upgrading from Pre-0.12.0

**Context String Migration:**
```python
# Old way (still supported)
signature = sig.sign(message)

# New way with context strings
signature = sig.sign_with_ctx_str(message, context_string)
```

### Upgrading from Pre-0.9.0

**Function Name Updates:**
```python
# Old naming (deprecated)
mechanisms = oqs.get_enabled_KEM_mechanisms()

# New naming (required)
mechanisms = oqs.get_enabled_kem_mechanisms()
```

**Sources:** [CHANGES.md:13-24](), [CHANGES.md:39-42]()

## Release Dependency Matrix

**liboqs-python to liboqs C Library Relationship**
```mermaid
graph TB
    subgraph "Python Release Process"
        PY_DEV["Python Development<br/>liboqs-python features"]
        PY_TEST["Python Testing<br/>Against liboqs versions"]
        PY_RELEASE["Python Release<br/>Versioned with liboqs"]
    end
    
    subgraph "C Library Releases"
        C_MAJOR["liboqs Major Release<br/>Algorithm updates"]
        C_MINOR["liboqs Minor Release<br/>Feature additions"]
        C_PATCH["liboqs Patch Release<br/>Bug fixes"]
    end
    
    subgraph "Compatibility Checking"
        VER_CHECK["Version Validation<br/>version() function in oqs.py"]
        WARN_SYSTEM["Warning System<br/>Major/minor mismatch detection"]
        AUTO_INSTALL["Automatic Installation<br/>When liboqs not found"]
    end
    
    C_MAJOR --> PY_DEV
    C_MINOR --> PY_DEV
    PY_DEV --> PY_TEST
    PY_TEST --> VER_CHECK
    VER_CHECK --> WARN_SYSTEM
    VER_CHECK --> PY_RELEASE
    
    PY_RELEASE --> AUTO_INSTALL
    C_PATCH -.-> AUTO_INSTALL
```

**Sources:** [CHANGES.md:4-9](), [CHANGES.md:33](), [RELEASE.md:21-23]()

## Release Artifacts and Distribution

Each release includes multiple distribution formats and deployment targets:

| Artifact Type | Location | Purpose |
|---------------|----------|---------|
| Source Package | PyPI | `pip install` distribution |
| Docker Images | Docker Hub | Containerized environment |
| GitHub Release | GitHub Tags | Source code and release notes |
| Documentation | README.md | Usage instructions |

**Release Publication Workflow**
```mermaid
graph LR
    subgraph "Source Management"
        SRC_CODE["Source Code<br/>oqs/ package"]
        RELEASE_NOTES["Release Documentation<br/>RELEASE.md, CHANGES.md"]
    end
    
    subgraph "Build Process"
        CI_BUILD["CI/CD Pipeline<br/>python_detailed.yml"]
        DOCKER_BUILD["Docker Build<br/>openquantumsafe/python"]
        PACKAGE_BUILD["Python Package<br/>pyproject.toml"]
    end
    
    subgraph "Distribution"
        PYPI["PyPI Repository<br/>pip installable"]
        DOCKER_HUB["Docker Hub<br/>Container images"]
        GITHUB_REL["GitHub Releases<br/>Source + artifacts"]
    end
    
    SRC_CODE --> CI_BUILD
    RELEASE_NOTES --> CI_BUILD
    CI_BUILD --> DOCKER_BUILD
    CI_BUILD --> PACKAGE_BUILD
    
    PACKAGE_BUILD --> PYPI
    DOCKER_BUILD --> DOCKER_HUB
    CI_BUILD --> GITHUB_REL
```

**Sources:** [RELEASE.md:35-37](), [CHANGES.md:47-48]()