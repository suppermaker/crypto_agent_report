# References Directory

This directory contains reference materials for generating block cipher security analysis reports.

## Directory Structure

```
references/
├── README.md                    # This file
├── EXAMPLE_OUTPUT.md           # Example generated reports
├── papers/                     # Academic papers (PDF/MD summaries)
│   ├── DES/
│   │   ├── Biham_Shamir_1991_Differential_Cryptanalysis.md
│   │   ├── Matsui_1993_Linear_Cryptanalysis.md
│   │   └── ...
│   ├── AES/
│   │   ├── Daemen_Rijmen_2002_AES_Design.md
│   │   ├── Biryukov_2009_Related_Key_Attack.md
│   │   └── ...
│   └── common/
│       ├── differential_cryptanalysis_basics.md
│       └── linear_cryptanalysis_basics.md
├── templates/                  # Report templates
│   ├── full_report_template.md
│   ├── attack_section_template.md
│   └── reference_format_examples.md
└── sample_reports/            # Complete example reports
    ├── DES_full_analysis.md
    ├── AES_full_analysis.md
    └── 3DES_security_assessment.md
```

## How to Use These References

When implementing the skill, the agent can:

1. **Check `papers/{cipher}/`** for relevant research papers
2. **Use `templates/`** for formatting guidance
3. **Reference `sample_reports/`** for complete examples
4. **Follow citation formats** from reference_format_examples.md

## Adding New References

When adding new papers or reports:

1. Create a subfolder for the cipher if it doesn't exist
2. Use descriptive filenames: `{Author}_{Year}_{Topic}.md`
3. Include DBLP permalink in the file header
4. Summarize key findings (attack type, complexity, contributions)

## Paper Summary Format

Each paper summary should include:

```markdown
---
title: "Paper Title"
authors: ["Author 1", "Author 2"]
year: 2024
venue: "CRYPTO 2024"
dblp: https://dblp.org/rec/...
eprint: https://eprint.iacr.org/...
---

# Summary

Brief 2-3 sentence summary.

## Key Contributions

- Contribution 1
- Contribution 2

## Attack Details

- **Target**: DES (15 rounds)
- **Type**: Differential cryptanalysis
- **Time Complexity**: 2^47
- **Data Complexity**: 2^47 chosen plaintexts

## Relevance for Reports

This paper should be cited in:
- Section 3: Differential Cryptanalysis
- Attack complexity table

## Citation Format

[1] Author, A., & Author, B. (Year). Title. In *Venue* (pp. X–Y). Publisher.
```

## Priority Papers to Add

### DES
- ✓ Biham & Shamir (1991) - Differential Cryptanalysis
- ✓ Matsui (1993) - Linear Cryptanalysis
- ✓ Matsui (1994) - Experimental Cryptanalysis
- ⬜ Wiener (1993) - DES Key Search

### AES
- ⬜ Daemen & Rijmen (2002) - AES Design Rationale
- ⬜ Biryukov et al. (2009) - Related-Key Attack on AES-256
- ⬜ Bogdanov et al. (2011) - Biclique Cryptanalysis

### 3DES
- ⬜ Merkle & Hellman (1981) - Meet-in-the-Middle
- ⬜ van Oorschot & Wiener (1990) - Two-Key Triple-DES

### General Cryptanalysis
- ⬜ Differential Cryptanalysis overview
- ⬜ Linear Cryptanalysis overview
- ⬜ Impossible Differential techniques
