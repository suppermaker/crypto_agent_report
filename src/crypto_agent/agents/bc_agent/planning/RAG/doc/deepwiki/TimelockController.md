# TimelockController

> **Relevant source files**
> * [contracts/governance/TimelockController.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/governance/TimelockController.sol)
> * [contracts/governance/extensions/GovernorTimelockCompound.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/governance/extensions/GovernorTimelockCompound.sol)
> * [contracts/governance/extensions/GovernorTimelockControl.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/governance/extensions/GovernorTimelockControl.sol)
> * [contracts/governance/extensions/GovernorVotesQuorumFraction.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/governance/extensions/GovernorVotesQuorumFraction.sol)
> * [contracts/mocks/TimelockReentrant.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/mocks/TimelockReentrant.sol)
> * [logo.svg](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/logo.svg)
> * [test/TESTING.md](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/test/TESTING.md)
> * [test/governance/TimelockController.test.js](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/test/governance/TimelockController.test.js)

The `TimelockController` is a contract module that adds a time delay to administrative operations. It acts as a security mechanism to protect users by giving them time to react before potentially dangerous operations are executed. When set as the owner of smart contracts, the `TimelockController` ensures that all maintenance operations go through a waiting period before they can be executed.

For information about the broader governance system, see [Governance](/OpenZeppelin/openzeppelin-contracts/4-governance), and for details about the Governor contract that often works with the TimelockController, see [Governor](/OpenZeppelin/openzeppelin-contracts/4.1-governor).

## Core Concepts

The `TimelockController` works by requiring operations to be scheduled and then waiting for a minimum delay period before they can be executed. This enforces transparency and gives users time to exit the system if they disagree with upcoming changes.

```

```

Sources: [contracts/governance/TimelockController.sol L11-L23](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/governance/TimelockController.sol#L11-L23)

 [contracts/governance/TimelockController.sol L24-L28](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/governance/TimelockController.sol#L24-L28)

## Architecture and Integration

The `TimelockController` is a key component in the OpenZeppelin governance framework. It is often used in conjunction with a `Governor` contract through the `GovernorTimelockControl` extension, creating a two-step governance process where proposals first pass through the Governor, then through the time-locked execution phase.

```mermaid
classDiagram
    class TimelockController {
        +PROPOSER_ROLE
        +EXECUTOR_ROLE
        +CANCELLER_ROLE
        -_minDelay
        -_timestamps
        +schedule()
        +scheduleBatch()
        +execute()
        +executeBatch()
        +cancel()
        +updateDelay()
    }
    class AccessControl {
        +hasRole()
        +grantRole()
        +revokeRole()
    }
    class ERC721Holder {
        +onERC721Received()
    }
    class ERC1155Holder {
        +onERC1155Received()
        +onERC1155BatchReceived()
    }
    class Governor {
        +propose()
        +execute()
        +queue()
        +cancel()
    }
    class GovernorTimelockControl {
        -_timelock
        -_timelockIds
        +state()
        +_queueOperations()
        +_executeOperations()
        +_cancel()
    }
    AccessControl <|-- TimelockController : uses
    ERC721Holder <|-- TimelockController
    ERC1155Holder <|-- TimelockController
    Governor <|-- GovernorTimelockControl
    GovernorTimelockControl --> TimelockController
```

Sources: [contracts/governance/TimelockController.sol L6-L9](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/governance/TimelockController.sol#L6-L9)

 [contracts/governance/TimelockController.sol L24](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/governance/TimelockController.sol#L24-L24)

 [contracts/governance/extensions/GovernorTimelockControl.sol L25-L27](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/governance/extensions/GovernorTimelockControl.sol#L25-L27)

## Roles and Permissions

The `TimelockController` uses a role-based access control system with four key roles:

| Role | ID | Description | Typical Assignment |
| --- | --- | --- | --- |
| PROPOSER_ROLE | `keccak256("PROPOSER_ROLE")` | Can schedule operations | DAO or multisig wallet |
| EXECUTOR_ROLE | `keccak256("EXECUTOR_ROLE")` | Can execute operations once ready | Often open (address zero) to allow anyone to execute |
| CANCELLER_ROLE | `keccak256("CANCELLER_ROLE")` | Can cancel scheduled operations | Usually the same as PROPOSER_ROLE |
| DEFAULT_ADMIN_ROLE | `0x00...00` | Can grant/revoke other roles | The TimelockController itself |

By default, the `TimelockController` is self-administered, meaning that administrative operations on the `TimelockController` itself must go through the timelock process.

Sources: [contracts/governance/TimelockController.sol L25-L27](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/governance/TimelockController.sol#L25-L27)

 [contracts/governance/TimelockController.sol L115-L137](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/governance/TimelockController.sol#L115-L137)

## Operation States and Lifecycle

Each operation in the `TimelockController` has a unique ID (computed as a hash of the operation details) and goes through a state machine:

```mermaid
stateDiagram-v2
    [*] --> Unset : "Initial State"
    Unset --> Waiting : "schedule()/scheduleBatch()"
    Waiting --> Ready : "time delay passed"
    Waiting --> Unset : "cancel()"
    Ready --> Done : "execute()/executeBatch()"
    Ready --> Unset : "time delay passed"
    Done --> [*]
```

Sources: [contracts/governance/TimelockController.sol L33-L38](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/governance/TimelockController.sol#L33-L38)

 [contracts/governance/TimelockController.sol L206-L218](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/governance/TimelockController.sol#L206-L218)

## Operation Management

### Scheduling Operations

Operations must be scheduled by an address with the `PROPOSER_ROLE`. Each operation includes:

* `target`: The address of the contract to call
* `value`: The amount of ETH to send
* `data`: The calldata to send (function selector and parameters)
* `predecessor`: Optional dependency (operation ID that must be executed first)
* `salt`: Value to ensure uniqueness of the operation
* `delay`: Time period to wait before execution (must be ≥ minDelay)

Sources: [contracts/governance/TimelockController.sol L257-L280](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/governance/TimelockController.sol#L257-L280)

 [contracts/governance/TimelockController.sol L291-L311](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/governance/TimelockController.sol#L291-L311)

### Executing Operations

Once the delay period has passed, operations can be executed by an address with the `EXECUTOR_ROLE` (or anyone if `EXECUTOR_ROLE` is granted to the zero address). The execution will call the target contract with the specified value and data.

Sources: [contracts/governance/TimelockController.sol L354-L371](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/governance/TimelockController.sol#L354-L371)

 [contracts/governance/TimelockController.sol L381-L407](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/governance/TimelockController.sol#L381-L407)

### Cancelling Operations

Pending operations can be cancelled by an address with the `CANCELLER_ROLE`. This prevents the operation from being executed.

Sources: [contracts/governance/TimelockController.sol L333-L344](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/governance/TimelockController.sol#L333-L344)

## Security Features

The `TimelockController` includes several security features:

1. **Minimum Delay**: A configurable minimum time period before operations can be executed
2. **Operation Dependencies**: Operations can require other operations to be completed first
3. **Reentrancy Protection**: Prevents operations from being executed within other operations
4. **Restricted Access**: Role-based access control for scheduling, executing, and cancelling operations
5. **Self-Administration**: Changes to the controller itself must go through the timelock process

Sources: [contracts/governance/TimelockController.sol L439-L456](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/governance/TimelockController.sol#L439-L456)

 [contracts/governance/TimelockController.sol L419-L437](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/governance/TimelockController.sol#L419-L437)

## Operation ID Generation

The `TimelockController` uses a hash-based system to generate unique identifiers for operations:

```mermaid
flowchart TD

Target["Target Address"]
Value["ETH Value"]
Data["Function Data"]
Predecessor["Predecessor ID"]
Salt["Salt Value"]
Encode["abi.encode()"]
Hash["keccak256()"]
OperationID["Operation ID"]

Target --> Encode
Value --> Encode
Data --> Encode
Predecessor --> Encode
Salt --> Encode
Hash --> OperationID

subgraph subGraph1 ["Hash Function"]
    Encode
    Hash
    Encode --> Hash
end

subgraph subGraph0 ["Operation Parameters"]
    Target
    Value
    Data
    Predecessor
    Salt
end
```

Operation IDs are used to track the state of operations and provide a way to reference them for execution or cancellation.

Sources: [contracts/governance/TimelockController.sol L233-L241](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/governance/TimelockController.sol#L233-L241)

 [contracts/governance/TimelockController.sol L247-L255](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/governance/TimelockController.sol#L247-L255)

## Integration with Governor

The `TimelockController` is designed to work seamlessly with the `Governor` contract through the `GovernorTimelockControl` extension. This integration adds a delay to successful governance proposals:

1. A proposal is created and voted on through the `Governor`
2. If successful, the proposal is queued in the `TimelockController`
3. After the timelock delay, the proposal can be executed

This two-step process ensures that even with majority governance control, actions must still undergo a waiting period before execution.

```mermaid
sequenceDiagram
  participant Proposer
  participant Governor
  participant TimelockController
  participant Target

  Proposer->>Governor: propose(targets, values, calldatas, description)
  note over Governor: Voting period
  Governor->>Governor: Proposal succeeds
  Governor->>TimelockController: scheduleBatch(targets, values, calldatas)
  note over TimelockController: Delay period
  Proposer->>TimelockController: executeBatch(targets, values, calldatas)
  TimelockController->>Target: Execute actions
```

Sources: [contracts/governance/extensions/GovernorTimelockControl.sol L12-L24](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/governance/extensions/GovernorTimelockControl.sol#L12-L24)

 [contracts/governance/extensions/GovernorTimelockControl.sol L80-L94](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/governance/extensions/GovernorTimelockControl.sol#L80-L94)

 [contracts/governance/extensions/GovernorTimelockControl.sol L100-L111](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/governance/extensions/GovernorTimelockControl.sol#L100-L111)

## Practical Use Cases

The `TimelockController` is typically used in the following scenarios:

1. **DAO Governance**: As part of a DAO's governance system to enforce delays on protocol changes
2. **Protocol Administration**: As the admin of upgradeable contracts to ensure transparent updates
3. **Treasury Management**: To control access to protocol funds with time-delayed transactions
4. **Parameter Changes**: To schedule changes to critical protocol parameters with advance notice

## Implementation Example

Here's a basic example of setting up a `TimelockController`:

1. Deploy the `TimelockController` with: * A minimum delay (e.g., 2 days) * Proposer addresses (e.g., a multisig wallet) * Executor addresses (or address zero to allow anyone to execute) * Optional admin address for initial setup
2. Transfer ownership of target contracts to the `TimelockController`
3. Schedule and execute operations through the timelock

Sources: [contracts/governance/TimelockController.sol L115-L137](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/governance/TimelockController.sol#L115-L137)

## Security Considerations

When using the `TimelockController`, keep these security considerations in mind:

1. **Setting Appropriate Delay**: The minimum delay should be long enough for users to react to scheduled operations but not so long that emergency actions are impaired
2. **Role Assignment**: Be careful who receives the `PROPOSER_ROLE` and `CANCELLER_ROLE` as they control what operations enter the timelock
3. **Admin Role**: If specified, the optional admin has powers that aren't subject to the timelock; this role should be renounced after initial setup
4. **External Proposers**: Setting up additional proposers besides the governance system creates security risks, as noted in the `GovernorTimelockControl` documentation

Sources: [contracts/governance/TimelockController.sol L103-L114](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/governance/TimelockController.sol#L103-L114)

 [contracts/governance/extensions/GovernorTimelockControl.sol L20-L24](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/governance/extensions/GovernorTimelockControl.sol#L20-L24)

## Relationship to Other Timelock Patterns

The OpenZeppelin `TimelockController` implements a standard timelock pattern that has been widely adopted in DeFi protocols. There is also compatibility with Compound's timelock through the `GovernorTimelockCompound` extension for projects migrating from Compound Governance.

Sources: [contracts/governance/extensions/GovernorTimelockCompound.sol L12-L20](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/governance/extensions/GovernorTimelockCompound.sol#L12-L20)