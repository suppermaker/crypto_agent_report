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
- Research overview
- Representative studies with **verified DBLP citations**
- Security conclusions

### 4. 线性密码分析详述 (Linear Cryptanalysis)
- Research overview
- Representative studies with **verified DBLP citations**
- Security conclusions

### 5. 不可能差分分析详述 (Impossible Differential Cryptanalysis)
- Research overview
- Representative studies with **verified DBLP citations**
- Security conclusions

### 6. 相关密钥攻击详述 (Related-Key Attacks)
- Research overview
- Representative studies with **verified DBLP citations**
- Security conclusions

### 7. 中间相遇攻击详述 (Meet-in-the-Middle Attacks)
- Research overview
- Representative studies with **verified DBLP citations**
- Security conclusions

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

1. **Markdown file**: `reports/{cipher}_security_analysis_{timestamp}.md`
2. **DOCX file**: `reports/{cipher}_security_analysis_{timestamp}.docx` (auto-generated)

### DOCX Conversion Settings

The automatic DOCX conversion uses these enhanced pandoc options:
```bash
pandoc input.md -o output.docx \
  --toc \                      # 自动生成目录
  --toc-depth=2 \              # 目录深度到二级标题
  --number-sections \          # 自动编号章节
  --highlight-style=tango \    # 代码高亮
  -V fontsize=12pt \           # 12pt 字体
  -V geometry:margin=1in \     # 1英寸页边距
  -V linestretch=1.25          # 1.25倍行距
```

**DOCX Output Features**:
- ✅ Automatic table of contents
- ✅ Numbered sections (1, 1.1, 1.2, 2, 2.1, etc.)
- ✅ Professional formatting for tables
- ✅ Syntax highlighting for code blocks
- ✅ Comfortable reading layout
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