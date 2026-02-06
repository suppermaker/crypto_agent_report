# Cryptanalysis of Skipjack Reduced to 31 Rounds Using Impossible Differentials

**Authors**: Eli Biham, Alex Biryukov, Adi Shamir

**Year**: 1999

**Venue**: EUROCRYPT 1999, LNCS 1592

**Pages**: 12-23

**Publisher**: Springer

**DOI**: https://doi.org/10.1007/3-540-48910-X_2

**DBLP**: https://dblp.org/rec/conf/eurocrypt/BihamBS99

## Abstract

This paper introduces the technique of impossible differential cryptanalysis and applies it to the Skipjack cipher. The technique can also be applied to reduced-round DES variants.

## Key Contributions

- Introduction of impossible differential cryptanalysis
- New cryptanalytic technique combining differential and contradiction
- Application to both Skipjack and DES-like structures
- Analysis of Feistel and non-Feistel designs

## Attack Complexity

- **Target**: Skipjack (31/32 rounds), DES (12 rounds)
- **Time Complexity**: 2^40 for 12-round DES
- **Data Complexity**: 2^40 chosen plaintexts
- **Attack Type**: Chosen-plaintext attack

## Significance

Impossible differential cryptanalysis became a major cryptanalytic tool, particularly effective against ciphers with strong S-boxes. The technique influences modern cipher design.

## Citation

```
[5] Biham, E., Biryukov, A., & Shamir, A. (1999). Cryptanalysis of Skipjack Reduced to 31 Rounds Using Impossible Differentials. In *EUROCRYPT 1999*, LNCS 1592 (pp. 12-23). Springer.
```