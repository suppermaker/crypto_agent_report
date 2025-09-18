# Contribution Guidelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/basic.yml](.github/workflows/basic.yml)
- [.gitignore](.gitignore)
- [.travis.yml](.travis.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [cpp/sig_linking_test.cpp](cpp/sig_linking_test.cpp)
- [docs/.Doxyfile](docs/.Doxyfile)
- [docs/FUZZING.md](docs/FUZZING.md)
- [flake.lock](flake.lock)
- [flake.nix](flake.nix)
- [scripts/doxyfy.py](scripts/doxyfy.py)
- [scripts/format_code.sh](scripts/format_code.sh)
- [scripts/run_doxygen.sh](scripts/run_doxygen.sh)
- [tests/fuzz_test_sig.c](tests/fuzz_test_sig.c)
- [tests/run_astyle.sh](tests/run_astyle.sh)
- [tests/test_leaks.py](tests/test_leaks.py)

</details>



This page outlines the process and requirements for contributing to liboqs, including code style guidelines, pull request procedures, testing requirements, and CI workflow integration. For information on the CI/CD infrastructure specifically, see [CI/CD Infrastructure](#6.1). For details on the algorithm integration process, refer to [Algorithm Integration Process](#6.2).

## Overview

The Open Quantum Safe (OQS) core team welcomes contributions in various forms:

- Discussions for input or feedback
- Bug reports or feature requests via issues 
- Code and documentation changes via pull requests

The project uses GitHub for all contribution activities and maintains automated testing and quality control systems to ensure high code standards.

### Baseline Design Goals

liboqs contains many different post-quantum cryptography (PQC) algorithms maintained by a small team. To ensure long-term maintainability:

- Contributions to general logic should be algorithm-independent where possible
- Algorithm-specific changes should consider compatibility with other algorithms of the same type (KEM or SIG)
- Algorithm contributors should ideally provide long-term support or a contact person

Sources: [CONTRIBUTING.md:8-14]()

## Code Style and Formatting

The project follows a modified Google code formatting style defined in the `.astylerc` file. The CI pipeline enforces this style automatically.

### Using the Formatting Tools

The `astyle` tool is used to check formatting. Due to variations across versions and platforms, the project provides a convenience script for consistent formatting:

```bash
LIBOQS_DIR=<liboqs directory> ./scripts/format_code.sh
```

This script has been tested on x86_64 Ubuntu and arm64 macOS.

### Line Endings

All source files must use UNIX line endings (LF). Windows line endings (CRLF) will cause CI failures.

Sources: [CONTRIBUTING.md:33-43](), [scripts/format_code.sh:1-23](), [tests/run_astyle.sh:1-28]()

## Contribution Workflow

### Contribution Process

```mermaid
flowchart TD
    A["Idea or Issue"] --> B["Determine Contribution Type"]
    B --> C1["Discussion for Feedback"]
    B --> C2["Issue for Bug/Feature"]
    B --> C3["Code Change via PR"]
    
    C3 --> D1["Fork Repository"]
    D1 --> D2["Make Changes"]
    D2 --> D3["Format Code with format_code.sh"]
    D3 --> D4["Run Local Tests"]
    D4 --> D5["Create Pull Request"]
    
    D5 --> E["CI Tests Run"]
    E --> F["Team Review"]
    F --> G["Address Feedback"]
    G --> H["Merge"]
```

Sources: [CONTRIBUTING.md:15-31](), [README.md:193-194]()

### Pull Request Guidelines

When submitting a pull request:

1. Clearly state the purpose of the PR
2. Reference any related issues
3. Ensure all CI tests pass before marking as "Ready for Review"
4. Be responsive to feedback

For new features, include tests that verify the functionality, and ensure these tests are integrated into the CI pipeline.

Sources: [CONTRIBUTING.md:23-31](), [CONTRIBUTING.md:81-84]()

## Testing Framework and Requirements

liboqs has a comprehensive testing framework that includes:

| Test Type | Purpose | Key Files |
|-----------|---------|-----------|
| Unit Tests | Verify correctness | `tests/test_*.c` |
| Performance Tests | Measure efficiency | `tests/speed_*.c` |
| Memory Tests | Check for leaks | `tests/test_*_mem.c` |
| Known Answer Tests | Verify against expected outputs | `tests/kat_*.c` |
| Fuzzing Tests | Find bugs through randomized inputs | `tests/fuzz_*.c` |
| Constant-Time Tests | Detect timing side-channels | `tests/constant_time/` |

All new code should include appropriate tests or extend existing ones to maintain code quality and security.

Sources: [README.md:144-159](), [tests/CMakeLists.txt:67-107](), [tests/CMakeLists.txt:109-187](), [docs/FUZZING.md:1-78](), [tests/test_leaks.py:1-46]()

## CI Integration

The project uses GitHub Actions for automated testing. Contributors should understand how this system interacts with their changes.

```mermaid
flowchart TD
    A["Pull Request"] --> B[".github/workflows/basic.yml"]
    
    B --> C1["workflowcheck Job"]
    B --> C2["stylecheck Job"]
    B --> C3["upstreamcheck Job"]
    B --> C4["buildcheck Job"]
    B --> C5["cppcheck Job"]
    B --> C6["fuzzbuildcheck Job"]
    
    C1 --> D1["actionlint - Validates GitHub Actions"]
    C2 --> D2["test_code_conventions.py - Style Check"]
    C2 --> D3["run_doxygen.sh - Documentation Check"]
    C3 --> D4["copy_from_upstream.py - External Code Checks"]
    C4 --> D5["cmake/ninja - Minimal Build Testing"]
    C5 --> D6["C++ Linking Test"]
    C6 --> D7["Fuzzing Build Test"]
    
    D1 --> E["CI Status Report"]
    D2 --> E
    D3 --> E
    D4 --> E
    D5 --> E
    D6 --> E
    D7 --> E
```

### Running CI on Your Branch

Only a minimal set of tests run automatically on push to save resources. To trigger more thorough testing before creating a PR, include the string "[full tests]" in a commit message.

### Running CI Locally

You can use [Act](https://github.com/nektos/act) to execute GitHub CI jobs locally:

```bash
act -l # Displays all GitHub CI jobs
act -j some-job # Executes "some-job"
```

When installed as a GitHub extension, prefix commands with `gh`.

Sources: [CONTRIBUTING.md:45-79](), [.github/workflows/basic.yml:1-174]()

## Repository Structure for Contributions

Understanding where your contribution fits in the codebase is important for effective development.

```mermaid
flowchart TD
    A["Contribution Types"] --> B1["Algorithm Implementation"]
    A --> B2["Core Library"]
    A --> B3["Testing"]
    A --> B4["Documentation"]
    A --> B5["Build System"]
    
    B1 --> C1["src/kem/ - KEM Algorithms"]
    B1 --> C2["src/sig/ - Signature Algorithms"]
    B1 --> C3["src/sig_stfl/ - Stateful Signatures"]
    
    B2 --> D1["src/common/ - Shared Utilities"]
    B2 --> D2["src/oqs.h - Main API"]
    
    B3 --> E1["tests/test_*.c - Unit Tests"]
    B3 --> E2["tests/speed_*.c - Performance"]
    B3 --> E3["tests/kat_*.c - Known Answer Tests"]
    B3 --> E4["tests/fuzz_*.c - Fuzzing"]
    
    B4 --> F1["doxygen API Documentation"]
    B4 --> F2["docs/algorithms/ - Algorithm Docs"]
    
    B5 --> G1["CMakeLists.txt - Build Config"]
    B5 --> G2[".CMake/ - CMake Modules"]
```

Sources: [src/CMakeLists.txt:1-200](), [CMakeLists.txt:1-333]()

## Code of Conduct

All contributors must adhere to the project's Code of Conduct, which promotes a respectful, inclusive community environment. Key principles include:

- Demonstrating empathy and respect
- Giving and accepting constructive feedback professionally
- Focusing on what's best for the community
- Avoiding disrespectful or harassing behavior

The full Code of Conduct is available in the repository and violations can be reported to conduct@openquantumsafe.org.

Sources: [CODE_OF_CONDUCT.md:1-128]()

## Security Considerations

When contributing to cryptographic code, be mindful of security aspects:

- Side-channel vulnerabilities (timing, power analysis)
- Memory safety and proper cleanup
- Error handling and validation
- Algorithm-specific security properties

Security vulnerabilities should be reported according to the process in SECURITY.md, not through public issues.

Sources: [SECURITY.md:1-36](), [README.md:82-94]()

## Getting Help

If you're looking for issues to work on, check the [open issues tagged "good first issue" or "help wanted"](https://github.com/open-quantum-safe/liboqs/issues).

If your contribution isn't receiving attention, tag one or more of the most active contributors to request review.

Sources: [CONTRIBUTING.md:86-94]()