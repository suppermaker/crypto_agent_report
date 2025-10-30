# Data Structures

> **Relevant source files**
> * [contracts/utils/structs/EnumerableMap.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/utils/structs/EnumerableMap.sol)
> * [contracts/utils/structs/EnumerableSet.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/utils/structs/EnumerableSet.sol)
> * [scripts/generate/templates/EnumerableMap.js](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/scripts/generate/templates/EnumerableMap.js)
> * [scripts/generate/templates/EnumerableMap.opts.js](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/scripts/generate/templates/EnumerableMap.opts.js)
> * [scripts/generate/templates/EnumerableSet.js](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/scripts/generate/templates/EnumerableSet.js)
> * [scripts/generate/templates/EnumerableSet.opts.js](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/scripts/generate/templates/EnumerableSet.opts.js)
> * [test/utils/structs/EnumerableMap.behavior.js](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/test/utils/structs/EnumerableMap.behavior.js)
> * [test/utils/structs/EnumerableMap.test.js](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/test/utils/structs/EnumerableMap.test.js)
> * [test/utils/structs/EnumerableSet.behavior.js](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/test/utils/structs/EnumerableSet.behavior.js)
> * [test/utils/structs/EnumerableSet.test.js](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/test/utils/structs/EnumerableSet.test.js)

This document details the data structure utilities provided by OpenZeppelin Contracts. These are Solidity libraries that implement common data structures with features tailored for the constraints and gas-optimization needs of smart contract development.

## Overview

OpenZeppelin Contracts provides two primary data structure libraries:

1. **EnumerableSet**: An implementation of sets (collections of unique elements)
2. **EnumerableMap**: An implementation of maps (key-value collections)

Both data structures provide constant-time operations for core functionality while enabling enumeration capabilities, which are not natively available in Solidity's mapping type.

```mermaid
flowchart TD

U2B["UintToBytes32Map"]
EnumerableSet["EnumerableSet Library"]
Bytes32Set["Bytes32Set"]
AddressSet["AddressSet"]
UintSet["UintSet"]
EnumerableMap["EnumerableMap Library"]
B2B["Bytes32ToBytes32Map"]
U2U["UintToUintMap"]
U2A["UintToAddressMap"]
A2U["AddressToUintMap"]
A2A["AddressToAddressMap"]
A2B["AddressToBytes32Map"]
B2U["Bytes32ToUintMap"]
B2A["Bytes32ToAddressMap"]

subgraph subGraph3 ["Data Structures"]
    EnumerableSet
    EnumerableMap
    EnumerableSet --> Bytes32Set
    EnumerableSet --> AddressSet
    EnumerableSet --> UintSet
    EnumerableMap --> B2B

subgraph subGraph2 ["Map Types"]
    B2B
    U2U
    U2A
    A2U
    A2A
    B2B --> U2U
    B2B --> U2A
    B2B --> A2U
    B2B --> A2A
    B2B --> U2B
    B2B --> A2B
    B2B --> B2U
    B2B --> B2A

subgraph subGraph1 ["Other Map Variants"]
    U2B
    A2B
    B2U
    B2A
end
end

subgraph subGraph0 ["Set Types"]
    Bytes32Set
    AddressSet
    UintSet
end
end
```

Sources: [contracts/utils/structs/EnumerableSet.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/utils/structs/EnumerableSet.sol)

 [contracts/utils/structs/EnumerableMap.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/utils/structs/EnumerableMap.sol)

## EnumerableSet Library

The `EnumerableSet` library implements a data structure for managing sets of primitive types with the following characteristics:

* Elements are added, removed, and checked for existence in constant time (O(1))
* Elements can be enumerated in O(n) time
* No guarantees are made on element ordering
* Sets can be cleared (all elements removed) in O(n) time

### Available Set Types

The library supports sets of the following types:

| Set Type | Element Type | Available Since |
| --- | --- | --- |
| Bytes32Set | bytes32 | v3.3.0 |
| AddressSet | address | v3.3.0 |
| UintSet | uint256 | v3.3.0 |

### Implementation

```mermaid
classDiagram
    class Set {
        bytes32[] _values
        mapping(bytes32 => uint256) : _positions
    }
    class Bytes32Set {
        Set _inner
    }
    class AddressSet {
        Set _inner
    }
    class UintSet {
        Set _inner
    }
    class EnumerableSet {
        «library»
        add(set, value)
        remove(set, value)
        contains(set, value)
        length(set)
        at(set, index)
        values(set)
        clear(set)
    }
    Bytes32Set <-- Set : wraps
    AddressSet <-- Set : wraps
    UintSet <-- Set : wraps
    EnumerableSet .. Set : operates on
    EnumerableSet .. Bytes32Set : operates on
    EnumerableSet .. AddressSet : operates on
    EnumerableSet .. UintSet : operates on
```

Sources: [contracts/utils/structs/EnumerableSet.sol L54-L60](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/utils/structs/EnumerableSet.sol#L54-L60)

 [contracts/utils/structs/EnumerableSet.sol L176-L178](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/utils/structs/EnumerableSet.sol#L176-L178)

 [contracts/utils/structs/EnumerableSet.sol L259-L261](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/utils/structs/EnumerableSet.sol#L259-L261)

 [contracts/utils/structs/EnumerableSet.sol L342-L344](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/utils/structs/EnumerableSet.sol#L342-L344)

### Implementation Details

The `EnumerableSet` library uses a generic `Set` type internally to minimize code duplication. This internal type works with `bytes32` values, and type-specific implementations (like `AddressSet` and `UintSet`) are wrappers around this core implementation.

The `Set` struct consists of:

1. A `bytes32[]` array (`_values`) to store all elements in the set
2. A mapping from value to its position in the array (`_positions`)

The positions are stored with a +1 offset, with position 0 indicating that a value is not in the set.

### API Reference

| Function | Description | Complexity |
| --- | --- | --- |
| `add(set, value)` | Adds a value to the set if not already present | O(1) |
| `remove(set, value)` | Removes a value from the set if present | O(1) |
| `contains(set, value)` | Checks if a value is in the set | O(1) |
| `length(set)` | Returns the number of elements in the set | O(1) |
| `at(set, index)` | Returns the element at the given index | O(1) |
| `values(set)` | Returns all elements as an array | O(n) |
| `clear(set)` | Removes all values from the set | O(n) |

Sources: [contracts/utils/structs/EnumerableSet.sol L67-L175](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/utils/structs/EnumerableSet.sol#L67-L175)

### Usage Example

```javascript
// Example usage of EnumerableSet
contract Example {
    // Add the library methods
    using EnumerableSet for EnumerableSet.AddressSet;

    // Declare a set state variable
    EnumerableSet.AddressSet private mySet;
    
    // Use the set methods
    function addAddress(address addr) external returns (bool) {
        return mySet.add(addr);
    }
    
    function containsAddress(address addr) external view returns (bool) {
        return mySet.contains(addr);
    }
    
    function getAddressAtIndex(uint256 index) external view returns (address) {
        return mySet.at(index);
    }
}
```

Sources: [contracts/utils/structs/EnumerableSet.sol L22-L28](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/utils/structs/EnumerableSet.sol#L22-L28)

### Important Warning

The Solidity compiler has a known issue with deleting complex structures from storage. Deleting an `EnumerableSet` from storage may result in data corruption:

```sql
// DO NOT DO THIS
delete mySet; // May corrupt storage
```

Instead, you should either:

1. Remove all elements one by one: `for (uint i = 0; i < mySet.length(); i++) { mySet.remove(mySet.at(0)); }`
2. Create a fresh instance: `mySet = new EnumerableSet.AddressSet();`

Sources: [contracts/utils/structs/EnumerableSet.sol L34-L42](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/utils/structs/EnumerableSet.sol#L34-L42)

## EnumerableMap Library

The `EnumerableMap` library implements a data structure for managing key-value pairs with the following characteristics:

* Entries are added, removed, and checked for existence in constant time (O(1))
* Entries can be enumerated in O(n) time
* No guarantees are made on entry ordering
* Maps can be cleared (all entries removed) in O(n) time

### Available Map Types

The library supports the following key-value type combinations:

| Map Type | Key Type | Value Type | Available Since |
| --- | --- | --- | --- |
| Bytes32ToBytes32Map | bytes32 | bytes32 | v4.6.0 |
| UintToAddressMap | uint256 | address | v3.0.0 |
| AddressToUintMap | address | uint256 | v4.6.0 |
| UintToUintMap | uint256 | uint256 | v4.7.0 |
| Bytes32ToUintMap | bytes32 | uint256 | v4.7.0 |
| UintToBytes32Map | uint256 | bytes32 | v5.1.0 |
| AddressToAddressMap | address | address | v5.1.0 |
| AddressToBytes32Map | address | bytes32 | v5.1.0 |
| Bytes32ToAddressMap | bytes32 | address | v5.1.0 |

Sources: [contracts/utils/structs/EnumerableMap.sol L30-L42](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/utils/structs/EnumerableMap.sol#L30-L42)

### Implementation

```mermaid
classDiagram
    class Bytes32ToBytes32Map {
        EnumerableSet.Bytes32Set _keys
        mapping(bytes32 => bytes32) : _values
    }
    class EnumerableSet {
        «library»
    }
    class UintToAddressMap {
        Bytes32ToBytes32Map _inner
    }
    class AddressToUintMap {
        Bytes32ToBytes32Map _inner
    }
    class UintToUintMap {
        Bytes32ToBytes32Map _inner
    }
    class OtherMaps {
        Bytes32ToBytes32Map _inner
    }
    class EnumerableMap {
        «library»
        set(map, key, value)
        remove(map, key)
        contains(map, key)
        length(map)
        at(map, index)
        tryGet(map, key)
        get(map, key)
        keys(map)
        clear(map)
    }
    Bytes32ToBytes32Map <-- EnumerableSet : uses
    UintToAddressMap <-- Bytes32ToBytes32Map : wraps
    AddressToUintMap <-- Bytes32ToBytes32Map : wraps
    UintToUintMap <-- Bytes32ToBytes32Map : wraps
    OtherMaps <-- Bytes32ToBytes32Map : wraps
    EnumerableMap .. Bytes32ToBytes32Map : operates on
    EnumerableMap .. UintToAddressMap : operates on
    EnumerableMap .. AddressToUintMap : operates on
    EnumerableMap .. UintToUintMap : operates on
    EnumerableMap .. OtherMaps : operates on
```

Sources: [contracts/utils/structs/EnumerableMap.sol L66-L70](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/utils/structs/EnumerableMap.sol#L66-L70)

 [contracts/utils/structs/EnumerableMap.sol L179-L181](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/utils/structs/EnumerableMap.sol#L179-L181)

 [contracts/utils/structs/EnumerableMap.sol L282-L284](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/utils/structs/EnumerableMap.sol#L282-L284)

 [contracts/utils/structs/EnumerableMap.sol L488-L490](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/utils/structs/EnumerableMap.sol#L488-L490)

### Implementation Details

Similar to `EnumerableSet`, the `EnumerableMap` library uses a generic `Bytes32ToBytes32Map` type internally to minimize code duplication. All other map variants are implemented as wrappers around this core implementation.

The `Bytes32ToBytes32Map` struct consists of:

1. An `EnumerableSet.Bytes32Set` to store and enumerate keys
2. A mapping from key to value

This design allows efficient lookups while enabling enumeration capabilities.

### API Reference

| Function | Description | Complexity |
| --- | --- | --- |
| `set(map, key, value)` | Adds or updates a key-value pair | O(1) |
| `remove(map, key)` | Removes a key-value pair | O(1) |
| `contains(map, key)` | Checks if a key exists | O(1) |
| `length(map)` | Returns the number of entries | O(1) |
| `at(map, index)` | Returns the key-value pair at the given index | O(1) |
| `tryGet(map, key)` | Returns (exists, value) without reverting if key doesn't exist | O(1) |
| `get(map, key)` | Returns value for key (reverts if key doesn't exist) | O(1) |
| `keys(map)` | Returns all keys as an array | O(n) |
| `clear(map)` | Removes all entries from the map | O(n) |

Sources: [contracts/utils/structs/EnumerableMap.sol L79-L176](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/utils/structs/EnumerableMap.sol#L79-L176)

### Usage Example

```javascript
// Example usage of EnumerableMap
contract Example {
    // Add the library methods
    using EnumerableMap for EnumerableMap.UintToAddressMap;

    // Declare a map state variable
    EnumerableMap.UintToAddressMap private myMap;
    
    // Use the map methods
    function setAddress(uint256 key, address value) external returns (bool) {
        return myMap.set(key, value);
    }
    
    function getAddress(uint256 key) external view returns (address) {
        return myMap.get(key);
    }
    
    function tryGetAddress(uint256 key) external view returns (bool, address) {
        return myMap.tryGet(key);
    }
    
    function getEntryAtIndex(uint256 index) external view returns (uint256, address) {
        return myMap.at(index);
    }
}
```

Sources: [contracts/utils/structs/EnumerableMap.sol L22-L28](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/utils/structs/EnumerableMap.sol#L22-L28)

### Important Warning

Similar to `EnumerableSet`, deleting an `EnumerableMap` from storage may result in data corruption:

```sql
// DO NOT DO THIS
delete myMap; // May corrupt storage
```

Instead, you should either:

1. Remove all elements one by one: `for (uint i = 0; i < myMap.length(); i++) { myMap.remove(myMap.at(i).key); }`
2. Use the `clear()` function: `myMap.clear();`
3. Create a fresh instance: `myMap = new EnumerableMap.UintToAddressMap();`

Sources: [contracts/utils/structs/EnumerableMap.sol L43-L51](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/utils/structs/EnumerableMap.sol#L43-L51)

## Design Decisions and Rationale

### Key Implementation Details

Both data structures use similar implementation strategies:

1. **Storage Efficiency**: Using a single `bytes32` type internally allows for a generic implementation that handles multiple types through casting
2. **Constant-time Operations**: Critical operations (add, remove, contains) have O(1) complexity by using a position mapping
3. **Enumeration Support**: Adding a dynamic array enables enumeration capabilities not available in Solidity's native mappings
4. **"Swap and Pop" Algorithm**: For removal operations, both structures use an efficient "swap and pop" algorithm to maintain O(1) complexity: * The element to be removed is swapped with the last element in the array * The array is popped to remove the last element * The position mapping is updated accordingly

```mermaid
flowchart TD

A1["Unsupported markdown: list"]
A2["Unsupported markdown: list"]
A3["Unsupported markdown: list"]
A4["Unsupported markdown: list"]

subgraph subGraph0 ["Element Removal: Swap and Pop Algorithm"]
    A1
    A2
    A3
    A4
    A1 --> A2
    A2 --> A3
    A3 --> A4
end
```

Sources: [contracts/utils/structs/EnumerableSet.sol L89-L117](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/utils/structs/EnumerableSet.sol#L89-L117)

 [contracts/utils/structs/EnumerableMap.sol L89-L92](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/utils/structs/EnumerableMap.sol#L89-L92)

### Performance Considerations

These data structures are optimized for the following operations:

| Operation | Performance | Use Case |
| --- | --- | --- |
| Adding elements | O(1) | Efficient when frequently adding new elements |
| Removing elements | O(1) | Efficient when frequently removing elements |
| Checking existence | O(1) | Efficient for validation or guard conditions |
| Accessing by index | O(1) | Good for iteration or random access |
| Enumerating all elements | O(n) | Useful when you need to process all elements |
| Clearing all elements | O(n) | Can be gas-intensive for large collections |

The O(n) operations (enumeration and clearing) should be used with caution in state-changing functions, as they might make functions uncallable if the collection grows too large.

Sources: [contracts/utils/structs/EnumerableSet.sol L17-L19](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/utils/structs/EnumerableSet.sol#L17-L19)

 [contracts/utils/structs/EnumerableSet.sol L123-L128](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/utils/structs/EnumerableSet.sol#L123-L128)

 [contracts/utils/structs/EnumerableMap.sol L16-L19](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/utils/structs/EnumerableMap.sol#L16-L19)

 [contracts/utils/structs/EnumerableMap.sol L96-L99](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/utils/structs/EnumerableMap.sol#L96-L99)

## Integration with Other OpenZeppelin Components

These data structures are widely used throughout OpenZeppelin Contracts to provide efficient storage and enumeration for various components:

```mermaid
flowchart TD

ERC721["ERC721<br>(token ownership)"]
EnumerableSet["EnumerableSet Library"]
AccessControl["AccessControl<br>(role management)"]
AccessManager["AccessManager<br>(advanced permissions)"]
Governor["Governor<br>(proposal tracking)"]
TimelockController["TimelockController<br>(operation queue)"]
ERC1155["ERC1155<br>(token balances)"]
EnumerableMap["EnumerableMap Library"]

subgraph subGraph3 ["Data Structures Utilization"]
    EnumerableSet
    EnumerableMap
    EnumerableSet --> AccessControl
    EnumerableSet --> AccessManager
    EnumerableSet --> Governor
    EnumerableSet --> TimelockController
    EnumerableSet --> ERC721
    EnumerableSet --> ERC1155
    EnumerableMap --> Governor
    EnumerableMap --> ERC1155

subgraph subGraph2 ["Token Standards"]
    ERC721
    ERC1155
end

subgraph Governance ["Governance"]
    Governor
    TimelockController
end

subgraph subGraph0 ["Access Control"]
    AccessControl
    AccessManager
end
end
```

Sources: [contracts/utils/structs/EnumerableSet.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/utils/structs/EnumerableSet.sol)

 [contracts/utils/structs/EnumerableMap.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/utils/structs/EnumerableMap.sol)

## Best Practices

1. **Avoid Unbounded Growth**: Since enumeration operations have O(n) complexity, be cautious about collections that might grow without bounds.
2. **Use `tryGet` Instead of `get`**: For maps, use `tryGet` when you're not certain a key exists, to avoid reverts.
3. **Avoid Deleting the Structure**: Never use `delete` on these data structures; use `clear()` or remove elements individually.
4. **Consider Gas Costs**: These data structures have higher gas costs than native mappings. Use them when enumeration capabilities are needed.
5. **Library Usage**: Always use the `using` statement to enable the library functions on your storage variables.

By following these practices, you can effectively leverage these data structures while avoiding common pitfalls.