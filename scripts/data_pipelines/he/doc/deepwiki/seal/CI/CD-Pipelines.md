# CI/CD Pipelines

> **Relevant source files**
> * [pipelines/android.yml](https://github.com/microsoft/SEAL/blob/7a931d55/pipelines/android.yml)
> * [pipelines/jobs.yml](https://github.com/microsoft/SEAL/blob/7a931d55/pipelines/jobs.yml)
> * [pipelines/nuget.yml](https://github.com/microsoft/SEAL/blob/7a931d55/pipelines/nuget.yml)
> * [pipelines/pipeline-CI-Release-All.yml](https://github.com/microsoft/SEAL/blob/7a931d55/pipelines/pipeline-CI-Release-All.yml)
> * [pipelines/pipeline-PR-Debug-All.yml](https://github.com/microsoft/SEAL/blob/7a931d55/pipelines/pipeline-PR-Debug-All.yml)
> * [pipelines/windows.yml](https://github.com/microsoft/SEAL/blob/7a931d55/pipelines/windows.yml)

## Purpose and Scope

This page documents the Continuous Integration and Continuous Deployment (CI/CD) pipelines used in the Microsoft SEAL library. The pipelines automate the process of building, testing, and packaging the library across multiple platforms. This documentation covers the pipeline architecture, workflows, and platform-specific build processes. For information about the build system and configuration, see [CMake Configuration](/microsoft/SEAL/6.1-cmake-configuration).

## Pipeline Architecture

The CI/CD infrastructure of Microsoft SEAL is built using Azure DevOps Pipelines with YAML-based pipeline definitions. The architecture follows a modular approach where platform-specific build templates are combined into comprehensive workflows.

```mermaid
flowchart TD

A["Pipeline Definition Files"]
B["pipeline-PR-Debug-All.yml"]
C["pipeline-CI-Release-All.yml"]
D["jobs.yml"]
E["Windows (windows.yml)"]
F["Linux/macOS (nix.yml)"]
G["Android (android.yml)"]
H["iOS (ios.yml)"]
I["NuGet (nuget.yml)"]
J["Windows Artifacts"]
K["Linux/macOS Artifacts"]
L["Android Artifacts"]
M["iOS Artifacts"]
N["Package Generation"]
O["NuGet Package"]

    A --> B
    A --> C
    B --> D
    C --> D
    D --> E
    D --> F
    D --> G
    D --> H
    D --> I
    E --> J
    F --> K
    G --> L
    H --> M
    J --> N
    K --> N
    L --> N
    M --> N
    N --> O
```

Sources: [pipelines/jobs.yml L1-L90](https://github.com/microsoft/SEAL/blob/7a931d55/pipelines/jobs.yml#L1-L90)

 [pipelines/pipeline-PR-Debug-All.yml L1-L43](https://github.com/microsoft/SEAL/blob/7a931d55/pipelines/pipeline-PR-Debug-All.yml#L1-L43)

 [pipelines/pipeline-CI-Release-All.yml L1-L33](https://github.com/microsoft/SEAL/blob/7a931d55/pipelines/pipeline-CI-Release-All.yml#L1-L33)

## Pipeline Types

Microsoft SEAL uses two main pipeline types for different purposes:

### PR Pipeline (Debug)

The PR pipeline is triggered when pull requests are made to the `contrib` branch. It builds the library in Debug mode across all supported platforms to ensure changes don't break the codebase.

```mermaid
flowchart TD

A["Pull Request to 'contrib'"]
B["PR Pipeline"]
C["Windows Build (Debug)"]
D["Linux Build (Debug)"]
E["macOS Build (Debug)"]
F["Android Build (Debug)"]
G["iOS Build (Debug)"]

    A --> B
    B --> C
    B --> D
    B --> E
    B --> F
    B --> G
```

Sources: [pipelines/pipeline-PR-Debug-All.yml L1-L43](https://github.com/microsoft/SEAL/blob/7a931d55/pipelines/pipeline-PR-Debug-All.yml#L1-L43)

### CI Pipeline (Release)

The CI pipeline builds the library in Release mode across all supported platforms and creates NuGet packages. This pipeline is not automatically triggered (trigger: none) and is likely manually initiated for releases.

```mermaid
flowchart TD

A["Manual Trigger"]
B["CI Pipeline"]
C["Windows Build (Release)"]
D["Linux Build (Release)"]
E["macOS Build (Release)"]
F["Android Build (Release)"]
G["iOS Build (Release)"]
H["NuGet Package"]

    A --> B
    B --> C
    B --> D
    B --> E
    B --> F
    B --> G
    C --> H
    D --> H
    E --> H
    F --> H
    G --> H
```

Sources: [pipelines/pipeline-CI-Release-All.yml L1-L33](https://github.com/microsoft/SEAL/blob/7a931d55/pipelines/pipeline-CI-Release-All.yml#L1-L33)

## Platform-Specific Build Jobs

The CI/CD system contains specialized build jobs for each supported platform. These jobs are defined in separate YAML templates and coordinated through the `jobs.yml` file.

### Windows Build Job

The Windows build job compiles and tests the library on Windows, using Visual Studio tools. It includes security scanning, native and .NET builds, and code signing for release builds.

```mermaid
flowchart TD

A["Windows Build Job"]
B["Setup (.NET, NuGet)"]
C["Configure with CMake"]
D["Build Native Libraries"]
E["Run Native Tests"]
F["Build .NET Libraries"]
G["Run .NET Tests"]
H["Release Build?"]
I["Code Signing"]
J["Collect Artifacts"]
K["Publish Artifacts"]

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    H --> I
    H --> J
    I --> J
    J --> K
```

Key steps in the Windows build include:

* Credential scanning for security
* Building the native C++ libraries with MSBuild
* Running Roslyn analyzers for code quality
* Running native tests with VSTest
* Building the .NET wrapper (SEALNet)
* Code signing for Release builds
* Static code analysis with Semmle

Sources: [pipelines/windows.yml L1-L330](https://github.com/microsoft/SEAL/blob/7a931d55/pipelines/windows.yml#L1-L330)

 [pipelines/jobs.yml L8-L23](https://github.com/microsoft/SEAL/blob/7a931d55/pipelines/jobs.yml#L8-L23)

### Linux and macOS Build Jobs

The Linux and macOS builds use the same template (`nix.yml`) with different artifact names. These builds focus on compiling the native libraries for these platforms.

### Android Build Job

The Android build job compiles native libraries for Android devices, supporting both ARM64 and x86_64 architectures.

```mermaid
flowchart TD

A["Android Build Job"]
B["Setup Java and CMake"]
C["Download Ninja"]
D["Compile with Gradle"]
E["Extract Binary Files"]
F["Publish Artifacts"]

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
```

Key steps include:

* Installing specific Java and CMake versions
* Using Ninja for faster builds
* Compiling with Gradle for Android
* Extracting built libraries for ARM64 and x86_64

Sources: [pipelines/android.yml L1-L76](https://github.com/microsoft/SEAL/blob/7a931d55/pipelines/android.yml#L1-L76)

 [pipelines/jobs.yml L66-L79](https://github.com/microsoft/SEAL/blob/7a931d55/pipelines/jobs.yml#L66-L79)

### iOS Build Job

The iOS build job compiles static libraries for iOS devices, supporting arm64 architecture.

### NuGet Package Job

The NuGet job aggregates artifacts from all platform builds to create a multi-platform NuGet package that includes native libraries for all supported platforms.

```mermaid
flowchart TD

A["NuGet Package Job"]
B["Download Artifacts"]
C["Combine Platform Files"]
D["Add License and Metadata"]
E["Build NuGet Package"]
F["Sign NuGet Package"]
G["Publish Package"]

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
```

Key steps include:

* Downloading artifacts from all platform builds
* Combining native libraries into a single package structure
* Including metadata, license, and targets files
* Building and signing the NuGet package

Sources: [pipelines/nuget.yml L1-L129](https://github.com/microsoft/SEAL/blob/7a931d55/pipelines/nuget.yml#L1-L129)

 [pipelines/jobs.yml L80-L90](https://github.com/microsoft/SEAL/blob/7a931d55/pipelines/jobs.yml#L80-L90)

## Security and Compliance Features

The CI/CD pipelines include several security and compliance features:

| Feature | Description | Applied In |
| --- | --- | --- |
| CredScan | Scans for credentials in code | Windows builds |
| Roslyn Analyzers | Static code analysis | Windows builds |
| BinSkim | Binary security analysis | Windows builds |
| Semmle | Advanced code analysis | Release builds |
| Component Detection | Identifies components for compliance | All builds |
| Code Signing | Signs binaries and packages | Release builds |

Sources: [pipelines/windows.yml L13-L19](https://github.com/microsoft/SEAL/blob/7a931d55/pipelines/windows.yml#L13-L19)

 [pipelines/windows.yml L41-L43](https://github.com/microsoft/SEAL/blob/7a931d55/pipelines/windows.yml#L41-L43)

 [pipelines/windows.yml L94-L120](https://github.com/microsoft/SEAL/blob/7a931d55/pipelines/windows.yml#L94-L120)

 [pipelines/windows.yml L303-L309](https://github.com/microsoft/SEAL/blob/7a931d55/pipelines/windows.yml#L303-L309)

 [pipelines/windows.yml L311-L313](https://github.com/microsoft/SEAL/blob/7a931d55/pipelines/windows.yml#L311-L313)

## Code Signing Process

For Release builds, the pipeline includes multiple code signing steps to ensure the authenticity and integrity of the binaries and packages:

1. Strong Name signing for .NET assemblies
2. Code signing for native Windows DLLs
3. Code signing for .NET assemblies
4. NuGet package signing

This process uses Microsoft's ESRP (Enterprise Security Release Pipeline) Code Signing service.

```mermaid
flowchart TD

A["Release Build"]
B["Strong Name Signing (.NET)"]
C["Code Signing (Native DLLs)"]
D["Code Signing (.NET DLLs)"]
E["NuGet Package Signing"]

    A --> B
    B --> C
    C --> D
    D --> E
```

Sources: [pipelines/windows.yml L139-L279](https://github.com/microsoft/SEAL/blob/7a931d55/pipelines/windows.yml#L139-L279)

 [pipelines/nuget.yml L100-L123](https://github.com/microsoft/SEAL/blob/7a931d55/pipelines/nuget.yml#L100-L123)

## Artifact Collection and Publication

Each platform build job collects its artifacts and publishes them with a platform-specific name (e.g., `windows-drop`, `linux-drop`). These artifacts are then used by the NuGet job to create the final package.

The artifacts include:

* Native libraries (DLLs, .so files, .dylib files)
* .NET assemblies
* Documentation and license files

Sources: [pipelines/windows.yml L282-L301](https://github.com/microsoft/SEAL/blob/7a931d55/pipelines/windows.yml#L282-L301)

 [pipelines/android.yml L71-L75](https://github.com/microsoft/SEAL/blob/7a931d55/pipelines/android.yml#L71-L75)

 [pipelines/nuget.yml L124-L128](https://github.com/microsoft/SEAL/blob/7a931d55/pipelines/nuget.yml#L124-L128)