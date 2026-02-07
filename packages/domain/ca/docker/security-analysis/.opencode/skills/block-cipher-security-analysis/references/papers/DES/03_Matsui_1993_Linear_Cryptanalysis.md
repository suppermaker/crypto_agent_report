# Linear Cryptanalysis Method for DES Cipher

**Authors**: Mitsuru Matsui

**Year**: 1993

**Venue**: EUROCRYPT 1993, LNCS 765

**Pages**: 386-397

**Publisher**: Springer

**DOI**: https://doi.org/10.1007/3-540-48285-7_33

**DBLP**: https://dblp.org/rec/conf/eurocrypt/Matsui93

## Abstract

This paper presents linear cryptanalysis, a new method for attacking block ciphers based on finding linear approximations to describe the action of a block cipher. We successfully apply the technique to break 16-round DES.

## Key Contributions

- Introduction of linear cryptanalysis
- First successful attack on full 16-round DES
- Linear approximation theory for S-boxes
- Piling-up lemma for combining linear approximations

## Attack Complexity

- **Target**: 16-round DES (full)
- **Time Complexity**: 2^43
- **Data Complexity**: 2^43 known plaintexts
- **Attack Type**: Known-plaintext attack

## Significance

This was the first practical attack faster than exhaustive search against full DES. Linear cryptanalysis became one of the two fundamental cryptanalytic techniques (along with differential cryptanalysis) that all modern ciphers must resist.

## Citation

```
[3] Matsui, M. (1993). Linear Cryptanalysis Method for DES Cipher. In *EUROCRYPT 1993*, LNCS 765 (pp. 386-397). Springer.
```