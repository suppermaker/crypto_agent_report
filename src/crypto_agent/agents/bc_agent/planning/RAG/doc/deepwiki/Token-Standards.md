# Token Standards

> **Relevant source files**
> * [README.md](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/README.md)
> * [RELEASING.md](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/RELEASING.md)
> * [SECURITY.md](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/SECURITY.md)
> * [audits/2017-03.md](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/audits/2017-03.md)
> * [certora/README.md](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/certora/README.md)
> * [certora/specs/AccessControlDefaultAdminRules.spec](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/certora/specs/AccessControlDefaultAdminRules.spec)
> * [certora/specs/ERC20FlashMint.spec](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/certora/specs/ERC20FlashMint.spec)
> * [contracts/token/ERC1155/ERC1155.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/token/ERC1155/ERC1155.sol)
> * [contracts/token/ERC1155/extensions/ERC1155Burnable.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/token/ERC1155/extensions/ERC1155Burnable.sol)
> * [contracts/token/ERC20/ERC20.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/token/ERC20/ERC20.sol)
> * [contracts/token/ERC721/ERC721.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/token/ERC721/ERC721.sol)
> * [contracts/token/ERC721/extensions/ERC721Burnable.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/token/ERC721/extensions/ERC721Burnable.sol)
> * [docs/modules/ROOT/pages/access-control.adoc](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/docs/modules/ROOT/pages/access-control.adoc)
> * [docs/modules/ROOT/pages/erc1155.adoc](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/docs/modules/ROOT/pages/erc1155.adoc)
> * [docs/modules/ROOT/pages/erc20-supply.adoc](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/docs/modules/ROOT/pages/erc20-supply.adoc)
> * [docs/modules/ROOT/pages/erc20.adoc](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/docs/modules/ROOT/pages/erc20.adoc)
> * [docs/modules/ROOT/pages/erc4626.adoc](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/docs/modules/ROOT/pages/erc4626.adoc)
> * [docs/modules/ROOT/pages/erc721.adoc](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/docs/modules/ROOT/pages/erc721.adoc)
> * [docs/modules/ROOT/pages/extending-contracts.adoc](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/docs/modules/ROOT/pages/extending-contracts.adoc)
> * [docs/modules/ROOT/pages/governance.adoc](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/docs/modules/ROOT/pages/governance.adoc)
> * [docs/modules/ROOT/pages/index.adoc](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/docs/modules/ROOT/pages/index.adoc)
> * [test/token/ERC1155/ERC1155.behavior.js](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/test/token/ERC1155/ERC1155.behavior.js)
> * [test/token/ERC1155/ERC1155.test.js](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/test/token/ERC1155/ERC1155.test.js)
> * [test/token/ERC1155/extensions/ERC1155Burnable.test.js](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/test/token/ERC1155/extensions/ERC1155Burnable.test.js)
> * [test/token/ERC1155/extensions/ERC1155Pausable.test.js](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/test/token/ERC1155/extensions/ERC1155Pausable.test.js)
> * [test/token/ERC20/ERC20.behavior.js](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/test/token/ERC20/ERC20.behavior.js)
> * [test/token/ERC20/ERC20.test.js](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/test/token/ERC20/ERC20.test.js)
> * [test/token/ERC721/ERC721.behavior.js](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/test/token/ERC721/ERC721.behavior.js)

This page provides an overview of the token standards implemented in OpenZeppelin Contracts. Token standards define the interfaces and behaviors that tokens must follow to ensure compatibility with wallets, exchanges, and other applications in the Ethereum ecosystem. OpenZeppelin offers complete, secure implementations of ERC20, ERC721, and ERC1155 token standards along with various extensions to enhance their functionality.

For information about token extensions like voting capabilities, see [Token Extensions](/OpenZeppelin/openzeppelin-contracts/2.4-token-extensions).

## Token Standards Overview

Ethereum token standards emerged to create common interfaces that allow tokens to be managed, transferred, and approved in consistent ways. Each standard serves different use cases:

```mermaid
flowchart TD

ERC20["ERC20<br>Fungible Tokens"]
TokenStandards["Token Standards"]
ERC721["ERC721<br>Non-Fungible Tokens"]
ERC1155["ERC1155<br>Multi-Token Standard"]
ERC20Features["Unsupported markdown: list"]
ERC721Features["Unsupported markdown: list"]
ERC1155Features["Unsupported markdown: list"]

subgraph subGraph0 ["OpenZeppelin Token Standards"]
    ERC20
    TokenStandards
    ERC721
    ERC1155
    ERC20Features
    ERC721Features
    ERC1155Features
    TokenStandards --> ERC20
    TokenStandards --> ERC721
    TokenStandards --> ERC1155
    ERC20 --> ERC20Features
    ERC721 --> ERC721Features
    ERC1155 --> ERC1155Features
end
```

Sources: contracts/token/ERC20/ERC20.sol, contracts/token/ERC721/ERC721.sol, contracts/token/ERC1155/ERC1155.sol, README.md

## Implementation Architecture

OpenZeppelin implements token standards using a modular design pattern. Base contracts implement core functionality while extensions provide additional features:

```mermaid
classDiagram
    class Context {
        #_msgSender()
        #_msgData()
    }
    class ERC20 {
        +name()
        +symbol()
        +decimals()
        +totalSupply()
        +balanceOf(account)
        +transfer(to, value)
        +allowance(owner, spender)
        +approve(spender, value)
        +transferFrom(from, to, value)
        #_update(from, to, value)
        #_mint(account, value)
        #_burn(account, value)
    }
    class ERC721 {
        +balanceOf(owner)
        +ownerOf(tokenId)
        +safeTransferFrom(from, to, tokenId)
        +transferFrom(from, to, tokenId)
        +approve(to, tokenId)
        +getApproved(tokenId)
        +setApprovalForAll(operator, approved)
        +isApprovedForAll(owner, operator)
        #_mint(to, tokenId)
        #_burn(tokenId)
    }
    class ERC1155 {
        +balanceOf(account, id)
        +balanceOfBatch(accounts, ids)
        +setApprovalForAll(operator, approved)
        +isApprovedForAll(account, operator)
        +safeTransferFrom(from, to, id, value, data)
        +safeBatchTransferFrom(from, to, ids, values, data)
        #_mint(to, id, value, data)
        #_burn(from, id, value)
    }
    Context <|-- ERC20
    Context <|-- ERC721
    Context <|-- ERC1155
```

Sources: contracts/token/ERC20/ERC20.sol, contracts/token/ERC721/ERC721.sol, contracts/token/ERC1155/ERC1155.sol

## ERC20: Fungible Tokens

ERC20 is a standard for fungible tokens, where each token is identical to every other token. This makes ERC20 tokens suitable for currencies, voting rights, staking systems, and other use cases where tokens are interchangeable.

### Key Features

* **Fungibility**: Each token is identical and interchangeable
* **Divisibility**: Tokens can be divided into smaller units (configurable via `decimals`)
* **Single Token Type**: A contract handles only one type of token
* **Allowance Mechanism**: Enables third-party transfers

### Implementation Details

The `ERC20` contract provides a complete implementation with these core components:

1. **State Variables**: * `_balances`: Mapping of account addresses to token balances * `_allowances`: Mapping of owner addresses to spender allowances * `_totalSupply`: Total token supply * Token metadata: `_name` and `_symbol`
2. **Core Functions**: * `transfer`: Send tokens directly * `approve`: Allow a spender to withdraw tokens * `transferFrom`: Transfer tokens on behalf of another account * `_update`: Internal function handling token movements * `_mint` & `_burn`: Control token supply

### Example Usage

To create an ERC20 token, you can inherit from the base contract:

```
contract MyToken is ERC20 {
    constructor() ERC20("MyToken", "MTK") {
        _mint(msg.sender, 1000000 * 10 ** decimals());
    }
}
```

Sources: contracts/token/ERC20/ERC20.sol, docs/modules/ROOT/pages/erc20.adoc, docs/modules/ROOT/pages/erc20-supply.adoc

## ERC721: Non-Fungible Tokens

ERC721 defines a standard for non-fungible tokens (NFTs), where each token has unique properties and represents distinct assets. These tokens are ideal for digital collectibles, art, real estate, and other use cases requiring unique identification.

### Key Features

* **Non-Fungibility**: Each token is unique
* **Individual Ownership**: Each token has a single owner
* **Token Metadata**: Optional URI mechanism for off-chain metadata
* **Safety Measures**: Safe transfer functions prevent tokens from being locked in contracts

### Implementation Details

The `ERC721` contract provides these core components:

1. **State Variables**: * `_owners`: Mapping from token ID to owner address * `_balances`: Mapping of owner addresses to token count * `_tokenApprovals`: Per-token approval mapping * `_operatorApprovals`: Approval for all tokens of an owner
2. **Core Functions**: * `ownerOf`: Query the owner of a token * `safeTransferFrom`: Transfer with recipient contract check * `transferFrom`: Transfer without safety check * `approve`: Approve specific token * `setApprovalForAll`: Approve all tokens * `_update`: Central token transfer logic * `_mint` & `_burn`: Create and destroy tokens

### Example Usage

To create an NFT collection:

```javascript
contract GameItem is ERC721 {
    constructor() ERC721("GameItem", "ITM") {}
    
    function awardItem(address player, string memory tokenURI) public returns (uint256) {
        uint256 newItemId = /* generate id */;
        _mint(player, newItemId);
        return newItemId;
    }
}
```

Sources: contracts/token/ERC721/ERC721.sol, docs/modules/ROOT/pages/erc721.adoc

## ERC1155: Multi-Token Standard

ERC1155 is a multi-token standard that can represent both fungible and non-fungible tokens in a single contract. It optimizes gas efficiency through batch operations and simplifies contract management when multiple token types are needed.

### Key Features

* **Multiple Token Types**: Single contract manages many token types
* **Batch Operations**: Transfer or query multiple tokens in one operation
* **Gas Efficiency**: Optimized for handling multiple tokens
* **Semi-Fungibility**: Support for both fungible and non-fungible tokens

### Implementation Details

The `ERC1155` contract implements:

1. **State Variables**: * `_balances`: Double mapping from token ID and account to balance * `_operatorApprovals`: Operator approval mapping * `_uri`: Base URI for token metadata
2. **Core Functions**: * `balanceOf` & `balanceOfBatch`: Query balances * `safeTransferFrom`: Transfer with safety checks * `safeBatchTransferFrom`: Batch transfer with safety checks * `_update`: Core transfer implementation * `_mint` & `_burn`: Create and destroy tokens

### Receiver Pattern

A unique feature of ERC1155 is its receiver pattern. Smart contracts receiving ERC1155 tokens must implement `ERC1155Receiver` interface to prevent tokens from becoming locked:

```mermaid
sequenceDiagram
  participant User
  participant ERC1155 Token
  participant Contract Receiver

  User->>ERC1155 Token: "safeTransferFrom(from, to, id, amount, data)"
  ERC1155 Token->>ERC1155 Token: "Transfer tokens"
  ERC1155 Token->>Contract Receiver: "onERC1155Received(operator, from, id, amount, data)"
  loop [Receiver accepts tokens]
    Contract Receiver-->>ERC1155 Token: "Return magic value (0xf23a6e61)"
    ERC1155 Token-->>User: "Transfer successful"
    Contract Receiver-->>ERC1155 Token: "Revert or wrong return value"
    ERC1155 Token-->>User: "Transfer fails"
  end
```

Sources: contracts/token/ERC1155/ERC1155.sol, docs/modules/ROOT/pages/erc1155.adoc

## Common Extensions

OpenZeppelin provides several extensions that enhance the base token implementations:

### Burnable Tokens

Allow token holders to destroy their tokens.

* **ERC20Burnable**: [contracts/token/ERC20/extensions/ERC20Burnable.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/token/ERC20/extensions/ERC20Burnable.sol)
* **ERC721Burnable**: [contracts/token/ERC721/extensions/ERC721Burnable.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/token/ERC721/extensions/ERC721Burnable.sol)
* **ERC1155Burnable**: [contracts/token/ERC1155/extensions/ERC1155Burnable.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/token/ERC1155/extensions/ERC1155Burnable.sol)

### Pausable Tokens

Allow administrators to pause all token transfers in case of emergencies.

* **ERC20Pausable**
* **ERC721Pausable**
* **ERC1155Pausable**: [contracts/token/ERC1155/extensions/ERC1155Pausable.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/token/ERC1155/extensions/ERC1155Pausable.sol)

### Supply Tracking

Extensions for managing token supply:

* **ERC20Capped**: Sets a maximum cap on the total supply
* **ERC20Mintable**: Adds minting capability with proper access control

### Token Metadata

* **ERC721URIStorage**: Enhanced metadata URI storage for NFTs
* **ERC1155URI**: Metadata URI functionality for ERC1155 tokens

Sources: contracts/token/ERC721/extensions/ERC721Burnable.sol, contracts/token/ERC1155/extensions/ERC1155Burnable.sol, contracts/token/ERC1155/extensions/ERC1155Pausable.sol

## Implementation Patterns

OpenZeppelin token implementations follow several key patterns:

### Internal Functions

Core token operations are implemented as internal functions to allow for extension:

| Internal Function | Purpose | Token Type |
| --- | --- | --- |
| `_update` | Core logic for token movement | ERC20, ERC721, ERC1155 |
| `_mint` | Create new tokens | ERC20, ERC721, ERC1155 |
| `_burn` | Destroy existing tokens | ERC20, ERC721, ERC1155 |
| `_approve` | Manage approvals | ERC20, ERC721 |
| `_setURI` | Set metadata URI | ERC721, ERC1155 |

### Events

All token standards emit events to notify off-chain applications of on-chain activity:

| Standard | Events |
| --- | --- |
| ERC20 | `Transfer`, `Approval` |
| ERC721 | `Transfer`, `Approval`, `ApprovalForAll` |
| ERC1155 | `TransferSingle`, `TransferBatch`, `ApprovalForAll`, `URI` |

### Error Handling

OpenZeppelin uses custom errors for gas-efficient error reporting and better debugging:

```mermaid
flowchart TD

ERC20Errors["ERC20 Errors<br>- ERC20InsufficientBalance<br>- ERC20InvalidSender<br>- ERC20InvalidReceiver<br>- ERC20InsufficientAllowance"]
ERC721Errors["ERC721 Errors<br>- ERC721NonexistentToken<br>- ERC721IncorrectOwner<br>- ERC721InvalidReceiver<br>- ERC721InsufficientApproval"]
ERC1155Errors["ERC1155 Errors<br>- ERC1155InsufficientBalance<br>- ERC1155InvalidSender<br>- ERC1155InvalidReceiver<br>- ERC1155MissingApprovalForAll"]

subgraph subGraph0 ["Common Token Errors"]
    ERC20Errors
    ERC721Errors
    ERC1155Errors
end
```

Sources: contracts/token/ERC20/ERC20.sol, contracts/token/ERC721/ERC721.sol, contracts/token/ERC1155/ERC1155.sol

## Security Considerations

When using token standards, consider these security best practices:

1. **Approve with Caution**: ERC20's `approve` can be vulnerable to race conditions. Use `increaseAllowance`/`decreaseAllowance` when possible.
2. **Safe Transfers**: Always use `safeTransferFrom` with ERC721 and ERC1155 to prevent tokens from being locked in non-supporting contracts.
3. **Supply Management**: Control who can mint and burn tokens, typically using access control mechanisms.
4. **Decimals Handling**: ERC20's `decimals` affects display only, but all operations must account for the actual precision.
5. **ERC1155 IDs**: Use consistent ID generation for ERC1155 tokens to avoid collisions between fungible and non-fungible assets.

Sources: contracts/token/ERC20/ERC20.sol, contracts/token/ERC721/ERC721.sol, contracts/token/ERC1155/ERC1155.sol, docs/modules/ROOT/pages/erc20.adoc, SECURITY.md

## Upgrading Best Practices

When upgrading token implementations, follow these practices:

1. Always maintain compatibility with the standard's required interfaces
2. Add new functionality through extensions rather than modifying base implementations
3. Consider using proxy patterns if token upgrade capability is required
4. Test thoroughly against standard interfaces to ensure continued compatibility

Sources: README.md, RELEASING.md