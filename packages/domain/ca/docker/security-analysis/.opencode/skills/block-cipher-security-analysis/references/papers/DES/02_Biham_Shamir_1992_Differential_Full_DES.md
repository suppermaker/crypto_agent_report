# Differential Cryptanalysis of the Full 16-round DES

**Authors**: Eli Biham, Adi Shamir

**Year**: 1992

**Venue**: CRYPTO 1992, LNCS 740

**Pages**: 487-496

**Publisher**: Springer

**DOI**: https://doi.org/10.1007/3-540-48071-4_34

**DBLP**: https://dblp.org/rec/conf/crypto/BihamS92

## Abstract

This paper extends our differential cryptanalytic attack to the full 16-round DES. While the attack is not practical, it demonstrates that DES has no significant safety margin beyond its key length.

## Key Contributions

- Extension of differential cryptanalysis to full DES
- Analysis of 16-round DES security
- Demonstration that DES security relies primarily on key length

## Attack Complexity

- **Target**: 16-round DES (full)
- **Time Complexity**: 2^55.1
- **Data Complexity**: 2^47 chosen plaintexts
- **Attack Type**: Chosen-plaintext attack

## Significance

This paper showed that full DES can be broken faster than brute force (2^56), though the attack is still impractical. It reinforced that DES's main weakness is its short key length.

## Citation

```
[2] Biham, E., & Shamir, A. (1992). Differential Cryptanalysis of the Full 16-round DES. In *CRYPTO 1992*, LNCS 740 (pp. 487-496). Springer.
```