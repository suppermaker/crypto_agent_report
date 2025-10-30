# Utilities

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

The OpenZeppelin Contracts provide a comprehensive set of utility libraries that serve as building blocks for secure smart contract development. These utilities address common challenges in areas like cryptography, mathematics, data structures, storage management, and security. This page provides an overview of these utilities and their practical applications.

For information about specific token implementations, see [Token Standards](/OpenZeppelin/openzeppelin-contracts/2-token-standards). For access control mechanisms, see [Access Control](/OpenZeppelin/openzeppelin-contracts/3-access-control).

## System Overview

```mermaid
flowchart TD

Crypto["Cryptography"]
Math["Math Libraries"]
DataStructs["Data Structures"]
Storage["Storage Utilities"]
Security["Security Tools"]
Introspection["Introspection"]
CommonUtils["Common Utilities"]
Signatures["Signature Verification<br>(ECDSA, P256, RSA)"]
MerkleUtils["Merkle Utilities<br>(MerkleProof, MerkleTree)"]
MathOps["Math Operations<br>(Math, SignedMath)"]
TypeCasting["Type Conversion<br>(SafeCast)"]
EnumerableColls["Enumerable Collections<br>(EnumerableSet, EnumerableMap)"]
SpecializedStructs["Specialized Structures<br>(Checkpoints, BitMaps, Heap)"]
StorageAccess["Storage Access<br>(StorageSlot, TransientSlot)"]
NamespacedStorage["Namespaced Storage<br>(SlotDerivation)"]
ReentrancyProtection["Reentrancy Protection<br>(ReentrancyGuard)"]
NonceManagement["Nonce Management<br>(Nonces, NoncesKeyed)"]
InterfaceDetection["Interface Detection<br>(ERC165, ERC165Checker)"]
Formatting["Data Formatting<br>(Base64, Strings)"]
BatchUtils["Batch Operations<br>(Multicall)"]
DataManipulation["Data Manipulation<br>(Packing, Arrays, Bytes)"]

Crypto --> Signatures
Crypto --> MerkleUtils
Math --> MathOps
Math --> TypeCasting
DataStructs --> EnumerableColls
DataStructs --> SpecializedStructs
Storage --> StorageAccess
Storage --> NamespacedStorage
Security --> ReentrancyProtection
Security --> NonceManagement
Introspection --> InterfaceDetection
CommonUtils --> Formatting
CommonUtils --> BatchUtils
CommonUtils --> DataManipulation

subgraph subGraph0 ["Utility Categories"]
    Crypto
    Math
    DataStructs
    Storage
    Security
    Introspection
    CommonUtils
end
```

Sources: [docs/modules/ROOT/pages/utilities.adoc L1-L4](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/docs/modules/ROOT/pages/utilities.adoc#L1-L4)

 [contracts/utils/README.adoc L1-L52](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/utils/README.adoc#L1-L52)

## Cryptography

The cryptography utilities provide mechanisms for signature verification, hashing, and proof validation.

### Signature Verification

OpenZeppelin supports multiple signature schemes:

```mermaid
flowchart TD

MessageSigning["Unsupported markdown: list"]
HashCreation["Unsupported markdown: list"]
SignatureVerification["Unsupported markdown: list"]
RecoverySigner["Unsupported markdown: list"]
ECDSA["ECDSA<br>(secp256k1)"]
P256["P256<br>(secp256r1)"]
RSA["RSA<br>(PKCS #1 v1.5)"]
SignatureChecker["SignatureChecker<br>(EOAs and ERC1271)"]
MessageHashUtils["MessageHashUtils<br>(Ethereum signed messages)"]
ERC1271["ERC1271<br>(isValidSignature)"]

ECDSA --> MessageHashUtils
SignatureChecker --> ERC1271

subgraph subGraph0 ["Signature Verification Libraries"]
    ECDSA
    P256
    RSA
    SignatureChecker
    SignatureChecker --> ECDSA
end

subgraph subGraph1 ["Typical Usage Flow"]
    MessageSigning
    HashCreation
    SignatureVerification
    RecoverySigner
    MessageSigning --> HashCreation
    HashCreation --> SignatureVerification
    SignatureVerification --> RecoverySigner
end
```

Sources: [docs/modules/ROOT/pages/utilities.adoc L6-L98](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/docs/modules/ROOT/pages/utilities.adoc#L6-L98)

 [contracts/utils/README.adoc L62-L79](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/utils/README.adoc#L62-L79)

#### ECDSA (Ethereum Signatures)

The `ECDSA` library provides functions for recovering and managing Ethereum account signatures using the secp256k1 curve:

```

```

Sources: [docs/modules/ROOT/pages/utilities.adoc L9-L31](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/docs/modules/ROOT/pages/utilities.adoc#L9-L31)

#### P256 Signatures

For applications requiring P256 (secp256r1) signatures, which are widely available in consumer hardware and software:

```

```

Sources: [docs/modules/ROOT/pages/utilities.adoc L33-L72](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/docs/modules/ROOT/pages/utilities.adoc#L33-L72)

#### RSA Signatures

For RSA signature verification, useful for integrating with corporate and governmental PKIs:

```

```

Sources: [docs/modules/ROOT/pages/utilities.adoc L74-L98](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/docs/modules/ROOT/pages/utilities.adoc#L74-L98)

### Merkle Proofs and Trees

OpenZeppelin provides utilities for both verifying Merkle proofs and building Merkle trees on-chain:

#### Merkle Proof Verification

The `MerkleProof` library allows for efficient verification that an element is part of a set without storing the entire set on-chain:

```

```

Sources: [docs/modules/ROOT/pages/utilities.adoc L100-L112](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/docs/modules/ROOT/pages/utilities.adoc#L100-L112)

 [contracts/utils/README.adoc L76-L78](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/utils/README.adoc#L76-L78)

#### On-chain Merkle Tree

The `MerkleTree` library provides a data structure for building and maintaining Merkle trees directly on-chain:

```

```

Sources: [docs/modules/ROOT/pages/utilities.adoc L196-L242](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/docs/modules/ROOT/pages/utilities.adoc#L196-L242)

 [contracts/utils/README.adoc L30](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/utils/README.adoc#L30-L30)

## Math Libraries

OpenZeppelin provides several math libraries to handle operations safely and efficiently.

```mermaid
flowchart TD

UsingMath["using Math for uint256"]
UsingFunctions["Contract function calls"]
UsingSignedMath["using SignedMath for int256"]
Math["Math<br>(uint256 operations)"]
SignedMath["SignedMath<br>(int256 operations)"]
SafeCast["SafeCast<br>(safe type conversions)"]
Operations["Operations:<br>- average<br>- ceilDiv<br>- log10<br>- log2<br>- min/max"]
SignedOps["Signed Operations:<br>- abs<br>- avg<br>- min/max"]
DownCasting["Downcasting:<br>- toUintXX<br>- toIntXX"]

Math --> Operations
SignedMath --> SignedOps
SafeCast --> DownCasting

subgraph subGraph0 ["Math Utilities"]
    Math
    SignedMath
    SafeCast
end

subgraph subGraph1 ["Usage Pattern"]
    UsingMath
    UsingFunctions
    UsingSignedMath
    UsingMath --> UsingFunctions
    UsingSignedMath --> UsingFunctions
end
```

Sources: [docs/modules/ROOT/pages/utilities.adoc L149-L177](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/docs/modules/ROOT/pages/utilities.adoc#L149-L177)

 [contracts/utils/README.adoc L54-L60](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/utils/README.adoc#L54-L60)

### Math and SignedMath

The `Math` and `SignedMath` libraries provide extended mathematical operations:

```

```

Sources: [docs/modules/ROOT/pages/utilities.adoc L152-L175](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/docs/modules/ROOT/pages/utilities.adoc#L152-L175)

 [contracts/utils/README.adoc L56-L58](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/utils/README.adoc#L56-L58)

### SafeCast

`SafeCast` provides type casting with additional overflow checks to prevent silent truncation errors.

Sources: [docs/modules/ROOT/pages/utilities.adoc L179](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/docs/modules/ROOT/pages/utilities.adoc#L179-L179)

 [contracts/utils/README.adoc L59-L60](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/utils/README.adoc#L59-L60)

## Data Structures

OpenZeppelin provides several advanced data structures that extend Solidity's native capabilities.

```mermaid
flowchart TD

EnumerableSet["EnumerableSet<br>(enumerable set)"]
EnumerableMap["EnumerableMap<br>(enumerable mapping)"]
BitMaps["BitMaps<br>(compact boolean storage)"]
Checkpoints["Checkpoints<br>(historical values)"]
Queue["DoubleEndedQueue<br>(deque with O(1) operations)"]
CircularBuffer["CircularBuffer<br>(fixed-size circular buffer)"]
MerkleTree["MerkleTree<br>(on-chain merkle tree)"]
Heap["Heap<br>(binary heap)"]
SetOps["Operations:<br>- add<br>- remove<br>- contains<br>- length<br>- at"]
MapOps["Operations:<br>- set<br>- remove<br>- contains<br>- length<br>- at"]
HistoryTracking["History Tracking:<br>- push<br>- getAtBlock<br>- latest"]
AccessControl["Role-based access control"]
VotingPower["Voting power history"]
Whitelist["Whitelists"]
PriorityQueue["Priority queues"]

EnumerableSet --> SetOps
EnumerableMap --> MapOps
Checkpoints --> HistoryTracking
EnumerableSet --> AccessControl
EnumerableSet --> Whitelist
Checkpoints --> VotingPower
Heap --> PriorityQueue

subgraph subGraph1 ["Use Cases"]
    AccessControl
    VotingPower
    Whitelist
    PriorityQueue
end

subgraph subGraph0 ["Data Structures"]
    EnumerableSet
    EnumerableMap
    BitMaps
    Checkpoints
    Queue
    CircularBuffer
    MerkleTree
    Heap
end
```

Sources: [docs/modules/ROOT/pages/utilities.adoc L184-L267](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/docs/modules/ROOT/pages/utilities.adoc#L184-L267)

 [contracts/utils/README.adoc L104-L120](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/utils/README.adoc#L104-L120)

### Enumerable Collections

`EnumerableSet` and `EnumerableMap` extend Solidity's native data structures with enumeration capabilities, allowing you to iterate through their elements - something not possible with native mappings and sets.

Sources: [docs/modules/ROOT/pages/utilities.adoc L186-L194](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/docs/modules/ROOT/pages/utilities.adoc#L186-L194)

 [contracts/utils/README.adoc L107-L111](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/utils/README.adoc#L107-L111)

 [contracts/utils/README.adoc L24-L25](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/utils/README.adoc#L24-L25)

### Checkpoints

The `Checkpoints` library provides a way to store values along with a key (typically a block number) and efficiently lookup past values by that key.

Sources: [docs/modules/ROOT/pages/utilities.adoc L186-L192](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/docs/modules/ROOT/pages/utilities.adoc#L186-L192)

 [contracts/utils/README.adoc L28](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/utils/README.adoc#L28-L28)

### Heap

A binary heap implementation that can be used as a priority queue:

```

```

Sources: [docs/modules/ROOT/pages/utilities.adoc L244-L267](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/docs/modules/ROOT/pages/utilities.adoc#L244-L267)

 [contracts/utils/README.adoc L119](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/utils/README.adoc#L119-L119)

## Storage Utilities

OpenZeppelin provides libraries for managing contract storage efficiently and safely.

```mermaid
flowchart TD

StorageSlot["StorageSlot<br>(explicit storage slot access)"]
TransientSlot["TransientSlot<br>(EIP-1153 transient storage)"]
SlotDerivation["SlotDerivation<br>(ERC-7201 namespaced storage)"]
Primitives["Primitive Types:<br>- AddressSlot<br>- BooleanSlot<br>- Bytes32Slot<br>- Uint256Slot<br>- Int256Slot<br>- StringSlot<br>- BytesSlot"]
TransientAccess["Transient Storage:<br>- tstore<br>- tload"]
NamespacedSlots["Namespaced Slots:<br>- erc7201Slot"]
ProxyUpgrades["Proxy implementation storage"]
ModuleStorage["Module storage isolation"]
TransientLocks["Non-persistent locks"]

StorageSlot --> Primitives
TransientSlot --> TransientAccess
SlotDerivation --> NamespacedSlots
StorageSlot --> ProxyUpgrades
SlotDerivation --> ModuleStorage
TransientSlot --> TransientLocks

subgraph subGraph1 ["Common Use Cases"]
    ProxyUpgrades
    ModuleStorage
    TransientLocks
end

subgraph subGraph0 ["Storage Utilities"]
    StorageSlot
    TransientSlot
    SlotDerivation
end
```

Sources: [docs/modules/ROOT/pages/utilities.adoc L273-L352](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/docs/modules/ROOT/pages/utilities.adoc#L273-L352)

 [contracts/utils/README.adoc L139-L144](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/utils/README.adoc#L139-L144)

### StorageSlot

The `StorageSlot` library allows direct access to specific storage slots without using inline assembly:

```

```

The library defines slot structs for each primitive type, with a `value` member that can be read from or written to.

Sources: [docs/modules/ROOT/pages/utilities.adoc L305-L320](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/docs/modules/ROOT/pages/utilities.adoc#L305-L320)

 [contracts/utils/StorageSlot.sol L7-L63](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/utils/StorageSlot.sol#L7-L63)

### TransientSlot

The `TransientSlot` library provides access to transient storage (EIP-1153), which only persists within a transaction:

```

```

Sources: [docs/modules/ROOT/pages/utilities.adoc L322-L335](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/docs/modules/ROOT/pages/utilities.adoc#L322-L335)

 [contracts/utils/README.adoc L141-L142](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/utils/README.adoc#L141-L142)

### SlotDerivation

The `SlotDerivation` library implements ERC-7201 for namespaced storage, ensuring that storage slots don't collide:

```

```

Sources: [docs/modules/ROOT/pages/utilities.adoc L339-L351](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/docs/modules/ROOT/pages/utilities.adoc#L339-L351)

 [contracts/utils/README.adoc L140](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/utils/README.adoc#L140-L140)

## Introspection

OpenZeppelin provides utilities for interface detection and registration, enabling contracts to check if other contracts support specific interfaces.

```mermaid
flowchart TD

IERC165["IERC165<br>(standard interface)"]
ERC165["ERC165<br>(implementation)"]
ERC165Checker["ERC165Checker<br>(querying)"]
SupportsInterface["supportsInterface(bytes4)"]
RegisterInterface["_registerInterface(bytes4)"]
CheckFunctions["Checking Functions:<br>- supportsInterface<br>- supportsAllInterfaces"]
ContractA["Contract A<br>(implements ERC165)"]
ContractB["Contract B<br>(checks for interface)"]
InterfaceId["Interface ID (bytes4)"]

IERC165 --> SupportsInterface
ERC165 --> RegisterInterface
ERC165Checker --> CheckFunctions
ContractA --> InterfaceId
ContractB --> ERC165Checker

subgraph subGraph1 ["Usage Pattern"]
    ContractA
    ContractB
    ContractB --> ContractA
end

subgraph subGraph0 ["Introspection Utilities"]
    IERC165
    ERC165
    ERC165Checker
    ERC165 --> IERC165
end
```

Sources: [docs/modules/ROOT/pages/utilities.adoc L114-L147](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/docs/modules/ROOT/pages/utilities.adoc#L114-L147)

 [contracts/utils/README.adoc L92-L101](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/utils/README.adoc#L92-L101)

### ERC165

The ERC165 standard facilitates runtime interface detection. It consists of:

* `IERC165`: Defines the `supportsInterface(bytes4)` function
* `ERC165`: Implementation contract that stores interface identifiers
* `ERC165Checker`: Utility for checking interface support on other contracts

Example usage:

```

```

Sources: [docs/modules/ROOT/pages/utilities.adoc L117-L146](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/docs/modules/ROOT/pages/utilities.adoc#L117-L146)

 [contracts/utils/README.adoc L98-L100](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/utils/README.adoc#L98-L100)

## Miscellaneous Utilities

OpenZeppelin includes several additional utility libraries for common tasks:

### Base64

The `Base64` library provides encoding functions for creating URL-safe data URIs, particularly useful for on-chain metadata in NFTs:

```

```

Sources: [docs/modules/ROOT/pages/utilities.adoc L353-L364](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/docs/modules/ROOT/pages/utilities.adoc#L353-L364)

 [contracts/utils/README.adoc L130](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/utils/README.adoc#L130-L130)

### Packing

The `Packing` library provides utilities for efficiently packing multiple values into a single storage slot:

```

```

Sources: [docs/modules/ROOT/pages/utilities.adoc L274-L302](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/docs/modules/ROOT/pages/utilities.adoc#L274-L302)

 [contracts/utils/README.adoc L44](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/utils/README.adoc#L44-L44)

### Multicall

The `Multicall` abstract contract allows bundling multiple calls in a single transaction, enabling atomic operations:

```

```

Sources: [docs/modules/ROOT/pages/utilities.adoc L366-L388](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/docs/modules/ROOT/pages/utilities.adoc#L366-L388)

 [contracts/utils/README.adoc L42](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/utils/README.adoc#L42-L42)

## Additional Utilities

OpenZeppelin includes many other utility libraries not covered in detail here:

| Category | Utilities | Purpose |
| --- | --- | --- |
| Address Operations | `Address` | Utilities for address type |
| Array Manipulation | `Arrays` | Array operations |
| String Operations | `Strings`, `ShortStrings` | String manipulation and compact storage |
| Bytes Handling | `Bytes`, `Calldata` | Byte array and calldata operations |
| Security | `ReentrancyGuard`, `Pausable` | Security primitives |
| Nonce Management | `Nonces`, `NoncesKeyed` | Transaction ordering and replay protection |
| Context | `Context` | Abstraction for transaction context |
| Identifiers | `CAIP2`, `CAIP10` | Blockchain identifier formatting |

Sources: [contracts/utils/README.adoc L16-L47](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/utils/README.adoc#L16-L47)

## Integration with Other Systems

The utilities described here support other major systems in the OpenZeppelin Contracts library:

* **Token Standards**: Math libraries for safe arithmetic in token balances and allowances
* **Access Control**: EnumerableSet for role management
* **Governance**: Checkpoints for tracking voting power history
* **Proxies**: StorageSlot for implementing upgradeable contracts

Sources: [docs/modules/ROOT/pages/utilities.adoc L1-L4](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/docs/modules/ROOT/pages/utilities.adoc#L1-L4)