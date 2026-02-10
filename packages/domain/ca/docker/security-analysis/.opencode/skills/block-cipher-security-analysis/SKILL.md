---
name: block-cipher-security-analysis
description: Generate comprehensive security analysis reports for block cipher algorithms(AES、DES、3DES、Rijndael、Serpent、Twofish、RC6、MARS、SM4、Camellia、ARIA、CLEFIA...) based on academic research from DBLP and other cryptographic databases
---

# Block Cipher Security Analysis Skill

This skill generates comprehensive security analysis reports for block cipher cryptographic algorithms by searching and analyzing academic research papers from multiple authoritative cryptographic sources including:

- **DBLP** (Digital Bibliography & Library Project) - https://dblp.org
- **Cryptology ePrint Archive** - https://eprint.iacr.org
- **IEEE Xplore** - https://ieeexplore.ieee.org
- **ACM Digital Library** - https://dl.acm.org
- **SpringerLink** - https://link.springer.com
- **Google Scholar** - https://scholar.google.com
- **Semantic Scholar** - https://www.semanticscholar.org
- **arXiv Cryptography** - https://arxiv.org/list/cs.CR/recent

## When to Use This Skill

Use this skill when you need to:

- Generate a security analysis report for a specific block cipher (DES, AES, Blowfish, Twofish, etc.)
- Analyze cryptanalytic attacks on block ciphers with verified academic references
- Create comprehensive reports on cipher vulnerabilities with proper citations
- Evaluate the current security status of legacy or modern block ciphers
- Compile attack complexity tables from peer-reviewed research

## How It Works

The skill follows a systematic process:

1. **Identify Target Cipher**: Parse the block cipher algorithm name from user request
2. **Check Local References**: First look in `references/papers/{cipher}/` for existing paper summaries
3. **DBLP Literature Search**: Query DBLP for cryptanalysis papers (with 2-3 second delays between requests)
4. **Paper Verification**: Validate paper metadata (authors, venue, year, DOI/URL)
5. **Attack Classification**: Categorize attacks (differential, linear, impossible differential, etc.)
6. **Complexity Extraction**: Extract time/data complexity from paper abstracts and titles
7. **Report Generation**: Create structured security analysis report with comprehensive coverage
8. **Reference Validation**: Ensure all citations are accurate and verifiable
9.  **Markdown File Output**: Save report to `{working_directory}/reports/` (NOT `.opencode/skills/.../reports/`)
    - **CRITICAL**: Use `os.getcwd()` to get working directory, then create `reports/` subdirectory
    - **NEVER** save to `.opencode/skills/block-cipher-security-analysis/reports/`
    - Correct path: `{working_directory}/reports/{cipher}_security_analysis_{timestamp}.md`
10. **DOCX Conversion (AUTOMATIC)**: Automatically convert MD to DOCX using pandoc with professional formatting
    - **REQUIRED**: Always generate both MD and DOCX files
    - Use enhanced pandoc options for best formatting (TOC, numbered sections, etc.)
    - Save DOCX to same directory: `{working_directory}/reports/{cipher}_security_analysis_{timestamp}.docx`

## Automatic DOCX Generation

The skill **automatically generates DOCX files** alongside Markdown files. No manual conversion needed!

### Prerequisites
Pandoc must be installed on your system:
```bash
# Windows
winget install JohnMacFarlane.Pandoc

# Mac
brew install pandoc

# Linux
apt install pandoc
```

### Automatic Conversion Features
The skill will automatically:
- Convert MD to DOCX after generating the report
- Apply professional formatting with enhanced pandoc options
- Generate table of contents
- Number sections automatically
- Format tables and code blocks properly
- Save both files to the same directory

### Manual Conversion (Optional)
If you need to manually convert an existing report:
```bash
pandoc reports/DES_security_analysis.md -o reports/DES_security_analysis.docx
```

## Report Structure

The generated report follows this format:

### 1. 算法基本信息 (Algorithm Overview)
- Block size, key size, number of rounds
- Cipher structure (Feistel, SPN, ARX, etc.)
- Design date and standardization history
- Core components (S-boxes, permutations, key schedule)

### 2. 安全性分析概览 (Security Analysis Overview)
- **Attack complexity summary table** with columns:
  - 攻击类型 (Attack Type)
  - 最佳攻击轮数 (Best Attack Rounds)
  - 时间复杂度 (Time Complexity)
  - 数据复杂度 (Data Complexity)
  - 代表性研究 (Representative Research) with verified citations
- Security boundary assessment
- Current standardization status (NIST, ISO, deprecated/active)

### 3. 差分密码分析详述 (Differential Cryptanalysis)
- **研究概述 (Research Overview)** - 详细说明要求见下文
- **代表性研究 (Representative Studies)** - 详细说明要求见下文
- **安全结论 (Security Conclusions)** - 详细说明要求见下文

### 4. 线性密码分析详述 (Linear Cryptanalysis)
- **研究概述 (Research Overview)** - 详细说明要求见下文
- **代表性研究 (Representative Studies)** - 详细说明要求见下文
- **安全结论 (Security Conclusions)** - 详细说明要求见下文

### 5. 不可能差分分析详述 (Impossible Differential Cryptanalysis)
- **研究概述 (Research Overview)** - 详细说明要求见下文
- **代表性研究 (Representative Studies)** - 详细说明要求见下文
- **安全结论 (Security Conclusions)** - 详细说明要求见下文

### 6. 相关密钥攻击详述 (Related-Key Attacks)
- **研究概述 (Research Overview)** - 详细说明要求见下文
- **代表性研究 (Representative Studies)** - 详细说明要求见下文
- **安全结论 (Security Conclusions)** - 详细说明要求见下文

### 7. 中间相遇攻击详述 (Meet-in-the-Middle Attacks)
- **研究概述 (Research Overview)** - 详细说明要求见下文
- **代表性研究 (Representative Studies)** - 详细说明要求见下文
- **安全结论 (Security Conclusions)** - 详细说明要求见下文

---

## Detailed Content Requirements for Attack Sections

**Each attack type section (Sections 3-7) MUST contain the following three subsections with comprehensive, detailed content:**

### Research Overview - Detailed Requirements

**Goal**: Provide a comprehensive background introduction to the attack method, helping readers understand the nature and development history of the attack.

**Required Content (2-4 sentences for each item)**:

1. **Origin and Development**:
   - When, by whom, and at which conference/journal the attack was first proposed
   - Core ideas and mathematical principles of the attack method
   - Historical significance in cryptography

2. **Attack Principle**:
   - Basic working principle of the attack (explained in accessible language)
   - Weaknesses or properties of the cipher algorithm exploited by the attack
   - Attack model (chosen-plaintext, known-plaintext, related-key, etc.)

3. **Applicability to Target Cipher**:
   - When this attack method was first applied to the target cipher
   - Why the cipher is vulnerable/resistant to this type of attack
   - Main challenges and limitations of the attack

4. **Research Timeline**:
   - Early research (1990s or earlier)
   - Mid-period developments (2000-2010)
   - Recent advances (2011-present)
   - Mark key breakthrough studies

**Example (Differential Cryptanalysis on DES)**:
```markdown
#### Research Overview

Differential cryptanalysis was first systematically proposed by Biham and Shamir in 1990,
with their seminal paper presented at CRYPTO 1990. This method analyzes how plaintext pair
differences propagate through the encryption process, exploiting non-uniform differential
distribution properties of S-boxes to recover key information. The introduction of differential
cryptanalysis marked a major milestone in modern cryptanalysis, fundamentally changing block
cipher design philosophy.

The core principle of this attack is: select plaintext pairs with specific differences and
observe the ciphertext differences after encryption. Because DES S-boxes have non-uniform
differential propagation characteristics, certain input differences produce specific output
differences with high probability. Attackers can use these high-probability differential
characteristics to construct multi-round differential paths and ultimately recover key bits
through statistical analysis.

Although DES's 8 S-boxes were designed with resistance to differential attacks in mind
(NSA was aware of this attack during design), exploitable differential characteristics still
exist. Biham and Shamir demonstrated that full 16-round DES can be attacked with approximately
$2^{47}$ chosen plaintexts. While the complexity exceeds exhaustive search, this result has
significant theoretical importance, establishing the security boundary of DES.

**Research Timeline**:
- **1990**: Biham & Shamir first proposed the differential cryptanalysis framework [1]
- **1991**: Complete DES differential analysis results published in Journal of Cryptology [2]
- **1994**: Biham proposed improved differential analysis techniques [3]
- **2000s**: Differential-linear combined attacks and other variants emerged [4]
- **2010s**: Automated differential path search techniques developed [5]
```

---

### Representative Studies - Detailed Requirements

**Goal**: Provide detailed introduction of 3-6 key papers, demonstrating research progress and technical evolution of the attack method.

**Each paper MUST include**:

1. **Basic Information**:
   - Authors (full names), publication year
   - Conference/journal name (complete name)
   - Paper title

2. **Research Summary (3-5 sentences)**:
   - Main contributions and innovations of the paper
   - Technical methods or improvement strategies adopted
   - Attack target (full-round/reduced-round, key length)

3. **Attack Complexity**:
   - Time complexity (use $2^n$ format)
   - Data complexity (number of chosen/known plaintexts)
   - Memory complexity (if applicable)
   - Number of rounds attacked

4. **Significance**:
   - Improvements compared to previous work
   - Impact on subsequent research
   - Practical security impact assessment

**Format Example**:
```markdown
#### Representative Studies

**1. Biham & Shamir (1991) [1]** - Seminal Work

- **Paper**: "Differential Cryptanalysis of DES-like Cryptosystems"
- **Published**: Journal of Cryptology, Vol. 4, No. 1, pp. 3-72
- **Contribution**: First systematic application of differential cryptanalysis to DES,
  establishing a complete theoretical framework. The paper analyzed differential distribution
  tables for all DES S-boxes and constructed high-probability differential characteristics
  covering multiple rounds. The authors proved that carefully chosen differential paths can
  effectively distinguish DES from random permutations.
- **Complexity**:
  - Rounds attacked: 16 rounds (full DES)
  - Time complexity: $2^{47}$ encryption operations
  - Data complexity: $2^{47}$ chosen plaintext pairs
- **Significance**: This was the first theoretical attack on full DES. Although complexity
  exceeds exhaustive search ($2^{56}$), it established the theoretical security boundary of
  DES and provided important guidance for subsequent cipher design.

**2. Matsui & Yamagishi (1992) [6]** - Differential Analysis Improvement

- **Paper**: "A New Method for Known Plaintext Attack of FEAL Cipher"
- **Published**: EUROCRYPT 1992, LNCS 658, pp. 81-91
- **Contribution**: Proposed improved differential cryptanalysis techniques, introducing more
  efficient key recovery strategies. Although primarily targeting the FEAL cipher, the
  techniques provided important inspiration for DES analysis. The paper demonstrated how to
  use partial key guessing to reduce overall attack complexity.
- **Complexity**:
  - Rounds attacked: Applicable to reduced-round versions
  - Time complexity: Significantly lower than original differential attack
  - Data complexity: $2^{21}$ known plaintexts
- **Significance**: Demonstrated that differential analysis techniques can be further optimized,
  laying the foundation for subsequent DES attack improvements.

**3. Knudsen (1994) [7]** - Truncated Differentials

- **Paper**: "Truncated and Higher Order Differentials"
- **Published**: FSE 1994, LNCS 1008, pp. 196-211
- **Contribution**: Introduced the concept of truncated differentials, which do not require
  exact differential values but only consider partial bit positions of the difference. This
  method greatly increased the number of usable differential characteristics and improved
  attack flexibility. The paper also discussed the concept of higher-order differentials and
  their application in cryptanalysis.
- **Complexity**:
  - Effective against reduced-round versions of DES
  - Significantly reduced data complexity requirements
- **Significance**: Truncated differentials became the theoretical foundation for subsequent
  impossible differential and other advanced differential techniques.

[Continue listing 4-6 papers...]
```

---

### Security Conclusions - Detailed Requirements

**Goal**: Comprehensively analyze the actual threat level of the attack method to the target cipher and provide clear security assessment.

**Required Content**:

1. **Current Best Attack Summary**:
   - Most effective known attack and its complexity
   - Maximum number of rounds attackable
   - Comparison with exhaustive search complexity

2. **Security Boundary Analysis**:
   - Secure round threshold under this attack method
   - Whether the full-round algorithm is secure
   - Security margin assessment

3. **Practical Threat Assessment**:
   - Whether the attack is feasible in practice
   - Required resources (computing power, storage, data acquisition)
   - Impact on real-world applications

4. **Comparison with Other Attacks**:
   - Efficiency comparison with other attack methods
   - Whether more effective attack methods exist
   - Comprehensive assessment of attack importance

5. **Protection Recommendations** (if applicable):
   - How to defend against this type of attack
   - Key management recommendations
   - Usage restrictions or migration recommendations

**Format Example**:
```markdown
#### Security Conclusions

**Current Best Attack**:
For differential cryptanalysis of DES, the most effective attack remains the original work
by Biham and Shamir, requiring approximately $2^{47}$ chosen plaintexts and similar time
complexity. Subsequent improvements have mainly focused on reducing data complexity or
attacking variants (such as DES-X).

**Security Boundary Analysis**:
- Full 16-round DES: Differential attack complexity $2^{47}$, lower than exhaustive search
  $2^{56}$, theoretically insecure
- Secure round threshold: Approximately 15+ rounds needed to resist differential attack
- Security margin: DES design reserved approximately 9 rounds of security margin
  (about 7 rounds out of 16 can be effectively attacked)

**Practical Threat Assessment**:
While $2^{47}$ chosen plaintexts are theoretically feasible, obtaining such a large amount
of chosen plaintext in practical attack scenarios is extremely difficult. Therefore, the
practical threat of differential cryptanalysis to DES is low. However, the theoretical
significance of this result is substantial:
- Proved that DES's key space ($2^{56}$) is its true security bottleneck
- Promoted development of stronger cipher algorithms (such as AES)
- Established differential analysis as a security standard that must be considered in
  cipher design

**Comparison with Other Attacks**:
| Attack Method | Time Complexity | Data Complexity | Practical Feasibility |
|--------------|-----------------|-----------------|----------------------|
| Differential Cryptanalysis | $2^{47}$ | $2^{47}$ CP | Low |
| Linear Cryptanalysis | $2^{43}$ | $2^{43}$ KP | Medium |
| Exhaustive Search | $2^{56}$ | 1 | High (with dedicated hardware) |

Conclusion: Linear cryptanalysis is more effective than differential analysis, but the main
security threat to DES still comes from its short 56-bit key.

**Protection Recommendations**:
1. Single DES should not be used in new systems
2. If compatibility is required, use 3DES (effective key length 112 bits)
3. Strong recommendation to migrate to AES-128 or stronger modern cipher algorithms
```

---

## Complete Attack Section Template

The following is a complete attack type section template for reference when generating reports:

```markdown
## X. [Attack Name] in Detail

### Research Overview

[Paragraph 1: Attack Origin]
[Attack method name] was first proposed by [authors] in [year] at [conference/journal].
The core idea of this method is [brief principle description]. The introduction of this
attack method [explain historical significance].

[Paragraph 2: Attack Principle]
The basic principle of this attack is [detailed explanation of how it works]. Attackers
need [explain attack model and conditions]. Through [specific steps], attackers can
[achievable effect].

[Paragraph 3: Applicability to Target Cipher]
For [target cipher], this attack method [explain applicability]. The [specific component]
of [target cipher] makes it [vulnerable/resistant] to this type of attack because
[explain reason].

[Paragraph 4: Research Timeline]
Research development history:
- **[Year]**: [Milestone event] [citation number]
- **[Year]**: [Milestone event] [citation number]
- **[Year]**: [Milestone event] [citation number]
- **[Year]**: [Milestone event] [citation number]

### Representative Studies

**1. [Authors] ([Year]) [citation number]** - [Brief description]

- **Paper**: "[Complete paper title]"
- **Published**: [Conference/journal full name], [Volume/LNCS number], pp. [page range]
- **Contribution**: [3-5 sentences describing main contributions, technical methods, attack target]
- **Complexity**:
  - Rounds attacked: [X rounds]
  - Time complexity: $2^{n}$ [operation type]
  - Data complexity: $2^{m}$ [plaintext type]
  - Memory complexity: $2^{k}$ (if applicable)
- **Significance**: [Explain the importance and impact of this work]

**2. [Authors] ([Year]) [citation number]** - [Brief description]
[Same format as above...]

**3. [Authors] ([Year]) [citation number]** - [Brief description]
[Same format as above...]

[Continue listing 4-6 important papers]

### Security Conclusions

**Current Best Attack**:
[Summarize the most effective current attack, including complexity and rounds attacked]

**Security Boundary Analysis**:
- Full [N]-round [cipher name]: [Attack name] complexity $2^{X}$, [comparison with exhaustive search]
- Secure round threshold: [Y] rounds
- Security margin: [Assessment]

**Practical Threat Assessment**:
[Assess the practical feasibility and real-world threat level of the attack]

**Comparison with Other Attacks**:
| Attack Method | Time Complexity | Data Complexity | Practical Feasibility |
|--------------|-----------------|-----------------|----------------------|
| [Attack 1] | $2^{X}$ | $2^{Y}$ | [High/Medium/Low] |
| [Attack 2] | $2^{X}$ | $2^{Y}$ | [High/Medium/Low] |

**Protection Recommendations**:
1. [Recommendation 1]
2. [Recommendation 2]
3. [Recommendation 3]
```

### 8. 综合安全性评估 (Comprehensive Security Assessment)
- Security boundary summary
- Main threat analysis
- Practical security impact
- Standardization status

### 9. 参考文献 (References)
- **All references must be verified from DBLP**
- **Use sequential numbering: [1], [2], [3], etc.**
- **In-text citations must match the bibliography numbers**
- Include: Authors, Year, Title, Conference/Journal, Publisher, DOI/URL
- Format: `[N] Author, A., & Author, B. (Year). Title. In *Venue* (pp. X–Y). Publisher.`
- Example:
  ```
  In section: "Matsui (1993) proposed linear cryptanalysis [3]."
  In references: "[3] Matsui, M. (1993). Linear Cryptanalysis Method for DES Cipher..."
  ```

## Usage

### Output Files

**The skill automatically generates BOTH Markdown and DOCX files:**

**File naming format**: `{cipher}_security_analysis_{YYYYMMDD}_{HHMMSS}.md/docx`

Examples:
- `AES_security_analysis_20260206_143022.md`
- `DES_security_analysis_20260206_160530.docx`

The timestamp MUST include both date AND time (hours, minutes, seconds) to avoid filename conflicts.

1. **Markdown file**: `reports/{cipher}_security_analysis_{YYYYMMDD}_{HHMMSS}.md`
2. **DOCX file**: `reports/{cipher}_security_analysis_{YYYYMMDD}_{HHMMSS}.docx` (auto-generated)

### DOCX Conversion - MANDATORY

**IMPORTANT: You MUST use the provided Python script to convert MD to DOCX. Do NOT run pandoc directly!**

```bash
# REQUIRED: Use this command to convert MD to DOCX
python .opencode/skills/block-cipher-security-analysis/scripts/convert_to_docx.py reports/{cipher}_security_analysis_{YYYYMMDD}_{HHMMSS}.md
```

The script automatically:
- Locates the correct reference template (with 黑体 headings, 宋体 body text)
- Adds table of contents
- Numbers sections
- Applies proper formatting

**DO NOT** run pandoc directly - always use the `convert_to_docx.py` script to ensure correct template usage.

### Creating a Custom Reference Template

To create a professional reference template:

1. **Generate default template**:
   ```bash
   pandoc -o templates/reference.docx --print-default-data-file reference.docx
   ```

2. **Open in Microsoft Word** and customize styles:
   - **Title**: 22pt, Bold, Dark Blue (#003366), Center aligned
   - **Heading 1**: 16pt, Bold, Dark Blue, Bottom border
   - **Heading 2**: 14pt, Bold, Medium Blue (#005293)
   - **Heading 3**: 12pt, Bold, Light Blue (#336699)
   - **Heading 4**: 11pt, Bold, Dark Gray
   - **Normal**: 11pt, SimSun/Times New Roman, 1.5 line spacing
   - **Table**: Grid style with header row bold and centered

3. **Set Chinese fonts** (for CJK support):
   - Body text: SimSun (宋体) or Microsoft YaHei (微软雅黑)
   - Headings: Microsoft YaHei (微软雅黑)
   - Code: Consolas or Source Code Pro

4. **Save the template** to `templates/reference.docx`

5. **Use with pandoc**:
   ```bash
   pandoc report.md -o report.docx --reference-doc=templates/reference.docx --toc --number-sections
   ```

### Template Location

Place the reference template at:
```
.opencode/skills/block-cipher-security-analysis/templates/reference.docx
```

**DOCX Output Features**:
- ✅ Professional styled headings (blue color scheme)
- ✅ Automatic table of contents
- ✅ Numbered sections (1, 1.1, 1.2, 2, 2.1, etc.)
- ✅ CJK (Chinese) font support
- ✅ Professional table formatting with borders
- ✅ Syntax highlighting for code blocks
- ✅ Comfortable reading layout (1.5 line spacing)
- ✅ Both MD and DOCX files automatically generated in `reports/` directory

**Prerequisites**: Pandoc must be installed. Install with: `winget install JohnMacFarlane.Pandoc`

### Basic Command

```
Generate a block cipher security analysis report for [cipher name]
```

### Example Requests

**Analyze DES:**
```
Generate a comprehensive security analysis report for DES block cipher based on DBLP research
```

```
请帮我生成 DES 密码安全性分析报告
```

**Analyze AES:**
```
Create a security analysis report for AES-128 with attack complexity table and verified references
```

```
请帮我生成 AES 密码安全性分析报告
```

**Analyze legacy cipher:**
```
Analyze the security of 3DES and provide cryptanalytic research citations from DBLP
```

**Compare ciphers:**
```
Generate comparative security analysis for DES vs AES with attack complexity comparison
```

## Example Usage Session

Here's a complete example of using this skill:

### User Request
```
Generate a comprehensive security analysis report for DES
```

### Skill Interaction

**Step 1: Report Generation**

The skill will:
- Search multiple cryptographic databases (DBLP, ePrint, Google Scholar, etc.)
- Emphasize attack method sections with detailed analysis
- Balance theoretical and practical analysis
- Include full historical timeline
- Generate a comprehensive report
- **Automatically convert to DOCX format**

**Step 2: File Output**

```
✓ Security analysis report generated successfully!

📄 Report Details:
   - Cipher: DES
   - Markdown: ./reports/DES_security_analysis_20260201_143022.md
   - DOCX: ./reports/DES_security_analysis_20260201_143022.docx

Report structure:
   ✓ 1. 算法基本信息 (3 pages)
   ✓ 2. 安全性分析概览 (2 pages)
   ✓ 3. 差分密码分析详述 (4 pages) ← Emphasized with 4-6 citations
   ✓ 4. 线性密码分析详述 (4 pages) ← Emphasized with 4-6 citations
   ✓ 5. 不可能差分分析详述 (3 pages) ← Emphasized with 3-5 citations
   ✓ 6. 相关密钥攻击详述 (3 pages) ← Emphasized with 3-5 citations
   ✓ 7. 中间相遇攻击详述 (2 pages) ← Emphasized with 3-5 citations
   ✓ 8. 综合安全性评估 (3 pages)
   ✓ 9. 参考文献 (25+ verified citations from multiple sources)

Total: ~24 pages of detailed cryptanalysis

You can now:
   - Open the Markdown file in your text editor
   - Open the DOCX file in Microsoft Word
   - Convert to PDF using pandoc (from DOCX or MD)
   - Share with colleagues or include in academic work
```

For a complete example of the generated report content, see [references/EXAMPLE_OUTPUT.md](references/EXAMPLE_OUTPUT.md).

## Implementation Requirements

### Critical Requirements for Reference Accuracy

1. **Multi-Source Literature Search Strategy**:
   - **IMPORTANT: Check local references first** - Look in `references/papers/{cipher}/` directory before making web requests
   - **🎯 Target: Collect 25-35 papers for comprehensive analysis (MINIMUM 20)**
   - **Primary sources (use in order)**:
     1. Local references in `references/papers/{cipher}/`
     2. DBLP (https://dblp.org) - Best for conference/journal papers
     3. Cryptology ePrint Archive (https://eprint.iacr.org) - Latest research and preprints
     4. Google Scholar (https://scholar.google.com) - Comprehensive coverage
     5. Semantic Scholar (https://www.semanticscholar.org) - AI-powered paper discovery
     6. IEEE Xplore (https://ieeexplore.ieee.org) - IEEE publications
     7. ACM Digital Library (https://dl.acm.org) - ACM publications
     8. arXiv (https://arxiv.org/list/cs.CR/recent) - Preprints

   **⚠️ CRITICAL - Search Tool Rules (MUST FOLLOW):**
   - **ALWAYS use WebSearch tool, NEVER use WebFetch for searching papers**
   - WebFetch on DBLP URLs will return 404 errors - DO NOT USE IT
   - ✅ CORRECT: `WebSearch "DES differential cryptanalysis CRYPTO EUROCRYPT"`
   - ❌ WRONG: `WebFetch https://dblp.org/rec/journals/xxx.html` (causes 404 loop)

   **⚠️ Error Handling (MUST FOLLOW):**
   - **If ANY search returns 404 or error: SKIP immediately, move to next query**
   - **DO NOT retry failed URLs - this causes infinite loops**
   - **Maximum 2 consecutive errors before switching to next data source**
   - **If web search keeps failing: Stop searching and use well-known papers from knowledge**

   **🔍 MANDATORY Search Queries (MUST execute ALL of these for each cipher):**

   **Phase 1 - General searches (3 queries):**
   - "{cipher} cryptanalysis"
   - "{cipher} security analysis"
   - "{cipher} attack"

   **Phase 2 - Classical attacks (4 queries):**
   - "{cipher} differential cryptanalysis"
   - "{cipher} linear cryptanalysis"
   - "{cipher} differential attack"
   - "{cipher} linear attack"

   **Phase 3 - Advanced differential attacks (3 queries):**
   - "{cipher} impossible differential"
   - "{cipher} truncated differential"
   - "{cipher} boomerang attack"

   **Phase 4 - Key-related attacks (3 queries):**
   - "{cipher} related-key attack"
   - "{cipher} key schedule"
   - "{cipher} weak keys"

   **Phase 5 - Structural attacks (4 queries):**
   - "{cipher} meet-in-the-middle"
   - "{cipher} biclique attack"
   - "{cipher} integral attack"
   - "{cipher} square attack"

   **Phase 6 - Other attacks (3 queries):**
   - "{cipher} algebraic attack"
   - "{cipher} side-channel"
   - "{cipher} fault attack"

   **Phase 7 - Reduced rounds and surveys (2 queries):**
   - "{cipher} reduced round attack"
   - "{cipher} cryptanalysis survey"

   **Total: 22 search queries minimum per cipher**

   - Use WebSearch instead of WebFetch when possible (more stable)
   - **Add 2-3 second delays between consecutive web requests** to avoid rate limiting
   - **Expand search limit**: Perform 15-25 web requests per cipher, covering ALL attack types above
   - **Minimum citation requirement per section**:
     - 差分密码分析: 4-6 papers
     - 线性密码分析: 4-6 papers
     - 不可能差分分析: 3-5 papers
     - 相关密钥攻击: 3-5 papers
     - 中间相遇攻击: 3-5 papers
     - 其他攻击类型: 3-5 papers
   - If rate limit error occurs, move to next source or rely on local references
   - Verify author names, publication year, and venue
   - Include permanent links (DBLP permalink, ePrint ID, DOI)
   - Cross-check papers across multiple sources for validation

   **📚 MUST-INCLUDE Classic Papers (add these even if not found in search):**

   For AES:
   - Daemen & Rijmen (2002) - The Design of Rijndael (book)
   - NIST FIPS 197 (2001) - AES Standard
   - Bogdanov et al. (2011) - Biclique Cryptanalysis of Full AES, ASIACRYPT
   - Biryukov & Khovratovich (2009) - Related-Key Attacks on AES-192/256, ASIACRYPT
   - Demirci & Selçuk (2008) - Meet-in-the-Middle Attack on AES, FSE
   - Gilbert & Minier (2000) - Collision Attack on Rijndael
   - Ferguson et al. (2000) - Improved Cryptanalysis of Rijndael, FSE

   For DES:
   - NIST FIPS 46 (1977) - DES Standard
   - Biham & Shamir (1991) - Differential Cryptanalysis of DES, CRYPTO
   - Matsui (1993) - Linear Cryptanalysis Method for DES, EUROCRYPT
   - Diffie & Hellman (1977) - Exhaustive Cryptanalysis of NBS DES

   For SM4:
   - GM/T 0002-2012 - SM4 Chinese Standard
   - Liu et al. - SM4 Design Specification

2. **Citation Format Must Be Accurate**:
   - **CRITICAL: Use sequential reference numbers [1], [2], [3], etc.**
   - **NEVER use DBLP record IDs** (like [7151864]) in the report text
   - In-text citations must reference the numbered bibliography at the end
   - Author names in correct order
   - Exact paper title
   - Correct conference/journal name and year
   - Page numbers when available
   - DOI or permanent URL in the bibliography only

   **Example of CORRECT citation format**:
   ```
   Biham & Shamir (1991) introduced differential cryptanalysis [1].
   
   ## 9. 参考文献
   [1] Biham, E., & Shamir, A. (1991). Differential Cryptanalysis...
   ```

   **Example of INCORRECT citation format** (DO NOT USE):
   ```
   Biham & Shamir (1991) [BihamS91]  ← Wrong
   Biham & Shamir (1991) [7151864]   ← Wrong (DBLP ID)
   ```

3. **No Fabricated References**:
   - Every citation must correspond to a real paper
   - If a paper cannot be verified, do not include it
   - Prefer well-known conferences: CRYPTO, EUROCRYPT, ASIACRYPT, FSE, CT-RSA
   - **IMPORTANT: Only cite papers DIRECTLY related to the target cipher**
   - Do NOT include papers about other ciphers unless they are comparison papers
   - Example: For AES report, do NOT cite Camellia-only or PRESENT-only papers

4. **Attack Complexity Must Be From Papers**:
   - Extract complexity values from paper abstracts or titles
   - If exact complexity unavailable, indicate as "未明确报告" (Not explicitly reported)
   - Never guess or estimate complexity values

5. **Comprehensive Literature Coverage Requirements**:
   - **CRITICAL: Minimum 25-30 references required for major ciphers (AES, DES, 3DES)**
   - **Minimum 15-20 references for other block ciphers**
   - **Distribution by attack type**:
     - Differential cryptanalysis: 4-6 papers
     - Linear cryptanalysis: 4-6 papers
     - Impossible differential: 3-5 papers
     - Related-key attacks: 3-5 papers
     - Meet-in-the-middle: 3-5 papers
     - Other attacks (algebraic, side-channel, integral): 3-5 papers
   - **Time period coverage**:
     - Historical papers (1990-2000): 20-30%
     - Modern papers (2001-2010): 30-40%
     - Recent papers (2011-present): 30-40%
   - **If fewer than 20 papers found**: Expand search to include:
     - Block cipher comparison papers mentioning the target cipher
     - Survey papers on cryptanalysis techniques
     - Papers attacking reduced-round versions
     - PhD theses and technical reports
     - Workshop papers (SAC, CHES, etc.)

## Key Cryptographic Venues (for Reference Validation)

**Tier 1 Conferences (prioritize these):**
- CRYPTO (International Cryptology Conference)
- EUROCRYPT (European Cryptology Conference)
- ASIACRYPT (International Conference on the Theory and Application of Cryptology)

**Tier 2 Conferences (very important):**
- FSE (Fast Software Encryption) - Primary venue for block cipher attacks
- PKC (Public Key Cryptography)
- CT-RSA (Cryptographers' Track at RSA Conference)
- TCC (Theory of Cryptography Conference)

**Tier 3 Workshops (good sources for more papers):**
- SAC (Selected Areas in Cryptography)
- CHES (Cryptographic Hardware and Embedded Systems)
- INDOCRYPT (International Conference on Cryptology in India)
- ACISP (Australasian Conference on Information Security and Privacy)
- ACNS (Applied Cryptography and Network Security)

**Major Journals:**
- Journal of Cryptology (Springer)
- IEEE Transactions on Information Theory
- Designs, Codes and Cryptography
- IEEE Transactions on Computers
- Theoretical Computer Science

**Preprint Archives:**
- Cryptology ePrint Archive (https://eprint.iacr.org) - MUST check for each cipher
- arXiv Cryptography (https://arxiv.org/list/cs.CR/recent)

## Example Output Format

See the DES security analysis report provided by the user as the reference template. The report should include:

- Clear section headers in Chinese with English subtitles
- Attack complexity table with LaTeX math notation ($2^{56}$)
- Detailed attack descriptions with historical context
- **Verified references in academic citation format**
- Security assessment based on current standards (NIST, ISO)

## Features

- **DBLP-Verified Citations**: All references validated against DBLP database
- **Attack Complexity Tables**: Structured comparison of cryptanalytic attacks
- **Historical Context**: Evolution of attacks from early differential cryptanalysis to modern techniques
- **Standardization Status**: Current NIST/ISO status and deprecation timeline
- **Chinese + English**: Bilingual report format suitable for academic documentation
- **Automatic Markdown File Generation**: Reports are automatically saved to `./reports/` directory with descriptive filenames

## Best Practices

1. **Comprehensive Search Strategy**:
   - **CRITICAL: Use multiple search queries to find 20-30+ papers**
   - Start with broad queries: "[cipher name] cryptanalysis"
   - **Attack-specific queries** (search ALL of these):
     - "[cipher name] differential cryptanalysis"
     - "[cipher name] linear cryptanalysis"
     - "[cipher name] impossible differential"
     - "[cipher name] related-key attack"
     - "[cipher name] meet-in-the-middle"
     - "[cipher name] algebraic attack"
     - "[cipher name] integral attack"
     - "[cipher name] boomerang attack"
   - **Author-specific searches**: Look for papers by known cryptanalysts:
     - Biham, Shamir (differential cryptanalysis pioneers)
     - Matsui (linear cryptanalysis)
     - Knudsen (impossible differential)
     - Kelsey, Schneier, Wagner (related-key attacks)
     - Bogdanov, Rechberger (modern attacks)
   - **Time-period searches**: "[cipher name] cryptanalysis 2010-2024" for recent work
   - **Use multiple databases**: Don't rely on just DBLP - check ePrint, Google Scholar, Semantic Scholar

2. **Citation Verification**:
   - Always check DBLP for paper metadata
   - Prefer papers with DOI or ePrint Archive links
   - Verify author names and affiliations
   - Cross-reference publication year with conference proceedings
   - **Validate each paper exists before citing it**

3. **Attack Classification**:
   - Differential Cryptanalysis (Biham & Shamir paradigm)
   - Linear Cryptanalysis (Matsui paradigm)
   - Impossible Differential (Knudsen, Biham extensions)
   - Related-Key Attacks (Kelsey, Schneier, Wagner)
   - Meet-in-the-Middle (Diffie-Hellman, modern extensions)
   - Algebraic Attacks (Courtois, Pieprzyk)
   - Integral/Square Attacks (Knudsen, Wagner)
   - Boomerang Attacks (Wagner)

4. **Complexity Reporting**:
   - Use standard notation: $2^{n}$ for computational complexity
   - Distinguish time complexity vs data complexity
   - Note attack model (chosen-plaintext, known-plaintext, related-key)

5. **File Output**:
   - Reports are automatically saved to `./reports/` directory
   - Filename format: `{cipher}_security_analysis_{timestamp}.md`
   - **DO NOT include YAML frontmatter** - start directly with the report title
   - You can specify a custom output directory if needed

## Output File Structure

Each generated report is saved as a Markdown file with the following structure:

### Filename Convention

```
{cipher}_security_analysis_{timestamp}.md
```

**Examples**:
- `DES_security_analysis_20260201_143022.md`
- `AES_security_analysis_20260201_150315.md`
- `3DES_security_analysis_20260201_162145.md`

### File Content Structure

**IMPORTANT: Do NOT include YAML frontmatter. Start directly with the title.**

```markdown
# DES 分组密码安全性分析报告

## 1. 算法基本信息 (Algorithm Overview)
...

## 9. 参考文献 (References)
...
```

### Output Directory

- **Default**: `./reports/` (created automatically if doesn't exist)
- **Custom**: You can specify a custom directory in the skill invocation
- **Organization**: Files are organized by timestamp, making it easy to track report history

## How to Find More Papers (Troubleshooting Low Citation Count)

If you're getting fewer than 20 references, try these additional search strategies:

### For AES specifically:
1. **Must-include classic papers**:
   - Daemen & Rijmen 2002 (The Design of Rijndael - the original book)
   - NIST FIPS 197 (2001) - The AES standard
   - Daemen et al. 1997 (Square attack - precursor to integral attacks)

2. **Key cryptanalysis papers (MUST search for these)**:
   - Bogdanov et al. 2011 (Biclique attack on full AES - ASIACRYPT) - **Most important recent attack**
   - Biryukov & Khovratovich 2009 (Related-key attacks on AES-192/256 - ASIACRYPT)
   - Demirci & Selçuk 2008 (Meet-in-the-middle on AES - FSE)
   - Gilbert & Minier 2000 (Collision attack on Rijndael)
   - Ferguson et al. 2000 (Improved cryptanalysis of Rijndael)

3. **Search queries for more AES papers**:
   - "AES biclique attack"
   - "AES square attack" or "AES integral attack"
   - "AES impossible differential"
   - "AES related-key"
   - "AES side-channel" (for implementation attacks)
   - "Rijndael cryptanalysis" (original name)
   - "AES key schedule attack"
   - "AES algebraic attack" or "AES XSL attack"

4. **Important AES researchers to search**:
   - Joan Daemen, Vincent Rijmen (designers)
   - Alex Biryukov, Dmitry Khovratovich (related-key attacks)
   - Andrey Bogdanov (biclique attacks)
   - Henri Gilbert (early analysis)
   - Lars Knudsen (integral attacks)

### For DES specifically:
1. **Classic papers (1977-1995)**:
   - Diffie & Hellman 1977 (exhaustive search)
   - Biham & Shamir 1990-1991 (differential cryptanalysis)
   - Matsui 1993-1994 (linear cryptanalysis)

2. **Search for variants and extensions**:
   - "DES reduced rounds"
   - "DESX" or "DES-X"
   - "triple DES" or "3DES"
   - "DES weak keys"
   - "DES complementation property"

3. **Search for comparison papers**:
   - "AES vs DES"
   - "block cipher comparison" + DES
   - "symmetric cipher survey" + DES

4. **Search by specific attack improvements**:
   - "improved differential DES"
   - "DES linear attack improvement"
   - "DES practical attack"

5. **Check these specific databases**:
   - Cryptology ePrint Archive: Search "DES" (filter by "symmetric")
   - DBLP: Use advanced search with venue filter (CRYPTO, EUROCRYPT, FSE)
   - Google Scholar: "DES cryptanalysis" with year ranges (1990-2000, 2000-2010, etc.)

6. **Workshop and journal papers**:
   - SAC proceedings
   - Journal of Cryptology articles
   - FSE workshop papers (annual conference focused on symmetric crypto)

### For SM4 specifically:
1. **Must-include papers**:
   - GM/T 0002-2012 (Chinese standard specification)
   - Liu et al. (SM4 design and analysis)

2. **Search queries**:
   - "SM4 cryptanalysis"
   - "SM4 differential attack"
   - "SM4 linear attack"
   - "SMS4" (alternative name)
   - "Chinese block cipher"

### General strategies for any cipher:
1. **Search ePrint Archive thoroughly**: https://eprint.iacr.org/search?q={cipher}
2. **Check FSE proceedings**: Most block cipher attacks are published at FSE
3. **Search Google Scholar with date ranges**: Split into 5-year periods
4. **Look for survey papers**: "block cipher cryptanalysis survey"
5. **Check PhD theses**: Often contain comprehensive literature reviews
6. **Search for "reduced-round" attacks**: These are more common than full-round attacks

## Limitations

- **Paper Availability**: Some sources may have access restrictions or paywalls
- **Language Barrier**: Some papers may be in non-English languages
- **Complexity Extraction**: May require reading full papers for exact complexity values
- **Historical Papers**: Pre-1990 papers may have limited online metadata
- **Rate Limiting**: Web requests are throttled to avoid overwhelming servers
- **Multi-source validation**: Cross-referencing multiple sources takes additional time

## Dependencies

This skill uses multiple literature databases:
- **DBLP API** (https://dblp.org/search/publ/api) - Primary source for conference/journal papers
- **Cryptology ePrint Archive** (https://eprint.iacr.org) - Latest cryptography preprints
- **Google Scholar** - Comprehensive academic search
- **Semantic Scholar** - AI-enhanced paper discovery
- **IEEE Xplore** - IEEE publications (may require access)
- **ACM Digital Library** - ACM publications (may require access)
- **arXiv Cryptography** - Open-access preprints
- **Pandoc** - Required for automatic DOCX conversion (install: `winget install JohnMacFarlane.Pandoc`)

No additional Python packages required beyond standard web search capabilities.

## Security and Ethics

- This skill analyzes cryptographic algorithms for **educational and security assessment purposes**
- Reports should be used to inform migration from weak to strong ciphers
- Do not use attack descriptions to compromise real-world systems
- Always recommend current standards (AES, ChaCha20) over legacy ciphers

## Notes

- **Reference accuracy is critical**: Incorrect citations undermine report credibility
- Use DBLP as the primary source of truth for paper metadata
- When in doubt about a citation, omit it rather than guess
- Prefer seminal papers with high citation counts
- Include Cryptology ePrint Archive IDs when available (e.g., "ePrint 2011/449")