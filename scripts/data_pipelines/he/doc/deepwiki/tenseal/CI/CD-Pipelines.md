# CI/CD Pipelines

> **Relevant source files**
> * [.github/workflows/bazel_tests.yml](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/.github/workflows/bazel_tests.yml)
> * [.github/workflows/publish_wheels.yml](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/.github/workflows/publish_wheels.yml)
> * [.github/workflows/tests.yml](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/.github/workflows/tests.yml)

This document provides a comprehensive overview of the Continuous Integration and Continuous Deployment (CI/CD) pipelines used in the TenSEAL project. It explains how automated testing, linting, and package distribution are implemented and managed through GitHub Actions workflows.

For information about the build system itself, see [Build System](/OpenMined/TenSEAL/4-build-system).

## Overview

TenSEAL implements three primary GitHub Actions workflows that form the foundation of its CI/CD infrastructure:

1. **Test Workflow** - Runs linting, unit tests, and integration tests across multiple platforms and Python versions
2. **Bazel Test Workflow** - Executes tests specifically using the Bazel build system
3. **Publish Workflow** - Builds and publishes Python wheels to PyPI

These workflows ensure code quality, cross-platform compatibility, and streamlined releases.

```mermaid
flowchart TD

PR["Pull Request / Push to main"]
Manual["Manual Trigger"]
TestWorkflow["Tests Workflow"]
BazelWorkflow["Bazel Tests Workflow"]
PublishWorkflow["Publish Workflow"]
Linting["Code Linting"]
TestMatrix["Cross-Platform Testing"]
BazelTests["Bazel-based Tests"]
BuildWheels["Build Python Wheels"]
PublishPyPI["Publish to PyPI"]

    PR --> TestWorkflow
    PR --> BazelWorkflow
    Manual --> PublishWorkflow
    TestWorkflow --> Linting
    Linting --> TestMatrix
    BazelWorkflow --> BazelTests
    PublishWorkflow --> BuildWheels
    BuildWheels --> PublishPyPI
```

Sources: [.github/workflows/tests.yml](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/.github/workflows/tests.yml)

 [.github/workflows/bazel_tests.yml](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/.github/workflows/bazel_tests.yml)

 [.github/workflows/publish_wheels.yml](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/.github/workflows/publish_wheels.yml)

## Tests Workflow

The main testing workflow is defined in `.github/workflows/tests.yml` and is triggered on pushes to the main branch and pull requests. It's responsible for code quality validation and ensuring cross-platform compatibility.

### Structure

The workflow is composed of three main jobs:

1. **Linter**: Code quality validation
2. **TenSEAL**: Core library functionality testing
3. **SEAL_API**: Microsoft SEAL API binding tests

```mermaid
flowchart TD

subgraph testsyml ["tests.yml"]
end

subgraph Job_SEAL_API ["Job: SEAL_API"]
end

subgraph Job_TenSEAL ["Job: TenSEAL"]
end

subgraph Job_Linter ["Job: Linter"]
end

Checkout3["Checkout Code"]
Trigger["Trigger: Push to main / Pull Request"]
Checkout1["Checkout Code"]
Setup1["Setup Python 3.13"]
InstallDeps1["Install Dependencies"]
RunFlake8["Run flake8"]
RunClangFormat["Run clang-format"]
Checkout2["Checkout Code"]
Setup2["Setup Python (3.9-3.13)"]
PrepareBuild["Prepare Build Environment"]
BuildLib["Build TenSEAL Library"]
RunPyTests["Run Python Tests"]
RunCppTests["Run C++ Tests"]
Setup3["Setup Python (3.9-3.13)"]
PrepareBuild2["Prepare Build Environment"]
BuildLib2["Build TenSEAL Library"]
RunAPITests["Run SEAL API Tests"]

    Trigger --> Checkout1
    Checkout1 --> Setup1
    Setup1 --> InstallDeps1
    InstallDeps1 --> RunFlake8
    RunFlake8 --> RunClangFormat
    RunClangFormat --> Checkout2
    Checkout2 --> Setup2
    Setup2 --> PrepareBuild
    PrepareBuild --> BuildLib
    BuildLib --> RunPyTests
    RunPyTests --> RunCppTests
    RunClangFormat --> Checkout3
    Checkout3 --> Setup3
    Setup3 --> PrepareBuild2
    PrepareBuild2 --> BuildLib2
    BuildLib2 --> RunAPITests
```

Sources: [.github/workflows/tests.yml

1-129](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/.github/workflows/tests.yml#L1-L129)

### Test Matrix

The TenSEAL and SEAL_API jobs run on a matrix of platforms and Python versions to ensure wide compatibility:

| Operating System | Python Versions |
| --- | --- |
| Ubuntu (Latest) | 3.9, 3.10, 3.11, 3.12, 3.13 |
| macOS (Latest) | 3.9, 3.10, 3.11, 3.12, 3.13 |
| Windows (Latest) | 3.9, 3.10, 3.11, 3.12, 3.13 |

Sources: [.github/workflows/tests.yml

35-38](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/.github/workflows/tests.yml#L35-L38)

 [.github/workflows/tests.yml

88-90](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/.github/workflows/tests.yml#L88-L90)

### Platform-specific Steps

The workflow implements different build and test steps depending on the platform:

1. **Ubuntu**

* Sets `CC=clang` and `CXX=clang++` environment variables
* Uses the script `install_req_ubuntu.sh` for dependencies
* Builds with `build_nix.sh`
2. **macOS**

* Uses the script `install_req_macos.sh` for dependencies
* Builds with `build_nix.sh`
3. **Windows**

* Configures Git for long paths
* Uses `install_req_windows.bat` for dependencies
* Sets up MSBuild
* Builds with `build_windows.bat`

Sources: [.github/workflows/tests.yml

52-82](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/.github/workflows/tests.yml#L52-L82)

 [.github/workflows/tests.yml

99-126](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/.github/workflows/tests.yml#L99-L126)

## Bazel Tests Workflow

The Bazel testing workflow is defined in `.github/workflows/bazel_tests.yml` and focuses specifically on testing the codebase using the Bazel build system.

```mermaid
flowchart TD

subgraph bazel_testsyml ["bazel_tests.yml"]
end

subgraph Job_BAZEL ["Job: BAZEL"]
end

Checkout["Checkout Code"]
Trigger["Trigger: Push to main / Pull Request"]
SetupPython["Setup Python 3.9"]
RunGTests["Run C++ Tests with Bazel"]

    Trigger --> Checkout
    Checkout --> SetupPython
    SetupPython --> RunGTests
```

Sources: [.github/workflows/bazel_tests.yml

1-34](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/.github/workflows/bazel_tests.yml#L1-L34)

### Limitations

* Currently runs only on Ubuntu and macOS (not Windows)
* Tests only C++ components through gtest
* Uses Python 3.9 only
* Has commented-out sections for SEALAPI and TenSEAL tests, suggesting potential future expansion

Sources: [.github/workflows/bazel_tests.yml

14-15](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/.github/workflows/bazel_tests.yml#L14-L15)

 [.github/workflows/bazel_tests.yml

27-33](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/.github/workflows/bazel_tests.yml#L27-L33)

## Publish Workflow

The publish workflow defined in `.github/workflows/publish_wheels.yml` handles building and distributing Python packages for TenSEAL.

```mermaid
flowchart TD

subgraph publish_wheelsyml ["publish_wheels.yml"]
end

subgraph Job_publish ["Job: publish"]
end

Checkout["Checkout Code"]
Trigger["Trigger: Manual"]
SetupMSBuild["Setup MSBuild (Windows only)"]
BuildWheels["Build wheels with cibuildwheel"]
UploadArtifacts["Upload wheel artifacts"]
SetupPython["Setup Python 3.13"]
InstallTwine["Install twine"]
PublishPyPI["Publish wheels to PyPI"]

    Trigger --> Checkout
    Checkout --> SetupMSBuild
    SetupMSBuild --> BuildWheels
    BuildWheels --> UploadArtifacts
    UploadArtifacts --> SetupPython
    SetupPython --> InstallTwine
    InstallTwine --> PublishPyPI
```

Sources: [.github/workflows/publish_wheels.yml

1-63](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/.github/workflows/publish_wheels.yml#L1-L63)

### Build Matrix

The publish workflow uses a complex matrix to build wheels for multiple platforms and Python versions:

| Target Platform | Python Versions |
| --- | --- |
| Linux (x86_64) | 3.9, 3.10, 3.11, 3.12, 3.13 |
| Windows (AMD64) | 3.9, 3.10, 3.11, 3.12, 3.13 |
| macOS (x86_64) | 3.9, 3.10, 3.11, 3.12, 3.13 |
| macOS (ARM64) | 3.9, 3.10, 3.11, 3.12, 3.13 |

The workflow uses different runner environments (`ubuntu-latest`, `windows-latest`, `macos-13`, `macos-14`) to build for these target platforms.

Sources: [.github/workflows/publish_wheels.yml

10-22](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/.github/workflows/publish_wheels.yml#L10-L22)

### Wheel Building and Publishing

1. Uses `cibuildwheel` to build platform-specific wheels
2. Uploads built wheels as GitHub Actions artifacts
3. Installs twine
4. Publishes wheels to PyPI using credentials stored in GitHub Secrets

Sources: [.github/workflows/publish_wheels.yml

33-62](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/.github/workflows/publish_wheels.yml#L33-L62)

## CI/CD Integration with Build System

The CI/CD pipelines interact with TenSEAL's dual build system structure, supporting both CMake and Bazel builds.

```mermaid
flowchart TD

subgraph Package_Distribution ["Package Distribution"]
end

subgraph Testing_Frameworks ["Testing Frameworks"]
end

subgraph Build_Systems ["Build Systems"]
end

subgraph CICD_Pipelines ["CI/CD Pipelines"]
end

TestWorkflow["Tests Workflow"]
BazelWorkflow["Bazel Tests Workflow"]
PublishWorkflow["Publish Workflow"]
CMake["CMake Build System"]
Bazel["Bazel Build System"]
PyTest["Python Tests (pytest)"]
GTest["C++ Tests (gtest)"]
CIBuildWheel["cibuildwheel"]
Twine["twine"]
PyPI["PyPI Repository"]

    TestWorkflow --> CMake
    BazelWorkflow --> Bazel
    PublishWorkflow --> CIBuildWheel
    CMake --> PyTest
    CMake --> GTest
    Bazel --> GTest
    CIBuildWheel --> Twine
    Twine --> PyPI
```

Sources: [.github/workflows/tests.yml

69-82](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/.github/workflows/tests.yml#L69-L82)

 [.github/workflows/bazel_tests.yml

24-27](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/.github/workflows/bazel_tests.yml#L24-L27)

 [.github/workflows/publish_wheels.yml

33-62](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/.github/workflows/publish_wheels.yml#L33-L62)

## Triggering the Workflows

The workflows are triggered as follows:

1. **Tests Workflow**

* Automatically triggered on pushes to the main branch
* Automatically triggered on pull request creation or updates
* Source: [.github/workflows/tests.yml

3-7](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/.github/workflows/tests.yml#L3-L7)
2. **Bazel Tests Workflow**

* Automatically triggered on pushes to the main branch
* Automatically triggered on pull request creation or updates
* Source: [.github/workflows/bazel_tests.yml

3-7](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/.github/workflows/bazel_tests.yml#L3-L7)
3. **Publish Workflow**

* Manually triggered using GitHub Actions workflow_dispatch
* Requires appropriate PyPI credentials to be configured in GitHub Secrets
* Source: [.github/workflows/publish_wheels.yml

3-4](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/.github/workflows/publish_wheels.yml#L3-L4)

## Conclusion

TenSEAL's CI/CD pipelines provide comprehensive testing across multiple platforms and Python versions, ensuring code quality and cross-platform compatibility. The automated build and release process simplifies distribution and ensures consistent packaging across all supported platforms.

When contributing to TenSEAL, it's important to understand that all pull requests will trigger the Tests and Bazel Tests workflows, which must pass before merging. The Publish workflow is manually triggered by project maintainers when releasing new versions.