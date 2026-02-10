# CMake Configuration

> **Relevant source files**
> * [src/core/include/lattice/hal/default/ildcrtparams.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/core/include/lattice/hal/default/ildcrtparams.h)
> * [src/core/include/lattice/hal/default/ilparams.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/core/include/lattice/hal/default/ilparams.h)
> * [src/pke/include/schemebase/base-cryptoparameters.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/schemebase/base-cryptoparameters.h)

## Purpose and Scope

This page documents the CMake build system configuration for OpenFHE and how to integrate OpenFHE into user applications. It covers the project structure, library components, linking requirements, and build options. For information about building and running example programs, see [Example Programs](/pfsongzw/openfhe-development/16.2-example-programs).

## Overview

OpenFHE uses CMake as its build system to manage compilation of the core library and integration with user applications. The library is organized into modular components that can be linked independently or together depending on application requirements.

### Library Component Structure

```mermaid
flowchart TD

subgraph OpenFHE_Installation ["OpenFHE Installation"]
end

subgraph User_Application ["User Application"]
end

subgraph OpenFHE_Library_Components ["OpenFHE Library Components"]
end

Core["OPENFHEcoreBasic lattice operationsILDCRTParams, ILParamsImplMath HAL"]
PKE["OPENFHEpkePKE SchemesCryptoContextImplCKKS, BFV, BGV"]
BinFHE["OPENFHEbinfheBoolean FHEBinFHEContextFHEW schemes"]
UserApp["User CMakeLists.txt"]
UserCode["Application Code"]
ConfigFile["OpenFHEConfig.cmakePackage configuration"]
Headers["Public Headers/include/openfhe/"]
Libraries["Shared/Static Libraries/lib/"]
ILDCRTParams["ILDCRTParamsRNS parameter structure"]
ILParams["ILParamsImplSingle-CRT parameters"]
CryptoParams["CryptoParametersBaseScheme parameters"]

    UserApp --> ConfigFile
    ConfigFile --> Core
    ConfigFile --> PKE
    ConfigFile --> BinFHE
    PKE --> Core
    BinFHE --> Core
    UserCode --> Headers
    UserCode --> Libraries
    Core --> ILDCRTParams
    Core --> ILParams
    PKE --> CryptoParams
```

**Sources**: [src/core/include/lattice/hal/default/ildcrtparams.h L69-L368](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/core/include/lattice/hal/default/ildcrtparams.h#L69-L368)

 [src/core/include/lattice/hal/default/ilparams.h L59-L165](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/core/include/lattice/hal/default/ilparams.h#L59-L165)

 [src/pke/include/schemebase/base-cryptoparameters.h L52-L231](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/schemebase/base-cryptoparameters.h#L52-L231)

## Using OpenFHE in User Projects

### Basic CMakeLists.txt Template

User applications link against OpenFHE using CMake's `find_package()` mechanism:

```
cmake_minimum_required(VERSION 3.15)
project(MyOpenFHEApp)

# Set C++ standard
set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

# Find OpenFHE package
find_package(OpenFHE REQUIRED)

# Include OpenFHE headers
include_directories(${OpenFHE_INCLUDE_DIRS})

# Link directories (if needed)
link_directories(${OpenFHE_LIBDIR})

# Create executable
add_executable(myapp main.cpp)

# Link against OpenFHE libraries
target_link_libraries(myapp PUBLIC OpenFHE::OPENFHEpke OpenFHE::OPENFHEcore)
```

### CMake Package Components

```mermaid
flowchart TD

subgraph User_Code_Linking ["User Code Linking"]
end

subgraph find_package_Components ["find_package Components"]
end

FindPkg["find_package(OpenFHE)"]
Config["OpenFHEConfig.cmake"]
Targets["OpenFHETargets.cmake"]
Variables["CMake VariablesOpenFHE_INCLUDE_DIRSOpenFHE_LIBDIROpenFHE_VERSION"]
CoreTarget["OpenFHE::OPENFHEcoreCore library target"]
PKETarget["OpenFHE::OPENFHEpkePKE library target"]
BinFHETarget["OpenFHE::OPENFHEbinfheBinFHE library target"]
UserTarget["user_executable"]

    FindPkg --> Config
    FindPkg --> Targets
    Config --> Variables
    Targets --> CoreTarget
    Targets --> PKETarget
    Targets --> BinFHETarget
    UserTarget --> PKETarget
    PKETarget --> CoreTarget
```

**Sources**: Referenced from standard CMake package configuration patterns for OpenFHE

## Library Components and Linking

### Component Dependencies

The following table shows library components and their dependencies:

| Component | Library Name | Dependencies | Purpose |
| --- | --- | --- | --- |
| **Core** | `OPENFHEcore` | None | Base lattice operations, `ILDCRTParams`, `ILParamsImpl`, math HAL |
| **PKE** | `OPENFHEpke` | `OPENFHEcore` | `CryptoContextImpl`, CKKS/BFV/BGV schemes, `CryptoParametersBase` |
| **BinFHE** | `OPENFHEbinfhe` | `OPENFHEcore` | `BinFHEContext`, Boolean gate evaluation |

### Linking Examples

**For PKE schemes (CKKS, BFV, BGV):**

```
target_link_libraries(myapp PUBLIC 
    OpenFHE::OPENFHEpke 
    OpenFHE::OPENFHEcore
)
```

**For Boolean FHE:**

```
target_link_libraries(myapp PUBLIC 
    OpenFHE::OPENFHEbinfhe 
    OpenFHE::OPENFHEcore
)
```

**For combined PKE and BinFHE (e.g., scheme switching):**

```
target_link_libraries(myapp PUBLIC 
    OpenFHE::OPENFHEpke 
    OpenFHE::OPENFHEbinfhe 
    OpenFHE::OPENFHEcore
)
```

**Sources**: Inferred from library architecture and component relationships

## Build Options and Configuration Variables

### OpenFHE Build Options

When building OpenFHE from source, the following CMake options control library features:

| Option | Default | Description |
| --- | --- | --- |
| `BUILD_SHARED` | `ON` | Build shared libraries instead of static |
| `BUILD_STATIC` | `OFF` | Build static libraries |
| `WITH_BE2` | `ON` | Enable backend 2 (native integer backend) |
| `WITH_BE4` | `ON` | Enable backend 4 (NTL backend) |
| `WITH_NTL` | `OFF` | Use NTL library for big integers |
| `WITH_TCM` | `ON` | Enable TCM allocator optimization |
| `WITH_OPENMP` | `ON` | Enable OpenMP parallelization |
| `WITH_INTEL_HEXL` | `OFF` | Use Intel HEXL for NTT operations |
| `BUILD_UNITTESTS` | `OFF` | Build unit test suite |
| `BUILD_EXAMPLES` | `ON` | Build example programs |
| `BUILD_BENCHMARKS` | `OFF` | Build benchmark programs |

### Configuration in User Projects

Users can control OpenFHE behavior at compile time:

```
# Use specific backends
add_definitions(-DMATHBACKEND=4)  # Use Backend 4

# Enable/disable features
target_compile_definitions(myapp PRIVATE 
    WITH_TCM=1
    WITH_OPENMP=1
)
```

**Sources**: Standard CMake build option patterns for C++ cryptographic libraries

## Parameter Structure Configuration

### ILDCRTParams and CMake

The `ILDCRTParams` class represents the RNS (Residue Number System) parameter structure used throughout OpenFHE. Its configuration affects build-time template instantiation:

```mermaid
flowchart TD

subgraph SchemeSpecific_Parameters ["Scheme-Specific Parameters"]
end

subgraph Crypto_Parameter_Hierarchy ["Crypto Parameter Hierarchy"]
end

subgraph Parameter_Type_Selection ["Parameter Type Selection"]
end

subgraph CMake_Configuration ["CMake Configuration"]
end

CMakeOpts["CMake OptionsMATHBACKENDWITH_NTL"]
InstantiateTemplates["Template Instantiation"]
CoreTypes["Core Integer TypesBasicIntegerNativeIntegerBigInteger"]
ILParams["ILParamsImplSingle-CRT parameters"]
ILDCRTParams["ILDCRTParamsMulti-tower RNS parameters"]
ElemParams["m_params: vectorILNativeParams"]
Moduli["Component Moduliq0, q1, ..., qn"]
CryptoParamsBase["CryptoParametersBasem_params: ILDCRTParamsm_encodingParams: EncodingParams"]
CKKSParams["CKKS CryptoParameters"]
BFVParams["BFV CryptoParameters"]
BGVParams["BGV CryptoParameters"]

    CMakeOpts --> InstantiateTemplates
    InstantiateTemplates --> CoreTypes
    CoreTypes --> ILParams
    CoreTypes --> ILDCRTParams
    ILDCRTParams --> ElemParams
    ElemParams --> Moduli
    ILDCRTParams --> CryptoParamsBase
    CryptoParamsBase --> CKKSParams
    CryptoParamsBase --> BFVParams
    CryptoParamsBase --> BGVParams
```

**Sources**: [src/core/include/lattice/hal/default/ildcrtparams.h L69-L195](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/core/include/lattice/hal/default/ildcrtparams.h#L69-L195)

 [src/pke/include/schemebase/base-cryptoparameters.h L52-L115](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/schemebase/base-cryptoparameters.h#L52-L115)

### Template Instantiation

The library instantiates templates for different integer types based on build configuration:

| Configuration | Integer Type | Use Case |
| --- | --- | --- |
| **Native Backend** | `NativeInteger` | Fast operations, limited modulus size |
| **NTL Backend** | `NTL::ZZ` | Large modulus support, slower operations |
| **Mixed Mode** | Both | Automatic selection based on parameters |

**Sources**: [src/core/include/lattice/hal/default/ildcrtparams.h L72-L74](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/core/include/lattice/hal/default/ildcrtparams.h#L72-L74)

## CMake Configuration Flow

### Build Process Stages

```mermaid
flowchart TD

subgraph User_Project_Stage ["User Project Stage"]
end

subgraph Install_Stage ["Install Stage"]
end

subgraph Build_Stage ["Build Stage"]
end

subgraph Configuration_Stage ["Configuration Stage"]
end

CMakeCache["CMakeCache.txtStores build options"]
Configure["cmake ..Configuration"]
DetectCompiler["Detect CompilerC++17 required"]
FindDeps["Find DependenciesOpenMP, NTL, HEXL"]
SetupTargets["Setup Library TargetsOPENFHEcoreOPENFHEpkeOPENFHEbinfhe"]
CompileCore["Compile CoreILDCRTParamsILParamsImplMath HAL"]
CompilePKE["Compile PKECryptoParametersBaseSchemes"]
CompileBinFHE["Compile BinFHE"]
InstallLibs["Install Libraries/lib/"]
InstallHeaders["Install Headers/include/openfhe/"]
GenerateConfig["Generate ConfigOpenFHEConfig.cmake"]
UserCMake["User CMakeLists.txt"]
FindPackage["find_package(OpenFHE)"]
LinkLibs["Link Libraries"]

    Configure --> DetectCompiler
    DetectCompiler --> FindDeps
    FindDeps --> SetupTargets
    SetupTargets --> CompileCore
    CompileCore --> CompilePKE
    CompileCore --> CompileBinFHE
    CompilePKE --> InstallLibs
    CompileBinFHE --> InstallLibs
    InstallLibs --> InstallHeaders
    InstallHeaders --> GenerateConfig
    GenerateConfig --> UserCMake
    UserCMake --> FindPackage
    FindPackage --> LinkLibs
    CMakeCache --> Configure
```

**Sources**: Standard CMake build workflow for C++ libraries

## Installation Paths

### Standard Installation Layout

After building and installing OpenFHE, the installation directory contains:

```
<install_prefix>/
├── include/
│   └── openfhe/
│       ├── core/
│       │   └── lattice/
│       │       └── hal/
│       │           └── default/
│       │               ├── ildcrtparams.h
│       │               └── ilparams.h
│       ├── pke/
│       │   └── schemebase/
│       │       └── base-cryptoparameters.h
│       └── binfhe/
├── lib/
│   ├── libOPENFHEcore.so
│   ├── libOPENFHEpke.so
│   ├── libOPENFHEbinfhe.so
│   └── cmake/
│       └── OpenFHE/
│           ├── OpenFHEConfig.cmake
│           └── OpenFHETargets.cmake
└── bin/
    └── examples/
```

### CMake Find Path Configuration

```
# Option 1: Set CMAKE_PREFIX_PATH
cmake -DCMAKE_PREFIX_PATH=/path/to/openfhe/install ..

# Option 2: Set OpenFHE_DIR
cmake -DOpenFHE_DIR=/path/to/openfhe/install/lib/cmake/OpenFHE ..

# Option 3: In CMakeLists.txt before find_package()
set(CMAKE_PREFIX_PATH "/path/to/openfhe/install")
find_package(OpenFHE REQUIRED)
```

**Sources**: Standard CMake package installation and find path conventions

## Advanced Configuration

### Compiler Flags and Optimization

```
# User CMakeLists.txt - optimization flags
if(CMAKE_BUILD_TYPE STREQUAL "Release")
    target_compile_options(myapp PRIVATE -O3 -march=native)
endif()

# Debug builds
if(CMAKE_BUILD_TYPE STREQUAL "Debug")
    target_compile_options(myapp PRIVATE -g -O0)
endif()
```

### Parallel Build Configuration

```
# Enable OpenMP in user application
find_package(OpenMP)
if(OpenMP_CXX_FOUND)
    target_link_libraries(myapp PUBLIC OpenMP::OpenMP_CXX)
endif()
```

### Custom Parameter Configuration

When working with `ILDCRTParams` and `ILParamsImpl`, ensure proper template instantiation:

```
# No explicit configuration needed - OpenFHE handles internally
# Parameters are configured at runtime via CryptoContext
```

The `ILDCRTParams` class [src/core/include/lattice/hal/default/ildcrtparams.h L69-L368](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/core/include/lattice/hal/default/ildcrtparams.h#L69-L368)

 manages RNS tower structures with component parameters stored in `m_params`. The `ILParamsImpl` class [src/core/include/lattice/hal/default/ilparams.h L59-L165](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/core/include/lattice/hal/default/ilparams.h#L59-L165)

 represents single-CRT parameters. Both are configured through `CryptoParametersBase` [src/pke/include/schemebase/base-cryptoparameters.h L52-L231](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/schemebase/base-cryptoparameters.h#L52-L231)

 which is set up via runtime parameter generation, not CMake configuration.

**Sources**: [src/core/include/lattice/hal/default/ildcrtparams.h L69-L368](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/core/include/lattice/hal/default/ildcrtparams.h#L69-L368)

 [src/core/include/lattice/hal/default/ilparams.h L59-L165](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/core/include/lattice/hal/default/ilparams.h#L59-L165)

 [src/pke/include/schemebase/base-cryptoparameters.h L52-L231](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/schemebase/base-cryptoparameters.h#L52-L231)

## Cross-Platform Considerations

### Platform-Specific Configuration

| Platform | Considerations | CMake Options |
| --- | --- | --- |
| **Linux** | Standard build, best performance | Default settings |
| **macOS** | May need Homebrew dependencies | Set OpenMP paths |
| **Windows** | Use MSVC or MinGW | Set `BUILD_SHARED=OFF` for static linking |

### Example Platform-Specific CMakeLists.txt

```
# Detect platform
if(WIN32)
    # Windows-specific settings
    set(CMAKE_WINDOWS_EXPORT_ALL_SYMBOLS ON)
elseif(APPLE)
    # macOS-specific settings
    set(OpenMP_ROOT "/usr/local/opt/libomp")
endif()

# Find OpenFHE
find_package(OpenFHE REQUIRED)

# Platform-independent linking
target_link_libraries(myapp PUBLIC OpenFHE::OPENFHEpke)
```

**Sources**: Standard cross-platform CMake practices

## Troubleshooting Common Issues

### OpenFHE Not Found

**Problem**: `find_package(OpenFHE)` fails

```
CMake Error: Could not find a package configuration file provided by "OpenFHE"
```

**Solution**:

```
# Set CMAKE_PREFIX_PATH or OpenFHE_DIR
cmake -DCMAKE_PREFIX_PATH=/path/to/openfhe/install ..
# or
cmake -DOpenFHE_DIR=/path/to/openfhe/install/lib/cmake/OpenFHE ..
```

### Linking Errors

**Problem**: Undefined reference errors during linking

**Solution**: Ensure correct dependency order:

```
# Correct order - dependencies listed after dependents
target_link_libraries(myapp PUBLIC 
    OpenFHE::OPENFHEpke      # Depends on OPENFHEcore
    OpenFHE::OPENFHEcore     # No dependencies
)
```

### Template Instantiation Errors

**Problem**: Compilation errors related to `ILDCRTParams<IntType>` or `ILParamsImpl<IntType>`

**Solution**: These templates are pre-instantiated in the library. Ensure you're using the library's type aliases:

* Use types from OpenFHE's type system rather than defining custom integer types
* The library handles `NativeInteger` and `BigInteger` instantiations

**Sources**: [src/core/include/lattice/hal/default/ildcrtparams.h L69-L74](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/core/include/lattice/hal/default/ildcrtparams.h#L69-L74)

 [src/core/include/lattice/hal/default/ilparams.h L59-L65](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/core/include/lattice/hal/default/ilparams.h#L59-L65)

## Complete Integration Example

### Full CMakeLists.txt for CKKS Application

```
cmake_minimum_required(VERSION 3.15)
project(CKKSExample CXX)

# C++17 required
set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

# Find OpenFHE
find_package(OpenFHE REQUIRED)

# Include directories
include_directories(${OpenFHE_INCLUDE_DIRS})
link_directories(${OpenFHE_LIBDIR})

# Create executable
add_executable(ckks_app 
    main.cpp
    utils.cpp
)

# Link OpenFHE libraries
target_link_libraries(ckks_app PUBLIC 
    OpenFHE::OPENFHEpke 
    OpenFHE::OPENFHEcore
)

# Optional: OpenMP support
find_package(OpenMP)
if(OpenMP_CXX_FOUND)
    target_link_libraries(ckks_app PUBLIC OpenMP::OpenMP_CXX)
endif()

# Installation (optional)
install(TARGETS ckks_app DESTINATION bin)
```

This configuration enables compilation of a CKKS-based application using `CryptoContextImpl`, which internally manages `CryptoParametersBase` [src/pke/include/schemebase/base-cryptoparameters.h L52-L231](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/schemebase/base-cryptoparameters.h#L52-L231)

 containing `ILDCRTParams` [src/core/include/lattice/hal/default/ildcrtparams.h L69-L368](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/core/include/lattice/hal/default/ildcrtparams.h#L69-L368)

 for the RNS representation.

**Sources**: [src/pke/include/schemebase/base-cryptoparameters.h L52-L231](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/schemebase/base-cryptoparameters.h#L52-L231)

 [src/core/include/lattice/hal/default/ildcrtparams.h L69-L368](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/core/include/lattice/hal/default/ildcrtparams.h#L69-L368)