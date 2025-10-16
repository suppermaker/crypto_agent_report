# LightPHE Commons Utilities

> **Relevant source files**
> * [algorithms/lightphe/commons/logger.py](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/lightphe/commons/logger.py)
> * [algorithms/lightphe/commons/phe_utils.py](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/lightphe/commons/phe_utils.py)

## Purpose and Scope

The LightPHE Commons Utilities provide shared infrastructure used throughout the LightPHE system. This module contains two primary components: a configurable logging system for diagnostic output and mathematical utilities for handling floating-point numbers in homomorphic encryption contexts. For information about the main LightPHE API that uses these utilities, see [LightPHE API and Algorithm Support](/pfsongzw/HE/4.1-lightphe-api-and-algorithm-support).

The commons utilities are located in `algorithms/lightphe/commons/` and consist of:

* **Logger**: A configurable logging system with multiple severity levels
* **PHE Utilities**: Functions for normalizing inputs and converting floating-point numbers to encrypted fraction representations

---

## Logger System

### Overview

The `Logger` class provides a simple, environment-configurable logging mechanism for the LightPHE system. Unlike Python's standard logging module, this implementation uses direct console output with timestamps and emoji-based severity indicators for improved readability during development and debugging.

```mermaid
flowchart TD

Logger["Logger(logger.py)"]
Init["init(module)- Parse LIGHTPHE_LOG_LEVEL- Set log_level"]
Methods["Logging Methods"]
Info["info(message)Standard output"]
Debug["debug(message)🕷️ prefix"]
Warn["warn(message)⚠️ prefix"]
Error["error(message)🔴 prefix"]
Critical["critical(message)💥 prefix"]
Dump["dump_log(message)- Timestamp- Print to console"]
Env["LIGHTPHE_LOG_LEVELEnvironment Variable"]

    Env -->|Controls| Init
subgraph Logger_Class_Structure ["Logger Class Structure"]
    Logger
    Init
    Methods
    Info
    Debug
    Warn
    Error
    Critical
    Dump
    Logger --> Init
    Logger --> Methods
    Methods --> Info
    Methods --> Debug
    Methods --> Warn
    Methods --> Error
    Methods -->|Controls| Critical
    Info --> Dump
    Debug --> Dump
    Warn --> Dump
    Error --> Dump
    Critical --> Dump
end
```

**Diagram: Logger class structure with severity levels and control flow**

Sources: [algorithms/lightphe/commons/logger.py L8-L43](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/lightphe/commons/logger.py#L8-L43)

### Configuration

The logger's verbosity is controlled via the `LIGHTPHE_LOG_LEVEL` environment variable, which accepts integer values corresponding to Python's standard logging levels:

| Level | Value | Description |
| --- | --- | --- |
| DEBUG | 10 | Detailed diagnostic information with 🕷️ prefix |
| INFO | 20 | General informational messages (default) |
| WARNING | 30 | Warning messages with ⚠️ prefix |
| ERROR | 40 | Error messages with 🔴 prefix |
| CRITICAL | 50 | Critical failure messages with 💥 prefix |

The logger parses the environment variable during initialization [algorithms/lightphe/commons/logger.py L11-L19](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/lightphe/commons/logger.py#L11-L19)

 and defaults to `logging.INFO` if the variable is not set or cannot be parsed.

### Instantiation and Usage

Each module creates its own `Logger` instance with a module identifier:

```
logger = Logger(module="lightphe/commons/phe_utils.py")
```

The module parameter is stored but currently not used in output formatting. Messages are displayed with timestamps in the format `YY-MM-DD HH:MM:SS` [algorithms/lightphe/commons/logger.py

42](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/lightphe/commons/logger.py#L42-L42)

### Log Level Filtering

Each logging method checks the configured log level before outputting messages [algorithms/lightphe/commons/logger.py L22-L39](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/lightphe/commons/logger.py#L22-L39)

 For example:

* `logger.debug()` only outputs if `log_level <= 10`
* `logger.info()` only outputs if `log_level <= 20`
* `logger.warn()` only outputs if `log_level <= 30`

This allows fine-grained control over diagnostic verbosity without code changes.

Sources: [algorithms/lightphe/commons/logger.py L1-L43](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/lightphe/commons/logger.py#L1-L43)

---

## PHE Utilities Module

### Overview

The `phe_utils` module provides mathematical functions for handling numerical inputs in homomorphic encryption contexts. The primary challenge is that many PHE algorithms operate on integers modulo some value, but applications often need to encrypt floating-point numbers. This module bridges that gap through normalization and fractionization.

```mermaid
flowchart TD

Input["User Input(int, float)"]
Normalize["normalize_input()- Handle modulo- Convert types- Delegate to fractionize"]
Fraction["fractionize()- Convert float to fraction- Find dividend/divisor- Apply precision"]
Output["Encrypted Value(int mod n)"]
Modulo["Modulo Value(from crypto params)"]
Precision["Precision(optional)"]

    Modulo --> Normalize
    Precision --> Fraction
subgraph phe_utils_Module_Functions ["phe_utils Module Functions"]
    Input
    Normalize
    Fraction
    Output
    Input --> Normalize
    Normalize -->|int input| Fraction
    Fraction -->|int input| Output
    Normalize -->|int input| Output
end
```

**Diagram: Data flow through phe_utils normalization and fractionization**

Sources: [algorithms/lightphe/commons/phe_utils.py L1-L77](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/lightphe/commons/phe_utils.py#L1-L77)

### normalize_input Function

The `normalize_input` function [algorithms/lightphe/commons/phe_utils.py L13-L37](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/lightphe/commons/phe_utils.py#L13-L37)

 serves as the entry point for converting user inputs into values suitable for homomorphic encryption. It handles multiple input scenarios:

#### Type Combinations Handled

| Value Type | Modulo Type | Processing |
| --- | --- | --- |
| `int` | `str` | Binary modulo for elliptic curve operations |
| `int` | `int` | Direct modulo reduction |
| `float` (≥0) | `int` | Fractionization to dividend/divisor pair |
| `float` (<0) | `int` | Not yet implemented |

#### Integer Input Processing

For integer inputs, the function performs straightforward modulo reduction:

* Binary modulo: `value % int(modulo, 2)` for elliptic curve schemes [algorithms/lightphe/commons/phe_utils.py 24](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/lightphe/commons/phe_utils.py#L24-L24)
* Standard modulo: `value % modulo` for other schemes [algorithms/lightphe/commons/phe_utils.py 26](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/lightphe/commons/phe_utils.py#L26-L26)

#### Floating-Point Input Processing

For non-negative floating-point inputs, `normalize_input` delegates to `fractionize()` to convert the float into a fraction representation [algorithms/lightphe/commons/phe_utils.py L28-L30](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/lightphe/commons/phe_utils.py#L28-L30)

 The result is computed as:

```
result = (dividend * divisor^(-1)) mod modulo
```

where `divisor^(-1)` is the modular multiplicative inverse.

Sources: [algorithms/lightphe/commons/phe_utils.py L13-L37](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/lightphe/commons/phe_utils.py#L13-L37)

### fractionize Function

The `fractionize` function [algorithms/lightphe/commons/phe_utils.py L40-L72](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/lightphe/commons/phe_utils.py#L40-L72)

 converts floating-point numbers into integer fraction representations suitable for homomorphic encryption.

```mermaid
flowchart TD

Start["fractionize(value, modulo, precision)"]
SetPrec["Set Decimal precision to 50"]
CheckPrec["precisionspecified?"]
AutoScale["Auto: scaling_factor = 10^decimal_places"]
ManualScale["Manual: scaling_factor = 10^precision"]
Compute["integer_value = int(value * scaling_factor) % modulo"]
CheckSize["scaling_factorsize?"]
TooLarge["Too large:Discard excess precision"]
TooSmall["Too small:value *= 10scaling_factor *= 10Loop"]
JustRight["Just right:Break"]
Return["Return (integer_value, scaling_factor)"]

    Start --> SetPrec
    SetPrec -->|Yes| CheckPrec
    CheckPrec -->|No| AutoScale
    CheckPrec -->|Yes| ManualScale
    AutoScale -->|No| Compute
    ManualScale -->|Yes| Compute
    Compute --> CheckSize
    CheckSize -->|Unsupported markdown: blockquote| TooLarge
    CheckSize -->|< 10^(precision-1)| TooSmall
    CheckSize -->|Within range| JustRight
    TooSmall -->|< 10^(precision-1)| Compute
    TooLarge -->|Unsupported markdown: blockquote| Return
    JustRight -->|Within range| Return
```

**Diagram: Fractionization algorithm flow with precision handling**

#### Precision Modes

The function operates in two modes based on the `precision` parameter:

**Automatic Precision** (precision=None):

* Calculates decimal places from the input string representation [algorithms/lightphe/commons/phe_utils.py 46](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/lightphe/commons/phe_utils.py#L46-L46)
* Sets `scaling_factor = 10^decimal_places` [algorithms/lightphe/commons/phe_utils.py 47](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/lightphe/commons/phe_utils.py#L47-L47)
* Converts once without iteration

**Manual Precision** (precision specified):

* Iteratively adjusts the scaling factor to match the desired precision [algorithms/lightphe/commons/phe_utils.py L57-L68](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/lightphe/commons/phe_utils.py#L57-L68)
* Discards excess precision if scaling factor grows too large
* Multiplies value and scaling factor by 10 if too small

#### Decimal Arithmetic

The function uses Python's `Decimal` class with 50-digit precision [algorithms/lightphe/commons/phe_utils.py

43](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/lightphe/commons/phe_utils.py#L43-L43)

 to avoid floating-point rounding errors during the conversion process. The computation follows:

```
integer_value = int(Decimal(value) * Decimal(scaling_factor)) % modulo
```

This ensures accurate representation of the fractional part.

#### Return Value

The function returns a tuple `(dividend, divisor)` where:

* `dividend` = `integer_value` (the numerator)
* `divisor` = `scaling_factor` (the denominator)

To reconstruct the original value from an encrypted dividend:

1. Decrypt the encrypted dividend to get `dividend`
2. Compute `dividend * divisor^(-1) mod modulo`
3. Divide by `divisor` to recover the approximate float

Sources: [algorithms/lightphe/commons/phe_utils.py L40-L72](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/lightphe/commons/phe_utils.py#L40-L72)

---

## Integration with LightPHE System

### Logger Usage Patterns

Throughout the LightPHE system, modules instantiate the `Logger` class at the module level:

```
from lightphe.commons.logger import Logger

logger = Logger(module="lightphe/commons/phe_utils.py")
```

The logger is then used to output diagnostic information during critical operations. For example, in `phe_utils`, the logger outputs the fraction representation being computed [algorithms/lightphe/commons/phe_utils.py

29](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/lightphe/commons/phe_utils.py#L29-L29)

 and [algorithms/lightphe/commons/phe_utils.py

70](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/lightphe/commons/phe_utils.py#L70-L70)

:

```
logger.debug(f"{dividend}*{divisor}^-1 mod {modulo}")
```

This allows developers to trace the normalization process when debugging encryption issues.

### Normalization in the Encryption Pipeline

The `normalize_input` function plays a crucial role in enabling LightPHE to encrypt floating-point numbers despite the underlying algorithms only supporting integer operations. The typical flow is:

[ERROR_PROCESSING_ELEMENT: PRE]

**Diagram: Normalization integration in the LightPHE encryption pipeline**

The API stores the divisor value so that during decryption, it can reconstruct the original floating-point value by dividing the decrypted integer by the divisor.

Sources: [algorithms/lightphe/commons/phe_utils.py L13-L72](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/lightphe/commons/phe_utils.py#L13-L72)

 [algorithms/lightphe/commons/logger.py L8-L43](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/lightphe/commons/logger.py#L8-L43)

---

## Module Dependencies

The commons utilities have minimal external dependencies:

```mermaid
flowchart TD

Typing["typingType hints"]
Decimal["decimalDecimal, getcontext"]
DateTime["datetimedatetime.now()"]
Logging["loggingLevel constants"]
OS["osenviron.get()"]
Logger["logger.pyLogger class"]
Utils["phe_utils.pynormalize_inputfractionize"]

    Logger --> OS
    Logger --> Logging
    Logger --> DateTime
    Utils --> Typing
    Utils --> Decimal
subgraph Commons_Modules ["Commons Modules"]
    Logger
    Utils
    Utils --> Logger
end

subgraph External_Dependencies ["External Dependencies"]
    Typing
    Decimal
    DateTime
    Logging
    OS
end
```

**Diagram: Dependency relationships for commons utilities**

The `phe_utils` module depends on `logger` for diagnostic output [algorithms/lightphe/commons/phe_utils.py L6-L8](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/lightphe/commons/phe_utils.py#L6-L8)

 creating an internal dependency within the commons package. Both modules use only standard library dependencies, keeping the commons subsystem lightweight and portable.

Sources: [algorithms/lightphe/commons/logger.py L1-L5](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/lightphe/commons/logger.py#L1-L5)

 [algorithms/lightphe/commons/phe_utils.py L1-L8](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/lightphe/commons/phe_utils.py#L1-L8)

---

## Summary

The LightPHE Commons Utilities provide essential infrastructure for the LightPHE system:

| Component | Purpose | Key Functions |
| --- | --- | --- |
| **Logger** | Diagnostic output | `info()`, `debug()`, `warn()`, `error()`, `critical()` |
| **phe_utils** | Numerical normalization | `normalize_input()`, `fractionize()` |

The logger enables configurable verbosity for troubleshooting, while the utilities module enables LightPHE to transparently support floating-point encryption by converting floats to fraction representations that can be processed by integer-based homomorphic encryption schemes.

Sources: [algorithms/lightphe/commons/logger.py L1-L43](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/lightphe/commons/logger.py#L1-L43)

 [algorithms/lightphe/commons/phe_utils.py L1-L77](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/lightphe/commons/phe_utils.py#L1-L77)