# Ledger and State Database

> **Relevant source files**
> * [core/chaincode/chaincodetest.yaml](https://github.com/hyperledger/fabric/blob/57e45d2e/core/chaincode/chaincodetest.yaml)
> * [core/ledger/kvledger/txmgmt/privacyenabledstate/db.go](https://github.com/hyperledger/fabric/blob/57e45d2e/core/ledger/kvledger/txmgmt/privacyenabledstate/db.go)
> * [core/ledger/kvledger/txmgmt/privacyenabledstate/db_test.go](https://github.com/hyperledger/fabric/blob/57e45d2e/core/ledger/kvledger/txmgmt/privacyenabledstate/db_test.go)
> * [core/ledger/kvledger/txmgmt/privacyenabledstate/mock/snapshot_pvtdatahashes_consumer.go](https://github.com/hyperledger/fabric/blob/57e45d2e/core/ledger/kvledger/txmgmt/privacyenabledstate/mock/snapshot_pvtdatahashes_consumer.go)
> * [core/ledger/kvledger/txmgmt/privacyenabledstate/optimization_test.go](https://github.com/hyperledger/fabric/blob/57e45d2e/core/ledger/kvledger/txmgmt/privacyenabledstate/optimization_test.go)
> * [core/ledger/kvledger/txmgmt/privacyenabledstate/snapshot.go](https://github.com/hyperledger/fabric/blob/57e45d2e/core/ledger/kvledger/txmgmt/privacyenabledstate/snapshot.go)
> * [core/ledger/kvledger/txmgmt/privacyenabledstate/snapshot_test.go](https://github.com/hyperledger/fabric/blob/57e45d2e/core/ledger/kvledger/txmgmt/privacyenabledstate/snapshot_test.go)
> * [core/ledger/kvledger/txmgmt/privacyenabledstate/test_exports.go](https://github.com/hyperledger/fabric/blob/57e45d2e/core/ledger/kvledger/txmgmt/privacyenabledstate/test_exports.go)
> * [core/ledger/kvledger/txmgmt/privacyenabledstate/types_test.go](https://github.com/hyperledger/fabric/blob/57e45d2e/core/ledger/kvledger/txmgmt/privacyenabledstate/types_test.go)
> * [core/ledger/kvledger/txmgmt/pvtstatepurgemgmt/snapshot_purge_mgr_builder.go](https://github.com/hyperledger/fabric/blob/57e45d2e/core/ledger/kvledger/txmgmt/pvtstatepurgemgmt/snapshot_purge_mgr_builder.go)
> * [core/ledger/kvledger/txmgmt/pvtstatepurgemgmt/snapshot_purge_mgr_builder_test.go](https://github.com/hyperledger/fabric/blob/57e45d2e/core/ledger/kvledger/txmgmt/pvtstatepurgemgmt/snapshot_purge_mgr_builder_test.go)
> * [core/ledger/kvledger/txmgmt/statedb/commontests/test_common.go](https://github.com/hyperledger/fabric/blob/57e45d2e/core/ledger/kvledger/txmgmt/statedb/commontests/test_common.go)
> * [core/ledger/kvledger/txmgmt/statedb/mock/versioned_db.go](https://github.com/hyperledger/fabric/blob/57e45d2e/core/ledger/kvledger/txmgmt/statedb/mock/versioned_db.go)
> * [core/ledger/kvledger/txmgmt/statedb/statecouchdb/dbvalue_encoding.go](https://github.com/hyperledger/fabric/blob/57e45d2e/core/ledger/kvledger/txmgmt/statedb/statecouchdb/dbvalue_encoding.go)
> * [core/ledger/kvledger/txmgmt/statedb/statecouchdb/statecouchdb.go](https://github.com/hyperledger/fabric/blob/57e45d2e/core/ledger/kvledger/txmgmt/statedb/statecouchdb/statecouchdb.go)
> * [core/ledger/kvledger/txmgmt/statedb/statecouchdb/statecouchdb_test.go](https://github.com/hyperledger/fabric/blob/57e45d2e/core/ledger/kvledger/txmgmt/statedb/statecouchdb/statecouchdb_test.go)
> * [core/ledger/kvledger/txmgmt/statedb/statedb.go](https://github.com/hyperledger/fabric/blob/57e45d2e/core/ledger/kvledger/txmgmt/statedb/statedb.go)
> * [core/ledger/kvledger/txmgmt/statedb/statedb_test.go](https://github.com/hyperledger/fabric/blob/57e45d2e/core/ledger/kvledger/txmgmt/statedb/statedb_test.go)
> * [core/ledger/kvledger/txmgmt/statedb/stateleveldb/stateleveldb.go](https://github.com/hyperledger/fabric/blob/57e45d2e/core/ledger/kvledger/txmgmt/statedb/stateleveldb/stateleveldb.go)
> * [core/ledger/kvledger/txmgmt/statedb/stateleveldb/stateleveldb_test.go](https://github.com/hyperledger/fabric/blob/57e45d2e/core/ledger/kvledger/txmgmt/statedb/stateleveldb/stateleveldb_test.go)
> * [core/ledger/kvledger/txmgmt/statedb/stateleveldb/stateleveldb_test_export.go](https://github.com/hyperledger/fabric/blob/57e45d2e/core/ledger/kvledger/txmgmt/statedb/stateleveldb/stateleveldb_test_export.go)
> * [core/ledger/kvledger/txmgmt/statedb/stateleveldb/value_encoding.go](https://github.com/hyperledger/fabric/blob/57e45d2e/core/ledger/kvledger/txmgmt/statedb/stateleveldb/value_encoding.go)
> * [core/ledger/kvledger/txmgmt/statedb/stateleveldb/value_encoding_test.go](https://github.com/hyperledger/fabric/blob/57e45d2e/core/ledger/kvledger/txmgmt/statedb/stateleveldb/value_encoding_test.go)
> * [internal/peer/node/config.go](https://github.com/hyperledger/fabric/blob/57e45d2e/internal/peer/node/config.go)
> * [internal/peer/node/config_test.go](https://github.com/hyperledger/fabric/blob/57e45d2e/internal/peer/node/config_test.go)

The Ledger and State Database subsystem in Hyperledger Fabric is responsible for maintaining the blockchain's append-only log of blocks, the current world state, and supporting privacy features such as private data collections. This subsystem is foundational for transaction processing, state queries, and data integrity.

For details on how chaincode interacts with the ledger, see page [2.5].

---

## Ledger and State Database: High-Level Architecture

The ledger subsystem is composed of several tightly integrated components, each with a clear responsibility. The following diagram maps the main code entities to their architectural roles.

**Diagram: Ledger and StateDB Code Entities**

```mermaid
flowchart TD

LM["LedgerManager (kvledger.Provider)"]
L1["kvledger.kvLedger (per channel)"]
BlockStore["blkstorage.BlockStore"]
BlockIndex["blkstorage.Index"]
StateDBProvider["statedb.VersionedDBProvider"]
StateDB_LevelDB["stateleveldb.VersionedDB"]
StateDB_CouchDB["statecouchdb.VersionedDB"]
PrivacyDB["privacyenabledstate.DB"]
PvtStore["pvtdatastorage.Store"]
HashDB["Hashed Data Namespaces"]
HistoryDB["historydb.HistoryDB (optional)"]
ConfigHistory["ConfigHistoryMgr"]

L1 --> BlockStore
L1 --> StateDBProvider
L1 --> PrivacyDB
L1 --> HistoryDB
L1 --> ConfigHistory

subgraph subGraph4 ["History & Config"]
    HistoryDB
    ConfigHistory
end

subgraph subGraph3 ["Privacy-Enabled State"]
    PrivacyDB
    PvtStore
    HashDB
    PrivacyDB --> PvtStore
    PrivacyDB --> HashDB
end

subgraph subGraph2 ["State Database Layer"]
    StateDBProvider
    StateDB_LevelDB
    StateDB_CouchDB
    StateDBProvider --> StateDB_LevelDB
    StateDBProvider --> StateDB_CouchDB
end

subgraph subGraph1 ["Block Storage"]
    BlockStore
    BlockIndex
    BlockStore --> BlockIndex
end

subgraph LedgerManager ["LedgerManager"]
    LM
    L1
    LM --> L1
end
```

Sources:

* [core/ledger/kvledger/kv_ledger.go](https://github.com/hyperledger/fabric/blob/57e45d2e/core/ledger/kvledger/kv_ledger.go)  [core/ledger/kvledger/kv_ledger_provider.go](https://github.com/hyperledger/fabric/blob/57e45d2e/core/ledger/kvledger/kv_ledger_provider.go)  [core/ledger/kvledger/txmgmt/statedb/statedb.go](https://github.com/hyperledger/fabric/blob/57e45d2e/core/ledger/kvledger/txmgmt/statedb/statedb.go)  [core/ledger/kvledger/txmgmt/statedb/stateleveldb/stateleveldb.go](https://github.com/hyperledger/fabric/blob/57e45d2e/core/ledger/kvledger/txmgmt/statedb/stateleveldb/stateleveldb.go)  [core/ledger/kvledger/txmgmt/statedb/statecouchdb/statecouchdb.go](https://github.com/hyperledger/fabric/blob/57e45d2e/core/ledger/kvledger/txmgmt/statedb/statecouchdb/statecouchdb.go)  [core/ledger/kvledger/txmgmt/privacyenabledstate/db.go](https://github.com/hyperledger/fabric/blob/57e45d2e/core/ledger/kvledger/txmgmt/privacyenabledstate/db.go)

## Transaction and State Data Flow

The following sequence diagram illustrates the main data flow for transaction simulation, validation, commitment, and query execution, with code entities mapped to each step.

**Diagram: Transaction and State Data Flow with Code Entities**

```mermaid
sequenceDiagram
  participant Client
  participant kvledger.kvLedger
  participant txmgmt.LockBasedTxMgr
  participant statedb.VersionedDB
  participant blkstorage.BlockStore
  participant privacyenabledstate.DB
  participant historydb.HistoryDB

  note over Client,historydb.HistoryDB: Transaction Simulation
  Client->>kvledger.kvLedger: NewTxSimulator(txid)
  kvledger.kvLedger->>txmgmt.LockBasedTxMgr: NewTxSimulator(txid)
  txmgmt.LockBasedTxMgr-->>Client: TxSimulator
  Client->>txmgmt.LockBasedTxMgr: SetState(), GetState()
  note over Client,historydb.HistoryDB: Transaction Commit
  Client->>kvledger.kvLedger: CommitLegacy(blockAndPvtData)
  kvledger.kvLedger->>txmgmt.LockBasedTxMgr: ValidateAndPrepare()
  kvledger.kvLedger->>blkstorage.BlockStore: AddBlock()
  kvledger.kvLedger->>privacyenabledstate.DB: Commit()
  kvledger.kvLedger->>txmgmt.LockBasedTxMgr: Commit()
  kvledger.kvLedger->>historydb.HistoryDB: Commit() (if enabled)
  note over Client,historydb.HistoryDB: Query Execution
  Client->>kvledger.kvLedger: NewQueryExecutor()
  kvledger.kvLedger->>txmgmt.LockBasedTxMgr: NewQueryExecutor()
  txmgmt.LockBasedTxMgr-->>Client: QueryExecutor
  Client->>txmgmt.LockBasedTxMgr: GetState(), GetStateRange(), etc.
```

Sources:

* [core/ledger/kvledger/kv_ledger.go](https://github.com/hyperledger/fabric/blob/57e45d2e/core/ledger/kvledger/kv_ledger.go)  [core/ledger/kvledger/txmgmt/statedb/statedb.go](https://github.com/hyperledger/fabric/blob/57e45d2e/core/ledger/kvledger/txmgmt/statedb/statedb.go)  [core/ledger/kvledger/txmgmt/privacyenabledstate/db.go](https://github.com/hyperledger/fabric/blob/57e45d2e/core/ledger/kvledger/txmgmt/privacyenabledstate/db.go)

## Provider Component

The `PeerLedgerProvider` is responsible for creating and managing ledger instances. In Hyperledger Fabric, this is implemented by the `kvledger.Provider` struct.

Key responsibilities:

* Creating new ledgers from genesis blocks
* Opening existing ledgers
* Managing ledger lifecycle
* Providing access to ledger instances

```python
// PeerLedgerProvider provides handle to ledger instances
type PeerLedgerProvider interface {
    // CreateFromGenesisBlock creates a new ledger with the given genesis block
    CreateFromGenesisBlock(genesisBlock *common.Block) (PeerLedger, error)
    // CreateFromSnapshot creates a new ledger from a snapshot
    CreateFromSnapshot(snapshotDir string) (PeerLedger, string, error)
    // Open opens an already created ledger
    Open(ledgerID string) (PeerLedger, error)
    // Exists tells whether the ledger with given id exists
    Exists(ledgerID string) (bool, error)
    // List lists the ids of the existing ledgers
    List() ([]string, error)
    // Close closes the PeerLedgerProvider
    Close()
}
```

Sources:

* [core/ledger/ledger_interface.go L138-L154](https://github.com/hyperledger/fabric/blob/57e45d2e/core/ledger/ledger_interface.go#L138-L154)
* [core/ledger/kvledger/kv_ledger_provider.go L56-L70](https://github.com/hyperledger/fabric/blob/57e45d2e/core/ledger/kvledger/kv_ledger_provider.go#L56-L70)

## PeerLedger Component

The `PeerLedger` is the main interface for ledger operations, implemented by the `kvledger.kvLedger` struct.

Key features and methods:

* **Blockchain Information**: `GetBlockchainInfo()`, `GetBlockByNumber()`, `GetBlockByHash()`
* **Transaction Handling**: `GetTransactionByID()`, `TxIDExists()`
* **Transaction Simulation**: `NewTxSimulator()`
* **Query Execution**: `NewQueryExecutor()`, `NewHistoryQueryExecutor()`
* **Block Commitment**: `CommitLegacy()`
* **Private Data Handling**: `GetPvtDataAndBlockByNum()`, `GetPvtDataByNum()`
* **Snapshot Support**: `SubmitSnapshotRequest()`, `CancelSnapshotRequest()`

Sources:

* [core/ledger/ledger_interface.go L158-L228](https://github.com/hyperledger/fabric/blob/57e45d2e/core/ledger/ledger_interface.go#L158-L228)
* [core/ledger/kvledger/kv_ledger.go L49-L80](https://github.com/hyperledger/fabric/blob/57e45d2e/core/ledger/kvledger/kv_ledger.go#L49-L80)

## State Database Implementations

The State Database (StateDB) maintains the current world state for each channel. Fabric supports two pluggable implementations, both conforming to the `statedb.VersionedDB` interface:

* **LevelDB**: Embedded key-value store, optimized for performance.
* **CouchDB**: External document database, supports rich JSON queries and secondary indexes.

**Diagram: StateDB Provider and Implementations**

```

```

| Feature | LevelDB (`stateleveldb`) | CouchDB (`statecouchdb`) |
| --- | --- | --- |
| Storage Type | Embedded key-value | External document DB |
| Query Support | Key/range only | Rich JSON queries |
| Index Support | No | Yes (JSON indexes) |
| Key Format | Any bytes | UTF-8 only |
| Deployment | In-process | Separate process |

Sources:

* [core/ledger/kvledger/txmgmt/statedb/statedb.go](https://github.com/hyperledger/fabric/blob/57e45d2e/core/ledger/kvledger/txmgmt/statedb/statedb.go)  [core/ledger/kvledger/txmgmt/statedb/stateleveldb/stateleveldb.go](https://github.com/hyperledger/fabric/blob/57e45d2e/core/ledger/kvledger/txmgmt/statedb/stateleveldb/stateleveldb.go)  [core/ledger/kvledger/txmgmt/statedb/statecouchdb/statecouchdb.go](https://github.com/hyperledger/fabric/blob/57e45d2e/core/ledger/kvledger/txmgmt/statedb/statecouchdb/statecouchdb.go)

## Privacy-Enabled State: Public and Private Data

The privacy-enabled state database (`privacyenabledstate.DB`) extends the state database to support both public and private data, as well as hashed data for private collections.

**Diagram: privacyenabledstate.DB and Namespaces**

```

```

* Public data is stored in the main namespace.
* Private data is stored in a separate namespace per collection.
* Hashes of private data are stored in a hash namespace for validation and audit.

Sources:

* [core/ledger/kvledger/txmgmt/privacyenabledstate/db.go](https://github.com/hyperledger/fabric/blob/57e45d2e/core/ledger/kvledger/txmgmt/privacyenabledstate/db.go)  [core/ledger/kvledger/txmgmt/privacyenabledstate/snapshot.go](https://github.com/hyperledger/fabric/blob/57e45d2e/core/ledger/kvledger/txmgmt/privacyenabledstate/snapshot.go)

## Block Storage

Block storage is handled by the `blkstorage.BlockStore` component, which stores blocks as append-only files and maintains indexes for efficient retrieval by block number, hash, or transaction ID.

* Blocks are immutable and stored sequentially.
* Indexes are maintained for fast lookup.
* Block storage is independent of the state database.

Sources:

* [core/ledger/kvledger/kv_ledger.go](https://github.com/hyperledger/fabric/blob/57e45d2e/core/ledger/kvledger/kv_ledger.go)  [core/ledger/kvledger/kv_ledger_provider.go](https://github.com/hyperledger/fabric/blob/57e45d2e/core/ledger/kvledger/kv_ledger_provider.go)

## Transaction Management and State Updates

Transaction management is performed by the `txmgmt.LockBasedTxMgr` component, which coordinates:

* Transaction simulation (generating read-write sets)
* Validation (MVCC checks, endorsement policy)
* State updates (applying to the state database)

The process ensures that only valid, non-conflicting transactions are committed to both the block store and the state database.

Sources:

* [core/ledger/kvledger/kv_ledger.go](https://github.com/hyperledger/fabric/blob/57e45d2e/core/ledger/kvledger/kv_ledger.go)  [core/ledger/kvledger/txmgmt/statedb/statedb.go](https://github.com/hyperledger/fabric/blob/57e45d2e/core/ledger/kvledger/txmgmt/statedb/statedb.go)

## History Database

The optional history database (`historydb.HistoryDB`) records all changes to each key, enabling queries for the full history of a key's values.

* Can be enabled or disabled via configuration.
* Adds storage and processing overhead, but enables audit and compliance use cases.

Sources:

* [core/ledger/kvledger/kv_ledger.go](https://github.com/hyperledger/fabric/blob/57e45d2e/core/ledger/kvledger/kv_ledger.go)  [core/ledger/ledger_interface.go](https://github.com/hyperledger/fabric/blob/57e45d2e/core/ledger/ledger_interface.go)

## Configuration

Ledger and state database configuration is managed via the `ledger.Config` and `ledger.StateDBConfig` structs. Key parameters include:

* State database type (`goleveldb` or `CouchDB`)
* CouchDB connection and performance settings
* History database enablement
* Private data and snapshot settings

Configuration is loaded from YAML files and environment variables.

Sources:

* [core/ledger/ledger_interface.go](https://github.com/hyperledger/fabric/blob/57e45d2e/core/ledger/ledger_interface.go)  [internal/peer/node/config.go](https://github.com/hyperledger/fabric/blob/57e45d2e/internal/peer/node/config.go)

## Snapshot Support

The ledger subsystem supports exporting and importing state database snapshots for:

* Peer bootstrapping from a snapshot
* Backup and disaster recovery
* State verification

Snapshot operations are implemented in the state database providers and privacy-enabled state layer.

Sources:

* [core/ledger/kvledger/txmgmt/statedb/stateleveldb/stateleveldb.go](https://github.com/hyperledger/fabric/blob/57e45d2e/core/ledger/kvledger/txmgmt/statedb/stateleveldb/stateleveldb.go)  [core/ledger/kvledger/txmgmt/statedb/statecouchdb/statecouchdb.go](https://github.com/hyperledger/fabric/blob/57e45d2e/core/ledger/kvledger/txmgmt/statedb/statecouchdb/statecouchdb.go)  [core/ledger/kvledger/txmgmt/privacyenabledstate/snapshot.go](https://github.com/hyperledger/fabric/blob/57e45d2e/core/ledger/kvledger/txmgmt/privacyenabledstate/snapshot.go)

## Query Interfaces

The ledger subsystem exposes several query interfaces:

* **QueryExecutor**: For current state queries (`GetState`, `GetStateRangeScanIterator`, `ExecuteQuery`)
* **HistoryQueryExecutor**: For key history queries (`GetHistoryForKey`)
* **TxSimulator**: For simulating transaction effects before commit

All interfaces are defined in [core/ledger/ledger_interface.go](https://github.com/hyperledger/fabric/blob/57e45d2e/core/ledger/ledger_interface.go)

 and implemented in the transaction manager and state database layers.

Sources:

* [core/ledger/ledger_interface.go](https://github.com/hyperledger/fabric/blob/57e45d2e/core/ledger/ledger_interface.go)

## Conclusion

The Ledger Subsystem in Hyperledger Fabric provides a robust foundation for blockchain operations with:

* Flexible state database options (LevelDB/CouchDB)
* Privacy features through private data collections
* Rich query capabilities
* Optional history tracking
* Snapshot support
* Efficient block storage

This architecture allows Hyperledger Fabric to meet the performance, privacy, and query requirements of enterprise blockchain applications while maintaining the security and immutability properties expected of a distributed ledger.