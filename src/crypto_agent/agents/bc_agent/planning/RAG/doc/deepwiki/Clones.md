# Clones

> **Relevant source files**
> * [contracts/account/utils/draft-ERC7579Utils.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/account/utils/draft-ERC7579Utils.sol)
> * [contracts/governance/extensions/GovernorCountingOverridable.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/governance/extensions/GovernorCountingOverridable.sol)
> * [contracts/governance/utils/VotesExtended.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/governance/utils/VotesExtended.sol)
> * [contracts/interfaces/draft-IERC4337.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/interfaces/draft-IERC4337.sol)
> * [contracts/interfaces/draft-IERC7579.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/interfaces/draft-IERC7579.sol)
> * [contracts/mocks/VotesExtendedMock.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/mocks/VotesExtendedMock.sol)
> * [contracts/mocks/docs/access-control/AccessControlModified.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/mocks/docs/access-control/AccessControlModified.sol)
> * [contracts/mocks/token/ERC20ForceApproveMock.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/mocks/token/ERC20ForceApproveMock.sol)
> * [contracts/proxy/Clones.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/proxy/Clones.sol)
> * [contracts/utils/NoncesKeyed.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/utils/NoncesKeyed.sol)
> * [contracts/utils/TransientSlot.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/utils/TransientSlot.sol)
> * [hardhat/ignore-unreachable-warnings.js](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/hardhat/ignore-unreachable-warnings.js)
> * [scripts/generate/templates/TransientSlot.js](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/scripts/generate/templates/TransientSlot.js)
> * [test/governance/extensions/GovernorCountingOverridable.test.js](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/test/governance/extensions/GovernorCountingOverridable.test.js)
> * [test/governance/utils/VotesExtended.test.js](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/test/governance/utils/VotesExtended.test.js)

The Clones library implements EIP-1167, a standard for deploying minimal proxy contracts (also known as "clones"). This library provides a gas-efficient way to deploy many instances of the same contract code without duplicating the bytecode for each deployment. For upgradeability patterns like Transparent or UUPS proxies, see [Proxy Patterns](/OpenZeppelin/openzeppelin-contracts/5-proxy-patterns) and their respective subsections.

## Overview

Clones are minimal proxy contracts that delegate all calls to a known, fixed implementation address. Unlike other proxy patterns, clones are not upgradeable - they will always point to the same implementation contract. Their primary advantage is their minimal bytecode size (~45 bytes), making them extremely gas-efficient for deploying multiple instances of the same contract.

```mermaid
flowchart TD

create["clone() / cloneDeterministic()"]
implementation["Contract Logic"]
state["⚠️ Not Used"]
proxy1["Minimal Proxy"]
state1["Contract State"]
proxy2["Minimal Proxy"]
state2["Contract State"]
proxy3["Minimal Proxy"]
state3["Contract State"]

create --> proxy1
create --> proxy2
create --> proxy3
proxy1 --> implementation
proxy2 --> implementation
proxy3 --> implementation

subgraph subGraph4 ["Clone 3"]
    proxy3
    state3
end

subgraph subGraph3 ["Clone 2"]
    proxy2
    state2
end

subgraph subGraph2 ["Clone 1"]
    proxy1
    state1
end

subgraph subGraph1 ["Implementation Contract"]
    implementation
    state
end

subgraph subGraph0 ["Clone Factory"]
    create
end
```

Sources: [contracts/proxy/Clones.sol L9-L19](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/proxy/Clones.sol#L9-L19)

## How Clones Work

When a function is called on a clone, the clone's bytecode forwards the call to the implementation contract. The implementation's code is executed in the context of the clone's storage, meaning each clone maintains its own state while sharing the same implementation logic.

```mermaid
sequenceDiagram
  participant User
  participant Clone
  participant Implementation

  User->>Clone: call function()
  note over Clone: Minimal proxy
  Clone->>Implementation: delegatecall function()
  note over Implementation: Execution happens in
  Implementation-->>Clone: return result
  Clone-->>User: return result
```

Sources: [contracts/proxy/Clones.sol L10-L15](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/proxy/Clones.sol#L10-L15)

## Core Functions

The Clones library provides the following primary functions:

| Function | Purpose | Deterministic | Arguments |
| --- | --- | --- | --- |
| `clone` | Creates a basic clone using `create` | No | No |
| `cloneDeterministic` | Creates a clone at a predictable address using `create2` | Yes | No |
| `cloneWithImmutableArgs` | Creates a clone with immutable arguments | No | Yes |
| `cloneDeterministicWithImmutableArgs` | Creates a deterministic clone with immutable arguments | Yes | Yes |

Each function has variants that accept a `value` parameter for sending native currency during deployment.

Sources: [contracts/proxy/Clones.sol L28-L39](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/proxy/Clones.sol#L28-L39)

 [contracts/proxy/Clones.sol L63-L73](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/proxy/Clones.sol#L63-L73)

 [contracts/proxy/Clones.sol L132-L147](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/proxy/Clones.sol#L132-L147)

 [contracts/proxy/Clones.sol L169-L191](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/proxy/Clones.sol#L169-L191)

### Basic Clone Creation

The most straightforward way to create a clone is by using the `clone` function:

```mermaid
flowchart TD

caller["Caller"]
implementation["Implementation"]
clone["Clone"]

caller --> clone
clone --> implementation
```

Sources: [contracts/proxy/Clones.sol L28-L30](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/proxy/Clones.sol#L28-L30)

 [contracts/proxy/Clones.sol L39-L54](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/proxy/Clones.sol#L39-L54)

### Deterministic Clones

For cases where you need to predict the address of a clone before deployment, use the `cloneDeterministic` function with a salt parameter:

```mermaid
flowchart TD

caller["Caller"]
implementation["Implementation"]
clone["Clone"]
predictAddress["predictDeterministicAddress()"]

caller --> clone
clone --> implementation
predictAddress --> clone
```

Sources: [contracts/proxy/Clones.sol L63-L65](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/proxy/Clones.sol#L63-L65)

 [contracts/proxy/Clones.sol L74-L93](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/proxy/Clones.sol#L74-L93)

 [contracts/proxy/Clones.sol L98-L123](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/proxy/Clones.sol#L98-L123)

### Clones with Immutable Arguments

For passing immutable data to clones, the library provides functions that append arguments to the deployed bytecode:

```mermaid
flowchart TD

caller["Caller"]
implementation["Implementation"]
clone["Clone + Args"]
fetchArgs["fetchCloneArgs()"]

caller --> clone
clone --> implementation
fetchArgs --> clone
```

Sources: [contracts/proxy/Clones.sol L132-L147](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/proxy/Clones.sol#L132-L147)

 [contracts/proxy/Clones.sol L169-L191](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/proxy/Clones.sol#L169-L191)

 [contracts/proxy/Clones.sol L229-L235](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/proxy/Clones.sol#L229-L235)

## Comparison with Other Proxy Patterns

Understanding when to use Clones versus other proxy patterns is important:

| Feature | Clones | Transparent Proxy | UUPS Proxy | Beacon Proxy |
| --- | --- | --- | --- | --- |
| Upgradeability | No | Yes | Yes | Yes |
| Gas cost (deployment) | Very Low | High | Medium | Medium |
| Ideal use case | Many instances | Admin-controlled upgrades | Implementation-controlled upgrades | Multiple proxies with same implementation |
| Storage collision risk | No | No | Yes | No |
| Implementation changes | Never | Individual proxy | Individual proxy | All proxies at once |

Sources: [contracts/proxy/Clones.sol L9-L19](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/proxy/Clones.sol#L9-L19)

## Technical Implementation Details

### Bytecode Structure

The core of the Clones library is the minimal bytecode implementation that delegates all calls:

```mermaid
flowchart TD

bytecode["Basic Clone Bytecode"]
args["Appended Arguments"]
prefix["Prefix (0x3d602d80600a3d3981f3363d3d373d3d3d363d73)"]
address["Implementation Address (20 bytes)"]
suffix["Suffix (0x5af43d82803e903d91602b57fd5bf3)"]

subgraph subGraph1 ["With Immutable Args"]
    bytecode
    args
end

subgraph subGraph0 ["Clone Bytecode Components"]
    prefix
    address
    suffix
    prefix --> address
    address --> suffix
end
```

Sources: [contracts/proxy/Clones.sol L43-L49](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/proxy/Clones.sol#L43-L49)

 [contracts/proxy/Clones.sol L83-L89](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/proxy/Clones.sol#L83-L89)

 [contracts/proxy/Clones.sol L247-L261](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/proxy/Clones.sol#L247-L261)

### Low-level Operations

The Clones library uses assembly for most of its operations to precisely construct the bytecode and perform the deployments:

1. For standard clones, it packs the implementation address into the bytecode template
2. For deterministic clones, it uses the `create2` opcode with a salt
3. For clones with immutable arguments, it appends the arguments to the bytecode

Sources: [contracts/proxy/Clones.sol L43-L49](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/proxy/Clones.sol#L43-L49)

 [contracts/proxy/Clones.sol L83-L89](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/proxy/Clones.sol#L83-L89)

 [contracts/proxy/Clones.sol L153-L157](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/proxy/Clones.sol#L153-L157)

 [contracts/proxy/Clones.sol L247-L261](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/proxy/Clones.sol#L247-L261)

## Usage Patterns

### Factory Pattern

The most common usage of Clones is in a factory pattern, where a single contract deploys multiple instances:

```mermaid
flowchart TD

factory["Factory Contract"]
implementation["Implementation Contract"]
user1["User 1"]
user2["User 2"]
user3["User 3"]
clone1["Clone for User 1"]
clone2["Clone for User 2"]
clone3["Clone for User 3"]

user1 --> factory
user2 --> factory
user3 --> factory
factory --> clone1
factory --> clone2
factory --> clone3
clone1 --> implementation
clone2 --> implementation
clone3 --> implementation
```

Sources: [contracts/proxy/Clones.sol L28-L39](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/proxy/Clones.sol#L28-L39)

### Using Immutable Arguments

For contracts requiring initialization data that never changes, immutable arguments provide a gas-efficient alternative to storing values in contract storage:

```mermaid
flowchart TD

constructor2["clone with args"]
bytecode["Contract Bytecode"]
function["function()"]
constructor1["constructor(args)"]
storage["Contract Storage"]

subgraph subGraph1 ["With Immutable Args"]
    constructor2
    bytecode
    function
    constructor2 --> bytecode
    function --> bytecode
end

subgraph subGraph0 ["Without Immutable Args"]
    constructor1
    storage
    constructor1 --> storage
end
```

Sources: [contracts/proxy/Clones.sol L132-L147](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/proxy/Clones.sol#L132-L147)

 [contracts/proxy/Clones.sol L229-L235](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/proxy/Clones.sol#L229-L235)

## Best Practices

### When to Use Clones

* Use Clones when you need to deploy many instances of the same contract logic
* Use Clones when upgradeability is not required
* Use Clones when gas efficiency for deployment is important

### Security Considerations

* Immutable implementation: The implementation contract cannot be changed after deployment
* Shared logic: A bug in the implementation affects all clones
* Implementation initialization: The implementation contract should be properly initialized or disabled to prevent direct usage

Sources: [contracts/proxy/Clones.sol L9-L19](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/proxy/Clones.sol#L9-L19)

## Limitations

* No upgradeability: Once deployed, a clone will always delegate to the same implementation
* EIP-170 limits: When using immutable arguments, be aware of the contract code size limit (24576 bytes, with clone code taking 45 bytes)
* No constructor: Implementation contracts must use initializers instead of constructors

Sources: [contracts/proxy/Clones.sol L244-L246](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/proxy/Clones.sol#L244-L246)

## API Reference

### Core Functions

#### clone

```

```

Deploys a minimal proxy that delegates to `implementation`. The second variant allows sending native currency.

Sources: [contracts/proxy/Clones.sol L28-L54](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/proxy/Clones.sol#L28-L54)

#### cloneDeterministic

```

```

Deploys a clone at a deterministic address using CREATE2.

Sources: [contracts/proxy/Clones.sol L63-L93](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/proxy/Clones.sol#L63-L93)

#### predictDeterministicAddress

```

```

Computes the address where a deterministic clone would be deployed.

Sources: [contracts/proxy/Clones.sol L98-L123](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/proxy/Clones.sol#L98-L123)

#### cloneWithImmutableArgs

```

```

Deploys a clone with immutable arguments appended to the bytecode.

Sources: [contracts/proxy/Clones.sol L132-L158](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/proxy/Clones.sol#L132-L158)

#### cloneDeterministicWithImmutableArgs

```

```

Deploys a deterministic clone with immutable arguments.

Sources: [contracts/proxy/Clones.sol L169-L192](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/proxy/Clones.sol#L169-L192)

#### fetchCloneArgs

```

```

Retrieves the immutable arguments appended to a clone's bytecode.

Sources: [contracts/proxy/Clones.sol L229-L235](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/proxy/Clones.sol#L229-L235)