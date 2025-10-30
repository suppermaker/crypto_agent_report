# Storage Utilities

> **Relevant source files**
> * [contracts/mocks/StorageSlotMock.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/mocks/StorageSlotMock.sol)
> * [contracts/mocks/TransientSlotMock.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/mocks/TransientSlotMock.sol)
> * [contracts/utils/README.adoc](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/utils/README.adoc)
> * [contracts/utils/StorageSlot.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/utils/StorageSlot.sol)
> * [docs/modules/ROOT/pages/utilities.adoc](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/docs/modules/ROOT/pages/utilities.adoc)
> * [scripts/generate/run.js](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/scripts/generate/run.js)
> * [scripts/generate/templates/StorageSlot.js](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/scripts/generate/templates/StorageSlot.js)
> * [scripts/generate/templates/StorageSlotMock.js](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/scripts/generate/templates/StorageSlotMock.js)
> * [scripts/helpers.js](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/scripts/helpers.js)
> * [test/utils/StorageSlot.test.js](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/test/utils/StorageSlot.test.js)

This document covers the storage utilities provided by OpenZeppelin Contracts, which enable developers to safely manage contract storage, particularly in upgradeable contracts. These utilities help prevent storage conflicts and enable precise control over storage slots. For information about proxy patterns that frequently use these utilities, see [Proxy Patterns](/OpenZeppelin/openzeppelin-contracts/5-proxy-patterns).

## Why Storage Utilities Matter

In Ethereum, contract storage is organized in 32-byte slots. When working with upgradeable contracts, maintaining storage compatibility across upgrades is critical to avoid data corruption. The OpenZeppelin storage utilities provide tools to work with storage in a safer, more controlled manner.

Sources: [contracts/utils/README.adoc L1-L46](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/utils/README.adoc#L1-L46)

 [docs/modules/ROOT/pages/utilities.adoc L303-L307](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/docs/modules/ROOT/pages/utilities.adoc#L303-L307)

## Key Storage Utilities

OpenZeppelin provides three main storage utility libraries:

| Library | Purpose |
| --- | --- |
| `StorageSlot` | Read and write primitive types to specific storage slots |
| `TransientSlot` | Work with transient storage (EIP-1153) |
| `SlotDerivation` | Compute storage slots, particularly for ERC-7201 namespaced storage |

### Storage Utility Architecture

```mermaid
flowchart TD

StorageSlot["StorageSlot Library"]
TransientSlot["TransientSlot Library"]
SlotDerivation["SlotDerivation Library"]
UUPS["UUPS Proxies"]
Transparent["Transparent Proxies"]
Beacon["Beacon Proxies"]
ReentrancyGuard["ReentrancyGuard"]
ReentrancyGuardTransient["ReentrancyGuardTransient"]

StorageSlot --> UUPS
StorageSlot --> Transparent
StorageSlot --> Beacon
TransientSlot --> ReentrancyGuardTransient

subgraph subGraph2 ["Security Utilities"]
    ReentrancyGuard
    ReentrancyGuardTransient
end

subgraph subGraph1 ["Proxy Patterns"]
    UUPS
    Transparent
    Beacon
end

subgraph subGraph0 ["Storage Utilities"]
    StorageSlot
    TransientSlot
    SlotDerivation
    SlotDerivation --> StorageSlot
end
```

Sources: [contracts/utils/README.adoc L17-L47](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/utils/README.adoc#L17-L47)

 [docs/modules/ROOT/pages/utilities.adoc L303-L341](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/docs/modules/ROOT/pages/utilities.adoc#L303-L341)

## StorageSlot Library

The `StorageSlot` library provides a type-safe way to read from and write to specific storage slots without using inline assembly directly. This is particularly useful for implementing upgradeable contracts and maintaining compatibility with standards that define specific storage slots (like ERC-1967).

### Available Slot Types

```mermaid
classDiagram
    class StorageSlot {
        +getAddressSlot(bytes32) : AddressSlot
        +getBooleanSlot(bytes32) : BooleanSlot
        +getBytes32Slot(bytes32) : Bytes32Slot
        +getUint256Slot(bytes32) : Uint256Slot
        +getInt256Slot(bytes32) : Int256Slot
        +getStringSlot(bytes32) : StringSlot
        +getBytesSlot(bytes32) : BytesSlot
        +getStringSlot(string storage) : StringSlot
        +getBytesSlot(bytes storage) : BytesSlot
    }
    class AddressSlot {
        address value
    }
    class BooleanSlot {
        bool value
    }
    class Bytes32Slot {
        bytes32 value
    }
    class Uint256Slot {
        uint256 value
    }
    class Int256Slot {
        int256 value
    }
    class StringSlot {
        string value
    }
    class BytesSlot {
        bytes value
    }
    StorageSlot ..> AddressSlot : "returns"
    StorageSlot ..> BooleanSlot : "returns"
    StorageSlot ..> Bytes32Slot : "returns"
    StorageSlot ..> Uint256Slot : "returns"
    StorageSlot ..> Int256Slot : "returns"
    StorageSlot ..> StringSlot : "returns"
    StorageSlot ..> BytesSlot : "returns"
```

Sources: [contracts/utils/StorageSlot.sol L35-L57](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/utils/StorageSlot.sol#L35-L57)

### Using StorageSlot

The `StorageSlot` library exposes getter functions that return storage slot references for different types. Each slot has a `.value` property that can be read from or written to:

1. Define a storage slot (typically as a constant)
2. Use the appropriate getter function based on the type
3. Access or modify the `value` property of the returned slot

Here's a typical pattern for an implementation slot in an upgradeable proxy:

```javascript
bytes32 internal constant _IMPLEMENTATION_SLOT = 0x360894a13ba1a3210667c828492db98dca3e2076cc3735a920a3ca505d382bbc;

function _getImplementation() internal view returns (address) {
    return StorageSlot.getAddressSlot(_IMPLEMENTATION_SLOT).value;
}

function _setImplementation(address newImplementation) internal {
    require(newImplementation.code.length > 0);
    StorageSlot.getAddressSlot(_IMPLEMENTATION_SLOT).value = newImplementation;
}
```

Sources: [contracts/utils/StorageSlot.sol L16-L30](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/utils/StorageSlot.sol#L16-L30)

 [contracts/utils/StorageSlot.sol L66-L97](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/utils/StorageSlot.sol#L66-L97)

### Storage Flow with StorageSlot

```mermaid
sequenceDiagram
  participant Smart Contract
  participant StorageSlot Library
  participant EVM Storage

  Smart Contract->>StorageSlot Library: "getAddressSlot(_IMPLEMENTATION_SLOT)"
  StorageSlot Library-->>Smart Contract: "AddressSlot reference"
  Smart Contract->>EVM Storage: "Read AddressSlot.value"
  EVM Storage-->>Smart Contract: "Address value from storage"
  Smart Contract->>StorageSlot Library: "getAddressSlot(_IMPLEMENTATION_SLOT)"
  StorageSlot Library-->>Smart Contract: "AddressSlot reference"
  Smart Contract->>EVM Storage: "Write to AddressSlot.value"
```

Sources: [contracts/utils/StorageSlot.sol L63-L142](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/utils/StorageSlot.sol#L63-L142)

 [test/utils/StorageSlot.test.js L28-L48](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/test/utils/StorageSlot.test.js#L28-L48)

## TransientSlot Library

The `TransientSlot` library provides utilities for working with transient storage introduced in EIP-1153. Transient storage values don't persist beyond the current transaction, which makes them useful for temporary state that doesn't need to survive across transactions.

### Using TransientSlot

The `TransientSlot` library uses user-defined value types (UDVTs) to provide a type-safe interface:

```javascript
bytes32 internal constant _LOCK_SLOT = 0xf4678858b2b588224636b8522b729e7722d32fc491da849ed75b3fdf3c84f542;

function _getTransientLock() internal view returns (bool) {
    return _LOCK_SLOT.asBoolean().tload();
}

function _setTransientLock(bool lock) internal {
    _LOCK_SLOT.asBoolean().tstore(lock);
}
```

Sources: [docs/modules/ROOT/pages/utilities.adoc L322-L334](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/docs/modules/ROOT/pages/utilities.adoc#L322-L334)

 [contracts/mocks/TransientSlotMock.sol L14-L60](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/mocks/TransientSlotMock.sol#L14-L60)

## SlotDerivation Library

The `SlotDerivation` library helps compute storage slots, particularly for ERC-7201 namespaced storage. This standard provides a way to namespace storage variables to prevent collisions in upgradeable contracts and contracts that use libraries.

### ERC-7201 Namespaced Storage

```javascript
using SlotDerivation for bytes32;
string private constant _NAMESPACE = "<namespace>" // e.g., "example.main"

function erc7201Pointer() internal view returns (bytes32) {
    return _NAMESPACE.erc7201Slot();
}
```

Sources: [docs/modules/ROOT/pages/utilities.adoc L339-L351](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/docs/modules/ROOT/pages/utilities.adoc#L339-L351)

 [scripts/generate/run.js L40](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/scripts/generate/run.js#L40-L40)

## Best Practices for Storage Management

When using the storage utilities, consider these best practices:

1. **Define storage slots as constants** to avoid hardcoding the same value in multiple places
2. **Use namespaced storage** via ERC-7201 to prevent storage collisions
3. **Document your storage layout** to make upgrades safer
4. **Be careful with direct storage manipulation** as it can lead to storage collisions if not used properly

### Warning for Developers

```yaml
WARNING: Manipulating storage slots directly is an advanced practice. Developers MUST make sure that the storage pointer is not colliding with other variables.
```

Sources: [docs/modules/ROOT/pages/utilities.adoc L337-L338](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/docs/modules/ROOT/pages/utilities.adoc#L337-L338)

## Storage Utilities in Action

To illustrate how these utilities are used in practice, let's look at a typical implementation in an upgradeable contract:

```mermaid
flowchart TD

A["Developer Code"]
B["Storage Slot Constants"]
C["StorageSlot Library"]
D["EVM Storage"]
E["SlotDerivation Library"]
F["TransientSlot Library"]
G["EVM Transient Storage"]

A --> B
B --> C
C --> D
E --> B
B --> F
F --> G
```

The above diagram illustrates the flow when working with storage utilities in OpenZeppelin Contracts. Developers typically define storage slot constants, which are then used with the storage utility libraries to safely read from and write to specific storage locations.

Sources: [contracts/utils/StorageSlot.sol L1-L143](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/utils/StorageSlot.sol#L1-L143)

 [docs/modules/ROOT/pages/utilities.adoc L303-L341](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/docs/modules/ROOT/pages/utilities.adoc#L303-L341)

## Conclusion

The storage utilities in OpenZeppelin Contracts provide a crucial foundation for safely managing contract storage, especially in upgradeable contracts. By using these utilities, developers can avoid common pitfalls related to storage management and ensure their contracts remain secure through upgrades.

For more information on how these storage utilities are used in proxy patterns, see the [Proxy Patterns](/OpenZeppelin/openzeppelin-contracts/5-proxy-patterns) section of the wiki.