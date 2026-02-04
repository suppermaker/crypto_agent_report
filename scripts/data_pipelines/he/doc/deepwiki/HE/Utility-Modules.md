# Utility Modules

> **Relevant source files**
> * [algorithms/lightphe/commons/__init__.py](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/commons/__init__.py)
> * [algorithms/lightphe/commons/logger.py](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/commons/logger.py)
> * [algorithms/lightphe/commons/phe_utils.py](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/commons/phe_utils.py)

This document describes the utility modules in the `algorithms/lightphe/commons/` package that provide shared functionality across the LightPHE framework. These modules handle logging/debugging and mathematical operations for input normalization and floating-point number encoding.

For detailed information about how floating-point numbers are encrypted using these utilities, see [Float Encryption Strategy](/pfsongzw/1213/7.1-float-encryption-strategy). For information about the data structures that store encrypted values, see [Data Models](/pfsongzw/1213/3.3-data-models).

## Overview

The `commons` package provides two core utility modules:

| Module | Purpose | Primary Classes/Functions |
| --- | --- | --- |
| `logger.py` | Configurable logging system for debugging and monitoring | `Logger` class |
| `phe_utils.py` | Mathematical utilities for input normalization and float encoding | `normalize_input()`, `fractionize()` |

These utilities are used throughout the LightPHE framework by the facade layer, cryptosystem implementations, and tensor operations.

**Sources:** [algorithms/lightphe/commons/__init__.py

1](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/commons/__init__.py#L1-L1)

 [algorithms/lightphe/commons/logger.py L1-L43](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/commons/logger.py#L1-L43)

 [algorithms/lightphe/commons/phe_utils.py L1-L77](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/commons/phe_utils.py#L1-L77)

## Logger Utility

### Logger Class Architecture

The `Logger` class provides a lightweight, configurable logging system tailored for cryptographic operations. It supports standard logging levels and environment-based configuration.

```mermaid
classDiagram
    class Logger {
        -module: str
        -log_level: int
        +init(module)
        +info(message)
        +debug(message)
        +warn(message)
        +error(message)
        +critical(message)
        -dump_log(message)
    }
    class Environment {
        LIGHTPHE_LOG_LEVEL
    }
    class StandardLogging {
        DEBUG: 10
        INFO: 20
        WARNING: 30
        ERROR: 40
        CRITICAL: 50
    }
    Environment --> Logger : "configures"
    StandardLogging --> Logger : "level constants"
```

**Sources:** [algorithms/lightphe/commons/logger.py L8-L43](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/commons/logger.py#L8-L43)

### Configuration

The `Logger` reads its configuration from the `LIGHTPHE_LOG_LEVEL` environment variable at initialization:

| Environment Variable | Default Value | Valid Values |
| --- | --- | --- |
| `LIGHTPHE_LOG_LEVEL` | `20` (INFO) | `10` (DEBUG), `20` (INFO), `30` (WARNING), `40` (ERROR), `50` (CRITICAL) |

The log level is parsed as an integer [algorithms/lightphe/commons/logger.py L11-L19](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/commons/logger.py#L11-L19)

 If parsing fails, the logger defaults to `logging.INFO` and emits an error message.

**Sources:** [algorithms/lightphe/commons/logger.py L11-L19](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/commons/logger.py#L11-L19)

### Logging Methods

Each logging method checks if the current log level permits output before calling `dump_log()`:

```mermaid
flowchart TD

subgraph Output ["Output"]
end

subgraph Level_Checks ["Level Checks"]
end

subgraph Logging_Methods ["Logging Methods"]
end

INFO["info(message)"]
DEBUG["debug(message)"]
WARN["warn(message)"]
ERROR["error(message)"]
CRITICAL["critical(message)"]
CHECK_INFO["log_level <= INFO?"]
CHECK_DEBUG["log_level <= DEBUG?"]
CHECK_WARN["log_level <= WARNING?"]
CHECK_ERROR["log_level <= ERROR?"]
CHECK_CRITICAL["log_level <= CRITICAL?"]
DUMP["dump_log(message)"]
STDOUT["stdout with timestamp"]
note1["Adds 🕷️ prefix"]
note2["Adds ⚠️ prefix"]
note3["Adds 🔴 prefix"]
note4["Adds 💥 prefix"]

    DUMP --> STDOUT
```

**Sources:** [algorithms/lightphe/commons/logger.py L21-L42](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/commons/logger.py#L21-L42)

### Output Format

The `dump_log()` method [algorithms/lightphe/commons/logger.py L41-L42](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/commons/logger.py#L41-L42)

 formats all output with a consistent timestamp pattern:

```
YY-MM-DD HH:MM:SS - <message>
```

For example:

```
23-11-15 14:32:01 - Encrypting value with Paillier
23-11-15 14:32:01 - 🕷️ 12345*10000^-1 mod 983421
```

**Sources:** [algorithms/lightphe/commons/logger.py L41-L42](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/commons/logger.py#L41-L42)

## phe_utils Module

### Module Overview

The `phe_utils` module provides mathematical transformations required for homomorphic encryption operations. It contains two primary functions and uses a `Logger` instance for debugging output [algorithms/lightphe/commons/phe_utils.py

8](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/commons/phe_utils.py#L8-L8)

```mermaid
flowchart TD

subgraph Used_By ["Used By"]
end

subgraph Dependencies ["Dependencies"]
end

subgraph phe_utilspy ["phe_utils.py"]
end

NORMALIZE["normalize_input()"]
FRACTIONIZE["fractionize()"]
SOLVE_DLP["solve_dlp()"]
LOGGER["Logger instance"]
DECIMAL["decimal.Decimal"]
TYPING["typing.Union, Tuple"]
LIGHTPHE["LightPHE.init"]
ENCRYPT["LightPHE.encrypt()"]
TENSOR["EncryptedTensor"]
note1["TODO: Not implemented"]

    DECIMAL --> FRACTIONIZE
    TYPING --> NORMALIZE
    TYPING --> FRACTIONIZE
    NORMALIZE --> ENCRYPT
    FRACTIONIZE --> NORMALIZE
    FRACTIONIZE --> ENCRYPT
    LOGGER --> NORMALIZE
    LOGGER --> FRACTIONIZE
    LIGHTPHE --> NORMALIZE
    TENSOR --> FRACTIONIZE
```

**Sources:** [algorithms/lightphe/commons/phe_utils.py L1-L77](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/commons/phe_utils.py#L1-L77)

### normalize_input Function

The `normalize_input()` function [algorithms/lightphe/commons/phe_utils.py L13-L37](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/commons/phe_utils.py#L13-L37)

 ensures input values are properly formatted for encryption by normalizing them into the modulo range of the cryptosystem.

**Function Signature:**

```
normalize_input(value: Union[int, float], modulo: Union[int, str]) -> int
```

**Normalization Logic:**

```mermaid
flowchart TD

INPUT["normalize_input(value, modulo)"]
CHECK1["value type?modulo type?"]
CASE1["int & str(Elliptic Curve)"]
CASE2["int & int(Standard)"]
CASE3["float & value >= 0"]
CASE4["float & value < 0"]
CASE5["Other types"]
OP1["result = value % int(modulo, 2)"]
OP2["result = value % modulo"]
OP3["dividend, divisor = fractionize()result = (dividend * pow(divisor, -1, modulo)) % modulo"]
OP4["raise ValueError'Not implemented yet'"]
OP5["raise ValueError'Unimplemented case'"]
RETURN["return result"]

    INPUT --> CHECK1
    CHECK1 --> CASE1
    CHECK1 --> CASE2
    CHECK1 --> CASE3
    CHECK1 --> CASE4
    CHECK1 --> CASE5
    CASE1 --> OP1
    CASE2 --> OP2
    CASE3 --> OP3
    CASE4 --> OP4
    CASE5 --> OP5
    OP1 --> RETURN
    OP2 --> RETURN
    OP3 --> RETURN
```

**Case Breakdown:**

| Value Type | Modulo Type | Operation | Line Reference |
| --- | --- | --- | --- |
| `int` | `str` | Binary string parsing for elliptic curves | [algorithms/lightphe/commons/phe_utils.py L22-L24](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/commons/phe_utils.py#L22-L24) |
| `int` | `int` | Standard modulo operation | [algorithms/lightphe/commons/phe_utils.py L25-L26](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/commons/phe_utils.py#L25-L26) |
| `float` (≥0) | `int` | Fractionize and apply modular inverse | [algorithms/lightphe/commons/phe_utils.py L27-L30](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/commons/phe_utils.py#L27-L30) |
| `float` (<0) | `int` | Not implemented (raises `ValueError`) | [algorithms/lightphe/commons/phe_utils.py L31-L33](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/commons/phe_utils.py#L31-L33) |
| Other | Any | Raises `ValueError` | [algorithms/lightphe/commons/phe_utils.py L34-L35](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/commons/phe_utils.py#L34-L35) |

**Sources:** [algorithms/lightphe/commons/phe_utils.py L13-L37](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/commons/phe_utils.py#L13-L37)

### fractionize Function

The `fractionize()` function [algorithms/lightphe/commons/phe_utils.py L40-L71](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/commons/phe_utils.py#L40-L71)

 converts floating-point numbers into a fraction representation (dividend, divisor) that can be encrypted homomorphically.

**Function Signature:**

```
fractionize(value: float, modulo: int, precision: Optional[int] = None) -> Tuple[int, int]
```

**Fractionization Process:**

```mermaid
sequenceDiagram
  participant Caller
  participant fractionize
  participant Decimal

  Caller->fractionize: fractionize(3.14159, modulo, precision=None)
  fractionize->Decimal: Set Decimal precision to 50
  Decimal-->fractionize: Count decimal places (5)
  fractionize-->Caller: scaling_factor = 10^5 = 100000
```

**Precision Handling:**

The function implements two precision modes:

1. **Automatic Precision (precision=None)**: Determines decimal places from the input value [algorithms/lightphe/commons/phe_utils.py L45-L47](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/commons/phe_utils.py#L45-L47)
2. **Fixed Precision**: Uses specified precision and adjusts the scaling factor through iterations [algorithms/lightphe/commons/phe_utils.py L57-L68](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/commons/phe_utils.py#L57-L68)

The function uses `decimal.Decimal` with 50-digit precision [algorithms/lightphe/commons/phe_utils.py

43](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/commons/phe_utils.py#L43-L43)

 to avoid floating-point arithmetic errors.

**Sources:** [algorithms/lightphe/commons/phe_utils.py L40-L71](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/commons/phe_utils.py#L40-L71)

### Example: Float to Fraction Conversion

Given `value = 3.14` and `modulo = 1000`:

```mermaid
flowchart TD

subgraph Output ["Output"]
end

subgraph Normalization ["Normalization"]
end

subgraph Fractionization ["Fractionization"]
end

subgraph Input ["Input"]
end

VAL["3.14"]
SCALE["scaling_factor = 100(2 decimal places)"]
INT["integer_value = 314"]
MOD["314 % 1000 = 314"]
INV["(314 * pow(100, -1, 1000)) % 1000"]
RESULT["result = 314 * 10 % 1000 = 140"]
TUPLE["(314, 100)"]
NORMALIZED["140"]
note1["fractionize() returns"]
note2["normalize_input() returns"]

    VAL --> SCALE
    SCALE --> INT
    INT --> MOD
    MOD --> TUPLE
    MOD --> INV
    INV --> NORMALIZED
    TUPLE --> note1
    NORMALIZED --> note2
```

**Sources:** [algorithms/lightphe/commons/phe_utils.py L28-L30](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/commons/phe_utils.py#L28-L30)

 [algorithms/lightphe/commons/phe_utils.py

52](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/commons/phe_utils.py#L52-L52)

 [algorithms/lightphe/commons/phe_utils.py

70](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/commons/phe_utils.py#L70-L70)

## Integration with Core System

The utility modules are used extensively throughout the LightPHE framework:

```mermaid
flowchart TD

subgraph Data_Flow ["Data Flow"]
end

subgraph Tensor_Operations ["Tensor Operations"]
end

subgraph Cryptosystems ["Cryptosystems"]
end

subgraph LightPHE_Facade ["LightPHE Facade"]
end

subgraph Utility_Modules ["Utility Modules"]
end

LOGGER["Logger classlogger.py"]
NORMALIZE["normalize_input()phe_utils.py"]
FRACTIONIZE["fractionize()phe_utils.py"]
LIGHTPHE_INIT["LightPHE.init()"]
LIGHTPHE_ENC["LightPHE.encrypt()"]
RSA["RSA"]
PAILLIER["Paillier"]
ELGAMAL["ElGamal"]
OTHERS["Other cryptosystems..."]
TENSOR["EncryptedTensor"]
FRACTION["Fraction encoding"]
USER_INPUT["User input(int, float, list)"]
NORMALIZED["Normalized value"]
ENCRYPTED["Ciphertext"]

    LOGGER --> RSA
    LOGGER --> PAILLIER
    LOGGER --> ELGAMAL
    LOGGER --> OTHERS
    LOGGER --> TENSOR
    LOGGER --> FRACTIONIZE
    LOGGER --> NORMALIZE
    NORMALIZE --> FRACTIONIZE
    NORMALIZE --> NORMALIZED
    NORMALIZED --> RSA
    NORMALIZED --> PAILLIER
    NORMALIZED --> ELGAMAL
    NORMALIZED --> OTHERS
    FRACTIONIZE --> TENSOR
    TENSOR --> FRACTION
    RSA --> ENCRYPTED
    PAILLIER --> ENCRYPTED
    ELGAMAL --> ENCRYPTED
    OTHERS --> ENCRYPTED
```

**Sources:** [algorithms/lightphe/commons/logger.py L8-L10](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/commons/logger.py#L8-L10)

 [algorithms/lightphe/commons/phe_utils.py L6-L8](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/commons/phe_utils.py#L6-L8)

## Usage Patterns

### Logger Usage Pattern

Cryptosystem implementations and the facade layer instantiate `Logger` with their module name:

```
# From phe_utils.py:8
logger = Logger(module="lightphe/commons/phe_utils.py")

# Usage examples:
logger.debug(f"{dividend}*{divisor}^-1 mod {modulo}")  # Line 29
logger.debug(f"{integer_value}*{scaling_factor}^-1 mod {modulo}")  # Line 70
```

To enable debug logging, set the environment variable:

```
export LIGHTPHE_LOG_LEVEL=10  # DEBUG level
```

**Sources:** [algorithms/lightphe/commons/phe_utils.py

8](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/commons/phe_utils.py#L8-L8)

 [algorithms/lightphe/commons/phe_utils.py

29](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/commons/phe_utils.py#L29-L29)

 [algorithms/lightphe/commons/phe_utils.py

70](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/commons/phe_utils.py#L70-L70)

### phe_utils Usage Pattern

The functions are called during encryption operations:

| Operation | Function Called | Purpose |
| --- | --- | --- |
| Single value encryption | `normalize_input()` | Convert plaintext to valid modulo range |
| Float encryption | `fractionize()` | Extract dividend and divisor for homomorphic encoding |
| Tensor element processing | `fractionize()` | Process each tensor element with precision control |

**Sources:** [algorithms/lightphe/commons/phe_utils.py L13-L71](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/commons/phe_utils.py#L13-L71)

## Error Handling

Both utility modules implement defensive error handling:

| Module | Error Condition | Behavior | Line Reference |
| --- | --- | --- | --- |
| `logger.py` | Invalid `LIGHTPHE_LOG_LEVEL` | Defaults to INFO, logs error | [algorithms/lightphe/commons/logger.py L12-L19](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/commons/logger.py#L12-L19) |
| `phe_utils.py` | Negative float in `normalize_input()` | Raises `ValueError` | [algorithms/lightphe/commons/phe_utils.py L31-L33](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/commons/phe_utils.py#L31-L33) |
| `phe_utils.py` | Unsupported type combination | Raises `ValueError` | [algorithms/lightphe/commons/phe_utils.py L34-L35](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/commons/phe_utils.py#L34-L35) |

**Sources:** [algorithms/lightphe/commons/logger.py L12-L19](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/commons/logger.py#L12-L19)

 [algorithms/lightphe/commons/phe_utils.py L31-L35](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/commons/phe_utils.py#L31-L35)

## Future Development

The `solve_dlp()` function [algorithms/lightphe/commons/phe_utils.py L74-L76](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/commons/phe_utils.py#L74-L76)

 is a placeholder for discrete logarithm problem solving, which would be used by cryptosystems like Benaloh and Naccache-Stern during decryption when searching for the original plaintext value.

**Sources:** [algorithms/lightphe/commons/phe_utils.py L74-L76](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/commons/phe_utils.py#L74-L76)