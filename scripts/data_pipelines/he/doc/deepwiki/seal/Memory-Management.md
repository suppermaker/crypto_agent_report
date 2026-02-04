# Memory Management

> **Relevant source files**
> * [NOTICE](https://github.com/microsoft/SEAL/blob/7a931d55/NOTICE)
> * [native/examples/4_bgv_basics.cpp](https://github.com/microsoft/SEAL/blob/7a931d55/native/examples/4_bgv_basics.cpp)
> * [native/examples/8_performance.cpp](https://github.com/microsoft/SEAL/blob/7a931d55/native/examples/8_performance.cpp)
> * [native/src/seal/c/modulus.h](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/c/modulus.h)
> * [native/src/seal/memorymanager.h](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/memorymanager.h)
> * [native/src/seal/util/common.h](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/common.h)
> * [native/src/seal/util/pointer.h](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/pointer.h)
> * [native/tests/seal/util/common.cpp](https://github.com/microsoft/SEAL/blob/7a931d55/native/tests/seal/util/common.cpp)

This document provides detailed information about the memory management system in Microsoft SEAL library. Memory management is a critical aspect of SEAL as homomorphic encryption operations involve frequent allocation and deallocation of large memory blocks that can significantly impact performance. The SEAL memory management system provides efficient memory allocation strategies through memory pools, handles, profiles, and custom smart pointers.

## Overview of Memory Management in SEAL

The SEAL memory management system is designed around the concept of memory pools that pre-allocate memory in blocks and efficiently reuse it to avoid frequent system allocations and deallocations. The system consists of several key components:

```mermaid
flowchart TD

A["MemoryPoolHandle"]
B["MemoryPool"]
C["MemoryPoolItem"]
D["MemoryManager"]
E["MMProf"]
F1["MMProfGlobal"]
F2["MMProfNew"]
F3["MMProfFixed"]
F4["MMProfThreadLocal"]
G["Smart Pointers"]
H1["Pointer"]
H2["ConstPointer"]

    A --> B
    B --> C
    D --> E
    E --> F1
    E --> F2
    E --> F3
    E --> F4
    G --> H1
    G --> H2
    A --> D
    D --> A
    H1 --> A
    H2 --> A
```

The diagram above illustrates the relationship between the major components of SEAL's memory management system. Each component plays a specific role in enabling efficient memory usage throughout the library.

Sources: [native/src/seal/memorymanager.h L1-L550](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/memorymanager.h#L1-L550)

 [native/src/seal/util/pointer.h L1-L526](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/pointer.h#L1-L526)

## Memory Pools and Handles

### Memory Pool

The memory pool is the fundamental allocation mechanism in SEAL. It pre-allocates memory in chunks and manages these chunks for reuse. There are two main types of memory pools:

1. **Thread-safe memory pools (`MemoryPoolMT`)**: These are used in multi-threaded applications to ensure safe concurrent access.
2. **Thread-unsafe memory pools (`MemoryPoolST`)**: These provide better performance in single-threaded scenarios.

### MemoryPoolHandle

`MemoryPoolHandle` manages a shared pointer to a memory pool. It provides a convenient interface to interact with memory pools and ensures proper lifetime management of the pools.

```mermaid
classDiagram
    class MemoryPoolHandle {
        -std::shared_ptr pool_
        +MemoryPoolHandle()
        +MemoryPoolHandle(std::shared_ptr)
        +static Global() : MemoryPoolHandle
        +static ThreadLocal() : MemoryPoolHandle
        +static New(bool) : MemoryPoolHandle
        +pool_count() : size_t
        +alloc_byte_count() : size_t
        +use_count() : long
    }
```

Key features of `MemoryPoolHandle`:

1. **Initialization**: A handle can be initialized to point to the global memory pool, a thread-local memory pool, or a new memory pool.

```
// Get a handle to the global memory pool
auto handle = MemoryPoolHandle::Global();

// Create a new memory pool
auto handle = MemoryPoolHandle::New();

// Get a handle to the thread-local memory pool
auto handle = MemoryPoolHandle::ThreadLocal();
```
2. **Lifetime Management**: As long as a `MemoryPoolHandle` pointing to a memory pool exists, the memory pool stays alive.
3. **Statistics**: `MemoryPoolHandle` provides methods to query memory pool statistics, such as the number of allocated memory blocks and their total size.

```
// Get the total size of allocated memory
std::size_t allocated_size = handle.alloc_byte_count();

// Get the number of different allocation sizes
std::size_t count = handle.pool_count();
```

Sources: [native/src/seal/memorymanager.h L71-L240](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/memorymanager.h#L71-L240)

## Memory Manager Profiles

Memory manager profiles (`MMProf`) encapsulate different strategies for selecting memory pools for allocation. These profiles allow customization of memory allocation behavior based on application requirements.

```mermaid
classDiagram
    class MMProf {
        +get_pool(mm_prof_opt_t) : MemoryPoolHandle
    }
    class MMProfGlobal {
        +get_pool(mm_prof_opt_t) : MemoryPoolHandle
    }
    class MMProfNew {
        +get_pool(mm_prof_opt_t) : MemoryPoolHandle
    }
    class MMProfFixed {
        -MemoryPoolHandle pool_
        +get_pool(mm_prof_opt_t) : MemoryPoolHandle
    }
    class MMProfThreadLocal {
        +get_pool(mm_prof_opt_t) : MemoryPoolHandle
    }
    MMProf -- MMProfGlobal
    MMProf -- MMProfNew
    MMProf -- MMProfFixed
    MMProf -- MMProfThreadLocal
```

SEAL provides four built-in memory manager profiles:

1. **MMProfGlobal**: Always returns a `MemoryPoolHandle` pointing to the global memory pool. This is the default profile.
2. **MMProfNew**: Always returns a `MemoryPoolHandle` pointing to a new thread-safe memory pool. This profile should be used with caution as it doesn't reuse memory pools.
3. **MMProfFixed**: Always returns a `MemoryPoolHandle` pointing to a specific memory pool provided during construction.
4. **MMProfThreadLocal**: Always returns a `MemoryPoolHandle` pointing to the thread-local memory pool. This is useful in highly multi-threaded applications to avoid contention but requires careful management as allocated memory is released when the thread exits.

Sources: [native/src/seal/memorymanager.h L249-L425](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/memorymanager.h#L249-L425)

## The MemoryManager Class

The `MemoryManager` class provides static methods to manage memory manager profiles and obtain memory pools according to the current profile.

```mermaid
classDiagram
    class MemoryManager {
        -static std::unique_ptr& GetMMProf()
        +static std::unique_ptr SwitchProfile(MMProf*)
        +static std::unique_ptr SwitchProfile(std::unique_ptr)
        +static MemoryPoolHandle GetPool(mm_prof_opt_t)
        +static MemoryPoolHandle GetPool()
    }
```

Key features:

1. **Profile Switching**: The `SwitchProfile` method allows changing the current memory manager profile.

```
// Switch to a new memory manager profile
auto old_profile = MemoryManager::SwitchProfile(std::make_unique<MMProfNew>());
```
2. **Memory Pool Allocation**: The `GetPool` method returns a `MemoryPoolHandle` according to the current memory manager profile and provided options.

```
// Get a memory pool according to the current profile
auto handle = MemoryManager::GetPool();

// Override the profile behavior and force a new pool
auto handle = MemoryManager::GetPool(mm_prof_opt::mm_force_new);
```
3. **Profile Options**: The `mm_prof_opt_t` parameter in `GetPool` can be used to override the current profile's behavior:

* `mm_force_global`: Force using the global memory pool
* `mm_force_new`: Force creating a new memory pool
* `mm_force_thread_local`: Force using the thread-local memory pool

Sources: [native/src/seal/memorymanager.h L427-L550](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/memorymanager.h#L427-L550)

## MMProfGuard for Scoped Profile Changes

SEAL provides a `MMProfGuard` class to make temporary profile changes safer and exception-safe. This class ensures that the profile is switched back to the original when the guard goes out of scope.

```
// Create a guard that switches to a new profile
MMProfGuard guard(std::make_unique<MMProfNew>());

// Use the new profile for memory allocations
auto handle = MemoryManager::GetPool();

// When guard goes out of scope, the original profile is restored
```

This is particularly useful when a specific function or scope needs a different memory allocation strategy without affecting the rest of the application.

Sources: [native/src/seal/memorymanager.h L551-L793](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/memorymanager.h#L551-L793)

## Smart Pointers in SEAL

SEAL implements its own custom smart pointers to integrate with its memory management system. These smart pointers (`Pointer<T>` and `ConstPointer<T>`) manage memory allocations from memory pools.

```mermaid
classDiagram
    class Pointer {
        -T* data_
        -MemoryPoolHead* head_
        -MemoryPoolItem* item_
        -bool alias_
        +Pointer()
        +Pointer(Pointer&&)
        +~Pointer()
        +release() : void
        +acquire(Pointer&) : void
        +is_set() : bool
        +get() : T
        +static Owning(T*) : Pointer
        +static Aliasing(T*) : Pointer
    }
    class ConstPointer {
        -T* data_
        -MemoryPoolHead* head_
        -MemoryPoolItem* item_
        -bool alias_
        +ConstPointer()
        +ConstPointer(Pointer&&)
        +ConstPointer(ConstPointer&&)
        +~ConstPointer()
        +release() : void
        +acquire(Pointer&) : void
        +acquire(ConstPointer&) : void
        +is_set() : bool
        +get() : const T
        +static Owning(T*) : ConstPointer
        +static Aliasing(const T*) : ConstPointer
    }
```

Key features:

1. **Memory Pool Integration**: These pointers can allocate memory from memory pools and automatically return it when they are destroyed.
2. **Move Semantics**: They support move semantics but not copy semantics, ensuring clear ownership of memory.
3. **Specialized Implementations**: They have specialized implementations for `seal_byte` to optimize byte data operations.
4. **Aliasing Support**: They can create non-owning "aliases" to memory that's managed elsewhere.
5. **Type Conversion**: They support type conversion (e.g., from `Pointer<seal_byte>` to `Pointer<T>`) with appropriate constructor and acquire methods.

Sources: [native/src/seal/util/pointer.h L18-L526](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/pointer.h#L18-L526)

## Memory Management Best Practices

When using SEAL, the following best practices for memory management can help optimize performance:

1. **Use Appropriate Memory Pool Handles**:

* For globally shared resources, use the global memory pool
* For thread-specific allocations in multi-threaded applications, use thread-local memory pools
* Avoid creating new memory pools unnecessarily
2. **Consider Memory Profile Selection**:

* Use `MMProfGlobal` (the default) for most applications
* Use `MMProfThreadLocal` for applications with high thread contention
* Use `MMProfFixed` when a specific pool should be used for all allocations
* Avoid `MMProfNew` except in special cases
3. **Use MMProfGuard for Temporary Profile Changes**:

* When a different profile is needed for a specific scope, use `MMProfGuard` to ensure proper restoration
4. **Understand Memory Pool Lifetime**:

* Remember that memory pools are kept alive as long as a handle to them exists
* Classes like `Evaluator` and `Ciphertext` keep their own handles to ensure memory availability
5. **Pre-allocate When Possible**:

* Some operations like multiplication can increase ciphertext size, so pre-allocate sufficient memory when possible

Sources: [native/examples/4_bgv_basics.cpp L1-L215](https://github.com/microsoft/SEAL/blob/7a931d55/native/examples/4_bgv_basics.cpp#L1-L215)

 [native/examples/8_performance.cpp L137-L201](https://github.com/microsoft/SEAL/blob/7a931d55/native/examples/8_performance.cpp#L137-L201)

## Performance Considerations

Memory allocation can significantly impact the performance of homomorphic encryption operations. Here are some performance considerations:

1. **Thread Contention**: In heavily multi-threaded applications, allocating from a shared memory pool can lead to contention. Thread-local pools can help mitigate this issue.
2. **Allocation Size**: Memory pools optimize for specific allocation sizes. Understanding the allocation patterns of your application can help select appropriate memory management strategies.
3. **Relinearization and Memory Usage**: Operations like relinearization can benefit from properly pre-allocated memory to avoid reallocations during computation.
4. **Memory Clearing**: When handling sensitive data, consider using memory pools that clear memory upon deallocation (by passing `true` to `MemoryPoolHandle::New(true)`).
5. **Benchmarking**: The SEAL examples include benchmarking code that can help understand the memory allocation patterns and performance impacts of different operations.

```
// Example of pre-allocating memory for multiplication
encrypted1.reserve(3);  // Reserve space for size-3 ciphertext
evaluator.multiply_inplace(encrypted1, encrypted2);
```

Sources: [native/examples/8_performance.cpp L161-L191](https://github.com/microsoft/SEAL/blob/7a931d55/native/examples/8_performance.cpp#L161-L191)

 [native/examples/8_performance.cpp L813-L841](https://github.com/microsoft/SEAL/blob/7a931d55/native/examples/8_performance.cpp#L813-L841)

## Memory Management Diagrams

### Memory Allocation Flow

```mermaid
sequenceDiagram
  participant App
  participant MM
  participant MMProf
  participant MPH
  participant MP

  App->MM: GetPool()
  MM->MMProf: get_pool()
  MMProf->MPH: returns MemoryPoolHandle
  App->MPH: Use pool for allocation
  MPH->MP: Internal allocation request
  MP-->MPH: Returns memory
  MPH-->App: Returns pointer to memory
```

### Memory Pool Types and Relationships

```mermaid
flowchart TD

A["MemoryPool(Abstract Base)"]
B1["MemoryPoolMT(Thread-safe pool)"]
B2["MemoryPoolST(Thread-unsafe pool)"]
C["MemoryPoolHead"]
D["MemoryPoolItem"]
E["Memory Block"]
F["MemoryPoolHandle"]
G["MemoryManager"]
H["Current MMProf"]
I1["Pointer"]
I2["ConstPointer"]

    A --> B1
    A --> B2
    C --> D
    D --> E
    B1 --> C
    B2 --> C
    F --> A
    G --> H
    H --> F
    I1 --> F
    I2 --> F
```

Sources: [native/src/seal/memorymanager.h L1-L793](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/memorymanager.h#L1-L793)

 [native/src/seal/util/pointer.h L1-L526](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/pointer.h#L1-L526)