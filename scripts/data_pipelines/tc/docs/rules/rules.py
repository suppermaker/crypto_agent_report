tpm_key_generation_rule = '''
When working with TPM (Trusted Platform Module), proper key generation and management is essential for security.

Best practices:
```python
# Use TPM for key generation instead of software-based methods
from tss2_pytss import ESAPI

# Initialize TPM context
esapi = ESAPI()

# Create primary key in endorsement hierarchy
primary_key = esapi.create_primary(
    parent_handle=ESAPI.TPM2_RH_ENDORSEMENT,
    in_sensitive=None,  # Let TPM generate random data
    in_public=public_template
)

# Always seal sensitive data to PCR values
sealed_data = esapi.create(
    parent_handle=primary_key,
    in_sensitive=sensitive_data,
    in_public=sealing_template
)
```
'''

sgx_enclave_boundary_rule = '''
When working with Intel SGX, data crossing enclave boundaries must be carefully validated to prevent attacks.

Security rules:
1. Never trust data from untrusted memory
2. Validate all input parameters
3. Use proper attestation before processing sensitive data

Example:
```python
# WRONG - Direct use of untrusted data
def process_data_insecure(untrusted_input):
    return encrypt(untrusted_input)  # Dangerous!

# CORRECT - Validate and sanitize
def process_data_secure(untrusted_input):
    # Copy to enclave memory and validate
    if len(untrusted_input) > MAX_SIZE:
        raise ValueError("Input too large")

    # Sanitize input
    trusted_copy = bytes(untrusted_input)

    # Process in enclave
    return encrypt(trusted_copy)
```
'''
