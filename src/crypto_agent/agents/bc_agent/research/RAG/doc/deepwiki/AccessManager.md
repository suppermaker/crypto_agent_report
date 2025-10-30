# AccessManager

> **Relevant source files**
> * [certora/diff/access_manager_AccessManager.sol.patch](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/certora/diff/access_manager_AccessManager.sol.patch)
> * [contracts/access/manager/AccessManaged.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/access/manager/AccessManaged.sol)
> * [contracts/access/manager/AccessManager.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/access/manager/AccessManager.sol)
> * [contracts/access/manager/IAccessManaged.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/access/manager/IAccessManaged.sol)
> * [contracts/access/manager/IAccessManager.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/access/manager/IAccessManager.sol)
> * [contracts/access/manager/IAuthority.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/access/manager/IAuthority.sol)
> * [contracts/governance/extensions/GovernorTimelockAccess.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/governance/extensions/GovernorTimelockAccess.sol)
> * [contracts/mocks/AccessManagedTarget.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/mocks/AccessManagedTarget.sol)
> * [contracts/mocks/AccessManagerMock.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/mocks/AccessManagerMock.sol)
> * [contracts/utils/types/Time.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/utils/types/Time.sol)
> * [test/access/manager/AccessManager.test.js](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/test/access/manager/AccessManager.test.js)
> * [test/governance/extensions/GovernorTimelockAccess.test.js](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/test/governance/extensions/GovernorTimelockAccess.test.js)

The AccessManager is a central contract for managing permissions across a system of contracts. It provides a sophisticated role-based access control system with support for delayed operations, fine-grained function-level permissions, and governance capabilities. This page explains how AccessManager works and how it can be integrated with other contracts in your system.

For simpler permission models, see [Ownable](/OpenZeppelin/openzeppelin-contracts/3.1-ownable) or [AccessControl](/OpenZeppelin/openzeppelin-contracts/3.2-accesscontrol).

## Overview

AccessManager allows system administrators to define roles, assign them to accounts, and specify which roles are required to call specific functions on target contracts. It features:

* Role-based access control with admin and guardian hierarchies
* Function-level permission granularity
* Delays for role assignments and administrative actions
* Scheduling system for time-delayed operations
* Target contract management

**Title: AccessManager Core Architecture**

```mermaid
flowchart TD

Roles["Role Management"]
Targets["Target Management"]
Scheduling["Operation Scheduling"]
AccessManaged1["AccessManaged Contract 1"]
AccessManaged2["AccessManaged Contract 2"]

Targets --> AccessManaged1
Targets --> AccessManaged2
AccessManaged1 --> Scheduling
AccessManaged2 --> Scheduling

subgraph subGraph1 ["Target Contracts"]
    AccessManaged1
    AccessManaged2
end

subgraph subGraph0 ["AccessManager Contract"]
    Roles
    Targets
    Scheduling
    Roles --> Targets
end
```

Sources: [contracts/access/manager/AccessManager.sol L14-L60](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/access/manager/AccessManager.sol#L14-L60)

 [contracts/access/manager/AccessManaged.sol L12-L20](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/access/manager/AccessManaged.sol#L12-L20)

## Core Concepts

### Roles

AccessManager uses numeric `uint64` role identifiers. Two special roles exist by default:

* `ADMIN_ROLE` (value: 0) - Grants permission to perform most configuration operations
* `PUBLIC_ROLE` (value: type(uint64).max) - Automatically granted to all addresses

Custom roles can be created by assigning any other `uint64` value. Each role has:

* An admin role that can grant/revoke this role
* A guardian role that can cancel operations requiring this role
* A grant delay, specifying how long after a role is granted before it becomes active
* Members with optional execution delays

**Title: Role Relationship Model**

```mermaid
flowchart TD

ADMIN_ROLE["ADMIN_ROLE<br>(type(uint64).min)"]
PUBLIC_ROLE["PUBLIC_ROLE<br>(type(uint64).max)"]
CustomRole1["CustomRole1"]
CustomRole2["CustomRole2"]
Account1["Account 1"]
Account2["Account 2"]
Account3["Account 3"]

ADMIN_ROLE --> CustomRole1
CustomRole1 --> CustomRole2
ADMIN_ROLE --> CustomRole1
CustomRole1 --> CustomRole2
CustomRole1 --> Account1
CustomRole1 --> Account2
CustomRole2 --> Account3
PUBLIC_ROLE --> Account1
PUBLIC_ROLE --> Account2
PUBLIC_ROLE --> Account3
```

Sources: [contracts/access/manager/AccessManager.sol L104-L109](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/access/manager/AccessManager.sol#L104-L109)

 [contracts/access/manager/AccessManager.sol L62-L90](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/access/manager/AccessManager.sol#L62-L90)

### Target Functions and Permissions

A "target" is any contract controlled by the AccessManager. Each function in a target (identified by its selector) can be restricted to require a specific role. By default, all functions require the `ADMIN_ROLE`.

Targets can also be "closed", which disables all access to their functions regardless of role assignments.

Sources: [contracts/access/manager/AccessManager.sol L24-L31](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/access/manager/AccessManager.sol#L24-L31)

 [contracts/access/manager/AccessManager.sol L173-L178](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/access/manager/AccessManager.sol#L173-L178)

### Delayed Operations

AccessManager incorporates two types of delays:

1. **Role Grant Delays**: Time between when a role is granted and when it becomes active
2. **Execution Delays**: Time between scheduling an operation and when it can be executed

These delays provide security by creating a time window where suspicious activity can be detected and responded to before it takes effect.

**Title: Operation Scheduling Flow**

```mermaid
sequenceDiagram
  participant AccessManager
  participant Target Contract

  AccessManager->>AccessManager: schedule(target, data, when)
  AccessManager->>AccessManager: Calculate minimum delay based on role
  AccessManager->>AccessManager: Store operation schedule
  AccessManager-->>AccessManager: Return operationId and nonce
  note over AccessManager,Target Contract: Wait for delay period
  AccessManager->>AccessManager: execute(target, data)
  AccessManager->>AccessManager: Verify operation is ready
  AccessManager->>AccessManager: Mark operation as executed
  AccessManager->>Target Contract: Call function
  Target Contract-->>AccessManager: Return result
  AccessManager-->>AccessManager: Return nonce
```

Sources: [contracts/access/manager/AccessManager.sol L427-L547](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/access/manager/AccessManager.sol#L427-L547)

 [contracts/access/manager/AccessManager.sol L140-L162](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/access/manager/AccessManager.sol#L140-L162)

## Data Structures

AccessManager stores its data in several key structures:

```javascript
struct TargetConfig {
    mapping(bytes4 selector => uint64 roleId) allowedRoles;
    Time.Delay adminDelay;
    bool closed;
}

struct Access {
    uint48 since;
    Time.Delay delay;
}

struct Role {
    mapping(address user => Access access) members;
    uint64 admin;
    uint64 guardian;
    Time.Delay grantDelay;
}

struct Schedule {
    uint48 timepoint;
    uint32 nonce;
}
```

The contract maintains these mappings:

* `mapping(address target => TargetConfig mode) private _targets`
* `mapping(uint64 roleId => Role) private _roles`
* `mapping(bytes32 operationId => Schedule) private _schedules`

Sources: [contracts/access/manager/AccessManager.sol L65-L98](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/access/manager/AccessManager.sol#L65-L98)

 [contracts/access/manager/AccessManager.sol L111-L117](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/access/manager/AccessManager.sol#L111-L117)

## Integration with Target Contracts

Contracts that need permission management from AccessManager should inherit the `AccessManaged` contract and use the `restricted` modifier on functions that require permission checking:

```

```

The `restricted` modifier ensures that the caller has the appropriate role to call the function based on the rules set in the AccessManager.

**Title: AccessManaged Contract Integration**

```mermaid
flowchart TD

canCall["canCall(caller, target, selector)"]
consumeScheduledOp["consumeScheduledOp(caller, data)"]
execute["execute(target, data)"]
restricted["restricted() modifier"]
checkCanCall["_checkCanCall(caller, data)"]
authority["authority()"]
restrictedFn["restrictedFunction()"]
publicFn["publicFunction()"]
User1["User Account"]
User2["User With Delayed Permission"]

restrictedFn --> restricted
checkCanCall --> canCall
User1 --> restrictedFn
User1 --> publicFn
User2 --> execute
execute --> restrictedFn
checkCanCall --> consumeScheduledOp

subgraph YourContract ["YourContract"]
    restrictedFn
    publicFn
end

subgraph AccessManaged ["AccessManaged"]
    restricted
    checkCanCall
    authority
    restricted --> checkCanCall
    checkCanCall --> authority
end

subgraph AccessManager ["AccessManager"]
    canCall
    consumeScheduledOp
    execute
end
```

Sources: [contracts/access/manager/AccessManaged.sol L20-L59](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/access/manager/AccessManaged.sol#L20-L59)

 [contracts/access/manager/AccessManager.sol L139-L146](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/access/manager/AccessManager.sol#L139-L146)

## Role Management

### Granting and Revoking Roles

Roles are assigned to accounts using `grantRole` and removed using `revokeRole`. Role assignments require the caller to have the admin role for the role being granted or revoked.

```

```

A role can be renounced by the account that holds it using `renounceRole`.

Sources: [contracts/access/manager/AccessManager.sol L225-L248](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/access/manager/AccessManager.sol#L225-L248)

 [contracts/access/manager/IAccessManager.sol L226-L251](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/access/manager/IAccessManager.sol#L226-L251)

### Role Configuration

Each role can be configured with:

```

```

These operations require the caller to have the `ADMIN_ROLE`.

Sources: [contracts/access/manager/AccessManager.sol L252-L262](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/access/manager/AccessManager.sol#L252-L262)

 [contracts/access/manager/IAccessManager.sol L252-L284](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/access/manager/IAccessManager.sol#L252-L284)

## Target Management

### Function Restrictions

By default, all functions on target contracts require `ADMIN_ROLE`. Function permissions can be customized using:

```

```

### Target Configuration

Additional target configuration options:

```

```

Sources: [contracts/access/manager/AccessManager.sol L373-L425](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/access/manager/AccessManager.sol#L373-L425)

 [contracts/access/manager/IAccessManager.sol L285-L321](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/access/manager/IAccessManager.sol#L285-L321)

## Delayed Operations

### Scheduling

Operations that need an execution delay must be scheduled first:

```

```

The `when` parameter specifies when the operation can be executed. It must be at least as large as the required delay for the caller's role. If set to 0, the earliest possible time will be calculated automatically.

Sources: [contracts/access/manager/AccessManager.sol L440-L474](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/access/manager/AccessManager.sol#L440-L474)

 [contracts/access/manager/IAccessManager.sol L348-L352](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/access/manager/IAccessManager.sol#L348-L352)

### Execution

Scheduled operations can be executed after their delay has passed:

```

```

The `execute` function checks if the operation needs a delay and was properly scheduled, then forwards the call to the target.

Sources: [contracts/access/manager/AccessManager.sol L492-L523](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/access/manager/AccessManager.sol#L492-L523)

 [contracts/access/manager/IAccessManager.sol L362-L363](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/access/manager/IAccessManager.sol#L362-L363)

### Cancellation

Scheduled operations can be cancelled:

```

```

Operations can be cancelled by:

1. The account that scheduled the operation
2. An account with the guardian role for the required function role
3. An account with the `ADMIN_ROLE`

Sources: [contracts/access/manager/AccessManager.sol L525-L547](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/access/manager/AccessManager.sol#L525-L547)

 [contracts/access/manager/IAccessManager.sol L374-L375](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/access/manager/IAccessManager.sol#L374-L375)

**Title: Operation Lifecycle**

```mermaid
stateDiagram-v2
    [*] --> NotScheduled : "schedule()"
    NotScheduled --> Scheduled : "schedule()"
    Scheduled --> Ready : "delay passes"
    Scheduled --> Canceled : "cancel()"
    Scheduled --> Expired : "cancel()"
    Ready --> Executed : "execute()"
    Ready --> Canceled : "cancel()"
    Ready --> Expired : "expiration period passes"
    Executed --> [*] : "cancel()"
    Canceled --> [*] : "expiration period passes"
    Expired --> [*] : "expiration period passes"
```

Sources: [contracts/access/manager/AccessManager.sol L425-L547](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/access/manager/AccessManager.sol#L425-L547)

## Usage with Governance

AccessManager can be paired with governance contracts like `GovernorTimelockAccess` to create a complete governance system with fine-grained permission control. The governance contract will respect the delays set in AccessManager when executing proposals.

`GovernorTimelockAccess` allows a Governor contract to interact with an AccessManager instance for managed function calls. This enables on-chain governance that respects the permission and delay settings of the AccessManager.

Sources: [contracts/governance/extensions/GovernorTimelockAccess.sol L14-L41](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/governance/extensions/GovernorTimelockAccess.sol#L14-L41)

## Time Utilities

AccessManager uses the `Time` library for handling delays and timepoints. This library provides:

* `uint48` for timepoints
* `uint32` for durations
* A `Delay` type that can change its value automatically at a given point in the future

The delays in AccessManager are handled via this library, which enables setting a new delay value that takes effect after a specified period, ensuring security during delay transitions.

Sources: [contracts/utils/types/Time.sol L9-L133](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/utils/types/Time.sol#L9-L133)

## Security Considerations

### Delay Setbacks

When reducing delays, a minimum setback period is enforced to ensure that previously scheduled operations still have adequate security. This prevents an attacker from immediately reducing a delay to bypass security measures.

The default minimum setback is 5 days.

Sources: [contracts/access/manager/AccessManager.sol L162-L165](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/access/manager/AccessManager.sol#L162-L165)

### Expiration

Scheduled operations expire after a set period (default: 1 week). This ensures that forgotten operations don't remain executable indefinitely.

Sources: [contracts/access/manager/AccessManager.sol L158-L160](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/access/manager/AccessManager.sol#L158-L160)

### Authority Transfer

When transferring a contract's authority to an AccessManager, be careful with functions like `renounceOwnership` in `Ownable` contracts, as these could permanently lock access to the contract.

Sources: [contracts/access/manager/AccessManager.sol L57-L59](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/access/manager/AccessManager.sol#L57-L59)

### Execution Through Manager

When calling a contract through the AccessManager's `execute` function, the original caller's address is not preserved. The target will see the AccessManager as the caller.

Sources: [contracts/access/manager/AccessManager.sol L53-L56](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/access/manager/AccessManager.sol#L53-L56)

## Conclusion

AccessManager provides a comprehensive solution for permission management in complex smart contract systems. It combines role-based access control with delay mechanisms and scheduling capabilities to ensure security and flexibility.

By integrating target contracts with AccessManager through the `AccessManaged` base contract, you can create a secure, centrally managed system with fine-grained permission controls.