# Logging and Debugging

> **Relevant source files**
> * [algorithms/lightphe/__init__.py](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py)
> * [algorithms/lightphe/commons/logger.py](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/commons/logger.py)

This page documents the `Logger` utility class and explains how to enable debug logging for troubleshooting encryption operations in LightPHE. The Logger provides a simple, environment-variable-controlled logging system that outputs timestamped messages at different severity levels.

For information about error handling patterns in cryptosystems, see [Implementation Details](/pfsongzw/1213/7-implementation-details). For information about debugging tensor operations specifically, see [Parallel Processing](/pfsongzw/1213/5.2-parallel-processing).

---

## Purpose and Scope

The LightPHE framework includes a custom logging system designed to help developers and users troubleshoot encryption operations, monitor performance, and understand system behavior. The logging system is controlled through a single environment variable and provides five severity levels ranging from debug to critical.

**Key Features:**

* Environment-variable based log level control
* No external logging dependencies
* Timestamped output
* Visual indicators (emojis) for different severity levels
* Zero-configuration default behavior (INFO level)

---

## Logger Architecture

The `Logger` class is a lightweight wrapper that reads the `LIGHTPHE_LOG_LEVEL` environment variable and filters messages based on the configured severity level.

### Logger Class Structure

```mermaid
classDiagram
    class Logger {
        -module: str
        -log_level: int
        +init(module: str)
        +info(message: str)
        +debug(message: str)
        +warn(message: str)
        +error(message: str)
        +critical(message: str)
        -dump_log(message: str)
    }
    class Environment {
        LIGHTPHE_LOG_LEVEL
    }
    class StandardOutput {
        stdout
    }
    Environment --> Logger : "configures"
    Logger --> StandardOutput : "writes to"
```

**Sources:** [algorithms/lightphe/commons/logger.py L8-L43](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/commons/logger.py#L8-L43)

### Initialization Flow

```mermaid
sequenceDiagram
  participant Code
  participant Logger
  participant OS
  participant Console

  Code->Logger: Logger(module=#quot;lightphe/__init__.py#quot;)
  Logger->OS: os.environ.get(#quot;LIGHTPHE_LOG_LEVEL#quot;)
  OS-->Logger: #quot;10#quot; or None
  Logger->Console: self.log_level = int(log_level)
  Logger-->Code: Warning about parsing failure
  Code->Logger: self.log_level = logging.INFO (20)
  Logger->Console: logger instance
```

**Sources:** [algorithms/lightphe/commons/logger.py L9-L19](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/commons/logger.py#L9-L19)

 [algorithms/lightphe/commons/logger.py L25-L27](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/commons/logger.py#L25-L27)

---

## Log Levels

The Logger uses Python's standard `logging` module constants to define severity levels. Each level has a numeric value, and only messages at or above the configured level are output.

| Level | Numeric Value | Method | Visual Indicator | Purpose |
| --- | --- | --- | --- | --- |
| **DEBUG** | 10 | `logger.debug()` | 🕷️ | Detailed diagnostic information for troubleshooting |
| **INFO** | 20 | `logger.info()` | (none) | General informational messages about normal operations |
| **WARNING** | 30 | `logger.warn()` | ⚠️ | Warning messages about potential issues |
| **ERROR** | 40 | `logger.error()` | 🔴 | Error messages about failures |
| **CRITICAL** | 50 | `logger.critical()` | 💥 | Critical failures requiring immediate attention |

The default log level is **INFO** (20) if `LIGHTPHE_LOG_LEVEL` is not set.

**Sources:** [algorithms/lightphe/commons/logger.py L21-L39](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/commons/logger.py#L21-L39)

### Log Level Filtering Logic

Each logging method checks whether the configured log level permits output:

```mermaid
flowchart TD

Start["logger.debug('message')"]
CheckLevel["self.log_level <= 10?"]
AddEmoji["Prepend 🕷️ to message"]
Ignore["Silently ignore"]
DumpLog["dump_log('🕷️ message')"]
Format["Format: timestamp - message"]
Print["Print to stdout"]
End["Complete"]

    Start --> CheckLevel
    CheckLevel --> AddEmoji
    CheckLevel --> Ignore
    AddEmoji --> DumpLog
    DumpLog --> Format
    Format --> Print
    Print --> End
    Ignore --> End
```

**Sources:** [algorithms/lightphe/commons/logger.py L25-L27](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/commons/logger.py#L25-L27)

---

## Enabling Debug Logging

To enable debug logging, set the `LIGHTPHE_LOG_LEVEL` environment variable to `10` before running your Python code.

### Shell Environment

**Linux/macOS:**

```
export LIGHTPHE_LOG_LEVEL=10
python your_script.py
```

**Windows (Command Prompt):**

```
set LIGHTPHE_LOG_LEVEL=10
python your_script.py
```

**Windows (PowerShell):**

```
$env:LIGHTPHE_LOG_LEVEL=10
python your_script.py
```

### Python Code

You can also set the environment variable programmatically before importing LightPHE:

```
import os
os.environ['LIGHTPHE_LOG_LEVEL'] = '10'

from lightphe import LightPHE
```

### Log Level Reference

| Configuration | Behavior |
| --- | --- |
| `LIGHTPHE_LOG_LEVEL=10` | Show all messages (DEBUG and above) |
| `LIGHTPHE_LOG_LEVEL=20` | Show INFO, WARNING, ERROR, CRITICAL |
| `LIGHTPHE_LOG_LEVEL=30` | Show WARNING, ERROR, CRITICAL |
| `LIGHTPHE_LOG_LEVEL=40` | Show ERROR, CRITICAL |
| `LIGHTPHE_LOG_LEVEL=50` | Show only CRITICAL |
| Not set or invalid | Default to INFO (20) |

**Sources:** [algorithms/lightphe/commons/logger.py L11-L19](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/commons/logger.py#L11-L19)

---

## Logging Usage in LightPHE

The Logger is instantiated at the module level in key files throughout the codebase. The primary logging occurs in the main `LightPHE` class.

### Logger Instantiation

```mermaid
flowchart TD

subgraph Logging_Locations ["Logging Locations"]
end

subgraph Logger_Methods_Called ["Logger Methods Called"]
end

subgraph Module_Level_Initialization ["Module Level Initialization"]
end

Init["from lightphe.commons.logger import Logger"]
Instance["logger = Logger(module='lightphe/init.py')"]
Debug["logger.debug()"]
Info["logger.info()"]
Warn["logger.warn()"]
Error["logger.error()"]
TensorEnc["Tensor EncryptionLine 233"]
TensorTime["Encryption TimingLine 262"]
KeyExport["Key Export WarningsLine 332"]
KeyRestore["Key Restoration InfoLines 362, 364"]
FloatError["Float Encryption ErrorsLines 465-466"]

    Init --> Instance
    Instance --> Debug
    Instance --> Info
    Instance --> Warn
    Instance --> Error
    Debug --> TensorEnc
    Debug --> TensorTime
    Warn --> KeyExport
    Info --> KeyRestore
    Error --> FloatError
```

**Sources:** [algorithms/lightphe/__init__.py

23](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L23-L23)

 [algorithms/lightphe/__init__.py

39](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L39-L39)

### Logged Operations

The following table shows where logging is used in the codebase:

| Operation | Log Level | Location | Purpose |
| --- | --- | --- | --- |
| Parallel tensor encryption | DEBUG | [algorithms/lightphe/__init__.py <br> 233](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L233-L233) | Reports number of parallel workers |
| Tensor encryption timing | DEBUG | [algorithms/lightphe/__init__.py <br> 262](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L262-L262) | Performance monitoring |
| Unsafe key export | WARNING | [algorithms/lightphe/__init__.py L332-L335](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L332-L335) | Security warning when exporting private keys |
| Key restoration | INFO | [algorithms/lightphe/__init__.py <br> 362](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L362-L362) | Confirms private-public key restoration |
| Public key restoration | INFO | [algorithms/lightphe/__init__.py <br> 364](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L364-L364) | Confirms public-only key restoration |
| Float encryption failure | ERROR | [algorithms/lightphe/__init__.py L465-L466](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L465-L466) | Reports exception details and stack trace |

---

## Debugging Scenarios

### Scenario 1: Performance Troubleshooting

When encrypting large tensors, debug logging reveals parallel processing details and timing information.

```mermaid
sequenceDiagram
  participant User
  participant LightPHE
  participant Logger
  participant Console

  User->LightPHE: encrypt([1, 2, ..., 1000])
  LightPHE->Logger: Calculate num_workers
  Logger->Console: debug(f#quot;encrypting tensors in {num_workers} parallel#quot;)
  LightPHE->Logger: #quot;23-12-15 10:30:42 - 🕷️ encrypting tensors in 8 parallel#quot;
  Logger->Console: Process with multiprocessing.Pool
  LightPHE-->User: debug(f#quot;encryption took {toc - tic} seconds#quot;)
```

**Debug Output Example:**

```
23-12-15 10:30:42 - 🕷️ encrypting tensors in 8 parallel
23-12-15 10:30:55 - 🕷️ encryption took 13.2 seconds
```

**Sources:** [algorithms/lightphe/__init__.py

233](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L233-L233)

 [algorithms/lightphe/__init__.py

262](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L262-L262)

### Scenario 2: Key Management Issues

When restoring keys from files, INFO logging confirms successful restoration and indicates whether private or only public keys were loaded.

**Code Example:**

```
import os
os.environ['LIGHTPHE_LOG_LEVEL'] = '20'  # INFO level

from lightphe import LightPHE

# Restore from file
phe = LightPHE(algorithm_name="Paillier", key_file="keys.json")
```

**Expected Output:**

```
23-12-15 10:31:05 - private-public key pair is restored from keys.json
```

or

```
23-12-15 10:31:05 - public key is restored from keys.json
```

**Sources:** [algorithms/lightphe/__init__.py L362-L364](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L362-L364)

### Scenario 3: Export Security Warnings

When exporting keys without setting `public=True`, a WARNING is logged to prevent accidental exposure of private keys.

```mermaid
flowchart TD

A["phe.export_keys('keys.json')"]
B["public=False?"]
C["logger.warn()"]
D["⚠️ You did not set public arg to True.Exported key has private key information.Do not share this to anyone"]
E["Export public key only"]
F["Write to file"]

    A --> B
    B --> C
    C --> D
    B --> E
    D --> F
    E --> F
```

**Sources:** [algorithms/lightphe/__init__.py L332-L335](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L332-L335)

### Scenario 4: Exception Debugging

When float encryption fails (in parallel tensor operations), ERROR logging captures both the exception message and full stack trace.

```mermaid
sequenceDiagram
  participant Pool
  participant EncryptFloat
  participant Logger
  participant Console

  Pool->EncryptFloat: encrypt_float(m, divisor, cs, precision, zero)
  EncryptFloat->Logger: Process encryption
  Logger->Console: catch Exception
  EncryptFloat->Logger: error(f#quot;Exception while running encrypt_float: {str(err)}#quot;)
  Logger->Console: #quot;🔴 Exception while running encrypt_float: ...#quot;
  EncryptFloat->Pool: error(traceback.format_exc())
```

**Error Output Example:**

```
23-12-15 10:32:10 - 🔴 Exception while running encrypt_float: division by zero
23-12-15 10:32:10 - 🔴 Traceback (most recent call last):
  File "algorithms/lightphe/__init__.py", line 449, in encrypt_float
    dividend_encrypted = cs.encrypt(plaintext=dividend)
  ...
ZeroDivisionError: division by zero
```

**Sources:** [algorithms/lightphe/__init__.py L464-L467](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L464-L467)

---

## Log Output Format

All log messages follow a consistent timestamp format:

```
YY-MM-DD HH:MM:SS - [emoji] message
```

The timestamp format is generated by slicing Python's `datetime.now()` string representation:

* `str(datetime.now())[2:-7]` extracts characters from position 2 to -7
* This produces: `YY-MM-DD HH:MM:SS`

**Example:**

```
23-12-15 10:30:42 - 🕷️ encrypting tensors in 8 parallel
```

**Sources:** [algorithms/lightphe/commons/logger.py

42](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/commons/logger.py#L42-L42)

---

## Best Practices

### Development

1. **Enable DEBUG logging** during development to understand system behavior
2. **Monitor timing messages** to identify performance bottlenecks in tensor operations
3. **Check ERROR logs** immediately when exceptions occur to get full stack traces

### Production

1. **Use INFO level** (default) for production deployments
2. **Monitor WARNING messages** for potential security issues (e.g., unsafe key exports)
3. **Set ERROR level** in high-throughput scenarios to minimize output

### Debugging

1. **Start with DEBUG** to see all operations
2. **Look for timing information** when tensor encryption seems slow
3. **Check worker count** messages to verify parallel processing is active
4. **Review stack traces** in ERROR messages to identify root causes

**Sources:** [algorithms/lightphe/commons/logger.py L1-L43](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/commons/logger.py#L1-L43)

 [algorithms/lightphe/__init__.py L23-L467](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L23-L467)