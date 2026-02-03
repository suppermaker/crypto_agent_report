# TPM2-PYTSS Library Usage Guide

## Introduction
tpm2-pytss is a Python binding for the TPM2 Software Stack (TSS), providing access to TPM 2.0 functionality through Python applications.

## Installation
```bash
pip install tpm2-pytss
```

## Basic Usage

### Initialize ESAPI Context
```python
from tpm2_pytss import ESAPI, TPM2_ALG
esapi = ESAPI()
```

### Key Generation
```python
# Create primary key
primary_handle = esapi.create_primary(
    in_sensitive=TPM2B_SENSITIVE_CREATE(),
    in_public=TPM2B_PUBLIC(
        public_area=TPMT_PUBLIC(
            type=TPM2_ALG.RSA,
            name_alg=TPM2_ALG.SHA256
        )
    )
)
```

### Sealing and Unsealing Data
```python
# Seal data
sensitive_data = b"secret information"
sealed_object = esapi.create(
    parent_handle=primary_handle,
    in_sensitive=TPM2B_SENSITIVE_CREATE(
        sensitive=TPMS_SENSITIVE_CREATE(
            data=TPM2B_SENSITIVE_DATA(sensitive_data)
        )
    )
)

# Load the sealed object
object_handle = esapi.load(
    parent_handle=primary_handle,
    in_private=sealed_object.out_private,
    in_public=sealed_object.out_public
)

# Unseal data
unsealed_data = esapi.unseal(object_handle)
```

### PCR Operations
```python
# Read PCR values
pcr_selection = TPML_PCR_SELECTION([
    TPMS_PCR_SELECTION(
        hash=TPM2_ALG.SHA256,
        pcr_select=[0, 1, 2]
    )
])

pcr_values = esapi.pcr_read(pcr_selection)
```

### Attestation
```python
# Generate quote
quote_data = b"challenge nonce"
quote = esapi.quote(
    sign_handle=attestation_key_handle,
    pcr_select=pcr_selection,
    qualify_data=TPM2B_DATA(quote_data)
)
```

## Error Handling
```python
from tpm2_pytss.exceptions import TPMError

try:
    result = esapi.some_operation()
except TPMError as e:
    print(f"TPM Error: {e}")
```

## Cleanup
```python
# Flush context when done
esapi.flush_context(handle)
```