# On Ideal Lattices and Learning with Errors over Rings 

Vadim Lyubashevsky 1, , Chris Peikert 2, , and Oded Regev 1,  

> 1

Blavatnik School of Computer Science, Tel Aviv University, Tel Aviv 69978, Israel  

> 2

School of Computer Science, College of Computing, Georgia Institute of Technology 

cpeikert@cc.gatech.edu 

Abstract. The “learning with errors” (LWE) problem is to distinguish random linear equations, which have been perturbed by a small amount of noise, from truly uniform ones. The problem has been shown to be as hard as worst-case lattice problems, and in recent years it has served as the foundation for a plethora of cryptographic applications. Unfor-tunately, these applications are rather inefficient due to an inherent quadratic overhead in the use of LWE. A main open question was whether LWE and its applications could be made truly efficient by exploiting ex-tra algebraic structure, as was done for lattice-based hash functions (and related primitives). We resolve this question in the affirmative by introducing an algebraic variant of LWE called ring-LWE , and proving that it too enjoys very strong hardness guarantees. Specifically, we show that the ring-LWE distribution is pseudorandom, assuming that worst-case problems on ideal lattices are hard for polynomial-time quantum algorithms. Applications include the first truly practical lattice-based public-key cryptosystem with an efficient security reduction; moreover, many of the other applications of LWE can be made much more efficient through the use of ring-LWE. Finally, the algebraic structure of ring-LWE might lead to new cryptographic applica-tions previously not known to be based on LWE. 

# 1 Introduction 

Over the last decade, lattices have emerged as a very attractive foundation for cryptography. The appeal of lattice-based primitives stems from the fact that  

> 

Supported by a European Research Council (ERC) Starting Grant. Part of this work was performed while visiting Georgia Tech.  

> 

This material is based upon work supported by the National Science Foundation under Grant CNS-0716786. Any opinions, findings, and conclusions or recommen-dations expressed in this material are those of the author(s) and do not necessarily reflect the views of the National Science Foundation.  

> 

Supported by the Binational Science Foundation, by the Israel Science Foundation, by the European Commission under the Integrated Project QAP funded by the IST directorate as Contract Number 015848, by the Wolfson Family Charitable Trust, and by a European Research Council (ERC) Starting Grant.   

> H. Gilbert (Ed.): EUROCRYPT 2010, LNCS 6110, pp. 1–23, 2010. c©International Association for Cryptologic Research 2010 2V. Lyubashevsky, C. Peikert, and O. Regev

their security can often be based on worst-case hardness assumptions, and that they appear to remain secure even against quantum computers. Many lattice-based cryptographic schemes are based directly upon two nat-ural average-case problems that have been shown to enjoy worst-case hardness guarantees. The short integer solution (SIS ) problem was first shown in Ajtai’s groundbreaking work [2] to be at least as hard as approximating several lattice problems, such as the (gap) shortest vector problem, to within a polynomial factor in the lattice dimension. More recently, Regev [31] defined the learning with errors (LWE ) problem and proved that it enjoys similar worst-case hard-ness properties, under a quantum reduction. (That is, an efficient algorithm for 

LWE would imply an efficient quantum algorithm for approximate lattice prob-lems.) Peikert [26] subsequently proved the hardness of LWE under certain lattice assumptions, via a classical reduction. The SIS problem may be seen as a variant of subset-sum over a particular additive group. In more detail, let n ≥ 1 be an integer dimension and q ≥ 2be an integer modulus; the problem is, given polynomially many random and independent ai ∈ Znq , to find a ‘small’ integer combination of them that sums to 

0 ∈ Znq . The LWE problem is closely related to SIS , and can be stated succinctly as the task of distinguishing ‘noisy linear equations’ from truly random ones. More specifically, the goal is to distinguish polynomially many pairs of the form (ai, b i ≈ 〈 ai, s〉) ∈ Znq × Zq from uniformly random and independent ones, where 

s ∈ Znq is a uniformly random secret (which is kept the same for all pairs), each 

ai ∈ Znq is uniformly random and independent, and each inner product 〈ai, s〉 ∈ 

Zq is perturbed by a fresh random error term that is relatively concentrated around 0 (modulo q). In recent years, a multitude of cryptographic schemes have been proposed around the SIS and LWE problems. As a search problem (without unique solution), SIS 

has been the foundation for one-way [2] and collision-resistant hash functions [15], identification schemes [25, 18, 17], and digital signatures [13, 8]. The LWE prob-lem has proved to be amazingly versatile for encryption schemes, serving as the basis for secure public-key encryption under both chosen-plaintext [31, 29] and chosen-ciphertext [30, 26] attacks, oblivious transfer [29], identity-based encryp-tion [13, 8, 1], various forms of leakage-resilient encryption (e.g., [4, 6]), and more. One drawback of schemes based on the SIS and LWE problems, however, is that they tend not to be efficient enough for practical applications. Even the simplest primitives, such as one-way functions, have key sizes at least quadratic 

in the primary security parameter, which needs to be in the several hundreds for sufficient security against the best known attacks. A promising approach for avoiding this intrinsic inefficiency is to use lattices that possess extra algebraic structure. Influenced by the heuristic design of the NTRU cryptosystem [16], Micciancio [23] proposed a “compact,” efficient one-way function using a ring-based variant of SIS that he showed to be at least as hard as worst-case problems on cyclic lattices . Later, Peikert and Rosen [27] and Lyuba-shevsky and Micciancio [20] independently constructed collision-resistant hash functions based on ideal lattices (a generalization of cyclic lattices), and provided On Ideal Lattices and Learning with Errors over Rings 3

a fast and practical implementation [22]. These results paved the way for other ef-ficient cryptographic constructions, including identification schemes [19] and sig-natures [21, 19]. (The recent fully homomorphic cryptosystem of Gentry [12] is also based on ideal lattices, but it relies on new assumptions that are not related to SIS or LWE .) Despite its expected utility, a compact analogue of LWE with comparable security properties has not yet appeared in the literature (though see Section 1.5 for discussion of a recent related work). Indeed, the perspectives and techniques that have so far been employed for the ring-SIS problem appear insufficient for adapting the more involved hardness proofs for LWE to the ring setting. Our main contributions in this paper are to define an appropriate version of the learning with errors problem in a wide class of rings, and to prove its hardness under worst-case assumptions on ideal lattices in these rings. 

1.1 Informal Description of Results 

Here we give an informal overview of the ring-LWE problem and our hardness results for it. For concreteness, this summary deals with one particular ‘nice’ ring, and deliberately omits the exact error distribution for which we can prove hardness. Our results actually apply much more generally to rings of algebraic integers in number fields, and the error distribution is defined precisely using concepts from algebraic number theory. Let f (x) = xn + 1 ∈ Z[x], where the security parameter n is a power of 2, making f (x) irreducible over the rationals. (This particular f (x) comes from the family of cyclotomic polynomials, which play a special role in this work.) Let R = Z[x]/ 〈f (x)〉 be the ring of integer polynomials modulo f (x). Elements of R (i.e., residues mod f (x)) are typically represented by integer polynomials of degree less than n. Let q = 1 mod 2 n be a sufficiently large public prime modulus (bounded by a polynomial in n), and let Rq = R/ 〈q〉 = Zq [x]/ 〈f (x)〉

be the ring of integer polynomials modulo both f (x) and q. Elements of Rq may be represented by polynomials of degree less than n -whose coefficients are from 

{0, . . . , q − 1}.In the above-described ring, the R-LWE problem may be described as follows. Let s = s(x) ∈ Rq be a uniformly random ring element, which is kept secret. Analogously to standard LWE , the goal of the attacker is to distinguish arbitrar-ily many (independent) ‘random noisy ring equations’ from truly uniform ones. More specifically, the noisy equations are of the form ( a, b ≈ a · s) ∈ Rq × Rq,where a is uniformly random and the product a · s is perturbed by some ‘small’ random error term, chosen from a certain distribution over R.

Main Theorem 1 (Informal). Suppose that it is hard for polynomial-time quan-tum algorithms to approximate the shortest vector problem ( SVP ) in the worst case 

on ideal lattices 1 in R to within a fixed poly( n) factor. Then any poly( n) number of     

> 1Briefly, an ideal lattice in Ris just an ideal under some appropriate geometric embed-ding. See Section 1.3 for a precise definition and discussion. 4V. Lyubashevsky, C. Peikert, and O. Regev

samples drawn from the R-LWE distribution are pseudorandom to any polynomial-time (even quantum) attacker. 

Our main theorem follows from two component results, which are each of inde-pendent interest. 

Worst-case hardness of the search problem. We give a quantum reduction from approximate SVP (in the worst case) on ideal lattices in R to the search version of ring-LWE , where the goal is to recover the secret s ∈ Rq (with high probability, for any s) from arbitrarily many noisy products. This result follows the general outline of Regev’s iterative quantum reduction for general lattices [31], but ideal lattices introduce several new technical roadblocks in both the ‘algebraic’ and ‘geometric’ components of the reduction. We overcome these obstacles using perspectives and tools from algebraic number theory, in particular, the canonical embedding of a number field and the Chinese remainder theorem. Our result is stated formally as Theorem 1, and is proved throughout Section 3. We point out that in contrast with standard LWE , the precise error distribu-tion for which we can prove worst-case hardness is somewhat subtle: the distri-bution has up to n independent parameters (one for each direction in a certain orthogonal basis) which themselves are chosen at random and kept secret. Most cryptographic applications only require (for correctness) that the error distri-bution be relatively concentrated, so this form of noise generally presents no problem. (It is also possible show hardness for a fixed spherical distribution, but for a slightly super-polynomial approximation factor, modulus q, and reduc-tion runtime.) The non-spherical error distribution is an artifact of our proof technique, and can perhaps be avoided using additional ideas. 

Search / decision equivalence. We then show that the R-LWE distribution is in fact pseudorandom if the search problem is hard (given arbitrarily many sam-ples). This result is also inspired by analogous reductions for the standard LWE 

problem [7, 31], but again the ring context presents new obstacles, primarily re-lated to proving that the entire n-dimensional quantity b ≈ a·s is simultaneously pseudorandom. Here again, the solution seems to rely inherently on tools from algebraic number theory. The full result is stated as Theorem 2, and is proved throughout Section 4. We stress that our search/decision equivalence works for a wide class of natural noise distributions, and is entirely classical (no quantum). Therefore, it is of value even without our worst-case reduction, and can be understood independently of it. For example, if one makes the plausible conjecture that the search version of 

R-LWE is hard for a fixed spherical error distribution and small modulus q, then our proof demonstrates that the same R-LWE distribution is also pseudorandom. 

1.2 Discussion and Applications 

For cryptographic applications, the R-LWE problem has many attractive features. First note the cryptographic strength of R-LWE versus standard LWE (or, for that matter, any other common number-theoretic function): each noisy product 

b ≈ a · s is a pseudorandom n-dimensional vector over Zq , rather than just a On Ideal Lattices and Learning with Errors over Rings 5

scalar, and we can generate as many of these values as we like. Yet the cost of generating them is quite small: polynomial multiplication can be performed in 

O(n log n) scalar operations using the Fast Fourier Transform (FFT). Moreover, the specific choice of polynomial f (x) = xn + 1 and modulus q = 1 mod 2 n

(among others) admits an optimized implementation that works entirely over the field Zq , and is very fast on modern architectures (see [22]). Finally, in most applications each sample ( a, b ) ∈ Rq × Rq from the R-LWE distribution can replace n samples ( a, b ) ∈ Znq × Zq from the standard LWE distribution, thus reducing the size of the public key (and often the secret key as well) by a Θ(n)factor. This is especially beneficial because key size has probably been the main barrier to practical lattice-based cryptosystems with rigorous security analysis. 

Sample cryptosystem. As an example application, we exploit the pseudoran-domness of the R-LWE distribution (e.g., over the ring R = Z[x]/ 〈xn + 1 〉 de-scribed above) to construct a simple semantically secure public-key cryptosystem. This scheme and its security proof are a direct translation of the ‘dual’ scheme from [13] based on the standard LWE problem, and similarly direct adaptations are possible for most other LWE -based schemes, including Regev’s original ‘pri-mal’ cryptosystem [31], Peikert’s CCA-secure cryptosystem [26], and at least the identity-based encryption schemes of [13, 8]. 2

In our example cryptosystem, the key generation algorithm chooses m ≈

lg q = O(log n) uniformly random and independent elements ai ∈ Rq, along with m random ‘small’ ring elements ri ∈ R (e.g., having uniformly random and independent 0-1 coefficients when viewed as polynomials). The element am+1 ∈

Rq is computed as am+1 = ∑ 

> i∈[m]

ri ·ai. The public and secret keys, respectively, are the tuples (a1, . . . , a m+1 ) ∈ Rm+1  

> q

and (r1, . . . , r m, r m+1 = −1) ∈ Rm+1 .

This key generation procedure has two main properties: first, the public key is essentially uniform (statistically) over Rm+1  

> q

, which can be shown by a variant of the leftover hash lemma for the ring Rq [23]. Second, the public and secret keys satisfy ∑ 

> i

ri · ai = 0 ∈ Rq .To encrypt an n-bit message z ∈ { 0, 1}n, view it as an element of R by using its bits as the 0-1 coefficients of a polynomial. Choose a uniformly random 

s ∈ Rq, and for each i ∈ [m + 1] compute bi ≈ ai · s ∈ Rq , where each product is perturbed by an independent ‘small’ error term ei ∈ R from the prescribed 

LWE error distribution. Lastly, subtract (modulo q) from bm+1 the ring element 

z ·  q/ 2. The ciphertext is the tuple ( b1, . . . , b m+1 ) ∈ Rm+1  

> q

. Note that semantic security is straightforward to prove, because the adversary’s view, i.e., the public key and ciphertext, simply consists of m + 1 samples from the pseudorandom 

R-LWE distribution, which hide the message. To decrypt the ciphertext, simply compute 

∑ ri · bi ≈ z ·  q/ 2 + ( ∑ ri · ai

) · s = z ·  q/ 2 + 0 · s ∈ Rq ,  

> 2Some of these constructions also require an adaptation of the basis-generation pro-cedure of [5] to the ring setting, which was done in [32]. 6V. Lyubashevsky, C. Peikert, and O. Regev

where the ≈ symbol hides ∑ 

> i

ri · ei ∈ R, the error terms accumulated by the short elements from the secret key. For appropriate choices of parameters, the coefficients of this sum have magnitudes much smaller than q/ 2, so the bits of z

can be recovered by rounding each coefficient back to either 0 or q/ 2, whichever is closest (mod q). 

Security. Given the utility, flexibility, and efficiency of the ring-LWE problem, a natural question is: how plausible is the underlying assumption? All of the algebraic and algorithmic tools (including quantum computation) that we em-ploy in our hardness reductions can also be brought to bear against SVP and other problems on ideal lattices. Yet despite much effort in this vein, we have been unable to make any significant progress in attacking these problems. The best known algorithms for ideal lattices perform essentially no better than their generic counterparts, which require exponential time and space to achieve a poly( n) approximation factor [3]. We also gain some confidence in the inherent hardness of ideal lattices from the fact that they arise (under a suitable definition; see Section 1.3 below) from a deep and well-studied branch of mathematics, which has also been investigated reasonably thoroughly from a computational point of view (see, e.g., [9]). Due to their recent application in the design of cryptographic schemes, however, it is probably still too early to say anything about their security with great confidence. Further study is certainly a very important research direction. 

1.3 Ideal Lattices 

Here we give a brief description of ideal lattices , survey their use in previous work, and compare to our work. All of the definitions of ideal lattices from prior work are instances of the following general notion: let R be a ring whose additive group is isomorphic to Zn (i.e., it is a free Z-module of rank n), and let σ be an additive isomorphism mapping R to some lattice σ(R) in an n-dimensional real vector space (e.g., Rn). The family of ideal lattices for the ring R under the embedding σ is the set of all lattices σ(I), where I is an ideal in R.3 For instance, taking R = Z[x]/ 〈xn − 1〉 and the na¨ ıve “coefficient embedding” σ, i.e., the one that views the coefficients of a polynomial residue (modulo xn − 1) as an integer vector in Zn, leads exactly to the family of (integer) cyclic lattices. Note that under the coefficient embedding, addition of ring elements simply corresponds to (coordinate-wise) addition of their vectors in Zn, but multiplication does not have such a nice geometrical interpretation, due to the reduction modulo xn − 1. The main difference between this work and almost all previous work is in the choice of embedding σ. Prior works [23, 27, 20, 21, 12, 19, 32] used rings of the form Z[x]/ 〈f (x)〉 with the coefficient embedding described above. In this work, following Peikert and Rosen [28], we instead consider the so-called canonical embedding from algebraic number theory. Strictly speaking, the coefficient and canonical embeddings are equivalent up to a fixed linear transformation that          

> 3An ideal Iin a ring Ris an additive subgroup of Rthat is closed under multiplication by R.On Ideal Lattices and Learning with Errors over Rings 7

introduces some distortion. (In fact, this is true of any two fixed embeddings, under our definition above.) Moreover, in many cases the distortion is small; for example, in the ring Z[x]/ 〈xn + 1 〉 for n a power of 2, the transformation is even an isometry (i.e., a scaled rotation). In such cases, lattice problems are essentially equivalent under either embedding. Yet due to its central role in the study of number fields and useful geometric properties (explained below), we contend that the canonical embedding is the ‘right’ notion to use in the study of ideal lattices. First, unlike the coefficient embedding, under the canonical embedding both addition and multiplication of ring elements are simply coordinate-wise. As a result, both operations have simple geometric interpretations leading to tight bounds, and probability distributions such as Gaussians behave very nicely un-der multiplication by fixed elements. In contrast, understanding the behavior of multiplication under the coefficient embedding required previous work to intro-duce notions like the expansion factor , which implicitly measures the distortion involved in going between the coefficient and canonical embeddings, but is not of much help for analyzing probability distributions. Second, although for many rings the two embeddings are nearly isometric, in many other rings of interest the distortion can be quite large — even super-polynomial in the dimension for some cyclotomic polynomial rings [11]. This may explain why we can prove tight hardness results for all such cyclotomic rings (as explained below), whereas pre-vious work was mostly restricted to Z[x]/ 〈xn + 1 〉 for n a power of 2 (and a few others). A third point in favor of the canonical embedding is that it also be-haves very nicely under the automorphisms that we use in our search-to-decision reductions for ring-LWE .Moving now to the choice of ring R, in this work our main focus is on the rings of integer polynomials modulo a cyclotomic polynomial. 4 From an algebraic point of view, it is more natural to view these rings as the rings of (algebraic) integers in cyclotomic number fields, and this is indeed the perspective we adopt. Moreover, our main theorem’s first component (hardness of the search version of ring-LWE )applies generically to the ring of integers in any number field. Almost all previous work applied to rings of the form Z[x]/ 〈f (x)〉 for a monic irreducible f (x) having small “expansion” (under the coefficient embedding mentioned above). This set of rings is incomparable to the set used in our work, although for some important examples like cyclotomics, our set is larger. Rings of integers in number fields have some nice algebraic properties that are useful for our results. For instance, they have unique factorization of ideals, and their fractional ideals form a multiplicative group; in general, neither property holds in Z[x]/ 〈f (x)〉, even for monic and irreducible f (x) (as demonstrated by the ring Z[x]/ 〈x2 + 3 〉). Another useful property is that certain number fields, such as the cyclotomic number fields used in our search/decision reduction, have automor-phisms that ‘shuffle’ groups of related prime ideals while still preserving the LWE 

error distribution (when appropriately defined using the canonical embedding).                

> 4The mth cyclotomic polynomial in Z[x] is the polynomial of degree n=ϕ(m) whose roots are the primitive mth roots of unity ζimfor i∈Z∗
> m, where ζm= exp(2 πi/m ). 8V. Lyubashevsky, C. Peikert, and O. Regev

To summarize, while the number-theoretic perspective on ideal lattices re-quires some investment in the mathematical background, we find that it delivers many nice geometric and algebraic properties that pay dividends in the ease of working with the objects, and in the strength and generality of results that can be obtained. 

1.4 Techniques 

We introduce several new techniques for working with rings of integers and their ideal lattices, which fall into two broad categories: first, those that work in 

general number fields for reducing worst-case problems on ideal lattices to ring-

LWE (and related problems); second, those that work in cyclotomic number fields, where we demonstrate a search/decision equivalence for ring-LWE and construct cryptographic schemes. All of the new techniques are entirely classical, i.e., non-quantum. (Our main reduction uses existing quantum technology essentially as a black box.) In the category of worst-case reductions for ideal lattices, we show how to use the Chinese remainder theorem (CRT) for ‘clearing the ideal’ I from an arbitrary ideal lattice instance. This involves mapping the quotient ring I/q I to the fixed quotient ring R/qR in an ‘algebraically consistent’ way. Our CRT techniques are also compatible with the ‘discrete Gaussian’ style of worst-to-average-case reduction from [13], which implies simpler and slightly tighter hardness proofs for ring-SIS . We remark that prior reductions following [23] work by restricting to a principal subideal of I with known generator; however, this technique does not seem to be compatible with the approaches of [31, 13], where the reduction must deal with Gaussian samples from the full ideal I.In our search/decision equivalence for ring-LWE , we also develop new tech-niques that exploit special properties of cyclotomic number fields of degree n —namely, that they are Galois (i.e., have n automorphisms) — and our particular choice of modulus q — namely, that it ‘splits completely’ into n prime ideals qi

each of norm q = poly( n), which are permuted by the automorphisms. (Interest-ingly, this complete splitting of q is also useful for performing the ring operations very efficiently in practice; see [22].) The basic layout of our pseudorandomness proof is as follows: first, a hy-brid argument shows that any distinguisher between the ring-LWE distribution 

As,ψ and the uniform distribution must have some noticeable advantage relative to some prime ideal factor qi of 〈q〉 (of the distinguisher’s choice); this advan-tage can be amplified using standard self-reduction techniques. Next, an efficient search-to-decision reduction finds the value of s modulo qi, using the fact that the ring modulo qi is a field of order q = poly( n). Then, because the automor-phisms of the number field permute the qis, we can find s modulo each qj by applying an appropriate automorphism to the distribution As,ψ . (Crucially, the error distribution ψ also remains legal under this transformation). Finally, we recover all of s mod q using the Chinese remainder theorem. On Ideal Lattices and Learning with Errors over Rings 9

1.5 Related Work 

In a concurrent and independent work, Stehl´ e, Steinfeld, Tanaka, and Xagawa [32] also formulated a variant of LWE over certain polynomial rings and proved its hardness under a worst-case (quantum) assumption. Their main application is a public-key cryptosystem with log O(1) n encryption and decryption time per mes-sage bit. Due to the close similarities between our works, we wish to give a detailed comparison of the approaches and final outcomes. Stehl´ e et al. [32] give a quantum reduction from the (average-case) ring-SIS 

problem to (average-case) ring-LWE , by exploiting the duality between the two problems and making new observations about Regev’s quantum machinery [31]. Then, invoking prior worst-case hardness results for ring-SIS [20], they conclude that ring-LWE is hard under a worst-case quantum assumption. More precisely, they show that the search version of ring-LWE is hard for an a priori bounded 

number of samples with spherical Gaussian noise; however, the approach does not seem to extend to the decision version (i.e., pseudorandomness), nor to an unbounded number of samples. The lack of pseudorandomness has some important drawbacks. For example, a primary motivation for the use of ring-LWE is to encrypt and decrypt faster than the most efficient cryptosystems based on standard LWE . In [32], achieving this goal requires many simultaneous hard-core bits for the search variant of ring-LWE ,which are obtained via the efficient Goldreich-Levin construction using Toeplitz matrices [14, Section 2.5]. This approach, however, induces a security reduction that runs in time exponential in the number of hard bits. Therefore, to encrypt in amortized ˜O(1) time per message bit induces the assumption that ideal-SVP 

is hard for 2 o(n)-time quantum algorithms. In contrast, our scheme has the same (actually somewhat better) running times under a fully polynomial assumption. It is also worth noting that the main proof technique from [32], while quite transparent and modular, requires an a priori bound on the number of LWE 

samples consumed, and the modulus q and underlying approximation factor for ideal-SVP grow with this bound. This is suboptimal for cryptographic schemes (such as those in [30, 26, 6, 8]) that use a large (or even unbounded) number of samples in their security proofs. Moreover, having an unbounded number of samples seems essential for proving a search/decision equivalence for any type of LWE problem, because at the very least, the reduction needs to amplify the adversary’s success probability. 

# 2 Preliminaries 

For a vector x in Rn or Cn and p ∈ [1 , ∞], we define the p norm as ‖x‖p =(∑

> i∈[n]

|xi|p)1/p when p < ∞, and ‖x‖∞ = max i∈[n]|xi| when p = ∞.When working with number fields and ideal lattices, it is convenient to work with the space H ⊆ Rs1 × C2s2 for some numbers s1 + 2 s2 = n, defined as 

H = {(x1, . . . , x n) ∈ Rs1 × C2s2 : xs1 +s2+j = xs1 +j , ∀ j ∈ [s2]} ⊆ Cn.10 V. Lyubashevsky, C. Peikert, and O. Regev 

It is not difficult to verify that H (with the inner product induced on it by Cn) is isomorphic to Rn as an inner product space. This can seen via the orthonormal basis {hi}i∈[n], defined as follows: for j ∈ [n], let ej ∈ Cn be the vector with 1 in its jth (complex) coordinate, and 0 elsewhere. Then for j ∈ [s1], the basis vector hj = ej ∈ Cn; for s1 < j ≤ s1 + s2, the vector hj = 1√2 (ej + ej+s2 ) and 

hj+s2 = √−1√2 (ej − ej+s2 ). Note that the complex conjugation operation (which maps H to itself) acts in the {hi}i∈[n] basis by flipping the sign of all coordinates in {s1 + s2 + 1 , . . . , n }.We will also equip H with the p norm induced on it from Cn. We note that for any p ∈ [1 , ∞], this norm is equal within a factor of √2 to the p norm induced on H from the isomorphism with Rn described above, and that for the 

2 norm we in fact have an equality. This (near) equivalence between H and Rn

will allow us to use known definitions and results on lattices in our setting, the only caveat being the √2 factor when dealing with p norms for p  = 2. 

2.1 Lattice Background 

We define a lattice as a discrete additive subgroup of H. We deal here exclusively with full-rank lattices, which are generated as the set of all integer linear combina-tions of some set of n linearly independent basis vectors B = {b1, . . . , bn} ⊂ H.The minimum distance λ1(Λ) of a lattice Λ in some norm ‖·‖ is the length of a shortest nonzero lattice vector: λ1(Λ) = min 0 =x∈Λ‖x‖. When left unspecified, the norm is taken to be the Euclidean norm; for the minimum distance of Λ in the p norm, we write λ(p)1 (Λ). The dual lattice of Λ ⊂ H is defined as Λ∗ = {x ∈ H : ∀ v ∈ Λ, 〈x, v〉 ∈ Z}.It is easy to see that ( Λ∗)∗ = Λ.

Gaussian Measures. For r > 0, define the Gaussian function ρr : H → (0 , 1] as 

ρr (x) = exp( −π〈x, x〉/r 2) = exp( −π‖x‖22/r 2). By normalizing this function we obtain the continuous Gaussian probability distribution Dr of width r, whose density is given by r−n · ρr (x). We extend this to elliptical (non-spherical) Gaus-sian distributions (in the basis {hi}i∈[n]) as follows. Let r = ( r1, . . . , r n) ∈ (R+)n

be a vector of positive real numbers, such that rj+s1 +s2 = rj+s1 for each j ∈ [s2]. Then a sample from Dr is given by ∑ 

> i∈[n]

xi · hi, where the xi are chosen inde-pendently from the (one-dimensional) Gaussian distribution Dri over R.Micciancio and Regev [24] introduced a lattice quantity called the smoothing parameter , and related it to various lattice quantities. 

Definition 1. For a lattice Λ and positive real > 0, the smoothing parameter 

η(Λ) is defined to be the smallest r such that ρ1/r (Λ∗\{ 0}) ≤ .

Lemma 1 ([24, Lemma 4.1] and [31, Claim 3.8]). For any lattice Λ, > 0,

r ≥ η(Λ), and c ∈ H, we have ρr (Λ + c) ∈ [ 1− 

> 1+ 

, 1] · ρr (Λ).

For a lattice Λ, point u ∈ H, and real r > 0, define the discrete Gaussian probability distribution over Λ + u with parameter r as the distribution assigning probability proportional to ρr(x) to each x ∈ Λ + u.On Ideal Lattices and Learning with Errors over Rings 11 

We also need the following property of the smoothing parameter, which says that continuous noise ‘smooths’ the discrete structure of a discrete Gaussian distribution into a continuous one. 

Lemma 2 ([31]). Let Λ be a lattice, let u ∈ H be any vector, and let r, s > 0

be reals. Assume that 1/√1/r 2 + 1 /s 2 ≥ η(Λ) for some < 1 

> 2

. Consider the continuous distribution Y on H obtained by sampling from DΛ+u,r and then adding an element drawn independently from Ds. Then the statistical distance between Y and D√r2+s2 is at most 4 .

2.2 Algebraic Number Theory Background 

Due to space constraints, we assume familiarity with the standard concepts of a number field K, its field trace Tr and norm N, and its ring of integers OK ,discriminant ΔK , and group of (fractional) ideals. Details may be found in the full version or in any introductory book on the subject, e.g., [33]. 

Embeddings and Geometry. Here we describe the embeddings of a number field, which induce a natural ‘canonical’ geometry on it. A number field K = Q(ζ) of degree n has exactly n field homomorphisms 

σi : K → C that fix every element of Q. Concretely, each embedding takes ζ to a different one of its conjugates; it can be verified that these are the only such field homomorphisms because the conjugates are the only roots of ζ’s minimal polyno-mial f (x). An embedding whose image lies in R (corresponding to a real root of f )is called a real embedding; otherwise (for a complex root of f ) it is called a com-plex embedding. Because complex roots of f (x) come in conjugate pairs, so too do the complex embeddings. The number of real and complex pairs of embeddings are denoted s1 and s2 respectively, so we have n = s1 + 2 s2. The pair ( s1, s 2) is called the signature of K. By convention, we let {σj }j∈[s1 ] be the real embeddings, and we order the complex embeddings so that σs1 +s2 +j = σs1 +j for j ∈ [s2]. The 

canonical embedding σ : K → Rs1 × C2s2 is defined as σ(x) = ( σ1(x), . . . , σ n(x)). The canonical embedding σ is a field homomorphism from K to Rs1 × C2s2 , where multiplication and addition in Rs1 × C2s2 are both component-wise. Due to the pairing of the complex embeddings, we have that σ maps into H.By identifying elements K with their canonical embeddings in H, we can speak of geometric norms (e.g., the Euclidean norm) on K. Recalling that we define norms on H as those induced from Cn, we see that for any x ∈ K and any p ∈ [1 , ∞], the p norm of x is simply ‖x‖p = ‖σ(x)‖p = ( ∑

> i∈[n]

|σi(x)|p)1/p 

for p < ∞, and is max i∈[n]|σi(x)| for p = ∞. (As always, we assume the 2 norm when p is omitted.) Because multiplication of embedded elements is component-wise (since σ is a ring homomorphism), we have ‖x · y‖p ≤ ‖ x‖∞ · ‖ y‖p for any 

x, y ∈ K and any p ∈ [1 , ∞]. Thus the ∞ norm acts as an ‘absolute value’ for 

K that bounds how much an element ‘expands’ any other by multiplication. Using the canonical embedding also allows us to think of the distribution 

Dr (for r ∈ (R+)n) over H as a distribution over K. Strictly speaking, the distribution Dr is not quite over K, but rather over the field KR = K ⊗Q R,which, roughly speaking, is to K as R is to Q. Since multiplication of elements 12 V. Lyubashevsky, C. Peikert, and O. Regev 

in the number field is mapped to coordinate-wise multiplication, we get that for any element x ∈ K, the distribution of x · Dr is Dr′ , where r′ 

> i

= ri · | σi(x)| (this uses the fact that our distributions have the same variance in the complex and real components of each embedding). 

Ideal Lattices. Here we recall how (fractional) ideals in K yield lattices un-der the canonical embedding, and describe some of their properties. Recall that a fractional ideal I has a Z-basis U = {u1, . . . , u n}. Therefore, under the canonical embedding σ, the ideal yields a rank-n ideal lattice having ba-sis {σ(u1), . . . , σ (un)} ⊂ H. The fundamental volume of the ideal lattice σ(I)is |det( σ(U )) | = N( I) · √ΔK ; as expected, this quantity is basis-invariant. For convenience, we often identity an ideal with its embedded lattice, and speak of, e.g., the minimum distance λ1(I) of an ideal, etc. We now recall the notion of a dual ideal and explain its close connection to both the inverse ideal and the dual lattice. For more details, see, e.g., [10]. For a (fractional) ideal I, its (fractional) dual ideal is defined as 

I∨ = {x ∈ K : Tr( xI) ⊂ Z}. It is not difficult to see that, under the canon-ical embedding into H, the dual ideal embeds exactly as the complex con-jugate of the dual lattice, i.e., σ(I∨) = σ(I)∗. This is due to the fact that Tr( xy ) = ∑ 

> i

σi(x)σi(y) = 〈σ(x), σ(y)〉.Except in the trivial number field K = Q, the ring of integers OK is not self-dual, nor are an ideal and its inverse dual to each other. Fortunately, a useful and important fact is that an ideal and its inverse are equivalent up to multiplication by the dual ideal of the entire ring. That is, for any fractional ideal I, its dual ideal is I∨ = I−1 · O ∨ 

> K

. (Notice that for I = OK this holds by definition, since O−1 

> K

= OK .) The dual ideal O∨ 

> K

is itself sometimes called the 

codifferent ideal .

Chinese Remainder Theorem. Here we recall the Chinese remainder theorem (CRT) for the ring of integers in a number field, and some of its important consequences for this work. Let K be an arbitrary fixed number field and let 

R = OK be its ring of integers. 

Lemma 3 (Chinese remainder theorem). Let I1, . . . , Ir be pairwise co-prime ideals in R, and let I = ∏ 

> i∈[r]

Ii. The natural ring homomorphism 

C : R → ⊕ i∈[r](R/ Ii) induces a ring isomorphism R/ I → ⊕

> i∈[r]

(R/ Ii).

We state the following important consequences of the CRT; proofs are given in the full version. 

Lemma 4. Let I and J be ideals in R. Then there exists t ∈ I such that the ideal t · I −1 ⊆ R is coprime to J . Moreover, such t can be found efficiently given 

I and the prime ideal factorization of J .

Lemma 5. Let I and J be ideals in R, let t ∈ I be such that t · I −1 is coprime with J , and let M be any fractional ideal in K. Then the function θt : K → K

defined as θt(u) = t · u induces an isomorphism from M/J M to IM /IJ M ,On Ideal Lattices and Learning with Errors over Rings 13 

as R-modules. Moreover, this isomorphism may be inverted efficiently given I,

J , M, and t.Other Properties of Cyclotomic Number Fields. Here we state a few more use-ful facts about cyclotomic number fields, which are used only in our search-to-decision reductions of Section 4. Letting K = Q(ζ) for ζ = ζm be the mth cyclotomic number field, recall that OK = Z[ζ]. For an integer prime q ∈ Z, the factorization of the ideal 〈q〉

is as follows. Let the factorization of Φm(x) modulo q (i.e., in Zq [x]) into monic irreducible polynomials be Φm(x) = ∏

> i

(fi(x)) ei . Then in OK , the prime ideal factorization of 〈q〉 is 〈q〉 = ∏ 

> i

qei 

> i

, where each qi = 〈q, f i(ζ)〉 is a prime ideal with norm qdeg( fi ).5

For an integer prime q = 1 mod m, the field Zq has a primitive mth root of unity r, because the multiplicative group of Zq is cyclic with order q − 1. Indeed, there are n = ϕ(m) distinct such roots of unity ri ∈ Zq , for i ∈ Z∗

> m

. Therefore, the cyclotomic polynomial Φm(x) factors in Zq [x] as Φ(x) = ∏

> i∈Z∗
> m

(x − ri). The ideal 〈q〉 ⊂ O K then “splits completely” into n distinct prime ideals, as 

〈q〉 = ∏

> i∈Z∗
> m

qi where qi = 〈q, ζ − ri〉 is prime and has norm q. (The fact that the ideal 〈q〉 splits into distinct prime ideals with small norm will be crucial in our search-to-decision for ring-LWE .) We also need the fact that K has n = ϕ(m) automorphisms τk : K → K

indexed by k ∈ Z∗

> m

, which are defined by τk(ζ) = ζk. The automorphisms τj

“act transitively” on the prime ideals qi, i.e., τj (qi) = qi/j . This fact follows directly from the fact that cyclotomic number fields are Galois extensions of Q.

Computation in Number Fields. All of the operations required by our reductions can be performed in polynomial time given a suitable representation of the num-ber field and its ring of integers. Due to space constraints, we defer the details to the full version. We now define some seemingly hard computational problems on ideal lattices in number fields. 

Definition 2. Let K be a number field endowed with some geometric norm (e.g., the 2 norm), and let γ ≥ 1. The K-SVP γ problem (in the given norm) is: given a (fractional) ideal I in K, find some nonzero x ∈ I such that ‖x‖ ≤ γ · λ1(I).

Definition 3. Let K be a number field endowed with some geometric norm (e.g., the ∞ norm), let I be a (fractional) ideal in K, and let d < λ 1(I)/2. The K-

BDD I,d problem (in the given norm) is: given I and y of the form y = x + e for some x ∈ I and ‖e‖ ≤ d, find x.

Without loss of generality, both of the above problems may be restricted to 

integral ideals I ⊆ O K , by the following scaling argument: if I is a fractional ideal with denominator d ∈ O K (such that dI ⊆ O K is an integral ideal), then the scaled ideal N( d) · I ⊆ O K , because N( d) ∈ 〈 d〉.      

> 5In fact, this factorization holds in any ‘monogenic’ ring of integers OK=Z[ζ], with
> Φm(x) replaced by the minimal polynomial of ζ.14 V. Lyubashevsky, C. Peikert, and O. Regev

2.3 The Ring-LWE Problem 

Let K be a number field, let R = OK be its ring of integers, let R∨ be its dual (codifferent) ideal, let q ≥ 2 be a (rational) integer modulus, and let Rq = R/qR 

and R∨ 

> q

= R∨/qR ∨. Let T = KR/R ∨.For an s ∈ R∨ 

> q

and a distribution ψ over KR, the distribution As,ψ over Rq ×T

is generated by choosing a ← Rq uniformly at random, choosing e ← ψ, and outputting ( a, (a · s)/q + e), where addition in the second component is in T (i.e., modulo R∨). 

Definition 4 (Learning with Errors in a Ring of Integers). Let q ≥ 2 be a (rational) integer and let Ψ be a family of distributions over KR. The ring-LWE 

problem in R = OK , denoted R-LWE q,Ψ , is defined as follows: given access to arbitrarily many independent samples from As,ψ for some arbitrary s ∈ R∨ 

> q

and 

ψ ∈ Ψ , find s.

For an asymptotic treatment of the ring-LWE problem, we let K come from an infinite sequence of number fields K = {Kn} of increasing dimension n.A natural question at this point is, why is the secret s chosen from the domain 

R∨ 

> q

rather than Rq , as the values a are? From a purely algebraic perspective, it is possible to transform the ring-LWE distribution to make s come from the quotient ring I/q I for any desired fractional ideal I, making the choice of domain appear arbitrary. However, from a geometric perspective, such a transformation can in general introduce some distortion in the noise distribution. Upon close inspection, there are several reasons why R∨ 

> q

is the most natural “canonical” domain for s;due to space constraints, we defer an explanation to the full version. We now define the exact LWE error distributions for which our results apply. Informally, they are elliptical Gaussians whose widths along each axis (in the canonical embedding) are bounded by some parameter α.

Definition 5. For a positive real α > 0, the family Ψ≤α is the set of all elliptical Gaussian distributions Dr (over KR) where each parameter ri ≤ α.

In Section 4.1, we exploit a particular closure property for the family Ψ≤α over the mth cyclotomic number field K = Q(ζ), where ζ = ζm. Let τj : K → K be an automorphism of K, which is of the form τj (ζ) = ζj for some j ∈ Z∗

> m

. Then 

Ψ≤α is closed under τj , i.e., for any ψ = Dr ∈ Ψ≤α, we have τj (Dr) = Dr′ ∈ Ψ≤α,where the entries of r′ are merely a rearrangement of the entries of r and hence are at most α.

# 3 Main Reduction 

Since the results in this section apply to arbitrary number fields, we choose to present them in their most general form. For concreteness, the reader may wish to keep in mind the particular case of a cyclotomic number field. Throughout this section, let K denote an arbitrary number field of degree 

n. We prove that solving the search problem OK -LWE (for a certain family of error distributions) is at least as hard as quantumly solving K-SVP γ , where the approximation factor γ depends on the parameters of the error distributions. On Ideal Lattices and Learning with Errors over Rings 15 

3.1 Main Theorem and Proof Overview 

The following is the main theorem of this section. Here, K-DGS γ denotes the 

discrete Gaussian sampling problem [31], which asks, given an ideal I and a number r ≥ γ, to produce samples from the distribution DI,r . It is easy to show reductions from other more standard lattice problems such as SVP to DGS 

(see [31] for some examples). 

Theorem 1. Let K be an arbitrary number field of degree n. Let α = α(n) ∈

(0 , 1) be arbitrary, and let the (rational) integer modulus q = q(n) ≥ 2 be such that α · q ≥ ω(√log n). There is a probabilistic polynomial-time quantum reduc-tion from K-DGS γ to OK -LWE q,Ψ ≤α , where γ = η(I) · ω(√log n)/α .

We prove the theorem by taking Regev’s iterative reduction for general lat-tices [31] and replacing its core component (namely, the reduction from the bounded-distance decoding ( BDD ) problem to LWE ) with an analogous state-ment for the ideal case (Lemma 7). It is here that we crucially apply algebraic techniques such as the Chinese remainder theorem, and we view this as one of our main contributions. For self-containment, we describe now the main steps of the iterative reduction of [31], making the necessary changes for our setting. The reduction works by repeated application of an iterative step , which consists of the following two components. 1. The first component, which forms the core of [31], is a reduction from BDD 

on the dual lattice to LWE that uses Gaussian samples over the primal lattice. In Section 3.2 we show how to perform an analogous reduction in the ring setting. Namely, we show that given an oracle that generates samples from the discrete Gaussian distribution DI,r for some (not too small) r > 0, using an OK -LWE q,Ψ ≤α oracle we can solve the BDD problem on the dual ideal I∨ to within distance d = α · q/r in the ∞ norm. From this it follows that with probability negligibly close to 1, we can also solve BDD on I∨

where the unknown offset vector e is drawn from the distribution Dd′ for 

d′ = α · q/ (r · ω(√log n)). The reason is that a sample from Ds has ∞ norm at most s · ω(√log n), except with negligible probability. 2. The second step is quantum, and is essentially identical to the corresponding step in Regev’s reduction [31, Lemma 3.14]. This step uses an oracle that with all but negligible probability solves the BDD problem on I∨, where the offset vector e is chosen from the distribution Dd′ . Using a quantum procedure, it is shown in [31] how to use such an oracle to produce samples from the discrete Gaussian distribution DI,r ′ for r′ = 1 /(2 d′). The exact statement of [31, Lemma 3.14] is more specialized; to get the above statement, one has to observe that the procedure used to prove the lemma calls the oracle with offset vectors e chosen from Dd′ , and that correctness is maintained even if the oracle errs with negligible probability over the choice of e.Notice that when α · q ≥ ω(√log n), we can choose r′ ≤ r/ 2 so that the output distribution DI,r ′ of Step 2 is half as wide as the input distribution DI,r of 16 V. Lyubashevsky, C. Peikert, and O. Regev 

Step 1. The value of r starts out exponentially large so that the samples for the first execution of Step 1 can be generated classically (see [31, Lemma 3.2]), then in later phases of the iteration they are produced by the quantum part. By iterating back and forth between the two procedures, we can sample from a progressively tighter distribution until we obtain a sample from DI,r for the (typically small) r given as input to the DGS problem. 

3.2 Core Step: The BDD to LWE Reduction 

We first observe that to solve BDD on an ideal J , it suffices to find the solution modulo qJ . This is actually a special case of a lemma from [31], which gives a 

lattice-preserving reduction for BDD in general lattices. Because the reduction is lattice-preserving, it also applies to ideal lattices. 

Definition 6. The q-BDD J ,d problem (in any norm) is: given an instance y of 

BDD J ,d that has solution x ∈ J , find x mod qJ .

Lemma 6 (Special case of [31, Lemma 3.5]). For any q ≥ 2, there is a deterministic polynomial-time reduction from BDD J ,d (in any p norm) to q-

BDD J ,d (in the same norm). 

Lemma 7. Let α ∈ (0 , 1) , let q ≥ 2 be a (rational) integer with known factor-ization, let I be an ideal in R = OK , and let r ≥ √2q · η(I) for some negligible 

= (n). Given an oracle for the discrete Gaussian distribution DI,r , there is a probabilistic polynomial-time (classical) reduction from q-BDD I∨,d (in the ∞

norm) to R-LWE q,Ψ ≤α , where d = αq/ (√2r).

Note that the hypothesis that I is an integral ideal (in OK ) is without loss of generality, by the scaling argument at the end of Section 2.2. 

Proof. The high-level description of the reduction is as follows. Its input is a 

q-BDD I∨,d instance y = x + e (where x ∈ I ∨ and ‖e‖∞ ≤ d), and it is given ac-cess to an oracle that generates independent samples from the discrete Gaussian distribution DI,r , and an oracle L that solves R-LWE . The reduction produces samples from the LWE distribution As,ψ , where the secret s and the error distri-bution ψ are related to x and e, respectively. Finally, given the solution s output by L, the reduction recovers x mod qI∨ from s.In detail, the reduction does the following, given a q-BDD I∨,d instance y:1. Compute an element t ∈ I such that t · I −1 and 〈q〉 are coprime. (By Lemma 4, such t exists and can be found efficiently using the factoriza-tion of 〈q〉.) 2. For each sample requested by L, get a fresh z ← DI,r from the Gaussian oracle and provide to L the pair ( a, b ), computed as follows: let e′ ← Dα/ √2,and 

a = θ−1 

> t

(z mod qI) ∈ Rq and b = ( z · y)/q + e′ mod R∨.

(Recall that by Lemma 5 with J = 〈q〉 and M = R, the function θt(u) = 

t · u induces a bijection from Rq = R/qR to I/q I which may be inverted efficiently given I, q, and t.) On Ideal Lattices and Learning with Errors over Rings 17 

3. When L produces a solution s ∈ R∨ 

> q

, output θ−1 

> t

(s) ∈ I ∨/q I∨.(Again, by Lemma 5 with J = 〈q〉 and M = I∨ = I−1 · R∨, the function θt

induces a bijection from I∨/q I∨ to R∨ 

> q

= R∨/qR ∨, which may be inverted efficiently). The correctness of the reduction follows from Lemma 8 below, which says that the samples ( a, b ) are distributed according to As,ψ for s = θt(x mod qI∨) ∈ R∨ 

> q

and some ψ ∈ Ψ≤α. By hypothesis, L returns s, so the reduction outputs θ−1 

> t

(s) = 

x mod qI∨, which is the correct solution to its q-BDD I∨,d input instance. 

Lemma 8. Let y be the BDD I∨,d instance given to the reduction above, where 

y = x + e for some x ∈ I ∨ and ‖e‖∞ ≤ d. Each pair (a, b ) produced by the reduction has distribution As,ψ (up to negligible statistical distance), for s =

θt(x mod qI∨) = t · x ∈ R∨ 

> q

and some ψ ∈ Ψ≤α.Proof. We first show that in each output pair ( a, b ), the component a ∈ Rq is 2 -uniform. Because r ≥ q · η(I), each sample z from DI,r is 2 -uniform in I/q I

by Lemma 1. Then because θt induces a bijection from Rq = R/qR to I/q I by Lemma 5, a = θ−1 

> t

(z mod qI) is 2 -uniform over Rq .Now condition on any fixed value of a. We next analyze the component 

b = ( z · y)/q + e′ = ( z · x)/q + ( z/q ) · e + e′ mod R∨,

starting with ( z · x)/q . By definition of a, we have z = θt(a) = a · t ∈ I /q I.Because x ∈ I ∨ = I−1 · R∨, we have 

z · x = θt(a) · x = a · (t · x) mod R∨ 

> q

.

Then because s = t · x mod R∨ 

> q

, we have z · x = a · s mod R∨ 

> q

, which implies (z · x)/q = ( a · s)/q mod R∨.To analyze the remaining ( z/q ) · e + e′ term, note that conditioned on the value of a, the random variable z/q has distribution DI+u/q,r/q , where I + u/q 

is a coset of I (specifically, u = θt(a) mod qI) and r/q ≥ √2 · η(I). Note that (r/q ) · ‖ e‖∞ ≤ (r/q ) · d = α/ √2,

so we may apply Lemma 9 below, which implies that the distribution of ( z/q ) ·

e + e′ is within negligible statistical distance of the elliptical Gaussian Dr, where each 

r2 

> i

= ( r/q )2 · | σi(e)|2 + ( α/ √2) 2 ≤ (r/q )2 · d2 + α2/2 = α2.

We conclude that each ( a, b ) is distributed as As,ψ for some ψ ∈ Ψ≤α, as desired. 

Lemma 9. Let I be a (fractional) ideal in K, and let r ≥ √2 · η(I) for some 

= negl( n). Let e ∈ K be fixed, let z be distributed as DI+v,r for arbitrary v ∈ K,and let e′ be distributed as Dr′ for some r′ ≥ r · ‖ e‖∞. Then the distribution of z · e + e′ is within negligible statistical distance of the elliptical Gaussian distribution Dr over KR, where r2 

> i

= r2 · | σi(e)|2 + ( r′)2.18 V. Lyubashevsky, C. Peikert, and O. Regev 

Proof. We can write z · e + e′ as ( z + e′/e ) · e. The distribution of e′/e is the elliptical Gaussian Dt, where each ti = r′/|σi(e)| ≥ r′/‖e‖∞ ≥ r. Thus e′/e can be written as the sum f + g of independent f and g, where f has distribution 

Dr, and g has distribution Dt′ where ( t′

> i

)2 = t2 

> i

− r2.Now by Lemma 2, the distribution of z + f is negligibly close to D√2r, so (z + e′/e ) = ( z + f + g) has distribution Dt′′ , where (t′′  

> i

)2 = 2 r2 + t2 

> i

− r2 = r2 + ( r′)2/|σi(e)|2.

We conclude that ( z + e′/e ) · e has distribution Dr, as desired. 

# 4 Pseudorandomness of Ring-LWE 

In this section we show that for an appropriate choice of ring, modulus, and error distribution, the ring-LWE distribution is pseudorandom. For concreteness and simplicity, we specialize the discussion to cyclotomic fields (though our tech-niques generalize somewhat to others). So throughout this section we assume that ζ = ζm ∈ C is a primitive mth root of unity, K = Q(ζ) is the mth cy-clotomic number field, R = OK is its ring of integers, R∨ = O∨ 

> K

is its dual (codifferent) ideal, and q = 1 mod m is a poly( n)-bounded prime. The main goal of this section is to show that the following average-case prob-lem is hard. (Recall that Rq = R/qR , R∨ 

> q

= R∨/qR ∨, and T = KR/R ∨.) 

Definition 7 (Distinguishing LWE ). For a distribution Υ over a family of noise distributions (each over KR), we say that an algorithm solves the DLWE q,Υ 

problem if its acceptance probability given samples from As,ψ , over the random choice of (s, ψ ) ← U (R∨ 

> q

)×Υ and all other randomness of the experiment, differs by a non-negligible amount from its acceptance probability on uniformly random samples from Rq × T.

The following is the main theorem of this section. It shows a reduction from the worst-case search variant of LWE (which by Theorem 1 is as hard as a worst-case lattice problem) to the above average-case problem. This establishes the hardness of the average-case problem, which means that the LWE distribution 

As,ψ is itself pseudorandom when both s and the error distribution ψ are both chosen at random from appropriate distributions (and kept secret). 

Theorem 2. Let R, m, q be as above, and let α · q ≥ 1 ≥ η2−n (R∨). Then there is a randomized polynomial-time reduction from LWE q,Ψ ≤α to DLWE q,Υ α .

The proof of Theorem 2 goes through a chain of reductions, summarized in the following diagram (the numbers refer to lemma numbers, and the definitions of all intermediate problems are given later).         

> LWE q,Ψ
> 10
> −−−−−−−−−−−−→
> Automorphisms qi-LWE q,Ψ
> 11
> −−−−−−−−−−−−−−→
> Search to Decision DecLWE iq,Ψ
> −−−−−−−−−−−−−−→
> Worst to Average DecLWE iq,Υ −−−−−−−−−−−→
> Amplification DLWE iq,Υ −−−−−→
> Hybrid DLWE q,Υ On Ideal Lattices and Learning with Errors over Rings 19

This sequence of reductions is similar in spirit to the one given in previous work on the (non-ideal) LWE problem [31]. However, there are a few important dif-ferences, requiring the introduction of new tools. One fundamental issue arising in the ring setting is that an oracle for DLWE might only let us deduce the value of the secret s relative to one ideal factor qi of 〈q〉. In order to recover the entire secret, we ‘shuffle’ the ideal factors using the field’s automorphisms (see Lemma 10) to recover s relative to every factor qj .Another issue arises from the fact that the reduction in Section 3 only estab-lishes the hardness of LWE q,Ψ for a family of distributions Ψ that contains non-spherical Gaussian distributions. As a result, the average-case problem requires a distribution Υ over Gaussian noise distributions that are both non-spherical and wider by a factor of √n. Although this is somewhat undesirable, we do not yet see any way to avoid it; luckily, this only has a minor effect on the result-ing cryptographic applications, i.e., adding an extra step of choosing the noise parameters. Let us mention, though, that if one is willing to assume that (the search problem) LWE q,Ψ is hard with spherical Gaussian noise distributions, then we can fix the noise distribution in all the average-case problems (so there is no need to use a distribution over noise distributions Υ ) and we do not need to lose the factor √n.Due to space constraints, here we present only the first two steps of the chain of reductions, which contain the bulk of the novel ideas. The rest can be found in the full version. 

4.1 Worst-Case Search to Worst-Case Decision 

In this subsection we reduce the search version of LWE q,Ψ to a certain decision problem over just one arbitrary prime ideal qi. All of the problems considered here are worst-case over the choice of s ∈ R∨ 

> q

and error distribution ψ ∈ Ψ ,where Ψ is a family of allowed error distributions (though the actual error terms drawn from ψ are still random), and require their solutions to be found with overwhelming probability (over all the randomness of the experiment). We first define some intermediate computational problems and probability dis-tributions, then present two reductions. For notational convenience, we identify the elements of Z∗ 

> m

with their integer representatives from the set {1, . . . , m − 1},with the usual ordering. For i ∈ Z∗ 

> m

we let i− denote the largest element in Z∗

> m

less than i, defining 1 − to be 0. We define the notation R∨ 

> qi

= R∨/qiR∨, and note that by Lemmas 3 and 5, there is an efficiently computable R-module isomorphism between R∨ 

> q

and ⊕ 

> i

R∨ 

> qi

.

Definition 8 ( LWE over qi). The qi-LWE q,Ψ problem is: given access to As,ψ 

for some arbitrary s ∈ R∨ 

> q

and ψ ∈ Ψ , find s ∈ R∨ 

> qi

.

Definition 9 (Hybrid LWE distribution). For i ∈ Z∗

> m

, s ∈ R∨ 

> q

, and a distri-bution ψ over K, the distribution Ais,ψ over Rq × T is defined as follows: choose 

(a, b ) ← As,ψ and output (a, b + r/q ) where r ∈ R∨ 

> q

is uniformly random and independent in R∨ 

> qj

for all j ≤ i, and is 0 in all the remaining R∨ 

> qj

. Also define 

A0 

> s,ψ

simply as As,ψ .20 V. Lyubashevsky, C. Peikert, and O. Regev 

Definition 10 (Decision LWE relative to qi). For i ∈ Z∗ 

> m

and a family of distributions Ψ , the DecLWE iq,Ψ problem is defined as follows. Given access to 

Ajs,ψ for arbitrary s ∈ R∨ 

> q

, ψ ∈ Ψ , and j ∈ { i−, i }, find j.Claim. For any i ∈ Z∗ 

> m

there exists an efficient procedure that transforms Aks,ψ 

(for any unknown k ∈ Z∗ 

> m

∪ { 0}, s, and ψ) into Amax {i,k } 

> s,ψ

.

Lemma 10 ( LWE to qi-LWE ). Suppose that the family Ψ is closed under all the automorphisms of K, i.e., ψ ∈ Ψ ⇒ τk(ψ) ∈ Ψ for every k ∈ Z∗

> m

. Then for every i ∈ Z∗

> m

, there is a deterministic polynomial-time reduction from LWE q,Ψ 

to qi-LWE q,Ψ .Proof. To compute s ∈ R∨ 

> qj

, we use the oracle for qi-LWE along with the field automorphisms τk to recover the value s ∈ R∨ 

> qj

for all j ∈ Z∗

> m

. We can then efficiently reconstruct s ∈ R∨ 

> q

.The reduction that finds s ∈ R∨ 

> qj

works as follows: transform each sample (a, b ) ← As,ψ into the sample ( τk(a), τ k (b)), where k = j/i ∈ Z∗ 

> m

and hence 

τk(qj ) = qi. (Also note that because τk is an automorphism on K and R is the set of all its algebraic integers, τk(R) = R and τk(R∨) = R∨.) Give the transformed samples to the qi-LWE q,Ψ oracle, and when the oracle returns some element t ∈ R∨ 

> qi

, return τ −1 

> k

(t) ∈ R∨ 

> qj

.We now prove that τ −1 

> k

(t) = s ∈ R∨ 

> qj

. For each sample ( a, b ) from As,ψ , notice that because b = as/q + e and τk(q) = q, we have 

τk (b) = τk (a)τk(s)/q + τk(e).

Because τk is an automorphism on R, τk (a) ∈ Rq is uniformly random, and because ψ′ = τk (ψ) ∈ Ψ , the pairs ( τk(a), τ k (b)) are distributed according to 

Aτk (s),ψ ′ . By hypothesis, the oracle returns t = τk (s) ∈ R∨ 

> qi

. Thus τ −1 

> k

(t) = s ∈

τ −1 

> k

(R∨ 

> qi

) = R∨ 

> qj

.

Lemma 11 (Search to Decision). For any i ∈ Z∗

> m

, there is a probabilistic polynomial-time reduction from qi-LWE q,Ψ to DecLWE iq,Ψ .Proof. The idea for recovering s ∈ R∨ 

> qi

is to try each of its possible values, modifying the samples we receive from As,ψ so that on the correct value the modified samples are distributed according to Ai− 

> s,ψ

, whereas on all the other values the modified samples are distributed according to Ais,ψ . We can then use the DecLWE iq,Ψ oracle to tell us which distribution was generated. Because there are only N( qi) = q = poly( n) possible values for s ∈ R∨ 

> qi

, we can enumerate over all of them efficiently and discover the correct value. First note that by Claim 4.1, we can transform our input distribution As,ψ to 

Ai− 

> s,ψ

. We now give the transformation that takes some g ∈ R∨ 

> q

and maps Ai−

> s,ψ

to either Ai− 

> s,ψ

or Ais,ψ , depending on whether or not g = s ∈ R∨ 

> qi

(its values in the other R∨ 

> qj

are irrelevant). Given a sample ( a, b ) ← Ai− 

> s,ψ

, the transformation produces a sample (a′, b ′) = ( a + v, b + vg/q ) ∈ Rq × T,On Ideal Lattices and Learning with Errors over Rings 21 

where v ∈ Rq is uniformly random modulo qi and is 0 modulo the other qj . First, notice that since a is uniformly distributed in Rq , so is a′. Next, condition on any fixed value of a′. Then b′ can be written as 

b′ = b + vg/q = ( as + r)/q + e + vg/q 

= ( a′s + v(g − s) + r)/q + e, 

where e is chosen from ψ, and r is distributed as in the definition of Ai− 

> s,ψ

, i.e., it is uniformly random and independent modulo qj for all j < i , and is 0 modulo all the remaining qj .We consider two cases. First, assume that g = s ∈ R∨ 

> qi

. Then by the Chinese remainder theorem (Lemma 3), v(g − s) = 0 ∈ R∨ 

> q

, and hence the distribution of ( a′, b ′) is exactly Ai− 

> s,ψ

. Next, assume that g  = s mod qi. Then since qi is a maximal ideal (which in R is equivalent to being a prime ideal), R∨ 

> qi

is a field, and hence v(g − s) is distributed uniformly in R∨ 

> qi

(and is zero in all other 

R∨ 

> qj

). From this it follows that v(g − s) + r is distributed uniformly random and independently in R∨ 

> qj

for all j ≤ i, and is 0 in all the remaining R∨ 

> qj

. Hence, the distribution of ( a′, b ′) is exactly Ais,ψ , as promised. 

# References 

[1] Agrawal, S., Boneh, D., Boyen, X.: Efficient lattice (H)IBE in the standard model. In: EUROCRYPT (to appear, 2010) [2] Ajtai, M.: Generating hard instances of lattice problems. Quaderni di Matemat-ica 13, 1–32 (2004); Preliminary version in STOC 1996 [3] Ajtai, M., Kumar, R., Sivakumar, D.: A sieve algorithm for the shortest lattice vector problem. In: STOC, pp. 601–610 (2001) [4] Akavia, A., Goldwasser, S., Vaikuntanathan, V.: Simultaneous hardcore bits and cryptography against memory attacks. In: Reingold, O. (ed.) TCC 2009. LNCS, vol. 5444, pp. 474–495. Springer, Heidelberg (2009) [5] Alwen, J., Peikert, C.: Generating shorter bases for hard random lattices. In: STACS, pp. 75–86 (2009) [6] Applebaum, B., Cash, D., Peikert, C., Sahai, A.: Fast cryptographic primitives and circular-secure encryption based on hard learning problems. In: Halevi, S. (ed.) Advances in Cryptology - CRYPTO 2009. LNCS, vol. 5677, pp. 595–618. Springer, Heidelberg (2009) [7] Blum, A., Furst, M.L., Kearns, M.J., Lipton, R.J.: Cryptographic primitives based on hard learning problems. In: Stinson, D.R. (ed.) CRYPTO 1993. LNCS, vol. 773, pp. 278–291. Springer, Heidelberg (1994) [8] Cash, D., Hofheinz, D., Kiltz, E., Peikert, C.: Bonsai trees, or how to delegate a lattice basis. In: EUROCRYPT (to appear, 2010) [9] Cohen, H.: A Course in Computational Algebraic Number Theory. Springer, Hei-delberg (1993) [10] Conrad, K.: The different ideal (2009), 

http://www.math.uconn.edu/~kconrad/blurbs/ 

(last accessed October 12, 2009) 22 V. Lyubashevsky, C. Peikert, and O. Regev [11] Erd¨ os, P.: On the coefficients of the cyclotomic polynomial. Bulletin of the Amer-ican Mathematical Society 52(2), 179–184 (1946) [12] Gentry, C.: Fully homomorphic encryption using ideal lattices. In: STOC, pp. 169–178 (2009) [13] Gentry, C., Peikert, C., Vaikuntanathan, V.: Trapdoors for hard lattices and new cryptographic constructions. In: STOC, pp. 197–206 (2008) [14] Goldreich, O.: Foundations of Cryptography, vol. II. Cambridge University Press, Cambridge (2004) [15] Goldreich, O., Goldwasser, S., Halevi, S.: Collision-free hashing from lattice prob-lems. Electronic Colloquium on Computational Complexity (ECCC) 3(42) (1996) [16] Hoffstein, J., Pipher, J., Silverman, J.H.: NTRU: A ring-based public key cryp-tosystem. In: Buhler, J.P. (ed.) ANTS 1998. LNCS, vol. 1423, pp. 267–288. Springer, Heidelberg (1998) [17] Kawachi, A., Tanaka, K., Xagawa, K.: Concurrently secure identification schemes based on the worst-case hardness of lattice problems. In: Pieprzyk, J. (ed.) ASI-ACRYPT 2008. LNCS, vol. 5350, pp. 372–389. Springer, Heidelberg (2008) [18] Lyubashevsky, V.: Lattice-based identification schemes secure under active at-tacks. In: Cramer, R. (ed.) PKC 2008. LNCS, vol. 4939, pp. 162–179. Springer, Heidelberg (2008) [19] Lyubashevsky, V.: Fiat-Shamir with aborts: Applications to lattice and factoring-based signatures. In: Matsui, M. (ed.) ASIACRYPT 2009. LNCS, vol. 5912, pp. 598–616. Springer, Heidelberg (2009) [20] Lyubashevsky, V., Micciancio, D.: Generalized compact knapsacks are collision resistant. In: Bugliesi, M., Preneel, B., Sassone, V., Wegener, I. (eds.) ICALP 2006, Part II. LNCS, vol. 4052, pp. 144–155. Springer, Heidelberg (2006) [21] Lyubashevsky, V., Micciancio, D.: Asymptotically efficient lattice-based digital signatures. In: Canetti, R. (ed.) TCC 2008. LNCS, vol. 4948, pp. 37–54. Springer, Heidelberg (2008) [22] Lyubashevsky, V., Micciancio, D., Peikert, C., Rosen, A.: SWIFFT: A modest proposal for FFT hashing. In: Nyberg, K. (ed.) FSE 2008. LNCS, vol. 5086, pp. 54–72. Springer, Heidelberg (2008) [23] Micciancio, D.: Generalized compact knapsacks, cyclic lattices, and efficient one-way functions. Computational Complexity 16(4), 365–411 (2007); Preliminary ver-sion in FOCS 2002 [24] Micciancio, D., Regev, O.: Worst-case to average-case reductions based on Gaus-sian measures. SIAM J. Comput. 37(1), 267–302 (2007); Preliminary version in FOCS 2004 [25] Micciancio, D., Vadhan, S.P.: Statistical zero-knowledge proofs with efficient provers: Lattice problems and more. In: Boneh, D. (ed.) CRYPTO 2003. LNCS, vol. 2729, pp. 282–298. Springer, Heidelberg (2003) [26] Peikert, C.: Public-key cryptosystems from the worst-case shortest vector problem. In: STOC, pp. 333–342 (2009) [27] Peikert, C., Rosen, A.: Efficient collision-resistant hashing from worst-case as-sumptions on cyclic lattices. In: Halevi, S., Rabin, T. (eds.) TCC 2006. LNCS, vol. 3876, pp. 145–166. Springer, Heidelberg (2006) [28] Peikert, C., Rosen, A.: Lattices that admit logarithmic worst-case to average-case connection factors. In: STOC, pp. 478–487 (2007) [29] Peikert, C., Vaikuntanathan, V., Waters, B.: A framework for efficient and com-posable oblivious transfer. In: Wagner, D. (ed.) CRYPTO 2008. LNCS, vol. 5157, pp. 554–571. Springer, Heidelberg (2008) On Ideal Lattices and Learning with Errors over Rings 23 [30] Peikert, C., Waters, B.: Lossy trapdoor functions and their applications. In: STOC, pp. 187–196 (2008) [31] Regev, O.: On lattices, learning with errors, random linear codes, and cryptogra-phy. J. ACM 56(6) (2009); Preliminary version in STOC 2005 [32] Stehl´ e, D., Steinfeld, R., Tanaka, K., Xagawa, K.: Efficient public key encryption based on ideal lattices. In: Matsui, M. (ed.) ASIACRYPT 2009. LNCS, vol. 5912, pp. 617–635. Springer, Heidelberg (2009) [33] Stein, W.: A brief introduction to classical and adelic algebraic number theory (2004), http://modular.math.washington.edu/papers/ant/ (last accessed Oc-tober 12, 2009)
