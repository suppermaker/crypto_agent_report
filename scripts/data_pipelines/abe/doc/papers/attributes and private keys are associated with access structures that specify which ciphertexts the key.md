# attributes and private keys are associated with access structures that specify which ciphertexts the key

Attribute-Based Encryption Schemes with Constant-Size
Ciphertexts (cid:63)

Nuttapong Attrapadung1, Javier Herranz2, Fabien Laguillaume3, Benoˆıt Libert4,
Elie de Panaﬁeu5, and Carla R`afols2

1 Research Center for Information Security, AIST (Japan)
2 Universitat Polit`ecnica de Catalunya, Dept. Matem`atica Aplicada IV (Spain)
3 Universit´e de Caen Basse-Normandie (France)
4 Universit´e catholique de Louvain, ICTEAM Institute – Crypto Group (Belgium)
5 Ecole Normale Sup´erieure, Cachan (France)

Abstract. Attribute-based encryption (ABE), as introduced by Sahai and Waters, allows for ﬁne-
grained access control on encrypted data. In its key-policy ﬂavor (the dual ciphertext-policy scenario
proceeds the other way around), the primitive enables senders to encrypt messages under a set of
attributes and private keys are associated with access structures that specify which ciphertexts the key
holder will be allowed to decrypt. In most ABE systems, the ciphertext size grows linearly with the
number of ciphertext attributes and the only known exception only supports restricted forms of access
policies. This paper proposes the ﬁrst attribute-based encryption (ABE) schemes allowing for truly
expressive access structures and with constant ciphertext size. Our ﬁrst result is a ciphertext-policy
attribute-based encryption (CP-ABE) scheme with O(1)-size ciphertexts for threshold access policies
and where private keys remain as short as in previous systems. As a second result, we show that a certain
class of identity-based broadcast encryption schemes generically yields monotonic key-policy attribute-
based encryption (KP-ABE) systems in the selective set model. Our ﬁnal contribution is a KP-ABE
realization supporting non-monotonic access structures (i.e., that may contain negated attributes) with
short ciphertexts. As an intermediate step towards this result, we describe a new eﬃcient identity-based
revocation mechanism that, when combined with a particular instantiation of our general monotonic
construction, gives rise to the most expressive KP-ABE realization with constant-size ciphertexts. The
downside of our second and third constructions is that private keys have quadratic size in the number
of attributes. On the other hand, they reduce the number of pairing evaluations to a constant, which
appears to be a unique feature among expressive KP-ABE schemes.

Keywords. Public-key cryptography, provable security, attribute-based encryption, access control,
expressivity, eﬃciency.

1 Introduction

It frequently happens that sensitive data must be archived by storage servers in such a way that only
speciﬁc parties are allowed to read the content. In these situations, enforcing the access control using
ordinary public key encryption schemes is not very convenient as such primitives severely decrease
the ﬂexibility of users to share their data.

To address these concerns, Sahai and Waters [38] introduced attribute-based encryption (ABE),
which reﬁnes identity-based encryption [40, 11] by associating ciphertexts and private keys with sets
of descriptive attributes. Decryption is then possible when there is a suﬃcient overlap between the
two sets. These results were extended by Goyal, Pandey, Sahai and Waters [28] into richer kinds of
attribute-based encryption, where decryption is permitted when the attribute set satisﬁes a more
complex boolean formula speciﬁed by an access structure. This paper describes truly expressive
ABE systems featuring compact ciphertexts, regardless of the number of underlying attributes.

(cid:63) This paper merges and extends the results of two papers [30, 6] published in PKC 2010 and PKC 2011.

Related Work. Attribute-based encryption comes in two ﬂavors. In key-policy ABE schemes
(KP-ABE), attribute sets are used to annotate ciphertexts and private keys are associated with
access structures that specify which ciphertexts the user will be entitled to decrypt. Ciphertext-
policy ABE (CP-ABE) proceeds in the dual way, by assigning attribute sets to private keys and
letting senders specify an access policy that receivers’ attribute sets should comply with.

The ciphertext-policy scenario was ﬁrst studied in [7, 23]. The construction of Cheung and
Newport [23] only handles AND gates while the ﬁrst expressive construction [7] was only analyzed
in the generic group model. Goyal, Jain, Pandey and Sahai [29] gave a construction in the standard
model but its large parameters and key sizes make it impractical for reasonably expressive policies.
Eﬃcient and expressive realizations in the standard model were subsequently put forth by Waters
[42] and one of them was recently extended by Lewko et al. [33], and subsequently by Okamoto
and Takashima [41], into schemes providing adaptive security whereas all prior works on ABE were
limited to deal with selective adversaries [17, 18, 8] – who have to make up their mind about their
target before having seen public parameters – in their security analysis.

In both CP-ABE and KP-ABE schemes, expressivity requires to go beyond what monotonic
access structures can express. Ostrovsky, Sahai and Waters [36] considered access structures that
may contain negative attributes without blowing up the size of shares or ciphertexts. Their initial
construction was recently improved by Lewko, Sahai and Waters [32] who used techniques from
revocation systems (which can be seen as negative analogues of identity-based broadcast encryption)
to design the most eﬃcient non-monotonic KP-ABE to date.

Our Contributions. So far, the research community has mostly focused on the design of expres-
sive schemes – where access structures can implement as complex boolean formulas as possible –
without trying to minimize the size of ciphertexts. Indeed, most schemes [28, 36, 42, 33, 32] feature
linear-size ciphertexts in the maximal number of attributes that ciphertexts can be annotated with.
In the ciphertext-policy setting, Emura et al. suggested a scheme with short ciphertexts [27] but,
as in the Cheung-Newport realization [23], policies are restricted to a single AND gate.

This paper aims at devising ABE schemes with constant-size ciphertexts6 (regardless of the
number of underlying attributes) allowing for as expressive policies as possible. To this end, we
propose several tradeoﬀs in terms of eﬃciency and expressivity.

Our ﬁrst result is to design a CP-ABE system for threshold policies (namely, decryption works
if the ciphertext and the receiver’s private key have at least t attributes in common, where the
threshold t is speciﬁed by the sender) with constant-size ciphertexts and where the private key size
is linear in the number of attributes held by the user. The scheme belongs to the ciphertext-policy
family in that the sender has the ﬂexibility of choosing the threshold as he likes. The security is
proved against selective adversaries under a non-interactive assumption.

As a second contribution, we show that a certain class of identity-based broadcast encryption
(IBBE) schemes readily yields KP-ABE schemes with monotonic (though LSSS-realizable) access
structures via a generic transformation. The latter preserves the ciphertext size and guarantees
the resulting scheme to be selectively secure (as deﬁned in [17, 8]) as long as the underlying IBBE
system is itself selectively secure. At the expense of quadratic-size private keys (which comprise
O(t · n) elements, where n is the maximal number of ciphertext attributes and t is the maximal
number of leaf attributes in access trees), this transformation directly provides us with monotonic
KP-ABE schemes with O(1)-size ciphertexts.

6 As in the literature on broadcast encryption (see, e.g., [12]) where the list of receivers is not included in the
ciphertext, we do not count the description of ciphertext attributes as being part of the ciphertext. Indeed, many
ciphertexts may have to be encrypted under the same attribute set.

2

In a third step, we use a particular output of the aforementioned transformation to design a
scheme supporting non-monotonic access structures without sacriﬁcing the eﬃciency. In the result-
ing construction, the ciphertext overhead reduces to three group elements, no matter how many
attributes ciphertexts are associated with. As in the monotonic case, private keys are inﬂated by
a factor of n in comparison with [36, 32]. Nevertheless, these new schemes remain attractive for
applications where bandwidth is the primary concern. In mobile Internet connections for instance,
users are charged depending on the amount of transmitted messages; while in contrast, the storage
is becoming much cheaper nowadays even for a large amount, as evidently in many smart phones.
As an intermediate step towards the new non-monotonic KP-ABE scheme, we design a new
identity-based revocation (IBR) mechanism (as deﬁned by Lewko, Sahai and Waters [32]) with
O(1)-size ciphertexts and a similar structure to that of the monotonic KP-ABE schemes provided
by our general construction. This was necessary since prior IBR systems with short ciphertexts [5]
were not directly amenable to fulﬁll these requirements. We believe this new IBR realization to be
of independent interest since it performs noticeably better than previous schemes featuring short
ciphertexts [5] and still relies a natural (though “q-type”) intractability assumption.

The security of our schemes is proved against selective adversaries (that are not allowed to
choose their target attribute set adaptively) under a non-interactive assumption. We leave it as an
open problem to obtain ABE schemes with compact ciphertexts that can be proven secure against
adaptive adversaries (as in the work of Lewko et al. [33]).
Other Related Work. The aforementioned realizations all assume ABE schemes with a single
authority and we focus on this context as well. Extensions to the multi-authority scenario were
investigated in [20, 21] for a conjunctive setting and in [4] for a disjunctive setting. Besides the two
usual ﬂavors of ABE, another recently considered kind of ABE schemes [3], called dual-policy ABE,
mixes features from both KP-ABE and CP-ABE systems.

Organization. In the following, we ﬁrst review various primitives in Section 2. Our CP-ABE
scheme for threshold policies is described in Section 3. We describe our general construction of
monotonic KP-ABE in Section 4. The new revocation scheme is depicted in Section 5.1, whereas
the new non-monotonic ABE realization with compact ciphertexts is presented in Section 5.2. We
compare the eﬃciency of some non-monotonic KP-ABE schemes in Section 5.3. Some concluding
remarks and open problems are given in Section 6.

2 Background and Deﬁnitions

Notation. We will treat a vector as a column vector, unless stated otherwise. Namely, for any
vector (cid:126)α = (α1, . . . , αn)(cid:62) ∈ Zn
p , g(cid:126)α stands for the vector of group elements (gα1, . . . , gαn)(cid:62) ∈ Gn. For
(cid:126)a, (cid:126)z ∈ Zn
i=1 aizi. Given g(cid:126)a and (cid:126)z, (g(cid:126)a)(cid:126)z := g(cid:104)(cid:126)a,(cid:126)z(cid:105)
is computable without knowing (cid:126)a. We denote by In the identity matrix of size n. For a set U , we
deﬁne 2U = {S | S ⊆ U } and (cid:0) U
<k

p , we denote their inner product as (cid:104)(cid:126)a, (cid:126)z(cid:105) = (cid:126)a(cid:62)(cid:126)z = (cid:80)n

(cid:1) = {S | S ⊆ U, |S| < k} for k ≤ |U |.

2.1 Secret sharing schemes

In this section we recall the deﬁnitions of access structures and linear secret sharing schemes, as
deﬁned in [28].

Deﬁnition 1 (Access Structures). Consider a set of parties P = {P1, P2, . . . , Pn}. A collection
A ⊆ 2P is said to be monotone if, for all ω, ω(cid:48), if ω ∈ A and ω(cid:48) ⊆ ω, then ω ∈ A. An access structure

3

(resp., monotonic access structure) is a collection (resp., monotone collection) A ⊆ 2P \ {∅}. The
sets in A are called the authorized sets, and the sets not in A are called the unauthorized sets.

Threshold access structures are a speciﬁc case which appears very often in the cryptographic

literature.

Deﬁnition 2 (Threshold Access Structure). An access structure A is said to be a threshold
access structure if there exists some positive integer tA such that ω ∈ A if and only if |w| ≥ tA.

An important notion related to that of access structures in the notion of minimal sets in the

access structure.

Deﬁnition 3 (Minimal Set). Given some access structure A ⊆ 2P , ω ∈ A is a minimal set if
and only if any subset ω(cid:48) ⊂ ω is not authorized, that is, ω(cid:48) /∈ A.

Finally, we will need the notion of linear secret sharing schemes.

Deﬁnition 4 (Linear Secret Sharing Scheme). Let P be a set of parties. Let L be a (cid:96) × k
matrix with entries in Zp together with a one-to-one function π : {1, . . . , (cid:96)} → P which maps a
row to a party for labeling. Then Π = (L, π) is a linear secret sharing scheme (LSSS) in Zp for
the access structure A over a set of parties P if, for every set ω ⊂ P, the vector (1, 0, . . . , 0) is in
the Zp-linear span of the rows of L labeled by the elements of ω if and only if ω ∈ A. In this case,
Π = (L, π) consists of two eﬃcient algorithms:
Share(L,π): takes as input s ∈ Zp which is to be shared. It randomly chooses β2, . . . , βk

R← Zp and
let (cid:126)β = (s, β2, . . . , βk)(cid:62). It outputs L · (cid:126)β as the vector of (cid:96) shares. The share λi := (cid:104) (cid:126)Li, (cid:126)β(cid:105) belongs
to party π(i), where (cid:126)Li

is the ith row of L.

Recon(L,π): takes as input a set ω ∈ A. Let I = {i| π(i) ∈ S}. It outputs a set of constants

(cid:62)

{(i, µi)}i∈I such that (cid:80)

i∈I µi · λi = s.

An access structure A is said to be LSSS realizable if there exists a LSSS for A.

2.2 Syntax and Security Deﬁnition for Functional Encryption

We capture notions of KP-ABE, IBBE, IBR by providing a uniﬁed deﬁnition and security notion
for functional encryption7 here and then instantiating to these primitives in the next subsections.
Syntax. Let R : Σk × Σe → {0, 1} be a boolean function where Σk and Σe denote “key index”
and “ciphertext index” spaces. A functional encryption (FE) scheme for the relation R consists of
algorithms: Setup, KeyGen, Encrypt, Decrypt.

Setup(λ, des) → (mpk, msk): The setup algorithm takes as input a security parameter λ and a
scheme description des and outputs a master public key mpk and a master secret key msk.
KeyGen(msk, X) → SKX : The key generation algorithm takes in the master secret key msk and a

key index X ∈ Σk. It outputs a private key SKX .

Encrypt(mpk, M, Y ) → C: This algorithm takes as input a public key mpk, the message M, and a

ciphertext index Y ∈ Σe. It outputs a ciphertext C.

7 The term “functional encryption” was deﬁned in slightly diﬀerent manners in [33, 5, 41] before recently fully
formalized in [14]. Our deﬁnition of FE here and throughout the paper refers to the class of predicate encryption
with public index of [14].

4

Decrypt(mpk, SKX , X, C, Y ) → M or ⊥: The decryption algorithm takes in the public parameters
mpk, a private key SKX for the key index X and a ciphertext C for the ciphertext index Y . It
outputs the message M or a symbol ⊥ indicating that the ciphertext is not in a valid form.

Correctness mandates that, for all λ, all (mpk, msk) produced by Setup(λ, des), all X ∈ Σk, all

keys SKX returned by KeyGen(msk, X) and all Y ∈ Σe,

− If R(X, Y ) = 1, then Decrypt(mpk, Encrypt(mpk, M, Y ), SKX ) = M.
− If R(X, Y ) = 0, then Decrypt(mpk, Encrypt(mpk, M, Y ), SKX ) = ⊥.
Security Notion. We now give the standard security deﬁnition for FE schemes. Constructions
satisfying this security property are sometimes called payload hiding in the literature.

A stronger property, called attribute-hiding, guarantees that ciphertexts additionally hide their
underlying attributes Y and it will not be considered here. To date, this property has only been
obtained (e.g., [31]) for access policies that are less expressive than those considered in this paper.
We henceforth consider FE systems with public index (according to the terminology of [14]), where
ciphertext attributes Y are public.

Deﬁnition 5. A FE scheme for relation R is fully secure (or payload-hiding) if no probabilistic
polynomial time (PPT) adversary A has non-negligible advantage in this game:

Setup. The challenger runs (mpk, msk) ← Setup(λ, des) and gives mpk to A.
Phase 1. On polynomially-many occasions, the adversary A chooses a key index X and obtains a
private key SKX = Keygen(msk, X). Such queries can be adaptive in that each one may depend
on the information gathered so far.

Challenge. A chooses messages M0, M1 and a ciphertext index Y (cid:63) such that R(X, Y (cid:63)) = 0 for all
key indexes X that have been queried at step 2. Then, the challenger ﬂips a fair binary coin
σ ∈ {0, 1}, generates a ciphertext C(cid:63) = Encrypt(mpk, Mσ, Y (cid:63)), and hands it to the adversary.
Phase 2. A is allowed to make more key generation queries for any key index X such that

R(X, Y (cid:63)) = 0.

Guess. A outputs a bit σ(cid:48) ∈ {0, 1} and wins if σ(cid:48) = σ.
The advantage of the adversary A is measured by Adv(λ) := |Pr[σ(cid:48) = σ] − 1
is taken over all coin tosses.

2 | where the probability

A weaker notion called selective security [17, 8] can be deﬁned as in the above game with the
exception that the adversary A has to choose the challenge ciphertext index Y (cid:63) before the setup
phase but private key queries X1, . . . , Xq can still be adaptive. A dual notion called co-selective
security [5], in contrast, requires A to declare q key queries for key indexes X1, . . . , Xq before the
setup phase, but A can adaptively choose the target challenge ciphertext index Y (cid:63).

2.3 Ciphertext-Policy Attribute-Based Encryption

In a ciphertext-policy attribute-based encryption scheme, ciphertexts are associated with access
structures over the subsets of at most n attributes of the space of attributes, for some speciﬁed
n ∈ N. Decryption works only if the attribute set ω associated to a certain secret key is authorized
in the access structure A (i.e., ω ∈ A). We formally deﬁne it as an instance of FE as follows.

Deﬁnition 6 (CP-ABE). Let U be an attribute space. Given some n ∈ N, let AS be any collection
of access structures over U such that for any A ∈ AS, there exists some subset B ⊂ U with |B| ≤ n
and such that every minimal set ω of A satisﬁes that ω ⊂ B. A ciphertext-policy attribute-based

5

encryption (CP-ABE) for the collection AS is a functional encryption for RCP : 2U × AS → {0, 1}
deﬁned by RCP(ω, A) = 1 iﬀ ω ∈ A (for any ω ⊆ U and A ∈ AS). Furthermore, the description des
consists of the attribute universe U and the bound n, whereas ΣCP

k = 2U and ΣCP

e = AS.

Our construction is only for threshold access structures, i.e. when each access structure A in the
collection AS is of the threshold type, and admits also some weighted threshold access structures,
as we discuss in subsection 3.4.

2.4 Key-Policy Attribute-Based Encryption

Compared with its ciphertext-policy counterpart, in a key-policy attribute-based encryption scheme,
access structures and attributes play a dual role. In this case, ciphertexts are associated with a set
of attributes ω and private keys correspond to access structures A. Decryption is also only possible
when the attribute set ω is authorized in the access structure A. The formal deﬁnition as an instance
of FE is the following.

Deﬁnition 7 (KP-ABE). Let U be an attribute space. Let n ∈ N be a bound on the number of
attributes per ciphertext. A key-policy attribute-based encryption (KP-ABE) for a collection AS
of access structures over U is a functional encryption for RKP : AS × (cid:0) U
(cid:1) → {0, 1} deﬁned by
<n
RKP(A, ω) = 1 iﬀ ω ∈ A (for ω ⊆ U such that |ω| < n, and A ∈ AS). Furthermore, the description
des consists of the attribute universe U and the bound n, whereas ΣKP

(cid:1).

k = AS and ΣKP

e = (cid:0) U

<n

Deﬁnition 7 conforms with the original deﬁnition of KP-ABE, as in [28, 36, 32, 33, 14]. There
is another variant of KP-ABE recently used in [41], that we call KP-ABE with labeling. We re-
formalize it in Appendix A, for the purpose of comparison in Table 2. We remark that normal
KP-ABE implies KP-ABE with labeling.

We note that chosen-ciphertext secure versions of our proposed KP-ABE schemes in this paper

can be obtained from recent generic results [43].

2.5 Identity-Based Broadcast Encryption and Revocation Scheme

An ID-based broadcast encryption, as formalized in [1], allows a sender to encrypt a message to a
set of identities, say S = {ID1, . . . , IDq}, where q < n for some a-priori ﬁxed bound n ∈ N, so that
a user who possesses a key for ID ∈ S can decrypt. In contrast, an ID-based revocation scheme [32]
allows a sender to specify a revoked set S so that only a user with ID (cid:54)∈ S can decrypt.

Deﬁnition 8. Let I be an identity space. An ID-based broadcast encryption scheme (IBBE) with
the maximal bound n for the number of receivers per ciphertext is a functional encryption for
RIBBE : I × (cid:0) I
<n

(cid:1) → {0, 1} deﬁned by RIBBE(ID, S) = 1 iﬀ ID ∈ S.

Deﬁnition 9. Let I be an identity space. An ID-based revocation (IBR) with the maximal bound n
for the number of revoked users per ciphertext is a functional encryption for RIBR : I ×(cid:0) I
(cid:1) → {0, 1}
<n
deﬁned by RIBR(ID, S) = 1 iﬀ ID (cid:54)∈ S.

Remark 1. Although selective and co-selective security are incomparable in general, we remark
that, in IBR schemes, co-selective security implies selective security. To see why, we ﬁrst recall
that selective security for IBR requires the adversary A to declare the target revoked set S(cid:63) before
seeing the public key mpk. Here, phase 1 can be simpliﬁed by letting the challenger hand over all
the private keys for identities in S(cid:63) at once (along with mpk). On the other hand, co-selective IBR

6

security requires A to declare the set ˜S of identities that will be queried for private key generation
before seeing mpk whereas the target revocation set S(cid:63) does not have to be fully determined before
the challenge phase. At the same time as mpk, the challenger then reveals all keys for identities in
˜S at once. Later, the adversary can choose any S(cid:63) ⊆ ˜S in the challenge phase. Selective security
corresponds to the special case where S(cid:63) = ˜S.

2.6 Bilinear Maps and Complexity Assumptions
We use groups (G, GT ) of prime order p with an eﬃciently computable mapping e : G × G → GT
s.t. e(ga, hb) = e(g, h)ab for any (g, h) ∈ G × G, a, b ∈ Z and e(g, h) (cid:54)= 1GT whenever g, h (cid:54)= 1G.

The Decision Bilinear Diﬃe-Hellman Exponent Problem. We rely on the DBDHE as-
sumption introduced in [12]. This assumption is shown to hold in the generic group model [9]. In
addition, it is non-interactive and falsiﬁable [34].

Deﬁnition 10. In (G, GT ), the q-Decision Bilinear Diﬃe-Hellman Exponent (q-DBDHE)
problem is, given a tuple (g, gγ, g(γ2), . . . , g(γq), g(γq+2), . . . , g(γ2q), h, T ) where γ R← Zp, g, h R← G and
T ∈R GT , to decide if T = e(g, h)(γq+1) or if T is a random element of GT . The advantage of a
distinguisher B is measured by the distance

Advq-DBDHE
G,GT

(λ) = (cid:12)

(cid:12)Pr[B(g, gγ, . . . , g(γq), g(γq+2), . . . , g(γ2q), h, e(g, h)(γq+1)) = 1|α R← Zp, h R← G]
− Pr[B(g, gγ, . . . , g(γq), g(γq+2), . . . , g(γ2q), h, T ) = 1|α R← Zp, h R← G, T R← GT ](cid:12)
(cid:12)

where probabilities are taken over the random choice of g, h, γ, T and the distinguisher B’s coins.

The Augmented Multi-Sequence of Exponents Diﬃe-Hellman Problem. The security of
our ﬁrst scheme relies on the hardness of a problem that we call the augmented multi-sequence of
exponents decisional Diﬃe-Hellman problem, which is a slight modiﬁcation of the multi-sequence
of exponents decisional Diﬃe-Hellman problem considered in [26]. The generic complexity of these
two problems is covered by the analysis in [9], because the problems ﬁt their general Diﬃe-Hellman
exponent problem framework.

Let ˜(cid:96), ˜m, ˜t be three integers. In bilinear groups (G, GT ), the (˜(cid:96), ˜m, ˜t)-augmented multi-sequence

of exponents decisional Diﬃe-Hellman problem ((˜(cid:96), ˜m, ˜t)-aMSE-DDH) is as follows:
Input: the vector −→x ˜(cid:96)+ ˜m = (x1, . . . , x˜(cid:96)+ ˜m) whose components are pairwise distinct elements of Z(cid:63)
which deﬁne the polynomials

p

f (X) =

˜(cid:96)
(cid:89)

(X + xi)

i=1

and

g(X) =

˜(cid:96)+ ˜m
(cid:89)

(X + xi),

i=˜(cid:96)+1

the values






,

0

0

0 , . . . , gγ ˜(cid:96)+˜t−2
g0, gγ
0 , . . . , gβγ ˜(cid:96)+˜t−2
gβγ
,
0 , . . . , gαγ ˜(cid:96)+˜t
0 , gαγ
gα
0 , . . . , hγ ˜m−2
h0, hγ
,
0 , . . . , hβγ ˜m−1
hβ
0 , hβγ
0 , . . . , hαγ2( ˜m−˜t)+3
0 , hαγ
hα

0

0

0

0

,

,

gκ·γ·f (γ)
0

, (l.1)

hκ·g(γ)
0

(l.2)

(l.3)
(l.4)
(l.5)

(l.6)

7

where κ, α, γ, β are unknown random elements of Z(cid:63)

p, and ﬁnally an element T ∈ GT .

Output: a bit b.

The problem is correctly solved if the output is b = 1 when T = e(g0, h0)κ·f (γ) or if the output
is b = 0 when T is a random value from GT . In other words, the goal is to distinguish if T is a
random value or if it is equal to e(g0, h0)κ·f (γ).

More formally, let us denote by real the event that T is indeed equal to T = e(g0, h0)κ·f (γ), by
random the event that T is a random element from GT and by I(−→x ˜(cid:96)+ ˜m, κ, α, γ, β, T ) the input of
the problem. Then, we deﬁne the advantage of an algorithm B in solving the (˜(cid:96), ˜m, ˜t)-aMSE-DDH
problem as

Adv(˜(cid:96), ˜m,˜t)-aMSE-DDH

B

(λ) =

(cid:12)
(cid:12) Pr (cid:2)B(I(−→x ˜(cid:96)+ ˜m, κ, α, γ, β, T )) = 1(cid:12)
(cid:12)
− Pr (cid:2)B(I(−→x ˜(cid:96)+ ˜m, κ, α, γ, β, T )) = 1(cid:12)

(cid:12)real(cid:3)
(cid:12)random(cid:3) (cid:12)
(cid:12)
(cid:12)

where the probability is taken over all random choices and over the random coins of B.

The only diﬀerence with the multi-sequence of exponents decisional Diﬃe-Hellman problem
from [26] is the presence in the input of two additional lines (l.2) and (l.5). The generic hardness of
this problem is a consequence of Theorem A.2 from [9]. It is stated in the next proposition whose
proof follows (almost exactly) that of Corollary 3 in [26].

Proposition 1. For any probabilistic algorithm B making at most qG queries to the the oracle
that computes the group operations (in groups G, GT of order p) and the bilinear map e(·, ·), its
advantage in solving the aMSE-DDH problem satisﬁes

Adv(˜(cid:96), ˜m,˜t)-aMSE-DDH

B

(λ) ≤

(qG + 2s + 2)2 · d
2p

where s = 4 ˜m + 3˜(cid:96) + ˜t + 3 and d = max{2(˜(cid:96) + 2), 2( ˜m + 2), 4( ˜m − ˜t) + 10}.

3 A CP-ABE Scheme with Short Ciphertexts for Threshold Policies

This section is dedicated to the presentation of our ciphertext-policy attribute-based encryption
scheme, which works for threshold decryption policies.

In the decryption process, we will use the algorithm Aggregate of [25, 26]. Given a list of values
r
γ+xi , xi}1≤i≤n, where r, γ ∈ (Zp)(cid:63) are unknown and xi (cid:54)= xj if i (cid:54)= j, the algorithm computes the

{g
value

Aggregate({g

r

γ+xi , xi}1≤i≤n) = g

(cid:81)n

i=1

r
(γ+xi) .

using O(n2) exponentiations.

Although the algorithm Aggregate of [25, 26] is given for elements in GT , it is immediate to see
that it works in any group of prime order. Running Aggregate for elements in G results in our case
in a more eﬃcient decryption algorithm.

Concretely, the algorithm proceeds by deﬁning Λ0,η = gr/(γ+xη) for each η ∈ {1, . . . , n} and

observing that, if we deﬁne

Λj,η = g

r
(γ+xη )·(cid:81)j

i=1

(γ+xi)

with

1 ≤ j < η ≤ n,

8

these values satisfy the recursion formula

Λj,η =

(cid:16) Λj−1,j
Λj−1,η

(cid:17)1/(xη−xj )

.

(1)

Therefore, as long as elements x1, . . . , xn are pairwise distinct, (1) allows sequentially computing
Λj,η for j = 1 to n − 1 and η = j + 1 to n in order to ﬁnally obtain Λn−1,n = g

r
(γ+xi) .

i=1

(cid:81)n

3.1 Description

(cid:73) Setup(λ, U, n): the trusted setup algorithm chooses a suitable encoding τ sending each of the m
attributes at ∈ U onto a (diﬀerent) element τ (at) = x ∈ (Zp)(cid:63). It also chooses groups (G, GT ) of
prime order p > 2λ with a bilinear map e : G × G → GT and generators g, h R← G. Then, it chooses
a set D = {d1, . . . , dn−1} consisting of n − 1 pairwise diﬀerent elements of (Zp)(cid:63), which must also
be diﬀerent to the values x = τ (at), for all at ∈ U . For any integer i lower or equal to n − 1, we
denote as Di the set {d1, . . . , di}. Next, the algorithm picks at random α, γ ∈ Z(cid:63)
p and sets u = gαγ
and v = e(gα, h). The master secret key is then msk = (g, α, γ) and the public parameters are
hαγi(cid:111)
(cid:110)

U, n, u, v,

mpk =

, D, τ

(cid:16)

(cid:17)

.

i=0,...,2n−1

(cid:73) Keygen(msk, ω): to generate a key for the attribute set ω ⊂ U , pick r, z R← Z∗
private key

p and compute the

skω =

(cid:16) (cid:110)
g

r
γ+τ (at)

(cid:111)

hrγi(cid:111)
(cid:110)

,

r−z
γ , z

, h

(cid:17)

.

at∈ω

i=0,...,n−2

(cid:73) Encrypt(mpk, S, t, M): given a subset S ⊂ U with s = |S| attributes, s ≤ n, a threshold t satisfying
1 ≤ t ≤ s, and a message M ∈ GT , the sender picks at random κ ∈ Z(cid:63)

p and computes






C1 = u−κ,

κ·α· (cid:81)
at∈S

(γ+τ (at))

C2 = h
K = vκ = e(gα, h)κ.

(cid:81)
d∈Dn+t−1−s

(γ+d)

,

The value C2 is computed from the set {hαγi}i=0,...,2n−1 that can be found in the public parameters.
The ciphertext is then C = (C1, C2, C3), where C3 = K · M.
(cid:73) Decrypt(mpk, skω, ω, C, (S, t)): given C = (C1, C2, C3) ∈ G2 ×GT , any user with a set of attributes
ω such that |ω ∩ S| ≥ t can use the secret key skω to decrypt the ciphertext, as follows. Let ωS be
any subset of ω ∩ S with |ωS| = t. The user computes, from all at ∈ ωS, the value

Aggregate({g

r

γ+τ (at) , τ (at)}at∈ωS ) = g

(cid:81)

at∈ωS

r

(γ+τ (at)) .

With the output of the algorithm Aggregate, the decryption algorithm also computes

χ = e(g

(cid:81)

at∈ωS

r

κ·α·r· (cid:81)

(γ+τ (at))

(γ+τ (at)) , C2) = e(g, h)

at∈S\ωS

(cid:81)
d∈Dn+t−1−s

(γ+d)

.

For simplicity, let τ (d) = d for all d ∈ D and deﬁne P(ωS ,S)(γ) as

P(ωS ,S)(γ) =

1
γ





(cid:89)

(γ + τ (y)) −

(cid:89)



τ (y)

.

y∈(S∪Dn+t−1−s)\ωS

y∈(S∪Dn+t−1−s)\ωS

9

The crucial point is that, since |ωS| ≥ t, the degree of the polynomial P(ωS ,S)(X) is lower or equal
to n − 2. Therefore, from the values included in skω, the user can compute hrP(ωS ,S)(γ).
After that, the user calculates

e(C1, hrP(ωS ,S)(γ)) · χ = e(g, h)κ·α·r·(cid:81)

y∈(S∪Dn+t−1−s)\ωS

τ (y)

and

e(C1, h

r−z

γ ) = e(g, h)−κ·α·r · e(g, h)κ·α·z

From Equation (2), the decryption algorithm obtains

e(g, h)κ·α·r =

(cid:16)

e(C1, hrP(ωS ,S)(γ)) · χ

(cid:17)1/ (cid:81)

y∈(S∪Dn+t−1−s)\ωS

τ (y)

(2)

(3)

and multiplies this value in Equation (3). The result of this multiplication leads to e(g, h)κ·α·z. This
value is raised to z−1 to obtain K = e(g, h)κ·α. Finally, the plaintext is recovered by computing
M = C3/K.

3.2 Consistency Checking and Eﬃciency Considerations

It is not hard to prove that the new ABE scheme satisfy the correctness property: if all the protocols
are correctly executed, and if |ω ∩ S| ≥ t, then skω allows recovering plaintexts that have been
encrypted for the pair (S, t).

It is worth noting that, by adding gα to the public parameters (this modiﬁcation does not
aﬀect the security proof that we present in the next section), the users can check the consistency
of the secret key they receive from the master entity. To do so, they must verify that, for all their
attributes at ∈ ω,

(cid:16)

r

γ+τ (at) , hαγ · (hα)τ (at)(cid:17)

g

e

= e (gα, hr)

and then that, for i = 1, . . . , n − 2,

(cid:16)

gα, hrγi(cid:17)

e

(cid:16)

u, hrγi−1(cid:17)

= e

Finally, they have to check that e(u, h

r−z

γ ) = e (gα, hr) /vz.

In terms of eﬃciency, the main contribution of this new scheme is the constant size of the
ciphertext, which consists of two elements of G and one element of GT . Encryption requires no
pairing computations, but n + t + 1 exponentiations. The decryption process requires 3 pairing
evaluations and O(t2 + n) exponentiations. The size of the secret key is linear in the number of
attributes, as in all existing ABE schemes.

3.3 Security

We are going to prove that our scheme is selectively secure, assuming that the aMSE-DDH problem
is hard to solve.

Theorem 1. Let λ be an integer. For any adversary A against the selective security of our CP-
ABE scheme, for a universe U of m attributes and maximal size n ≥ | ˜S| for any decryption policy
( ˜S, ˜t), there exists a solver B of the (˜(cid:96), ˜m, ˜t)-aMSE-DDH problem such that

AdvaMSE-DDH

B

(λ) ≥

1
n2 · AdvABE-sCPA

A

(λ).

10

Proof. We are going to construct an algorithm B that uses the adversary A as a black-box and that
solves an instance of the aMSE-DDH problem. The main trick in the proof will be to use the input
of the aMSE-DDH problem to compute evaluations of some polynomials in γ “in the exponent”.

B chooses values m, n for the size of the universe of attributes U = {at1, . . . , atm} and for the
upper bond on the size of allowed decryption policies. After that, B chooses at random two integers
s, t such that 1 ≤ t ≤ s ≤ n. Then, B asks for an instance of the (˜(cid:96), ˜m, ˜t)-aMSE-DDH problem,
where ˜(cid:96) = m − s, ˜m = n + t − 1 and ˜t = t + 1.

Let I(−→x m+n+t−1−s, κ, α, γ, β, T ) be the instance of the problem received by B. Now, B initializes
the adversary A against the selective security of the CP-ABE scheme. The adversary A chooses a
set S ⊂ U of cardinal s(cid:48) that he wants to attack, and a threshold t(cid:48) such that 1 ≤ t(cid:48) ≤ s(cid:48) ≤ n. If
(s(cid:48), t(cid:48)) (cid:54)= (s, t), then B aborts and outputs a random bit as the answer to the aMSE-DDH problem.
Otherwise (that is, if s(cid:48) = s and t(cid:48) = t, which happens with probability at least 1/n2), the solver

B goes on with the simulation of the environment of adversary A.

Without loss of generality, we assume S = {atm−s+1, . . . , atm} ⊂ U . From now on, we will

denote by ωS the subset ω ∩ S, for any subset of attributes ω.

Simulation of the setup phase. Algorithm B deﬁnes the encoding of the attributes as τ (ati) = xi
for i = 1, . . . , m. Observe that the encodings of the ﬁrst m − s elements are the opposite of the
roots of f (X), and the encodings of the attributes in S are the opposite of some roots of g(X).

The values corresponding to “dummy” attributes D = {d1, . . . , dn−1} are deﬁned as dj = xm+j
if j = 1, . . . , n + t − 1 − s. For j = n + t − s, . . . , n − 1, the dj’s are picked uniformly at random in
Z(cid:63)

p until they are distinct from {x1, . . . , xm+n+t−1−s, dn+t−s, . . . , dj−1}.

0

Our algorithm B deﬁnes g := gf (γ)

. Note that B can compute g with the elements of line (l.1)
of its input, since f is a polynomial of degree ˜(cid:96). To complete the setup phase, B sets h = h0 and
computes
– u = gαγ = gα·γ·f (γ)

with line (l.3) of its input, which is possible since Xf (X) is a polynomial of
degree ˜(cid:96) + 1. Indeed, α · γ · f (γ) is a linear combination of {αγ, . . . , αγ ˜(cid:96)+1} and the coeﬃcients
of this linear combination are known to B, so the value u can be computed from line (l.3).

0

– v = e(g, h)α = e(gf (γ)α

. Note that the value gα could be computed
0
by B and added to the public parameters, in case the veriﬁcation of the consistency of the secret
keys is desired for the scheme.

, h0) with line (l.3) for gf (γ)α

0

Algorithm B can compute the values {hαγi}i=0,...,2n−1 from line (l.6) of its input. Eventually, B
provides A with the resulting master public key

(cid:16)

mpk =

U, n, u, v, {hαγi

}i=0,...,2n−1, D, τ

(cid:17)

.

Simulation of key extraction queries. Whenever the adversary A makes a key extraction query
for a subset of attributes ω ⊂ U satisfying that 0 ≤ |ωS| ≤ t − 1, the algorithm B must produce a
tuple of the form

skω =

(cid:16) (cid:110)
g

r
γ+τ (at)

(cid:111)

(cid:110)
hrγi(cid:111)

,

r−z
γ , z

, h

(cid:17)

,

at∈ω

i=0,...,n−2

for some random values r, z ∈ Z(cid:63)
deﬁnes r = (β · yω · γ + z) · Qω(γ), where yω is randomly picked in Z(cid:63)
is deﬁned as Qω(γ) = 1 when |ωS| = 0, or Qω(X) = λω · (cid:81)
at∈ωS
λω = ((cid:81)

p. To do so, B chooses z ∈ Z(cid:63)

τ (at))−1.

at∈ωS

p uniformly at random and implicitly
p, and the polynomial Qω(X)
(X + τ (at)) otherwise, in which case

The rest of elements (other than z) which form skω are then computed as follows:

11

– For any at ∈ ωS, B deﬁnes

Qat(γ) = Qω(γ)/(γ + τ (at)) = λω ·

(cid:89)

(γ + τ ( ˜at)).

˜at∈ωS , ˜at(cid:54)=at

r

0

γ+τ (at) = gf (γ)·β·yω·γ·Qat(γ)

Then g
. The ﬁrst factor of the product (whose exponent is
a polynomial in γ of degree at most (m − s) + 1 + t − 2) can be computed from line (l.2), whereas
the second factor (whose exponent is a polynomial in γ of degree at most (m − s) + t − 2) can
be computed from line (l.1).

·gz·f (γ)·Qat(γ)

0

– For any attribute at ∈ ω\ωS, B deﬁnes the polynomial fat(X) = f (X)/(X +τ (at)) and considers
. Again, the ﬁrst factor of this product

the product g
0
can be computed from line (l.2), and the second factor can be computed from line (l.1).

γ+τ (at) = gfat(γ)·β·yω·γ·Qω(γ)

· gz·fat(γ)·Qω(γ)

0

r

– The values

(cid:110)
hrγi(cid:111)

i=0,...,n−2

can be computed from line (l.4) and (l.5), since

hrγi

= hQω(γ)·β·yω·γi+1

· hz·Qω(γ)·γi

.

r−z

z·Qω (γ)−z
γ

– Finally, B has to compute h

. The ﬁrst factor of the product can
be computed from line (l.5) and the second factor can be computed from line (l.4), since by
deﬁnition of λω, Qω(X) is a polynomial with independent term equal to 1 and thus zQω(γ)−z
is
a linear combination of {1, γ, . . . , γt−2}.

γ = hQω(γ)·β·yω · h

γ

Note that Qω(γ) (cid:54)= 0 (otherwise γ = τ (at) for some at ∈ ωS and γ is public), in which case it
is not hard to see that r is uniformly distributed in Zp. If the choice of yω leads to r = 0 (which
occurs only with negligible probability anyhow), it suﬃces to pick a diﬀerent value for yω. That is,
in the simulation r is uniformly distributed in Z(cid:63)
p.

Challenge. Once A sends to B the two messages M0 and M1, B ﬂips a coin σ R← {0, 1} and sets
C(cid:63)
3 = T · Mσ. To simulate the rest of the challenge ciphertext, B implicitly deﬁnes the randomness
for the encryption as κ(cid:48) = κ/α, and sets C(cid:63)
(given in line (l.4) of the aMSE-DDH input).
(cid:16)
To complete the generation of the challenge ciphertext, B computes C(cid:63)
of the input, which is equal to u−κ(cid:48).

2 = hκ·g(γ)

gκ·γf (γ)
0

from (l.1)

1 =

(cid:17)−1

0

After the challenge step A may make other key extraction queries, which are answered as before.

Guess. Finally, A outputs a bit σ(cid:48). If σ(cid:48) = σ, B answers 1 as the solution to the given instance of
the aMSE-DDH problem, meaning that T = e(g0, h0)κ·f (γ). Otherwise, B answers 0, meaning that
T is a random element.

We now have to analyze the advantage of the distinguisher B. If B’s guess of the values s and t

was always correct, then we would have:

AdvaMSE-DDH

B

(λ) =

=

(cid:12)
(cid:12) Pr (cid:2)B(I(−→x ˜(cid:96)+ ˜m, κ, α, γ, β, T )) = 1(cid:12)
(cid:12)
Pr (cid:2)B(I(−→x ˜(cid:96)+ ˜m, κ, α, γ, β, T )) = 1(cid:12)
(cid:12)real(cid:3) − Pr (cid:2)σ = σ(cid:48)(cid:12)

(cid:12)real(cid:3) −
(cid:12)random(cid:3) (cid:12)
(cid:12)
(cid:12)
(cid:12)random(cid:3) (cid:12)
(cid:12)
(cid:12).

(cid:12)
(cid:12) Pr (cid:2)σ = σ(cid:48)(cid:12)
(cid:12)

When real occurs, A is playing a real attack and we have | Pr (cid:2)σ = σ(cid:48)(cid:12)

(cid:12)real(cid:3)−1/2| = AdvIND-sCPA
During the random event, A’s view is completely independent of the bit σ ∈ {0, 1}, so that we have

A,Π

(λ).

12

Pr[σ = σ(cid:48)|random] = 1/2. Combining these arguments with the fact that B’s guess of the values s
and t is actually correct with some probability at least 1/n2, we obtain

AdvaMSE-DDH

B

(λ) ≥

1
n2 · AdvABE-sCPA

A,Π

(λ).

(cid:117)(cid:116)

3.4 More General Decryption Policies

Although we have considered in this paper the special case of threshold decryption policies, attribute-
based encryption schemes can be deﬁned for general decryption policies. Such a policy is determined
by a monotone increasing family A ⊂ 2U of subsets of attributes, in U = {at1, . . . , atm}. This family
(or access structure) is chosen by the sender at the time of encryption, in such a way that only
users whose subset of attributes ω belong to A can decrypt. Even if many users collude, each of
them having a subset of attributes out of A, the encryption scheme must remain secure.

The threshold ABE scheme that we have described and analyzed in this paper is inspired
on the dynamic threshold identity-based encryption scheme of [26]. It is claimed in [26] that the
threshold scheme there can be extended to admit “all the classical cases” of more general access
structures. However, this is not completely true, because their extension only applies to a sub
family of access structures, weighted threshold ones. A family A ⊂ 2U is a weighted threshold
access structure if there exist a threshold t and an assignment of weights wt : U → Z+ such that
ω ∈ A ⇐⇒ (cid:80)
at∈ω wt(at) ≥ t. Of course, there are many access structures which are not weighted
threshold, for example A = {{at1, at2}, {at2, at3}, {at3, at4}} in the set U = {at1, at2, at3, at4}.

The same extension proposed in [26] works for our threshold ABE scheme. Let K be an upper
bound for wt(at), for all at ∈ U and for all possible assignments of weights that realize weighted
threshold decryption policies. During the setup of the ABE scheme, the new universe of attributes
will be U (cid:48) = {at1||1, at1||2, . . . , at1||K, . . . , atm||1, . . . , atm||K}. During the secret key request phase,
if an attribute at belongs to the requested subset ω ⊂ U , the secret key skω will contain the elements
g

γ+τ (at(j)) corresponding to at(j) = at||j, for all j = 1, . . . , K.

r

Later, suppose a sender wants to encrypt a message for a weighted threshold decryption policy
A, deﬁned on a subset of attributes S = {at1, . . . , ats} (without loss of generality). Let t and
wt : S → Z+ be the threshold and assignment of weights that realize A. The sender can use the
threshold ABE encryption routine described in Section 3.1, with threshold t, but applied to the
set of attributes S(cid:48) = {at1||1, . . . , at1||wt(at1), . . . , ats||1, . . . , ats||wt(ats)}. In this way, if a user
holds a subset of attributes ω ∈ A, he will have wt(at) valid elements in his secret key, for each
attribute at ∈ ω. In total, he will have (cid:80)
at∈ω wt(at) ≥ t valid elements, so he will be able to run
the decryption routine of the threshold ABE scheme and decrypt the ciphertext.

The security analysis can be extended to this more general case, as well. Therefore, we can
conclude that our ABE scheme with constant size ciphertexts also admits weighted threshold de-
cryption policies.

3.5 Delegation of Secret Keys and Security under Chosen Ciphertext Attacks

Our attribute-based encryption scheme admits delegation of secret keys: from a valid secret key
(cid:17)
skω =
it is possible to compute a valid secret key skω(cid:48)
,
for any subset ω(cid:48) ⊂ ω, as follows: take ρ ∈ Z(cid:63)

hrγi(cid:111)
(cid:110)

r−z
γ , z

(cid:16) (cid:110)
g

i=0,...,n−2

r
γ+τ (at)

at∈ω

, h

(cid:111)

skω(cid:48) =

(cid:16) (cid:110)(cid:16)
g

r
γ+τ (at)

(cid:17)ρ(cid:111)

at∈ω(cid:48)

,

p at random and compute
(cid:110)(cid:16)

(cid:16)

hrγi(cid:17)ρ(cid:111)

r−z
γ

(cid:17)ρ

(cid:17)

, z · ρ

.

,

h

i=0,...,n−2

13

Our ABE scheme can be therefore viewed as a hierarchical ABE scheme with the natural
hierarchy: a user holding attributes ω is over a user holding attributes ω(cid:48), if ω(cid:48) ⊂ ω. Then, the
techniques developed in [18] can be applied to transform our hierarchical ABE scheme, which
enjoys selective security under chosen plaintext attacks, into an ABE scheme which enjoys selective
security under chosen ciphertext attacks, in the standard model. The price to pay is an increase in
the size of the secret keys skω, that must contain 2l additional elements, where l is the bit-length
of the veriﬁcation keys of a (one-time) signature scheme that is used in the transformation. The
size of the ciphertexts remains constant.

4 KP-ABE Constructions with Short Ciphertexts for Monotonic

LSSS-Realizable Access Structures

In this section, our goal is to construct monotonic KP-ABE systems with short ciphertexts for any
LSSS-realizable access structure. We do so by showing a general transformation that automatically
turns any IBBE scheme ﬁtting a certain template into a KP-ABE in the selective security model.
In spirit, the construction is somewhat similar to the one described by Boyen [15], which trans-
forms IBE systems in the exponent-inversion framework (e.g., [37]) into ABE primitives. The ap-
proach of [15] takes advantage of certain linearity properties in a family of IBE schemes. Our
approach also exploits some linearity properties, albeit instead of IBE, we use IBBE as the under-
lying primitive. In contrast to [15], our transformation preserves the ciphertext size, so that using
IBBE schemes with short ciphertexts yields KP-ABE constructions with the same ciphertext size.

4.1 Linear ID-based Broadcast Encryption Template

We deﬁne a template that IBBE schemes should comply with in order to give rise to (selectively
secure) KP-ABE schemes. We call this a linear IBBE template. Let (G, GT ) be underlying bilinear
groups of order p. A linear IBBE scheme is determined by parameters n, n1, n2 ∈ N, an eﬃciently
samplable family F of vectors (f1, f2, F ) of functions, and a function D, of which the latter two are
speciﬁed by

F ⊂ (cid:8)(f1, f2, F ) | f1 : Z∗
D : Gn1+2 × I × G≤n2+1 × (cid:0) I
<n

p → G, f2 : Z∗
(cid:1) → GT ,

p → Gn1, F : (Z∗

p)≤n−1 → G≤n2(cid:9),

with requirements speciﬁed below. We assume w.l.o.g. that identities are encoded as elements of
Z∗
p (otherwise, they can always be hashed modulo p) and the linear IBBE template is as follows.

(cid:73) Setup(λ, n): Given a security parameter λ ∈ N and a strict upper bound n ∈ N on the number
of identities per ciphertext, the algorithm selects bilinear groups (G, GT ) of prime order p and a
generator g R← G. It computes e(g, g)α for a random α R← Z∗
p and chooses functions (f1, f2, F ) R← F.
The master secret key consists of msk := gα while the public key is

mpk := (cid:0)g, e(g, g)α, f1, f2, F, n, n1, n2

(cid:1).

(cid:73) Keygen(msk, ID): It picks r R← Z∗

p and computes

SKID = (d1, d2, d3) = (cid:0)gα · f1(ID)r, gr, f2(ID)r(cid:1) ∈ Gn1+2.

14

(cid:73) Encrypt(mpk, M, S): It parses S as S = {ID1, . . . , IDq}, where q < n. To encrypt M ∈ GT , it
chooses a random exponent s R← Z∗

p and computes the ciphertext as

C = (C0, C1, C2) =

(cid:16)

M · e(g, g)α·s, gs, F (ID1, . . . , IDq)s(cid:17)

.

(cid:73) Decrypt(mpk, SKID, ID, C, S): It parses SKID as (d1, d2, d3) ∈ Gn1+2 and the ciphertext C as
(C0, C1, C2) ∈ GT × Gn2+1. Then, it runs

D(cid:0)(d1, d2, d3), ID, (C1, C2), S(cid:1) → e(g, g)α·s,

and obtains M = C0/e(g, g)α·s.

Moreover, for all (f1, f2, F ) ∈ F, the two following properties must hold.

1. Correctness. For all α, r, s ∈ Z∗

p, ID ∈ I, S = {ID1, . . . , IDq} ∈ (cid:0) I
(cid:16)(cid:0)gαf1(ID)r, gr, f2(ID)r(cid:1), ID, (gs, F (ID1, . . . , IDq)s), S

<n

(cid:1) and ID ∈ S, we have
(cid:17)

= e(g, g)α·s.

D

2. Linearity. For all γ ∈ Z∗
(C1, C2) ∈ G≤n2+1, we have

p, ID ∈ I, S ∈ (cid:0) I

<n

(cid:1), ID ∈ S, all keys (d1, d2, d3) ∈ Gn1+2 and all

(cid:16)

D

(d1, d2, d3)γ, ID, (C1, C2), S

(cid:17)

(cid:16)

= D

(d1, d2, d3), ID, (C1, C2), S

(cid:17)γ

.

(4)

4.2 Generic Conversion from Linear IBBE to KP-ABE
Let ΠIBBE = (Setup(cid:48), Keygen(cid:48), Encrypt(cid:48), Decrypt(cid:48)) be a linear IBBE system. We construct a KP-ABE
scheme from ΠIBBE as follows.

(cid:73) Setup(λ, n): It simply outputs Setup(cid:48)(λ, n) → (msk, mpk).
(cid:73) Keygen(msk, (L, π)): The algorithm computes a private key for an access structure that is as-
sociated with LSSS scheme (L, π) as follows. Let L be (cid:96) × k matrix. First, it generates shares of
1 with the LSSS (L, π). Namely, it chooses a vector (cid:126)β = (β1, β2, . . . , βk)(cid:62) R← (Zp)k subject to the
constraint β1 = 1. Then for each i = 1 to (cid:96), it calculates λi = (cid:104) (cid:126)Li, (cid:126)β(cid:105), picks r(cid:48) R← Zp and sets Di as
follows.

Keygen(cid:48)(msk, π(i)) → (di,1, di,2, di,3),
Di = (d(cid:48)
= (cid:0)dλi

i,1, d(cid:48)
i,2, d(cid:48)
i,3)
i,1 · f1(π(i))r(cid:48)

, dλi

i,2 · gr(cid:48)

, dλi

i,3 · f2(π(i))r(cid:48)(cid:1).

It then outputs the private key as sk(L,π) = {Di}i=1,...,(cid:96).
(cid:73) Encrypt(mpk, M, ω): It simply outputs Encrypt(cid:48)(mpk, M, ω) → (C0, C1, C2).
(cid:73) Decrypt(mpk, sk(L,π), (L, π), C, ω): Assume ﬁrst that the policy (L, π) is satisﬁed by the attribute
set ω, so that decryption is possible. Let I = {i| π(i) ∈ ω}. It calculates the reconstruction
constants {(i, µi)}i∈I = Recon(L,π)(ω). It parses C as (C0, C1, C2) and sk(L,π) as {Di}i=1,...,(cid:96) where
Di = (d(cid:48)

i,3). For each i ∈ I, it computes

i,2, d(cid:48)

i,1, d(cid:48)

D(cid:0)(d(cid:48)

i,1, d(cid:48)

i,2, d(cid:48)

i,3), ID, (C1, C2), S(cid:1) → e(g, g)α·s·λi,

(5)
(cid:0)e(g, g)α·s·λi(cid:1)µi and ﬁnally obtains

which we prove correctness below. It computes e(g, g)α·s = (cid:81)
M = C0/e(g, g)α·s, where we recall that (cid:80)

i∈I µi · λi = 1.

i∈I

15

Correctness. We now verify that equation (5) is correct. First, the distribution of private keys in
the linear IBBE template is such that (di,1, di,2, di,3) will be in the form (cid:0)gα·f1(π(i))ri, gri, f2(π(i))ri(cid:1)
for some ri ∈R Zp. Therefore, by construction, we can write

Di = (cid:0)gαλi · f1(π(i))˜riλi, g˜riλi, f2(π(i))˜riλi(cid:1) = (cid:0)dλi

1 , dλi

2 , dλi

3

(cid:1),

where ˜ri = ri + r(cid:48)/λi and (d1, d2, d3) = SKπ(i) denotes an IBBE private key for the identity π(i)
and the random exponent ˜ri. The linearity requirement (4) then implies

D(cid:0)(d(cid:48)

i,1, d(cid:48)

i,2, d(cid:48)

i,3), ID, (C1, C2), S(cid:1) = D(cid:0)(d1, d2, d3), ID, (C1, C2), S(cid:1)λi
= (cid:0)e(g, g)α·s(cid:1)λi

for each i ∈ I, which guarantees correctness.

The construction only guarantees selective security for the resulting KP-ABE. It does not extend
to the adaptive scenario because the proof relies crucially on the fact that the reduction knows the
forbidden attribute set from the beginning.

Theorem 2. If the underlying IBBE scheme is selectively secure, then so is the resulting KP-ABE
system. More precisely, for any selective-set adversary A against the KP-ABE construction, there
is an IND-sID-CPA adversary B against the IBBE scheme and

AdvIBBE-sID-CPA

B

(λ) ≥ AdvKP-ABE-sCPA
A

(λ).

Proof. We describe a simple IND-sID-CPA IBBE adversary B assuming that a selective-set attacker
A can break the selective security of the KP-ABE system with non-negligible advantage. Namely,
B plays the role of A’s challenger and interacts with his own challenger in the IBBE security game.
The game begins with the KP-ABE adversary A choosing an attribute set ω(cid:63) that he intends
to attack. The IBBE adversary B then announces S(cid:63) = {i ∈ ω(cid:63)} as his target set of receivers. The
system-wide IBBE public key that B receives from his challenger are relayed to A as system-wide
parameters for the KP-ABE scheme.

Throughout the game, A may ask for the private key of any access structure (L, π) such that ω(cid:63)
does not satisfy (L, π). To answer such a query, B proceeds as follows. Let Lω(cid:63) be the sub-matrix
formed by the rows of L that correspond to an attribute in ω(cid:63). Since (cid:126)1 = (1, 0, . . . , 0)(cid:62) is not in
the row space of Lω(cid:63), there must exist an eﬃciently computable vector (cid:126)w such that Lω(cid:63) · (cid:126)w = (cid:126)0
and (cid:104)(cid:126)1, (cid:126)w(cid:105) (cid:54)= 0 (according to proposition 1 in [28]). Let h denote the value (cid:104)(cid:126)1, (cid:126)w(cid:105). To construct a
private key, B has to deﬁne a vector (cid:126)u = α · (cid:126)β such that (cid:104)(cid:126)1, (cid:126)u(cid:105) = α, which will be used to deﬁne
shares λi = (cid:104)(cid:126)Li, (cid:126)u(cid:105). As in the proof of theorem 3 in [28], B implicitly sets (cid:126)u as (cid:126)u = (cid:126)v + ψ · (cid:126)w, where
(cid:126)v = (v1, . . . , vk)(cid:62) is a randomly chosen vector and ψ = (α − v1)/h, so that (cid:104)(cid:126)1, (cid:126)u(cid:105) = α. To generate
triples (Di,1, Di,2, Di,3) for each row of L, B proceeds as follows.

1. Let Γ1 = {j ∈ {1, . . . , (cid:96)} | π(j) ∈ ω(cid:63)}. For each j ∈ Γ1, if (cid:126)L(cid:62)

jth row of L, we have (cid:104)(cid:126)Lj, (cid:126)w(cid:105) = 0, so that (cid:104)(cid:126)Lj, (cid:126)u(cid:105) = (cid:104)(cid:126)Lj, (cid:126)v(cid:105) = (cid:80)k
λj = (cid:104)(cid:126)Lj, (cid:126)u(cid:105) is thus computable, so that B can pick integers λj, rj

R← Z∗

j = (mj1, . . . , mjk) denotes the
t1=1 mjt1vt1 and the share

p and deﬁne

Dj = (Dj,1, Dj,2, Dj,2) = (cid:0)gλj · f1(π(j))rj , grj , f2(π(j))rj (cid:1).

16

2. Let Γ2 = {j ∈ {1, . . . , (cid:96)} | π(j) (cid:54)∈ ω(cid:63)}. For each j ∈ Γ2, B is allowed to query its own challenger

to extract (dj,1, dj,2, dj,3) ← ΠIBBE.Keygen(msk, π(j)). Also, we have

(cid:104)(cid:126)Lj, (cid:126)u(cid:105) = (cid:104)(cid:126)Lj, (cid:126)v(cid:105) + ψ · (cid:104)(cid:126)Lj, (cid:126)w(cid:105) =

k
(cid:88)

t1=1

(cid:16)

mjt1

vt1 +

(α − v1)
h

(cid:17)

· wt1

= µ1 · α + µ2,

where the coeﬃcients µ1 = ((cid:80)k
both computable, so that B can obtain a well-formed triple Dj = (Dj,1, Dj,2, Dj,3) by setting

t1=1 mjt1wt1) · h−1 and µ2 = h−1 · (cid:80)k

(cid:0)hvt1 − v1wt1

t1=1 mjt1

(cid:1) are

Dj = (Dj,1, Dj,2, Dj,3) =

(cid:16)

j,1 · gµ2 · f1(π(j))r(cid:48)
dµ1

j , dµ1

j,2 · gr(cid:48)

j , dµ1

j,3 · f2(π(j))r(cid:48)

j

(cid:17)

.

When A decides to enter the challenge phase, he outputs messages M0, M1 that B forwards to

his challenger before relaying the challenge ciphertexts back to A.

The second series of private key queries is handled as the ﬁrst one and B eventually outputs
the same result σ(cid:48) ∈ {0, 1} as A does. It is easy to see that B never has to query his challenger
to extract the private key for an identity of the target attribute set S(cid:63) = ω(cid:63). It comes that B is
(cid:117)(cid:116)
successful whenever A is so and the announced result follows.

Instantiation Example. The large-universe construction of KP-ABE in [28] falls into our frame-
work here. Its underlying IBBE system can be seen as a particular instance of the linear IBBE
template with n2 = n, f2(ID) = ∅, F (ID1, . . . , IDq) = (f1(ID1), . . . , f1(IDq)), and the form of f1 can
be immediately deduced from [28]. Since the size of an output from F is linear, ciphertexts in the
KP-ABE of [28] are also of linear size.

4.3

IBBE Instantiation with Short Ciphertexts

This subsection presents an IBBE scheme with short ciphertexts and shows how to apply the KP-
ABE conversion. This speciﬁc IBBE can be seen as an instance of a functional encryption system
with public index – which itself is implied by the spatial encryption scheme of [13] – that was
proposed in [5, Sect.4.1] for the zero evaluation of inner-products. Such a FE system is deﬁned by a
relation RZIP : Zp × Zp → {0, 1} where RZIP( (cid:126)X, (cid:126)Y ) = 1 iﬀ (cid:104) (cid:126)X, (cid:126)Y (cid:105) = 0. The technique of deriving an
IBBE scheme from the zero evaluation of inner-products can be traced to the work of Katz, Sahai
and Waters [31]. A private key for an identity ID is deﬁned by setting (cid:126)X = (x1, . . . , xn)(cid:62), with
xi = IDi−1. To encrypt to a set S = {ID1, . . . , IDq}, one deﬁnes (cid:126)Y = (y1, . . . , yn)(cid:62) as a coeﬃcient
vector from

PS[Z] =

q+1
(cid:88)

i=1

yiZi−1 =

(cid:89)

IDj ∈S

(Z − IDj),

(6)

where, if q + 1 < n, the coordinates yq+2, . . . , yn are all set to 0. By doing so, we note that
PS[ID] = (cid:104) (cid:126)X, (cid:126)Y (cid:105) evaluates to 0 iﬀ ID ∈ S. We now describe the IBBE instantiated from the FE
system of [5]. Its selective security is an immediate consequence of [5], where it is proved under the
DBDHE assumption.

(cid:73) Setup(λ, n): It chooses bilinear groups (G, GT ) of prime order p > 2λ with g R← G. It randomly
p . It then sets (cid:126)H = (h1, . . . , hn)(cid:62) = g(cid:126)α. The master
chooses α, α0
secret key is msk = α, and the public key is mpk = (cid:0)g, e(g, g)α, h0 = gα0, (cid:126)H = g(cid:126)α(cid:1).

R← Zp, (cid:126)α = (α1, . . . , αn)(cid:62) R← Zn

17

(cid:73) Keygen(msk, ID): The algorithm ﬁrst deﬁnes a vector (cid:126)X = (x1, . . . , xn)(cid:62) such that xi = IDi−1 for
i = 1 to n. It chooses r R← Zp and outputs the private key as SKID = (D1, D2, K2, . . . , Kn) where

D1 = gα · hr
0,

D2 = gr,

(cid:110)
Ki = (cid:0)h

− xi
x1
1

· hi

(cid:1)r(cid:111)

i=2,...,n

.

(cid:73) Encrypt(mpk, M, S): To encrypt M to the receiver set S (where |S| < n), the algorithm deﬁnes
(cid:126)Y = (y1, . . . , yn)(cid:62) as the coeﬃcient vector of PS[Z] from equation (6). It then picks s R← Zp and
computes the ciphertext as

C = (C0, C1, C2) =

(cid:16)

M · e(g, g)αs, gs, (cid:0)h0 · hy1

1 · · · hyn
n

(cid:1)s(cid:17)

.

(cid:73) Decrypt(mpk, SKID, ID, C, S): It deﬁnes the vector (cid:126)Y = (y1, . . . , yn)(cid:62) from the polynomial PS[Z]
as usual. It then computes

e(g, g)α·s =

e(C1, D1 · Ky2

2 · · · Kyn
n )

e(C2, D2)

,

(7)

and recovers M = C0/e(g, g)α·s.
Correctness. If (cid:104) (cid:126)X, (cid:126)Y (cid:105) = 0, then decryption recovers M since

n
(cid:89)

D1 ·

Kyi

i = gα ·

(cid:16)

h0 · h

− 1
x1
1

((cid:104) (cid:126)X,(cid:126)Y (cid:105)−x1y1)

n
(cid:89)

(cid:17)r

hyi
i

= gα ·

(cid:16)

h0 ·

n
(cid:89)

(cid:17)r

,

hyi
i

i=2
so that e(C1, D1 · (cid:81)n

i=1
i=1 hyi
i , grs) equals the product e(g, g)αs · e(C2, D2).
Applying the KP-ABE Conversion. The above IBBE can be considered as a linear IBBE
system with n1 = n − 1, n2 = 1 and the family F is deﬁned by taking all functions of the form

i ) = e(g, g)αs · e(h0 · (cid:81)n

i=1 Kyi

i=2

f1(ID) = h0,

f2(ID) = (cid:0)h−ID

1 h2, . . . , h−IDn−1

1

(cid:1),

hn

F (ID1, . . . , IDq) = h0

q+1
(cid:89)

i=1

hyi
i ,

where h0, h1, . . . , hn ∈R G and the vector (cid:126)Y = (y1, . . . , yn)(cid:62) is deﬁned from the polynomial PS[Z]
in equation (6) as usual. In addition, the function D performs the computation in equation (7),
which is easily seen to have linearity, as required.

The resulting KP-ABE construction has constant-size ciphertexts since n2 = 1. This comes at
the expense of longer private keys of size O(t · n), where t is the number of attributes in the access
structure. It is also worth mentioning that we can obtain another IBBE with short ciphertexts from
the spatial encryption scheme of [13] (which is recalled in appendix B) since it also falls into our
framework and thus produces an equally eﬃcient KP-ABE scheme.

5 A Scheme Supporting Non-Monotonic Access Structures

Our ﬁnal goal in this paper is to construct KP-ABE with non-monotonic structures. To this end,
we will combine the monotonic KP-ABE system implied by the generic construction of Section 4
with a new revocation mechanism which is presented in Section 5.1.

To securely integrate both schemes, we have to craft the revocation system in such a way that
both constructions share some similar structure and rely on the same underlying hard problem.
By doing so, the security proof of the resulting non-monotonic KP-ABE scheme goes through and
rests on the same assumption as its two components.

18

5.1 Revocation Scheme with Very Short Ciphertexts

This section describes a new ID-based revocation system which is tailored to the needs of our
application. Analogously to the case of IBBE, an IBR scheme can be instantiated from a FE
system for non-zero inner-product relations. Two such existing IBR schemes [5, Sect. 5.1 and 5.2]
already provide constant-size ciphertexts. When it comes to construct a non-monotonic KP-ABE
however, these schemes seem hardly compatible with the monotonic KP-ABE of Section 4.3 as they
rely on diﬀerent assumptions. We thus describe a new IBR scheme for this purpose. Its structure
is similar to that of revocation schemes given in [5] but it provides a better eﬃciency and relies on
the DBDHE assumption.

The scheme is a functional encryption system with public index where ciphertexts and private
keys both correspond to vectors (say (cid:126)Y and (cid:126)X) and decryption succeeds whenever (cid:104) (cid:126)X, (cid:126)Y (cid:105) (cid:54)= (cid:126)0.
Such a primitive is easily seen to imply identity-based revocation via the same identity encoding
as in section 4.3.

In its simpliﬁed version (which uses bilinear groups of composite order groups), the scheme of

[5][Appendix E] assigns to a vector (cid:126)X = (x1, . . . , xn) a private key of the form

(D1, D2, {Ki}n

i=1) = (cid:0)gα · hr

0, gr, {(hxi

0 · hi)r}n

i=1

(cid:1)

whereas ciphertexts for a vector (cid:126)Y are encrypted as (C0, C1, C2) = (cid:0)M · e(g, g)α·s, gs, (hy1
Decryption proceeds by ﬁrst using (cid:126)Y = (y1, . . . , yn) and private key elements {Ki}n
K = (cid:81)n
that e(D1, C1) = e(g, g)α·s · e(h0, g)rs, as long as (cid:104) (cid:126)X, (cid:126)Y (cid:105) (cid:54)= (cid:126)0, the receiver is able to compute

n )s(cid:1).
1 · · · hyn
i=1 to compute
i )r, so that e(K, C1)/e(C2, D2) equals e(h0, g)rs· (cid:126)X·(cid:126)Y . Then, given

i = (h (cid:126)X·(cid:126)Y

i=1 Kyi

i=1 hyi

· (cid:81)n

0

e(g, g)α·s = e(D1, C1) · (cid:0)e(K, C1)/e(C2, D2)(cid:1)−1/( (cid:126)X·(cid:126)Y ).

The co-selective security of the above scheme was proved in [5] in groups of composite order.
In this section, we slightly modify it to prove its co-selective security in prime-order groups under
the q-DBDHE assumption. This makes it easier to combine with the concrete monotonic KP-ABE
suggested in section 4.3.

(cid:73) Setup(λ, n): It chooses bilinear groups (G, GT ) of prime order p > 2λ and a generator g R← G. It
randomly picks α R← Zp, (cid:126)α = (α1, . . . , αn)(cid:62) R← Zn
p and sets (cid:126)H = (h1, . . . , hn)(cid:62) = g(cid:126)α. The master
secret key is msk = α, while the master public key is mpk = (cid:0)g, e(g, g)α, (cid:126)H = g(cid:126)α(cid:1).
(cid:73) Keygen(msk, ID): The algorithm ﬁrst deﬁnes a vector (cid:126)X = (x1, . . . , xn)(cid:62) such that xi = IDi−1 for
i = 1 to n. It chooses r R← Zp and outputs the private key as SKID = (D1, D2, K2, . . . , Kn) where

D1 = gα · hr
1,

D2 = gr,

(cid:110)
Ki = (cid:0)h

− xi
x1
1

· hi

(cid:1)r(cid:111)

i=2,...,n

.

Indeed, we can also write K (cid:126)X = (K2, . . . , Kn) = gr·M (cid:62)
deﬁned by M (cid:126)X =

··· − xn
x1

(cid:16) − x2
x1

(cid:17)

(cid:126)X

.

− x3
x1
In−1

(cid:126)α, where the matrix M (cid:126)X ∈ (Zp)n×(n−1) is

(cid:73) Encrypt(mpk, M, S): To encrypt M with the revoked set S (where |S| < n), the algorithm deﬁnes
(cid:126)Y = (y1, . . . , yn)(cid:62) as the coeﬃcient vector of PS[Z] from equation (6). It then picks s R← Zp and
computes the ciphertext as

C = (C0, C1, C2) =

(cid:16)

M · e(g, g)α·s, gs, (cid:0)hy1

1 · · · hyn
n

(cid:1)s(cid:17)

.

19

(cid:73) Decrypt(mpk, skID, ID, C, S): It deﬁnes (cid:126)X from ID and (cid:126)Y from S as usual. It then successively
computes elements K = (cid:81)n

· hy1

(cid:1)r,

1 · · · hyn

n

i=2 Kyi

1

i = (cid:0)h−(cid:104) (cid:126)X,(cid:126)Y (cid:105)/x1
(cid:16) e(cid:0)K, C1)
e(C2, D2)

χ =

(cid:17)− x1

(cid:104) (cid:126)X,(cid:126)Y (cid:105) = e(g, h1)rs,

and then obtains M = C0 · e(C1, D1)−1 · χ.

Correctness. We ﬁrst observe that

K = (cid:0)h−((cid:104) (cid:126)X,(cid:126)Y (cid:105)−x1y1)/x1

1

n
(cid:89)

i=2

hyi
i

(cid:1)r = (cid:0)h−(cid:104) (cid:126)X,(cid:126)Y (cid:105)/x1

1

n
(cid:89)

i=1

(cid:1)r

hyi
i

so that whenever (cid:104) (cid:126)X, (cid:126)Y (cid:105) (cid:54)= 0 (i.e., ID (cid:54)∈ S), the following computation can be done.

χ =

(cid:16) e(K, C1)
e(C2, D2)

(cid:17)− x1

(cid:104) (cid:126)X,(cid:126)Y (cid:105) =

(cid:16) e(h−(cid:104) (cid:126)X,(cid:126)Y (cid:105)/x1
e((cid:81)n

(cid:81)n
i=1 hyi
i=1 hyi
i , grs)

1

i , grs)

(cid:17)− x1

(cid:104) (cid:126)X,(cid:126)Y (cid:105) = e(g, h1)rs.

Finally, we have e(C1, D1) · χ−1 = e(g, g)α·s · e(gs, hr
decryption algorithm can be optimized by computing the plaintext as

1) · e(g, h1)−rs = e(g, g)α·s. We note that the

M = C0 · e(cid:0)C2, Dx1/(cid:104) (cid:126)X,(cid:126)Y (cid:105)

2

(cid:1) · e(cid:0)C1, D−1

1

· K−x1/(cid:104) (cid:126)X,(cid:126)Y (cid:105)(cid:1).

As already mentioned, this IBR scheme shares the same high-level structure (including the form
of the public key and the ciphertext) as the IBBE in section 4.3 and relies on the same assumption.
These similarities make it possible to assemble both constructions in the design of a non-monotonic
ABE system in Section 5.2.

We now prove the co-selective security of the scheme. It is also worth recalling that co-selective

security for IBR also implies selective security.

Theorem 3. The above ID-based revocation scheme with the maximal bound n for the number of
revoked users (i.e., |S| < n) is co-selectively secure if the n-DBDHE assumption holds in (G, GT ).
Namely, any co-selective adversary A implies a n-DBDHE distinguisher B such that

Advn-DBDHE
B

(λ) ≥ AdvIBR-co-sCPA
A

(λ).

Proof. We show an algorithm B that receives (g, h, z1, . . . , zn, zn+2, . . . , z2n, T ) in G2n+1×GT , where
zi = g(γi), and decides if T = e(g, h)(γn+1) using the co-selective adversary A.

At the outset of the game, the adversary A declares the set ˜S = {ID1, . . . , IDq}, where q ≤ n − 1,
of identities for which he wishes to obtain private keys. Let (cid:126)X1, . . . , (cid:126)Xq the corresponding vectors.
R← Zp and computes
That is, (cid:126)Xk = (1, IDk, ID2
e(g, g)α = e(z1, zn)δ0, which implicitly deﬁnes α = γ(n+1) · δ0. Elements (cid:126)H = (h1, . . . , hn)(cid:62) are then
deﬁned as follows. For each k ∈ [1, q], B considers the vector (cid:126)Xk = (xk,1, . . . , xk,n)(cid:62) and selects
(cid:126)bk ∈ Zn

). To prepare the public key, B chooses δ0

k, . . . , IDn−1

p such that

k

(cid:126)b (cid:62)
k · M (cid:126)Xk

= (cid:126)b (cid:62)
k ·

(cid:32)

− xk,2
xk,1

· · · − xk,n
xk,1

− xk,3
xk,1
In−1

(cid:33)

= (cid:126)0.

(8)

20

The simplest candidate consists of the vector (cid:126)bk = (1, xk,2
)(cid:62). Then, B considers the
xk,1
n × n matrix B = (cid:0)(cid:126)b1| . . . |(cid:126)bq|(cid:126)0| . . . |(cid:126)0(cid:1) whose kth column consists of (cid:126)bk, for k = 1 to q, and where
the n − q remaining columns are (cid:126)0. It deﬁnes (cid:126)a = (a1, . . . , an)(cid:62) ∈ (Zp)n such that ai = γn+1−i by
setting g(cid:126)a = (zn, . . . , z1)(cid:62). Then, it implicitly sets (cid:126)α = B · (cid:126)a + (cid:126)δ by randomly choosing (cid:126)δ R← Zn
p and
deﬁning (cid:126)H = gB·(cid:126)a · g(cid:126)δ, which is uniformly distributed as required.

, . . . , xk,n
xk,1

, xk,3
xk,1

· B ∈ (Zp)(n−1)×n is (cid:126)0, so that M (cid:62)
(cid:126)Xk

Due to (8), the matrix B is deﬁned in such a way that, for each k ∈ [1, q], the kth column of
· B · (cid:126)a does not contain ak = γn+1−k. Then, a private key
M (cid:62)
(cid:126)Xk
for the identity IDk (and thus the vector (cid:126)Xk) can be obtained by implicity deﬁning ˜rk = rk − δ0γk
j=1 aj(cid:126)bj
for a random rk
equals α1 = δ1 + (cid:80)q

R← Zp. Indeed, with the above choice of B, the ﬁrst coordinate of (cid:126)α = (cid:126)δ +(cid:80)q

j=1 γ(n+1−j), so that B is able to compute

j=1 aj = δ1 + (cid:80)q

D1 = gα · h˜rk

1 = g(γn+1)δ0 · hrk
1 ·

(cid:16)

gδ1 ·

q
(cid:89)

j=1

(cid:17)−δ0γk

zn+1−j

= hrk
1 ·

(cid:16)

zδ1
k ·

q
(cid:89)

(cid:17)−δ0

zn+1−j+k

j=1,j(cid:54)=k

and D2 = grk · z−δ0
k
it from available values since M (cid:62)
(cid:126)Xk
that the kth column of M (cid:62)
(cid:126)Xk

. As for the delegation component K (cid:126)Xk
(cid:126)α = M (cid:62)
(cid:126)Xk

· B · (cid:126)a + M (cid:62)
(cid:126)Xk

· B is (cid:126)0) and no term γn+1 appears in the exponent in K (cid:126)Xk

.

In the challenge phase, B chooses M0, M1 ∈ GT and a revocation set S corresponding to a
vector (cid:126)Y = (y1, . . . , yn)(cid:62) that must satisfy (cid:104) (cid:126)Xk, (cid:126)Y (cid:105) = 0 for k = 1 to q. This amounts to say that
(cid:126)Y = M (cid:126)Xk
· (cid:126)w, where (cid:126)w = (y2, . . . , yn)(cid:62) and for each k ∈ [1, q], as we have the equivalence

˜rkM (cid:62)
(cid:126)Xk

(cid:126)α

= g

, B is also able to compute
· (cid:126)δ is independent of ak = γn+1−k (recall

(cid:104) (cid:126)Xk, (cid:126)Y (cid:105) = 0 ⇔ y1 = y2 · (−

xk,2
xk,1

) + · · · + yn · (−

xk,n
xk,1

) ⇔ (cid:126)Y = M (cid:126)Xk

· (y2, . . . , yn)(cid:62).

Now, we claim that (cid:126)Y (cid:62) · B · (cid:126)a = 0. Indeed,

(cid:126)Y (cid:62) · B · (cid:126)a = (cid:126)Y (cid:62) ·

q
(cid:88)

(cid:16)

k=1

ak · (cid:126)bk

(cid:17)

=

q
(cid:88)

k=1

ak · (cid:126)Y (cid:62) · (cid:126)bk =

q
(cid:88)

k=1

ak · (cid:126)w(cid:62) · M (cid:62)
(cid:126)Xk

· (cid:126)bk

·(cid:126)bk = (cid:126)0 for each k ∈ [1, q]. Therefore, it comes that (cid:104)(cid:126)Y , (cid:126)α(cid:105) = (cid:104)(cid:126)Y , (cid:126)δ(cid:105), so that B can generate

and M (cid:62)
(cid:126)Xk
a challenge ciphertext (C0, C1, C2) as

C0 = Mσ · T δ0,

C1 = h,

C2 = h(cid:104)(cid:126)Y ,(cid:126)δ(cid:105),

for a random bit σ R← {0, 1}. If T = e(g, h)(γn+1), C = (C0, C1, C2) forms a valid encryption of Md.
(cid:117)(cid:116)
If T is random, C carries no information on σ ∈ {0, 1} and A’s advantage is clearly zero.

In the proof of the above theorem, we note that terms z1 and z2n are not used in the reduction.
However, they will be used in the security proof of our non-monotonic KP-ABE (where the reduc-
tion will set up part of the public parameters in a similar way to the proof of theorem 3) in Section
5.2 and we thus used the n-DBDHE assumption for clarity.

21

Efficiency Comparisons. We believe this IBR scheme to be of interest in its own right. If we
compare it with the scheme of [5, Sect.5.2] (called AL2 here), which also features short ciphertexts,
it relies on a stronger assumption (since no “q-type” assumption is needed in [5] or in LSW2 [32])
but provides signiﬁcantly shorter ciphertexts (as the ciphertext overhead is decreased by more than
75%)8 and requires fewer pairing evaluations to decrypt (only 2 instead of 9). Another IBR scheme
(dubbed AL1 in the table) with a better eﬃciency than AL2 was described in [5, Sect.5.1]. Still, the
new scheme is slightly more eﬃcient and relies on the q-DBDHE assumption which is somewhat
more natural than the stronger q-type assumption (MEBDH) used in [32, 5].

In comparison with the schemes of Lewko, Sahai and Waters [32], the disadvantage lies in that
a bound on the number of revocations must be chosen when the system is set up. A comparative
eﬃciency of known IBR schemes is given in the table hereafter.

Table 1. Performances of revocation systems

Schemes

Ciphertext overhead Private key size Decryption cost Assumption

LSW1 [32]
LSW2 [32]
AL1 [5]
AL2 [5]
This work

|G|

(2¯n + 1)
(2¯n + 7)
3
9
2

|G|

3
7
(n + 2)
(n + 2)
(n + 2)

pair.

exp.

3
9
3
9
2

n-MEBDH

O(¯n)
O(¯n) DLIN, DBDH
O(n)
O(n) DLIN, DBDH
O(n)

n-MEBDH

n-DBDHE

† ¯n = # of revoked users = |S|; n = the maximal bound for ¯n. (i.e., |S| < n).
‡ pair.,exp. shows # of pairing and exponentiation computation.

5.2 A Non-Monotonic KP-ABE Scheme with Short Ciphertexts

Ostrovsky, Sahai and Waters [36] suggested a technique to move from monotonic to non-monotonic
access structures without incurring an immoderate private key size. They assume a family {ΠA}A∈AS
of linear secret-sharing schemes for a set of monotone access structures A. For each such access
structure A ∈ AS, the set P of underlying parties is deﬁned in such a way that parties’ names can
be normal (like x) or primed (like x(cid:48)). Prime attributes are conceptually seen as the negation of
unprimed attributes. In addition, it is required that, if x ∈ P, then x(cid:48) ∈ P and vice versa.

A family AS of non-monotone access structures can be deﬁned as follows. For each access struc-
ture A ∈ AS over a set of parties P, one deﬁnes a possibly non-monotonic access structure N M (A)
over the set ˜P of all unprimed parties in P. An operator N (.) is then deﬁned as follows. For every
set ˜S ⊂ ˜P, one imposes ˜S ⊂ N ( ˜S). Also, for each x ∈ ˜P such that x (cid:54)∈ ˜S, x(cid:48) ∈ N ( ˜S). Finally,
N M (A) is deﬁned by saying that ˜S is authorized in N M (A) if and only if N ( ˜S) is authorized in
A (so that N M (A) has only unprimed parties in its access sets). For each access set X ∈ N M (A),
there is a set in A containing the elements in X and primed elements for each party not in X.

In [36], the above technique was combined with the Naor-Pinkas revocation method [35] to cope
with non-monotonic access structures. Lewko, Sahai and Waters provided improvements using a
revocation system with short keys [32] instead of [35]. In the following, we apply the same technique
to our revocation mechanism and combine it with the monotonic KP-ABE derived from the IBBE
scheme of Section 4.3 in order to handle non-negated attributes.

8 We compare by simple element counting. In a stricter sense, one may want to also consider the compensation due

to the attack on q-type assumptions by Cheon [22].

22

(cid:73) Setup(λ, n): Given a security parameter λ ∈ N and a bound n ∈ N of the number of attributes
per ciphertext, it chooses bilinear groups (G, GT ) of prime order p > 2λ and g R← G. It deﬁnes
(cid:126)H = (h1, . . . , hn)(cid:62) and (cid:126)U = (u0, . . . , un)(cid:62) such that hi = gαi, uj = gβj for each i ∈ {1, . . . , n} and
j ∈ {0, . . . , n} where (cid:126)α = (α1, . . . , αn)(cid:62) R← Zn
. It then picks
α R← Z∗

p and computes e(g, g)α. The master secret key is msk = α and the master public key is

p and (cid:126)β = (β0, β1, . . . , βn)(cid:62) R← Zn+1

p

mpk = (cid:0)g, e(g, g)α, (cid:126)H = g(cid:126)α, (cid:126)U = g

(cid:126)β(cid:1).

(cid:73) Keygen(msk, ˜A): Given a non-monotonic access structure ˜A such that we have ˜A = N M (A) for
some monotonic access structure A over a set P of attributes and associated with a linear secret
sharing scheme Π, the algorithm applies Π to obtain shares {λi} of the master secret key α. The
party corresponding to share λi is denoted by ˘xi ∈ P, where xi is the underlying attribute, and can
R← Zp,
be primed (i.e., negated) or unprimed (non-negated). For each i, the algorithm chooses ri
deﬁnes (cid:126)ρi = (ρi,1, . . . , ρi,n)(cid:62) = (1, xi, x2
. Then, it does as follows.

)(cid:62). That is ρi,j = xj−1

i , . . . , xn−1

i

i

• For each i such that ˘xi is an unprimed (i.e., non-negated) attribute, the key generation algorithm
(cid:126)ρi,i) ∈ Gn+1 where the ﬁrst two elements are of the form

i,2 , K(3)

i,1 , D(2)

computes a tuple Di = (D(1)
i,2 ) = (cid:0)gλi · uri
(D(1)

i,1 , D(1)

0 , gri(cid:1) and the third one is a tuple

K(1)

(cid:126)ρi,i = (K(1)

i,2 , . . . , K(1)

i,n ) =

(cid:16)(cid:0)u

−

1

ρi,2
ρi,1

−
(cid:1)ri, . . . , (cid:0)u
1

· u2

ρi,n
ρi,1

(cid:1)ri(cid:17)

= gri·M (cid:62)
(cid:126)ρi

(cid:126)β,

· un

where M(cid:126)ρi ∈ (Zp)n×(n−1) is the matrix M(cid:126)ρi =

(cid:18)

−

ρi,2
ρi,1

−

··· −

ρi,n
ρi,1

(cid:19)

.

ρi,3
ρi,1
In−1

• For each i such that ˘xi is primed (i.e., negated), the key generation algorithm computes a tuple
i,1 , D(2)

(cid:126)ρi,i) ∈ Gn+1 where (D(2)

i,2 ) = (cid:0)gλi · hri

1 , gri(cid:1) and

Di = (D(2)

i,2 , K(2)

i,1 , D(2)

K(2)

(cid:126)ρi,i = (K(2)

i,2 , . . . , K(2)

i,n ) =

(cid:16)(cid:0)h

−

1

ρi,2
ρi,1

−
(cid:1)ri, . . . , (cid:0)h
1

· h2

ρi,n
ρi,1

(cid:1)ri(cid:17)

· hn

= gri·M (cid:62)
(cid:126)ρi

(cid:126)α.

The private key is sk˜A = {Di} ˘xi∈P ∈ G(cid:96)×(n+1).
(cid:73) Encrypt(mpk, M, ω): To encrypt M ∈ GT for a set ω (with |ω| < n), the algorithm ﬁrst deﬁnes
(cid:126)Y = (y1, . . . , yn)(cid:62) as the vector whose ﬁrst q + 1 coordinates are the coeﬃcients of the polynomial
Pω[Z] = (cid:80)q+1
i=1 yiZi−1 = (cid:81)
j∈ω(Z − j). If q + 1 < n, set yj = 0 for q + 2 ≤ j ≤ n. Then, it randomly
picks s R← Zp and computes

C = (C0, C1, C2, C3) =

(cid:16)

M · e(g, g)α·s, gs, (cid:0)u0 ·

n
(cid:89)

i=1

uyi
i

(cid:1)s, (cid:0)

(cid:1)s(cid:17)

.

hyi
i

n
(cid:89)

i=1

(cid:73) Decrypt(mpk, sk˜A, ˜A, C, ω): It parses C as (C0, C1, C2, C3) ∈ GT × G3 and the private key sk˜A as
sk˜A = {Di} ˘xi∈P ∈ G(cid:96)×(n+1). The algorithm outputs ⊥ if ω (cid:54)∈ ˜A. Otherwise, since ˜A = N M (A) for
some access structure A associated with a linear secret sharing scheme Π, we have ω(cid:48) = N (ω) ∈ A
and we let I = {i : ˘xi ∈ ω(cid:48)}. Since ω(cid:48) is authorized in A, the receiver can eﬃciently compute
coeﬃcients {µi}i∈I such that (cid:80)
i∈I µiλi = α (although the shares are not known to the receiver). Let
(cid:126)Y = (y1, . . . , yn)(cid:62) be the vector containing the coeﬃcients of Pω[Z] = (cid:81)
i=1 yiZi−1.

j∈ω(Z − j) = (cid:80)q+1

23

• For every positive attribute ˘xi ∈ ω(cid:48) (for which xi ∈ ω), the decryption procedure computes
i,1 )/e(C2, D(1)
i,2 ).
n
• For each negated attribute ˘xi ∈ ω(cid:48) (for which xi (cid:54)∈ ω), the receiver sets (cid:126)ρi = (1, xi, . . . , xn−1
)(cid:62)

(cid:1)ri, and then e(g, g)λis = e(C1, ˜D(1)

= gα · (cid:0)u0 · uy1

i,1 = D(1)

1 · · · uyn

j=2 K(1)

i,1 · (cid:81)n

˜D(1)

i,j

yj

i

and successively computes

n
(cid:89)

K(2)

i =

yj

K(2)
i,j

= (cid:0)h−(cid:104) (cid:126)ρi,(cid:126)Y (cid:105)/x1

1

· hy1

1 · · · hyn
n

(cid:1)ri,

j=2
(cid:16) e(cid:0)K(2)

, C1)
i
e(C3, D(2)
i,2 )

χi =

(cid:17)−

ρi,1
(cid:104)(cid:126)ρi,(cid:126)Y (cid:105) = e(g, h1)ris

and then e(g, g)λis = e(C1, D(2)
Finally, decryption computes M = C0 · (cid:81)

i,1 )−1 · χ−1

.

i
i∈I e(g, g)−µiλis.

If we split I into I0 ∪ I1, where I0 and I1 correspond to unprimed and primed attributes,

respectively, decryption can more eﬃciently compute

e(g, g)α·s = e

(cid:16)

C1,

(cid:89)

˜D(1)µi
i,1

·

i∈I0

(cid:89)

i∈I1

(cid:0)D(2)

i,1 · K(2)

i

µi·ρi,1
(cid:104)(cid:126)ρi,(cid:126)Y (cid:105) (cid:1)(cid:17)

(cid:16)

· e

C2,

(cid:89)

D(1)µi
i,2

(cid:17)

(cid:16)

· e

C3,

(cid:89)

D(2)
i,2

µi·ρi,1
(cid:104)(cid:126)ρi,(cid:126)Y (cid:105) (cid:17)

,

i∈I0

i∈I1

so that only three pairing evaluations are necessary.

Theorem 4. The above KP-ABE system with the maximal bound n for the number of attributes
per ciphertext (i.e., |ω| < n) is selectively secure if the n-DBDHE assumption holds. Concretely,
any selective-set adversary A implies a n-DBDHE distinguisher B with advantage

Advn-DBDHE
B

(λ) ≥ AdvKP-ABE-sCPA
A

(λ).

Proof. We outline an algorithm B that receives (g, h, z1, . . . , zn, zn+2, . . . , z2n, T ) ∈ G2n+1 × GT ,
where zi = g(γi), and decides if T = e(g, h)(γn+1) using the selective-set adversary A. We deﬁne
(cid:126)γ = (γ, γ2, . . . , γn)(cid:62) for further use.

At the very beginning of the attack game, A announces the attribute set ω(cid:63) that he wishes to
be challenged upon. This set ω(cid:63) is used to deﬁne a vector (cid:126)Y = (y1, . . . , yn)(cid:62) as the coeﬃcients of
the polynomial Pω(cid:63)[Z] = (cid:81)
i=1 yiZi−1 (in the event that |ω(cid:63)| = q is strictly smaller
than n − 1, algorithm B sets yq+1 = · · · = yn = 0).

j∈ω(cid:63)(Z − j) = (cid:80)n

Simulation of the setup phase. To generate the master public key, B will consider three parts:
the ﬁrst part relates to non-negated attributes, which are elements (cid:126)U = g (cid:126)β; the second part relates
to negated attributes, which are elements (cid:126)H = g(cid:126)α; the last part is the common element e(g, g)α.

• For the common part, it picks δ0

the master secret as α = γ(n+1) · δ0.

R← Zp and lets e(g, g)α = e(z1, zn)δ0. This implicitly deﬁnes

• For the public key part related to non-negated attributes, it simulates similarly as in the proof
of the underlying IBBE of Section 4.3 (which we omitted the proof there). More concretely, it
R← Zp and computes u0 = gθ0 · g−(cid:104)(cid:126)γ,(cid:126)Y (cid:105) from g(cid:126)γ. Other components of (cid:126)U are deﬁned by
picks θ0
setting (cid:126)U (cid:48) := (u1, . . . , un)(cid:62) = g(cid:126)γ · g(cid:126)θ, for some randomly chosen vector (cid:126)θ R← Zn
p , so that we have
(cid:126)β(cid:48) := (β1, . . . , βn)(cid:62) = (cid:126)γ + (cid:126)θ.

24

• For the public key part related to negated attributes, it simulates similarly as in the proof of
the underlying IBR of Section 5.1 (which is recorded in the proof of theorem 3). Intutively,
it proceeds as if the announced set ˜S in theorem 3 (for private key queries there) is set to
˜S = ω(cid:63). More concretely, we ﬁrst write ω(cid:63) = {ω1, . . . , ωq} in some order, then we deﬁne their
corresponding vectors (cid:126)X1, . . . , (cid:126)Xq as (cid:126)Xk = (1, ωk, . . . , ωn−1
)(cid:62). It then deﬁnes the n × n matrix
B = (cid:0)(cid:126)b1| . . . |(cid:126)bq|(cid:126)0| . . . |(cid:126)0(cid:1) from the deﬁnition of (cid:126)bk as in equation (8), where it can be re-written
this time as:

k

(cid:126)b (cid:62)
k · M (cid:126)Xk

= (cid:126)b (cid:62)
k ·

(cid:18)−ωk − ω2

k · · · − ωn−1
In−1

k

(cid:19)

= (cid:126)0.

It then proceeds to deﬁne (cid:126)H as (cid:126)H = gB·(cid:126)a · g(cid:126)δ, for known random (cid:126)δ R← Zn
(cid:126)a = (γn, γn−1, . . . , γ)(cid:62).

p . We also recall that

p

Simulation of key extraction queries. At any time, the adversary A may query a private
key for arbitrary access structures ˜A such that RKP( ˜A, ω(cid:63)) = 0. By assumption, ˜A = N M (A) for
some monotonic access structure A, deﬁned over a set P of parties, associated with a linear secret
denote the share-generating matrix for Π. Since RKP( ˜A, ω(cid:63)) = 0,
sharing scheme Π. Let L ∈ Z(cid:96)×n
we have that RKP(A, ω(cid:48)) = 0, where ω(cid:48) = N (ω(cid:63)). Therefore, (cid:126)1 = (1, 0, . . . , 0)(cid:62) does not lie in the
row space of Lω(cid:48), which is the sub-matrix of L formed by rows corresponding to attributes in ω(cid:48).
Hence, similarly to the proof of Theorem 2, due to the proposition 11 in [32], we have that there
p such that (cid:104)(cid:126)1, (cid:126)w(cid:105) = 1 and Lω(cid:48) · (cid:126)w = (cid:126)0. Now
must exist an eﬃciently computable vector (cid:126)w ∈ Zn
B will implicitly deﬁne each share of α as λi = (cid:104) (cid:126)Li, (cid:126)v(cid:105), corresponding to a party named ˘xi ∈ P
where xi is the underlying attribute ( ˘xi being primed or unprimed). It does by implicitly deﬁning
(cid:126)v = (cid:126)ζ + (α − ζ1) (cid:126)w where (cid:126)ζ = (ζ1, . . . , ζn)(cid:62) R← Zn
p . Note that we have that v1 = α and that
v2, . . . , vn ∈ Zp are uniformly distributed, as required in Deﬁnition 4. Although B cannot compute
(cid:104) (cid:126)Li, (cid:126)v(cid:105) for all i, it can compute a private key as follows.

• For negated parties ˘xi = x(cid:48)

i, B distinguishes two cases.

- If xi ∈ ω(cid:63) (and thus ˘xi (cid:54)∈ ω(cid:48)), λi = (cid:104) (cid:126)Li, (cid:126)v(cid:105) depends on α and can be written as λi = ν1α + ν2
for constants ν1, ν2 ∈ Zp that are known to B. Since in this case xi ∈ ω(cid:63) = {ω1, . . . , ωq},
hence xi = ωk for some k ∈ [1, q]. Now recall that the underlying IBR scheme allows us to
simulate the IBR key for identity ω1, . . . , ωq. Hence, the one for ωk can also be constructed
and is of the form

(D1, D2, K2, . . . , Kn) =

(cid:16)

gα · hr

1, gr, (cid:0)h

ρi,2
ρi,1

−

1

−
(cid:1)r, . . . , (cid:0)h
1

· h2

ρi,n
ρi,1

(cid:1)r(cid:17)

,

· hn

where (cid:126)ρi = (ρi,1, . . . , ρi,n)(cid:62) = (cid:126)Xk = (1, ωk, . . . , ωn−1
known) randomness r ∈ Zp.
From there, B can obtain a valid piece of key material (D(2)
r(cid:48) R← Zp and setting D(2)
for each j ∈ {2, . . . , n}.

1 · gν2 · hr(cid:48)

i,1 = Dν1

i,2 = Dν1

1 , D(2)

k

i,1 , D(2)
2 · gr(cid:48) and K(2)

) = (1, xi, . . . , xn−1

i

), for some (un-

i,2 , K(2)

i,2 , . . . , K(2)

i,n ) by drawing
· hj)r(cid:48)

· (h−ρi,j /ρi,1

1

i,j = Kν1

j

- If xi (cid:54)∈ ω(cid:63) (so that ˘xi ∈ ω(cid:48)), (cid:104) (cid:126)Li, (cid:126)w(cid:105) = (cid:126)0 so that (cid:126)Li · (cid:126)v = (cid:126)Li · (cid:126)ζ is entirely known to B that

can easily compute a suitably distributed tuple

Di = (D(2)

i,1 , D(2)

i,2 , K(2)

i,2 , . . . , K(2)
i,n ),

25

where D(2)

i,1 = g (cid:126)Li·(cid:126)v · hri

1 for a random ri

R← Zp.

• For non-negated parties ˘xi = xi, B proceeds as follows.

- If xi ∈ ω(cid:63), λi = (cid:104) (cid:126)Li, (cid:126)v(cid:105) does not depend on α and is entirely known to B. Therefore, B can

compute the key material

Di = (D(1)

i,1 , D(1)

i,2 , K(1)

i,2 , . . . , K(1)
i,n )

by setting D(1)

R← Zp.
- If xi (cid:54)∈ ω(cid:63), λi = (cid:104) (cid:126)Li, (cid:126)v(cid:105) is of the form λi = ν1α + ν2 for known constants ν1, ν2 ∈ Zp and B

0 for random ri

i,1 = gλi · uri

has to proceed as in [13][Theorem 1]. Namely, it considers the n × (n − 1) matrix

M(cid:126)ρi =

(cid:32)

− ρi,2
ρi,1

· · · − ρi,n
ρi,1

− ρi,3
ρi,1
In−1

(cid:33)

=

(cid:18)−xi − x2

· · · − xn−1

i

(cid:19)

i
In−1

where ρi,j = xj−1

i

for j = 1 to n. Since xi (cid:54)∈ ω(cid:63), the vector

(cid:126)ξ = (ξ1, . . . , ξn)(cid:62) = (1, xi, x2

i , . . . , xn−1

i

)(cid:62)

is such that (cid:126)ξ(cid:62)M(cid:126)ρi = (cid:126)0 but (cid:104)−(cid:126)Y , (cid:126)ξ(cid:105) (cid:54)= 0. Using this fact, the simulator B can ﬁrst generate
a tuple of the form

(D1, D2, K2, . . . , Kn) =

(cid:16)

gα · u˜r

0, g˜r, g˜rM (cid:62)

(cid:126)ρi

(cid:126)β(cid:48)(cid:17)

,

with (cid:126)β(cid:48) = (β1, . . . , βn)(cid:62) and where ˜r is deﬁned as

˜r = r + δ0(ξ1γn + ξ2γn−1 + · · · + ξnγ)/(cid:104)(cid:126)Y , (cid:126)ξ(cid:105).

To see why B is able to compute this, we note that, for any vector (cid:126)f ∈ Zn
γn+1 in the product ˜r(cid:104) (cid:126)f , (cid:126)γ(cid:105) is δ0(cid:104) (cid:126)f , (cid:126)ξ(cid:105)/(cid:104)(cid:126)Y , (cid:126)ξ(cid:105). Given that M (cid:62)
(cid:126)ρi
set as each row of M (cid:62)
(cid:126)ρi
is canceled out in g˜rM (cid:62)
(cid:126)ρi
by applying the same argument to (cid:126)f = (cid:126)Y , we see that

p the coeﬃcient of
(cid:126)ξ = (cid:126)0, when (cid:126)f (cid:62) is successively
, the above argument shows that the unknown element zn+1 = g(γn+1)

, which is thus computable from available elements. In addition,

(cid:126)β(cid:48)

gα · u˜r

0 = zδ0

n+1 · (cid:0)gθ0 · g−(cid:104)(cid:126)γ,(cid:126)Y (cid:105)(cid:1)˜r

is also computable since the coeﬃcient of γn+1 is −δ0 in the product −˜r(cid:104)(cid:126)γ, (cid:126)Y (cid:105). Once al-
gorithm B has obtained (D1, D2, K2, . . . , Kn), it easily obtains a suitably distributed tuple
(D(1)
i,n ) in the same way as for negated parties.

i,2 , . . . , K(1)

i,2 , K(1)

i,1 , D(1)

Challenge. To generate the challenge ciphertext, B proceeds almost exactly as in the proof of
theorem 3. Due to the choice of (cid:126)U and (cid:126)H in the setup phase, we have u0 · g(cid:104)(cid:126)β(cid:48),(cid:126)Y (cid:105) = gθ0+(cid:104)(cid:126)θ,(cid:126)Y (cid:105) and
g(cid:104)(cid:126)α,(cid:126)Y (cid:105) = g(cid:104)(cid:126)δ,(cid:126)Y (cid:105), so that the simulator B can ﬂip a random coin σ R← {0, 1} and calculate

C0 = Mσ · T δ0,

C1 = h,

C2 = hθ0+(cid:104)(cid:126)θ,(cid:126)Y (cid:105),

C3 = h(cid:104)(cid:126)δ,(cid:126)Y (cid:105).

If T = e(g, h)(γn+1), the ciphertext (C0, C1, C2, C3) is easily seen to form a valid encryption of Mσ
whereas it perfectly hides the bit σ ∈ {0, 1} if T ∈R GT .
(cid:117)(cid:116)

26

5.3 Comparisons

Table 2 compares eﬃciency among available expressive KP-ABE schemes that support non-monotonic
access structures. Comparisons are made in terms of ciphertext overhead, private key size as well
as in the number of pairing evaluations and exponentiations (in G and GT ) upon decryption.

We remark that the functionality of KP-ABE in [41] is slightly diﬀerent from the original
one [28]. Basically, in the traditional deﬁnition of KP-ABE, an attribute can be represented in
arbitrary formats; while on the other hand, in the deﬁnition from [41], an attribute is required to
be represented in the name-value (or label-value) pair format. For self-containment, we re-formalize
the latter in Appendix A, where we also brieﬂy propose a modiﬁcation of KP-ABE [41] so as to
have the same functionality as the original ABE. We also include this modiﬁed scheme in Table 2.
Note that [41] has a unique feature of being adaptively secure.

Regarding the size of public keys, only the scheme of [41] has the size (n2). In contrast, all the
other schemes have the same linear dependency on n which disappears in the random oracle model
(where these O(n) public group elements can be derived by applying a random oracle to some short
pre-determined strings).

Table 2. Eﬃciency of non-monotonic KP-ABE schemes

Schemes Ciphertext overhead Private key size Decryption cost Assumption
|G|

pair.

exp.

|G|

OSW [36]
LSW [32]
OT [41]
OTmodiﬁed
This work

O(¯n)
O(¯n)
O(¯n · ϕ)
O(¯n · n)
3

O(t · log n)
O(t)
O(t · ϕ)
O(t · n)
O(t · n)

O(t) O(t · ¯n)
O(t) O(t · ¯n) n-MEBDH

DBDH

O(t · ϕ) O(t)
O(t · n) O(t)
O(t)

3

DLIN
DLIN
n-DBDHE

† ¯n = |attribute set| = |ω| for a ciphertext; n =the maximal bound for ¯n (i.e.,
|ω| < n); t = # of attributes in an access structure for a key; ϕ =maximum size for
repetition of attribute label per key (only for the KP-ABE with labeling, formalized
in Appendix A).

‡ pair., exp. shows # of pairing and exponentiation computation (in G or GT ), re-

spectively.

6 Concluding Remarks

This paper presented the ﬁrst results for expressive ABE schemes with constant-size ciphertexts.
In the future, several open questions deserve further investigations.
Shorter keys. First, it will be interesting to see if shorter private keys can be obtained in non-
monotonic schemes without aﬀecting their expressivity or the size of ciphertexts. A suﬃcient con-
dition would be to obtain identity-based broadcast encryption and revocation schemes that satisfy
our template and simultaneously provide short ciphertexts and sub-linear-size private keys.
Full Security. Another problem is to attain full security with compact ciphertexts. At ﬁrst
glance, the techniques of [33] may seem to apply to the monotonic KP-ABE implied by Section 4
since the latter bears some similarities with the large-universe schemes of [38, 28]: at a high level,
all these schemes can be seen as relatives of the ﬁrst selectively secure Boneh-Boyen IBE [8].

Unfortunately, we were not able to adapt the proof techniques of Lewko et al. [33] in our setting.
These techniques make use of a sequence of games and a crucial step of the proof consists of a
game transition where so-called semi-functional components are introduced in private keys. This
transition is justiﬁed by an indistinguishability assumption and an information-theoretic argument

27

according to which, as long as the adversary does not make illegal private key queries, he will not
be able to notice a correlation between the semi-functional components of ciphertexts and private
keys. If we try to apply the same ideas to the scheme described in Section 4 (when the latter
is instantiated in composite order groups as in [33]), the proof fails in the crucial step because
of our longer private keys which prevent us from hiding the correlation between semi-functional
ciphertext/key components in the information-theoretic sense.
Simpler Assumptions and More Expressive Ciphertext-Policy ABE. Another worthy
goal is the realization of ABE with short ciphertexts under simple assumptions (i.e., assumptions
of constant-size such as the Decision Linear assumption [10] or the Decision Bilinear Diﬃe-Hellman
assumption [11]) instead of “q-type” assumptions that were used in this paper.

In the ciphertext-policy setting, yet another challenging problem is to achieve the same level of
expressivity and eﬃciency (or prove it is impossible) as in the key-policy case. Our intuition is that
it will be diﬃcult to do much better than the scheme of Section 3 in these regards. Handling complex
boolean formulas would require to encode them within a constant number of group elements and
we are not aware of a method to do this.

References

1. M. Abdalla, E. Kiltz, G. Neven. Generalized Key Delegation for Hierarchical Identity-Based Encryption.

In

ESORICS’07, LNCS 4734, pp. 139–154. Springer, 2007.

2. S. Al-Riyami, J. Malone-Lee, N.-P. Smart. Escrow-free encryption supporting cryptographic workﬂow. Inter-

national Journal of Information Security, vol. 5 (4), pp. 217–229 (2006)

3. N. Attrapadung, H. Imai. Dual-Policy Attribute Based Encryption. In ACNS’09, LNCS 5536, pp. 168–185, 2009.
4. N. Attrapadung, H. Imai. Conjunctive Broadcast and Attribute-Based Encryption. In Pairing’09, LNCS 5671,

pp. 248–265, 2009.

5. N. Attrapadung, B. Libert. Functional Encryption for Inner Product: Achieving Constant-Size Ciphertexts with
Adaptive Security or Support for Negation. In PKC’10, LNCS 6056, pp. 384–402. Springer, 2010. Full version
available from http://perso.uclouvain.be/benoit.libert/functional-full-version.pdf

6. N. Attrapadung, B. Libert, E. De Panﬁeu. Expressive Key-Policy Attribute-Based Encryption with Constant-Size

Ciphertexts. In PKC’11, LNCS 6571, pp. 90–108. Springer, 2011.

7. J. Bethencourt, A. Sahai, B. Waters. Ciphertext-Policy Attribute-Based Encryption.

IEEE Symposium on

Security and Privacy (S&P), pp. 321-334, 2007.

8. D. Boneh, X. Boyen. Eﬃcient Selective-ID Secure Identity-Based Encryption Without Random Oracles.

In

Eurocrypt’04, LNCS 3027, pp. 223–238, 2004.

9. D. Boneh, X. Boyen, E.-J. Goh. Hierarchical Identity-Based encryption with Constant Size Ciphertext.

In

Eurocrypt’05, LNCS 3494, pp. 440–456, 2005.

10. D. Boneh, X. Boyen, and H. Shacham. Short group signatures. In Crypto’04, LNCS 3152, pages 41–55, 2004.
11. D. Boneh, M. Franklin. Identity-Based Encryption from the Weil Pairing. In SIAM Journal of Computing 32(3),

pp. 586–615, 2003. Earlier version in Crypto’01, LNCS 2139, pp. 213–229, 2001.

12. D. Boneh, C. Gentry, B. Waters. Collusion Resistant Broadcast Encryption with Short Ciphertexts and Private

Keys. In Crypto’05, LNCS 3621, pp. 258–275, 2005.

13. D. Boneh, M. Hamburg. Generalized Identity Based and Broadcast Encryption Schemes. In Asiacrypt’08, LNCS

5350, pp. 455–470, 2008.

14. D. Boneh, A. Sahai, B. Waters. Functional Encryption: Deﬁnitions and Challenges. In TCC’11, LNCS 6597, pp.

253–273, 2011.

15. X. Boyen. General Ad Hoc Encryption from Exponent Inversion IBE. In Eurocrypt’07, LNCS 4515, pp. 394–411,

2007.

16. R. Canetti, S. Goldwasser. An eﬃcient threshold public key cryptosystem secure against adaptive chosen

ciphertext attack. In Eurocrypt’99, LNCS 1592, Springer, pp. 90–106, 1999.

17. R. Canetti, S. Halevi, J. Katz. A Forward-Secure Public-Key Encryption Scheme. In Eurocrypt’03, LNCS 2656,

pp. 254–271, 2003.

18. R. Canetti, S. Halevi, J. Katz. Chosen-Ciphertext Security from Identity-Based Encryption. In Eurocrypt’04,

LNCS 3027, pp. 207–222, 2004.

28

19. Z. Chai, Z. Cao, Y. Zhou. Eﬃcient ID-based broadcast threshold decryption in ad hoc network. In Proc. of

IMSCCS’06, Volume 2, IEEE Computer Society, pp. 148–154, 2006.

20. M. Chase. Multi-authority Attribute Based Encryption. In TCC’07, LNCS 4392, pp. 515–534, 2007
21. M. Chase, S. Chow. Improving privacy and security in multi-authority attribute-based encryption. In ACM-

CCS’09, pp. 121–130, 2009.

22. J.-H. Cheon. Security Analysis of the Strong Diﬃe-Hellman Problem. In Eurocrypt’06, LNCS 4004, pp. 1–11,

2006.

23. L. Cheung, C. Newport. Provably secure ciphertext policy ABE. In ACM-CCS’07, pp. 456–465, 2007.
24. V. Daza, J. Herranz, P. Morillo, C. R`afols. CCA2-secure threshold broadcast encryption with shorter

ciphertexts. In ProvSec’07, LNCS 4784, Springer, pp. 35–50, 2007.

25. C. Delerabl´ee, P. Paillier, D. Pointcheval. Fully Collusion Secure Dynamic Broadcast Encryption with Constant-

Size Ciphertexts or Decryption Keys. In Pairing’07, LNCS 4575, Springer, pp. 39–59, 2007.

26. C. Delerabl´ee and D. Pointcheval. Dynamic threshold public-key encryption. In Crypto’08, LNCS 5157, Springer,

pp. 317–334, 2008.

27. K. Emura, A. Miyaji, A. Nomura, K. Omote, M. Soshi. A Ciphertext-Policy Attribute-Based Encryption Scheme

with Constant Ciphertext Length. In ISPEC ’09, LNCS 5451, pp. 13–23, 2009.

28. V. Goyal, O. Pandey, A. Sahai, B. Waters. Attribute-based encryption for ﬁne-grained access control of encrypted

data. In ACM CCS’06, pp. 89–98, 2006.

29. V. Goyal, A. Jain, O. Pandey, A. Sahai. Bounded Ciphertext Policy Attribute Based Encryption. ICALP (2)

2008, LNCS 5126, pp. 579–591, 2008.

30. J. Herranz, F. Laguillaumie, C. R`afols. Constant-Size Ciphertexts in Threshold Attribute-Based Encryption. In

PKC’10, LNCS 6056, Springer, 2010.

31. J. Katz, A. Sahai, B. Waters. Predicate Encryption Supporting Disjunctions, Polynomial Equations, and Inner

Products. In Eurocrypt’08, LNCS 4965, pp. 146-162, 2008.

32. A. Lewko, A. Sahai, B. Waters. Revocation Systems with Very Small Private Keys. In IEEE Symposium on

Security and Privacy (S&P) 2010.

33. A. Lewko, T. Okamoto, A. Sahai, K. Takashima, B. Waters. Fully Secure Functional Encryption: Attribute-
Based Encryption and (Hierarchical) Inner Product Encryption. In Eurocrypt’10, LNCS 6110, pp. 62–91, 2010.

34. M. Naor. On Cryptographic Assumptions and Challenges. In Crypto’03, LNCS 2729, pp. 96–109, 2003.
35. M. Naor, B. Pinkas. Eﬃcient Trace and Revoke Schemes. In Financial Cryptography 2000, LNCS 1962, pp. 1-20,

2000.

36. R. Ostrovsky, A. Sahai, B. Waters. Attribute-based encryption with non-monotonic access structures. In ACM-

CCS’07, pp. 195–203, 2007.

37. R. Sakai, M. Kasahara. ID-based Cryptosystems with Pairing on Elliptic Curve. Cryptology ePrint Archive:

Report 2003/054, 2003.

38. A. Sahai, B. Waters. Fuzzy Identity-Based Encryption In Eurocrypt’05, LNCS 3494, pp. 457–473, 2005.
39. A. Shamir. How to share a secret. In Communications of the ACM, vol. 22, pp. 612–613, 1979.
40. A. Shamir. Identity-Based Cryptosystems and Signature Schemes. In Crypto’84, LNCS 196, pp. 47–53, 1984.
41. T. Okamoto, K. Takashima. Fully secure functional encryption with general relations from the Decisional Linear

assumption. In Crypto’10, LNCS 6223, pp. 191-208, 2010.

42. B. Waters. Ciphertext-Policy Attribute-Based Encryption: An Expressive, Eﬃcient, and Provably Secure Real-

ization. In PKC 2011, LNCS 6571, pp. 53–70, 2011.

43. S. Yamada, N. Attrapadung, G. Hanaoka, N. Kunihiro. Generic Constructions for Chosen-Ciphertext Secure

Attribute Based Encryption. In PKC 2011, LNCS 6571, pp. 71–89, 2011.

A Variant: KP-ABE with Labeling

We re-formalize the KP-ABE deﬁnition of [41] in our context as follows. Intuitively, the diﬀerence
from normal KP-ABE is that an attribute is required to be labeled with a number j ∈ [1, n] and
that each attribute in the set associated to a ciphertext is required to be labeled uniquely, namely
1 to n. The scheme of [41] further restricts the maximum repetition allowed for labels in one policy,
which we denote by ϕ in Table 2.

Deﬁnition 11 (KP-ABE with labeling). Let U be an attribute space and let a positive integer
n ∈ N. Deﬁne U (cid:48) = {(j, u) | j ∈ [1, n], u ∈ U }. Deﬁne the ciphertext index domain as

ΣKP(cid:48)

e = {{(1, u1), . . . , (n, un)} | u1, . . . , un ∈ U }.

29

A KP-ABE with labeling for a collection AS (cid:48) of access structures over U (cid:48) is a functional encryption
for RKP(cid:48)

(A, ω) = 1 iﬀ ω ∈ A (for ω ∈ ΣKP(cid:48)

e → {0, 1} deﬁned by RKP(cid:48)

: AS (cid:48) × ΣKP(cid:48)

, A ∈ AS (cid:48)).

e

We observe that KP-ABE with large universe U = {0, 1}∗, e.g., [28, 36] and ours, implies KP-
ABE with labeling. This is since U (cid:48) ⊂ U , ΣKP(cid:48)
⇔ RKP holds
e ⊂ ΣKP
and the implication comes from the embedding lemma [13, 5]. To the best of our knowledge, the
converse is yet known to hold.

k , and RKP(cid:48)

k ⊂ ΣKP

, ΣKP(cid:48)

e

We now brieﬂy propose a KP-ABE that conforms with the normal deﬁnition by modifying [41].
We construct by instantiating the general KP-FE scheme of [41] with d = 1, and with the inner
product relation being instantiated to IBBE, similarly as we did in Section 4.3, and setting the
bound ϕ = n.

B The Boneh-Hamburg Spatial Encryption and IBBE Schemes

We recall the concept of spatial encryption [13]. For a matrix M ∈ Zn×d
p}. Let Vn ⊆ 2(Zn
considers the aﬃne space Aﬀ(M, (cid:126)c) = {M (cid:126)w + (cid:126)c | (cid:126)w ∈ Zd
aﬃne spaces inside Zn

p . That is, Vn is deﬁned as

p

and a vector (cid:126)c ∈ Zn
p , one
p ) be the collection of all

Vn = {Aﬀ(M, (cid:126)c) | M ∈ Mn×d, c ∈ Zn

p , d ≤ n},

where Mn×d is the set of all n × d matrices in Zp.

In a spatial encryption scheme, private keys correspond to aﬃne subspaces and ciphertexts
are associated with a vector and can be decrypted by any private key associated with a subspace
containing that vector. In addition, a private key corresponding to an aﬃne subspace V1 allows
deriving (using algorithm Delegate below) a private key for any subspace V2 such that V2 ⊂ V1.

In [13], Boneh and Hamburg gave a construction of spatial encryption with short ciphertexts.

It is inspired by the Boneh-Boyen-Goh hierarchical identity-based encryption scheme [9].

(cid:73) Setup(λ, n): given a security parameter λ ∈ N and a maximal dimension n ∈ N for aﬃne
subspaces, choose prime-order bilinear groups (G, GT ) and g R← G. Choose α, α0
R← Zp and a vector
(cid:126)α = (α1, . . . , αn)(cid:62) R← Zn
p to compute h0 = gα0, (cid:126)H = g(cid:126)α and e(g, g)α. The master public key is
mpk = (g, e(g, g)α, h0, (cid:126)H = g(cid:126)α) while the master secret key is msk = ((cid:126)α, α0, α).
(cid:73) Keygen(msk, V ): to generate a key for an aﬃne space V = Aﬀ(M, (cid:126)x), choose r R← Z∗

p and compute

KV = (K1, K2, K3) = (cid:0)gα · hr

0 · gr(cid:104)(cid:126)x,(cid:126)α(cid:105), gr, grM (cid:62)(cid:126)α(cid:1)

(cid:73) Delegate(msk, V1, KV1, V2): takes as input two subspaces V1 = Aﬀ(M1, (cid:126)x1), V2 = Aﬀ(M2, (cid:126)x2). It
outputs ⊥ if V2 (cid:54)⊂ V1. Otherwise, we must have M2 = M1T and (cid:126)x2 = (cid:126)x1 + M1(cid:126)y for some eﬃciently
computable matrix T and vector (cid:126)y. Given KV1 = (K1, K2, K3), these allow computing

KV2 = (cid:0)K1 · Ky(cid:62)
3
= (cid:0)gα · hr(cid:48)

· hr1
0 · gr(cid:48)(cid:104) (cid:126)x2,(cid:126)α(cid:105), gr(cid:48)

0 · gr1(cid:104) (cid:126)x2,(cid:126)α(cid:105), K2 · gr1, KT (cid:62)
, gr(cid:48)M (cid:62)

2 (cid:126)α(cid:1),

3

· gr1M (cid:62)

2 (cid:126)α(cid:1)

where r(cid:48) = r + r1, for some randomly drawn r1
(cid:73) Encrypt(mpk, (cid:126)x, M): to encrypt M ∈ GT for the vector (cid:126)x ∈ Zn

R← Zp.

C = (C0, C1, C2) = (cid:0)m · e(g, g)αs, gs, hs

p , choose s R← Zp and compute
0 · gs(cid:104)(cid:126)x,(cid:126)α(cid:105)(cid:1)

30

(cid:73) Decrypt(mpk, V, KV , (cid:126)x, C): parse C as (C0, C1, C2) and KV as (K1, K2, K3). Compute the plain-
text as M = C0 · e(C2, K2)/e(C1, K1).

The Boneh-Hamburg IBBE is a particular case of the spatial encryption primitive and its

speciﬁcation is as follows.

(cid:73) Setup(λ, n): given a security parameter λ ∈ N and an integer n ∈ N such that n − 1 is the
maximal number of receivers per ciphertext, choose bilinear groups (G, GT ) and g R← G. Choose
R← G as well a vector (cid:126)h = (h1, . . . , hn)(cid:62) R← Gn such that hi = gai for i = 1, . . . , n with
h0
(cid:126)a = (a1, . . . , an)(cid:62) R← Zn
p and compute e(g, g)α. The master public key is
mpk = (cid:0)g, e(g, g)α, h0, (cid:126)h = g(cid:126)a(cid:1). while the master secret key is msk = ((cid:126)a, α).
(cid:73) Keygen(msk, ID): to generate a private key for an identity ID, choose r R← Z∗

p . Finally, pick α R← Z∗

p and compute a tuple

KID = (K1, K2, T1, . . . , Tn−1) = (cid:0)gα · hr

0, gr, hr

2 · h−ID·r
n · h−ID·r
1
n−1
ID·(cid:126)a, for some matrix MID ∈ Zn×(n−1)

, . . . , hr

(cid:1)

for which (T1, . . . , Tn−1)(cid:62) can be written gr·M (cid:62)
(deﬁned below).
(cid:73) Encrypt(mpk, S, M): to encrypt M ∈ GT for the receiver set S = {ID1, . . . , IDq}, where q ≤ n − 1,
1. Expand the polynomial P [Z] = (cid:81)
IDi∈S(Z − IDi) into P [Z] = ρq+1Zq + ρqZq−1 + · · · + ρ2Z + ρ1.
2. Pick s R← Z∗

p

p and compute

C = (C0, C1, C2) =

(cid:16)

M · e(g, g)α·s, gs, (cid:0)h0 · hρ1

1 · · · hρq+1

q+1

(cid:1)s(cid:17)

.

(cid:73) Decrypt(msk, KID, C): parse S as {ID1, . . . , IDq}, the ciphertext C as (C0, C1, C2) and KID as

KID = (K1, K2, T1, . . . , Tn−1) ∈ Gn+1.
1. Let i ∈ {1, . . . , q} be the position of ID in S. Expand Pi[Z] = (cid:81)

IDj ∈S\{IDi}(Z − IDj) into

Pi[Z] = y(i)

q Zq−1 + y(i)

q−1Zq−2 + · · · + y(i)

2 Z + y(i)

1

and compute (DID, dID) ∈ G2 as
(DID, dID) = (cid:0)K1 · T y(i)

1

1

· T y(i)

2

2

· · · T y(i)

q

q

, K2

(cid:1) =

(cid:16)

2 · (cid:0)h0 · hρ1
gα

1 · · · hρq+1

q+1

(cid:1)r, gr(cid:17)

where ρ1, . . . , ρq+1 are the coeﬃcients of the polynomial P [Z] (calculated as per step 1 of the
encryption algorithm).
2. Recover M = C0 · e(cid:0)C1, DID

(cid:1)−1 · e(cid:0)C2, dID

(cid:1).

To explain the ﬁrst step of the decryption algorithm, one observes that, for any two polynomials
1 , the coeﬃcients of their product

q−1Zq−2 + · · · + y(i)

q Zq−1 + y(i)

2 Z + y(i)

(Z − ID) and Pi[Z] = y(i)
P [Z] = (Z − ID)Pi[Z] = (cid:80)q+1

i=1 ρiZi−1 are given by


−ID

(cid:126)ρ = (cid:0)ρ1 ρ2 · · · ρq+1

(cid:1)(cid:62) = MID · (cid:126)y =

1 −ID

1 −ID
. . .

. . .










31



·










1 −ID
1









,









y(i)
1
y(i)
2
...
y(i)
q

where MID ∈ Z(q+1)×q

p

. Since the latter matrix is such that

M (cid:62)

ID · (cid:126)a|q+1 = M (cid:62)
ID ·








a1
a2
...
aq+1








=








a2 − ID · a1
a3 − ID · a2
...
aq+1 − ID · aq








,

for each private key KID, the delegation components satisfy

(T1, . . . , Tq)(cid:62) = (cid:0)hr

2 · h−ID·r
1

, hr

3 · h−ID·r
2

, . . . , hr

q+1 · h−ID·r
q

(cid:1)(cid:62) = grM (cid:62)

1 ·(cid:126)a.

Therefore, since ρ = MID · (cid:126)y, we have

(h0 ·

q+1
(cid:89)

k=1

hρk
k )r = hr

0 · gr·(cid:126)ρ(cid:62)·(cid:126)a|q+1 = hr

0 · gr(cid:126)y(cid:62)·M (cid:62)

ID·(cid:126)a|q+1 = hr

0 · T y(i)

1

1

· · · T y(i)

q

q

which explains why (DID, dID) are correctly calculated at step 1 of the decryption algorithm. To
explain step 2 of the decryption algorithm, we note that, for each ID ∈ S, the pair (DID, dID) satisﬁes

e(DID, g) = e(g, g)α · e(h0 · hρ1

1 · · · hρq+1

q+1 , dID)

(9)

By raising both members of (9) to the power s ∈ Z∗
we see why M can be recovered at decryption.

p, where s is the random encryption exponent,

The security of this scheme was proved [13] in the selective-ID model under the n-DBDHE

assumption. The construction is easily seen to ﬁt the general IBBE template.

The security of the (somewhat simpler) IBBE scheme of section 4.3 under the n-DBDHE
assumption follows from the fact that the underlying inner product encryption scheme can be
casted as an instance of the above spatial encryption system. Indeed, as shown in [5], a vec-
tor (cid:126)X = (x1, . . . , xn)(cid:62) of key attributes can be mapped onto a (n − 1)-dimension aﬃne space
V (cid:126)X = Aﬀ(M (cid:126)X ,(cid:126)0n) = {M (cid:126)X (cid:126)w + (cid:126)0n | (cid:126)w ∈ Zn−1
(cid:18)− x2
x1

} with the matrix M (cid:126)X ∈ Zn×(n−1)

· · · − xn
x1

(cid:19)

p

p

.

M (cid:126)X =

− x3
x1
In−1

From there, it is easy to see that, for any vector (cid:126)Y = (y1, . . . , yn)(cid:62), we have the equivalence
(cid:104) (cid:126)X, (cid:126)Y (cid:105) = 0 ⇔ (cid:126)Y ∈ V (cid:126)X , which is immediate from

(cid:104) (cid:126)X, (cid:126)Y (cid:105) = 0 ⇔ y1 = y2 · (−

x2
x1

) + · · · + yn · (−

xn
x1

)

⇔ (cid:126)Y = M (cid:126)X · (y2, . . . , yn)(cid:62) ⇔ (cid:126)Y ∈ V (cid:126)X .

(10)

(11)

32
