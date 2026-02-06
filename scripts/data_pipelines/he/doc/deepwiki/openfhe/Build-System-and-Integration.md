# Build System and Integration

> **Relevant source files**
> * [src/binfhe/examples/boolean-truth-tables.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/examples/boolean-truth-tables.cpp)
> * [src/core/include/lattice/hal/default/ildcrtparams.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/core/include/lattice/hal/default/ildcrtparams.h)
> * [src/core/include/lattice/hal/default/ilparams.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/core/include/lattice/hal/default/ilparams.h)
> * [src/pke/examples/README.md](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/examples/README.md)
> * [src/pke/include/schemebase/base-cryptoparameters.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/schemebase/base-cryptoparameters.h)

This document describes the CMake-based build system for OpenFHE and how to integrate the library into user applications. It covers installation, project configuration, linking, and the complete workflow from building OpenFHE to running custom applications.

For information about the CryptoContext creation workflow and parameter configuration, see [Context Creation and Configuration](/pfsongzw/openfhe-development/2.1-context-creation-and-configuration). For details about example programs demonstrating specific features, see [Example Programs](/pfsongzw/openfhe-development/16.2-example-programs).

---

## CMake Build System Overview

OpenFHE uses **CMake** as its build system, providing a cross-platform configuration and compilation framework. The build system supports multiple architectures and provides configuration options for optimizing performance and security.

### Build Process Architecture

```

```

**Sources:**

* [src/pke/examples/README.md L60-L74](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/examples/README.md#L60-L74)

---

## Installation Process

### Standard Installation Steps

The standard installation procedure for OpenFHE follows the CMake pattern:

```

```

### Installation Locations

After `make install`, OpenFHE components are installed to standard system directories:

| Component | Default Location | Description |
| --- | --- | --- |
| Headers | `/usr/local/include/openfhe/` | All public header files |
| Libraries | `/usr/local/lib/` | Compiled library files (`.so` or `.a`) |
| CMake Config | `/usr/local/lib/cmake/OpenFHE/` | `OpenFHEConfig.cmake` and related files |
| Examples | Build directory only | Example executables (not installed) |

The `OpenFHEConfig.cmake` file is crucial for integration as it provides CMake with information about OpenFHE's installed targets, dependencies, and include paths.

**Sources:**

* [src/pke/examples/README.md L60-L61](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/examples/README.md#L60-L61)

---

## Linking User Applications

### CMakeLists.User.txt Template

OpenFHE provides a template CMakeLists file specifically designed for user projects. This template, `CMakeLists.User.txt`, should be copied to your project directory and renamed to `CMakeLists.txt`.

```

```

### Basic CMakeLists.txt Structure

A minimal user project CMakeLists.txt follows this pattern:

```

```

### Available CMake Targets

The `find_package(OpenFHE REQUIRED)` command makes several targets available:

| Target | Description | Libraries Included |
| --- | --- | --- |
| `OpenFHE::OpenFHE` | Complete OpenFHE stack | Core + PKE + BinFHE |
| `OpenFHE::PKE` | PKE schemes only | Core + PKE library |
| `OpenFHE::BINFHE` | Boolean FHE only | Core + BinFHE library |
| `OpenFHE::CORE` | Core library only | Math, lattice primitives |

**Sources:**

* [src/pke/examples/README.md L58-L74](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/examples/README.md#L58-L74)

---

## Include Patterns and Header Organization

### Header Structure

OpenFHE's headers are organized hierarchically. Understanding the include patterns is essential for proper integration.

```

```

### Include Pattern for Users

For user applications, include the convenience header:

```

```

This single header provides access to all OpenFHE functionality including all schemes (CKKS, BFV, BGV), parameter configuration, and operations.

### Include Pattern for Contributors

OpenFHE contributors should use more specific includes to minimize dependencies:

```

```

This pattern provides access to:

* `CCParams<CryptoContextCKKS>` - CKKS parameter configuration
* `GenCryptoContext()` - Context generation function
* Scheme-specific context generators

### BinFHE Include Pattern

For Boolean FHE applications using BinFHE:

```

```

This provides access to:

* `BinFHEContext` - Boolean FHE context
* `GenerateBinFHEContext()` - Context generation
* Binary gate operations (AND, OR, XOR, NAND, etc.)

**Sources:**

* [src/pke/examples/README.md L79-L85](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/examples/README.md#L79-L85)
* [src/pke/examples/README.md L108-L123](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/examples/README.md#L108-L123)
* [src/binfhe/examples/boolean-truth-tables.cpp L36-L38](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/examples/boolean-truth-tables.cpp#L36-L38)

---

## Integration Workflow

### Complete Project Setup Workflow

```

```

### Step-by-Step Integration Guide

#### Step 1: Verify OpenFHE Installation

Check that `make install` completed without errors. Admin rights may be required:

```

```

#### Step 2: Create Project Directory

```

```

#### Step 3: Setup CMakeLists.txt

Copy and rename the template:

```

```

Edit `CMakeLists.txt` and add your executable definition:

```

```

#### Step 4: Create Source File

Create `my_own_project.cpp` with OpenFHE includes and code.

#### Step 5: Build Project

```

```

#### Step 6: Run Application

```

```

**Sources:**

* [src/pke/examples/README.md L58-L74](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/examples/README.md#L58-L74)

---

## Example Application Structure

### Minimal Example Application

A minimal OpenFHE application demonstrates the complete integration:

```

```

### Parameter Configuration Flow

```

```

### Parameter Set Functions

The `CCParams` template provides setter functions defined in [cryptocontextparams-base.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/cryptocontextparams-base.h)

 Common parameters include:

| Parameter | Setter Function | Schemes | Description |
| --- | --- | --- | --- |
| Multiplicative Depth | `SetMultiplicativeDepth(uint32_t)` | All | Maximum multiplication depth |
| Scaling Modulus Size | `SetScalingModSize(uint32_t)` | CKKS, BGV | Bits per tower modulus |
| First Modulus Size | `SetFirstModSize(uint32_t)` | CKKS, BGV | Bits in first prime |
| Batch Size | `SetBatchSize(uint32_t)` | All | Number of slots |
| Security Level | `SetSecurityLevel(SecurityLevel)` | All | HEStd_128/192/256 |
| Ring Dimension | `SetRingDim(uint32_t)` | All | Polynomial degree N |
| Plaintext Modulus | `SetPlaintextModulus(uint64_t)` | BFV, BGV | Plaintext space modulus |
| Key Switch Technique | `SetKeySwitchTechnique(KeySwitchTechnique)` | All | BV or HYBRID |
| Scaling Technique | `SetScalingTechnique(ScalingTechnique)` | CKKS, BGV | FIXEDMANUAL/FLEXIBLEAUTO/etc |

**Sources:**

* [src/pke/examples/README.md L86-L124](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/examples/README.md#L86-L124)
* [src/pke/examples/README.md L125-L212](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/examples/README.md#L125-L212)

---

## BinFHE Integration Example

### BinFHE Project Structure

Boolean FHE applications use a different context and simpler configuration:

```

```

### BinFHE Context Generation

```

```

**Sources:**

* [src/binfhe/examples/boolean-truth-tables.cpp L40-L66](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/examples/boolean-truth-tables.cpp#L40-L66)

---

## Parameter Default Values and Configuration Files

### Default Parameter Location

All default parameter values are defined in scheme-specific headers:

```
src/pke/include/scheme/gen-cryptocontext-params-defaults.h
```

This file contains default values for:

* Security levels
* Multiplicative depths
* Scaling parameters
* Key switching techniques
* Noise distributions

### Parameter Validation

Before a `CryptoContext` is created, parameters undergo validation via:

```
validateParametersForCryptocontext()
```

This validation checks:

* Ring dimension is a power of 2
* Multiplicative depth is feasible
* Security level meets standards
* Scheme-specific constraints

**Sources:**

* [src/pke/examples/README.md

128](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/examples/README.md#L128-L128)

---

## Advanced Build Configuration

### Build Options

OpenFHE supports various CMake build options:

```

```

| Option | Values | Default | Description |
| --- | --- | --- | --- |
| `BUILD_SHARED` | ON/OFF | ON | Build shared libraries |
| `BUILD_STATIC` | ON/OFF | OFF | Build static libraries |
| `BUILD_EXAMPLES` | ON/OFF | ON | Build example programs |
| `BUILD_UNITTESTS` | ON/OFF | ON | Build unit tests |
| `MATHBACKEND` | 2/4/6 | 4 | Math backend (2=NTL, 4=NATIVE, 6=FIXED) |
| `NATIVE_SIZE` | 32/64/128 | 64 | Native integer size |

### Multiple Scheme Support

Applications can use multiple schemes simultaneously by linking against `OpenFHE::OpenFHE` and including appropriate headers:

```

```

---

## Troubleshooting Integration Issues

### Common Build Errors

```

```

### Debugging CMake Configuration

To debug CMake configuration issues, run with verbose output:

```

```

Or check for OpenFHE installation manually:

```

```

**Sources:**

* [src/pke/examples/README.md L60-L74](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/examples/README.md#L60-L74)

---

## Summary

The OpenFHE build and integration system follows standard CMake patterns:

1. **Installation**: Build OpenFHE and run `make install` to install headers, libraries, and CMake configuration files
2. **Project Setup**: Copy `CMakeLists.User.txt` to your project and add executable definitions
3. **CMake Configuration**: Use `find_package(OpenFHE REQUIRED)` to locate the installed library
4. **Linking**: Link executables with `target_link_libraries(app OpenFHE::OpenFHE)`
5. **Include Headers**: Include `openfhe.h` for user applications
6. **Build**: Standard CMake build process (`mkdir build && cd build && cmake .. && make`)

This workflow enables clean separation between the library and user applications while providing convenient access to all OpenFHE functionality.

**Sources:**

* [src/pke/examples/README.md L58-L124](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/examples/README.md#L58-L124)
* [src/core/include/lattice/hal/default/ildcrtparams.h L1-L373](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/core/include/lattice/hal/default/ildcrtparams.h#L1-L373)
* [src/pke/include/schemebase/base-cryptoparameters.h L1-L236](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/schemebase/base-cryptoparameters.h#L1-L236)