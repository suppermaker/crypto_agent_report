# Paillier Number Encoding

> **Relevant source files**
> * [algorithms/paillier/encoding.py](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/paillier/encoding.py)

## Purpose and Scope

This document describes the number encoding system used in the Paillier cryptosystem implementation, specifically the `EncodedNumber` class in [algorithms/paillier/encoding.py](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/paillier/encoding.py)

 This encoding layer transforms signed integers and floating-point numbers into non-negative integers suitable for Paillier encryption while preserving homomorphic properties. For the core Paillier encryption/decryption operations that use these encoded numbers, see [Paillier Core Cryptography](/pfsongzw/py-he/3.1-paillier-core-cryptography). For the mathematical utilities supporting the encoding operations, see [Paillier Mathematical Utilities](/pfsongzw/py-he/3.3-paillier-mathematical-utilities).

**Sources:** [algorithms/paillier/encoding.py L6-L96](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/paillier/encoding.py#L6-L96)

## Overview

Paillier encryption operates exclusively on non-negative integers less than the public key modulus `n`. However, practical applications require encrypting signed integers and floating-point numbers. The `EncodedNumber` class provides a transformation layer that:

1. Maps signed integers to the valid range using modular arithmetic
2. Represents floating-point numbers using variable-precision fixed-point arithmetic
3. Preserves homomorphic properties (addition and scalar multiplication)
4. Tracks precision metadata via an unencrypted exponent field

The encoding must satisfy two critical properties:

* `Decode(Encode(a) + Encode(b)) = a + b`
* `Decode(Encode(a) * k) = a * k` (for scalar k)

**Sources:** [algorithms/paillier/encoding.py L23-L76](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/paillier/encoding.py#L23-L76)

## EncodedNumber Class Structure

```mermaid
classDiagram
    class EncodedNumber {
        +PaillierPublicKey public_key
        +int encoding
        +int exponent
        +int BASE = 16
        +float LOG2_BASE
        +int FLOAT_MANTISSA_BITS
        +init(public_key, encoding, exponent)
        +encode(public_key, scalar, precision, max_exponent) : EncodedNumber
        +decode() : int or float
        +decrease_exponent_to(new_exp) : EncodedNumber
    }
    class PaillierPublicKey {
        +int n
        +int max_int
    }
    EncodedNumber -- PaillierPublicKey : references
```

### Core Attributes

| Attribute | Type | Purpose |
| --- | --- | --- |
| `public_key` | `PaillierPublicKey` | Reference to public key (needed for `n` and `max_int`) |
| `encoding` | `int` | The encoded integer value, must be in range <FileRef file-url="[https://github.com/pfsongzw/py-he/blob/2c89dd3c/0](https://github.com/pfsongzw/py-he/blob/2c89dd3c/0), n) |

## Encoding Pipeline

```mermaid
flowchart TD

INT["int scalar"]
FLOAT["float scalar"]
INT_PREC["prec_exponent = 0(no fractional part)"]
FLOAT_PREC["Calculate from mantissa:bin_flt_exponent = frexp(scalar)[1]bin_lsb_exponent = bin_flt_exponent - FLOAT_MANTISSA_BITSprec_exponent = floor(bin_lsb_exponent / LOG2_BASE)"]
EXP_SELECT["exponent = min(max_exponent, prec_exponent)if max_exponent provided"]
INT_REP["int_rep = round(scalar * BASE^(-exponent))using fractions.Fraction for precision"]
VALIDATE["Check: abs(int_rep) <= max_intmax_int ≈ n/3"]
WRAP["encoding = int_rep % n(wraps negatives to upper range)"]
ENCODED["EncodedNumber(public_key, encoding, exponent)"]

    VALIDATE --> WRAP
    WRAP --> ENCODED
subgraph Output ["Output"]
    ENCODED
end

subgraph Modular_Wrapping ["Modular Wrapping"]
    WRAP
end

subgraph Range_Validation ["Range Validation"]
    VALIDATE
end

subgraph Integer_Conversion ["Integer Conversion"]
    INT_REP
end

subgraph Exponent_Selection ["Exponent Selection"]
    EXP_SELECT
end

subgraph Precision_Calculation ["Precision Calculation"]
    INT_PREC
    FLOAT_PREC
end

subgraph Input_Types ["Input Types"]
    INT
    FLOAT
    INT --> INT
    FLOAT --> FLOAT
end
```

**Sources:** [algorithms/paillier/encoding.py L111-L199](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/paillier/encoding.py#L111-L199)

## Signed Integer Encoding

The Paillier scheme only supports non-negative integers, but signed integers are encoded using modular arithmetic properties. The key insight is that modulo `n`, negative numbers can be represented as large positive numbers.

### Integer Range Mapping

```mermaid
flowchart TD

POS["Positive: 0 to max_int(≈ n/3)"]
OVERFLOW["Overflow Detection Zone:max_int to n - max_int"]
NEG["Negative: n - max_int to n(represents negative values)"]
EX1["+42 → encoding = 42"]
EX2["-42 → encoding = n - 42"]
EX3["Values > max_int → OverflowError"]

    POS -->|maps to| EX1
    NEG -->|maps to| EX2
    OVERFLOW -->|triggers| EX3
subgraph Encoding_Examples ["Encoding Examples"]
    EX1
    EX2
    EX3
end

subgraph Valid_Integer_Space ["Valid Integer Space"]
    POS
    OVERFLOW
    NEG
end
```

### Encoding Algorithm for Integers

For an integer `value`:

1. **Exponent**: Set `exponent = 0` (no fractional scaling needed)
2. **Validation**: Check `abs(value) <= max_int` where `max_int ≈ n/3`
3. **Modular wrap**: `encoding = value % n` * Positive values: `encoding = value` (unchanged) * Negative values: `encoding = n + value` (wraps to upper range)

The overflow detection zone (between `max_int` and `n - max_int`) catches arithmetic overflows.

**Sources:** [algorithms/paillier/encoding.py L36-L199](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/paillier/encoding.py#L36-L199)

## Floating-Point Encoding

Floating-point numbers use a variable-precision fixed-point scheme where the precision is tracked via the `exponent` field. The value represented is:

```
actual_value = encoding * BASE^exponent
```

### Precision Calculation

```mermaid
flowchart TD

START["Float input: scalar"]
FREXP["Extract binary exponent:mantissa, bin_flt_exponent = frexp(scalar)"]
LSB["Calculate least significant bit position:bin_lsb_exponent = bin_flt_exponent - FLOAT_MANTISSA_BITS"]
BASE_CONV["Convert to BASE 16 exponent:prec_exponent = floor(bin_lsb_exponent / LOG2_BASE)"]
MAX_CHECK["max_exponentspecified?"]
MIN_EXP["exponent = min(max_exponent, prec_exponent)"]
USE_PREC["exponent = prec_exponent"]
SCALE["int_rep = round(scalar / BASE^exponent)using Fraction for exact arithmetic"]
RESULT["EncodedNumber with calculated exponent"]

    START --> FREXP
    FREXP --> LSB
    SCALE --> RESULT
```

### Key Design Decisions

| Decision | Rationale |
| --- | --- |
| Variable exponent | Different numbers may need different precision levels |
| BASE = 16 | Balances encoding compactness with information leakage |
| Unencrypted exponent | Necessary for homomorphic arithmetic alignment |
| Fraction arithmetic | Avoids floating-point rounding errors during encoding |

### Example Encoding

For `scalar = 3.14159` with default precision:

1. **Binary analysis**: `frexp(3.14159)` yields exponent ≈ 2
2. **LSB position**: `2 - 53 = -51` (53 is mantissa bits)
3. **BASE 16 exponent**: `floor(-51 / 4) = -13`
4. **Integer representation**: `round(3.14159 * 16^13) = 53518196531453952`
5. **Encoding**: `53518196531453952 % n`
6. **Result**: `EncodedNumber(public_key, encoding, exponent=-13)`

**Sources:** [algorithms/paillier/encoding.py L164-L192](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/paillier/encoding.py#L164-L192)

## Decoding Process

Decoding converts an `EncodedNumber` back to a Python int or float by reversing the encoding transformation.

```mermaid
flowchart TD

START["EncodedNumber(encoding, exponent)"]
VALIDATE["Validate: encoding < n"]
SIGN_CHECK["encoding <=max_int?"]
POS["Positive number:mantissa = encoding"]
NEG_CHECK["encoding >=n - max_int?"]
NEG["Negative number:mantissa = encoding - n"]
OVERFLOW["OverflowError:Overflow detected"]
EXP_CHECK["exponent >= 0?"]
INT_MULT["Integer multiplication:return mantissa * BASE^exponent"]
FLOAT_DIV["Float division:return mantissa / BASE^(-exponent)"]
RESULT["int or float result"]

    START --> VALIDATE
```

### Decoding Algorithm

1. **Corruption check**: Verify `encoding < n`
2. **Sign determination**: * If `encoding <= max_int`: positive, `mantissa = encoding` * If `encoding >= n - max_int`: negative, `mantissa = encoding - n` * Otherwise: overflow detected
3. **Scale application**: * If `exponent >= 0`: Return `mantissa * BASE^exponent` (exact integer) * If `exponent < 0`: Return `mantissa / BASE^(-exponent)` (may produce float)

The function returns an `int` when the result is an exact integer, and a `float` otherwise.

**Sources:** [algorithms/paillier/encoding.py L201-L233](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/paillier/encoding.py#L201-L233)

## Exponent Management

### The decrease_exponent_to Method

Homomorphic addition requires operands to have the same exponent. The `decrease_exponent_to` method converts an `EncodedNumber` to a lower (more negative) exponent without changing its decoded value.

```mermaid
flowchart TD

ORIGINAL["EncodedNumber:encoding = Eexponent = e"]
SCALE["Multiply encoding by BASE^(e - new_exp):new_encoding = E * BASE^(e - new_exp) % n"]
NEW["EncodedNumber:encoding = new_encodingexponent = new_exp"]
INVARIANT["Decoded value unchanged:E * BASE^e = new_encoding * BASE^new_exp"]

    NEW --> INVARIANT
subgraph Transformation ["Transformation"]
    ORIGINAL
    SCALE
    NEW
    ORIGINAL --> SCALE
    SCALE --> NEW
end
```

### Algorithm

```
def decrease_exponent_to(self, new_exp):
    if new_exp > self.exponent:
        raise ValueError('Cannot increase exponent')
    
    factor = pow(self.BASE, self.exponent - new_exp)
    new_enc = self.encoding * factor % self.public_key.n
    return EncodedNumber(self.public_key, new_enc, new_exp)
```

### Use Cases

| Use Case | Description |
| --- | --- |
| **Homomorphic addition** | Align exponents before adding encrypted numbers |
| **Precision hiding** | Fix exponent to a standard value to reduce information leakage |
| **Protocol standardization** | Ensure all transmitted numbers use a common exponent |

### Limitations

* **One-way operation**: Cannot increase exponent without decryption
* **Overflow risk**: Multiplication by large `factor` may exceed `n`
* **No warning**: Silent overflow can occur if `new_exp` is too negative

**Sources:** [algorithms/paillier/encoding.py L235-L265](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/paillier/encoding.py#L235-L265)

## Integration with Paillier Operations

```mermaid
flowchart TD

USER_INT["int: 42"]
USER_FLOAT["float: 3.14"]
ENCODE["EncodedNumber.encode()"]
ENCODED["EncodedNumber object(encoding, exponent)"]
ENCRYPT["PaillierPublicKey.encrypt()"]
ENC_NUM["EncryptedNumber object(ciphertext, exponent)"]
ADD["EncryptedNumber.add()"]
MUL["EncryptedNumber.mul()"]
DECRYPT["PaillierPrivateKey.decrypt()"]
DECODE["EncodedNumber.decode()"]
RESULT["int or float result"]

    ENCODED --> ENCRYPT
    DECRYPT --> ENCODED
    ENCODED --> DECODE
    DECODE --> RESULT
subgraph User_Space_Result ["User Space Result"]
    RESULT
end

subgraph Decryption_Layer ["Decryption Layer"]
    DECRYPT
    DECODE
end

subgraph Homomorphic_Operations ["Homomorphic Operations"]
    ADD
    MUL
end

subgraph Encryption_Layer_paillierpy ["Encryption Layer (paillier.py)"]
    ENCRYPT
    ENC_NUM
end

subgraph Encoding_Layer_encodingpy ["Encoding Layer (encoding.py)"]
    ENCODE
    ENCODED
    ENCODE --> ENCODED
end

subgraph User_Space ["User Space"]
    USER_INT
    USER_FLOAT
end
```

The `EncodedNumber` class serves as an intermediate representation:

1. **Before encryption**: User values → `EncodedNumber` → `EncryptedNumber`
2. **After decryption**: `EncryptedNumber` → `EncodedNumber` → User values
3. **During operations**: Exponent is preserved in `EncryptedNumber` for arithmetic alignment

The exponent is never encrypted, which enables:

* Proper alignment during homomorphic addition
* Correct scaling during homomorphic multiplication
* Efficient decoding without additional decryption

**Sources:** [algorithms/paillier/encoding.py L6-L33](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/paillier/encoding.py#L6-L33)

## Precision and Information Leakage

### Precision Configuration

| Parameter | Purpose | Trade-off |
| --- | --- | --- |
| `precision` | Minimum distinguishable value | Lower precision → smaller encodings, faster computation |
| `max_exponent` | Upper bound on exponent | Limits information leakage at cost of precision |
| `BASE` | Exponentiation base | Larger BASE → less leakage per exponent value |

### Information Leakage

The unencrypted exponent reveals information about the number's magnitude:

* **Exponent ≈ 0**: Number is close to an integer
* **Large negative exponent**: Number has many decimal places or is very small
* **Multiple numbers with same exponent**: Possibly related values

Mitigation strategies:

1. Use `decrease_exponent_to` to standardize exponents
2. Set `max_exponent` to limit variability
3. Choose larger `BASE` (though default 16 is already reasonable)

**Sources:** [algorithms/paillier/encoding.py L56-L154](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/paillier/encoding.py#L56-L154)

## Error Handling

The encoding system includes several validation checks:

```mermaid
flowchart TD

CHECK1["Encoding: abs(int_rep) <= max_int?"]
CHECK2["Decoding: encoding < n?"]
CHECK3["Decoding: encoding in valid ranges?"]
CHECK4["decrease_exponent_to: new_exp <= exponent?"]
ERROR1["ValueError:'Integer needs to be within +/- max_int'"]
ERROR2["ValueError:'Attempted to decode corrupted number'"]
ERROR3["OverflowError:'Overflow detected in decrypted number'"]
ERROR4["ValueError:'New exponent should be more negative'"]

    CHECK1 -->|No| ERROR1
    CHECK2 -->|No| ERROR2
    CHECK3 -->|No| ERROR3
    CHECK4 -->|No| ERROR4
```

**Error Conditions:**

* **Encoding validation** [algorithms/paillier/encoding.py L194-L196](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/paillier/encoding.py#L194-L196) : Rejects integers outside ±`max_int`
* **Decoding validation** [algorithms/paillier/encoding.py L211-L213](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/paillier/encoding.py#L211-L213) : Detects corrupted encodings
* **Overflow detection** [algorithms/paillier/encoding.py L217-L221](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/paillier/encoding.py#L217-L221) : Catches arithmetic overflows
* **Exponent constraints** [algorithms/paillier/encoding.py L260-L262](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/paillier/encoding.py#L260-L262) : Prevents exponent increases

**Sources:** [algorithms/paillier/encoding.py L194-L262](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/paillier/encoding.py#L194-L262)