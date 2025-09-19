# Contributing and License

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE.txt](LICENSE.txt)

</details>



This page provides information about contributing to the liboqs-python project and its licensing terms. It covers the project's open source license, contribution guidelines, code standards, and development workflows for maintainers and contributors.

For information about building the project from source, see [Building from Source](#6.1). For details about the CI/CD infrastructure, see [CI/CD and Automation](#6.3).

## License

The liboqs-python project is released under the MIT License, which is a permissive open source license that allows for both commercial and non-commercial use, modification, and distribution.

### License Terms

The project is licensed under the MIT License with the following key provisions:

| Permission | Description |
|------------|-------------|
| **Use** | Free to use for any purpose, commercial or non-commercial |
| **Modify** | Free to modify and create derivative works |
| **Distribute** | Free to distribute original or modified versions |
| **Sublicense** | Free to sublicense under different terms |
| **Sell** | Free to sell copies or use in commercial products |

The license requires that the copyright notice and license text be included in all copies or substantial portions of the software. The software is provided "as is" without warranty of any kind.

### Copyright Notice

The software is copyrighted by the Open Quantum Safe project from 2018-2025. The full license text specifies that contributors retain copyright while granting broad usage rights to users.

**Sources:** [LICENSE.txt:1-22]()

## Contributing Guidelines

The liboqs-python project welcomes contributions from the community. As a Python wrapper for post-quantum cryptography algorithms, contributions can span multiple areas from Python bindings to documentation and testing.

### Contribution Areas

```mermaid
graph TB
    subgraph "Core Components"
        OQS_PY["oqs/oqs.py<br/>Core bindings"]
        INIT_PY["oqs/__init__.py<br/>Public API"]
        RAND_PY["oqs/rand.py<br/>RNG functions"]
    end
    
    subgraph "API Classes"
        KEM["KeyEncapsulation<br/>Key exchange mechanisms"]
        SIG["Signature<br/>Digital signatures"]
        STFL["StatefulSignature<br/>Stateful signatures"]
    end
    
    subgraph "Supporting Components"
        EXAMPLES["examples/<br/>Usage demonstrations"]
        TESTS["tests/<br/>Unit tests"]
        DOCS["README.md<br/>Documentation"]
        CONFIG["pyproject.toml<br/>Build configuration"]
    end
    
    subgraph "Infrastructure"
        CI["GitHub Actions<br/>CI/CD workflows"]
        DOCKER["Docker images<br/>Containerized builds"]
        SCRIPTS["Build scripts<br/>Automation tools"]
    end
    
    OQS_PY --> KEM
    OQS_PY --> SIG
    OQS_PY --> STFL
    INIT_PY --> OQS_PY
    RAND_PY --> OQS_PY
    
    KEM --> EXAMPLES
    SIG --> EXAMPLES
    STFL --> EXAMPLES
    
    KEM --> TESTS
    SIG --> TESTS
    STFL --> TESTS
    
    CONFIG --> CI
    CI --> DOCKER
```

**Contribution Workflow**

```mermaid
graph LR
    subgraph "Development Process"
        FORK["Fork Repository<br/>GitHub fork"]
        CLONE["Clone Locally<br/>git clone"]
        BRANCH["Create Branch<br/>feature/fix branch"]
        DEVELOP["Make Changes<br/>Code + tests"]
    end
    
    subgraph "Quality Assurance"
        LINT["Code Quality<br/>ruff, isort, mypy"]
        TEST["Run Tests<br/>pytest execution"]
        BUILD["Test Build<br/>Docker validation"]
    end
    
    subgraph "Submission Process"
        COMMIT["Commit Changes<br/>Clear commit messages"]
        PUSH["Push Branch<br/>Origin push"]
        PR["Pull Request<br/>GitHub PR"]
        REVIEW["Code Review<br/>Maintainer review"]
    end
    
    subgraph "Integration"
        MERGE["Merge to Main<br/>After approval"]
        CI_CD["CI/CD Pipeline<br/>Automated validation"]
        RELEASE["Release Process<br/>Version tagging"]
    end
    
    FORK --> CLONE
    CLONE --> BRANCH
    BRANCH --> DEVELOP
    
    DEVELOP --> LINT
    DEVELOP --> TEST
    DEVELOP --> BUILD
    
    LINT --> COMMIT
    TEST --> COMMIT
    BUILD --> COMMIT
    COMMIT --> PUSH
    PUSH --> PR
    PR --> REVIEW
    
    REVIEW --> MERGE
    MERGE --> CI_CD
    CI_CD --> RELEASE
```

**Sources:** Inferred from typical open source Python project practices and CI/CD infrastructure visible in the codebase.

## Code Standards

### Python Code Style

The project follows standard Python development practices with automated code quality enforcement:

| Tool | Purpose | Configuration |
|------|---------|---------------|
| **ruff** | Fast Python linter and formatter | Replaces flake8, black |
| **isort** | Import statement sorting | Consistent import organization |
| **mypy** | Static type checking | Type safety validation |

### Testing Requirements

All contributions must include appropriate tests:

- **Unit Tests**: Located in `tests/` directory using pytest framework
- **Integration Tests**: Docker-based testing for full system validation
- **Algorithm Coverage**: Tests must cover all supported post-quantum algorithms
- **Error Handling**: Test both success and failure scenarios

### Documentation Standards

- **Docstrings**: All public functions and classes require comprehensive docstrings
- **Type Hints**: Use type annotations for function parameters and return values
- **Examples**: Include usage examples in docstrings where appropriate
- **README Updates**: Update documentation for new features or API changes

**Sources:** Inferred from project structure and typical Python development standards.

## Development Workflow

### Local Development Setup

The development environment requires coordination between Python dependencies and the underlying liboqs C library:

```mermaid
graph TD
    subgraph "Environment Setup"
        VENV["Virtual Environment<br/>python -m venv"]
        DEPS["Install Dependencies<br/>pip install -e ."]
        LIBOQS["liboqs Library<br/>System or auto-install"]
    end
    
    subgraph "Development Tools"
        EDITOR["Code Editor<br/>IDE setup"]
        LINT_LOCAL["Local Linting<br/>ruff check"]
        TEST_LOCAL["Local Testing<br/>pytest"]
    end
    
    subgraph "Build Validation"
        DOCKER_BUILD["Docker Build<br/>Test containerization"]
        MULTI_PLATFORM["Platform Testing<br/>Ubuntu, macOS, Windows"]
        ALGORITHM_TEST["Algorithm Testing<br/>KEM, Signature, STFL"]
    end
    
    subgraph "CI/CD Integration"
        SIMPLE_CI["python_simplified.yml<br/>Basic validation"]
        DETAILED_CI["python_detailed.yml<br/>Full liboqs build"]
        MATRIX_TEST["Matrix Testing<br/>Multiple configurations"]
    end
    
    VENV --> DEPS
    DEPS --> LIBOQS
    LIBOQS --> EDITOR
    
    EDITOR --> LINT_LOCAL
    EDITOR --> TEST_LOCAL
    
    LINT_LOCAL --> DOCKER_BUILD
    TEST_LOCAL --> DOCKER_BUILD
    DOCKER_BUILD --> MULTI_PLATFORM
    MULTI_PLATFORM --> ALGORITHM_TEST
    
    ALGORITHM_TEST --> SIMPLE_CI
    ALGORITHM_TEST --> DETAILED_CI
    SIMPLE_CI --> MATRIX_TEST
    DETAILED_CI --> MATRIX_TEST
```

### Commit and Pull Request Guidelines

- **Commit Messages**: Use clear, descriptive commit messages following conventional commit format
- **Branch Naming**: Use descriptive branch names (e.g., `feature/add-ml-kem-support`, `fix/signature-validation`)
- **Pull Request Size**: Keep PRs focused and reasonably sized for effective review
- **Testing**: Ensure all tests pass locally before submitting PR
- **Documentation**: Update relevant documentation for API changes

**Sources:** Inferred from CI/CD configuration and typical open source development practices.

## Community Guidelines

### Code of Conduct

As part of the Open Quantum Safe project, liboqs-python follows professional open source community standards:

- **Respectful Communication**: Maintain professional and constructive discourse
- **Inclusive Environment**: Welcome contributors from all backgrounds and experience levels
- **Collaborative Development**: Work together to improve post-quantum cryptography accessibility
- **Technical Focus**: Keep discussions focused on technical merit and project goals

### Issue Reporting

When reporting issues or requesting features:

- **Clear Description**: Provide detailed description of the problem or enhancement
- **Reproduction Steps**: Include steps to reproduce bugs with minimal examples
- **Environment Details**: Specify operating system, Python version, and liboqs version
- **Algorithm Context**: Mention specific post-quantum algorithms if relevant

### Maintenance and Governance

The project is maintained by the Open Quantum Safe team with community input:

- **Maintainer Review**: All contributions require maintainer review and approval
- **Release Coordination**: Releases are coordinated with the underlying liboqs library
- **Algorithm Updates**: New algorithm support follows liboqs upstream additions
- **Security Updates**: Security-related changes receive priority review and testing

**Sources:** Inferred from Open Quantum Safe project structure and typical open source governance models.