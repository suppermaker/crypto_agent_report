# ERC20

> **Relevant source files**
> * [contracts/token/ERC1155/ERC1155.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/token/ERC1155/ERC1155.sol)
> * [contracts/token/ERC1155/extensions/ERC1155Burnable.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/token/ERC1155/extensions/ERC1155Burnable.sol)
> * [contracts/token/ERC20/ERC20.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/token/ERC20/ERC20.sol)
> * [contracts/token/ERC721/ERC721.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/token/ERC721/ERC721.sol)
> * [contracts/token/ERC721/extensions/ERC721Burnable.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/token/ERC721/extensions/ERC721Burnable.sol)
> * [test/token/ERC1155/ERC1155.behavior.js](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/test/token/ERC1155/ERC1155.behavior.js)
> * [test/token/ERC1155/ERC1155.test.js](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/test/token/ERC1155/ERC1155.test.js)
> * [test/token/ERC1155/extensions/ERC1155Burnable.test.js](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/test/token/ERC1155/extensions/ERC1155Burnable.test.js)
> * [test/token/ERC1155/extensions/ERC1155Pausable.test.js](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/test/token/ERC1155/extensions/ERC1155Pausable.test.js)
> * [test/token/ERC20/ERC20.behavior.js](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/test/token/ERC20/ERC20.behavior.js)
> * [test/token/ERC20/ERC20.test.js](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/test/token/ERC20/ERC20.test.js)
> * [test/token/ERC721/ERC721.behavior.js](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/test/token/ERC721/ERC721.behavior.js)

## Purpose and Scope

This document covers the ERC20 implementation in OpenZeppelin Contracts, which provides a standard interface for fungible tokens on Ethereum. For non-fungible tokens, see [ERC721](/OpenZeppelin/openzeppelin-contracts/2.2-erc721), and for multi-tokens, see [ERC1155](/OpenZeppelin/openzeppelin-contracts/2.3-erc1155).

## Overview

The ERC20 standard, formalized in [EIP-20](https://eips.ethereum.org/EIPS/eip-20), defines a common interface for fungible tokens, enabling interoperability across various applications. OpenZeppelin's implementation provides a secure, tested foundation for creating fungible tokens.

Sources: [contracts/token/ERC20/ERC20.sol L11-L28](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/token/ERC20/ERC20.sol#L11-L28)

## Contract Structure

The ERC20 contract is an abstract contract that implements the IERC20 and IERC20Metadata interfaces. It inherits from Context for transaction context abstraction and implements IERC20Errors for standardized error handling.

### Inheritance Hierarchy

```mermaid
classDiagram
    class Context {
        #_msgSender()
        #_msgData()
    }
    class IERC20 {
        «interface»
        +totalSupply()
        +balanceOf(account)
        +transfer(to, value)
        +allowance(owner, spender)
        +approve(spender, value)
        +transferFrom(from, to, value)
    }
    class IERC20Metadata {
        «interface»
        +name()
        +symbol()
        +decimals()
    }
    class IERC20Errors {
        «interface»
        +ERC20InsufficientBalance(account, balance, needed)
        +ERC20InvalidSender(sender)
        +ERC20InvalidReceiver(receiver)
        +ERC20InsufficientAllowance(spender, allowance, needed)
        +ERC20InvalidApprover(approver)
        +ERC20InvalidSpender(spender)
    }
    class ERC20 {
        -_balances
        -_allowances
        -_totalSupply
        -_name
        -_symbol
        +constructor(name_, symbol_)
        +name()
        +symbol()
        +decimals()
        +totalSupply()
        +balanceOf(account)
        +transfer(to, value)
        +allowance(owner, spender)
        +approve(spender, value)
        +transferFrom(from, to, value)
        #_transfer(from, to, value)
        #_update(from, to, value)
        #_mint(account, value)
        #_burn(account, value)
        #_approve(owner, spender, value)
        #_spendAllowance(owner, spender, value)
    }
    Context <|-- ERC20
    IERC20 <|.. ERC20
    IERC20Metadata <|.. ERC20
    IERC20Errors <|.. ERC20
```

Sources: [contracts/token/ERC20/ERC20.sol L1-L10](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/token/ERC20/ERC20.sol#L1-L10)

 [contracts/token/ERC20/ERC20.sol L29-L38](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/token/ERC20/ERC20.sol#L29-L38)

## State Variables

The ERC20 contract maintains several state variables:

| Variable | Type | Description |
| --- | --- | --- |
| `_balances` | mapping(address => uint256) | Maps addresses to token balances |
| `_allowances` | mapping(address => mapping(address => uint256)) | Maps owners to spender allowances |
| `_totalSupply` | uint256 | Total number of tokens in circulation |
| `_name` | string | Name of the token |
| `_symbol` | string | Symbol of the token |

Sources: [contracts/token/ERC20/ERC20.sol L30-L37](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/token/ERC20/ERC20.sol#L30-L37)

## Core Functionality

### Token Information

The contract provides functions to access basic token information:

* `name()`: Returns the name of the token
* `symbol()`: Returns the symbol of the token
* `decimals()`: Returns the number of decimals (default is 18)

Sources: [contracts/token/ERC20/ERC20.sol L49-L79](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/token/ERC20/ERC20.sol#L49-L79)

### Token Supply and Balances

* `totalSupply()`: Returns the total token supply
* `balanceOf(address account)`: Returns the balance of a specific account

Sources: [contracts/token/ERC20/ERC20.sol L81-L93](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/token/ERC20/ERC20.sol#L81-L93)

### Token Operations Flow

```mermaid
flowchart TD

transfer["transfer(to, value)"]
transferFrom["transferFrom(from, to, value)"]
approve["approve(spender, value)"]
_transfer["_transfer(from, to, value)"]
_update["_update(from, to, value)"]
_mint["_mint(account, value)"]
_burn["_burn(account, value)"]
_approve["_approve(owner, spender, value)"]
_spendAllowance["_spendAllowance(owner, spender, value)"]

transfer --> _transfer
transferFrom --> _spendAllowance
transferFrom --> _transfer
approve --> _approve

subgraph subGraph1 ["Internal Functions"]
    _transfer
    _update
    _mint
    _burn
    _approve
    _spendAllowance
    _spendAllowance --> _approve
    _transfer --> _update
    _mint --> _update
    _burn --> _update
end

subgraph subGraph0 ["External Functions"]
    transfer
    transferFrom
    approve
end
```

Sources: [contracts/token/ERC20/ERC20.sol L95-L107](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/token/ERC20/ERC20.sol#L95-L107)

 [contracts/token/ERC20/ERC20.sol L148-L153](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/token/ERC20/ERC20.sol#L148-L153)

 [contracts/token/ERC20/ERC20.sol L126-L130](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/token/ERC20/ERC20.sol#L126-L130)

### Transfer and Approval Operations

#### Transfer

The `transfer` function allows users to move tokens to another address:

```mermaid
sequenceDiagram
  participant Sender
  participant ERC20Contract
  participant Recipient

  Sender->>ERC20Contract: transfer(to, value)
  ERC20Contract->>ERC20Contract: _transfer(sender, to, value)
  ERC20Contract->>ERC20Contract: _update(sender, to, value)
  ERC20Contract->>Sender: Decrease balance
  ERC20Contract->>Recipient: Increase balance
  ERC20Contract-->>Sender: Return true
  note over ERC20Contract: Emit Transfer event
```

Sources: [contracts/token/ERC20/ERC20.sol L95-L107](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/token/ERC20/ERC20.sol#L95-L107)

 [contracts/token/ERC20/ERC20.sol L165-L173](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/token/ERC20/ERC20.sol#L165-L173)

#### TransferFrom

The `transferFrom` function enables approved spenders to transfer tokens on behalf of the owner:

```mermaid
sequenceDiagram
  participant Spender
  participant ERC20Contract
  participant Owner
  participant Recipient

  Spender->>ERC20Contract: transferFrom(from, to, value)
  ERC20Contract->>ERC20Contract: _spendAllowance(from, spender, value)
  loop [if allowance < max uint256]
    ERC20Contract->>ERC20Contract: _approve(from, spender, allowance - value)
  end
  ERC20Contract->>ERC20Contract: _transfer(from, to, value)
  ERC20Contract->>ERC20Contract: _update(from, to, value)
  ERC20Contract->>Owner: Decrease balance
  ERC20Contract->>Recipient: Increase balance
  ERC20Contract-->>Spender: Return true
  note over ERC20Contract: Emit Transfer event
```

Sources: [contracts/token/ERC20/ERC20.sol L148-L153](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/token/ERC20/ERC20.sol#L148-L153)

 [contracts/token/ERC20/ERC20.sol L300-L310](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/token/ERC20/ERC20.sol#L300-L310)

#### Approve

The `approve` function sets a spender's allowance:

```mermaid
sequenceDiagram
  participant Owner
  participant ERC20Contract
  participant Spender

  Owner->>ERC20Contract: approve(spender, value)
  ERC20Contract->>ERC20Contract: _approve(owner, spender, value)
  ERC20Contract->>ERC20Contract: Set _allowances[owner][spender] = value
  ERC20Contract-->>Owner: Return true
  note over ERC20Contract: Emit Approval event
```

Sources: [contracts/token/ERC20/ERC20.sol L126-L130](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/token/ERC20/ERC20.sol#L126-L130)

 [contracts/token/ERC20/ERC20.sol L279-L290](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/token/ERC20/ERC20.sol#L279-L290)

## Internal Mechanisms

### The _update Mechanism

The `_update` function is the core internal function that handles all token movements:

* Called by `_transfer`, `_mint`, and `_burn`
* Handles token creation (`from` is zero address)
* Handles token destruction (`to` is zero address)
* Handles regular transfers (both addresses non-zero)
* Emits the `Transfer` event

```

```

Sources: [contracts/token/ERC20/ERC20.sol L182-L210](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/token/ERC20/ERC20.sol#L182-L210)

### Token Creation and Destruction

#### _mint

The `_mint` function creates new tokens and assigns them to an account:

* Verifies the recipient is not the zero address
* Increases the total supply
* Increases the recipient's balance
* Emits a `Transfer` event with `from` set to the zero address

Sources: [contracts/token/ERC20/ERC20.sol L220-L225](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/token/ERC20/ERC20.sol#L220-L225)

#### _burn

The `_burn` function destroys tokens from an account:

* Verifies the account is not the zero address
* Decreases the total supply
* Decreases the account's balance
* Emits a `Transfer` event with `to` set to the zero address

Sources: [contracts/token/ERC20/ERC20.sol L235-L240](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/token/ERC20/ERC20.sol#L235-L240)

### Allowance Management

#### _approve

The `_approve` function sets the allowance for a spender:

* Verifies the owner and spender are not the zero address
* Updates the allowance mapping
* Optionally emits an `Approval` event (controlled by the `emitEvent` parameter)

Sources: [contracts/token/ERC20/ERC20.sol L279-L290](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/token/ERC20/ERC20.sol#L279-L290)

#### _spendAllowance

The `_spendAllowance` function manages allowance deductions during `transferFrom`:

* Skips the allowance check if the current allowance is the maximum `uint256` (infinite approval)
* Verifies the spender has enough allowance
* Decreases the allowance by the spent amount
* Does not emit an `Approval` event for efficiency

Sources: [contracts/token/ERC20/ERC20.sol L300-L310](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/token/ERC20/ERC20.sol#L300-L310)

## Error Handling

The ERC20 contract implements the IERC20Errors interface, providing standardized error handling with descriptive error messages:

| Error | Description |
| --- | --- |
| `ERC20InsufficientBalance` | Thrown when a transfer value exceeds balance |
| `ERC20InvalidSender` | Thrown when transferring from the zero address |
| `ERC20InvalidReceiver` | Thrown when transferring to the zero address |
| `ERC20InsufficientAllowance` | Thrown when transferring more than the allowance |
| `ERC20InvalidApprover` | Thrown when approving from the zero address |
| `ERC20InvalidSpender` | Thrown when approving to the zero address |

Sources: [contracts/token/ERC20/ERC20.sol L165-L173](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/token/ERC20/ERC20.sol#L165-L173)

 [contracts/token/ERC20/ERC20.sol L188-L190](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/token/ERC20/ERC20.sol#L188-L190)

 [contracts/token/ERC20/ERC20.sol L220-L223](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/token/ERC20/ERC20.sol#L220-L223)

 [contracts/token/ERC20/ERC20.sol L280-L285](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/token/ERC20/ERC20.sol#L280-L285)

 [contracts/token/ERC20/ERC20.sol L303-L305](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/token/ERC20/ERC20.sol#L303-L305)

## Extension Patterns

The ERC20 implementation is designed to be extended through inheritance. Common extensions include:

* **ERC20Burnable**: Adds functionality to burn tokens
* **ERC20Capped**: Adds a maximum supply cap
* **ERC20Pausable**: Adds ability to pause transfers
* **ERC20Permit**: Adds gasless approval functionality
* **ERC20Votes**: Adds voting and delegation capabilities
* **ERC20Wrapper**: Wraps another ERC20 token
* **ERC20FlashMint**: Adds flash loan capabilities

For more token extensions, see [Token Extensions](/OpenZeppelin/openzeppelin-contracts/2.4-token-extensions).

Sources: [contracts/token/ERC721/extensions/ERC721Burnable.sol L13-L26](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/token/ERC721/extensions/ERC721Burnable.sol#L13-L26)

 [test/token/ERC1155/extensions/ERC1155Burnable.test.js L18-L66](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/test/token/ERC1155/extensions/ERC1155Burnable.test.js#L18-L66)

 [test/token/ERC1155/extensions/ERC1155Pausable.test.js L21-L104](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/test/token/ERC1155/extensions/ERC1155Pausable.test.js#L21-L104)

## Implementation Considerations

### Supply Mechanism

The base ERC20 contract is agnostic to token supply mechanisms. It's designed as an abstract contract, requiring derived contracts to implement their own minting logic.

Sources: [contracts/token/ERC20/ERC20.sol L11-L28](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/token/ERC20/ERC20.sol#L11-L28)

### Decimals

The default `decimals()` function returns 18, following the convention established by Ether. This can be overridden in derived contracts to use a different value.

Sources: [contracts/token/ERC20/ERC20.sol L64-L79](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/token/ERC20/ERC20.sol#L64-L79)

### Revert vs Return False

The implementation chooses to revert on failures rather than returning `false`, which is technically allowed by the ERC-20 standard but can lead to silent failures if not properly checked by calling contracts.

Sources: [contracts/token/ERC20/ERC20.sol L24-L28](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/token/ERC20/ERC20.sol#L24-L28)

### Infinite Approvals

When `approve` is called with the maximum `uint256` value, subsequent calls to `transferFrom` will not reduce the allowance, effectively creating an infinite approval that doesn't need to be renewed.

Sources: [contracts/token/ERC20/ERC20.sol L119-L121](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/token/ERC20/ERC20.sol#L119-L121)

 [contracts/token/ERC20/ERC20.sol L302](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/token/ERC20/ERC20.sol#L302-L302)

## Usage Example

To create a basic ERC20 token, inherit from the ERC20 contract and implement your supply mechanism:

```javascript
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import "@openzeppelin/contracts/token/ERC20/ERC20.sol";
import "@openzeppelin/contracts/access/Ownable.sol";

contract MyToken is ERC20, Ownable {
    constructor(address initialOwner) 
        ERC20("MyToken", "MTK") 
        Ownable(initialOwner) 
    {
        // Initial supply of 1000 tokens
        _mint(msg.sender, 1000 * 10 ** decimals());
    }
    
    // Optional: Function to mint additional tokens (only owner can call)
    function mint(address to, uint256 amount) public onlyOwner {
        _mint(to, amount);
    }
}
```

## Testing and Verification

The ERC20 implementation is thoroughly tested to ensure its correctness and security. Key tests include:

* Basic functionality (transfers, approvals, allowances)
* Edge cases (zero transfers, transfers to self)
* Security constraints (preventing transfers to zero address)
* Internal functions (_mint, _burn, _update)
* Custom extensions and their interaction with the base contract

Sources: [test/token/ERC20/ERC20.test.js L18-L198](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/test/token/ERC20/ERC20.test.js#L18-L198)

 [test/token/ERC20/ERC20.behavior.js L4-L269](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/test/token/ERC20/ERC20.behavior.js#L4-L269)

## Security Considerations

When using or extending the ERC20 contract, consider these security best practices:

1. **Front-Running Protection**: Consider using ERC20Permit for gasless approvals to prevent front-running attacks
2. **Pause Mechanism**: Add ERC20Pausable for emergency situations
3. **Access Control**: Implement proper access control for privileged operations like minting
4. **Supply Limits**: Consider adding a supply cap to prevent inflation attacks
5. **Ensure Approvals**: Always check for approval return values in integrating contracts
6. **Reentrancy Guards**: Be aware of potential reentrancy vectors when extending with custom hooks

Sources: [test/token/ERC20/ERC20.test.js L50-L56](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/test/token/ERC20/ERC20.test.js#L50-L56)

 [test/token/ERC20/ERC20.test.js L83-L95](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/test/token/ERC20/ERC20.test.js#L83-L95)

 [test/token/ERC1155/extensions/ERC1155Pausable.test.js L21-L104](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/test/token/ERC1155/extensions/ERC1155Pausable.test.js#L21-L104)