# Ownable

> **Relevant source files**
> * [README.md](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/README.md)
> * [RELEASING.md](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/RELEASING.md)
> * [SECURITY.md](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/SECURITY.md)
> * [audits/2017-03.md](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/audits/2017-03.md)
> * [certora/README.md](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/certora/README.md)
> * [certora/specs/AccessControlDefaultAdminRules.spec](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/certora/specs/AccessControlDefaultAdminRules.spec)
> * [certora/specs/ERC20FlashMint.spec](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/certora/specs/ERC20FlashMint.spec)
> * [contracts/utils/ReentrancyGuard.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/utils/ReentrancyGuard.sol)
> * [docs/modules/ROOT/pages/access-control.adoc](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/docs/modules/ROOT/pages/access-control.adoc)
> * [docs/modules/ROOT/pages/erc1155.adoc](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/docs/modules/ROOT/pages/erc1155.adoc)
> * [docs/modules/ROOT/pages/erc20-supply.adoc](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/docs/modules/ROOT/pages/erc20-supply.adoc)
> * [docs/modules/ROOT/pages/erc20.adoc](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/docs/modules/ROOT/pages/erc20.adoc)
> * [docs/modules/ROOT/pages/erc4626.adoc](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/docs/modules/ROOT/pages/erc4626.adoc)
> * [docs/modules/ROOT/pages/erc721.adoc](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/docs/modules/ROOT/pages/erc721.adoc)
> * [docs/modules/ROOT/pages/extending-contracts.adoc](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/docs/modules/ROOT/pages/extending-contracts.adoc)
> * [docs/modules/ROOT/pages/governance.adoc](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/docs/modules/ROOT/pages/governance.adoc)
> * [docs/modules/ROOT/pages/index.adoc](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/docs/modules/ROOT/pages/index.adoc)

Ownable is a simple access control mechanism that provides a fundamental method for restricting function calls to a single account, designated as the contract's "owner". It serves as the most basic approach to access control in smart contracts, focused on clarity and simplicity.

For more complex access control mechanisms with multiple roles, see [AccessControl](/OpenZeppelin/openzeppelin-contracts/3.2-accesscontrol) or for advanced permission coordination across multiple contracts, see [AccessManager](/OpenZeppelin/openzeppelin-contracts/3.3-accessmanager).

## Purpose and Use Cases

Ownable provides a straightforward way to implement ownership in contracts where a single administrative user is sufficient. This pattern is widely used for:

* Contracts requiring basic administrative functions
* Early development and prototyping
* Simple applications where ownership is straightforward
* Contracts that need a clean, minimal access control solution

The Ownable contract establishes a clear authority structure where a single account has exclusive rights to perform administrative operations.

Sources:

* [docs/modules/ROOT/pages/access-control.adoc L5-L10](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/docs/modules/ROOT/pages/access-control.adoc#L5-L10)
* [docs/modules/ROOT/pages/index.adoc L6](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/docs/modules/ROOT/pages/index.adoc#L6-L6)

## Core Functionality

### Owner Address

At deployment, the contract's `owner` is set to the provided `initialOwner` address. This address has exclusive permission to call functions with the `onlyOwner` modifier.

### onlyOwner Modifier

```javascript
function sensitiveFunction() public onlyOwner {
    // Only the owner can execute this code
}
```

The `onlyOwner` modifier restricts function access to the contract owner, reverting transactions if called by any other account.

### Ownership Management

Ownable provides two key functions for ownership management:

1. `transferOwnership(address newOwner)` - Transfers ownership to a new account
2. `renounceOwnership()` - Relinquishes control by setting the owner to the zero address

Sources:

* [docs/modules/ROOT/pages/access-control.adoc L16-L22](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/docs/modules/ROOT/pages/access-control.adoc#L16-L22)

## Ownership Lifecycle

```

```

This diagram shows how ownership can be transferred between accounts or permanently renounced.

Sources:

* [docs/modules/ROOT/pages/access-control.adoc L16-L22](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/docs/modules/ROOT/pages/access-control.adoc#L16-L22)

## Extension: Ownable2Step

Ownable2Step is an extension of Ownable that adds a safety mechanism to ownership transfers. Rather than directly transferring ownership, it uses a two-step process:

1. Current owner calls `transferOwnership(address)`
2. New owner must explicitly accept by calling `acceptOwnership()`

This prevents accidental transfers to incorrect addresses or addresses that can't interact with the contract.

```

```

Sources:

* [docs/modules/ROOT/pages/access-control.adoc L25](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/docs/modules/ROOT/pages/access-control.adoc#L25-L25)

## Security Considerations

### Renouncing Ownership Risks

When `renounceOwnership()` is called, the owner address is set to `address(0)`, meaning no address can execute functions with the `onlyOwner` modifier. This action is **irreversible** and should be used with extreme caution, as it can permanently lock administrative functions.

### Using Contracts as Owners

The owner of an Ownable contract can be another contract, such as:

* A multisig wallet (like Gnosis Safe)
* A DAO governance contract
* A custom contract with additional access rules

This pattern adds layers of security and can mitigate the risks of a single private key being compromised.

```mermaid
flowchart TD

Simple["Ownable<br>(Single owner)"]
Advanced["AccessControl<br>(Multiple roles)"]
Manager["AccessManager<br>(System-wide control)"]
Ownable["MyOwnableContract"]
MultiSig["MultiSig Wallet"]
DAO["DAO Governance"]
Custom["Custom Controller"]

subgraph subGraph1 ["Access Control Hierarchy"]
    Simple
    Advanced
    Manager
    Simple --> Advanced
    Advanced --> Manager
end

subgraph subGraph0 ["Access Control Structure"]
    Ownable
    MultiSig
    DAO
    Custom
    MultiSig --> Ownable
    DAO --> Ownable
    Custom --> Ownable
end
```

Sources:

* [docs/modules/ROOT/pages/access-control.adoc L23-L29](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/docs/modules/ROOT/pages/access-control.adoc#L23-L29)
* [README.md L82-L87](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/README.md#L82-L87)

## Integration

To use Ownable in your contract:

```javascript
import {Ownable} from "@openzeppelin/contracts/access/Ownable.sol";

contract MyContract is Ownable {
    constructor(address initialOwner) Ownable(initialOwner) {
        // Additional construction logic if needed
    }
    
    function restrictedFunction() public onlyOwner {
        // Only the owner can execute this function
    }
}
```

The constructor takes an `initialOwner` parameter that becomes the contract owner.

Sources:

* [docs/modules/ROOT/pages/access-control.adoc L12-L14](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/docs/modules/ROOT/pages/access-control.adoc#L12-L14)
* [README.md L50-L63](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/README.md#L50-L63)

## Comparison with Other Access Control Mechanisms

| Feature | Ownable | Ownable2Step | AccessControl | AccessManager |
| --- | --- | --- | --- | --- |
| Privileged roles | 1 (owner) | 1 (owner) | Multiple roles | Multiple roles |
| Transfer mechanism | Direct | Two-step | Role-based | Advanced with delays |
| Security level | Basic | Improved | Medium | High |
| Complexity | Low | Low | Medium | High |
| Use case | Simple contracts | Contracts with value at risk | Complex permissions | Enterprise systems |

Sources:

* [docs/modules/ROOT/pages/access-control.adoc L31-L237](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/docs/modules/ROOT/pages/access-control.adoc#L31-L237)

## Position in OpenZeppelin's Access Control System

```mermaid
flowchart TD

Ownable["Ownable<br>(Simple ownership)"]
AccessControl["AccessControl<br>(Role-based)"]
AccessManager["AccessManager<br>(Advanced management)"]
SingleOwner["Single owner account"]
TransferOwnership["transferOwnership"]
RenounceOwnership["renounceOwnership"]
OnlyOwner["onlyOwner modifier"]
Ownable2Step["Ownable2Step<br>(2-step ownership transfer)"]
TokenContracts["Token Contracts"]
Governance["Governance"]
Proxies["Proxy Contracts"]

Ownable --> SingleOwner
Ownable --> TransferOwnership
Ownable --> RenounceOwnership
Ownable --> OnlyOwner
Ownable --> Ownable2Step
Ownable --> TokenContracts
Ownable --> Governance
Ownable --> Proxies

subgraph SecuredComponents ["SecuredComponents"]
    TokenContracts
    Governance
    Proxies
end

subgraph Extensions ["Extensions"]
    Ownable2Step
end

subgraph AccessControlSystem ["AccessControlSystem"]
    Ownable
    AccessControl
    AccessManager
end
```

Sources:

* [docs/modules/ROOT/pages/access-control.adoc L5-L29](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/docs/modules/ROOT/pages/access-control.adoc#L5-L29)