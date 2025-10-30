# Token Extensions

> **Relevant source files**
> * [contracts/governance/extensions/GovernorStorage.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/governance/extensions/GovernorStorage.sol)
> * [contracts/governance/utils/Votes.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/governance/utils/Votes.sol)
> * [contracts/token/ERC1155/ERC1155.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/token/ERC1155/ERC1155.sol)
> * [contracts/token/ERC1155/extensions/ERC1155Burnable.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/token/ERC1155/extensions/ERC1155Burnable.sol)
> * [contracts/token/ERC20/ERC20.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/token/ERC20/ERC20.sol)
> * [contracts/token/ERC20/extensions/ERC20Votes.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/token/ERC20/extensions/ERC20Votes.sol)
> * [contracts/token/ERC721/ERC721.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/token/ERC721/ERC721.sol)
> * [contracts/token/ERC721/extensions/ERC721Burnable.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/token/ERC721/extensions/ERC721Burnable.sol)
> * [contracts/utils/structs/Checkpoints.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/utils/structs/Checkpoints.sol)
> * [scripts/generate/templates/Checkpoints.js](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/scripts/generate/templates/Checkpoints.js)
> * [test/token/ERC1155/ERC1155.behavior.js](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/test/token/ERC1155/ERC1155.behavior.js)
> * [test/token/ERC1155/ERC1155.test.js](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/test/token/ERC1155/ERC1155.test.js)
> * [test/token/ERC1155/extensions/ERC1155Burnable.test.js](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/test/token/ERC1155/extensions/ERC1155Burnable.test.js)
> * [test/token/ERC1155/extensions/ERC1155Pausable.test.js](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/test/token/ERC1155/extensions/ERC1155Pausable.test.js)
> * [test/token/ERC20/ERC20.behavior.js](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/test/token/ERC20/ERC20.behavior.js)
> * [test/token/ERC20/ERC20.test.js](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/test/token/ERC20/ERC20.test.js)
> * [test/token/ERC721/ERC721.behavior.js](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/test/token/ERC721/ERC721.behavior.js)

This page documents the extensions available for OpenZeppelin's token standard implementations (ERC20, ERC721, ERC1155). Token extensions add specialized functionality to the base token contracts, enabling features such as voting capabilities, burning mechanisms, and other common token behaviors. For information about the base token standards themselves, see [Token Standards](/OpenZeppelin/openzeppelin-contracts/2-token-standards).

## Overview of Token Extensions

OpenZeppelin provides a variety of token extensions that can be composed with the base token implementations to add additional functionality. These extensions follow a modular design pattern that allows developers to selectively incorporate only the features they need.

```mermaid
classDiagram
    class ERC20 {
        +name()
        +symbol()
        +decimals()
        +totalSupply()
        +balanceOf(account)
        +transfer(to, value)
        +approve(spender, value)
        +transferFrom(from, to, value)
    }
    class ERC721 {
        +balanceOf(owner)
        +ownerOf(tokenId)
        +safeTransferFrom(from, to, tokenId)
        +transferFrom(from, to, tokenId)
        +approve(to, tokenId)
    }
    class ERC1155 {
        +balanceOf(account, id)
        +balanceOfBatch(accounts, ids)
        +setApprovalForAll(operator, approved)
        +safeTransferFrom(from, to, id, value, data)
    }
    class ERC20Votes {
        +getVotes(account)
        +getPastVotes(account, timepoint)
        +delegate(delegatee)
        +delegateBySig(delegatee, nonce, expiry, v, r, s)
    }
    class ERC721Burnable {
        +burn(tokenId)
    }
    class ERC1155Burnable {
        +burn(account, id, value)
        +burnBatch(account, ids, values)
    }
    class ERC1155Pausable {
        +paused()
        +_pause()
        +_unpause()
    }
    ERC20 <|-- ERC20Votes
    ERC721 <|-- ERC721Burnable
    ERC1155 <|-- ERC1155Burnable
    ERC1155 <|-- ERC1155Pausable
```

Sources:

* [contracts/token/ERC20/extensions/ERC20Votes.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/token/ERC20/extensions/ERC20Votes.sol)
* [contracts/token/ERC721/extensions/ERC721Burnable.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/token/ERC721/extensions/ERC721Burnable.sol)
* [contracts/token/ERC1155/extensions/ERC1155Burnable.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/token/ERC1155/extensions/ERC1155Burnable.sol)

## Voting Extensions

Voting extensions add governance capabilities to tokens, allowing token holders to vote on proposals or delegate their voting power to others.

### ERC20Votes

`ERC20Votes` is an extension for the ERC20 standard that implements Compound-like voting and delegation functionality. It keeps a history of each account's voting power, enabling snapshot-based voting systems commonly used in DAO governance.

```mermaid
classDiagram
    class ERC20 {
        +name()
        +symbol()
        +totalSupply()
        +balanceOf(account)
        +transfer(to, value)
        #_update(from, to, value)
    }
    class Votes {
        +getVotes(account)
        +getPastVotes(account, timepoint)
        +delegate(delegatee)
        +delegateBySig(delegatee, nonce, expiry, v, r, s)
        #_transferVotingUnits(from, to, amount)
        #_getVotingUnits(account)
    }
    class Checkpoints {
        +Trace208
        +push()
        +latest()
        +upperLookup()
        +upperLookupRecent()
    }
    class ERC20Votes {
        +_maxSupply()
        +_update(from, to, value)
        +_getVotingUnits(account)
        +numCheckpoints(account)
        +checkpoints(account, pos)
    }
    ERC20 <|-- ERC20Votes : uses
    Votes <|-- ERC20Votes
    Votes --> Checkpoints
```

Sources:

* [contracts/token/ERC20/extensions/ERC20Votes.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/token/ERC20/extensions/ERC20Votes.sol)
* [contracts/governance/utils/Votes.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/governance/utils/Votes.sol)
* [contracts/utils/structs/Checkpoints.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/utils/structs/Checkpoints.sol)

The `ERC20Votes` contract extends both `ERC20` and `Votes`. The implementation has several important features:

1. **Vote Delegation**: Token holders can delegate their voting power to any address, including themselves.
2. **Historical Vote Tracking**: Uses checkpoints to record voting power at different points in time.
3. **Safe Supply Cap**: Enforces a maximum token supply to prevent overflow in vote counting.

Key functions include:

* `delegate(address delegatee)`: Delegates voting power from the sender to another address.
* `delegateBySig(...)`: Delegates voting power using a signature, enabling gasless delegation.
* `getVotes(address account)`: Returns the current voting power of an account.
* `getPastVotes(address account, uint256 timepoint)`: Returns the voting power of an account at a specific past block.

#### Implementation Details

`ERC20Votes` overrides the `_update` function from ERC20 to track voting power changes when tokens are transferred:

```javascript
function _update(address from, address to, uint256 value) internal virtual override {
    super._update(from, to, value);
    if (from == address(0)) {
        uint256 supply = totalSupply();
        uint256 cap = _maxSupply();
        if (supply > cap) {
            revert ERC20ExceededSafeSupply(supply, cap);
        }
    }
    _transferVotingUnits(from, to, value);
}
```

By default, token balance doesn't automatically grant voting power. Users must explicitly delegate to themselves (or another address) to activate their voting power.

### Checkpoints System

The checkpoints system is a core component of the voting extensions, enabling efficient storage and retrieval of historical voting power.

```mermaid
flowchart TD

A["Token transfer"]
B["_update()"]
C["_transferVotingUnits()"]
D["Checkpoint created"]
E["Voting power recorded at current block"]
F["getVotes()"]
G["Latest checkpoint"]
H["getPastVotes()"]
I["Historical checkpoint lookup"]
J["Checkpoint.upperLookupRecent()"]

subgraph subGraph0 ["Historical Voting Power"]
    A
    B
    C
    D
    E
    F
    G
    H
    I
    J
    A --> B
    B --> C
    C --> D
    D --> E
    F --> G
    H --> I
    I --> J
end
```

Sources:

* [contracts/utils/structs/Checkpoints.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/utils/structs/Checkpoints.sol)
* [contracts/governance/utils/Votes.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/governance/utils/Votes.sol)

The `Checkpoints` library defines data structures and functions for recording and querying values (such as voting power) at different points in time. The main components are:

* `Trace208`: A struct containing an array of checkpoints.
* `Checkpoint208`: A struct with a key (block number or timestamp) and a value (voting power).
* `push`: Adds a new checkpoint or updates the last one.
* `upperLookupRecent`: Efficiently finds the most recent checkpoint before a given block number.

This system is critical for governance mechanisms that need to determine voting power at the time a proposal was created, preventing double-voting attacks.

## Burnable Extensions

Burnable extensions add the ability for token holders to destroy their tokens, which is useful for various token economics models.

### ERC721Burnable

`ERC721Burnable` extends the ERC721 standard with a `burn` function that allows token owners or approved operators to destroy a specific token.

```javascript
function burn(uint256 tokenId) public virtual {
    _update(address(0), tokenId, _msgSender());
}
```

Sources:

* [contracts/token/ERC721/extensions/ERC721Burnable.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/token/ERC721/extensions/ERC721Burnable.sol)

The `burn` function internally calls `_update` with a destination of `address(0)`, which is interpreted as burning the token. The function also requires that the caller is either the token owner or an approved operator.

### ERC1155Burnable

`ERC1155Burnable` extends the ERC1155 standard with `burn` and `burnBatch` functions that allow token holders or approved operators to destroy tokens.

```mermaid
flowchart TD

A["User/Operator"]
B["ERC1155Burnable"]
C["Revert: ERC1155MissingApprovalForAll"]
D["_burn() / _burnBatch()"]
E["Internal burn logic"]
F["Update balances"]
G["Emit TransferSingle/Batch event"]

A --> B
A --> B
B --> C
B --> D
D --> E
E --> F
F --> G
```

Sources:

* [contracts/token/ERC1155/extensions/ERC1155Burnable.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/token/ERC1155/extensions/ERC1155Burnable.sol)
* [test/token/ERC1155/extensions/ERC1155Burnable.test.js](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/test/token/ERC1155/extensions/ERC1155Burnable.test.js)

The `ERC1155Burnable` extension provides:

1. `burn(address account, uint256 id, uint256 value)`: Burns a specific amount of tokens of a given type.
2. `burnBatch(address account, uint256[] ids, uint256[] values)`: Burns multiple token types in a single transaction.

Both functions check that the caller is either the token owner or an approved operator before burning tokens.

## Pausable Extensions

Pausable extensions add the ability to temporarily halt transfers and other token operations.

### ERC1155Pausable

`ERC1155Pausable` extends the ERC1155 standard with the ability to pause all token transfers, which is useful for emergency situations.

```mermaid
flowchart TD

A["Token transfer attempted"]
B["_beforeTokenTransfer"]
C["is paused?"]
D["Revert: EnforcedPause"]
E["Continue transfer"]
F["_pause()"]
G["Set paused state to true"]
H["_unpause()"]
I["Set paused state to false"]

A --> B
B --> C
C --> D
C --> E
F --> G
H --> I
```

Sources:

* [test/token/ERC1155/extensions/ERC1155Pausable.test.js](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/test/token/ERC1155/extensions/ERC1155Pausable.test.js)

The `ERC1155Pausable` extension overrides the internal `_beforeTokenTransfer` hook to check if the contract is paused before allowing any token transfers. When paused, functions like `safeTransferFrom`, `safeBatchTransferFrom`, `_mint`, `_mintBatch`, `_burn`, and `_burnBatch` will revert with an `EnforcedPause` error.

Functions that don't involve token transfers, such as `balanceOf`, `balanceOfBatch`, and `setApprovalForAll`, remain functional even when the contract is paused.

## Integration and Usage Patterns

Token extensions can be combined to create tokens with multiple specialized behaviors. Here are common integration patterns:

### Extension Composition

Multiple extensions can be applied to the same base token by using multiple inheritance:

```mermaid
classDiagram
    class ERC20 {
        +transfer()
        +balanceOf()
    }
    class ERC20Votes {
        +delegate()
        +getVotes()
    }
    class ERC20Burnable {
        +burn()
    }
    class ERC20Pausable {
        +_pause()
        +_unpause()
    }
    class CustomToken {
        // Complete token with multiple extensions
    }
    ERC20 <|-- ERC20Votes
    ERC20 <|-- ERC20Burnable
    ERC20 <|-- ERC20Pausable
    ERC20Votes <|-- CustomToken
    ERC20Burnable <|-- CustomToken
    ERC20Pausable <|-- CustomToken
```

### Extension Override Order

When combining multiple extensions, the order of inheritance matters, especially when multiple extensions override the same functions like `_beforeTokenTransfer` or `_update`. The general rule is to list the extensions from the most basic to the most specialized.

### Internal vs. Public Extensions

Some extensions add internal functions (prefixed with `_`), meant to be called by the derived contract, while others add public functions that can be called directly by users. When designing a token with extensions, consider who should be allowed to access each feature.

## Table of Token Extensions

| Extension | Base Token | Key Features | Use Cases |
| --- | --- | --- | --- |
| ERC20Votes | ERC20 | Voting power delegation, historical vote tracking | DAOs, governance tokens |
| ERC721Burnable | ERC721 | Token destruction | Redemption mechanisms, supply control |
| ERC1155Burnable | ERC1155 | Single and batch token destruction | Games, multi-token economies |
| ERC1155Pausable | ERC1155 | Ability to halt transfers | Emergency response, upgradable tokens |

Sources:

* [contracts/token/ERC20/extensions/ERC20Votes.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/token/ERC20/extensions/ERC20Votes.sol)
* [contracts/token/ERC721/extensions/ERC721Burnable.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/token/ERC721/extensions/ERC721Burnable.sol)
* [contracts/token/ERC1155/extensions/ERC1155Burnable.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/token/ERC1155/extensions/ERC1155Burnable.sol)
* [test/token/ERC1155/extensions/ERC1155Pausable.test.js](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/test/token/ERC1155/extensions/ERC1155Pausable.test.js)

## Conclusion

Token extensions provide modular, reusable functionality that can be added to base token implementations. By leveraging these extensions, developers can create tokens with advanced features while maintaining compatibility with existing standards and infrastructure.

When implementing tokens for your application, consider which extensions align with your token's economic model, governance requirements, and security needs. Multiple extensions can be combined, but care should be taken to ensure they interact correctly, especially when they override the same internal functions.