# Memory Management

> **Relevant source files**
> * [NOTICE](https://github.com/pfsongzw/SEAL/blob/c9c807c3/NOTICE)
> * [native/examples/4_bgv_basics.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/4_bgv_basics.cpp)
> * [native/examples/8_performance.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/8_performance.cpp)
> * [native/src/seal/c/modulus.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/c/modulus.cpp)
> * [native/src/seal/c/modulus.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/c/modulus.h)
> * [native/src/seal/evaluator.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/evaluator.cpp)
> * [native/src/seal/evaluator.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/evaluator.h)
> * [native/src/seal/memorymanager.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/memorymanager.h)
> * [native/src/seal/util/clang.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/clang.h)
> * [native/src/seal/util/common.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/common.h)
> * [native/src/seal/util/defines.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/defines.h)
> * [native/src/seal/util/gcc.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/gcc.h)
> * [native/src/seal/util/iterator.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/iterator.h)
> * [native/src/seal/util/msvc.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/msvc.h)
> * [native/src/seal/util/pointer.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/pointer.h)
> * [native/src/seal/util/uintarith.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/uintarith.cpp)

## Purpose and Scope

This document explains SEAL's custom memory management system, which provides memory pooling infrastructure to optimize the frequent dynamic allocations required by homomorphic encryption operations. The system includes memory pool handles, custom smart pointers, and memory manager profiles for controlling allocation strategies.

For information about using memory pools in specific operations, see [Evaluator - Homomorphic Operations](/pfsongzw/SEAL/4.3-evaluator-homomorphic-operations). For details on aligned memory allocation and compiler-specific configuration, see [Compiler and Platform Configuration](/pfsongzw/SEAL/6.4-compiler-and-platform-configuration).

---

## Architecture Overview

SEAL's memory management system is designed to minimize allocation overhead through memory pooling. Instead of allocating and deallocating memory for each operation, SEAL maintains pools of pre-allocated memory that can be reused. The system consists of four main components:

1. **MemoryPoolHandle**: A shared pointer wrapper that manages the lifetime of memory pools
2. **MemoryPool**: The actual pool implementation (thread-safe or thread-unsafe variants)
3. **Pointer<T>**: A custom smart pointer that returns memory to pools on destruction
4. **MemoryManager Profiles**: Strategies for selecting which memory pool to use

```mermaid
flowchart TD

subgraph Allocation_Layer ["Allocation Layer"]
end

subgraph Memory_Pool_Layer ["Memory Pool Layer"]
end

subgraph Memory_Management_Layer ["Memory Management Layer"]
end

subgraph User_Code ["User Code"]
end

UserFunc["User Function(e.g., Evaluator::multiply_inplace)"]
MPH["MemoryPoolHandlestd::shared_ptr wrapper"]
MM["MemoryManagerStatic profile manager"]
MMProf["MMProfget_pool(mm_prof_opt_t)"]
GlobalPool["util::MemoryPoolMTglobal_memory_pool"]
TLSPool["util::MemoryPoolMTtls_memory_pool"]
CustomPool["util::MemoryPoolMTUser-created pools"]
Pointer["PointerCustom smart pointer"]
PointerT["PointerType-safe wrapper"]
MPItem["MemoryPoolItemActual memory block"]

    UserFunc --> MM
    MM --> MMProf
    MMProf --> MPH
    MPH --> GlobalPool
    MPH --> TLSPool
    MPH --> CustomPool
    UserFunc --> Pointer
    Pointer --> GlobalPool
    Pointer --> MPItem
    PointerT --> Pointer
```

**Sources:** [native/src/seal/memorymanager.h L1-L500](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/memorymanager.h#L1-L500)

 [native/src/seal/util/pointer.h L1-L200](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/pointer.h#L1-L200)

---

## MemoryPoolHandle

The `MemoryPoolHandle` class is the primary interface for accessing memory pools. It wraps an `std::shared_ptr<util::MemoryPool>`, ensuring that memory pools remain alive as long as any handle references them.

### Creating Memory Pool Handles

```mermaid
flowchart TD

subgraph Returns ["Returns"]
end

subgraph Static_Factory_Methods ["Static Factory Methods"]
end

Global["MemoryPoolHandle::Global()"]
ThreadLocal["MemoryPoolHandle::ThreadLocal()"]
New["MemoryPoolHandle::New(clear_on_destruction)"]
GlobalPool["Handle toglobal_memory_pool"]
TLSPool["Handle totls_memory_pool"]
NewPool["Handle tonew MemoryPoolMT"]

    Global --> GlobalPool
    ThreadLocal --> TLSPool
    New --> NewPool
```

| Method | Description | Thread Safety | Use Case |
| --- | --- | --- | --- |
| `Global()` | Returns handle to global memory pool | Thread-safe (MT) | Default for all operations |
| `ThreadLocal()` | Returns handle to thread-local pool | Thread-safe (MT) | Reduce contention in multi-threaded apps |
| `New(clear_on_destruction)` | Creates new independent pool | Thread-safe (MT) | Isolated allocations or security (clear on destruction) |

**Key Properties:**

* **Reference-counted**: Pools stay alive while any `MemoryPoolHandle` exists
* **Copyable and movable**: Standard copy/move semantics
* **Uninitialized state**: Default-constructed handles are invalid until assigned

**Sources:** [native/src/seal/memorymanager.h L71-L240](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/memorymanager.h#L71-L240)

### Usage in API Functions

Most SEAL functions that require dynamic memory allocation accept an optional `MemoryPoolHandle` parameter with a default value of `MemoryManager::GetPool()`:

```
// From Evaluator::multiply_inplace
void multiply_inplace(
    Ciphertext &encrypted1, 
    const Ciphertext &encrypted2,
    MemoryPoolHandle pool = MemoryManager::GetPool()) const;
```

This design allows users to override the default memory allocation strategy on a per-call basis.

**Sources:** [native/src/seal/evaluator.h L214-L216](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/evaluator.h#L214-L216)

 [native/src/seal/evaluator.cpp L352-L393](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/evaluator.cpp#L352-L393)

---

## Memory Pool Types

SEAL provides three types of memory pools accessible through `MemoryPoolHandle`:

```mermaid
flowchart TD

subgraph Pool_Implementation ["Pool Implementation"]
end

subgraph Custom_Pools ["Custom Pools"]
end

subgraph Global_Pools ["Global Pools"]
end

Global["global_memory_poolutil::global_variablesShared across all threads"]
TLS["tls_memory_poolthread_localOne per thread"]
UserPool["User-created poolsMemoryPoolHandle::New()Isolated allocations"]
MemPoolMT["MemoryPoolMTThread-safe with mutex"]
MemPoolST["MemoryPoolSTThread-unsafe (legacy)"]
MPHead["MemoryPoolHeadManages items of same size"]
MPItem["MemoryPoolItemLinked list of blocks"]

    Global --> MemPoolMT
    TLS --> MemPoolMT
    UserPool --> MemPoolMT
    MemPoolMT --> MPHead
    MPHead --> MPItem
```

**Sources:** [native/src/seal/memorymanager.h L140-L163](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/memorymanager.h#L140-L163)

 [native/src/seal/util/globals.h L1-L100](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/globals.h#L1-L100)

### Global Memory Pool

* **Access:** `MemoryPoolHandle::Global()`
* **Lifetime:** Program duration (global `std::shared_ptr`)
* **Thread Safety:** Thread-safe (`MemoryPoolMT`)
* **Use Case:** Default for all SEAL operations

The global pool is defined in [native/src/seal/util/globals.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/globals.cpp)

 and initialized at program start.

### Thread-Local Memory Pool

* **Access:** `MemoryPoolHandle::ThreadLocal()`
* **Lifetime:** Thread duration (destroyed when thread exits)
* **Thread Safety:** Thread-safe implementation, but one pool per thread
* **Use Case:** High-contention scenarios with many concurrent threads
* **⚠️ Warning:** Memory allocated from thread-local pools cannot be shared across threads

**Sources:** [native/src/seal/memorymanager.h L145-L151](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/memorymanager.h#L145-L151)

### Custom Memory Pools

* **Access:** `MemoryPoolHandle::New(clear_on_destruction)`
* **Lifetime:** Controlled by `MemoryPoolHandle` reference count
* **Thread Safety:** Thread-safe (`MemoryPoolMT`)
* **Use Case:**
* Isolated allocations for debugging
* Security-sensitive data (use `clear_on_destruction = true` to zero memory on destruction)

**Sources:** [native/src/seal/memorymanager.h L160-L163](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/memorymanager.h#L160-L163)

---

## Pointer Smart Pointer System

SEAL implements a custom smart pointer class `Pointer<T>` that integrates with memory pools. Unlike `std::unique_ptr`, `Pointer<T>` returns memory to the pool on destruction rather than deallocating it.

### Pointer<seal_byte> Specialization

The base implementation works with raw bytes:

```mermaid
flowchart TD

subgraph Pool_Management ["Pool Management"]
end

subgraph Pointer_Lifecycle ["Pointer Lifecycle"]
end

Allocate["allocate_uint(count, pool)Returns Pointer"]
Construct["Pointer constructeddata_ = pool itemhead_ = pool headitem_ = pool item"]
Use["Use pointerget(), operator[]"]
Destroy["Pointer destroyedor release() called"]
Return["item returned to poolhead_->add(item_)"]
PoolHead["MemoryPoolHead"]

    Allocate --> Construct
    Construct --> Use
    Use --> Destroy
    Destroy --> Return
    Return --> PoolHead
    PoolHead --> Allocate
```

**Key Members:**

* `data_`: Raw pointer to the memory block
* `head_`: Pointer to `MemoryPoolHead` managing this item
* `item_`: Pointer to `MemoryPoolItem` containing the actual memory
* `alias_`: Boolean flag indicating if this is an aliasing (non-owning) pointer

**Sources:** [native/src/seal/util/pointer.h L18-L188](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/pointer.h#L18-L188)

### Pointer<T> Template

The generic template provides type-safe access with constructor/destructor calls:

```
// Allocates T[] with default construction
Pointer<T> ptr = allocate<T>(count, pool);

// Allocates T[] with custom constructor arguments
Pointer<T> ptr = allocate<T>(count, pool, arg1, arg2);

// Allocates T[] and copy-constructs from iterator
Pointer<T> ptr = allocate<T>(first, count, pool);
```

**Type Safety Features:**

* Calls constructors for non-trivially-constructible types
* Calls destructors for non-trivially-destructible types
* Type conversions only allowed from `Pointer<seal_byte>` via explicit construction

**Sources:** [native/src/seal/util/pointer.h L190-L500](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/pointer.h#L190-L500)

### Owning vs. Aliasing Pointers

```mermaid
flowchart TD

subgraph Aliasing_Pointer ["Aliasing Pointer"]
end

subgraph Owning_Pointer ["Owning Pointer"]
end

Alias["Pointer::Aliasing(ptr)alias_ = true"]
AliasDest["On destruction:No deallocation"]
Own["Pointer::Owning(ptr)alias_ = false"]
OwnDest["On destruction:Returns to pool ordelete[] if not pooled"]

    Alias --> AliasDest
    Own --> OwnDest
```

Aliasing pointers allow creating multiple `Pointer` instances that reference the same memory without ownership, useful for passing sub-ranges without triggering deallocation.

**Sources:** [native/src/seal/util/pointer.h L150-L158](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/pointer.h#L150-L158)

---

## Allocation Macros and Helper Functions

SEAL provides macros that combine allocation with iterator creation for cleaner code:

| Macro | Purpose | Returns |
| --- | --- | --- |
| `SEAL_ALLOCATE_GET_POLY_ITER` | Allocate polynomial array | `PolyIter` |
| `SEAL_ALLOCATE_ZERO_GET_POLY_ITER` | Allocate zero-initialized polynomial array | `PolyIter` |
| `SEAL_ALLOCATE_GET_RNS_ITER` | Allocate RNS polynomial | `RNSIter` |
| `SEAL_ALLOCATE_ZERO_GET_RNS_ITER` | Allocate zero-initialized RNS polynomial | `RNSIter` |
| `SEAL_ALLOCATE_GET_COEFF_ITER` | Allocate coefficient buffer | `CoeffIter` |
| `SEAL_ALLOCATE_ZERO_GET_COEFF_ITER` | Allocate zero-initialized coefficient buffer | `CoeffIter` |

**Example from Evaluator:**

```
// native/src/seal/evaluator.cpp:463
SEAL_ALLOCATE_GET_RNS_ITER(temp, coeff_count, base_Bsk_m_tilde_size, pool);
```

This expands to:

```
auto _seal_temp_alloc_LINE(seal::util::allocate_poly(coeff_count, base_Bsk_m_tilde_size, pool));
seal::util::RNSIter temp(_seal_temp_alloc_LINE.get(), coeff_count);
```

The macro hides the `Pointer` variable and only exposes the iterator, preventing accidental misuse of allocation sizes.

**Sources:** [native/src/seal/util/defines.h L228-L284](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/defines.h#L228-L284)

 [native/src/seal/evaluator.cpp L456-L566](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/evaluator.cpp#L456-L566)

### Core Allocation Functions

Located in [native/src/seal/util/mempool.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/mempool.cpp)

:

| Function | Purpose |
| --- | --- |
| `allocate<T>(count, pool)` | Allocate array of `T` with default construction |
| `allocate_uint(count, pool)` | Allocate `uint64_t` array |
| `allocate_poly(degree, size, pool)` | Allocate single RNS polynomial |
| `allocate_poly_array(count, degree, size, pool)` | Allocate array of RNS polynomials |
| `allocate_zero_poly(degree, size, pool)` | Allocate zero-initialized RNS polynomial |
| `allocate_zero_poly_array(count, degree, size, pool)` | Allocate zero-initialized polynomial array |

**Sources:** [native/src/seal/util/mempool.h L1-L300](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/mempool.h#L1-L300)

---

## Memory Manager Profiles

The `MemoryManager` class uses a profile-based system to determine which memory pool to use. Profiles implement the `MMProf` interface:

```mermaid
flowchart TD

subgraph MemoryManager ["MemoryManager"]
end

subgraph MMProf_Hierarchy ["MMProf Hierarchy"]
end

MMProf["MMProf(pure virtual)get_pool(mm_prof_opt_t)"]
Global["MMProfGlobalAlways returnsGlobal pool"]
New["MMProfNewAlways returnsNew pool"]
Fixed["MMProfFixedReturns storedMemoryPoolHandle"]
ThreadLocal["MMProfThreadLocalReturns thread-local pool"]
GetPool["MemoryManager::GetPool(mm_prof_opt_t)Calls current profile"]
SwitchProfile["MemoryManager::SwitchProfile(MMProf*)Changes active profile"]

    MMProf --> Global
    MMProf --> New
    MMProf --> Fixed
    MMProf --> ThreadLocal
    GetPool --> MMProf
    SwitchProfile --> MMProf
```

**Sources:** [native/src/seal/memorymanager.h L257-L425](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/memorymanager.h#L257-L425)

### Profile Types

| Profile | Behavior | Use Case |
| --- | --- | --- |
| `MMProfGlobal` | Always returns global pool | Default (best for most applications) |
| `MMProfThreadLocal` | Returns thread-local pool | High thread contention scenarios |
| `MMProfFixed` | Returns user-specified pool | Testing, debugging, custom allocation strategies |
| `MMProfNew` | Creates new pool each time | No memory reuse (rarely useful) |

### Profile Override Options

The `mm_prof_opt_t` enum allows temporary profile overrides:

```
enum mm_prof_opt : mm_prof_opt_t
{
    mm_default = 0x0,           // Use current profile
    mm_force_global = 0x1,      // Force global pool
    mm_force_new = 0x2,         // Force new pool
    mm_force_thread_local = 0x4 // Force thread-local pool
};
```

**Example:**

```
// Override current profile to force global pool
auto pool = MemoryManager::GetPool(mm_force_global);
```

**Sources:** [native/src/seal/memorymanager.h L249-L255](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/memorymanager.h#L249-L255)

### Switching Profiles

```
// Set global profile (default)
MemoryManager::SwitchProfile(new MMProfGlobal());

// Set thread-local profile for high concurrency
MemoryManager::SwitchProfile(new MMProfThreadLocal());

// Set fixed profile for debugging
auto debug_pool = MemoryPoolHandle::New();
MemoryManager::SwitchProfile(new MMProfFixed(debug_pool));
```

The previous profile is returned as a `unique_ptr`, allowing restoration:

```
auto old_prof = MemoryManager::SwitchProfile(new MMProfThreadLocal());
// ... do work with thread-local pools ...
MemoryManager::SwitchProfile(old_prof.release());
```

**Sources:** [native/src/seal/memorymanager.h L446-L452](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/memorymanager.h#L446-L452)

---

## Thread Safety Considerations

### MemoryPoolMT Implementation

The thread-safe `MemoryPoolMT` class uses mutexes to protect internal data structures:

```mermaid
flowchart TD

subgraph Thread_3 ["Thread 3"]
end

subgraph Thread_2 ["Thread 2"]
end

subgraph Thread_1 ["Thread 1"]
end

subgraph MemoryPoolMT_Internals ["MemoryPoolMT Internals"]
end

Mutex["std::mutex pools_locker_"]
PoolMap["std::unordered_mapalloc_byte_count -> MemoryPoolHead"]
T1["Allocate 1024 bytes"]
T2["Allocate 2048 bytes"]
T3["Return 1024 bytes"]

    T1 --> Mutex
    T2 --> Mutex
    T3 --> Mutex
    Mutex --> PoolMap
```

**Thread Safety Guarantees:**

* ✅ Multiple threads can safely allocate from the same `MemoryPoolMT`
* ✅ `MemoryPoolHandle` is copyable across threads (shared ownership)
* ✅ `Pointer<T>` can be moved between threads safely
* ⚠️ Thread-local pools cannot be shared across threads
* ❌ `MemoryPoolST` (thread-unsafe) is not safe for concurrent access

**Sources:** [native/src/seal/util/mempool.h L100-L400](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/mempool.h#L100-L400)

### Performance Impact of Thread Contention

In highly multi-threaded applications, contention on the global memory pool's mutex can become a bottleneck. Thread-local pools eliminate this contention:

| Scenario | Recommended Pool | Reason |
| --- | --- | --- |
| Single-threaded | Global pool | No contention overhead |
| Moderate parallelism (2-8 threads) | Global pool | Contention acceptable, simpler memory management |
| High parallelism (16+ threads) | Thread-local pools | Eliminates mutex contention |
| Mixed workload | Per-operation custom pools | Fine-grained control |

**Example from performance test:**

```
// native/examples/8_performance.cpp shows allocation patterns
Ciphertext encrypted(context);  // Uses default global pool
encryptor.encrypt(plain, encrypted);  // Internal allocations use global pool
```

**Sources:** [native/examples/8_performance.cpp L144-L148](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/8_performance.cpp#L144-L148)

 [native/src/seal/memorymanager.h L35-L43](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/memorymanager.h#L35-L43)

---

## Platform-Specific Memory Allocation

SEAL provides platform-specific optimized memory allocation through compiler-detected macros:

### Aligned Allocation

When `SEAL_USE_ALIGNED_ALLOC` is defined, SEAL uses 64-byte aligned allocations for better cache performance:

**MSVC:**

```
#define SEAL_MALLOC(size) static_cast<seal_byte *>(_aligned_malloc((size), 64))
#define SEAL_FREE(ptr) _aligned_free(ptr)
```

**GCC/Clang:**

```
#define SEAL_MALLOC(size) \
    static_cast<seal_byte *>((((size)&63) == 0) ? ::aligned_alloc(64, (size)) : std::malloc((size)))
#define SEAL_FREE(ptr) std::free(ptr)
```

**Fallback:**

```
#define SEAL_MALLOC(size) (new seal_byte[size])
#define SEAL_FREE(ptr) (delete[] ptr)
```

These macros are used internally by memory pools when acquiring memory from the system.

**Sources:** [native/src/seal/util/defines.h L167-L179](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/defines.h#L167-L179)

 [native/src/seal/util/msvc.h L55-L58](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/msvc.h#L55-L58)

 [native/src/seal/util/gcc.h L22-L27](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/gcc.h#L22-L27)

 [native/src/seal/util/clang.h L16-L21](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/clang.h#L16-L21)

---

## Memory Pool Inspection

`MemoryPoolHandle` provides methods for inspecting pool state:

| Method | Returns | Description |
| --- | --- | --- |
| `pool_count()` | `size_t` | Number of different allocation sizes in the pool |
| `alloc_byte_count()` | `size_t` | Total bytes currently allocated by the pool |
| `use_count()` | `long` | Number of `MemoryPoolHandle` objects sharing this pool |

**Example usage:**

```
auto pool = MemoryPoolHandle::Global();
cout << "Pool has " << pool.pool_count() << " different sizes\n";
cout << "Total allocated: " << pool.alloc_byte_count() << " bytes\n";
cout << "Reference count: " << pool.use_count() << "\n";
```

These are useful for debugging memory usage patterns and detecting memory leaks (reference count should eventually decrease).

**Sources:** [native/src/seal/memorymanager.h L188-L210](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/memorymanager.h#L188-L210)

---

## Usage Patterns and Best Practices

### Pattern 1: Default Global Pool

Most applications should use the default global pool:

```
Evaluator evaluator(context);
Ciphertext result;

// Uses default global pool
evaluator.multiply_inplace(encrypted1, encrypted2);
```

**Sources:** [native/src/seal/evaluator.cpp L352-L393](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/evaluator.cpp#L352-L393)

### Pattern 2: Explicit Pool for Heavy Operations

For operations that allocate significant memory, explicitly pass a pool:

```
auto pool = MemoryPoolHandle::New();

// Heavy computation with isolated pool
evaluator.multiply_inplace(encrypted1, encrypted2, pool);
evaluator.relinearize_inplace(encrypted1, relin_keys, pool);

// Pool automatically releases memory when 'pool' goes out of scope
```

### Pattern 3: Thread-Local Pools for Parallel Computation

```
// In main thread: switch to thread-local profile
MemoryManager::SwitchProfile(new MMProfThreadLocal());

// Each thread gets its own pool automatically
#pragma omp parallel for
for (int i = 0; i < num_computations; i++) {
    Ciphertext result;
    evaluator.multiply_inplace(inputs[i], encrypted2);  // No contention
}
```

### Pattern 4: Secure Memory Clearing

For sensitive cryptographic operations:

```
// Create pool that zeros memory on destruction
auto secure_pool = MemoryPoolHandle::New(true);  // clear_on_destruction = true

// Use for key generation or sensitive operations
KeyGenerator keygen(context);
keygen.create_secret_key();  // Internal allocations

// Memory automatically zeroed when secure_pool is destroyed
```

**Sources:** [native/src/seal/memorymanager.h L160-L163](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/memorymanager.h#L160-L163)

### Pattern 5: Allocation with Iterators

The recommended pattern for internal SEAL operations:

```
// From evaluator.cpp:463
SEAL_ALLOCATE_GET_RNS_ITER(temp, coeff_count, base_Bsk_m_tilde_size, pool);

// Use temp as RNSIter
rns_tool->fastbconv_m_tilde(input, temp, pool);
```

This pattern:

* Hides the `Pointer` variable to prevent size mismatches
* Automatically returns memory to pool when scope exits
* Provides type-safe iterator access

**Sources:** [native/src/seal/evaluator.cpp L463-L469](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/evaluator.cpp#L463-L469)

---

## Performance Considerations

### Memory Pool Effectiveness

Memory pools are most effective when:

* **Allocation sizes are repeated**: Pools maintain free lists per size
* **Allocations are short-lived**: Quick return-and-reuse cycle
* **Allocation frequency is high**: Amortizes pool overhead

For SEAL, polynomial operations have predictable sizes based on:

* `poly_modulus_degree`: Determines coefficient array size
* `coeff_modulus_size`: Determines RNS component count
* Ciphertext size: Usually 2 or 3 polynomials

```mermaid
flowchart TD

subgraph Memory_Pool ["Memory Pool"]
end

subgraph Typical_SEAL_Operation ["Typical SEAL Operation"]
end

A["MultiplyAllocates 3 temppolynomials"]
B["AddNo allocation"]
C["RelinearizeAllocates 2 temppolynomials"]
Pool["Pool maintainsSize N: 10 free blocksSize 2N: 5 free blocksSize 3N: 3 free blocks"]

    A --> Pool
    Pool --> A
    C --> Pool
    Pool --> C
```

**Sources:** [native/src/seal/evaluator.cpp L395-L567](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/evaluator.cpp#L395-L567)

### Memory Pool Overhead

Each memory pool maintains:

* A hash map from allocation size to `MemoryPoolHead`
* Per-size free lists of `MemoryPoolItem` objects
* Mutex for thread-safe access (MT variant)

**Typical overhead:** ~32-64 bytes per unique allocation size

### Allocation Size Alignment

SEAL's allocation functions automatically round sizes to 64-byte boundaries when aligned allocation is enabled:

```
// Requested: 1000 bytes
// Allocated: 1024 bytes (next multiple of 64)
```

This reduces pool fragmentation and improves cache performance.

**Sources:** [native/src/seal/util/defines.h L167-L179](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/defines.h#L167-L179)

---

## Common Issues and Solutions

| Issue | Symptom | Solution |
| --- | --- | --- |
| **Uninitialized MemoryPoolHandle** | `std::logic_error`: "pool not initialized" | Always initialize with `Global()`, `ThreadLocal()`, or `New()` |
| **Cross-thread pool access** | Crash or corruption | Don't pass thread-local pools between threads |
| **Memory not released** | Growing `alloc_byte_count()` | Ensure `Pointer` objects are properly destroyed |
| **Pool contention** | Poor scaling with threads | Switch to thread-local profile with `MMProfThreadLocal` |
| **Mixed pool types** | Unexpected allocation behavior | Be consistent with pool choice within an operation |

**Sources:** [native/src/seal/memorymanager.h L171-L177](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/memorymanager.h#L171-L177)