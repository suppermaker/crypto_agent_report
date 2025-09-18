# Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGES.md](CHANGES.md)
- [LICENSE.txt](LICENSE.txt)
- [RELEASE.md](RELEASE.md)

</details>



This page provides additional reference information for liboqs-python, including release information, project configuration details, and legal documentation. This serves as a comprehensive reference hub for developers and users seeking information about versioning, project structure, and licensing.

For core API documentation, see [Core API Reference](#3). For development workflows and building instructions, see [Development and Deployment](#6).

## Release and Version Management

The liboqs-python project follows semantic versioning and maintains alignment with the underlying liboqs C library. Version information is tracked across multiple files and accessible through programmatic interfaces.

### Version Structure

```mermaid
graph TD
    LIBOQS["liboqs C Library<br/>Version x.y.z"]
    PYTHON["liboqs-python<br/>Version x.y.z"]
    
    subgraph "Version Files"
        RELEASE["RELEASE.md<br/>Current Release Notes"]
        CHANGES["CHANGES.md<br/>Complete Changelog"]
        PYPROJECT["pyproject.toml<br/>Package Configuration"]
    end
    
    subgraph "Version APIs"
        OQS_VER["oqs_version()<br/>Returns liboqs version"]
        PYTHON_VER["oqs_python_version()<br/>Returns wrapper version"] 
        VERSION_UTIL["version(version_str)<br/>Parse version strings"]
    end
    
    subgraph "Version Checking"
        COMPAT_CHECK["Version Compatibility<br/>Major.Minor alignment"]
        WARNING["Version Mismatch Warning<br/>Patch differences ignored"]
    end
    
    LIBOQS --> PYTHON
    PYTHON --> RELEASE
    PYTHON --> CHANGES
    PYTHON --> PYPROJECT
    
    PYTHON --> OQS_VER
    PYTHON --> PYTHON_VER
    PYTHON --> VERSION_UTIL
    
    OQS_VER --> COMPAT_CHECK
    PYTHON_VER --> COMPAT_CHECK
    COMPAT_CHECK --> WARNING
```

Sources: [RELEASE.md:1-45](), [CHANGES.md:4-8](), [CHANGES.md:54-57]()

### Release Information

The current release is documented in [RELEASE.md:1-45](), which contains:

| Component | Details |
|-----------|---------|
| **Version** | 0.14.0 (July 2025) |
| **Major Features** | Stateful signature support, ML-KEM seed generation |
| **liboqs Alignment** | Updated to liboqs 0.14.0 |
| **Release Page** | GitHub releases with downloadable assets |

Key version functions available in the API:
- `oqs_version()` - Returns the underlying liboqs library version
- `oqs_python_version()` - Returns the Python wrapper version  
- `version(version_str: str) -> tuple[str, str, str]` - Utility for parsing version strings into (major, minor, patch) tuples

The version compatibility system issues warnings only when major and minor version numbers differ between liboqs and liboqs-python, ignoring patch-level differences.

Sources: [RELEASE.md:35-37](), [CHANGES.md:4-8](), [CHANGES.md:54-57]()

### Changelog Structure

The complete project history is maintained in [CHANGES.md:1-92](), organized chronologically:

```mermaid
graph TD
    subgraph "Current Development"
        PRERELEASE["Pre-release<br/>Type checking, linting<br/>Version utility functions"]
    end
    
    subgraph "Recent Releases"
        V012["Version 0.12.0<br/>ML-DSA context strings<br/>Error handling improvements"]
        V010["Version 0.10.0<br/>Automatic liboqs installation<br/>CHANGES.md format"]
        V09["Version 0.9.0<br/>Python 3.8 requirement<br/>Naming convention fixes"]
    end
    
    subgraph "Major Milestones"
        V08["Version 0.8.0<br/>Docker support<br/>pyproject.toml migration"]
        V072["Version 0.7.2<br/>Version retrieval functions"]
        V071["Version 0.7.1<br/>Release numbering alignment"]
    end
    
    subgraph "Early History"
        LEGACY["Versions 0.4.0 - 0.1.0<br/>Initial development<br/>Basic functionality"]
    end
    
    PRERELEASE --> V012
    V012 --> V010
    V010 --> V09
    V09 --> V08
    V08 --> V072
    V072 --> V071
    V071 --> LEGACY
```

Sources: [CHANGES.md:1-92]()

## Project Configuration

The project uses modern Python packaging standards and development tools for code quality and distribution.

### Configuration Components

```mermaid
graph LR
    subgraph "Package Configuration"
        PYPROJECT["pyproject.toml<br/>Package metadata<br/>Dependencies<br/>Build configuration"]
        SETUP["setup.py<br/>(Legacy support)"]
    end
    
    subgraph "Development Tools"
        LINTING["Code Quality<br/>ruff (linting)<br/>isort (imports)<br/>mypy/pyright (typing)"]
        FORMAT["Formatting<br/>Automatic code formatting<br/>Style enforcement"]
    end
    
    subgraph "CI/CD Configuration"
        ACTIONS["GitHub Actions<br/>python_simplified.yml<br/>python_detailed.yml"]
        DOCKER_CONFIG["Docker Configuration<br/>Containerized builds<br/>Multi-platform testing"]
    end
    
    subgraph "Python Requirements"
        PY_VERSION["Python >= 3.8<br/>Enforced in pyproject.toml"]
        DEPS["Dependencies<br/>ctypes (built-in)<br/>Optional: typing extensions"]
    end
    
    PYPROJECT --> LINTING
    PYPROJECT --> FORMAT
    PYPROJECT --> PY_VERSION
    PYPROJECT --> DEPS
    
    LINTING --> ACTIONS
    FORMAT --> ACTIONS
    ACTIONS --> DOCKER_CONFIG
```

Sources: [CHANGES.md:3](), [CHANGES.md:38](), [CHANGES.md:48]()

### Development Standards

Recent improvements include comprehensive code quality enforcement:

| Tool | Purpose | Implementation |
|------|---------|----------------|
| **ruff** | Fast Python linting | Replaces flake8, pylint |
| **isort** | Import sorting | Automatic organization |
| **mypy/pyright** | Type checking | Static analysis for type safety |
| **Automatic formatting** | Code style | Consistent formatting enforcement |

The project migrated from legacy `setup.py` to modern `pyproject.toml` configuration in version 0.8.0, providing better dependency management and build configuration.

Sources: [CHANGES.md:3](), [CHANGES.md:23](), [CHANGES.md:48]()

## License and Legal Information

The project uses the MIT License, providing broad permissions for use, modification, and distribution.

### License Details

```mermaid
graph TD
    subgraph "License Information"
        MIT["MIT License<br/>Copyright 2018-2025<br/>Open Quantum Safe"]
        
        PERMISSIONS["Permissions<br/>• Use<br/>• Modify<br/>• Distribute<br/>• Sublicense<br/>• Sell"]
        
        CONDITIONS["Conditions<br/>• Include copyright notice<br/>• Include license text"]
        
        LIMITATIONS["Limitations<br/>• No warranty<br/>• No liability<br/>• As-is basis"]
    end
    
    subgraph "Project Context"
        OQS_PROJECT["Open Quantum Safe Project<br/>https://openquantumsafe.org/"]
        GITHUB_ORG["GitHub Organization<br/>https://github.com/open-quantum-safe/"]
        LIBOQS_CORE["liboqs C Library<br/>Underlying implementation"]
    end
    
    MIT --> PERMISSIONS
    MIT --> CONDITIONS  
    MIT --> LIMITATIONS
    
    MIT --> OQS_PROJECT
    OQS_PROJECT --> GITHUB_ORG
    GITHUB_ORG --> LIBOQS_CORE
```

Sources: [LICENSE.txt:1-22](), [RELEASE.md:15-18]()

### Copyright and Attribution

The copyright is held by "Open Quantum Safe" for the years 2018-2025, reflecting the project's ongoing development within the Open Quantum Safe ecosystem. The license text must be included in all copies or substantial portions of the software.

**Key Points:**
- **License Type**: MIT License (permissive open source)
- **Copyright Holder**: Open Quantum Safe
- **Copyright Period**: 2018-2025
- **File Location**: [LICENSE.txt:1-22]()

The project is part of the broader Open Quantum Safe initiative, which develops quantum-resistant cryptography tools and standards. The liboqs-python wrapper specifically provides Python access to the liboqs C library's post-quantum cryptographic algorithms.

Sources: [LICENSE.txt:3-4](), [RELEASE.md:15-29]()

## Documentation Structure

The project maintains comprehensive documentation across multiple formats and locations.

### Documentation Components

```mermaid
graph TD
    subgraph "User Documentation"
        README["README.md<br/>Primary documentation<br/>Installation & usage"]
        EXAMPLES["examples/<br/>Practical demonstrations<br/>Code samples"]
    end
    
    subgraph "Reference Documentation"
        RELEASE_DOC["RELEASE.md<br/>Current release info<br/>What's new"]
        CHANGELOG["CHANGES.md<br/>Complete history<br/>Version details"]
        LICENSE_DOC["LICENSE.txt<br/>Legal information<br/>Usage rights"]
    end
    
    subgraph "Developer Documentation" 
        API_DOCS["Inline Documentation<br/>Docstrings in code<br/>Type annotations"]
        TESTS["tests/<br/>Usage examples<br/>API validation"]
    end
    
    subgraph "External Links"
        GITHUB_WIKI["GitHub Wiki<br/>(This documentation)"]
        OQS_WEBSITE["OQS Website<br/>Project context"]
        LIBOQS_DOCS["liboqs Documentation<br/>Algorithm details"]
    end
    
    README --> EXAMPLES
    README --> RELEASE_DOC
    RELEASE_DOC --> CHANGELOG
    CHANGELOG --> LICENSE_DOC
    
    API_DOCS --> TESTS
    TESTS --> EXAMPLES
    
    README --> GITHUB_WIKI
    RELEASE_DOC --> OQS_WEBSITE
    OQS_WEBSITE --> LIBOQS_DOCS
```

Sources: [RELEASE.md:27-29](), [RELEASE.md:44](), [CHANGES.md:29]()

The documentation follows a layered approach, from quick-start information in README.md to detailed API references and comprehensive historical information in the changelog. External links provide context within the broader Open Quantum Safe ecosystem and connections to the underlying liboqs C library documentation.

Sources: [RELEASE.md:21-29](), [CHANGES.md:28-30]()