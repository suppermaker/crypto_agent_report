# Build System

> **Relevant source files**
> * [WORKSPACE](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/WORKSPACE)
> * [cmake/protobuf.cmake](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/cmake/protobuf.cmake)
> * [cmake/seal.cmake](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/cmake/seal.cmake)
> * [cmake/tenseal.cmake](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/cmake/tenseal.cmake)
> * [cmake/tests.cmake](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/cmake/tests.cmake)
> * [requirements_dev.lock](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/requirements_dev.lock)
> * [requirements_dev.txt](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/requirements_dev.txt)
> * [setup.py](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/setup.py)
> * [tenseal/deps.bzl](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/deps.bzl)
> * [tenseal/preload.bzl](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/preload.bzl)
> * [tenseal/sealapi/sealapi_evaluator.cpp](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/sealapi/sealapi_evaluator.cpp)
> * [tests/python/sealapi/BUILD](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tests/python/sealapi/BUILD)
> * [tests/python/tenseal/BUILD](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tests/python/tenseal/BUILD)

## Purpose and Scope

This document details the build system of TenSEAL, explaining how the library is compiled, its dependencies, and the various build tools supported. TenSEAL uses a dual build system approach with both CMake and Bazel, allowing flexibility for different development environments. This page focuses on the build infrastructure rather than the code architecture (covered in [Architecture](/OpenMined/TenSEAL/2-architecture)) or core components (covered in [Core Components](/OpenMined/TenSEAL/3-core-components)).

## Build System Overview

TenSEAL employs two parallel build systems:

1. **CMake** - Primary build system used for Python package distribution
2. **Bazel** - Alternative build system providing reproducible builds

The build system manages several critical aspects:

* Dependency fetching and management
* Library compilation
* Python bindings generation
* Test configuration and execution

```mermaid
flowchart TD

subgraph Build_Artifacts ["Build Artifacts"]
end

subgraph Dependencies ["Dependencies"]
end

subgraph Build_Systems ["Build Systems"]
end

CMake["CMake Build System"]
Bazel["Bazel Build System"]
SEAL["Microsoft SEAL v4.1.1"]
Protobuf["Protobuf v3.15.8"]
XTensor["XTensor v0.24.3"]
XTL["XTL v0.7.4"]
GoogleTest["GoogleTest v1.12.1"]
PyBind11["PyBind11"]
TenSEAL_Lib["tenseal C++ Library"]
Python_Module["_tenseal_cpp Python Module"]
SEAL_API["_sealapi_cpp Module"]

    CMake --> SEAL
    CMake --> Protobuf
    CMake --> XTensor
    CMake --> GoogleTest
    Bazel --> SEAL
    Bazel --> XTensor
    Bazel --> XTL
    Bazel --> GoogleTest
    SEAL --> SEAL
    PyBind11 --> SEAL
```

Sources: [setup.py L1-L102](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/setup.py#L1-L102)

 [cmake/seal.cmake L1-L18](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/cmake/seal.cmake#L1-L18)

 [tenseal/deps.bzl L1-L83](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/deps.bzl#L1-L83)

## CMake Build System

The CMake build system is primarily used for building the Python package and for local development. It's configured through several module files in the `cmake/` directory.

### CMake Module Structure

```mermaid
flowchart TD

subgraph Main_Build ["Main Build"]
end

subgraph CMake_Modules ["CMake Modules"]
end

SealCMake["seal.cmake"]
ProtobufCMake["protobuf.cmake"]
PyBind11CMake["pybind11.cmake"]
XTensorCMake["xtensor.cmake"]
TenSEALCMake["tenseal.cmake"]
TestsCMake["tests.cmake"]
CMakeLists["CMakeLists.txt"]
SEAL["Microsoft SEAL v4.1.1"]
Protobuf["Protocol Buffers v3.15.8"]
GoogleTest["GoogleTest v1.12.1"]
TensealLib["tenseal library"]
TensealPyModule["_tenseal_cpp module"]
SealApiModule["_sealapi_cpp module"]

    CMakeLists --> SealCMake
    CMakeLists --> ProtobufCMake
    CMakeLists --> PyBind11CMake
    CMakeLists --> XTensorCMake
    CMakeLists --> TenSEALCMake
    CMakeLists --> TestsCMake
    SealCMake --> SEAL
    ProtobufCMake --> Protobuf
    TestsCMake --> GoogleTest
    TenSEALCMake --> TensealLib
    TenSEALCMake --> TensealPyModule
    TenSEALCMake --> SealApiModule
```

Sources: [cmake/seal.cmake L1-L18](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/cmake/seal.cmake#L1-L18)

 [cmake/protobuf.cmake L1-L88](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/cmake/protobuf.cmake#L1-L88)

 [cmake/tenseal.cmake L1-L34](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/cmake/tenseal.cmake#L1-L34)

 [cmake/tests.cmake L1-L26](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/cmake/tests.cmake#L1-L26)

### Key CMake Modules

1. **seal.cmake**: Fetches and configures Microsoft SEAL library

```
set(SEAL_BUILD_DEPS ON)
set(SEAL_USE_MSGSL ON)
set(SEAL_USE_INTEL_HEXL OFF)

FetchContent_Declare(
  com_microsoft_seal
  GIT_REPOSITORY https://github.com/microsoft/SEAL
  GIT_TAG        v4.1.1
)
```
2. **protobuf.cmake**: Sets up Protocol Buffers for serialization

* Fetches Protobuf v3.15.8
* Compiles protocol definitions in `tenseal/proto/`
3. **tenseal.cmake**: Defines the main library targets

* `tenseal` - The core C++ library
* `_tenseal_cpp` - The Python binding module
* `_sealapi_cpp` - Low-level SEAL API bindings
4. **tests.cmake**: Configures C++ tests using GoogleTest

Sources: [cmake/seal.cmake L1-L18](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/cmake/seal.cmake#L1-L18)

 [cmake/protobuf.cmake L1-L88](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/cmake/protobuf.cmake#L1-L88)

 [cmake/tenseal.cmake L1-L34](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/cmake/tenseal.cmake#L1-L34)

 [cmake/tests.cmake L1-L26](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/cmake/tests.cmake#L1-L26)

## Python Package Building

The Python package build process is handled through `setup.py` using custom CMake extension classes.

```mermaid
sequenceDiagram
  participant User
  participant Setup
  participant CMakeExt
  participant CMakeBuild
  participant CMake
  participant Make

  User->Setup: pip install . / python setup.py install
  Setup->CMakeExt: Create CMakeExtension(#quot;_tenseal_cpp#quot;)
  Setup->CMakeBuild: Build extension
  CMakeBuild->CMake: Check CMake version
  CMakeBuild->CMake: Configure build parameters
  CMake->Make: Run cmake with configuration
  CMakeBuild->Make: Generate build files
  Make->Setup: Run build (cmake --build)
  Setup->User: Return built extension
```

Sources: [setup.py L24-L78](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/setup.py#L24-L78)

The Python package build process involves several key components:

### CMakeExtension Class

The `CMakeExtension` class extends Python's `setuptools.Extension` to support CMake-based building:

```
class CMakeExtension(Extension):
    def __init__(self, name, sourcedir=""):
        Extension.__init__(self, name, sources=[])
        self.sourcedir = os.path.abspath(sourcedir)
```

### CMakeBuild Class

The `CMakeBuild` class customizes the build process:

1. Checks for CMake installation
2. Configures build parameters based on the platform
3. Executes CMake to generate build files
4. Compiles the extension using the appropriate build tool

Key configuration parameters include:

* `-DSEAL_USE_INTEL_HEXL=OFF` - Disables Intel HEXL acceleration
* `-DCMAKE_LIBRARY_OUTPUT_DIRECTORY=<dir>` - Sets output directory

### Setup Configuration

The package is configured with:

* Package metadata (name, version, description)
* Extension module (`_tenseal_cpp`)
* Custom build command

Sources: [setup.py L1-L102](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/setup.py#L1-L102)

## Bazel Build System

The Bazel build system provides an alternative way to build TenSEAL, offering reproducible builds and integration with other Bazel projects.

```mermaid
flowchart TD

subgraph Main_Dependencies ["Main Dependencies"]
end

subgraph Preloaded_Dependencies ["Preloaded Dependencies"]
end

subgraph Bazel_Configuration ["Bazel Configuration"]
end

Workspace["WORKSPACE"]
Preload["tenseal/preload.bzl"]
Deps["tenseal/deps.bzl"]
BUILD["BUILD files"]
Rules_Proto["rules_proto"]
Rules_Foreign_CC["rules_foreign_cc"]
PyBind11_Bazel["pybind11_bazel"]
PyBind11["pybind11"]
Rules_Python["rules_python"]
GoogleTest["com_google_googletest"]
Benchmark["com_google_benchmark"]
SEAL["com_microsoft_seal"]
XTensor["com_xtensorstack_xtensor"]
XTL["com_xtensorstack_xtl"]
JSON["com_nlohmann_json"]
GSL["com_microsoft_gsl"]
TensealTargets["TenSEAL Library and Tests"]

    Workspace --> Preload
    Workspace --> Deps
    Preload --> PyBind11
    Deps --> GoogleTest
    Deps --> Benchmark
    Deps --> SEAL
    Deps --> XTensor
    Deps --> XTL
    Deps --> JSON
    Deps --> GSL
    BUILD --> TensealTargets
```

Sources: [WORKSPACE L1-L14](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/WORKSPACE#L1-L14)

 [tenseal/preload.bzl L1-L57](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/preload.bzl#L1-L57)

 [tenseal/deps.bzl L1-L83](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/deps.bzl#L1-L83)

### Dependency Management

The Bazel build system manages dependencies in two stages:

1. **Preload Stage** (`tenseal/preload.bzl`):

* Loads fundamental Bazel rules and infrastructural dependencies
* Sets up platforms, protocol buffers, foreign C++ code, and Python rules
2. **Main Dependencies Stage** (`tenseal/deps.bzl`):

* Loads the core libraries needed by TenSEAL
* Defines the `tenseal_deps()` function that fetches all required libraries

Example of dependency declaration from `deps.bzl`:

```
def tenseal_deps():
    if "com_microsoft_seal" not in native.existing_rules():
        http_archive(
            name = "com_microsoft_seal",
            build_file = "//third_party:seal.BUILD",
            sha256 = "af9bf0f0daccda2a8b7f344f13a5692e0ee6a45fea88478b2b90c35648bf2672",
            strip_prefix = "SEAL-4.1.1",
            urls = ["https://github.com/microsoft/SEAL/archive/v4.1.1.tar.gz"],
        )
```

### Python Support in Bazel

Bazel integrates with Python through:

* `python_configure` for pybind11 configuration
* `pip_parse` for managing Python test dependencies

```
# Configure python3 for pybind11
python_configure(name = "local_config_python", python_version = "3")

# Install pip requirements for Python tests
pip_parse(
    name = "org_openmined_tenseal_python_deps",
    requirements_lock = "@org_openmined_tenseal//:requirements_dev.lock",
)
```

Sources: [tenseal/deps.bzl L74-L81](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/deps.bzl#L74-L81)

## Dependencies

TenSEAL relies on several key dependencies, managed differently in CMake and Bazel build systems.

| Dependency | Version | Purpose | CMake | Bazel |
| --- | --- | --- | --- | --- |
| Microsoft SEAL | 4.1.1 | Homomorphic encryption primitives | FetchContent | http_archive |
| XTensor | 0.24.3 | C++ tensor operations | FetchContent | http_archive |
| XTL | 0.7.4 | XTensor dependency | (via XTensor) | http_archive |
| Protobuf | 3.15.8 | Serialization | FetchContent | rules_proto |
| GoogleTest | 1.12.1 | Testing | FetchContent | http_archive |
| Google Benchmark | 1.7.1 | Benchmarking | N/A | http_archive |
| pybind11 | 2.10.1 | Python bindings | FetchContent | http_archive |
| nlohmann JSON | 3.11.2 | JSON handling | N/A | http_archive |
| Microsoft GSL | 3.1.0 | Guidelines Support Library | N/A | http_archive |

### Development Dependencies

TenSEAL uses additional Python packages for development, testing, and documentation:

```
black==22.3.0          # Code formatting
flake8                 # Linting
numpy                  # Numerical operations
pytest                 # Testing
torch/torchvision      # Deep learning examples
```

The full list is available in `requirements_dev.txt` and the lockfile `requirements_dev.lock`.

Sources: [requirements_dev.txt L1-L16](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/requirements_dev.txt#L1-L16)

 [requirements_dev.lock L1-L134](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/requirements_dev.lock#L1-L134)

## Test Framework Integration

The build system integrates test frameworks for both C++ and Python components.

### C++ Tests

C++ tests are configured in `cmake/tests.cmake` for CMake and in Bazel `BUILD` files.

In CMake:

```
if(${BUILD_TEST})
  FetchContent_Declare(
      googletest
      GIT_REPOSITORY https://github.com/google/googletest.git
      GIT_TAG        release-1.12.1
  )
  FetchContent_MakeAvailable(googletest)

  enable_testing()
  # ... test configuration ...
  add_executable(tenseal_tests ${TESTING_SOURCES} ${SOURCES})
  target_link_libraries(tenseal_tests PRIVATE gtest gtest_main seal)
  target_link_libraries(tenseal_tests PRIVATE tenseal tenseal_proto)
  add_test(tenseal_tests tenseal_tests)
endif()
```

### Python Tests

Python tests are configured in Bazel `BUILD` files, such as `tests/python/tenseal/BUILD` and `tests/python/sealapi/BUILD`:

```
py_test(
    name = "tenseal_python_tests",
    srcs = [
        "main.py",
        "tensors/test_bfv_vector.py",
        # ... more test files ...
    ],
    main = "main.py",
    python_version = "PY3",
    deps = [
        "//tenseal",
        requirement("py"),
        requirement("pytest"),
        # ... more dependencies ...
    ],
)
```

Sources: [cmake/tests.cmake L1-L26](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/cmake/tests.cmake#L1-L26)

 [tests/python/tenseal/BUILD L1-L30](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tests/python/tenseal/BUILD#L1-L30)

 [tests/python/sealapi/BUILD L1-L29](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tests/python/sealapi/BUILD#L1-L29)

## Build Outputs

The build system produces several key artifacts:

1. **C++ Library**:

* `libtenseal.so` (Linux/macOS) or `tenseal.dll` (Windows)
* Core implementation of TenSEAL functionalities
2. **Python Extension Modules**:

* `_tenseal_cpp` - Main Python extension for TenSEAL
* `_sealapi_cpp` - Low-level bindings to Microsoft SEAL
3. **Protocol Buffer Files**:

* Generated C++ code from `.proto` files
* Used for serialization of TenSEAL objects

```mermaid
flowchart TD

subgraph Python_Package_Structure ["Python Package Structure"]
end

subgraph C_Library_Components ["C++ Library Components"]
end

subgraph Build_Process ["Build Process"]
end

CMake["CMake/Bazel Build"]
TenSEALContext["TenSEALContext Implementation"]
TensorClasses["Encrypted Tensor Classes"]
SerializationCode["Serialization Code"]
SealAPIWrapper["SEAL API Wrapper"]
PyInit["init.py files"]
PythonWrappers["Python Wrappers"]
ExtensionModules["C++ Extension Modules"]
TenSEALLib["libtenseal / tenseal.dll"]
TensealCppModule["_tenseal_cpp Extension"]
SealApiModule["_sealapi_cpp Extension"]
ProtobufFiles["Protocol Buffer C++ Files"]
PythonPackage["tenseal Package"]

    CMake --> TenSEALLib
    CMake --> TensealCppModule
    CMake --> SealApiModule
    CMake --> ProtobufFiles
    TenSEALContext --> TenSEALLib
    TensorClasses --> TenSEALLib
    SerializationCode --> TenSEALLib
    SealAPIWrapper --> TenSEALLib
    ProtobufFiles --> TenSEALLib
    TenSEALLib --> TensealCppModule
    PyInit --> PythonPackage
    PythonWrappers --> PythonPackage
    ExtensionModules --> PythonPackage
    TensealCppModule --> ExtensionModules
    SealApiModule --> ExtensionModules
```

Sources: [cmake/tenseal.cmake L1-L34](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/cmake/tenseal.cmake#L1-L34)

## Summary

TenSEAL employs a flexible dual build system with CMake and Bazel. The CMake build system is primarily used for Python package distribution, while Bazel provides an alternative for integration with other Bazel projects. Both systems manage dependencies, compile the core library, generate Python bindings, and configure tests.

Key components of the build system include:

* Dependency management for cryptographic and tensor libraries
* C++ library compilation
* Python extension module generation
* Test framework integration
* Protocol buffer code generation for serialization

This build infrastructure allows TenSEAL to be built on multiple platforms and integrated with different projects, while maintaining consistent behavior and performance.