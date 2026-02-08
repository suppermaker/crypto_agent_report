# Differential Cryptanalysis of DES-like Cryptosystems

**Authors**: Eli Biham, Adi Shamir

**Year**: 1990

**Venue**: CRYPTO 1990, LNCS 537

**Pages**: 2-21

**Publisher**: Springer

**DOI**: https://doi.org/10.1007/3-540-38424-3_1

**DBLP**: https://dblp.org/rec/conf/crypto/BihamS90

## Abstract

This paper introduces differential cryptanalysis, a new method of cryptanalyzing block ciphers. The method is a chosen plaintext attack which can break DES-like cryptosystems faster than exhaustive search. We demonstrate the technique by analyzing reduced-round variants of DES.

## Key Contributions

- First introduction of differential cryptanalysis
- Theoretical framework for analyzing Feistel ciphers
- Attack on 15-round DES with complexity 2^47
- Analysis of DES S-box design criteria

## Attack Complexity

- **Target**: 15-round DES
- **Time Complexity**: 2^47
- **Data Complexity**: 2^47 chosen plaintexts
- **Attack Type**: Chosen-plaintext attack

## Significance

This groundbreaking paper revealed that DES was designed with resistance to differential cryptanalysis in mind, even though the technique was not publicly known at the time. The paper fundamentally changed cryptographic design and analysis.

## Citation

```
[1] Biham, E., & Shamir, A. (1990). Differential Cryptanalysis of DES-like Cryptosystems. In *CRYPTO 1990*, LNCS 537 (pp. 2-21). Springer.
```
