# Core Primitives and FFT

> **Relevant source files**
> * [tfhe/src/core_crypto/commons/ciphertext_modulus.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/core_crypto/commons/ciphertext_modulus.rs)
> * [tfhe/src/core_crypto/commons/math/decomposition/decomposer.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/core_crypto/commons/math/decomposition/decomposer.rs)
> * [tfhe/src/core_crypto/commons/math/decomposition/iter.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/core_crypto/commons/math/decomposition/iter.rs)
> * [tfhe/src/core_crypto/commons/math/decomposition/mod.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/core_crypto/commons/math/decomposition/mod.rs)
> * [tfhe/src/core_crypto/commons/math/decomposition/term.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/core_crypto/commons/math/decomposition/term.rs)
> * [tfhe/src/core_crypto/commons/math/decomposition/tests.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/core_crypto/commons/math/decomposition/tests.rs)
> * [tfhe/src/core_crypto/experimental/algorithms/glwe_fast_keyswitch.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/core_crypto/experimental/algorithms/glwe_fast_keyswitch.rs)
> * [tfhe/src/core_crypto/fft_impl/fft128/crypto/ggsw.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/core_crypto/fft_impl/fft128/crypto/ggsw.rs)
> * [tfhe/src/core_crypto/fft_impl/fft128_u128/crypto/ggsw.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/core_crypto/fft_impl/fft128_u128/crypto/ggsw.rs)
> * [tfhe/src/core_crypto/fft_impl/fft64/crypto/ggsw.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/core_crypto/fft_impl/fft64/crypto/ggsw.rs)
> * [tfhe/src/core_crypto/fft_impl/fft64/crypto/wop_pbs/mod.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/core_crypto/fft_impl/fft64/crypto/wop_pbs/mod.rs)
> * [tfhe/src/core_crypto/fft_impl/fft64/crypto/wop_pbs/tests.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/core_crypto/fft_impl/fft64/crypto/wop_pbs/tests.rs)
> * [tfhe/src/core_crypto/fft_impl/fft64/math/decomposition.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/core_crypto/fft_impl/fft64/math/decomposition.rs)
> * [tfhe/src/core_crypto/fft_impl/fft64/math/fft/mod.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/core_crypto/fft_impl/fft64/math/fft/mod.rs)
> * [tfhe/src/core_crypto/fft_impl/fft64/math/fft/x86.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/core_crypto/fft_impl/fft64/math/fft/x86.rs)
> * [tfhe/src/lib.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/lib.rs)

This document covers the fundamental cryptographic primitives and Fast Fourier Transform (FFT) infrastructure that underlies TFHE-rs operations. These core components provide the mathematical foundation for polynomial operations in the Fourier domain, gadget decomposition, and GGSW ciphertext manipulations.

For information about higher-level parameter management and key structures, see [Parameters and Key Management](/zama-ai/tfhe-rs/3.1-parameters-and-key-management). For programmable bootstrapping algorithms that build on these primitives, see [Programmable Bootstrapping](/zama-ai/tfhe-rs/3.4-programmable-bootstrapping).

## FFT Infrastructure

The FFT system provides negacyclic Fast Fourier Transform operations optimized for cryptographic polynomial arithmetic. The implementation supports both 64-bit and 128-bit precision variants with hardware-specific optimizations.

### Core FFT Components

```mermaid
flowchart TD

subgraph Polynomial_Containers ["Polynomial Containers"]
end

subgraph Transform_Operations ["Transform Operations"]
end

subgraph FFT_Creation ["FFT Creation"]
end

Fft["Fft::new(polynomial_size)"]
FftView["FftView (borrowed)"]
Twisties["Twisties (2N-th roots of unity)"]
ForwardTorus["forward_as_torus()"]
ForwardInteger["forward_as_integer()"]
BackwardTorus["backward_as_torus()"]
AddBackward["add_backward_as_torus()"]
FourierPoly["FourierPolynomialMutView"]
FourierList["FourierPolynomialList"]
StandardPoly["PolynomialView"]

    Fft --> FftView
    FftView --> ForwardTorus
    FftView --> ForwardInteger
    FftView --> BackwardTorus
    FftView --> AddBackward
    StandardPoly --> ForwardTorus
    StandardPoly --> ForwardInteger
    ForwardTorus --> FourierPoly
    ForwardInteger --> FourierPoly
    FourierPoly --> BackwardTorus
    FourierList --> FourierPoly
```

The `Fft` struct manages polynomial size-specific FFT plans and twisting factors. Each polynomial size gets a cached plan stored in a global map for reuse across operations.

**Sources:** [tfhe/src/core_crypto/fft_impl/fft64/math/fft/mod.rs L76-L106](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/core_crypto/fft_impl/fft64/math/fft/mod.rs#L76-L106)

 [tfhe/src/core_crypto/fft_impl/fft64/math/fft/mod.rs L148-L198](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/core_crypto/fft_impl/fft64/math/fft/mod.rs#L148-L198)

### Transform Pipeline

```mermaid
flowchart TD

subgraph Fourier_Domain ["Fourier Domain"]
end

subgraph Conversion_Layer ["Conversion Layer"]
end

subgraph Standard_Domain ["Standard Domain"]
end

StdPoly["PolynomialView<Scalar>"]
StdReal["Real coefficients"]
StdImag["Imaginary coefficients"]
ConvertTorus["convert_forward_torus()"]
ConvertInt["convert_forward_integer()"]
ConvertBack["convert_backward_torus()"]
FourierBuf["c64 buffer"]
FftPlan["FFT Plan execution"]
FourierPoly["FourierPolynomialMutView"]

    StdPoly --> StdReal
    StdPoly --> StdImag
    StdReal --> ConvertTorus
    StdImag --> ConvertTorus
    StdReal --> ConvertInt
    StdImag --> ConvertInt
    ConvertTorus --> FourierBuf
    ConvertInt --> FourierBuf
    FourierBuf --> FftPlan
    FftPlan --> FourierPoly
    FourierPoly --> ConvertBack
    ConvertBack --> StdPoly
```

Forward transforms convert standard domain polynomials to Fourier domain with torus or integer scaling. The conversion applies twisting factors for negacyclic convolution and manages precision scaling between domains.

**Sources:** [tfhe/src/core_crypto/fft_impl/fft64/math/fft/mod.rs L201-L265](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/core_crypto/fft_impl/fft64/math/fft/mod.rs#L201-L265)

 [tfhe/src/core_crypto/fft_impl/fft64/math/fft/mod.rs L382-L409](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/core_crypto/fft_impl/fft64/math/fft/mod.rs#L382-L409)

 [tfhe/src/core_crypto/fft_impl/fft64/math/fft/mod.rs L500-L562](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/core_crypto/fft_impl/fft64/math/fft/mod.rs#L500-L562)

## GGSW Ciphertext Operations

GGSW (Gentry-Sahai-Waters) ciphertexts enable homomorphic operations through external products with GLWE ciphertexts. The Fourier domain representation optimizes these operations using FFT-based polynomial multiplication.

### GGSW Structure Hierarchy

```mermaid
flowchart TD

subgraph Parameters ["Parameters"]
end

subgraph Container_Types ["Container Types"]
end

subgraph GGSW_Hierarchy ["GGSW Hierarchy"]
end

GGSW["FourierGgswCiphertext<C>"]
LevelMatrix["FourierGgswLevelMatrix<C>"]
LevelRow["FourierGgswLevelRow<C>"]
Owned["ABox<[c64]> (owned)"]
BorrowedMut["&mut [c64] (borrowed)"]
Borrowed["&[c64] (borrowed)"]
GlweSize["glwe_size: GlweSize"]
PolySize["polynomial_size: PolynomialSize"]
BaseLog["decomposition_base_log: DecompositionBaseLog"]
LevelCount["decomposition_level_count: DecompositionLevelCount"]

    GGSW --> LevelMatrix
    LevelMatrix --> LevelRow
    GGSW --> Owned
    GGSW --> BorrowedMut
    GGSW --> Borrowed
    GGSW --> GlweSize
    GGSW --> PolySize
    GGSW --> BaseLog
    GGSW --> LevelCount
```

Each GGSW ciphertext contains multiple decomposition levels, with each level containing a matrix of GLWE ciphertexts in Fourier form. The structure supports both owned and borrowed containers for flexible memory management.

**Sources:** [tfhe/src/core_crypto/fft_impl/fft64/crypto/ggsw.rs L23-L84](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/core_crypto/fft_impl/fft64/crypto/ggsw.rs#L23-L84)

 [tfhe/src/core_crypto/fft_impl/fft64/crypto/ggsw.rs L137-L154](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/core_crypto/fft_impl/fft64/crypto/ggsw.rs#L137-L154)

### External Product Operation

The external product computes `out = out + ggsw ⊗ glwe` where ⊗ represents the GGSW-GLWE external product. This operation is fundamental to homomorphic evaluation.

```mermaid
flowchart TD

subgraph Output_Generation ["Output Generation"]
end

subgraph Fourier_Operations ["Fourier Operations"]
end

subgraph Level_Processing ["Level Processing"]
end

subgraph Input_Processing ["Input Processing"]
end

GLWE["GlweCiphertextView<Scalar>"]
Decomposer["SignedDecomposer<Scalar>"]
DecompState["Decomposition states"]
GgswLevel["GGSW decomposition level"]
GlweDecomp["GLWE decomposed terms"]
RowProcessing["Process each GGSW row"]
ForwardFFT["Forward FFT on GLWE terms"]
ComplexMul["Complex multiplication"]
Accumulate["Accumulate in output buffer"]
BackwardFFT["Backward FFT"]
AddToOutput["Add to output GLWE"]
OutputGLWE["GlweCiphertextMutView<Scalar>"]

    GLWE --> Decomposer
    Decomposer --> DecompState
    DecompState --> GgswLevel
    GgswLevel --> GlweDecomp
    GlweDecomp --> RowProcessing
    RowProcessing --> ForwardFFT
    ForwardFFT --> ComplexMul
    ComplexMul --> Accumulate
    Accumulate --> BackwardFFT
    BackwardFFT --> AddToOutput
    AddToOutput --> OutputGLWE
```

The external product processes each decomposition level by taking the signed decomposition of the input GLWE, performing forward FFTs, multiplying with the corresponding GGSW level in Fourier domain, and accumulating results.

**Sources:** [tfhe/src/core_crypto/fft_impl/fft64/crypto/ggsw.rs L481-L601](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/core_crypto/fft_impl/fft64/crypto/ggsw.rs#L481-L601)

 [tfhe/src/core_crypto/fft_impl/fft64/crypto/ggsw.rs L614-L696](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/core_crypto/fft_impl/fft64/crypto/ggsw.rs#L614-L696)

## Decomposition System

The signed decomposition system breaks down large integers into smaller terms with specific bit patterns, enabling efficient gadget matrix operations in TFHE.

### Decomposer Architecture

```mermaid
flowchart TD

subgraph Term_Properties ["Term Properties"]
end

subgraph Decomposition_Process ["Decomposition Process"]
end

subgraph Core_Parameters ["Core Parameters"]
end

subgraph Decomposer_Types ["Decomposer Types"]
end

Native["SignedDecomposer<Scalar>"]
NonNative["SignedDecomposerNonNative<Scalar>"]
BaseLog["base_log: usize (B = 2^base_log)"]
LevelCount["level_count: usize"]
ModMask["mod_b_mask: Scalar"]
Input["input: Scalar"]
InitState["init_decomposer_state()"]
DecompIter["SignedDecompositionIter"]
Terms["DecompositionTerm<Scalar>"]
Level["level: DecompositionLevel"]
Value["value: Scalar ∈ [-B/2, B/2]"]
Summand["to_recomposition_summand()"]

    Native --> BaseLog
    Native --> LevelCount
    Native --> ModMask
    NonNative --> BaseLog
    NonNative --> LevelCount
    Input --> InitState
    InitState --> DecompIter
    DecompIter --> Terms
    Terms --> Level
    Terms --> Value
    Terms --> Summand
```

The decomposer transforms input values into a sequence of signed terms θ̃ᵢ where each term satisfies |θ̃ᵢ| ≤ B/2, enabling the representation θ ≈ Σᵢ θ̃ᵢ(q/Bᵢ).

**Sources:** [tfhe/src/core_crypto/commons/math/decomposition/decomposer.rs L70-L96](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/core_crypto/commons/math/decomposition/decomposer.rs#L70-L96)

 [tfhe/src/core_crypto/commons/math/decomposition/decomposer.rs L155-L183](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/core_crypto/commons/math/decomposition/decomposer.rs#L155-L183)

### Decomposition Process Flow

```mermaid
flowchart TD

subgraph Term_Generation ["Term Generation"]
end

subgraph BitLevel_Operations ["Bit-Level Operations"]
end

subgraph Input_Processing ["Input Processing"]
end

RawInput["Raw integer input"]
ClosestRep["closest_representable()"]
RoundedInput["Rounded input"]
BitShift["Right shift by base_log"]
ModOp["Apply mod_b_mask"]
CarryCalc["Balanced rounding carry"]
Balance["Apply carry correction"]
TermValue["Term value ∈ [-B/2, B/2]"]
TermLevel["Decomposition level"]
NextState["Updated decomposer state"]

    RawInput --> ClosestRep
    ClosestRep --> RoundedInput
    RoundedInput --> BitShift
    RoundedInput --> ModOp
    ModOp --> TermValue
    BitShift --> CarryCalc
    CarryCalc --> Balance
    Balance --> NextState
    TermValue --> TermLevel
    NextState --> BitShift
```

Each decomposition step extracts base_log bits, applies balanced rounding to keep terms within [-B/2, B/2], and updates the state for the next level.

**Sources:** [tfhe/src/core_crypto/commons/math/decomposition/iter.rs L139-L150](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/core_crypto/commons/math/decomposition/iter.rs#L139-L150)

 [tfhe/src/core_crypto/commons/math/decomposition/decomposer.rs L130-L137](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/core_crypto/commons/math/decomposition/decomposer.rs#L130-L137)

## Ciphertext Modulus Management

The ciphertext modulus system handles both native power-of-2 moduli and custom non-power-of-2 moduli, providing unified operations across different modular arithmetic contexts.

### Modulus Type System

| Modulus Type | Representation | Use Case |
| --- | --- | --- |
| `Native` | Uses integer overflow for 2^n modulus | Standard TFHE operations |
| `Custom(NonZeroU128)` | Explicit modulus value | Non-power-of-2 schemes |
| `NonNativePowerOfTwo` | Power-of-2 but not native | Cross-bit-width operations |

```mermaid
flowchart TD

subgraph Creation_Methods ["Creation Methods"]
end

subgraph Operations ["Operations"]
end

subgraph CiphertextModulusScalar ["CiphertextModulus<Scalar>"]
end

Inner["CiphertextModulusInner"]
Native["Native (uses overflow)"]
Custom["Custom(NonZeroU128)"]
IsNative["is_native_modulus()"]
IsPowerOf2["is_power_of_two()"]
GetCustom["get_custom_modulus()"]
TryTo["try_to<ScalarTo>()"]
NewNative["new_native()"]
TryNew["try_new(modulus)"]
TryNewPow2["try_new_power_of_2(exp)"]

    Inner --> Native
    Inner --> Custom
    Native --> IsNative
    Custom --> IsPowerOf2
    Custom --> GetCustom
    NewNative --> Native
    TryNew --> Custom
    TryNewPow2 --> Custom
```

The modulus system automatically canonicalizes values, converting custom moduli to native when they equal 2^BITS for the scalar type.

**Sources:** [tfhe/src/core_crypto/commons/ciphertext_modulus.rs L156-L228](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/core_crypto/commons/ciphertext_modulus.rs#L156-L228)

 [tfhe/src/core_crypto/commons/ciphertext_modulus.rs L264-L311](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/core_crypto/commons/ciphertext_modulus.rs#L264-L311)

## Fourier Domain Processing

The Fourier domain operations enable efficient polynomial multiplication through pointwise complex arithmetic, with specialized optimizations for x86 SIMD instructions.

### Polynomial Conversion Pipeline

```mermaid
flowchart TD

subgraph SIMD_Optimizations ["SIMD Optimizations"]
end

subgraph FFT_Layer ["FFT Layer"]
end

subgraph Twisting_Layer ["Twisting Layer"]
end

subgraph Standard_Domain ["Standard Domain"]
end

StdPoly["Polynomial<Scalar>"]
RealPart["Real coefficients [0..N/2]"]
ImagPart["Imaginary coefficients [N/2..N]"]
Twisties["2N-th roots of unity"]
TwistReal["Twist real part"]
TwistImag["Twist imaginary part"]
FftPlan["Cached FFT plan"]
ComplexBuffer["c64 buffer [N/2]"]
FourierResult["Fourier coefficients"]
X86Conv["x86 SIMD conversion"]
AVX512["AVX-512 optimized paths"]
FallbackScalar["Scalar fallback"]

    StdPoly --> RealPart
    StdPoly --> ImagPart
    RealPart --> TwistReal
    ImagPart --> TwistImag
    Twisties --> TwistReal
    Twisties --> TwistImag
    TwistReal --> ComplexBuffer
    TwistImag --> ComplexBuffer
    ComplexBuffer --> FftPlan
    FftPlan --> FourierResult
    TwistReal --> X86Conv
    X86Conv --> AVX512
    X86Conv --> FallbackScalar
```

The conversion process applies negacyclic twisting factors before FFT computation, with platform-specific SIMD optimizations for integer-to-float conversions.

**Sources:** [tfhe/src/core_crypto/fft_impl/fft64/math/fft/mod.rs L200-L243](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/core_crypto/fft_impl/fft64/math/fft/mod.rs#L200-L243)

 [tfhe/src/core_crypto/fft_impl/fft64/math/fft/x86.rs L136-L227](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/core_crypto/fft_impl/fft64/math/fft/x86.rs#L136-L227)

 [tfhe/src/core_crypto/fft_impl/fft64/math/fft/mod.rs L500-L561](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/core_crypto/fft_impl/fft64/math/fft/mod.rs#L500-L561)

### Memory Management and Scratch Space

FFT operations require scratch memory for intermediate computations. The system provides memory requirement calculation and stack-based allocation:

```mermaid
flowchart TD

subgraph Operation_Execution ["Operation Execution"]
end

subgraph Stack_Allocation ["Stack Allocation"]
end

subgraph Memory_Requirements ["Memory Requirements"]
end

ForwardReq["forward_scratch()"]
BackwardReq["backward_scratch()"]
ExternalProdReq["add_external_product_assign_scratch()"]
PodStack["PodStack memory"]
AlignedAlloc["Aligned allocation"]
ScratchSpace["Scratch buffers"]
FFTOp["FFT operation"]
TempBuffers["Temporary buffers"]
Result["Operation result"]

    ForwardReq --> PodStack
    BackwardReq --> PodStack
    ExternalProdReq --> PodStack
    PodStack --> AlignedAlloc
    AlignedAlloc --> ScratchSpace
    ScratchSpace --> TempBuffers
    TempBuffers --> FFTOp
    FFTOp --> Result
```

The scratch space system ensures cache-aligned allocations and proper memory management for high-performance cryptographic operations.

**Sources:** [tfhe/src/core_crypto/fft_impl/fft64/math/fft/mod.rs L357-L369](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/core_crypto/fft_impl/fft64/math/fft/mod.rs#L357-L369)

 [tfhe/src/core_crypto/fft_impl/fft64/crypto/ggsw.rs L455-L477](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/core_crypto/fft_impl/fft64/crypto/ggsw.rs#L455-L477)