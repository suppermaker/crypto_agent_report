# Utilities

> **Relevant source files**
> * [src/core/include/utils/demangle.h](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/core/include/utils/demangle.h)
> * [src/core/include/utils/get-call-stack.h](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/core/include/utils/get-call-stack.h)
> * [src/core/lib/utils/demangle.cpp](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/core/lib/utils/demangle.cpp)
> * [src/core/lib/utils/get-call-stack.cpp](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/core/lib/utils/get-call-stack.cpp)

This page documents the utility functions and tools available in OpenFHE for debugging and development purposes. These utilities provide supporting functionality that helps developers understand code execution, troubleshoot issues, and simplify common tasks when working with the OpenFHE library.

## Overview of OpenFHE Utilities

OpenFHE includes several utility components that support the core functionality of the library. These utilities are primarily designed for debugging, error handling, and development support rather than for direct cryptographic operations.

```mermaid
flowchart TD

subgraph Utility_Components ["Utility Components"]
end

subgraph OpenFHE_Core_Library ["OpenFHE Core Library"]
end

Math["Mathematical Foundations"]
Utils["Utilities"]
HAL["Hardware Abstraction Layer"]
CallStack["Call Stack Tracing"]
Demangle["Symbol Demangling"]
MemoryUtils["Memory Management"]
SerializationUtils["Serialization Support"]
PRNGUtils["PRNG Utilities"]
ErrorHandling["Exception Handling & Debugging"]

    Utils --> CallStack
    Utils --> Demangle
    Utils --> MemoryUtils
    Utils --> SerializationUtils
    Utils --> PRNGUtils
    CallStack --> ErrorHandling
    Demangle --> ErrorHandling
```

Sources: Architecture diagram from prompt

This page focuses on the debugging utilities currently available in the OpenFHE codebase, specifically the call stack tracing and symbol demangling functionality.

## Call Stack Utilities

OpenFHE provides functionality to retrieve and display the current call stack, which is particularly useful for debugging and exception handling. The call stack utilities help developers track the execution flow and understand where errors occur.

### Call Stack Retrieval

The `get_call_stack()` function returns a vector of strings representing the current call stack with function names in human-readable format (demangled).

```mermaid
sequenceDiagram
  participant App
  participant CallStack
  participant Backtrace
  participant Demangle

  App->CallStack: Call get_call_stack()
  CallStack->Backtrace: Get raw call stack addresses
  Backtrace-->CallStack: Return address array
  CallStack->Backtrace: Convert addresses to symbols
  Backtrace-->CallStack: Return mangled symbols
  CallStack->Demangle: Extract mangled name
  Demangle-->CallStack: Demangle symbol name
  CallStack-->App: Return readable name
```

Sources: [src/core/include/utils/get-call-stack.h](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/core/include/utils/get-call-stack.h)

 [src/core/lib/utils/get-call-stack.cpp](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/core/lib/utils/get-call-stack.cpp)

The `get_call_stack()` function is platform-dependent and currently only fully implemented for Linux/GCC environments. On other platforms, it returns an empty vector.

Key implementation details:

* Uses the `backtrace()` and `backtrace_symbols()` functions from `<execinfo.h>` to retrieve the call stack
* Extracts mangled function names from the symbol strings
* Demangled names are returned, providing human-readable function signatures
* Implementation is designed to be safe to use in exception handling (marked `noexcept`)

Function signature:

```
std::vector<std::string> get_call_stack() noexcept;
```

Sources: [src/core/include/utils/get-call-stack.h

42](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/core/include/utils/get-call-stack.h#L42-L42)

## Symbol Demangling

C++ compilers mangle function names to support function overloading and other language features. The resulting symbols can be difficult to read, especially in error messages or debugging output. OpenFHE provides a utility function to convert these mangled names to human-readable form.

### The Demangling Process

```

```

Sources: [src/core/include/utils/demangle.h](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/core/include/utils/demangle.h)

 [src/core/lib/utils/demangle.cpp](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/core/lib/utils/demangle.cpp)

The `demangle()` function takes a mangled C++ symbol and returns its demangled (human-readable) form:

```
std::string demangle(const char* name) noexcept;
```

Implementation details:

* Uses `__cxa_demangle` from the C++ ABI on GCC/Clang platforms
* Handles memory management for the demangled result
* Gracefully falls back to returning the original name if demangling fails or is unsupported
* Marked as `noexcept` to be safely usable in exception handling contexts

Sources: [src/core/lib/utils/demangle.cpp L37-L59](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/core/lib/utils/demangle.cpp#L37-L59)

## Usage Example

The following example demonstrates how these utilities might be used in error handling or debugging:

```
// Example usage in an exception handler
try {
    // Some OpenFHE operations
} catch (const std::exception& e) {
    std::cerr << "Error: " << e.what() << std::endl;
    std::cerr << "Call stack:" << std::endl;
    
    // Get call stack at the point of exception
    std::vector<std::string> callStack = get_call_stack();
    
    // Print the call stack (already demangled)
    for (size_t i = 0; i < callStack.size(); ++i) {
        std::cerr << i << ": " << callStack[i] << std::endl;
    }
}
```

This pattern helps in pinpointing where errors occur during development and debugging.

## Implementation Details

### Call Stack Retrieval Implementation

The call stack utility uses platform-specific APIs to retrieve the call stack information:

1. On Linux with GCC/Clang:

* Uses `backtrace()` to get the raw call stack addresses
* Uses `backtrace_symbols()` to convert addresses to symbol names
* Parses the symbol strings to extract the mangled function names
* Demangled each function name using the `demangle()` utility
2. On other platforms:

* Returns an empty vector (functionality is limited)

```
MAX_BACKTRACE_ADDRESSES = 512  // Maximum depth of call stack to capture
```

Sources: [src/core/lib/utils/get-call-stack.cpp

43](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/core/lib/utils/get-call-stack.cpp#L43-L43)

 [src/core/lib/utils/get-call-stack.cpp L59-L92](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/core/lib/utils/get-call-stack.cpp#L59-L92)

### Symbol Demangling Implementation

The symbol demangling utility provides different implementations based on the platform:

1. On GCC/Clang platforms:

* Uses `__cxa_demangle` from `<cxxabi.h>` to demangle symbols
* Handles memory allocation and deallocation for the demangled name
* Returns a fallback message if demangling fails
2. On other platforms:

* Simply returns the original mangled name

Sources: [src/core/lib/utils/demangle.cpp L34-L64](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/core/lib/utils/demangle.cpp#L34-L64)

## Future Enhancements

Potential areas for utility expansion in OpenFHE include:

* Cross-platform call stack tracing
* Additional debugging helpers
* Performance profiling utilities
* Memory usage tracking and optimization tools

## Related Pages

For information about other core components of OpenFHE, see [Core Components](/openfheorg/openfhe-development/2-core-components).

For mathematical utilities supporting cryptographic operations, see [Mathematical Foundations](/openfheorg/openfhe-development/2.3-mathematical-foundations).