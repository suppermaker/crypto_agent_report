# Language Bindings

> **Relevant source files**
> * [.gitignore](https://github.com/microsoft/SEAL/blob/7a931d55/.gitignore)
> * [dotnet/nuget/NUGET.md](https://github.com/microsoft/SEAL/blob/7a931d55/dotnet/nuget/NUGET.md)
> * [dotnet/nuget/SEALNet-multi.nuspec.in](https://github.com/microsoft/SEAL/blob/7a931d55/dotnet/nuget/SEALNet-multi.nuspec.in)
> * [dotnet/nuget/SEALNet.nuspec.in](https://github.com/microsoft/SEAL/blob/7a931d55/dotnet/nuget/SEALNet.nuspec.in)
> * [dotnet/nuget/SEALNet.targets](https://github.com/microsoft/SEAL/blob/7a931d55/dotnet/nuget/SEALNet.targets)
> * [dotnet/src/Evaluator.cs](https://github.com/microsoft/SEAL/blob/7a931d55/dotnet/src/Evaluator.cs)
> * [dotnet/src/NativeMethods.cs](https://github.com/microsoft/SEAL/blob/7a931d55/dotnet/src/NativeMethods.cs)
> * [native/src/seal/c/evaluator.cpp](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/c/evaluator.cpp)
> * [native/src/seal/c/evaluator.h](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/c/evaluator.h)
> * [native/src/seal/c/galoiskeys.cpp](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/c/galoiskeys.cpp)
> * [native/src/seal/c/galoiskeys.h](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/c/galoiskeys.h)
> * [native/src/seal/c/keygenerator.cpp](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/c/keygenerator.cpp)
> * [native/src/seal/c/keygenerator.h](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/c/keygenerator.h)
> * [tools/scripts/collect_system_info.sh](https://github.com/microsoft/SEAL/blob/7a931d55/tools/scripts/collect_system_info.sh)

This page provides a technical overview of the language bindings available in Microsoft SEAL, explaining how the C++ library is made accessible to other programming languages through a series of abstraction layers.

## Overview

Microsoft SEAL is primarily implemented in C++, but offers language bindings to make the homomorphic encryption functionality accessible from other programming languages. These bindings are built on a C-level API that serves as a bridge between the native C++ code and higher-level language environments.

```

```

Sources: [dotnet/src/NativeMethods.cs](https://github.com/microsoft/SEAL/blob/7a931d55/dotnet/src/NativeMethods.cs)

 [native/src/seal/c/evaluator.h](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/c/evaluator.h)

 [native/src/seal/c/evaluator.cpp](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/c/evaluator.cpp)

### C Export Layer

The C export layer (`sealc`) serves as the foundation for all language bindings. It wraps the C++ API and exposes it through C functions that follow a consistent naming pattern and error handling mechanism.

```mermaid
flowchart TD

subgraph C_Export_API ["C Export API"]
end

subgraph C_Library ["C++ Library"]
end

A["Evaluator (C++)"]
B["KeyGenerator (C++)"]
C["Ciphertext (C++)"]
D["Evaluator_* Functions"]
E["KeyGenerator_* Functions"]
F["Ciphertext_* Functions"]

    A --> D
    B --> E
    C --> F
```

Sources: [native/src/seal/c/evaluator.h](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/c/evaluator.h)

 [native/src/seal/c/keygenerator.h](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/c/keygenerator.h)

 [native/src/seal/c/evaluator.cpp](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/c/evaluator.cpp)

The C export functions follow a consistent pattern:

* Function names are prefixed with the corresponding C++ class name
* Error handling is done through HRESULT return values
* Objects are passed as opaque pointers (`void*`)
* Memory management functions (Create, Destroy) are provided for all objects

For example, the C++ `Evaluator::add` method is exposed as the `Evaluator_Add` function in [native/src/seal/c/evaluator.cpp L82-L106](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/c/evaluator.cpp#L82-L106)

## .NET Binding

The .NET binding is the most fully-featured language binding available for SEAL. It provides a clean, object-oriented API that closely mirrors the original C++ API while adhering to .NET conventions.

### Interop Mechanism

The .NET binding uses P/Invoke to call into the C export layer. The P/Invoke declarations are defined in the `NativeMethods` class.

```mermaid
flowchart TD

A[".NET User Code"]
B["SEALNet API Classes"]
C["NativeMethods (P/Invoke)"]
D["C Export API (sealc)"]
E["C++ Core Library"]

    A --> B
    B --> C
    C --> D
    D --> E
```

Sources: [dotnet/src/NativeMethods.cs](https://github.com/microsoft/SEAL/blob/7a931d55/dotnet/src/NativeMethods.cs)

 [dotnet/src/Evaluator.cs](https://github.com/microsoft/SEAL/blob/7a931d55/dotnet/src/Evaluator.cs)

The `NativeMethods` class in [dotnet/src/NativeMethods.cs](https://github.com/microsoft/SEAL/blob/7a931d55/dotnet/src/NativeMethods.cs)

 contains all the P/Invoke declarations for the C export functions. These declarations specify:

* The name of the exported function
* The parameter types and marshaling behavior
* The return type and exception handling

### Class Hierarchy

The .NET binding maintains a class hierarchy that mirrors the C++ API. Each C++ class has a corresponding .NET class that encapsulates the native functionality.

```mermaid
flowchart TD

A["NativeObject(Base Class)"]
B["SEALContext"]
C["Evaluator"]
D["KeyGenerator"]
E["Ciphertext"]
F["Plaintext"]

    A --> B
    A --> C
    A --> D
    A --> E
    A --> F
```

Sources: [dotnet/src/Evaluator.cs](https://github.com/microsoft/SEAL/blob/7a931d55/dotnet/src/Evaluator.cs)

### Example: Evaluator Class

The `Evaluator` class in the .NET binding demonstrates the pattern used for all SEAL classes:

* It inherits from `NativeObject` which handles the native pointer
* It provides a managed API that calls into the native methods
* It handles parameter validation and error checking
* It implements resource management through the .NET garbage collector

For example, the `Add` method in [dotnet/src/Evaluator.cs L157-L167](https://github.com/microsoft/SEAL/blob/7a931d55/dotnet/src/Evaluator.cs#L157-L167)

 calls into the native `Evaluator_Add` function through P/Invoke.

## Package Distribution

The .NET binding is distributed as a NuGet package that includes the native binaries for multiple platforms.

### NuGet Package Structure

```mermaid
flowchart TD

A["Microsoft.Research.SEALNetNuGet Package"]
B["SEALNet.dll(Managed Assembly)"]
C["Platform-Specific Binaries"]
D["Windows (sealc.dll)"]
E["Linux (libsealc.so)"]
F["macOS (libsealc.dylib)"]
G["Android arm64 (libsealc.so)"]
H["Android x64 (libsealc.so)"]
I["iOS (libsealc.a, libseal.a)"]

    A --> B
    A --> C
    C --> D
    C --> E
    C --> F
    C --> G
    C --> H
    C --> I
```

Sources: [dotnet/nuget/SEALNet.nuspec.in](https://github.com/microsoft/SEAL/blob/7a931d55/dotnet/nuget/SEALNet.nuspec.in)

 [dotnet/nuget/SEALNet-multi.nuspec.in](https://github.com/microsoft/SEAL/blob/7a931d55/dotnet/nuget/SEALNet-multi.nuspec.in)

 [dotnet/nuget/SEALNet.targets](https://github.com/microsoft/SEAL/blob/7a931d55/dotnet/nuget/SEALNet.targets)

The NuGet package includes:

* The managed .NET assembly (`SEALNet.dll`)
* Native binaries for all supported platforms
* MSBuild targets to ensure the correct native binary is deployed with the application

### Platform Support

The .NET binding supports multiple platforms through platform-specific native binaries:

| Platform | Architecture | Native Binary |
| --- | --- | --- |
| Windows | x64 | sealc.dll |
| Linux | x64 | libsealc.so |
| macOS | x64 | libsealc.dylib |
| Android | arm64-v8a | libsealc.so |
| Android | x86_64 | libsealc.so |
| iOS | arm64 | libsealc.a, libseal.a |

Sources: [dotnet/nuget/SEALNet.targets](https://github.com/microsoft/SEAL/blob/7a931d55/dotnet/nuget/SEALNet.targets)

 [dotnet/nuget/SEALNet-multi.nuspec.in](https://github.com/microsoft/SEAL/blob/7a931d55/dotnet/nuget/SEALNet-multi.nuspec.in)

## Using the .NET Binding

To use the .NET binding in a project:

1. Reference the Microsoft.Research.SEALNet NuGet package
2. Import the Microsoft.Research.SEAL namespace
3. Use the SEAL classes as needed

The NuGet package automatically handles the deployment of the appropriate native binary for the target platform.

## Creating the NuGet Package

The process for creating the NuGet package is documented in [dotnet/nuget/NUGET.md](https://github.com/microsoft/SEAL/blob/7a931d55/dotnet/nuget/NUGET.md)

 and involves:

1. Compiling both SEAL and SEAL_C projects with CMake
2. Building `dotnet/src/SEALNet.csproj`
3. Using the NuGet command line tool to create the package
4. Adding the NuGet package reference to .NET projects

```
nuget pack SEALNet.nuspec -properties Configuration=Release -Verbosity detailed -OutputDir Release
```

Sources: [dotnet/nuget/NUGET.md](https://github.com/microsoft/SEAL/blob/7a931d55/dotnet/nuget/NUGET.md)

## iOS and Android Support

For mobile platforms, the binding includes additional configurations:

### iOS

* Uses static libraries (`libsealc.a` and `libseal.a`) instead of dynamic libraries
* Requires special configuration in the MSBuild targets using the `NativeReference` element

### Android

* Supports both arm64-v8a (64-bit ARM) and x86_64 (64-bit Intel) architectures
* Uses the Android NDK's native library deployment system through the `AndroidNativeLibrary` element

Sources: [dotnet/nuget/SEALNet.targets L24-L33](https://github.com/microsoft/SEAL/blob/7a931d55/dotnet/nuget/SEALNet.targets#L24-L33)

 [dotnet/nuget/SEALNet.targets L34-L45](https://github.com/microsoft/SEAL/blob/7a931d55/dotnet/nuget/SEALNet.targets#L34-L45)

 [dotnet/nuget/SEALNet-multi.nuspec.in](https://github.com/microsoft/SEAL/blob/7a931d55/dotnet/nuget/SEALNet-multi.nuspec.in)

## Interoperation Flow

The following diagram illustrates the flow of a typical operation from .NET code through the binding layers to the native C++ code:

```mermaid
sequenceDiagram
  participant App
  participant API
  participant PInvoke
  participant C
  participant CPP

  App->API: Call method (e.g., evaluator.Add())
  API->PInvoke: Validate parameters
  PInvoke->C: Call P/Invoke method
  C->CPP: Call C export function
  CPP->C: Call C++ implementation
  C->PInvoke: Return result
  PInvoke->API: Return HRESULT
  API->App: Return result or throw exception
```

Sources: [dotnet/src/Evaluator.cs L157-L167](https://github.com/microsoft/SEAL/blob/7a931d55/dotnet/src/Evaluator.cs#L157-L167)

 [native/src/seal/c/evaluator.cpp L82-L106](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/c/evaluator.cpp#L82-L106)

 [dotnet/src/NativeMethods.cs L82-L106](https://github.com/microsoft/SEAL/blob/7a931d55/dotnet/src/NativeMethods.cs#L82-L106)

This sequence demonstrates how a call to `evaluator.Add()` in .NET code passes through the various layers to execute the actual homomorphic addition operation in the native C++ code.

```

```