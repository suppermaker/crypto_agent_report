# Release and Distribution

> **Relevant source files**
> * [.github/workflows/benchmark_tfhe_fft.yml](https://github.com/zama-ai/tfhe-rs/blob/215ded90/.github/workflows/benchmark_tfhe_fft.yml)
> * [.github/workflows/benchmark_tfhe_ntt.yml](https://github.com/zama-ai/tfhe-rs/blob/215ded90/.github/workflows/benchmark_tfhe_ntt.yml)
> * [.github/workflows/make_release.yml](https://github.com/zama-ai/tfhe-rs/blob/215ded90/.github/workflows/make_release.yml)
> * [.github/workflows/make_release_cuda.yml](https://github.com/zama-ai/tfhe-rs/blob/215ded90/.github/workflows/make_release_cuda.yml)
> * [.github/workflows/make_release_tfhe_csprng.yml](https://github.com/zama-ai/tfhe-rs/blob/215ded90/.github/workflows/make_release_tfhe_csprng.yml)
> * [.github/workflows/make_release_tfhe_fft.yml](https://github.com/zama-ai/tfhe-rs/blob/215ded90/.github/workflows/make_release_tfhe_fft.yml)
> * [.github/workflows/make_release_tfhe_ntt.yml](https://github.com/zama-ai/tfhe-rs/blob/215ded90/.github/workflows/make_release_tfhe_ntt.yml)
> * [.github/workflows/make_release_tfhe_versionable.yml](https://github.com/zama-ai/tfhe-rs/blob/215ded90/.github/workflows/make_release_tfhe_versionable.yml)
> * [.github/workflows/make_release_zk_pok.yml](https://github.com/zama-ai/tfhe-rs/blob/215ded90/.github/workflows/make_release_zk_pok.yml)

This document describes the automated release and distribution system for the tfhe-rs project, which handles publishing multiple packages to various registries including crates.io and npm. The system ensures secure, verifiable releases through SLSA provenance generation and comprehensive integrity checks.

For information about the CI/CD infrastructure that supports these releases, see [GitHub Actions Infrastructure](/zama-ai/tfhe-rs/7.1-github-actions-infrastructure).

## Release Architecture Overview

The tfhe-rs project maintains a multi-package release system that publishes to different distribution channels based on package type and target environment.

### Package Release Overview

```mermaid
flowchart TD

subgraph Distribution_Targets ["Distribution Targets"]
end

subgraph Supporting_Packages ["Supporting Packages"]
end

subgraph Core_Packages ["Core Packages"]
end

subgraph Release_Triggers ["Release Triggers"]
end

MANUAL["Manual Dispatchworkflow_dispatch"]
TAG_VERIFY["verify_tagged_commit.yml"]
TFHE["tfheMain Library"]
CUDA["tfhe-cuda-backendGPU Acceleration"]
ZK["tfhe-zk-pokZero Knowledge Proofs"]
VERSION["tfhe-versionabletfhe-versionable-derive"]
CSPRNG["tfhe-csprngCryptographic RNG"]
FFT["tfhe-fftFFT Implementation"]
NTT["tfhe-nttNTT Implementation"]
CRATES["crates.ioRust Registry"]
NPM_WEB["npmWeb Package"]
NPM_NODE["npmNode Package"]

    TFHE --> CRATES
    CUDA --> CRATES
    ZK --> CRATES
    VERSION --> CRATES
    CSPRNG --> CRATES
    FFT --> CRATES
    NTT --> CRATES
```

Sources: [.github/workflows/make_release.yml

1-170](https://github.com/zama-ai/tfhe-rs/blob/215ded90/.github/workflows/make_release.yml#L1-L170)

 [.github/workflows/make_release_cuda.yml

1-219](https://github.com/zama-ai/tfhe-rs/blob/215ded90/.github/workflows/make_release_cuda.yml#L1-L219)

 [.github/workflows/make_release_zk_pok.yml

1-105](https://github.com/zama-ai/tfhe-rs/blob/215ded90/.github/workflows/make_release_zk_pok.yml#L1-L105)

 [.github/workflows/make_release_tfhe_versionable.yml

1-174](https://github.com/zama-ai/tfhe-rs/blob/215ded90/.github/workflows/make_release_tfhe_versionable.yml#L1-L174)

 [.github/workflows/make_release_tfhe_csprng.yml

1-108](https://github.com/zama-ai/tfhe-rs/blob/215ded90/.github/workflows/make_release_tfhe_csprng.yml#L1-L108)

 [.github/workflows/make_release_tfhe_fft.yml

1-107](https://github.com/zama-ai/tfhe-rs/blob/215ded90/.github/workflows/make_release_tfhe_fft.yml#L1-L107)

 [.github/workflows/make_release_tfhe_ntt.yml

1-107](https://github.com/zama-ai/tfhe-rs/blob/215ded90/.github/workflows/make_release_tfhe_ntt.yml#L1-L107)

### Release Workflow Components

```mermaid
flowchart TD

subgraph Build_Targets ["Build Targets"]
end

subgraph Publication ["Publication"]
end

subgraph Build__Package ["Build & Package"]
end

subgraph Security__Verification ["Security & Verification"]
end

VERIFY["verify_tag"]
PROVENANCE["SLSA Provenanceslsa-framework/slsa-github-generator"]
HASH_CHECK["Hash ComparisonIntegrity Verification"]
PACKAGE["cargo package"]
HASH_GEN["SHA-256 Hash Generation"]
ARTIFACT["Upload Artifact"]
CRATES_PUB["cargo publishCRATES_TOKEN"]
NPM_WEB_PUB["npm publishWeb Package"]
NPM_NODE_PUB["npm publishNode Package"]
WEB_BUILD["make build_web_js_api_parallel"]
NODE_BUILD["make build_node_js_api"]

    VERIFY --> PACKAGE
    ARTIFACT --> PROVENANCE
```

Sources: [.github/workflows/make_release.yml

38-170](https://github.com/zama-ai/tfhe-rs/blob/215ded90/.github/workflows/make_release.yml#L38-L170)

 [.github/workflows/make_release_cuda.yml

45-194](https://github.com/zama-ai/tfhe-rs/blob/215ded90/.github/workflows/make_release_cuda.yml#L45-L194)

## Package Distribution Targets

### Crates.io Distribution

All Rust packages in the tfhe-rs ecosystem are published to crates.io using the `cargo publish` command with authentication via `CRATES_TOKEN`.

| Package | Description | Workflow File |
| --- | --- | --- |
| `tfhe` | Main homomorphic encryption library | `make_release.yml` |
| `tfhe-cuda-backend` | GPU acceleration backend | `make_release_cuda.yml` |
| `tfhe-zk-pok` | Zero-knowledge proof system | `make_release_zk_pok.yml` |
| `tfhe-versionable` | Serialization framework | `make_release_tfhe_versionable.yml` |
| `tfhe-versionable-derive` | Derive macros for versionable | `make_release_tfhe_versionable.yml` |
| `tfhe-csprng` | Cryptographic random number generator | `make_release_tfhe_csprng.yml` |
| `tfhe-fft` | Fast Fourier Transform implementation | `make_release_tfhe_fft.yml` |
| `tfhe-ntt` | Number Theoretic Transform implementation | `make_release_tfhe_ntt.yml` |

Sources: [.github/workflows/make_release.yml

107-116](https://github.com/zama-ai/tfhe-rs/blob/215ded90/.github/workflows/make_release.yml#L107-L116)

 [.github/workflows/make_release_cuda.yml

166-174](https://github.com/zama-ai/tfhe-rs/blob/215ded90/.github/workflows/make_release_cuda.yml#L166-L174)

 [.github/workflows/make_release_zk_pok.yml

79-87](https://github.com/zama-ai/tfhe-rs/blob/215ded90/.github/workflows/make_release_zk_pok.yml#L79-L87)

### NPM Distribution

The main `tfhe` package is also distributed as JavaScript packages for web and Node.js environments:

#### Web Package

* Built using `make build_web_js_api_parallel`
* Published as `tfhe` on npm
* Targets browser environments via WebAssembly
* Package configuration: `tfhe/pkg/package.json`

#### Node.js Package

* Built using `make build_node_js_api`
* Published as `node-tfhe` on npm
* Targets Node.js runtime environments
* Package name modified: `sed -i 's/"tfhe"/"node-tfhe"/g' tfhe/pkg/package.json`

Sources: [.github/workflows/make_release.yml

130-161](https://github.com/zama-ai/tfhe-rs/blob/215ded90/.github/workflows/make_release.yml#L130-L161)

## SLSA Provenance and Security

### Supply Chain Security

The release system implements SLSA (Supply-chain Levels for Software Artifacts) Level 3 provenance generation to ensure supply chain integrity.

```mermaid
flowchart TD

subgraph Required_Permissions ["Required Permissions"]
end

subgraph SLSA_Provenance_Generation ["SLSA Provenance Generation"]
end

subgraph Integrity_Verification ["Integrity Verification"]
end

PRE_HASH["Pre-publish Hash"]
HASH_COMPARE["Hash ComparisonSlack Alert on Mismatch"]
POST_HASH["Post-publish Hash"]
PACKAGE_HASH["Package HashSHA-256 base64"]
SLSA_GEN["slsa-framework/slsa-github-generator@v2.1.0"]
PROVENANCE_FILE["Provenance AttestationGitHub OIDC"]
ACTIONS_READ["actions: readGitHub Actions detection"]
ID_TOKEN["id-token: writeOIDC provenance"]
CONTENTS_WRITE["contents: writeAsset upload"]
```

Sources: [.github/workflows/make_release.yml

68-82](https://github.com/zama-ai/tfhe-rs/blob/215ded90/.github/workflows/make_release.yml#L68-L82)

 [.github/workflows/make_release_cuda.yml

106-119](https://github.com/zama-ai/tfhe-rs/blob/215ded90/.github/workflows/make_release_cuda.yml#L106-L119)

### Hash Verification Process

Each release workflow implements hash verification to ensure package integrity:

1. **Pre-publish Hash Generation**: `sha256sum ./*.crate | base64 -w0`
2. **Post-publish Hash Generation**: Same calculation after publication
3. **Comparison**: Automated comparison with Slack notification on mismatch
4. **Failure Handling**: `SLACK_COLOR: failure` alert if hashes don't match

Sources: [.github/workflows/make_release.yml

118-128](https://github.com/zama-ai/tfhe-rs/blob/215ded90/.github/workflows/make_release.yml#L118-L128)

 [.github/workflows/make_release_cuda.yml

176-186](https://github.com/zama-ai/tfhe-rs/blob/215ded90/.github/workflows/make_release_cuda.yml#L176-L186)

## Infrastructure Requirements

### Standard Releases

Most packages use standard Ubuntu runners for their release process, requiring minimal infrastructure:

* **Runner**: `ubuntu-latest`
* **Authentication**: `CRATES_TOKEN`, `NPM_TOKEN`
* **Repository Access**: `REPO_CHECKOUT_TOKEN`

### CUDA Backend Releases

The `tfhe-cuda-backend` package requires specialized GPU infrastructure:

```mermaid
flowchart TD

subgraph Build_Process ["Build Process"]
end

subgraph CUDA_Environment ["CUDA Environment"]
end

subgraph Cloud_Infrastructure_Setup ["Cloud Infrastructure Setup"]
end

SLAB["zama-ai/slab-github-runner"]
AWS_SETUP["AWS BackendProfile: gpu-build"]
INSTANCE["GPU InstanceUbuntu 22.04"]
CUDA_PATH["/usr/local/cuda-12.2"]
NVCC["CUDACXX=/usr/local/cuda-12.2/bin/nvcc"]
GCC["CC=/usr/bin/gcc-9CXX=/usr/bin/g++-9"]
CUDAHOSTCXX["CUDAHOSTCXX=/usr/bin/g++-9"]
RUST_TOOLCHAIN["Rust Stable Toolchain"]
CARGO_PACKAGE["cargo package -p tfhe-cuda-backend"]
CARGO_PUBLISH["cargo publish -p tfhe-cuda-backend"]
```

Sources: [.github/workflows/make_release_cuda.yml

27-44](https://github.com/zama-ai/tfhe-rs/blob/215ded90/.github/workflows/make_release_cuda.yml#L27-L44)

 [.github/workflows/make_release_cuda.yml

74-97](https://github.com/zama-ai/tfhe-rs/blob/215ded90/.github/workflows/make_release_cuda.yml#L74-L97)

 [.github/workflows/make_release_cuda.yml

196-211](https://github.com/zama-ai/tfhe-rs/blob/215ded90/.github/workflows/make_release_cuda.yml#L196-L211)

## Release Configuration Options

### Dry-Run Capability

All release workflows support dry-run mode for testing:

* **Input Parameter**: `dry_run: boolean (default: true)`
* **Cargo Flag**: `DRY_RUN: ${{ inputs.dry_run && '--dry-run' || '' }}`
* **NPM Dry-Run**: `dry-run: ${{ inputs.dry_run }}`
* **Provenance Skip**: `if: ${{ !inputs.dry_run }}`

### NPM Tagging

The main release workflow supports NPM tag configuration:

* **Latest Tag**: `npm_latest_tag: boolean (default: false)`
* **Tag Setting**: `NPM_TAG=latest` when enabled
* **Default Behavior**: No tag (pre-release) when disabled

Sources: [.github/workflows/make_release.yml

6-26](https://github.com/zama-ai/tfhe-rs/blob/215ded90/.github/workflows/make_release.yml#L6-L26)

 [.github/workflows/make_release.yml

98-101](https://github.com/zama-ai/tfhe-rs/blob/215ded90/.github/workflows/make_release.yml#L98-L101)

## Notification and Monitoring

### Slack Integration

All release workflows include Slack notifications for monitoring:

* **Success**: Silent (no notification)
* **Failure**: Automatic Slack alert with workflow URL
* **Hash Mismatch**: Specific alert for integrity issues
* **Infrastructure**: Teardown failure notifications

**Environment Variables**:

* `SLACK_WEBHOOK`: Webhook URL for notifications
* `SLACK_CHANNEL`: Target channel
* `SLACK_USERNAME`: Bot username
* `SLACK_ICON`: Bot icon URL

Sources: [.github/workflows/make_release.yml

31-34](https://github.com/zama-ai/tfhe-rs/blob/215ded90/.github/workflows/make_release.yml#L31-L34)

 [.github/workflows/make_release.yml

163-169](https://github.com/zama-ai/tfhe-rs/blob/215ded90/.github/workflows/make_release.yml#L163-L169)

 [.github/workflows/make_release_cuda.yml

188-194](https://github.com/zama-ai/tfhe-rs/blob/215ded90/.github/workflows/make_release_cuda.yml#L188-L194)