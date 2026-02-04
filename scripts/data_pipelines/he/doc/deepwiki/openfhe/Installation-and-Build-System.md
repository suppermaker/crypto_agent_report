# Installation and Build System

> **Relevant source files**
> * [CMakeLists.txt](https://github.com/openfheorg/openfhe-development/blob/6bcca756/CMakeLists.txt)
> * [README.md](https://github.com/openfheorg/openfhe-development/blob/6bcca756/README.md)
> * [docs/sphinx_rsts/misc/contributors.rst](https://github.com/openfheorg/openfhe-development/blob/6bcca756/docs/sphinx_rsts/misc/contributors.rst)
> * [docs/sphinx_rsts/misc/publications.rst](https://github.com/openfheorg/openfhe-development/blob/6bcca756/docs/sphinx_rsts/misc/publications.rst)
> * [docs/static_docs/Best_Performance.md](https://github.com/openfheorg/openfhe-development/blob/6bcca756/docs/static_docs/Best_Performance.md)
> * [docs/static_docs/Release_Notes.md](https://github.com/openfheorg/openfhe-development/blob/6bcca756/docs/static_docs/Release_Notes.md)

This page documents the installation and build process for the OpenFHE library. It covers prerequisites, build options, platform-specific instructions, and performance optimization guidelines. For information about the library's structure and components, see [Library Structure](/openfheorg/openfhe-development/1.2-library-structure).

## Overview of the Build System

OpenFHE uses CMake as its build system, allowing for cross-platform compatibility and flexible configuration. The build system manages the compilation of the library's core modules, dependencies, and optional components such as examples, unit tests, and benchmarks.

```mermaid
flowchart TD

subgraph Core_Modules ["Core Modules"]
end

subgraph Build_Artifacts ["Build Artifacts"]
end

subgraph Build_Process ["Build Process"]
end

cmake["CMake Configuration"]
configure["Configure Build Options"]
install["Install Library"]
libs["Library Files- Static (.a/.lib)- Shared (.so/.dylib/.dll)"]
tests["Unit Tests (if enabled)"]
examples["Examples (if enabled)"]
benchmarks["Benchmarks (if enabled)"]
core["OPENFHEcore"]
pke["OPENFHEpke"]
binfhe["OPENFHEbinfhe"]

    cmake --> configure
    configure --> make
    make --> install
    make --> libs
    make --> tests
    make --> examples
    make --> benchmarks
    libs --> core
    libs --> pke
    libs --> binfhe
```

Sources: [CMakeLists.txt L1-L52](https://github.com/openfheorg/openfhe-development/blob/6bcca756/CMakeLists.txt#L1-L52)

 [CMakeLists.txt L664-L705](https://github.com/openfheorg/openfhe-development/blob/6bcca756/CMakeLists.txt#L664-L705)

## Prerequisites

### Supported Platforms and Compilers

OpenFHE can be built on Linux, macOS, and Windows platforms with the following compiler requirements:

| Platform | Supported Compilers | Minimum Version |
| --- | --- | --- |
| Linux | GCC | 9.0 |
|  | Clang | 10.0 |
| macOS | Apple Clang | 10.0 |
|  | GCC via Homebrew/MacPorts | 9.0 |
| Windows | MinGW GCC | 9.0 |
|  | MSVC | VS 2019 |

Sources: [CMakeLists.txt L114-L126](https://github.com/openfheorg/openfhe-development/blob/6bcca756/CMakeLists.txt#L114-L126)

 [README.md L18-L19](https://github.com/openfheorg/openfhe-development/blob/6bcca756/README.md#L18-L19)

### Required Tools

* **CMake**: Version 3.5.1 or higher
* **Make** (Unix) or **Ninja** (cross-platform)
* **Git**: For cloning the repository and updating submodules

For certain features, additional dependencies may be required:

* **OpenMP**: For parallel execution (installed by default on Linux, requires installation on macOS)
* **autoconf/automake/libtool**: Required when using tcmalloc or NTL

Sources: [CMakeLists.txt

11](https://github.com/openfheorg/openfhe-development/blob/6bcca756/CMakeLists.txt#L11-L11)

 [CMakeLists.txt L370-L384](https://github.com/openfheorg/openfhe-development/blob/6bcca756/CMakeLists.txt#L370-L384)

## Building OpenFHE

### Build System Architecture

The following diagram illustrates the architecture of the OpenFHE build system, showing how different components interact:

```mermaid
flowchart TD

subgraph CMake_Targets ["CMake Targets"]
end

subgraph Module_Sources ["Module Sources"]
end

subgraph Build_Configuration ["Build Configuration"]
end

CMakeLists["CMakeLists.txt"]
CoreConfig["Core Configuration"]
BuildOptions["Build Options"]
PlatformConfig["Platform-Specific Configuration"]
ThirdPartyConfig["Third-Party Dependencies"]
CoreSrc["src/core/"]
CoreLib["OpenFHEcore"]
PKESrc["src/pke/"]
PKELib["OpenFHEpke"]
BinFHESrc["src/binfhe/"]
BinFHELib["OpenFHEbinfhe"]
FinalLibs["Library Files"]
CompileFlags["Compiler Flags"]
EnabledModules["Enabled Components"]
ModuleSources["Module Sources"]
OptComponents["Optional Components"]
UnitTests["Unit Tests"]
Examples["Examples"]
Benchmarks["Benchmarks"]

    CMakeLists --> CoreConfig
    CMakeLists --> BuildOptions
    CMakeLists --> PlatformConfig
    CMakeLists --> ThirdPartyConfig
    CoreSrc --> CoreLib
    PKESrc --> PKELib
    BinFHESrc --> BinFHELib
    CoreLib --> PKELib
    CoreLib --> BinFHELib
    PKELib --> BinFHELib
    CoreLib --> FinalLibs
    PKELib --> FinalLibs
    BinFHELib --> FinalLibs
    BuildOptions --> CompileFlags
    BuildOptions --> EnabledModules
    CompileFlags --> ModuleSources
    EnabledModules --> OptComponents
    OptComponents --> UnitTests
    OptComponents --> Examples
    OptComponents --> Benchmarks
```

Sources: [CMakeLists.txt L26-L109](https://github.com/openfheorg/openfhe-development/blob/6bcca756/CMakeLists.txt#L26-L109)

 [CMakeLists.txt L664-L669](https://github.com/openfheorg/openfhe-development/blob/6bcca756/CMakeLists.txt#L664-L669)

### Basic Build Steps

Here are the general steps to build OpenFHE:

1. **Clone the repository and change to its directory**:

```
git clone https://github.com/openfheorg/openfhe-development.git
cd openfhe-development
```
2. **Create a build directory and navigate to it**:

```
mkdir build
cd build
```
3. **Configure with CMake**:

```
cmake ..
```
4. **Build the library**:

```
make
```
5. **Install the library (optional)**:

```
make install
```

Sources: [README.md L36-L47](https://github.com/openfheorg/openfhe-development/blob/6bcca756/README.md#L36-L47)

## CMake Build Options

OpenFHE provides numerous build options that can be configured using CMake. These options can be specified using the `-D` flag when running the `cmake` command.

### Core Library Options

| Option | Description | Default | Example Usage |
| --- | --- | --- | --- |
| `BUILD_SHARED` | Build shared libraries | ON | `-DBUILD_SHARED=ON` |
| `BUILD_STATIC` | Build static libraries | OFF | `-DBUILD_STATIC=ON` |
| `CMAKE_BUILD_TYPE` | Build type (Debug/Release/RelWithDebInfo/MinSizeRel) | Release | `-DCMAKE_BUILD_TYPE=Debug` |
| `NATIVE_SIZE` | Native integer size (32/64/128) | 64 | `-DNATIVE_SIZE=64` |
| `GIT_SUBMOD_AUTO` | Auto-update git submodules | ON | `-DGIT_SUBMOD_AUTO=OFF` |
| `WITH_NOISE_DEBUG` | Enable noise debugging (for lattice estimator) | OFF | `-DWITH_NOISE_DEBUG=ON` |

Sources: [CMakeLists.txt L38-L80](https://github.com/openfheorg/openfhe-development/blob/6bcca756/CMakeLists.txt#L38-L80)

 [CMakeLists.txt L83-L89](https://github.com/openfheorg/openfhe-development/blob/6bcca756/CMakeLists.txt#L83-L89)

### Math Backend Options

| Option | Description | Default | Example Usage |
| --- | --- | --- | --- |
| `MATHBACKEND` | Math backend to use (2/4/6) | 4 | `-DMATHBACKEND=4` |
| `WITH_BE2` | Include math backend 2 | OFF | `-DWITH_BE2=ON` |
| `WITH_BE4` | Include math backend 4 | OFF | `-DWITH_BE4=ON` |
| `WITH_NTL` | Include math backend 6 (with NTL) | OFF | `-DWITH_NTL=ON` |

Sources: [CMakeLists.txt L73-L75](https://github.com/openfheorg/openfhe-development/blob/6bcca756/CMakeLists.txt#L73-L75)

 [CMakeLists.txt L314-L349](https://github.com/openfheorg/openfhe-development/blob/6bcca756/CMakeLists.txt#L314-L349)

### Optional Components

| Option | Description | Default | Example Usage |
| --- | --- | --- | --- |
| `BUILD_UNITTESTS` | Build unit tests | ON | `-DBUILD_UNITTESTS=OFF` |
| `BUILD_EXAMPLES` | Build examples | ON | `-DBUILD_EXAMPLES=OFF` |
| `BUILD_BENCHMARKS` | Build benchmarks | ON | `-DBUILD_BENCHMARKS=OFF` |
| `BUILD_EXTRAS` | Build extras | OFF | `-DBUILD_EXTRAS=ON` |

Sources: [CMakeLists.txt L62-L71](https://github.com/openfheorg/openfhe-development/blob/6bcca756/CMakeLists.txt#L62-L71)

### Optimization Options

| Option | Description | Default | Example Usage |
| --- | --- | --- | --- |
| `WITH_OPENMP` | Use OpenMP for parallelization | ON | `-DWITH_OPENMP=OFF` |
| `WITH_NATIVEOPT` | Use machine-specific optimizations | OFF | `-DWITH_NATIVEOPT=ON` |
| `WITH_TCM` | Use tcmalloc memory allocator | OFF | `-DWITH_TCM=ON` |

Sources: [CMakeLists.txt L76-L77](https://github.com/openfheorg/openfhe-development/blob/6bcca756/CMakeLists.txt#L76-L77)

 [CMakeLists.txt L157-L161](https://github.com/openfheorg/openfhe-development/blob/6bcca756/CMakeLists.txt#L157-L161)

 [CMakeLists.txt L389-L463](https://github.com/openfheorg/openfhe-development/blob/6bcca756/CMakeLists.txt#L389-L463)

## Platform-Specific Considerations

### Linux

Linux is the primary development platform for OpenFHE and generally requires the fewest adjustments. The standard build process works in most cases.

**Dependencies Installation:**

```
# For Ubuntu/Debian
sudo apt-get install build-essential cmake git

# For RedHat/Fedora
sudo dnf install gcc-c++ cmake git
```

### macOS

Building on macOS requires specific handling for OpenMP support:

```mermaid
flowchart TD

subgraph macOS_OpenMP_Configuration ["macOS OpenMP Configuration"]
end

detect["Detect Environment"]
arch["Check Architecture"]
intel["Intel Library Paths/usr/local/opt/libomp"]
m1["Apple Silicon Paths/opt/homebrew/opt/libomp"]
compiler["Compiler Type"]
clangFlags["Set Clang-specific Flags-Xpreprocessor -fopenmp"]
gccFlags["Set GCC-specific Flags"]
setFlags["Set Compiler and Linker Flags"]

    detect --> arch
    arch --> intel
    arch --> m1
    intel --> compiler
    m1 --> compiler
    compiler --> clangFlags
    compiler --> gccFlags
    clangFlags --> setFlags
    gccFlags --> setFlags
```

For macOS, OpenFHE automatically detects the architecture and compiler, then configures OpenMP accordingly. Users can choose between MacPorts and Homebrew for dependency management using the `USE_MACPORTS` option.

Sources: [CMakeLists.txt L393-L442](https://github.com/openfheorg/openfhe-development/blob/6bcca756/CMakeLists.txt#L393-L442)

### Windows

For Windows, the recommended approach is to use MinGW-w64 with MSYS2. Visual Studio is also supported with some limitations.

## Performance Optimization

The default build configuration prioritizes portability over performance. For optimal runtime performance, consider the following adjustments:

### Recommended Settings for Best Performance

| Scheme Type | Recommended CMake Configuration |
| --- | --- |
| General Purpose | `-DWITH_NATIVEOPT=ON` |
| FHEW/TFHE (Binary FHE) | `-DNATIVE_SIZE=32 -DWITH_NATIVEOPT=ON -DWITH_OPENMP=ON` |
| BGV/BFV/CKKS | `-DWITH_NATIVEOPT=ON -DWITH_OPENMP=ON` |

For the best compiler choice:

* For FHEW/TFHE, recent versions of Clang (e.g., clang-12 or newer) typically provide the best performance
* For BGV/BFV/CKKS, both GCC and Clang perform well with recent versions

Sources: [docs/static_docs/Best_Performance.md L1-L67](https://github.com/openfheorg/openfhe-development/blob/6bcca756/docs/static_docs/Best_Performance.md#L1-L67)

### OpenMP Multithreading

OpenFHE uses OpenMP for parallelization at several levels:

1. **Double-CRT operations**: Automatic parallelization over RNS limbs
2. **CKKS bootstrapping and scheme switching**: Higher-level parallelization
3. **Key generation**: Parallelization during setup phase

The number of threads can be controlled via the `OMP_NUM_THREADS` environment variable. For best performance:

* Set `OMP_NUM_THREADS` to the number of physical cores (not including hyperthreads)
* When using application-level parallelism, consider disabling OpenMP in OpenFHE with `-DWITH_OPENMP=OFF`

Sources: [docs/static_docs/Best_Performance.md L34-L48](https://github.com/openfheorg/openfhe-development/blob/6bcca756/docs/static_docs/Best_Performance.md#L34-L48)

## Installation

After successful building, installation can be performed with:

```
make install
```

By default, installation places files in the following locations:

| Component | Default Location (Unix) | CMake Variable |
| --- | --- | --- |
| Library files | `${CMAKE_INSTALL_PREFIX}/lib` | `INSTALL_LIB_DIR` |
| Header files | `${CMAKE_INSTALL_PREFIX}/include/openfhe` | `INSTALL_INCLUDE_DIR` |
| CMake files | `${CMAKE_INSTALL_PREFIX}/lib/OpenFHE` | `INSTALL_CMAKE_DIR` |

The default installation prefix (`CMAKE_INSTALL_PREFIX`) is typically `/usr/local` on Unix systems. This can be changed during the CMake configuration stage:

```
cmake -DCMAKE_INSTALL_PREFIX=/custom/install/path ..
```

Sources: [CMakeLists.txt L209-L227](https://github.com/openfheorg/openfhe-development/blob/6bcca756/CMakeLists.txt#L209-L227)

 [CMakeLists.txt L732-L740](https://github.com/openfheorg/openfhe-development/blob/6bcca756/CMakeLists.txt#L732-L740)

## Uninstallation

OpenFHE provides a custom target for uninstallation:

```
make uninstall
```

This will remove all files that were installed by the `make install` command.

Sources: [CMakeLists.txt L241-L248](https://github.com/openfheorg/openfhe-development/blob/6bcca756/CMakeLists.txt#L241-L248)

## Troubleshooting Common Issues

### Missing OpenMP

If CMake fails with an error about missing OpenMP, ensure that OpenMP is properly installed for your compiler:

* **Linux**: OpenMP is typically included with GCC/Clang
* **macOS**: Install OpenMP via Homebrew: `brew install libomp`
* **Windows with MinGW**: OpenMP should be included with MinGW

If using macOS and still encountering issues, try explicitly specifying the OpenMP paths:

```
cmake -DOpenMP_CXX_FLAGS="-Xpreprocessor -fopenmp" -DOpenMP_CXX_LIB_NAMES="omp" -DOpenMP_omp_LIBRARY=/usr/local/opt/libomp/lib/libomp.dylib ..
```

### Git Submodule Issues

If you encounter errors related to git submodules, you can manually initialize them:

```
git submodule update --init --recursive
```

Or disable automatic submodule updates:

```
cmake -DGIT_SUBMOD_AUTO=OFF ..
```

Sources: [CMakeLists.txt L478-L507](https://github.com/openfheorg/openfhe-development/blob/6bcca756/CMakeLists.txt#L478-L507)