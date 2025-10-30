# Access Control

> **Relevant source files**
> * [README.md](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/README.md)
> * [RELEASING.md](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/RELEASING.md)
> * [SECURITY.md](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/SECURITY.md)
> * [audits/2017-03.md](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/audits/2017-03.md)
> * [certora/README.md](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/certora/README.md)
> * [certora/specs/AccessControlDefaultAdminRules.spec](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/certora/specs/AccessControlDefaultAdminRules.spec)
> * [certora/specs/ERC20FlashMint.spec](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/certora/specs/ERC20FlashMint.spec)
> * [contracts/access/AccessControl.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/access/AccessControl.sol)
> * [docs/modules/ROOT/pages/access-control.adoc](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/docs/modules/ROOT/pages/access-control.adoc)
> * [docs/modules/ROOT/pages/erc1155.adoc](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/docs/modules/ROOT/pages/erc1155.adoc)
> * [docs/modules/ROOT/pages/erc20-supply.adoc](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/docs/modules/ROOT/pages/erc20-supply.adoc)
> * [docs/modules/ROOT/pages/erc20.adoc](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/docs/modules/ROOT/pages/erc20.adoc)
> * [docs/modules/ROOT/pages/erc4626.adoc](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/docs/modules/ROOT/pages/erc4626.adoc)
> * [docs/modules/ROOT/pages/erc721.adoc](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/docs/modules/ROOT/pages/erc721.adoc)
> * [docs/modules/ROOT/pages/extending-contracts.adoc](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/docs/modules/ROOT/pages/extending-contracts.adoc)
> * [docs/modules/ROOT/pages/governance.adoc](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/docs/modules/ROOT/pages/governance.adoc)
> * [docs/modules/ROOT/pages/index.adoc](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/docs/modules/ROOT/pages/index.adoc)
> * [test/access/AccessControl.behavior.js](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/test/access/AccessControl.behavior.js)
> * [test/access/AccessControl.test.js](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/test/access/AccessControl.test.js)

Access control is a crucial component of secure smart contract development, determining which accounts have permission to execute specific functions. OpenZeppelin Contracts provides several mechanisms for implementing access control in your contracts, ranging from simple ownership models to complex role-based systems. This page documents the different access control options available in the library, their implementations, and usage patterns.

For governance-specific access control implementations, see [Governance](/OpenZeppelin/openzeppelin-contracts/4-governance).

## Overview of Access Control Mechanisms

OpenZeppelin Contracts offers four primary access control mechanisms, each designed for different levels of complexity and security requirements:

```mermaid
flowchart TD

Ownable["Ownable<br>Simple ownership model"]
AccessControl["AccessControl<br>Role-based access control"]
AccessManager["AccessManager<br>Centralized permission management"]
TimelockController["TimelockController<br>Delayed operation execution"]

TimelockController --> Ownable
TimelockController --> AccessControl
TimelockController --> AccessManager

subgraph subGraph1 ["Security Enhancement"]
    TimelockController
end

subgraph subGraph0 ["Access Control Mechanisms"]
    Ownable
    AccessControl
    AccessManager
end
```

Sources: [docs/modules/ROOT/pages/access-control.adoc L1-L13](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/docs/modules/ROOT/pages/access-control.adoc#L1-L13)

 [README.md L11-L13](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/README.md#L11-L13)

## Ownable

`Ownable` provides a basic access control mechanism with a single account (owner) that can perform administrative tasks. Functions can be made owner-only using the `onlyOwner` modifier.

### Implementation

```mermaid
classDiagram
    class Ownable {
        -address _owner
        +constructor(address initialOwner)
        +owner() view returns(address)
        +onlyOwner()
        +transferOwnership(address newOwner)
        +renounceOwnership()
        #_transferOwnership(address newOwner)
        #_checkOwner()
    }
```

The `Ownable` contract maintains an internal `_owner` state variable and provides:

* `onlyOwner` modifier to restrict function access
* Functions to transfer or renounce ownership
* A view function to check the current owner

### Usage Example

```

```

### Extensions

* **Ownable2Step**: Adds a two-step process for ownership transfer where the new owner must explicitly accept the transfer by calling `acceptOwnership()`

Sources: [docs/modules/ROOT/pages/access-control.adoc L5-L27](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/docs/modules/ROOT/pages/access-control.adoc#L5-L27)

## AccessControl

`AccessControl` implements role-based access control (RBAC) where multiple roles can be defined, each with different permissions. Each role has an admin role that can grant and revoke it.

### Implementation

```mermaid
classDiagram
    class AccessControl {
        +DEFAULT_ADMIN_ROLE: bytes32
        -_roles: mapping(bytes32 => RoleData)
        +onlyRole(bytes32)
        +hasRole(bytes32, address) view returns(bool)
        +_checkRole(bytes32)
        +_checkRole(bytes32, address)
        +getRoleAdmin(bytes32) view returns(bytes32)
        +grantRole(bytes32, address)
        +revokeRole(bytes32, address)
        +renounceRole(bytes32, address)
        #_setRoleAdmin(bytes32, bytes32)
        #_grantRole(bytes32, address) returns(bool)
        #_revokeRole(bytes32, address) returns(bool)
    }
    class RoleData {
        +bytes32 adminRole
        +mapping(address => bool) : hasRole
    }
    AccessControl *-- RoleData : contains
```

Key features:

* Roles are identified by their `bytes32` identifier (typically using `keccak256`)
* `DEFAULT_ADMIN_ROLE` (value `0x00`) is the default admin for all roles
* `onlyRole` modifier restricts function access to accounts with a specific role
* Each role has an admin role that can grant and revoke it

### Usage Example

```

```

### Role Management

By default, the `DEFAULT_ADMIN_ROLE` can grant and revoke any role. Roles are managed through the following functions:

* `grantRole(bytes32 role, address account)`: Grants a role to an account
* `revokeRole(bytes32 role, address account)`: Revokes a role from an account
* `renounceRole(bytes32 role, address callerConfirmation)`: Allows an account to give up a role

### Extensions

* **AccessControlEnumerable**: Adds on-chain enumeration of role members through `getRoleMember(role, index)` and `getRoleMemberCount(role)`
* **AccessControlDefaultAdminRules**: Enhances security for the default admin role with delayed transfers and a single admin account

Sources: [contracts/access/AccessControl.sol L10-L209](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/access/AccessControl.sol#L10-L209)

 [docs/modules/ROOT/pages/access-control.adoc L32-L99](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/docs/modules/ROOT/pages/access-control.adoc#L32-L99)

 [test/access/AccessControl.behavior.js L12-L225](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/test/access/AccessControl.behavior.js#L12-L225)

## AccessManager

`AccessManager` provides centralized permission management for multiple contracts. It stores all permissions in a single contract, making systems easier to audit and maintain.

### Implementation

```mermaid
flowchart TD

Roles["Roles<br>(uint64 identifiers)"]
Accounts["Accounts<br>(address)"]
Targets["Target Contracts<br>(address)"]
Functions["Function Selectors<br>(bytes4)"]

subgraph subGraph0 ["AccessManager Contract"]
    Roles
    Accounts
    Targets
    Functions
    Accounts --> Roles
    Targets --> Functions
    Functions --> Roles
    Accounts --> Roles
end
```

Key features:

* Roles are numerical identifiers (uint64, with 0 reserved for `ADMIN_ROLE`)
* Each function selector in each target contract is assigned to a role
* Accounts are assigned roles with optional execution delays
* Role operations can have scheduling delays
* Targets can be temporarily closed during emergencies

### Integration with Target Contracts

Contracts that want to use `AccessManager` should inherit from `AccessManaged`:

```mermaid
classDiagram
    class AccessManaged {
        -IAuthority _authority
        +constructor(address initialAuthority)
        +authority() view returns(address)
        +restricted()
        #_setAuthority(address newAuthority)
    }
    class MyContract {
        +restrictedFunction()
    }
    AccessManaged <|-- MyContract : inherits
```

The `restricted` modifier checks with the `AccessManager` if the caller has permission to execute the function.

### Usage Example

```

```

Sources: [docs/modules/ROOT/pages/access-control.adoc L140-L236](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/docs/modules/ROOT/pages/access-control.adoc#L140-L236)

## TimelockController

`TimelockController` introduces a delay between proposing and executing administrative actions, providing a safety mechanism for critical operations.

### Implementation

```mermaid
sequenceDiagram
  participant Proposer
  participant TimelockController
  participant Executor
  participant TargetContract

  Proposer->>TimelockController: schedule(target, value, data, delay)
  note over TimelockController: Operation pending with
  note over TimelockController: Wait for delay period
  Executor->>TimelockController: execute(target, value, data)
  TimelockController->>TargetContract: Execute operation
```

Key components:

* **Roles**: * **PROPOSER_ROLE**: Can schedule operations * **EXECUTOR_ROLE**: Can execute operations after the delay * **ADMIN_ROLE**: Can manage roles (granted to the timelock itself)
* **Security features**: * Enforced minimum delay * Operation hashing to prevent front-running * Role separation for security

### Integration with Access Control

`TimelockController` can be used with any access control mechanism by transferring control to it:

1. With `Ownable`:

```

```

1. With `AccessControl`:

```

```

1. With `AccessManager`:

```

```

Sources: [docs/modules/ROOT/pages/access-control.adoc L106-L139](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/docs/modules/ROOT/pages/access-control.adoc#L106-L139)

 [docs/modules/ROOT/pages/governance.adoc L83-L95](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/docs/modules/ROOT/pages/governance.adoc#L83-L95)

## Best Practices

1. **Choose the appropriate mechanism**: * Use `Ownable` for simple contracts with a single admin * Use `AccessControl` for contracts requiring multiple roles * Use `AccessManager` for systems with multiple contracts * Add `TimelockController` for critical operations
2. **Security considerations**: * Follow the principle of least privilege * Use multi-signature wallets or DAOs for critical roles * Monitor events to track permission changes * Test access control logic thoroughly
3. **Common integration patterns**: * Token contracts with minter and pauser roles * Proxy contracts with upgrader role * Treasury contracts with spender role

```mermaid
flowchart TD

AC["Access Control"]
Tokens["Token Contracts<br>(ERC20, ERC721, ERC1155)"]
Proxies["Proxy Contracts<br>(Transparent, UUPS)"]
Gov["Governance<br>(Governor)"]

subgraph subGraph0 ["Smart Contract System"]
    AC
    Tokens
    Proxies
    Gov
    AC --> Tokens
    AC --> Proxies
    AC --> Gov
    Tokens --> AC
    Proxies --> AC
    Gov --> AC
end
```

Sources: [SECURITY.md L1-L13](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/SECURITY.md#L1-L13)

 [docs/modules/ROOT/pages/access-control.adoc L3-L4](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/docs/modules/ROOT/pages/access-control.adoc#L3-L4)

 [docs/modules/ROOT/pages/erc721.adoc L9](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/docs/modules/ROOT/pages/erc721.adoc#L9-L9)

 [docs/modules/ROOT/pages/extending-contracts.adoc L15-L52](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/docs/modules/ROOT/pages/extending-contracts.adoc#L15-L52)