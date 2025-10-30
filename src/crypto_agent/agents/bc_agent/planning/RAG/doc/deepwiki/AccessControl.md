# AccessControl

> **Relevant source files**
> * [contracts/access/AccessControl.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/access/AccessControl.sol)
> * [test/access/AccessControl.behavior.js](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/test/access/AccessControl.behavior.js)
> * [test/access/AccessControl.test.js](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/test/access/AccessControl.test.js)

AccessControl is a lightweight, role-based access control implementation that allows smart contracts to manage permissions using a flexible role system. It provides a mechanism to restrict function access to accounts with specific roles, enabling fine-grained permission management for complex authorization requirements.

For a simpler ownership-based access control mechanism, see [Ownable](/OpenZeppelin/openzeppelin-contracts/3.1-ownable). For more advanced access control with time-based management capabilities, see [AccessManager](/OpenZeppelin/openzeppelin-contracts/3.3-accessmanager).

## Core Concepts

AccessControl implements a role-based permission system with the following key components:

```mermaid
flowchart TD

DefaultAdminRole["DEFAULT_ADMIN_ROLE (0x00)"]
CustomRole1["MY_ROLE (keccak256('MY_ROLE'))"]
CustomRole2["MINTER_ROLE (keccak256('MINTER_ROLE'))"]
Roles["Roles (bytes32)"]
Accounts["Accounts (address)"]
AdminRoles["Admin Roles (bytes32)"]

subgraph subGraph1 ["Default Structure"]
    DefaultAdminRole
    CustomRole1
    CustomRole2
    DefaultAdminRole --> CustomRole1
    DefaultAdminRole --> CustomRole2
end

subgraph subGraph0 ["AccessControl Structure"]
    Roles
    Accounts
    AdminRoles
    Roles --> Accounts
    Roles --> AdminRoles
    AdminRoles --> Roles
end
```

Sources: [contracts/access/AccessControl.sol L47-L57](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/access/AccessControl.sol#L47-L57)

 [contracts/access/AccessControl.sol L106-L108](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/access/AccessControl.sol#L106-L108)

### Roles

* **Role Identifiers**: Roles are identified by `bytes32` values, typically defined as public constants (e.g., `bytes32 public constant MY_ROLE = keccak256("MY_ROLE")`)
* **Default Admin Role**: The special role `DEFAULT_ADMIN_ROLE` (value `0x00`) is the default admin for all roles
* **Account Assignment**: Any address can be assigned any number of roles
* **Role Hierarchies**: Roles can have customized admin roles, creating hierarchical permission structures

## Data Structure

AccessControl uses a compact data structure to store role assignments and admin relationships:

```mermaid
classDiagram
    class AccessControl {
        +bytes32 DEFAULT_ADMIN_ROLE
        -mapping(bytes32 role => RoleData) : _roles
        +hasRole(bytes32, address)
        +getRoleAdmin(bytes32)
        +grantRole(bytes32, address)
        +revokeRole(bytes32, address)
        +renounceRole(bytes32, address)
    }
    class RoleData {
        +bytes32 adminRole
        +mapping(address => bool) : hasRole
    }
    AccessControl *-- RoleData : contains
```

Sources: [contracts/access/AccessControl.sol L50-L55](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/access/AccessControl.sol#L50-L55)

 [contracts/access/AccessControl.sol L78-L80](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/access/AccessControl.sol#L78-L80)

 [contracts/access/AccessControl.sol L106-L108](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/access/AccessControl.sol#L106-L108)

The `_roles` mapping stores:

* Which addresses have been granted each role
* Which role acts as the admin role for each role

## Core Operations

### Role Checking

```mermaid
flowchart TD

Start["Function Call with onlyRole(roleId)"]
CheckRole["_checkRole(roleId, msg.sender)"]
HasRole["hasRole(roleId, account)?"]
Allow["Allow Function Execution"]
Revert["Revert with AccessControlUnauthorizedAccount"]

Start --> CheckRole
CheckRole --> HasRole
HasRole --> Allow
HasRole --> Revert
```

Sources: [contracts/access/AccessControl.sol L63-L66](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/access/AccessControl.sol#L63-L66)

 [contracts/access/AccessControl.sol L86-L97](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/access/AccessControl.sol#L86-L97)

### Role Management

```mermaid
flowchart TD

SetAdmin["_setRoleAdmin(roleId, adminRoleId)"]
UpdateAdmin["_roles[roleId].adminRole = adminRoleId"]
EmitEvent4["Emit RoleAdminChanged event"]
Revoke["revokeRole(roleId, account)"]
CheckAdmin2["Caller has admin role?"]
InternalRevoke["_revokeRole(roleId, account)"]
EmitEvent2["Emit RoleRevoked event"]
Renounce["renounceRole(roleId, caller)"]
CheckCaller["caller == msg.sender?"]
InternalRevoke2["_revokeRole(roleId, caller)"]
RevertBadConfirmation["Revert with AccessControlBadConfirmation"]
EmitEvent3["Emit RoleRevoked event"]
Grant["grantRole(roleId, account)"]
CheckAdmin["Caller has admin role?"]
InternalGrant["_grantRole(roleId, account)"]
EmitEvent["Emit RoleGranted event"]

subgraph subGraph2 ["Admin Configuration"]
    SetAdmin
    UpdateAdmin
    EmitEvent4
    SetAdmin --> UpdateAdmin
    UpdateAdmin --> EmitEvent4
end

subgraph subGraph1 ["Role Removal"]
    Revoke
    CheckAdmin2
    InternalRevoke
    EmitEvent2
    Renounce
    CheckCaller
    InternalRevoke2
    RevertBadConfirmation
    EmitEvent3
    Revoke --> CheckAdmin2
    CheckAdmin2 --> InternalRevoke
    InternalRevoke --> EmitEvent2
    Renounce --> CheckCaller
    CheckCaller --> InternalRevoke2
    CheckCaller --> RevertBadConfirmation
    InternalRevoke2 --> EmitEvent3
end

subgraph subGraph0 ["Role Assignment"]
    Grant
    CheckAdmin
    InternalGrant
    EmitEvent
    Grant --> CheckAdmin
    CheckAdmin --> InternalGrant
    InternalGrant --> EmitEvent
end
```

Sources: [contracts/access/AccessControl.sol L122-L163](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/access/AccessControl.sol#L122-L163)

 [contracts/access/AccessControl.sol L170-L208](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/access/AccessControl.sol#L170-L208)

## Usage Guide

### Setting Up Roles

To define and use roles in your contract:

1. Define role constants:

```
bytes32 public constant ADMIN_ROLE = keccak256("ADMIN_ROLE");
bytes32 public constant MINTER_ROLE = keccak256("MINTER_ROLE");
```

1. Grant initial roles during construction or initialization:

```
constructor() {
    _grantRole(DEFAULT_ADMIN_ROLE, msg.sender);
    _grantRole(MINTER_ROLE, msg.sender);
}
```

1. Protect functions using the `onlyRole` modifier:

```javascript
function mint(address to, uint256 amount) public onlyRole(MINTER_ROLE) {
    _mint(to, amount);
}
```

Sources: [contracts/access/AccessControl.sol L16-L33](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/access/AccessControl.sol#L16-L33)

 [contracts/access/AccessControl.sol L63-L66](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/access/AccessControl.sol#L63-L66)

### Custom Admin Roles

To set up custom admin roles for different roles:

```
// Make the ADMIN_ROLE the admin role for MINTER_ROLE
_setRoleAdmin(MINTER_ROLE, ADMIN_ROLE);

// Now only accounts with ADMIN_ROLE can grant and revoke MINTER_ROLE
```

Sources: [contracts/access/AccessControl.sol L170-L174](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/access/AccessControl.sol#L170-L174)

### Self-Renunciation Pattern

Accounts can give up their roles to protect against compromised accounts:

```
// Account gives up their own minter role
accessControlInstance.renounceRole(MINTER_ROLE, msg.sender);
```

Sources: [contracts/access/AccessControl.sol L141-L163](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/access/AccessControl.sol#L141-L163)

## API Reference

| Function | Description | Access Restriction |
| --- | --- | --- |
| `hasRole(bytes32 role, address account)` | Checks if an account has a role | None |
| `getRoleAdmin(bytes32 role)` | Gets the admin role for a role | None |
| `grantRole(bytes32 role, address account)` | Grants a role to an account | Only role admin |
| `revokeRole(bytes32 role, address account)` | Revokes a role from an account | Only role admin |
| `renounceRole(bytes32 role, address account)` | Allows an account to renounce their role | Only the account itself |

Sources: [contracts/access/AccessControl.sol L78-L163](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/access/AccessControl.sol#L78-L163)

### Events

| Event | Description |
| --- | --- |
| `RoleGranted(bytes32 role, address account, address sender)` | Emitted when a role is granted |
| `RoleRevoked(bytes32 role, address account, address sender)` | Emitted when a role is revoked |
| `RoleAdminChanged(bytes32 role, bytes32 previousAdminRole, bytes32 newAdminRole)` | Emitted when a role's admin role is changed |

Sources: [contracts/access/AccessControl.sol L183-L208](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/access/AccessControl.sol#L183-L208)

 [contracts/access/AccessControl.sol L170-L174](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/access/AccessControl.sol#L170-L174)

### Modifiers

| Modifier | Description |
| --- | --- |
| `onlyRole(bytes32 role)` | Restricts function access to accounts with the specified role |

Sources: [contracts/access/AccessControl.sol L63-L66](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/access/AccessControl.sol#L63-L66)

## Integration with Other Systems

AccessControl can be integrated with other OpenZeppelin components:

```mermaid
flowchart TD

AccessControl["AccessControl"]
Tokens["Token Contracts<br>(ERC20, ERC721, ERC1155)"]
Governor["Governor"]
TimelockController["TimelockController"]
CustomContracts["Your Smart Contracts"]

AccessControl --> CustomContracts

subgraph subGraph0 ["OpenZeppelin Contracts"]
    AccessControl
    Tokens
    Governor
    TimelockController
    AccessControl --> Tokens
    AccessControl --> Governor
    AccessControl --> TimelockController
end
```

Sources: [contracts/access/AccessControl.sol L1-L209](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/access/AccessControl.sol#L1-L209)

## Common Usage Patterns

### Token Minting Control

```javascript
contract MyToken is ERC20, AccessControl {
    bytes32 public constant MINTER_ROLE = keccak256("MINTER_ROLE");
    
    constructor() ERC20("MyToken", "MTK") {
        _grantRole(DEFAULT_ADMIN_ROLE, msg.sender);
        _grantRole(MINTER_ROLE, msg.sender);
    }
    
    function mint(address to, uint256 amount) public onlyRole(MINTER_ROLE) {
        _mint(to, amount);
    }
}
```

### Multiple Admin Levels

```
contract MultiTierAdmin is AccessControl {
    bytes32 public constant LEVEL1_ADMIN = keccak256("LEVEL1_ADMIN");
    bytes32 public constant LEVEL2_ADMIN = keccak256("LEVEL2_ADMIN");
    bytes32 public constant OPERATOR_ROLE = keccak256("OPERATOR_ROLE");
    
    constructor() {
        _grantRole(DEFAULT_ADMIN_ROLE, msg.sender);
        _grantRole(LEVEL1_ADMIN, msg.sender);
        
        // Set up admin hierarchy
        _setRoleAdmin(LEVEL1_ADMIN, DEFAULT_ADMIN_ROLE);
        _setRoleAdmin(LEVEL2_ADMIN, LEVEL1_ADMIN);
        _setRoleAdmin(OPERATOR_ROLE, LEVEL2_ADMIN);
    }
}
```

Sources: [contracts/access/AccessControl.sol L25-L42](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/access/AccessControl.sol#L25-L42)

## Security Considerations

* The `DEFAULT_ADMIN_ROLE` is its own admin, meaning accounts with this role can grant and revoke it
* For enhanced security of the default admin role, consider using [AccessControlDefaultAdminRules](/OpenZeppelin/openzeppelin-contracts/3.3-accessmanager)
* Role assignments don't expire automatically - they remain until explicitly revoked
* Consider using explicit role checks instead of inheritance when possible to maintain clear permission boundaries

Sources: [contracts/access/AccessControl.sol L44-L47](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/access/AccessControl.sol#L44-L47)