# Ioannis Rouselakis

Copyright

by

Ioannis Rouselakis

2013

The Dissertation Committee for Ioannis Rouselakis
certiﬁes that this is the approved version of the following dissertation:

Attribute-Based Encryption: Robust

and Eﬃcient Constructions

Committee:

Brent Waters, Supervisor

Yevgeniy Dodis

Greg Plaxton

Vitaly Shmatikov

Emmett Witchel

David Zuckerman

Attribute-Based Encryption: Robust

and Eﬃcient Constructions

by

Ioannis Rouselakis, B.E.

DISSERTATION

Presented to the Faculty of the Graduate School of

The University of Texas at Austin

in Partial Fulﬁllment

of the Requirements

for the Degree of

DOCTOR OF PHILOSOPHY

THE UNIVERSITY OF TEXAS AT AUSTIN

August 2013

Acknowledgments

I wish to thank my advisor, Brent Waters, for the invaluable advice and con-

tinuous trust he bestowed upon me during my time at UT. I would also wish

to thank Allison Lewko for our collaboration in various works, one of which is

included in this thesis, and for her valuable feedback. In addition, I would like

to thank my collaborators for the published works during my PhD: Omkant

Pandey, Yevgeniy Dodis, and Sherman Chow.

I would like to show my appreciation to my numerous friends who

showed me great hospitality and helped me enjoy life in Austin in its fullest:

Christos Argyropoulos, Dimitris Prountzos, Theoﬁlos Giagmouris, and espe-

cially, Thekla Boutsika, who was the best and most giving neighbor and friend.

I wish to thank my parents, Litsa and Kostas, for everything they have done.

If it wasn’t for them, I would not be here today. Last but not least, I would

like to express my gratitude to my girlfriend, Helen Costa, for supporting me

unconditionally and sharing with me a happy life.

iv

Attribute-Based Encryption: Robust

and Eﬃcient Constructions

Publication No.

Ioannis Rouselakis, Ph.D.

The University of Texas at Austin, 2013

Supervisor: Brent Waters

Attribute-based encryption is a promising cryptographic primitive that

allows users to encrypt data according to speciﬁc policies on the credentials of

the recipients. For example, a user might want to store data in a public server

such that only subscribers with credentials of speciﬁc forms are allowed to

access them. Encrypting the data once for each party is not only impractical

but also raises important privacy issues. Therefore, it would be beneﬁcial to

be able to encrypt only once for all desired parties. This is achievable by

attribute-based encryption schemes, which come into several types and are

applicable to a wide range of settings.

Several attribute-based encryption schemes have been proposed and

studied with a wide range of characteristics. For example, initial construc-

tions proved to be signiﬁcantly more challenging than constructing traditional

v

public-key encryption systems and they imposed restrictions on the expres-

siveness of the Boolean formulas used during encryption. For several proposed

schemes the total number of attributes was ﬁxed during setup, while others al-

lowed any string to be used as attribute (“large universe” constructions), but

with considerable weaker security guarantees. Furthermore, these ﬁrst con-

structions, although polynomial time, were impractical for wide deployment.

This thesis is motivated by two main goals for ABE schemes: robustness

and eﬃciency. For robustness, we propose a novel construction that achieves

strong security guarantees and at the same time augments the capabilities of

previous schemes. More speciﬁcally, we adapt existing techniques to achieve

leakage-resilient ABE schemes with augmented robustness features making

no compromises on security. For the second direction, our goal is to create

practical schemes with as many features as possible, such as “large universe”

and multi-authority settings. We showcase these claims with working imple-

mentations, benchmarks, and comparisons to previous constructions. Finally,

these constructions lead us to new directions that we propose and intend to

investigate further.

vi

Table of Contents

Acknowledgments

Abstract

List of Tables

List of Figures

Abbreviations

Notation

Chapter 1.

Introduction

tionalities

1.1 Brief History of Attribute-Based Encryption and Related Func-
. . . . . . . . . . . . . . . . . . . . . . . . . . . . .
1.2 Brief Overview of Side-Channel Attacks and Leakage Resilience
1.3 Summary of Our Results . . . . . . . . . . . . . . . . . . . . .
1.4 Related Work . . . . . . . . . . . . . . . . . . . . . . . . . . .
1.5 Organization . . . . . . . . . . . . . . . . . . . . . . . . . . . .

Chapter 2. Background

2.1 Access Structures & Linear Secret Sharing Schemes

. . . . . .
2.1.1 Multi-Authority Attributes . . . . . . . . . . . . . . . .
2.1.2 Converting Monotone Boolean Formulas to Share Gener-
. . . . . . . . . . . . . . . . . . . . . . .

ating Matrices

iv

v

xi

xii

xiii

xiv

1

3
7
9
19
22

24
24
27

27

vii

2.2 Leakage Models . . . . . . . . . . . . . . . . . . . . . . . . . .
2.3 Overview of Dual System Encryption . . . . . . . . . . . . . .

Chapter 3. Bilinear Groups

3.1 Abstract Properties of Bilinear Groups

. . . . . . . . . . . . .
3.1.1 Prime Order Bilinear Groups . . . . . . . . . . . . . . .
. . . . . . . . . . . .
3.1.2 Composite Order Bilinear Groups
3.2 Computational Assumptions . . . . . . . . . . . . . . . . . . .
3.2.1 Three q-Type Assumptions on Prime Order Groups . . .
The q-DPBDH1 Assumption . . . . . . . . . . . . . . . .
The q-DPBDH2 Assumption . . . . . . . . . . . . . . . .
The q-DPBDH3 Assumption . . . . . . . . . . . . . . . .
3.2.2 Three Subgroup Decision Assumptions on Composite Or-
der Groups . . . . . . . . . . . . . . . . . . . . . . . . .
The Comp1 Assumption . . . . . . . . . . . . . . . . . .
The Comp2 Assumption . . . . . . . . . . . . . . . . . .
The Comp3 Assumption . . . . . . . . . . . . . . . . . .
. . .
3.3.1 Elliptic Curves . . . . . . . . . . . . . . . . . . . . . . .
3.3.2 Tate-Lichtenbaum Pairing over Finite Fields . . . . . . .
3.3.3 Supersingular Curves and Distortion Maps
. . . . . . .
3.3.4 Prime vs Composite Order Group Operations . . . . . .

3.3 Implementation of Bilinear Groups using Elliptic Curves

30
32

40
41
41
42
44
45
46
47
48

48
50
50
50
51
51
52
54
54

Chapter 4.

Identity and Attribute-Based Encryption Systems 57
57
59
59
60
61
63

4.1 IBE Deﬁnition . . . . . . . . . . . . . . . . . . . . . . . . . . .
4.1.1 Dual System IBE . . . . . . . . . . . . . . . . . . . . . .
4.2 ABE Deﬁnitions . . . . . . . . . . . . . . . . . . . . . . . . . .
4.2.1 Ciphertext-Policy ABE . . . . . . . . . . . . . . . . . .
4.2.2 Key-Policy ABE . . . . . . . . . . . . . . . . . . . . . .
4.2.3 Multi-Authority ABE . . . . . . . . . . . . . . . . . . .
4.2.4 Small Universe, Large Universe, and Unbounded Con-
structions . . . . . . . . . . . . . . . . . . . . . . . . . .
4.2.5 Dual System CP-ABE . . . . . . . . . . . . . . . . . . .

65
67

viii

4.3 Security Notions . . . . . . . . . . . . . . . . . . . . . . . . . .
4.3.1 CP-ABE Security Notions . . . . . . . . . . . . . . . . .
4.3.2 KP-ABE Security Notions . . . . . . . . . . . . . . . . .
4.3.3 Multi-Authority Static Security . . . . . . . . . . . . . .
4.3.4 IBE Leakage-Resilient Adaptive Security . . . . . . . . .
4.3.5 CP-ABE Leakage-Resilient Adaptive Security . . . . . .
4.3.6 Three Properties for Leakage-Resilient Adaptive Security
4.4 Continual Leakage for IBE and ABE . . . . . . . . . . . . . .
4.4.1 Leakage from Updates . . . . . . . . . . . . . . . . . . .

68
68
70
71
73
79
82
89
98

Chapter 5. Part I: Leakage-Resilient IBE and CP-ABE Systems 99
100
5.1 Leakage-Resilient IBE . . . . . . . . . . . . . . . . . . . . . . .
100
5.1.1 Construction . . . . . . . . . . . . . . . . . . . . . . . .
103
5.1.2 Semi-Functionality . . . . . . . . . . . . . . . . . . . . .
105
5.1.3 Continual Leakage . . . . . . . . . . . . . . . . . . . . .
105
5.1.4 Security . . . . . . . . . . . . . . . . . . . . . . . . . . .
121
5.2 Leakage-Resilient CP-ABE . . . . . . . . . . . . . . . . . . . .
121
5.2.1 Construction . . . . . . . . . . . . . . . . . . . . . . . .
123
5.2.2 Semi-Functionality . . . . . . . . . . . . . . . . . . . . .
125
. . . . . . . . . . . . . . . . . . . . . . .
5.2.3 Security Proof
141
5.3 Leakage Fraction . . . . . . . . . . . . . . . . . . . . . . . . .

Chapter 6. Part II: Three Practical Constructions

6.1 A Large-Universe KP-ABE System . . . . . . . . . . . . . . .
6.1.1 Construction . . . . . . . . . . . . . . . . . . . . . . . .
. . . . . . . . . . . . . . . . . . . . . . .
6.1.2 Security Proof
6.2 A Large-Universe CP-ABE System . . . . . . . . . . . . . . .
6.2.1 Construction . . . . . . . . . . . . . . . . . . . . . . . .
. . . . . . . . . . . . . . . . . . . . . . .
6.2.2 Security Proof
6.3 A Large-Universe Multi-Authority CP-ABE System . . . . . .
6.3.1 Construction . . . . . . . . . . . . . . . . . . . . . . . .
. . . . . . . . . . . . . . . . . . . . . . .
6.3.2 Security Proof

143
143
144
146
151
151
153
161
162
165

ix

Chapter 7.

Implementations and Benchmarks

7.1 Charm Framework
. . . . . . . . . . . . . . . . . . . . . . . .
7.2 Implementation Details . . . . . . . . . . . . . . . . . . . . . .
7.3 Benchmarks KP-ABE and CP-ABE . . . . . . . . . . . . . . .
7.4 Group Operations (Asymptotic) for KP-ABE and CP-ABE . .
7.5 Benchmarks MA-CP-ABE . . . . . . . . . . . . . . . . . . . .

Chapter 8. Other Work and Future Directions

8.1 Other Work . . . . . . . . . . . . . . . . . . . . . . . . . . . .
8.2 Future Directions . . . . . . . . . . . . . . . . . . . . . . . . .

Appendices

Appendix A. Generic Security of the Assumptions

A.1 Two General Theorems . . . . . . . . . . . . . . . . . . . . . .
A.2 Proofs of Security in the Generic Group Model . . . . . . . . .

Appendix B. Proofs of Various Lemmas Used

B.1 A Useful Lemma for Leakage Analysis . . . . . . . . . . . . . .
B.2 Proof of claim 6.4 . . . . . . . . . . . . . . . . . . . . . . . . .

Appendix C. Source Code

C.1 KP-ABE scheme of Sec. 6.1 . . . . . . . . . . . . . . . . . . .
C.2 CP-ABE scheme of Sec. 6.2 . . . . . . . . . . . . . . . . . . .
C.3 MA-CP-ABE scheme of Sec. 6.3 . . . . . . . . . . . . . . . . .
C.4 Implementation of Dual Vector Spaces . . . . . . . . . . . . . .

Index

Bibliography

Vita

x

176
176
177
178
179
179

185
185
188

189

190
191
195

200
200
201

206
206
211
217
224

229

230

244

List of Tables

3.1 Two Types of Supersingular Elliptic Curves
. . . . . . . . . .
3.2 Timing Results on Prime and Composite Order Groups . . . .

55
56

5.1 Leakage fractions of our IBE and CP-ABE schemes . . . . . .

142

7.1 Approximate security level of Charm ECC groups
177
180
7.2 Timing Results of our KP-ABE and CP-ABE Schemes
7.3 Asymptotic Complexity of our KP-ABE and CP-ABE Schemes 181
7.4 Timing Results of our MA-CP-ABE scheme and two single au-
thority schemes . . . . . . . . . . . . . . . . . . . . . . . . . .

. . . . . . .
. . . .

184

A.1 Exponent Table for the q-DPBDH1 Assumption . . . . . . . .
A.2 Exponent Table for the q-DPBDH2 Assumption . . . . . . . .

196
198

xi

List of Figures

2.1 Tree representation for the formula F . . . . . . . . . . . . . .
2.2 Access Policy for the formula F . . . . . . . . . . . . . . . . .

29
29

6.1 Unreconstructible Key Components by the Simulator . . . . .
6.2 Transformation of the policy matrix A . . . . . . . . . . . . .

157
167

B.1 Blockwise inversion formula . . . . . . . . . . . . . . . . . . .

204

xii

Abbreviations

The following abbreviations are used throughout the thesis.

PPT
IBE
HIBE
ABE
CP-ABE
KP-ABE
MA-CP-ABE

LSSS

Probabilistic Polynomial Time
Identity-Based Encryption
Hierarchical Identity-Based Encryption
Attribute-Based Encryption
Ciphertext-Policy Attribute-Based Encryption
Key-Policy Attribute-Based Encryption
Multi - Authority Ciphertext - Policy Attribute -
Based Encryption
Linear Secret-Sharing Scheme

xiii

Notation

The following standard notation is used throughout the thesis. Other notation

will be introduced close to the section being used.

N, Z
F, Fq
G, H, GT , . . .
1, 1G, 1H, 1GT , . . .
e(g, h)

A, A∗, Ai
U, UΘ

λ ∈ N

(cid:107)p(cid:107)

|S|

poly(λ)

Natural numbers and integers, respectively.

General ﬁeld and ﬁeld of order q, respectively.

Various (multiplicative) groups.

The identity element of various groups.
The bilinear mapping e : G × G → GT , where
g, h ∈ G.

Access structures.

Universe of attributes and universe of authorities,
respectively.

Security parameter of our schemes.
The number of bits of p ∈ N, i.e. (cid:107)p(cid:107) = (cid:98)log2 p(cid:99)+1
for p ≥ 1.

The number of elements of the set S.

A polynomially bounded function in λ. Namely,
there exists a constant c > 0 s.t. poly(λ) ≤ λc
for suﬃciently large λ.

xiv

negl(λ)

[n]

[n1, n2, . . . nk]

Zp

Zm×n
p

(cid:104)(cid:126)v1, (cid:126)v2(cid:105)

A, B, C

Alg, Setup, . . .

s ..= Alg(args)

s R← Alg(args)

s R← S

R← S

s1, s2, . . . , sk
{Xi}i∈[n]

A negligible function in λ. Namely, for every con-
stant c > 0 it is true that negl(λ) ≤ λ−c for suﬃ-
ciently large λ.
The set {1, 2, . . . , n}, where n ∈ N.

The set [n1]×[n2]×. . .×[nk], where n1, n2, . . . , nk ∈
N.
Integers modulo p ∈ N i.e. the set {0, 1, 2, . . .,
p − 1}.
Matrices of dimension m × n with elements in Zp.
Special subsets are the set of row vectors of length
n: Z1×n
, and the set of column vectors of length
p
n: Zn×1
.
p

The inner product of the vectors (cid:126)v1 and (cid:126)v2 of same
length. Each of them can be either a row or a
column vector.

PPT adversaries modeled as probabilistic interac-
tive Turing machines. Typically, A denotes the
attacker, B the simulator, and C the challenger.

Polynomial - time algorithms (possibly probabilis-
tic).

Setting the variable s to the result of the determin-
istic polynomial-time algorithm Alg run on inputs
args.

Setting the variable s to the result of the proba-
bilistic polynomial-time algorithm Alg run on in-
puts args and uniformly sampled random coins.

Setting the variable s to a uniformly random ele-
ment of the set S.
R← S, s2

R← S, . . ., sk

Same as s1

R← S.

The collection of terms X1, X2, . . . , Xn.

xv

(cid:110)

Xi

R← Alg(args)

(cid:111)

i∈[n]

(cid:110)

Xi

R← S

(cid:111)

i∈[n]

⊥

u(cid:126)a

(cid:126)ua

en((cid:126)u1, (cid:126)u2)

(cid:126)u1 ∗ (cid:126)u2

The collection of terms X1, X2, . . . , Xn, where each
term is set to the result of the PPT algorithm Alg
run on inputs args and uniformly sampled random
coins, independently sampled on each call of the
algorithm.

The collection of terms X1, X2, . . . , Xn, where each
term is set to a uniformly random element of the
set S, independently from the rest.

n).

1, ua

2, . . . , ua

Dummy value denoting a failed operation or “no
result”.
With u ∈ G and (cid:126)a ∈ Zn, we deﬁne u(cid:126)a =
(ua1, ua2, . . . , uan).
With (cid:126)u = (u1, u2, . . . , un) ∈ Gn and a ∈ Z, we
deﬁne (cid:126)ua := (ua
With (cid:126)u1 = (u11,u12,. . .,u1n)∈ Gn and (cid:126)u2 =
. . ., u2n) ∈ Gn, we deﬁne the multi
(u21, u22,
- dimensional bilinear pairing as en((cid:126)u1, (cid:126)u2) =
(cid:81)n
i=1 e(u1i, u2i) ∈ GT , where e : G × G → GT
is the bilinear mapping of G and the product is
the group operation of GT .
With (cid:126)u1 = (u11, u12, . . . , u1n) ∈ Gn and (cid:126)u2 =
(u21, u22, . . . , u2n) ∈ Gn, we deﬁne the component-
wise multiplication (group operation) of the two
vectors. That is, (cid:126)u3 = (cid:126)u1 ∗ (cid:126)u2 ∈ Gn if and only if
for all i ∈ [n]: u3i = u1i · u2i where · denotes the
group operation.

xvi

CHAPTER 1

Introduction

Traditional public key cryptography has provided users with ways to achieve

secure communication over a public channel. After the seminal work of Gold-

wasser and Micalli, the security notions needed for public key systems were

formalized and opened the way for provably fully secure systems even against

extremely powerful adversaries. Even if these adversaries could deploy chosen

plaintext (or chosen ciphertext) attacks on a polynomial number of messages

(or ciphertexts), the security proofs showed that no information can be ex-

tracted from the challenge plaintext.

However with the wide expansion of the world wide web and the need for

secure communication in a wide network of users, each with complex creden-

tials, various researchers suggested the use of extended functionalities, which

would exceed the features of public key encryption in various ways. For ex-

ample, if the sender of the message wants to post his ciphertext on a public

1

bulletin board such that only the parties with the required credentials being

able to decrypt, he would have to retrieve the public key of each party with

the required credentials and create a separate ciphertext for each.

This approach suﬀers from three main drawbacks making it inapplicable

to real world large scale networks. The ﬁrst one is the obvious ineﬃcient

procedure of having to encrypt separately for each speciﬁc user. The number

of users with the required credential might be prohibitively large. The second

major drawback is the privacy issues raised when any user of the system is

allowed to scan or acquire the credentials of any other user. It might be the

case that these credentials are supposed to be conﬁdential and not publicly

available. Finally, in the common case that a new user is added with the

required credentials, the encryptor has to re-encrypt his message under the

public key of the new user. This places a large burden on the encrypting parties

to store their plaintexts and continuously update their posted ciphertexts.

Attribute-based encryption (ABE) is a cryptographic primitive that

addresses to the fullest the above issues and ﬁnds applications to a wide range

of settings, from regular users over the world wide web to large multi structural

corporations. It was a notion introduced by Sahai and Waters [99] that relates

the cryptographic components with attribute sets, corresponding to available

credentials for users, and access policies, corresponding to the possibly complex

restrictions that the credentials have to satisfy.

In the most common form

of ABE, the ciphertext-policy ABE (CP-ABE), the secret key of each user is

associated with a set of attributes/credentials and each ciphertext is associated

2

with a policy on the universe of credentials. If the policy is satisﬁed by the set

of credentials of the key, then the owner of this key can decrypt successfully the

ciphertext. The second form of ABE is the key-policy ABE (KP-ABE), where

each key is associated with a policy on the attribute sets and each ciphertext

with a set of attributes. As in the former setting, if the policy of the key is

satisﬁed by the set of credentials of the ciphertext, then decryption is possible.

The main objectives of this work are to expand the state-of-the-art

ABE systems towards more eﬃcient and more robust constructions. The ﬁrst

goal aims at “bringing ABE to practice” through constructions that work with

the fastest possible cryptographic components, achieve advanced features, such

as large-universe and multi-authority settings, and admit the fewest possible

compromises in provable security. The second part of this thesis provides a

fully secure ABE construction that achieves resilience against extensive side-

channel attacks and showcases the use of the dual system encryption frame-

work towards a novel direction. Namely, it shows how this framework is not

only useful for providing full security, as presented in past works, but also for

contributing to the orthogonal feature of leakage resilience.

1.1 Brief History of Attribute-Based Encryption and

Related Functionalities

The ﬁrst idea that was directly related to attribute-based encryption,

and the more general notion of functional encryption, was the Identity-Based

Encryption functionality (IBE), introduced by Shamir [100]. To encrypt using

3

an identity-based encryption scheme a user only needs the public parameters

of the scheme and the identity of the recipient, which can be for example his

e-mail address or any arbitrary string. In some sense the “public key” of a

user is his publicly known identity and no information has to be published

by the recipient such as a regular public key, thus alleviating the need for

a public key distribution system. The secret keys for each identity, which

are needed for decrypting the ciphertexts, are generated by a trusted master

authority and given to the corresponding users after authentication by the

authority. The next generalization of IBE was the Hierarchical Identity-Based

Encryption functionality (HIBE) in which a hierarchy is imposed on the set

of users/identities of the system. In these systems, each user can serve as the

trusted authority for a subset of other users by being able to generate secret

keys for them using its own secret key. These users can in turn generate secret

keys for a smaller subset of users using their secret keys, and so on. The master

trusted authority lies at the top of the hierarchy tree and is able to generate

secret keys for all identities.

Attribute-Based Encryption (ABE), introduced by Sahai and Waters

[99], was another generalization of IBE. In its most natural form, called Ci-

phertext - Policy ABE (CP-ABE), each user possesses a set of attributes/cre-

dentials and a secret key corresponding to these attributes. The secret key

is provided by a trusted master authority that authenticates and veriﬁes the

credentials of the users and provides the encryption functionality via a set of

public parameters. The encrypting party can deﬁne any Boolean formula on

4

the set of attributes and produce a ciphertext that is decryptable by only the

users whose credentials satisfy the Boolean formula. This formula is referred

to as the policy of the ciphertext. As a result, the encryptor creates only one

ciphertext for all the target users and is oblivious of their exact identities.

Also, the ciphertext creation is independent of the creation and distribution

of secret keys. New users can acquire additional credentials and they might be

able to legally decrypt the previously created ciphertext. IBE is a special form

of ABE, since it can be seen as an attribute-based system where each user

can acquire only one attribute, his identity, and each ciphertext is build using

a policy that contains only one attribute, the required identity. Finally, we

mention here that all these functionalities are special cases of Functional En-

cryption systems [24], where each secret key and ciphertext is associated with

some information x and y, respectively, and the decryption of the ciphertext

with the secret key outputs the value of a function f (x, y). For example, in

IBE each secret key is associated with an identity ID = x and the ciphertext

with an identity / plaintext pair (ID(cid:48), M ) = y. The function f (x, y) outputs

M if and only if ID = ID(cid:48).

Constructions The ﬁrst construction of identity-based encryption

was given by Boneh and Franklin [20] and presented one of the ﬁrst uses of

bilinear pairing groups in cryptography. The scheme was proved secure in

the random oracle model under a new computational assumption on bilinear

groups. The ﬁrst construction in the standard model was given by Boneh and

Boyen [21], but it was proved secure under a weaker security notion called

5

selective security. The ﬁrst works that provided fully secure IBE construc-

tions were given by Boneh and Boyen [17] and Waters [110]. Both of these

works used the common methodology of partitioning proofs. However the rich

structure of the keys of HIBE and ABE systems imposed an exponential degra-

dation to the security of these schemes using partitioning techniques. The ﬁrst

fully secure constructions were given later along with the development of the

ABE notions.

Prior to our works, several attribute-based encryption schemes have

been proposed in the literature with a wide range of characteristics. The

reﬁnement of the ABE notion was proposed shortly after its introduction in the

work of Goyal et al. [57], where they considered two dual notions. One is the

aforementioned notion of ciphertext-policy ABE, where the users possess a set

of attributes and the ciphertext is tagged with a policy. On the other hand, in

the Key-Policy ABE (KP-ABE), each secret key is tagged by a policy/Boolean

formula while the ciphertext is related to a set of attributes. In that setting,

each user holds a number of secret keys that are tagged with speciﬁc policies,

and he can decrypt the ciphertext if and only if one of his keys has a policy that

is satisﬁed by the ciphertext’s attribute set. At the time of writing this thesis,

most ABE schemes can work natively using any monotone Boolean formula

as a policy. Non monotone Boolean formulas can be simulated by allowing

negative attributes with linear overhead. One exception is the ABE scheme by

Ostrofsky et al. [90] that supports natively non monotone Boolean formulas.

Several selectively-secure ABE schemes were presented in these works and

6

others [35, 56, 112].

The ﬁrst fully secure constructions for HIBE under the standard model

were presented by Waters and Lewko-Waters [72, 111] using the so-called dual

encryption methodology. Using the same techniques Lewko et al. [68] and

Okamoto et al. [86] presented the ﬁrst fully secure ABE schemes. In this the-

sis, among other techniques, we will leverage the same methods to achieve the

orthogonal direction of leakage resilience. Finally, we mention here the sug-

gestion of the multi-authority setting by Sahai and Waters [99], which deﬁnes

the problem of constructing an attribute-based scheme where several inde-

pendent master authorities authorize users for diﬀerent credentials. The ﬁrst

paper to attempt this was by Chase [33]. These constructions allow users to

encrypt data according to policies that contain attributes from diﬀerent con-

trol domains and maps better to the real world, where the credentials of each

user are not all authorized by a central authority. For example, the author-

ity “University of Texas at Austin” might issue secret keys for the attribute

“PhD student”, while the “U.S.A.” authority might issue secret keys for the

attribute “U.S. Citizen”. These systems can be applied to numerous settings

and constituted one of the main directions in “bringing ABE to practice”.

1.2 Brief Overview of Side-Channel Attacks and

Leakage Resilience

Deﬁning and achieving the right security models is crucial to the value

of provably secure cryptography. When security deﬁnitions fail to encompass

7

all of the power of potential attackers, systems which are proven “secure”

may actually be vulnerable in practice. It is often not realistic or desirable to

address such problems solely at the implementation level. For example, public

key cryptography alleviated the need for a hardware-secure communication

channel by allowing users to transmit messages securely using only public

information. Therefore, the ultimate goal of cryptography should be to provide

eﬃcient systems which are proven secure against the largest possible class

of potential attackers. Additionally, these systems should provide the most

advanced functionalities available.

In the recent years, a long line of research is motivated by a variety of

side-channel attacks [12, 13, 18, 19, 49, 58, 65, 66, 81, 96], which allow attackers

to learn partial information about secrets by observing physical properties of

a cryptographic execution. The ﬁrst techniques by Kocher and Boneh et al.

[18, 65] used timing measurements on the machines implementing the crypto-

graphic protocols to extract secret information about the public keys. Other

works like Kocher et al. and Bihma et al. [13, 66] used diﬀerential power anal-

ysis to achieve the same goal. For example by examining the power trace of a

device during elliptic curve operations one was able to extract the bits of the

secret key one by one [14]. Works by Quisquater et al. [96] and Gandolﬁ et al.

[49] used electromagnetic analysis. Finally, the cold-boot attack of Halderman

et al. [58] allows an attacker to learn information about memory contents of a

machine even after the machine is powered down. Following these works the

emergence of leakage-resilient cryptography has led to constructions of many

8

cryptographic primitives which can be proven secure even against adversaries

who can obtain limited additional information about secret keys and other

internal state.

Leakage-resilient cryptography in the strongest security notion (see Sec.

2.2) models a large class of side-channel attacks by allowing the attacker to

specify an eﬃciently computable leakage function f and learn the output of f

applied to the secret key and possibly other internal state at speciﬁed moments

in the security game. Clearly, limits must be placed on f to prevent the

attacker from obtaining the entire secret key and hence easily winning the

game. One approach is to bound the total number of bits leaked over the

lifetime of the system to be signiﬁcantly less than the bit-length of the secret

key [1, 80]. Another approach is to continually refresh the secret key and

bound the leakage between each update (this is called “continual leakage”)

[28, 39]. Both of these approaches have been employed successfully in a variety

of settings, yielding constructions of stream ciphers, signatures, symmetric key

encryption, public key encryption, and identity-based encryption (IBE) which

are leakage-resilient under various models of leakage [1, 4, 5, 27, 28, 30, 36, 38–

40, 43–46, 63, 80, 94].

1.3 Summary of Our Results

Leakage Resilient Constructions The ﬁrst half of the thesis is fo-

cused on resilience against side-channel attacks. Several security notions were

presented to model the real world more closely and resulted in the so-called

9

leakage resilient schemes (Akavia et al. [1]). A scheme which is leakage re-

silient is secure against all polynomial time attackers, who can not only gather

public information about the system (such as public keys and transmitted ci-

phertexts), but they can specify an arbitrary leakage function that acts on the

secret key of the system and receive its output. This function models the afore-

mentioned side-channel attacks and has to satisfy several restrictions that map

closer to the above attacks. For example, the timing measurements or power

dissipation attacks lead to the model “only computation leaks information”

by Micali et al. [77], where the leakage function is applied only on computa-

tions and can act only on the data (secret keys, random coins, etc.) that is

“touched” during these computations. The cold-boot attacks of Halderman

et al. [58] allow the attacker to gather some information from the memory

contents of the machine. This and similar works suggested the need for the

“bounded” and the “continual” leakage models, where the leakage function

is more general and is allowed to act on any data stored in the challenger’s

machine regardless of whether they are used in computations or not. In the

“bounded” model the function’s output size is bounded by a speciﬁc threshold

which is always less than the size of the secret key. If the attacker was able

to acquire the entire secret key he would be able to trivially break the secu-

rity of the scheme. Therefore, the main goal of these schemes is to allow as

much leakage as possible (optimally 1 − ε of the secret key size, where ε is a

very small positive constant), while at the same time remaining secure. In the

“continual” leakage model there exists one (or more) update algorithms that

10

act on the secret parameters and “re-randomize” them suitably. The leakage

function is allowed to act only on the updated versions and the amount of

leakage is bounded only between two updates. The total amount of leakage

can be arbitrary. Several constructions have been presented in this setting

with a diverse variety of features [28, 39].

Following these works we propose several methods to achieve leakage

resilience for a variety of schemes. We present three identity-based encryption

systems that are secure under bounded leakage attacks.

Identity-based en-

cryption is a simpler form of attribute-based encryption where the encryptor

uses only the identity (possibly a string or an email address) of the recipient

in order to encrypt. It is equivalent to the setting where a user owns only one

“attribute”: his name. We use a novel tagging technique to expand the secret

key space such that leakage from the secret key does not give to the attacker

any non-negligible advantage in breaking security of the scheme. This tech-

nique was applied to several non-leakage-resilient schemes to provide schemes

that are provably leakage-resilient. The original systems used random secret

keys with only one degree of freedom, which was explorable to the secret key

holder. This means that the owner of the secret key could re-randomize his

key arbitrarily without knowing the secret parameters of the IBE system (the

master secret key). In this sense the information each key holds is determin-

istic. The new technique we applied was to add another randomness to the

secret keys, called “tag”, coupled with some master secret key terms. As a

result, the secret-key holder cannot anymore re-randomize his key (in this de-

11

gree of freedom). The added randomness allows the simulators of our security

proofs to provide the attacker leaked information from a properly distributed

secret key with a tag of our choice.

This idea of adding additional degrees of freedom to the secret keys

of our systems is used in the main construction of the ﬁrst part of the the-

sis. We utilize the dual system methodology introduced by Waters [111] in

order to provide fully secure constructions of diﬀerent IBE, HIBE, and ABE

schemes. Our idea was to use this methodology to modify existing dual system

encryption system to leakage-resilient ones. We show that the techniques of

dual system encryption naturally lead to leakage resilience. We demonstrate

this by providing leakage-resilient constructions of IBE, HIBE, and ABE sys-

tems which retain all of the desirable features of dual system constructions,

like full security from static assumptions and close resemblance to previous

selectively secure schemes. We present our combination of dual system en-

cryption and leakage resilience as a convenient abstraction and reduce proving

security to the establishment of three properties. Our approach not only com-

bines the beneﬁts of dual system encryption and leakage resilience, but also

qualitatively improves upon the leakage tolerance of previous leakage-resilient

schemes. In particular, our system can tolerate leakage on the master key, as

well as leakage on several keys for each identity (this can be viewed as contin-

ual leakage, where secret keys are periodically updated and leakage is allowed

only between updates, and not during updates). Previous schemes only al-

lowed bounded leakage on one secret key per identity, and allow no leakage on

12

the master key. Some works allowed bounded leakage on each of many keys per

identity, but allowed no leakage on the master key. We develop a simple and

versatile methodology for modifying a dual system encryption construction

and proof to incorporate strong leakage resilience guarantees. The change to

the constructions is minimal, and can be viewed as the adjoining of a separate

piece which does not interfere with the intuitive and eﬃcient structure of the

original system. Essentially, we show that dual system encryption and leakage

resilience are highly compatible, and their combination results in the strongest

security guarantees available for cryptosystems with advanced functionalities.

Eﬃcient Constructions While the dual system framework is highly

useful for the proofs, the current constructions use bilinear groups of large

composite order or a prime order framework, called dual pairing vector spaces

(DPVS) [69, 84–86, 89], that “emulates” the characteristics of the composite

order groups . Computations on group elements of composite order induce

a signiﬁcant overhead on the constructions, since they are inherently slower

than their prime order counter-parts (see Sec. 3.3.4). On the other hand,

DPVS schemes work roughly by substituting a small number of composite

group elements with a vector of suﬃciently high dimension of prime order

group elements. The dimension of the vectors, and thus the number of group

elements, should be high enough (10 ∼ 60) to ensure security. As a result, the

dual system schemes sustain a signiﬁcant eﬃciency overhead in comparison to

prime order ABE constructions.

Therefore, our second line of work focused on bringing attribute-based

13

encryption closer to practical implementations and at the same time providing

novel techniques to achieve augmented features and provable security. The

trade-oﬀ we have to sustain is that relaxed security notions were used due to

the fact that we did not use the dual system methodology and resorted to

older “program and cancel” techniques. More speciﬁcally, we had to embed

the terms of our complexity assumptions into the public parameters of ours

systems in the security proof so that we achieve the necessary calculations.

Our ﬁrst work towards that direction focuses on the “large universe” feature

of the schemes. A common classiﬁcation property of ABE constructions is

whether the attribute set is “small universe” or “large universe”. In “small

universe” constructions the size of the attribute space is polynomially bounded

in the security parameter and the attributes were ﬁxed at setup. Moreover,

the size of the public parameters grew linearly with the number of attributes.

In “large universe” constructions, on the other hand, the size of the attribute

universe can be exponentially large and is thus desirable to have.

Achieving the large universe property can be challenging on its own.

Diﬀerent works either imposed restrictions on the expressiveness of the policies

or were proved secure in the random oracle model. For constructions that

had no bounds on the expressiveness of policies and constant sized public

parameters, the random oracle security model was used. The above restrictions

place undesirable burdens on the deployment of ABE schemes. If the designer

of the system desires the beneﬁts of avoiding the random oracle heuristic, he

has to pick a speciﬁc bound for the expressiveness of the system at the setup

14

time; either the size of the attribute universe or the bound on the policies. If

the bound is too small, the system might exhaust its functionality and will

have to be completely rebuilt. For example, consider the design of a framework

that allows attribute-based encryption in a huge multinational company and

suppose that, as this company expands, a large number of new attributes have

to be added to the system. If this number exceeds the bound set during the

initial deployment of the system, then the company would have to re-deploy

the (expanded) system and possibly re-encrypt all its data spending a huge

amount of expenses. On the other hand, if the bound chosen is too big, the

increased size of the public parameters will impose an unnecessary eﬃciency

burden on all operations. The ﬁrst large universe constructions in the standard

model were presented in the work of Lewko et al. [74]. They presented the

ﬁrst large universe key-policy ABE construction, secure in the standard model

using the dual system framework on composite order groups to prove security.

The system was proved selectively secure under static assumptions.

We aim to get practical large universe ABE schemes by adapting and

expanding the system from this work into the prime order setting. In proving

security we go back to more traditional “program and cancel” techniques in-

stead of the dual system framework. We present two practical large universe

ABE constructions (one ciphertext-policy and one key-policy ABE) in prime

order bilinear groups both selectively secure in the standard model under two

diﬀerent q-type assumptions. Our three main objectives in this work were

large universe constructions, eﬃciency, and security in the standard model.

15

Both schemes support a “large universe” attribute space and their public pa-

rameters consist of a constant number of group elements. No bounds or other

restrictions are imposed on the monotonic Boolean formulas or the attribute

sets used by the algorithms of the schemes; thus eliminating the need for design

decisions at setup. The eﬃciency objective refrained us from using compos-

ite order groups or dual pairing vector spaces, while to achieve security in

the standard model we relied to non-static (q-type) assumptions and selec-

tive notions. These assumptions are non-static in the sense that a polynomial

number of terms is given to the adversary and therefore they are intuitively

stronger than the static ones. However, the polynomial number of terms gives

the ability to the simulator of the proof to embed the additional entropy in

the constant number of public parameters. We showcase diﬀerent techniques

for harnessing the power of these assumptions to achieve our large universe

constructions. Finally, we demonstrate the eﬃciency of our constructions by

implementing our schemes. We compare performance results to other ABE

schemes in prime order groups.

Our second work towards more eﬃcient ABE schemes focuses on the

multi-authority setting of attribute-based encryption. The typical scenario

presented for ABE is where a single authority issues all private keys. This

works well in the setting where data is managed within one organization or

trust domain. However, there are many scenarios when one will wish to de-

scribe a policy that spans multiple trust domains. For example, U.S. military

and defense are several organizations that wish to manage the distribution of

16

their own credentials. If we wished to write an access policy that referenced

credentials from both of them using standard ABE, we would require one or-

ganization ceding control to another or a third party. To address this issue,

multi-authority or decentralized ABE systems were constructed by Chase [33],

where multiple parties could play the role of an authority. Initial attempts at

such systems sacriﬁced a signiﬁcant amount of expressiveness compared to

analogs in the one authority setting. Lewko et al. in [73] provided a system

that roughly matched the expressiveness. In their system a policy could be

expressed as any monotonic Boolean formula over attributes that can be is-

sued by any authority which publishes a public key. Their main construction

technique is to use a hash over a global identiﬁer. Upon decryption this extra

component serves as a “blinding factor” that only disappears if the cipher-

text is satisﬁed. While the expressiveness, of this distributed ABE system

is relatively strong, there are three major aspects that impact its practical

performance compared to single authority systems.

First, the construction is set in a group of composite order N where N

is the product of three primes. This alone can make certain operations such

as exponentiation over an order of magnitude slower (see Sec. 3.3.4). Second,

each authority in the system can “natively” support only a single attribute. If

in practice we would like one party to act as an authority for up to c attributes,

the party would have to create a public key consisting of c native public keys

(thus blowing up the size by a factor of c). Furthermore, this only works if

the attributes managed by that party can be enumerated ahead of time. This

17

means that the attribute universe is restricted to polynomial size. Finally, the

system has the native property that each authority can be used only once in

each formula. In practice, if we want to get around this and let it be used up

to d times we can apply a simple encoding technique due to Lewko et al. [68].1

This encoding however comes at the cost of blowing up both the parameters

of the authority and the private key components issued by the authority by a

factor of d. To make things concrete suppose that we wanted a system with an

authority that managed 20 attributes each of which appeared at most 10 times

in the any formula. Then the published parameters for just that one authority

would need to blowup by a factor of 200 (compared to a contemporary single

use CP-ABE system [25, 112]) just to deal with the encoding overhead.

We construct and implement a new decentralized ABE cryptosystem

that aims to get performance close to existing single authority constructions.

Our approach is to use the aforementioned construction as a substrate from

which we make two signiﬁcant changes to improve performance. First, we take

the existing construction and pare it down to the prime order setting. This

will make it inherently faster, but incompatible with the dual system proof

techniques used before. Second, we add an additional piece to each ciphertext

and private key component which allows us to use any string as an attribute —

thus addressing the problem of an authority only supporting a single attribute

and the small universe restriction. At the same time, the second change allows

1The one use restriction is needed to make the security proof of Lewko and Waters go
through, if the one use restriction were violated there is neither a known attack nor a security
proof.

18

the system to utilize each attribute as many times as needed in each policy. We

create a proof of security in a static or selective model of security where both

the challenge ciphertexts and key queries are issued before the parameters are

published. In this setting we will extend the existing “program and cancel”

techniques to adapt to the multi-authority setting and introduce two new

ones. The trade-oﬀs for our performance improvements are the use of the

static model and an assumption whose size depends on the complexity of

the challenge ciphertext policy. To demonstrate the abilities of our system we

implemented our algorithms in Charm [2, 32], a framework developed for rapid

cryptographic prototyping, and we provide timing results.

1.4 Related Work

Attribute-Based Encryption was introduced by Sahai and Waters [99].

In this work, the key-policy and ciphertext-policy notions were deﬁned and

many selectively secure constructions followed [11, 35, 56, 90, 95, 112]. Most

of them work for non monotonic access structures with the exception of the

schemes by Ostrovsky, Sahai, and Waters [90], who showed how to realize

negation by incorporating speciﬁc revocation schemes into the GPSW con-

struction. Fully secure constructions in the standard model were ﬁrst provided

by Okamoto and Takashima [86] and Lewko, Okamoto, Sahai, Takashima, and

Waters [68]. The ﬁrst large universe KP-ABE construction in the standard

model was given by Lewko et al. [74] (composite order groups). Okamoto

and Takashima initiated the dual pairing vector space framework in various

19

works [84–86, 89], which lead to the ﬁrst large universe KP-ABE construc-

tion in prime order group groups by Lewko [70]. Parameterized (non static)

assumptions were introduced by Boneh et al. [21] and used in several subse-

quent works [53, 112]. The problem of an environment with multiple central

authorities in ABE was considered in [33, 34, 73], while several authors have

presented schemes that do not address the problem of collusion resistance

[3, 7, 8, 26, 78, 105].

We note that several techniques in ABE schemes have roots in Identity-

Based Encryption (IBE) and Hierarchical Identity-Based Encryption (HIBE)

[21–23, 37, 52, 53, 101, 110]. Finally, we mention here the related concept of

Predicate Encryption introduced by Katz, Sahai, and Waters [64] and further

reﬁned in [24, 68, 85, 86, 102, 103].

Leakage resilience has been studied in many previous works, under

a variety of leakage models [1, 4, 5, 27–30, 38–46, 59, 61, 63, 77, 80, 93, 94, 107].

Exposure-resilient cryptography [29, 42, 61] addressed adversaries who could

learn a subset of the bits representing the secret key or internal state. Sub-

sequent works have considered more general leakage functions. Micali and

Reyzin [77] introduced the assumption that “only computation leaks informa-

tion.” In other words, one assumes that leakage occurs every time the cryp-

tographic device performs a computation, but that any parts of the memory

not involved in the computation do not leak. Under this assumption, leakage-

resilient stream ciphers and signatures have been constructed [45, 46, 94]. Ad-

ditionally, Juma et al. and Goldawasser et al. [54, 60] have shown how to

20

transform any cryptographic protocol into one that is secure with continual

leakage, assuming that only computation leaks information and also relying

on a simple, completely non-leaking hardware device.

Since attacks like the cold-boot attack [58] can reveal information about

memory contents in the absence of computation, it is desirable to have leakage-

resilient constructions that do not rely upon this assumption. Several works

have accomplished this by bounding the total amount of leakage over the life-

time of the system, an approach introduced by Akavia et al. [1]. This has

resulted in constructions of pseudorandom functions, signature schemes, pub-

lic key encryption, and identity-based encryption [4, 5, 36, 40, 63, 80] which are

secure in the presence of suitably bounded leakage. For IBE schemes in par-

ticular, this means that an attacker can leak a bounded amount of information

from only one secret key per user. This does not allow a user to update/re-

randomize his secret key during the lifetime of the system.

Recently, two works have achieved continual leakage resilience without

assuming that only computation leaks information [28, 39]. Dodis, Haralam-

biev, Lopez-Alt, and Wichs [39] construct one-way relations, signatures, identi-

ﬁcation schemes, and authenticated key agreement protocols which are secure

against attackers who can obtain leakage between updates of the secret key.

It is assumed the leakage between consecutive updates is bounded in terms of

a fraction of the secret key size, and also that there is no leakage during the

update process. Brakerski, Kalai, Katz, and Vaikuntanathan [28] construct

signatures, public key encryption schemes, and (selectively secure) identity-

21

based encryption schemes which are secure against attackers who can obtain

leakage between updates of the secret key, and also a very limited amount of

leakage during updates and during the initial setup phase. The leakage be-

tween updates is bounded in terms of a fraction of the secret key size, while

the leakage during updates and setup is logarithmically small as a function of

the security parameter.

The dual system encryption methodology was introduced by Waters in

[111]. It has been leveraged to obtain constructions of fully secure IBE and

HIBE from simple assumptions [111], fully secure HIBE with short ciphertexts

[72], fully secure ABE and Inner Product Encryption (IPE) [68], and fully

secure functional encryption combining ABE and IPE [86].

Independently, Alwen and Ibraimi [6] have proposed a leakage resilient

system for a special case of Attribute-Based Encryption, where the ciphertext

policy is expressed as a DNF. Their work pursues a diﬀerent technical direction

to ours, and provides an interesting application of hash proof systems to the

ABE setting. Security is proven from a “q-type” assumption.

1.5 Organization

In Chapter 2 we present some background information about access

structures and attributes, about the various leakage-resilience models, and

a brief overview of the ideas behind dual system encryption.

In Chapter 3

we describe the cryptographic substrate, the building elements, used for our

constructions. We present both the abstract properties of these groups, which

22

are needed for the constructions and the security proofs, and some information

about the concrete realizations of these objects in software. In Chapter 4 we

present the formal deﬁnitions and security notions of all the functionalities

presented in this thesis. The “robust” leakage-resilient ABE construction that

works on composite order groups is shown in Chapter 5. Chapter 6 contains

our “eﬃcient” constructions along with their security proofs. These are the

three ABE schemes (CP-ABE, KP-ABE, MA-CP-ABE) that work on prime

order groups. In Chapter 7 we present implementation results and benchmarks

that compare the eﬃciency of the schemes of Chapter 6 to other deployed

ABE schemes. In Chapter 8 we discuss further work and future directions.

In Appendices A and B we present the proofs of security of our assumptions

in the generic group model and proofs of some lemmas not included in the

main body. Finally, the source code of our implementations is included in in

Appendix C.

23

CHAPTER 2

Background

2.1 Access Structures & Linear Secret Sharing Schemes

In this section, we present the formal deﬁnitions of access structures

and linear secret-sharing schemes introduced by Amos Beimel [9], adapted

to match our setting. Intuitively, the access structures describe the abstract

notion of a policy on the attribute universe, while the linear secret sharing

schemes (LSSS) describe a concrete way to implement the sharing of a secret

according to a speciﬁc policy. All our constructions assume the use of an

LSSS to express the policies, although they can easily be adapted to other

secret sharing schemes, such as access trees [57], monotone span programs

[62], and others.

Deﬁnition 2.1 (Access Structures [9]). Let U be the attribute universe. An

access structure on U is a collection A of non-empty sets of attributes, i.e.

A ⊆ 2U \ {}. The sets in A are called the authorized sets and the sets not in

24

A are called the unauthorized sets.

Additionally, an access structure is called monotone if ∀B, C ∈ A : if

B ∈ A and B ⊆ C, then C ∈ A.

In our construction, we only consider monotone access structures, which

means that as a user in the CP-ABE setting acquires more attributes, he will

not lose his possible decryption privileges. In the KP-ABE setting, this means

that as the message is encrypted with more attributes, the set of users that

can decrypt it grows. General (not necessarily monotone) access structures in

large universe ABE can be realized by splitting the attribute universe in half

and treating the attributes of one half as the negated versions of the attributes

in the other half [57].

Deﬁnition 2.2 (Linear Secret-Sharing Schemes (LSSS) [9]). Let p be a prime

and U the attribute universe. A secret-sharing scheme Π with domain of

secrets Zp realizing access structures on U is linear over Zp if

1. The shares of a secret z ∈ Zp for each attribute form a vector over Zp.

2. For each access structure A on U, there exists a matrix A ∈ Z(cid:96)×n

p

, called

the share-generating matrix, and a function δ, that labels the rows of A

with attributes from U, i.e. δ : [(cid:96)] → U, which satisfy the following:

During the generation of the shares, we consider the column vector (cid:126)v =

(z, r2, . . . , rn)⊥, where r2, . . ., rn

R← Zp. Then the vector of (cid:96) shares of

25

the secret z according to Π is equal to (cid:126)λ = A(cid:126)v ∈ Z(cid:96)×1

p

. The share λj

with j ∈ [(cid:96)] “belongs” to attribute δ(j).

We will be referring to the pair (A, δ) as the policy of the access structure

A.

Each secret-sharing scheme (not only the linear ones) should satisfy the

reconstruction requirement, i.e. each authorized set can reconstruct the secret,

and the security requirement, i.e. any unauthorized set cannot reveal any par-

tial information about the secret. More concretely, let S denote an authorized

set of attributes and let I be the set of rows whose labels are in S. There

exist constants {ci}i∈I in Zp such that for any valid shares {λi = (A(cid:126)v)i}i∈I
of a secret z according to Π, it is true that: (cid:80)
(cid:80)

i∈I ciλi = z. Equivalently,
(cid:126)Ai = (1, 0, . . . , 0), where (cid:126)Ai is the i-th row of A. Additionally, it has

i∈I ci

been proved in [9] that the constants {ci}i∈I can be found in time polynomial

in the size of the share-generating matrix A.

On the other hand, for unauthorized sets S(cid:48) no such constants {ci}

exist. In this case it is also true that if I (cid:48) = {i|i ∈ [(cid:96)] ∧ ρ(i) ∈ S(cid:48)}, there exists

a vector (cid:126)d ∈ Z1×n

p

, such that its ﬁrst component d1 = 1 and

(cid:69)
(cid:68) (cid:126)Ai, (cid:126)d

= 0 for

all i ∈ I (cid:48).

Finally, we note that if the access structure is encoded as a monotonic

Boolean formula over attributes there is a generic algorithm that generates the

corresponding access policy in polynomial time [9, 73] (See Sec. 2.1.2).

26

2.1.1 Multi-Authority Attributes

In the multi-authority setting, each attribute is controlled by a speciﬁc

authority θ ∈ UΘ, where UΘ is the set (universe) of all authorities. We assume

there is a publicly computable function T : U → UΘ that maps each attribute

to a unique authority. Using this mapping a second labeling of rows is deﬁned

in a policy (A, δ), which maps rows to attributes via the function ρ(·) def=

T(δ(·)).

As an example of the mapping T, in our implementation of a multi-

authority scheme, both the attribute id’s and the authority id’s consist of

case-sensitive alphanumeric strings. The full attributes’ names are of the form

“[attribute–id]@[authority–id]” and the mapping T just extracts the part after

the @ of the attribute string.

2.1.2 Converting Monotone Boolean Formulas to Share Generating

Matrices

In this section we present a general transformation from any monotone

access structure on the attribute universe, expressed as a Boolean formula

on attributes, to a share generating matrix A that can be used to express

this policy. Monotone access structures are expressed by monotone Boolean

formulas, i.e. formulas that contain only AND (∧) and OR (∨) gates and the

atoms consist of attributes in the attribute universe. For example, consider

the formula

F = ((V ∧ U ) ∨ (V ∧ W )) ∧ (U ∨ X)

27

where U = {V, U, W, X, Y }. This formula denotes an access structure A that

satisﬁes (contains) the sets of attributes {V, U }, {V, W, X}, {V, U, Y }, etc.,

but does not satisfy the set {U, X} or the set {W, Y }.

To create the share generating matrix A and the row labeling δ we

treat the formula as a binary tree where the nodes are labeled with the gates

and the leaves with the attributes (see Fig. 2.1). The algorithm will assign a

row vector to each node and leaf, starting from the root of the tree. Also, the

algorithm maintains a global counter c initially set to 1. The root is always

labeled with the vector (1). Then the algorithm goes down the tree one gate at

a time. If a node contains an OR (∨) gate and is labeled with the vector (cid:126)v, the

algorithm assigns (cid:126)v to both of its children nodes, without changing the value

of c. If a node contains an AND (∧) gate and is labeled with the vector (cid:126)v, the

algorithm ﬁrst pads (cid:126)v with zeros until it gets length c. The algorithm assigns

the vector (cid:126)v|1 to the left child of the node and the vector (0, 0, . . . , 0)|−1 to the

right child, where (0, 0, . . . , 0) is of length c. Finally it updates the value of c

to c + 1 and moves on to the remaining nodes. The algorithm terminates when

all leaves are assigned with vectors. The share generating matrix consists of

all the vectors assigned to the leaves padded with zeros to length c. Each row

is labeled in the δ mapping with the attribute of the leaf corresponding to it.

In the above example, the root node has the gate ∧ and is labeled

with the vector (1). Therefore the two children get (1, 1) and (0, −1) and c is

updated to 2. Both of them have ∨ gates, hence the two nodes with ∧ gates

in the right subtree get (1, 1) while the two leaves, U and X get labeled with

28

∧

(1)

(1, 1)

∨

∨

(0, −1)

(1, 1)

∧

∧

(1, 1)

U

X

(0, −1)

(0, −1)

V

U

V
(1, 1, 0, 1)

W

(1, 1, 1)

(0, 0, −1)

(0, 0, 0, −1)

Figure 2.1: Binary tree and node vectors for the formula F = ((V ∧ U ) ∨ (V ∧
W )) ∧ (U ∨ X).

(0, −1). Following the same procedure we reach to the policy (A, δ) shown in

Fig. 2.2. Notice that the vector (1, 0, . . . , 0) is in the span of a set of rows

if and only if the formula F is satisﬁed by the attributes labeling this set of

rows.

A =











0
1
1
1
0
0 −1
0
0
1
1
1
0 −1
0
0
0
0
0 −1
0
0
0 −1











δ =





















V
U
V
W
U
X

Figure 2.2: Access policy for the formula F = ((V ∧ U ) ∨ (V ∧ W )) ∧ (U ∨ X).

29

2.2 Leakage Models

Leakage resilience has been studied in many previous works, under a

variety of leakage models [1, 4, 5, 27–30, 38–46, 59, 61, 63, 77, 80, 93, 94, 107]. In

this section we present the various models ordered from the weakest to the

strongest security notion. Our robust ABE construction of Chap. 5 satisﬁes

the last one.

Exposure - resilient cryptography The ﬁrst works in the area

of leakage-resilient cryptography [29, 42, 61] addressed adversaries who could

learn a ﬁxed or variable subset of the bits representing the secret key or internal

state. Obviously the adversary was not allowed to retrieve all the bits of the

secret key, because in that case security was trivially compromised. However

many side-channel attacks leaked complicated functions of the secret key bits

and therefore the interest of the cryptographic community turned to leakage

models where the attacker had access to a polynomially computable function

on the secret key or the internal state of his choice. The following leakage

models consider this kind of leakage.

“Only Computation Leaks” Micali and Reyzin [77] introduced the

assumption that “only computation leaks information”. In other words, one

assumes that leakage occurs every time the cryptographic device performs a

computation, but that any parts of the memory not involved in the computa-

tion do not leak. Under this assumption, leakage-resilient stream ciphers and

signatures have been constructed [45, 46, 94]. Additionally, [54, 60] have shown

how to transform any cryptographic protocol into one that is secure with con-

30

tinual leakage, assuming that only computation leaks information and also

relying on a simple, completely non-leaking hardware device. Continual leak-

age can occur indeﬁnitely and the total amount of leaked bits can be more

than the size of the secret key. This implies that the secret keys of the system

have to be periodically updated and “reset” in some sense the leakage counter.

Bounded Leakage Model Since attacks like the cold-boot attack

[58] can reveal information about memory contents in the absence of compu-

tation, it is desirable to have leakage-resilient constructions that do not rely

upon the above assumption. Several works have accomplished this by bound-

ing the total amount of leakage over the lifetime of the system, an approach

introduced by Naor et al. [80] and Akavia et al. [1]. This has resulted in

constructions of pseudorandom functions, signature schemes, public key en-

cryption, and identity-based encryption [4, 5, 36, 40, 63, 80] which are secure in

the presence of suitably bounded leakage. For IBE schemes in particular, this

means that an attacker can leak a bounded amount of information from only

one secret key per user. This does not allow a user to update/re-randomize

his secret key during the lifetime of the system.

Continual Leakage Model Two subsequent works have achieved

continual leakage resilience without assuming that only computation leaks in-

formation [28, 39]. Dodis, Haralambiev, Lopez-Alt, and Wichs [39] construct

one-way relations, signatures, identiﬁcation schemes, and authenticated key

agreement protocols which are secure against attackers who can obtain leak-

age between updates of the secret key.

It is assumed the leakage between

31

consecutive updates is bounded in terms of a fraction of the secret key size,

and also that there is no leakage during the update process. Brakerski, Kalai,

Katz, and Vaikuntanathan [28] construct signatures, public key encryption

schemes, and (selectively secure) identity-based encryption schemes which are

secure against attackers who can obtain leakage between updates of the secret

key, and also a very limited amount of leakage during updates and during the

initial setup phase. The leakage between updates is bounded in terms of a

fraction of the secret key size, while the leakage during updates and setup is

logarithmically small as a function of the security parameter.

2.3 Overview of Dual System Encryption

Dual System Encryption is a proof methodology introduced in [111] and

used to provide adaptively secure IBE, HIBE, and ABE systems. Our work in

[71] was the ﬁrst to leverage this methodology to achieve leakage resilience for

all these functionalities and, at the same time, maintain full security for the

proposed schemes. The ABE system of this work is described in Chap. 5. In

this section we describe the framework of dual system encryption and describe

the intuition behind the security of our robust construction.

Adaptive Security of ABE Systems The formal deﬁnition of adap-

tive (or full) security of ABE systems is given in Chap. 4. For the purpose of

describing the dual system framework and the obstacles it tries to solve, we will

brieﬂy describe the security deﬁnition of CP-ABE schemes. The main ideas

and challenges in the KP-ABE setting are similar. CP-ABE security is deﬁned

32

via a game between a challenger and an attacker. This game is a conservative

model of the real world interactions between an eavesdropper and the users of

the cryptographic scheme. The eavesdropper gets the public parameters of the

scheme and can impersonate or compromise a set of users by acquiring their

secret keys. We want to design the scheme in such a way that even in that case

the eavesdropper can not get any information from a ciphertext of a diﬀerent

user. It is considered conservative since we give the attacker the possibility

to choose adaptively the compromised users, the encrypted messages, and the

challenge user.

More speciﬁcally the game works as follows: Initially, the challenger sets

up the CP-ABE system and provides the public parameters to the attacker.

Then the attacker can request a polynomial number of secret keys for various

attribute sets. The attacker may choose these sets any way it wishes and it can

do that in a fully adaptive fashion. That is, each of his choices may depend on

the previous ones and the previously acquired secret keys. At some point, the

attacker declares it wants to go into the challenge phase where it outputs a pair

of messages of equal length and an access policy. As before it can choose both

these challenge messages and the challenge access policy any way it wants

with the only restriction that the access policy must not be satisﬁed by any

of the attribute sets of the keys selected so far. Then the challenger ﬂips a

uniformly random bit and, depending on the value of the bit, it encrypts either

the ﬁrst or the second challenge message under the challenge access policy with

the set public parameters and sends the challenge ciphertext to the attacker.

33

The attacker can then go into a second secret-key query phase, where it can

request adaptively additional secret keys with the same restriction; that their

attribute sets do not satisfy the access policy. Finally, it tries to guess the

message encrypted in the challenge ciphertext and outputs a bit to signify its

answer. We say that a scheme is secure when for all polynomial time attackers

the probability of guessing correctly is negligibly close to 1/2. Security is

proved formally via a security reduction, where we assume the existence of an

attacker in the above game and deﬁne a simulator algorithm that simulates

the challenger of the game and breaks a hard computational problem.

Notice that the restriction imposed on the queried keys ensures that the

attacker can not decrypt the challenge ciphertext with any of these keys, since

they correspond to non-authorized attribute sets. However, it can be the case

that the union of attribute sets of two or more secret keys is an authorized

set. This implies that our schemes should be resilient to the so-called collusion

attacks, where several users combine somehow their secret keys in order to

decrypt a ciphertext for which neither of them is individually authorized to

decrypt. Therefore in a secure CP-ABE scheme the attributes should not be

transferable among users. Security against collusion attacks was one of the

ﬁrst challenges of the (non-adaptive) ABE constructions and could be solved

with careful personalization of the users’ secret keys.

An additional obstacle however is present in the adaptive setting: The

simulator of our reduction has to be ready to construct a secret key for any

attribute set requested by the attacker and a ciphertext for any challenge

34

access policy. Since the simulator also tries to leverage the attacker’s success

to solve the hard computational problem, it looks like it does not need the

attacker’s help. It can create a secret key that decrypts the challenge ciphertext

and attack the scheme by itself. Since this appears to be impossible to achieve

(unless the simulator knows the challenge access policy at the beginning of the

game, as in the non-adaptive setting), dual system encryption aims in proving

that the success probability of any PPT attacker in the above security game

is negligibly close to the success probability of the same attacker in a game

where the challenger outputs “non-working” keys; thus bypassing the above

paradox. In the following paragraphs we describe how dual system encryption

achieves that and how it allows to achieve leakage resilience in ABE schemes.

Normal and Semi-functional Components In a dual system en-

cryption system the keys and the ciphertexts come in two ﬂavors; either normal

or semi-functional. The normal keys and ciphertexts are utilized by the users

of the deployed system to decrypt and encrypt messages. The semi-functional

components appear only in the security proofs of the schemes. An authorized

normal key can decrypt a semifunctional ciphertext and a normal ciphertext

can be decrypted by an authorized semi-functional key. By authorized we

mean that the attribute set (of the key in CP-ABE or of the ciphertext in

KP-ABE) is one of the authorized sets of the access policy (of the ciphertext

in CP-ABE or of the key in KP-ABE). However when a semi-functional key is

used to decrypt a semi-functional ciphertext decryption fails (with very high

probability) even if the key is authorized.

35

The proof of security works by providing a sequence of games starting

with the real security game where all keys and ciphertexts are normal and

ending with the same game but with all keys and ciphertexts semi-functional.

It is proved that the advantage of any PPT attacker in any of the games is

negligibly close to its advantage of the next game. The second game in the

sequence is one where the challenge ciphertext is semi-functional and all keys

are normal. Then if the adversary makes at most Q secret key queries, there

are Q subsequent games.

In the i-th game the ﬁrst i secret keys are semi-

functional while the remaining keys are normal. In the ﬁnal game all keys and

the challenge ciphertext are semi-functional and therefore security can proved

relatively easy, since the simulator outputs only “useless” keys.

Nominal Semi-functionality However, the aforementioned para-

dox that the simulator can construct a secret key that can decrypt the cipher-

text seems now to have been moved to the transitions of the security games.

Namely, the point where a simulator creates a secret key, let’s say the i-th one,

that is either normal or semi-functional in order to advance from the (i − 1)-th

game to the i-th. It is crucial that it does not know which form of secret key

it created, because otherwise it wouldn’t have to leverage the attacker. But

since we are in the adaptive setting, the simulator can create a secret key,

which is authorized for the semi-functional ciphertext and should be either

semi-functional or normal, but unknown to it. The question is if the simulator

tries to decrypt the challenge ciphertext with this key wouldn’t it detect its

nature?

36

The above issue is resolved by introducing the notion of nominal semi-

functionality. A secret key is nominally semi-functional with respect to a semi-

functional ciphertext if it is semi-functional, authorized for this ciphertext,

and correlated to it in such a way that decryption succeeds. More speciﬁcally

the random coins used for the creation of the secret key is correlated to the

random coins used for the creation of the ciphertext and during decryption

the semi-functional components of both cancel each other out. If the random

coins were not correlated we would have a regular semi-functional key and

then decryption would fail.

In the case where our simulator tries to create

the aforementioned secret key, the system and the reduction are set in such a

way that it will either create a normal secret key or a nominal semi-functional

key. Thus if it tries to decrypt the ciphertext and detect the nature of the

key, decryption will succeed unconditionally providing no information about

the nature of the key.

As it is implied by the previous paragraph, the randomness of some

secret keys created by the simulator is correlated to the randomness of the

challenge ciphertext. However the secret keys should be created using prop-

erly generated random coins. In the ﬁrst dual system encryption schemes this

obstacle was by-passed using the fact that the attacker can not request an au-

thorized key. The fact that the keys could not decrypt the challenge ciphertext

regardless of being normal or semi-functional was enough to hide information

theoretically the aforementioned correlation by the attacker. However this was

not true anymore for the leakage resilient setting.

37

Leakage Resilient Semi-functionality In the leakage resilient secu-

rity game the attacker is given the ability to request “leakage” from secret keys

keys of its own choice, even from authorized ones. Namely, the above game is

modiﬁed such that the attacker is allowed to send several polynomially com-

putable functions to its challenger before seeing the challenge ciphertext. Each

time the challenger applies the function on a secret key of the attacker’s choice

and returns the result to the attacker. We require that the size of the output

of the function is strictly smaller than the size of the entire key. Otherwise the

attacker would be able to use the secret key to decrypt the challenge ciphertext

and the security notion would be impossible to achieve. For our construction

we utilized the strongest leakage-resilient security notion, i.e. the continual

leakage model. In this model the attacker can request a bounded amount of

leakage from each key, but can also request that a speciﬁc key is updated to

a new one and essentially “reset” the leakage counter on it. We note that no

leakage queries are allowed after the challenge phase, because in this case it is

impossible to achieve security as the attacker can pick as the leakage function

the decryption of the challenge ciphertext. Formally the deﬁnition of leakage

resilient security is presented in Chap. 4.

Getting back to the dual system encryption framework, we see that we

can not use past techniques to hide the nominality of the secret keys we give

to the attacker. More speciﬁcally we can not hide with these techniques the

nominality of the secret keys that are authorized to decrypt the ciphertext,

but are leaked to the attacker. In our work [71], we presented the ﬁrst tech-

38

nique that hid information theoretically the correlation of these secret keys

with the challenge ciphertext and achieved a fully secure ABE scheme. Our

technique used an information theoretic lemma introduced in [28] stating that

“random subspaces are leakage resilient”. The authors of [28] showed how to

create selectively secure leakage resilient IBE, HIBE, and ABEschemes (in the

continual leakage model) by straight-forwardly utilizing this lemma.

The main idea of our work was to use dual system encryption, that

was known to provide fully secure schemes, to achieve the orthogonal goal of

leakage-resilience, as well. We build the keys and ciphertexts in such a way

that the two semi-functional components were nominally semi-functional to

each other if and only if speciﬁc vectors of their semi-functional space were

orthogonal to each other. Therefore they were nominal if and only if a vector

belonged to the orthogonal subspace of another one. According to the afore-

mentioned lemma this correlation was hidden by the view of the attacker and

the advantage it could acquire out of this correlation was only negligible.

In addition, we introduced secret key update algorithms and trans-

formed the master secret key of our construction to have a similar form as

the regular secret keys. As a result we achieved continual leakage and leakage

resilience against master secret key attacks. The ﬁnal scheme was fully (adap-

tively) secure and resilient against master or user secret key leakage attacks in

the continual leakage model.

39

CHAPTER 3

Bilinear Groups

In this chapter we introduce the primitive components of our cryptographic

constructions: the bilinear groups. In the ﬁrst three sections we present the

abstract mathematical properties of these groups and the assumptions we re-

quire that they satisfy, in order to prove the security of our schemes. In the

fourth section we present explicit implementations of these groups using ellip-

tic curves and we pinpoint the diﬀerences from the abstracted objects.

The main feature of bilinear groups is that they admit an eﬃciently

computable mapping that takes two group elements and maps them to another

group, called the target group. This mapping should be non-degenerate, i.e.

it does not map everything to the identity element of the target group, and

it should be linear on both of its arguments. Bilinear groups opened the

way to numerous cryptographic primitives, such as identity-base encryption

[20], three-party key agreement, hierarchical identity based encryption and

40

numerous others.

In this thesis we will be concerned with bilinear groups of prime and

composite order. The former are simpler and more eﬃcient, but lack the nec-

essary structure to facilitate proofs of adaptive security. The properties of the

latter provide increased ﬂexibility in proving the security of various schemes,

but the actual implementations of them are signiﬁcantly slower than the ones

of prime order groups on the same security level. This reason has motivated

several researchers to implement the functionality and the properties of com-

posite order groups using prime order groups [47, 70]. Although these works

provided constructions that simulate the structure of composite order groups

and achieved a signiﬁcant eﬃciency improvement with respect to them, they

are still several factors slower than the prime order group implementations.

These factors, as well as the exact simulation, depends on the application at

hand.

3.1 Abstract Properties of Bilinear Groups

In this section we present the abstract properties of the groups used by

our schemes and implementations. Throughout the thesis we use multiplicative

notation for the group operation.

3.1.1 Prime Order Bilinear Groups

Let G and GT denote cyclic groups of the same prime order p, where

(cid:107)p(cid:107) = λ ∈ N. We say that the tuple (p, g, G, GT , e) is a bilinear group tuple if

41

g is a generator of G and there exists a mapping e : G × G → GT that satisﬁes

the following properties:

1. Eﬃciently computable: It can be computed in polynomial time in λ.

2. Non-degenerate: It is true that e(g, g) (cid:54)= 1GT . As a result, e(g, g) is a

generator of GT .

3. Bilinear: For all all a, b ∈ Zp, it is true that e(ga, gb) = e(g, g)ab.

For our assumptions and constructions we assume that there exists a

probabilistic polynomial time group generator algorithm G(1λ) that takes as

input the security parameter λ encoded in unary and outputs (a description

of) a bilinear group tuple (p, g, G, GT , e) with (cid:107)p(cid:107) = λ.

Remark 3.1. The above deﬁnition encompasses the so called symmetric bi-

linear groups. These are the only groups that we consider in our construc-

tions and our security proofs.

In general the mapping can be asymmetric,

i.e. e : G × H → GT , where G, H, GT are all groups of prime order p. All

our assumptions, constructions, and security proofs can be generically trans-

formed to the asymmetric setting by substituting all terms of the form ga ∈ G

with terms ga ∈ G and ha ∈ H, where g, h are generators of the groups G, H

respectively.

3.1.2 Composite Order Bilinear Groups

Another very useful tool for the construction of cryptographic primi-

tives is the relaxation of the above deﬁnition such that the groups G and GT are

42

of composite order. In this case we will denote the order by N = |G| = |GT |.

For our constructions N will be the product of three prime numbers

p1, p2 and p3. According to Lagrange’s theorem this implies that G (and GT )

contains three prime order subgroups. We will denote the subgroups of order

p1, p2, and p3 by G1, G2, and G3, respectively.

Suppose that g ∈ G is a generator of the full group G, i.e. it has order

N = p1p2p3. Then a generator of the i-th subgroup is equal to

(cid:81)

j∈[3] p

1−δi,j
j

gi = g

where δi,j = 0 for i (cid:54)= j and δi,j = 1 for i = j; the Kronecker’s delta. Thus,

the generator of the i-th subgroup is obtained by raising the generator of the

entire group G to the exponent N/pi. For example, a generator of the G1

subgroup is g1 = gp2p3.

An important property of the composite order bilinear groups, called

orthogonality, is that pairing group elements from diﬀerent subgroups always

outputs the identity element of the target group. To see this, consider pairing

an element A ∈ Gi to an element B ∈ Gi(cid:48), with i, i(cid:48) ∈ [3] and i (cid:54)= i(cid:48). Since

gi and gi(cid:48) are the respective generators, we have that A = ga
i(cid:48) for
some a ∈ Zpi and b ∈ Zpi(cid:48) . Then according to the properties of the pairing

i and B = gb

43

operation we have:

i(cid:48)) = e(ga (cid:81)

1−δi,j
j∈[3] p
j

, gb (cid:81)

j(cid:48)∈[3] p

1−δi(cid:48),j(cid:48)
j(cid:48)

)

e(A, B) = e(ga

i , gb
= e(g, g)ab·(cid:81)

j∈[3] p

2−δi,j −δi(cid:48),j
j

= e(g, g)p1p2p3·ab·(cid:81)

j∈[3] p

1−δi,j −δi(cid:48),j
j

j∈[3] p

1−δi,j −δi(cid:48),j
j

= (e(g, g)p1p2p3)ab·(cid:81)
1−δi,j −δi(cid:48),j
= 1ab·(cid:81)
j
GT

j∈[3] p

= 1GT

As it was the case for the prime order groups, we assume that there

exists a probabilistic polynomial time group generator algorithm G(1λ) that

takes as input the security parameter λ encoded in unary and outputs (a

description of) a bilinear group tuple (N, p1, p2, p3, g, G, GT , e) with (cid:107)pi(cid:107) = λ

for all i ∈ [3].

3.2 Computational Assumptions

In this section we present the computational assumptions which we

utilize to prove the security of our schemes. First, we present three q-type

assumptions on prime order groups needed for the security proofs of our large

universe ABE schemes of Chap. 6. Afterwards we present three subgroup

decision assumptions on composite order groups used in the security reductions

of the leakage-resilient ABE construction of Chap. 5.

All assumptions are deﬁned via a security game between a challenger C

and an attacker A, both modeled as probabilistic interactive Turing machines.

44

The challenger does not necessarily have to be eﬃcient (polynomial time),

although in our implementations and schemes this happens to be the case. On

the other hand, we consider only polynomial time attackers for our security

deﬁnitions.

In each security game the challenger C generates a set of given terms

denoted by the D tuple, and two challenge terms denoted by T0 and T1. The

distributions of D, T0, T1 are deﬁned by the assumption at hand, which in this

abstract example we denote by GenAss. Then C ﬂips a uniformly random bit

b R← {0, 1} and the attacker A is given (D, Tb). The goal of A is to correctly

guess the bit b, i.e. it outputs a bit b(cid:48) ∈ {0, 1}. The success of the attacker is

quantiﬁed by its advantage which is deﬁned as

AdvGenAss
A

(λ) ..= |2 · Pr [b(cid:48) = b] − 1|

= |Pr [A(D, T1) = 1] − Pr [A(D, T0) = 1]|

3.2.1 Three q-Type Assumptions on Prime Order Groups

The three assumptions on prime order groups are similar to the q-

Decisional Parallel Bilinear Diﬃe-Hellman Exponent assumption introduced in

[112]. They are all q-type assumptions, meaning that they are parameterized

by an integer q, polynomial in the security parameter λ. We will be referring to

them as q-DPBDH1, q-DPBDH2, and q-DPBDH3, and we will use them in the

security proofs of our unbounded KP-ABE scheme, our unbounded CP-ABE

scheme, and our unbounded multi-authority CP-ABE scheme, respectively.

The original q-Decisional Parallel Bilinear Diﬃe-Hellman Exponent assump-

45

tion, denoted by q-DPBDH, is almost the same as the q-DPBDH3 assumption

and for completeness it is described as the delta of q-DPBDH3 (see Rem. 3.6).

The generic security of all these computational assumptions is shown in ap-

pendix A.

We remind the reader that, for all assumptions, we require the existence

of a group generator algorithm G that gets a security parameter 1λ as input and

produces a description of a prime order bilinear group (see Sec. 3.1.1). This

algorithm outputs a tuple (p, g, G, GT , e) and is called by the challenger at the

beginning of the following security games. Also we remind that the notation

[q, q] or [q, q, 2q] denotes the set of integer pairs [q] × [q] or [q] × [q] × [2q],

respectively.

The q-DPBDH1 Assumption

After the challenger C calls the group generation algorithm G (cid:0)1λ(cid:1) →

(p, g, G, GT , e), it picks q +3 random exponents x, y, z, b1, b2, . . . , bq

R← Zp. The

given tuple D consists of the group description (p, g, G, GT , e) and all of the

following terms:

g, gx, gy, gz, g(xz)2

gbi, gxzbi, gxz/bi, gx2zbi, gy/b2
gxzbi/bj , gybi/b2

j , gxyzbi/bj , g(xz)2bi/bj

i , gy2/b2

i ∀i ∈ [q]

∀(i, j) ∈ [q, q] with i (cid:54)= j

The challenge terms are

T0 = e(g, g)xyz and T1 = R R← GT

46

Deﬁnition 3.2. We say that the q-DPBDH1 assumption holds if for all PPT

attackers A it is true that Advq-DPBDH1

A

(λ) ≤ negl(λ).

The q-DPBDH2 Assumption

After the challenger C calls the group generation algorithm G (cid:0)1λ(cid:1) →

(p, g, G, GT , e), it picks q + 2 random exponents a, s, b1, b2, . . . , bq

R← Zp. The

given tuple D consists of the group description (p, g, G, GT , e) and all of the

following terms:

g, gs
gai, gbj , gsbj , gaibj , gai/b2
gai/bj
gaibj /b2
gsaibj /bj(cid:48) , gsaibj /b2

j(cid:48)

j(cid:48)

j ∀(i, j) ∈ [q, q]

∀(i, j) ∈ [2q, q] with i (cid:54)= q + 1

∀(i, j, j(cid:48)) ∈ [2q, q, q] with j (cid:54)= j(cid:48)

∀(i, j, j(cid:48)) ∈ [q, q, q] with j (cid:54)= j(cid:48)

The challenge terms are

T0 = e(g, g)saq+1 and T1 = R R← GT

Deﬁnition 3.3. We say that the q-DPBDH2 assumption holds if for all PPT

attackers A it is true that Advq-DPBDH2

A

(λ) ≤ negl(λ).

Remark 3.4. Notice the absence of the term gaq+1/bj in the third line of the

assumption. If this term were given to the attacker, then he could break the

assumption trivially by pairing it with the corresponding gsbj term. On the
other hand, the term gaq+1bj /b2

is given, and this poses no problems in the

j(cid:48)

generic group model since j (cid:54)= j(cid:48) and by possible pairing the adversary cannot

get rid of the bj’s. See appendix A for further details.

47

The q-DPBDH3 Assumption

After the challenger C calls the group generation algorithm G (cid:0)1λ(cid:1) →

(p, g, G, GT , e), it picks q + 2 random exponents s, a, b1, b2, . . . , bq

R← Zp. The

given tuple D consists of the group description (p, g, G, GT , e) and all of the

following terms:

g, gs

gai, gbj ai ∀(i, j) ∈ [2q, q] with i (cid:54)= q + 1

∀i ∈ [q]

gs/bi
gsaibj /bj(cid:48) ∀(i, j, j(cid:48)) ∈ [q + 1, q, q] with j (cid:54)= j(cid:48)

The challenge terms are

T0 = e(g, g)saq+1 and T1 = R R← GT

Deﬁnition 3.5. We say that the q-DPBDH3 assumption holds if for all PPT

attackers A it is true that Advq-DPBDH3

A

(λ) ≤ negl(λ).

Remark 3.6. The q-DPBDH assumption is the same as the q-DPBDH3 with

the only diﬀerence that the {gsaibj /bj(cid:48) } terms can not have i = q + 1.

3.2.2 Three Subgroup Decision Assumptions on Composite Order

Groups

To prove the security of our leakage-resilient construction of Chap. 5,

we will use the following three assumptions in composite order groups, also

used in [68, 72]. These are static assumptions, which hold in the generic group

model if ﬁnding a nontrivial factor of the group order is hard. The proof of

this can be found in [72].

48

The ﬁrst two of our assumptions belong to the class of the Source Group

Subgroup Decision Assumptions described in [10]. This class of assumptions

is deﬁned as follows:
subgroup of order (cid:81)

in a bilinear group of order N = p1p2 . . . pn, there is a

i∈S pi for each subset S ⊆ {1, . . . , n}. We let S0, S1 denote

two subsets. It is assumed to be hard to distinguish a random element from the

subgroup associated with S0 from a random element of the subgroup associated

with S1, even if one is given random elements from subgroups associated with

several subsets Zi which each satisfy either that S0 ∩ Zi = ∅ = S1 ∩ Zi or

S0 ∩ Zi (cid:54)= ∅ (cid:54)= S1 ∩ Zi. Note that when S0 ∩ Zi = ∅ = S1 ∩ Zi, pairing the

random element from Zi with the unknown element under the bilinear map

will always yield the identity element, while when S0 ∩ Zi

(cid:54)= ∅ (cid:54)= S1 ∩ Zi,

pairing the random element from Zi with the unknown element will not yield

the identity element in either case. The third assumption is of similar ﬂavor

but the two target terms reside in the target group.

We remind the reader that, for all assumptions, we require the existence

of a group generator algorithm G that gets a security parameter 1λ as input

and produces a description of a composite order bilinear group. That is, it

outputs three primes p1, p2, p3, two groups G,GT of order N = p1p2p3, a map

e : G × G → GT with the above properties, and three generators g1, g2, g3 of

subgroups G1, G2, G3, respectively. We also require that e is polynomial-time

computable with respect to λ.

We will denote the three assumptions on the composite order groups

by Comp1, Comp2, and Comp2. They are the following:

49

The Comp1 Assumption

Given D = (N, G, GT , e, g1, g3) (notice that not all outputs of G are

given), no PPT adversary has a non-negligible advantage in distinguishing

T0 = gz

1 from T1 = gz

1gν
2 ,

where z, ν R← ZN .

Deﬁnition 3.7. We say that the Comp1 assumption holds if for all PPT

attackers A it is true that AdvComp1

A

(λ) ≤ negl(λ).

The Comp2 Assumption

Given D = (N, G, GT , e, g1, g3, gz

1gν

2 , gµ

2 gρ

3), where z, ν, µ, ρ R← ZN , no

PPT adversary has a non-negligible advantage in distinguishing

T0 = gw

1 gσ

3 from T1 = gw

1 gκ

2 gσ
3 ,

where w, κ, σ R← ZN .

Deﬁnition 3.8. We say that the Comp2 assumption holds if for all PPT

attackers A it is tru that AdvComp2

A

(λ) ≤ negl(λ).

The Comp3 Assumption

Given D = (N, G, GT , e, g1, g2, g3, gα

1 gν

2 , gz

1gµ

2 ), where α, ν, z, µ R← ZN ,

no PPT adversary has a non-negligible advantage in distinguishing

T0 = e(g1, g1)αz ∈ GT from T1

R← GT .

50

Deﬁnition 3.9. We say that the Comp3 assumption holds if for all PPT

attackers A it is true that AdvComp2

A

(λ) ≤ negl(λ).

3.3

Implementation of Bilinear Groups using Elliptic
Curves

This section is a short introduction to the theory of elliptic curves and

their use in implementing bilinear pairing groups. We give a high level overview

of the elliptic curves over ﬁnite ﬁelds and the pairing operations on them. For

more information the reader is referred to [14, 15, 108].

3.3.1 Elliptic Curves

An elliptic curve E deﬁned over a ﬁeld F contains the set of points of

the equation

y2 = x3 + Ax + B

where A and B are constants in F. The coordinates of the points can belong

possibly to an extension ﬁeld L ⊇ F. The set of points of the curve also

includes a special point denoted by ∞. Formally, the elliptic curve group with

points in the ﬁeld L is deﬁned as

E(L) = {∞} ∪ (cid:8)(x, y) ∈ L × L|y2 = x3 + Ax + B(cid:9)

A special “addition” operation is deﬁned over the points of each elliptic

curve. We will not go into the details or the deﬁnition of addition on elliptic

curves, since we treat it as a black box operation with speciﬁc properties.

51

When the underlying ﬁeld L is the ﬁeld of the real numbers R, the addition

of two points P1, P2 ∈ E(R) is deﬁned as the symmetric point P3 = (x3, y3)

with respect to the x-axis of the intersection point −P3 = (x3, −y3) of the

straight line through P1 and P2 with the graph of the elliptic curve. The

important property of any elliptic curve is that the points of E(L) with the

addition operation form an abelian group with ∞ as the identity element. For

our constructions, we will denote this operation by the multiplicative sign ·

which is more common in the cryptographic community. For clarity with our

multiplicative notation we denote the ∞ point as 1, 1G, etc. However in this

section only we follow the additive notation for points of elliptic curves and

the deﬁnition of pairings.

In cryptography we are interested only in elliptic curve groups with

points in ﬁnite ﬁelds Fq. These are ﬁelds of order q = pn, where p is a prime

number and n a positive integer. Since there is only a ﬁnite number of possible

pairs (x, y) ∈ Fq ×Fq, we know that the number of points in E(Fq) is ﬁnite and

therefore it is a ﬁnite abelian group. For ﬁnite elliptic curve groups there is

no geometric intuition for the group operation but the formulas are the same

as the case for R.

3.3.2 Tate-Lichtenbaum Pairing over Finite Fields

In this section we introduce the modiﬁed Tate-Lichtenbaum pairing

operation on elliptic curves of ﬁnite order. This is commonly used in applica-

tions of elliptic curves to cryptography, since it has several properties useful for

52

simplifying the various implementations. However, the ﬁrst pairing operation

used for cryptographic application [21] was the Weil pairing.

Let Fq be a ﬁnite ﬁeld of order q and E be an elliptic curve deﬁned

over Fq. Let r be a positive integer coprime to q which divides the order of
q|xr = 1(cid:9), i.e. the set of the r-th roots of unity in the
E(Fq). Let µr = (cid:8)x ∈ F∗
algebraic closure of Fq. Then the ﬁeld K = Fq(µr) is some ﬁnite extension Fqk.

The number k is called the embedding degree of the elliptic curve and it is the

smallest positive integer such that r divides (qk − 1).

Let E(Fqk)[r] be the set of points in E(Fqk) of order r. Formally,

E(Fqk)[r] = (cid:8)P ∈ E(Fqk)|rP = ∞(cid:9)

The modiﬁed Tate-Lichtenbaum pairing is an eﬃciently computable

binary operation

τr : E(Fqk)[r] × E(Fqk)/rE(Fqk) → µr

The ﬁrst argument of the pairing is an element of the group E(Fqk)[r],

while the second argument is an element of the group of the equivalence classes

E(Fqk)/rE(Fqk). Both groups have size r. The equivalence relation deﬁning
the classes of the second group acts on two points P1, P2 ∈ E(Fqk) and P1 ≡ P2
if and only if P1 − P2 ∈ rE(Fqk). The Tate-Lichtenbaum pairing satisﬁes the

properties required in Sec. 3.1.1 adapted to the asymmetric group case, where

G, H, GT are cyclic groups and G ⊆ E(Fqk)[r], H ⊆ E(Fqk)/rE(Fqk), and
GT ⊆ µr.

53

3.3.3 Supersingular Curves and Distortion Maps

An important class of elliptic curves with many applications in pairing

based cryptography is the so called supersingular curves. An elliptic curve

E over the ﬁeld Fq, where q is a power of a prime p, is called supersingular

if the order of E(Fq) is congruent to 1 modulo p, i.e.

|E(Fq)| ≡ 1 (mod p).

For points on these curves there exists at least one eﬃciently computable

endomorphism on E that maps a point of E(Fq) to a point in E(Fqk) called

distortion map.

More speciﬁcally let P be a point in E(Fq) with prime order r. There-

fore P ∈ E(Fqk)[r]. Suppose the embedding degree k is greater than 1 and
E(Fqk) has no points of order r2. Let φ be an endomorphism of E. It can be
proved that if φ(P ) /∈ E(Fq), then τr(P, φ(P )) (cid:54)= 1.

The existence of the above distortion map φ allows as to consider sym-

metric bilinear groups where of order r. If we restrict the pairing to a single

cyclic subgroup of the elliptic curve, it can be proved that τr(Q, φ(P )) =

τr(P, φ(Q)) for any two points P, Q in the cyclic subgroup. As a result the

pairing deﬁned as e(P, Q) ..= τr(P, φ(Q)) is symmetric. In the Table 3.1 you

can see the parameters and the distortion maps of the two types of supersin-

gular elliptic curves used in this thesis.

3.3.4 Prime vs Composite Order Group Operations

In order to demonstrate the generic diﬀerence in the eﬃciency of prime

order vs composite order implementations, we timed the group exponentiation

54

Fq
Curve
y2 = x3 + a
q ≡ 2 (mod 3)
y2 = x3 + x q ≡ 3 (mod 4)

k
2
2

|E(F q)| Distortion map
(x, y) (cid:55)→ (ζ3x, y)
(x, y) (cid:55)→ (−x, iy)

q + 1
q + 1

Table 3.1: Two types of supersingular elliptic curves. These are curves over
the ﬁeld Fq where q satisﬁes the stated restrictions and k is the embedding
degree. ζ3 is a cubic root of unity in Fq, while i is the imaginary element such
that i2 = −1 in Fq.

(of a random group element with a random exponent) and pairing operations

(on random group elements) in the MIRACL framework [31] for diﬀerent se-

curity levels. The benchmarks were executed on a dual core Intel R(cid:13) Xeon R(cid:13)

CPU W3503@2.40GHz with 2.0GB RAM running Ubuntu R10.04. The ellip-

tic curve utilized for all benchmarks was the super-singular (symmetric) curve

y2 = x3 + 1 mod p with embedding degree 2 for suitable primes p.

In table 3.2 we can see the signiﬁcant gap between the timings in prime

and composite order groups for the same security levels. This is the main

reason that we tried to utilize prime order groups for our construction.

55

Group exponentiation
Security Level (Bits) Prime Prod. of 2 primes Prod. of 3 primes
201.6
1404.3
4512.5
66526.0

66.9
448.1
1402.5
20097.0

3.5
14.8
34.4
273.8

80
112
128
192

Pairing
Security Level (Bits) Prime Prod. of 2 primes Prod. of 3 primes
762.3
5485.2
17494.4
263538.1

245.3
1706.8
5428.2
79046.8

13.9
65.7
176.6
1752.3

80
112
128
192

Table 3.2: Average timing results in milliseconds over 100 repeats of group
exponentiations and pairings in MIRACL.

56

CHAPTER 4

Identity and Attribute-Based Encryption
Systems

In this chapter we present the formal deﬁnitions for identity and attribute-

based encryption systems. The former serve as an essential stepping stone

toward the latter, as it was the case for our leakage-resilient ABE construction

of Chap. 5.

4.1

IBE Deﬁnition

An Identity-Based Encryption (IBE) system (ﬁrst introduced in [100])

is a public key cryptosystem which allows users to encrypt knowing only the

recipient’s identity and some public parameters of the systems (this means

that individual public keys are not needed). Formally, an IBE scheme consists

of four PPT algorithms. In order to allow leakage on many master keys, we

extend the functionality of the usual key generation algorithm by allowing it

57

to take the empty string, denoted by (cid:15), as input.

Setup(1λ) → (PP, MSK) The setup algorithm takes an integer secu-

rity parameter, λ, as input and outputs the public parameters, PP, and the

original master key, MSK. The remaining algorithms take implicitly the secu-

rity parameter and the public parameters as inputs. The security parameter

is encoded in unary, so that all algorithms run in polynomial time in λ.

KeyGen(MSK(cid:48), X) → K The key generation algorithm takes in a mas-

ter key, MSK(cid:48), and either X = ID, an identity, or X = (cid:15), the empty string1.

In the former case, it outputs a secret key, K = SK, for the identity ID.

In the latter case, it outputs another master key, K = MSK(cid:48)(cid:48), such that

(cid:107)MSK(cid:48)(cid:48)(cid:107) = (cid:107)MSK(cid:48)(cid:107) 2. This new master key can now be used instead of the

original key in calls of Keygen (either with ID or with (cid:15) as input).

Encrypt(M, ID) → CT The encryption algorithm takes in a message,

M , and an identity, ID, and outputs a ciphertext, CT.

Decrypt(CT, SK) → M The decryption algorithm takes in a cipher-

text, CT, and a secret key, SK. It outputs a message M .

The correctness requirement is that if the identity ID used during

encryption is the same as the identity of the secret key used during decryption,

then the output of Decrypt is the encrypted message M . That is, for all

1This is not the standard deﬁnition of KeyGen in IBE systems. We augmented it to
accept the empty string in order to work as an update algorithm for the master key and
eventually achieve security in the Continual Leakage Model (see Section ).

2This restriction prevents expansion of the master key.

58

MSK, PP generated by a call to Setup for all master keys MSK(cid:48) generated

by applying the KeyGen algorithm with the empty string and a previously

generated master key, and for all M, ID

Decrypt(Encrypt(M, ID), KeyGen(MSK(cid:48), ID)) = M

4.1.1 Dual System IBE

As noted in Sec. 2.3 a dual system encryption system admits semi-

functional secret keys and ciphertexts along with the normal components.

Therefore it consists of two additional algorithms:

KeyGenSf(MSK(cid:48), X) → ˜K The semi-functional key generation algo-

rithm takes in a normal master key, MSK(cid:48), and either X = ID, an identity,

or X = (cid:15), the empty string. In the former case, it outputs a semi-functional

secret key, ˜K = ˜SK, for the identity ID. In the latter case, it outputs a semi-

(cid:48)(cid:48)
functional master key, ˜K = ˜MSK

. Notice that the master key used as input

to the algorithm is always normal.

EncryptSf(M, ID) → ˜CT The encryption algorithm takes in a mes-

sage, M , and an identity, ID, and outputs a semi-functional ciphertext, CT.

4.2 ABE Deﬁnitions

In this section we present the formal deﬁnitions of the diﬀerent notions

of attribute-based encryption systems. For simplicity of notation, we do not

include the security parameter λ as input to the algorithms, except Setup and

59

GlobalSetup. We assume that it is implicitly included in the (global) public

parameters.

4.2.1 Ciphertext-Policy ABE

A ciphertext-policy attribute-based encryption scheme consists of the

following four PPT algorithms:

Setup (cid:0)1λ, U(cid:1) R→ (PP, MSK): The Setup algorithm takes as inputs the

security parameter λ ∈ N encoded in unary and a description of the attribute

universe U 3. It outputs the public parameters PP and the master secret key

MSK.

KeyGen (PP, MSK, S) R→ SK: The key generation algorithm takes as

inputs the public parameters PP, the master secret key MSK and a set of

attributes S ⊆ U. The algorithm generates a secret key corresponding to S.

Encrypt (PP, M, A) R→ CT: The encryption algorithm takes as inputs

the public parameters PP, a plaintext message M , and an access structure A

on U. It outputs the ciphertext CT.

Decrypt (PP, SK, CT) → {M, ⊥}: The deterministic decryption al-

gorithm takes as inputs the public parameters PP, a secret key SK, and a

ciphertext CT. It outputs either the plaintext M , when the collection of at-

tributes satisﬁes the access structure of the ciphertext, or ⊥ when decryption

fails.

3See Sec. 4.2.4 for more information on the description of the attribute universe.

60

Correctness: We require that a CP-ABE scheme is correct, i.e the

decryption algorithm correctly decrypts a ciphertext of an access structure A

with a secret key on Swhen S is an authorized set of A. Formally:

Deﬁnition 4.1. A CP-ABE scheme is correct when for all messages M , and

all attribute sets S and access structures A with S ∈ A (i.e. for S authorized):



Pr


Decrypt (PP, SK, CT) (cid:54)= M

(cid:12)
(cid:12)
(cid:12)
(cid:12)
(cid:12)
(cid:12)
(cid:12)

(PP, MSK) R← Setup (cid:0)1λ(cid:1)
SK R← KeyGen (PP, MSK, S)
CT R← Encrypt (PP, M, A)




 ≤ negl(λ)

where the probability is taken over all random coins of all algorithms.

As noted in Sec. 2.3, in case the ABE scheme is of the dual system

encryption type it also consists of the following two semi functional algorithms:

KeyGenSf (PP, MSK, S) R→ SK: The key generation algorithm takes

as inputs the public parameters PP, a normal master secret key MSK and a

set of attributes S ⊆ U. The algorithm generates a semi-functional secret key

corresponding to S.

EncryptSf (PP, M, A) R→ CT: The encryption algorithm takes as in-

puts the public parameters PP, a plaintext message M , and an access structure

A on U. It outputs the semi-functional ciphertext CT.

4.2.2 Key-Policy ABE

The only diﬀerence between a key-policy and a ciphertext-policy ABE

scheme is that the roles of the keys and the ciphertexts with respect to the

61

policies and the attribute sets are reversed.

In the KP-ABE case each key

is tied to a policy instead of an attribute set. A key-policy attribute-based

encryption scheme consists of the following four PPT algorithms:

Setup(1λ, U) R→ (PP, MSK): The Setup algorithm takes as inputs the

security parameter λ ∈ N encoded in unary and a description of the attribute

universe U 3. It outputs the public parameters PP and the master secret key

MSK.

KeyGen(PP, MSK, A) R→ SK: The key generation algorithm takes as

inputs the public parameters PP, the master secret key MSK and an access

structure A on U. The algorithm generates a secret key corresponding to A.

Encrypt(PP, M, S) R→ CT: The encryption algorithm takes as inputs

the public parameters PP, a plaintext message M , and a set of attributes

S ⊆ U. It outputs the ciphertext CT.

Decrypt(PP, SK, CT) → {M, ⊥}: The deterministic decryption al-

gorithm takes as inputs the public parameters PP, a secret key SK, and a

ciphertext CT. It outputs either the plaintext M , when the collection of at-

tributes satisﬁes the access structure of the ciphertext, or ⊥ when decryption

fails.

Correctness: We require that a KP-ABE scheme is correct, i.e the

decryption algorithm correctly decrypts a ciphertext on S with a secret key of

an access structure A when S is an authorized set of A. Formally:

Deﬁnition 4.2. A KP-ABE scheme is correct when for all messages M , and

62

all attribute sets S and access structures A with S ∈ A (i.e. for S authorized):



Pr


Decrypt(PP, SK, CT) (cid:54)= M

(cid:12)
(cid:12)
(cid:12)
(cid:12)
(cid:12)
(cid:12)
(cid:12)

(PP, MSK) R← Setup(1λ)
SK R← KeyGen(PP, MSK, A)
CT R← Encrypt(PP, M, S)




 ≤ neglλ

where the probability is taken over all random coins of all algorithms.

4.2.3 Multi-Authority ABE

A multi-authority ciphertext-policy attribute-based encryption system

consists of the following ﬁve algorithms:

GlobalSetup(1λ, U, UΘ) R→ GP: The global setup algorithm takes as

inputs the security parameter λ ∈ N encoded in unary, a description of the at-

tribute universe U, and a description on the authority universe UΘ. It outputs

the public global parameters for the system.

We assume that the description of a function T : U → UΘ is included

in the global parameters. This function maps each attribute to the unique

authority it belongs to.

AuthSetup(GP, θ) R→ (PKθ, SKθ): The authority θ ∈ UΘ calls the au-

thority setup algorithm during its initialization with the global parameters GP

as input and receives its public / secret key pair (PKθ, SKθ). Each authority

is supposed to call this algorithm during its initialization, store the authority

secret key SKθ, and publish the public key PKθ.

KeyGen(GP, GID, SKθ, u) R→ KGID,u: The key generation algorithm

takes in the global identiﬁer GID of a user, the secret key of the authority

63

θ, an attribute u controlled by this authority, and the global parameters. It

outputs a key for the identity - attribute pair (GID, u).

Encrypt(GP, M, A, {PKθ}θ∈CΘ

) R→ CT: The encryption takes in a mes-

sage M , an access structure A, a set of public keys {PKθ}θ∈CΘ
parameters. The set CΘ is the set of the authorities relevant to the access

, and the global

structure A(See Sec. 2.1.2 for a description of the relevant authorities). The

algorithm outputs the ciphertext CT.

Decrypt(GP, {KGID,u}u∈S , CT) → {M, ⊥}: The deterministic decryp-

tion algorithm takes in a ciphertext CT, the set of keys of a single user GID

corresponding to diﬀerent attributes u, and the global parameters. It outputs

either the message M , when the collection of attributes satisﬁes the access

structure of the ciphertext, or ⊥ when decryption fails.

Correctness: We require that a MA-CP-ABE scheme is correct, i.e.

the decryption algorithm correctly decrypts a ciphertext on A with a secret

key of the attribute set S, when S is an authorized set of A. All the public

keys on the relevant authorities of the access structure A and the secret keys

of the attribute set S should have been created by the AuthSetup algorithm.

For simplicity of the deﬁnition we include the entire universe of authorities.

Formally:

Deﬁnition 4.3. A MA-CP-ABE scheme is correct when for any user GID, for

all messages M , and all attribute sets S and access structures A with S ∈ A

64

(i.e. for S authorized):










Pr

Decrypt(GP,
{KGID,u}u∈S , CT) (cid:54)= M

(cid:12)
(cid:12)
(cid:12)
(cid:12)
(cid:12)
(cid:12)
(cid:12)
(cid:12)
(cid:12)
(cid:12)
(cid:12)

GP R← GlobalSetup(1λ)

(cid:110)

(PKθ, SKθ) R← AuthSetup(GP, θ)

(cid:110)

KGID,u

R← KeyGen (cid:0)GP, GID, SKT(u), u(cid:1)(cid:111)
(cid:1)
CT R← Encrypt (cid:0)GP, M, A, {PKθ}θ∈UΘ

(cid:111)

θ∈UΘ










u∈S

≤ negl(λ)

where the probability is taken over all random coins of all algorithms.

4.2.4 Small Universe, Large Universe, and Unbounded Construc-

tions

Orthogonal to the above deﬁnitions, we characterize the ABE schemes

with respect to the attribute universe size with the following properties:

Small Universe Constructions In these systems, the size of the attribute

universe U is polynomial in the security parameter λ. Typically for

construction of this type, the number of group elements of the public

parameters, secret keys, and/or ciphertexts depends polynomially on

|U|. As a result, the designer of these systems has to decide during setup

on a trade oﬀ between the expressiveness of the diﬀerent policies (the

bigger the universe, the more expressive the policies) and the eﬃciency

of the implementation (the larger the universe, the less eﬃcient scheme).

Large Universe Constructions In these systems, the size of the attribute

universe is exponential in the security parameter λ, while the size of the

public parameters, secret keys, and ciphertexts is polynomial λ. This

is obviously a desired feature, since in practice any possible attribute

65

can be used in the policies of these systems. For example, the attribute

universe can be the set of character strings of up to 128 characters.

An extra property that can be applied to both of the above notions is

the following:

Unbounded Constructions In unbounded constructions the length of the

public parameters, keys and ciphertexts depends only on λ and is inde-

pendent of the size of the attribute universe |U|.

According to the above deﬁnitions, a large universe ABE scheme is

also unbounded, while a small universe ABE scheme can be either bounded

or unbounded. Actually, in several works [74] the term unbounded implied

a large universe construction. The only small universe and unbounded ABE

is the construction of Okamoto and Takashima [88], where all the encryption

components are of constant length, but the security proof requires the size of

the attribute universe to be polynomial in the security parameter. In this case,

the trade oﬀ is happening between expressiveness and proven security of the

implementation.

A common approach to construct large universe schemes from small

universe ones is to use a hash function that maps attributes from an exponen-

tial sized set to another exponential sized set. However, in this case the hash

function has to be modeled as a random oracle in the security proof, which

implies weaker security guarantees.

66

With respect to the inputs to the Setup algorithm of diﬀerent schemes,

the small universe constructions take as input (a description of) the entire

universe U, while for the large universe constructions the attribute universe

depends typically on the security parameter only. In these cases, the Setup

algorithm takes as input only 1λ. Finally, for the multi-authority setting, we

note that the universe of authorities is considered to be polynomially bounded

(although this is not necessary for our security proof in Sec. 6.3), since we

assume that at most a polynomial number of public authorities is going to be

deployed at any given time.

Our constructions of Chap. 6 are large-universe constructions secure

under various security notions, and more speciﬁcally the attribute universe is

Z∗

p where p is a prime number with (cid:107)p(cid:107) = λ. Since practicality was one of

our main goals in Chap. 6 we required our constructions to be large universe

in order to achieve maximum expressiveness. On the other hand, the robust

construction of Chap. 5 is a small-universe (bounded) construction. That is,

the size of the public parameters depends linearly of the size of the attribute

universe, set during the Setup algorithm.

4.2.5 Dual System CP-ABE

A dual system CP-ABE system consists of the additional two algo-

rithms:

KeyGenSf (PP, MSK, S) R→ ˜SK: The key generation algorithm takes

as inputs the public parameters PP, the master secret key MSK and a set

67

of attributes S ⊆ U. The algorithm generates a semi-functional secret key

corresponding to S.

EncryptSf (PP, M, A) R→ ˜CT: The encryption algorithm takes as in-

puts the public parameters PP, a plaintext message M , and an access structure

A on U. It outputs the semi-functional ciphertext ˜CT.

4.3 Security Notions

In this section we present the various security notions under which our

constructions are secure. All security notions are deﬁned via security games

between a challenger C and an attacker A. In all games the attacker outputs a

pair of messages M0 and M1 and receives an encryption of Mb, where b R← {0, 1}

is a random bit picked by the challenger. The goal of the attacker is to guess

which message was encrypted. Its guess/output is a bit b(cid:48) ∈ {0, 1} and its

success is measured by the advantage deﬁned as

AdvA(λ) ..= |2 · Pr [b(cid:48) = b] − 1| = |Pr [b(cid:48) = 1|b = 1] − Pr [b(cid:48) = 1|b = 0]|

4.3.1 CP-ABE Security Notions

In this section we present the deﬁnition of adaptive (or full) security for

CP-ABE schemes. This is described by a game between a challenger and an

attacker and is parameterized by the security parameter λ ∈ N. The phases

of the adaptive security game are the following:

Setup: The challenger calls the Setup(1λ) algorithm and sends the

68

public parameters PP to the attacker.

Query Phase 1:

In this phase the attacker can adaptively ask for

secret keys for the sets of attributes S1, S2, . . . , SQ1. For each Si the challenger

calls KeyGen(MSK, Si) → SKi and sends SKi to the attacker.

Challenge: The attacker declares an access structure A∗ and two

equal-length plaintexts M0 and M1. The challenger receives (A∗, M0, M1) and

ﬂips a random coin b ∈ {0, 1}. After calling Encrypt(Mb, A∗) → CT, he sends

CT to the attacker.

The restriction that has to be satisﬁed by the access structure A∗ is

that none of the queried sets in Phase 1 satisﬁes it, i.e. ∀i ∈ [Q1] : Si /∈ A∗.

Query Phase 2: This the same as query phase 1. The attacker

asks for the secret key for the sets SQ1+1, SQ1+2, . . . , SQ, for which the same
restriction holds: ∀i ∈ [Q] : Si /∈ A∗.

Guess: The attacker outputs his guess b(cid:48) ∈ {0, 1} for b.

Deﬁnition 4.4. A CP-ABE scheme is adaptively secure if all PPT attackers

have at most a negligible advantage in λ in the adaptive security game.

A weaker notion of security for CP-ABE scheme is when the attacker

declares the challenge access structure at the beginning of the game. That is,

the selective security game is the same as the adaptive security game except

that the Setup phase is preceded by the following phase:

Initialization:

In this phase the attacker declares the challenge ac-

cess structure A∗, which he will try to attack, and sends it to the challenger.

69

As before all secret key queries should satisfy the same restriction:

∀i ∈ [Q] : Si /∈ A∗.

Deﬁnition 4.5. A CP-ABE scheme is selectively secure if all PPT attackers

have at most a negligible advantage in λ in the selective security game.

4.3.2 KP-ABE Security Notions

Similarly, the phases of the adaptive security game for KP-ABE schemes

are the following:

Setup: Here the challenger calls the Setup(1λ) algorithm and sends

the public parameters PP to the attacker.

Query Phase 1:

In this phase the attacker can adaptively ask for

secret keys for the access structures A1, A2, . . . , AQ1. For each Ai the challenger
calls KeyGen(MSK, Ai) → SKi and sends SKi to the attacker.

Challenge: The attacker declares an attribute set S ∗ ⊆ U and two

equal-length plaintexts M0 and M1. The challenger receives (S ∗, M0, M1) and

ﬂips a random coin b ∈ {0, 1}. After calling Encrypt(Mb, S ∗) → CT, he sends

CT to the attacker.

The restriction that has to be satisﬁed by the challenge set S ∗ is that

none of the queried policies is satisﬁed by it, i.e. ∀i ∈ [Q1] : S ∗ /∈ Ai.

Query Phase 2: This the same as query phase 1. The attacker asks

for the secret key for the access structures AQ1+1, AQ1+2, . . . , AQ, for which the
same restriction holds: ∀i ∈ [Q] : S ∗ /∈ Ai.

70

Guess: The attacker outputs his guess b(cid:48) ∈ {0, 1} for b.

Deﬁnition 4.6. A KP-ABE scheme is adaptively secure if all PPT attackers

have at most a negligible advantage in λ in the adaptive security game, where

the advantage of an attacker is deﬁned as Adv = Pr [b(cid:48) = b] − 1/2.

As before, we deﬁne the weaker notion of security via the selective

security game. This is the same as the adaptive security game except that the

Setup phase is preceded by the following phase:

Initialization:

In this phase the attacker declares the challenge at-

tribute set S ∗, which he will try to attack, and sends it to the challenger.

All secret key queries should satisfy the restriction: ∀i ∈ [Q] : S ∗ /∈ A∗
i .

Deﬁnition 4.7. A KP-ABE scheme is selectively secure if all PPT attackers

have at most a negligible advantage in λ in the selective security game.

4.3.3 Multi-Authority Static Security

In this section we will deﬁne the static (or non-adaptive) security game

between a challenger and an attacker. The diﬀerence between this security

game and the adaptive one is that all queries done by the attacker are sent

to the challenger immediately after seeing the public parameters. As usual,

we also allow the attacker to corrupt a certain set of authorities that he can

control. These authorities are chosen by the attacker after seeing the global

parameters and remain the same until the end of the game.

71

The static security game is parameterized by the security parameter

λ and consists of the following phases:

Global Setup: The challenger calls GlobalSetup(1λ) → GP and gives

the global parameters GP to the attacker.

Attacker’s Queries: Then the attacker responds with (CΘ, NΘ, Q,

(M0, M1), A) where:

• A set CΘ ⊆ UΘ of corrupt authorities and their respective public keys

{PKθ}θ∈CΘ, which he might have created in a malicious way4.

• A set NΘ ⊆ UΘ of the non-corrupt authorities for which the adversary

requests the public keys. Obviously, it should be disjoint from the set of

corrupt authorities.

• A sequence Q = {(GIDi, Si)}m

i=1 of the secret key queries, where the

global identities GIDi are distinct and Si ⊆ U with T(Si) ∩ CΘ = ∅.

A pair (GIDi, Si) in this sequence denotes that the attacker requests the

secret keys for the user GIDi with attributes from the set Si. That is, for

every u ∈ Si the attacker gets a key KGIDi,u ← KeyGen(GIDi, SKT(u),

u, GP). According to the restriction T(Si) ∩ CΘ = ∅, none of these keys

come from a corrupt authority.

• Two messages M0, M1 of equal length, and a challenge access structure

A encoded in a suitable form. We require that for every i ∈ [m] the

4The only requirement is that they have the correct type.

72

set Si ∪ (cid:83)
where (cid:83)

θ∈CΘ

θ∈CΘ

T−1(θ) is a unauthorized set of the access structure A,

T−1(θ) is the set of all the attributes belonging to corrupt

authorities. This way, the attacker will not be able to trivially win the

game by decrypting the challenge ciphertext with a secret key given to

him augmented with the key components from the corrupt authorities.

Challenger’s Replies:

The challenger ﬂips a random coin b R←

{0, 1} and replies with:

• The public keys PKθ ← AuthSetup(GP, θ) for all θ ∈ NΘ.

• The secret keys KGIDi,u ← KeyGen(GIDi, SKT(u), u, GP) for all i ∈ [m]

and for all u ∈ Si.

• The challenge ciphertext CT∗ ← Encrypt(Mb, A, {PKθ}, GP) where

{PKθ} is the set of all authority public keys (corrupt and non corrupt).

Guess:

The attacker outputs a guess b(cid:48) ∈ {0, 1}.

Deﬁnition 4.8. A MA-CP-ABE scheme is statically secure if all PPT attack-

ers have at most a negligible advantage in λ in the static security game.

4.3.4

IBE Leakage-Resilient Adaptive Security

The security of our IBE system is based on a game, called MasterLeak.

It is a modiﬁed version of the usual IbeCpa security game.

In that game,

the attacker can make a polynomial number of KeyGen queries for identities

73

other than the challenge identity. Each of these queries returns a secret key of

the requested identity. The main idea of our security game is to allow these

queries and in addition allow leakage on the master key and secret keys of

the challenge identity. The only restriction we impose is that it can not get

leakage of more than (cid:96)MSK bits per master key (remember we can have many

master keys) and (cid:96)SK bits per secret key, where (cid:96)MSK, (cid:96)SK are parameters of

the game.

The game starts with a setup phase, where the challenger runs the

setup algorithm and gives the attacker the public parameters. It also gives

the attacker a handle (i.e. reference) to the master key. We now allow the

attacker to make three kinds of queries, called Create, Leak and Reveal.

With a Create query, the attacker asks the challenger to create a key and

store it. The attacker supplies a handle that refers to a master key to be used

in the key generation algorithm. Each such query returns a unique handle-

reference to the generated key, so that the attacker can refer to it later and

either apply a leakage function to it and/or ask for the entire key. The original

master key (the one created in the Setup algorithm) gets a handle of 0.

Using a handle, the attacker can make a leakage query Leak on any key

of its choice. Since all queries are adaptive (the attacker has the ability to leak

from each key a few bits at the time, instead of requiring the leakage to occur

all at once) and the total amount of leakage allowed is bounded, the challenger

has to keep track of all keys leaked via these queries and the number of leaked

bits from each key so far. Thus, it creates a set T that holds tuples of handles,

74

identities, keys, and the number of leaked bits. Each Create query adds a

tuple to this set and each Leak query updates the number of bits leaked.

The Reveal queries allow the attacker to get access to an entire secret

key. They get as input a handle to a key and the challenger returns this secret

key to the attacker. The obvious restriction is that the attacker can not get a

master key, since it would trivially break the system. For the same reason, no

key for the challenge identity should be revealed and thus the challenger has

to have another set to keep track of the revealed identities. We will denote this

set by R. We also note that the Reveal queries model the attacker’s ability to

“change its mind” in the middle of the game on the challenge identity. Maybe

the attacker, after getting leakage from a secret key, decides that it is better

to get the entire key via a Reveal query. Thus we achieve the maximum level

of adaptiveness.

We now deﬁne our game formally. The security game is parameterized

by a security parameter λ and two leakage bounds (cid:96)MSK = (cid:96)MSK(λ), (cid:96)SK =

(cid:96)SK(λ). The master keys’, secret keys’ and identities’ spaces are denoted by

MK, SK, and I, respectively. We assume that the handles’ space is H = N.

The game MasterLeak consists of the following phases:

Setup: The challenger makes a call to Setup(1λ) and gets a master

key MSK and the public parameters PP. It gives PP to the attacker. Also,

it sets R = ∅ and T = {(0, (cid:15), MSK, 0)}. Remember that R ⊆ I and T ⊆

H × I × (MK ∪ SK) × N (handles - identities - keys - leaked bits). Thus

initially the set T holds a record of the original master key (no identity for it

75

and no leakage so far). Also a handle counter H is set to 0.

Phase 1:

In this phase, the adversary can make the following queries

to the challenger. All of them can be interleaved in any possible way and the

input of a query can depend on the outputs of all previous queries (adaptive

security).

• Create(h, X): h is a handle to a tuple of T that must refer to a master

key and X can be either an identity ID or the empty string (cid:15).

The challenger initially scans T to ﬁnd the tuple with handle h. If the

identity part of the tuple is not (cid:15), which means that the tuple holds a

secret key of some identity, or if the handle does not exist, it responds

with ⊥.

Otherwise, the tuple is of the form (h, (cid:15), MSK(cid:48), L). Then the chal-

lenger makes a call to KeyGen(MSK(cid:48), X) → K and adds the tuple

(H + 1, X, K, 0) to the set T . K is either a secret key for identity ID

or another master key. After that, it updates the handle counter to

H ← H + 1.

• Leak(h, f ): In this query, the adversary requests leakage from a key

that has handle h ∈ N with a polynomial-time computable function f of

constant output size5 acting on the set of keys.

5We apply this restriction so that the adversary does not get any “extra” information
about the input; only the output bits of the function. This restriction is also present in
other works (e.g. in [28] they use circuits as leakage functions).

76

The challenger scans T to ﬁnd the tuple with the speciﬁed handle. It is

either of the form (h, ID, SK, L) or (h, (cid:15), MSK(cid:48), L) 6.

In the ﬁrst case, it checks if L+(cid:107)f (SK)(cid:107) ≤ (cid:96)SK. If this is true, it responds

with f (SK) and updates the L in the tuple with L + (cid:107)f (SK)(cid:107). If the

checks fails, it returns ⊥ to the adversary.

If the tuple holds a master key MSK(cid:48), it checks if L + (cid:107)f (MSK(cid:48))(cid:107) ≤

(cid:96)MSK. If this is true, it responds with f (MSK(cid:48)) and updates the L with

L + (cid:107)f (MSK(cid:48))(cid:107). If the checks fails, it returns ⊥ to the adversary.

• Reveal(h): Now the adversary requests the entire key with handle h.

The challenger scans T to ﬁnd the requested entry. If the handle refers

to a master key tuple, then the challenger returns ⊥. Otherwise, we

denote the tuple by (h, ID, SK, L). The challenger responds with SK

and adds the identity ID to the set R.

Challenge: The adversary submits a challenge identity ID∗ /∈ R

and two messages M0, M1 of equal size. The challenger ﬂips a uniform coin

c R← {0, 1} and encrypts Mc under ID∗ with a call to Encrypt(Mc, ID∗). It

sends the resulting ciphertext CT∗ to the adversary.

Phase 2:

This is the same as Phase 1 with the restriction that

the only queries allowed are Create and Reveal queries that involve a (non-

master) secret key with identity diﬀerent than ID∗. The reason for forbidding

6It can be the case that MSK(cid:48) is the original master key.

77

Leak queries on a master key and on ID∗ is that the adversary can encode

the entire decryption algorithm of CT∗ as a function on a secret key, and thus

win the game trivially if we allow these queries. For the same reason, the

challenger can not give an entire secret key of ID∗ to the adversary and hence

no Reveal queries involving ID∗ are allowed too. Leak queries on keys of

identities other than ID∗ are useless, since the adversary can get the entire

secret keys.

Guess:

The adversary outputs a bit c(cid:48) ∈ {0, 1}. We say it succeeds

if c(cid:48) = c.

The security deﬁnition we will use is the following:

Deﬁnition 4.9. An IBE encryption system Π is ((cid:96)MSK, (cid:96)SK)-master-leakage

secure if for all PPT adversaries A it is true that

AdvMasterLeak
A,Π

(λ, (cid:96)MSK, (cid:96)SK) ≤ negl(λ)

where AdvMasterLeak

A,Π

(λ, (cid:96)MSK, (cid:96)SK) is the advantage of A in game MasterLeak with

security parameter λ and leakage parameters (cid:96)MSK = (cid:96)MSK(λ), (cid:96)SK = (cid:96)SK(λ)

and is formally deﬁned as

AdvMasterLeak
A,Π

(λ, (cid:96)MSK, (cid:96)SK) =

(cid:12)
(cid:12)
(cid:12)
(cid:12)

Pr [A succeeds] −

(cid:12)
(cid:12)
(cid:12)
(cid:12)

1
2

,

where the probability is over all random bits used by the challenger and the

attacker.

78

4.3.5 CP-ABE Leakage-Resilient Adaptive Security

In this section we will deﬁne the MasterLeakAbe which models the adap-

tive (or full) security notion for the leakage resilient CP-ABE schemes. The

main diﬀerence with the regular adaptive game for CP-ABE schemes is that

in this case the attacker can ask for leakage on secret keys of his choice, even

if these secret keys can decrypt the challenge ciphertext. He might even ask

for leakage on the master secret key. Of course the attacker is not allowed to

leak on the entire keys, because otherwise he would be able to trivially win the

game. Hence, it is parameterized by two leakage bounds, (cid:96)MSK, (cid:96)SK ∈ N, that

bound the number of leaked bits that the attacker is allowed to acquire from

each master secret key7 and each secret key, respectively. As in the regular

game, the attacker is also allowed to retrieve entire keys under the restriction

that they can not decrypt the challenge ciphertext.

Since we are interested in adaptive security, we give to the attacker

the ability to postpone his decision on which keys are leaked, which ones

are revealed, and the challenge policy, as long as possible. For example, the

attacker might request leakage on some secret key and, depending on the result,

either get the entire key or stop leaking on it and use a challenge ciphertext

that can be decrypted by it. To achieve this functionality, the challenger upon

the creation of a key, assigns a handle to it (a unique integer) and provides to

7We might have many master secret keys because the scheme might support an update
algorithm that can output a fresh master secret key, consistent with the original public
parameters.

79

the attacker reference to it via this handle. Using this handle, the attacker can

either make many leakage queries or ask for a complete reveal on the key. The

challenger holds a record of the total number of leaked bits from each speciﬁc

handle, so that the leakage does not exceed the leakage bounds. Also every

time the attacker gets an entire key, the challenger stores the attribute set of

this key in another record in order to be able to check the restriction that the

challenge access structure is not satisﬁed by any of these keys

Formally the MasterLeakAbe game consists of the following phases:

Setup: The challenger makes a call to Setup(1λ, U) and gets a master

key MSK and the public parameters PP. It gives PP to the attacker. Also,

it sets R = ∅ (the revealed keys’ list) and T = {(0, U, MSK, 0)} (the handles’

list). Here, R ⊆ 2U and T ⊆ H × 2U × (MK ∪ SK) × N (handles - sets of

attributes - keys - leaked bits so far), where MK and SK is the space of master

keys and secret keys, respectively. Thus initially the set T holds a record of

the master key (universal attribute set for it and no leakage so far). Also a

handle counter H is set to 0.

Phase 1:

In this phase, the adversary can make the following queries

to the challenger. All of them can be interleaved in any possible way and

therefore the input of a query can depend on the outputs of all previous queries

(adaptive security).

• Create(h, S): h is a handle to a tuple of T that has to refer to a master

key. The attribute set S can be any subset of the universe U, including

80

U itself. If S = U, the attacker asks for the creation (via the update

algorithm) of another master key.

The challenger initially scans T to ﬁnd the tuple with handle h. If the

attribute set ﬁeld of the tuple is not U, which means that the tuple holds

a non-master key, or if the handle does not exist, it responds with ⊥.

Otherwise, the tuple is of the form (h, U, MSK(cid:48), L). Then the chal-

lenger makes a call to Keygen(MSK(cid:48), S) → K and adds the tuple

(H + 1, S, K, 0) to the set T . After that, it updates the handle counter

to H ← H + 1.

• Leak(h, f ): In this query, the adversary requests leakage from a key

that has handle h ∈ N with a polynomial-time computable function f

of constant output size acting on the set of keys. The challenger scans

T to ﬁnd the tuple with the speciﬁed handle. It is either of the form

(h, S, SK, L) or (h, U, MSK(cid:48), L).

In the ﬁrst case, it checks ﬁrst if L + (cid:107)f (SK)(cid:107) ≤ (cid:96)SK. If this is true, it

responds with f (SK) and updates the L in the tuple with L + (cid:107)f (SK)(cid:107).

If the check fails, it returns ⊥ to the adversary.

If the tuple holds a master key MSK(cid:48), it checks if L+(cid:107)f (MSK(cid:48))(cid:107) ≤ (cid:96)MSK.

If this is true, and responds with f (MSK(cid:48)) and updates the L with

L + (cid:107)f (MSK(cid:48))(cid:107). If the check fails, it returns ⊥ to the adversary.

• Reveal(h): Now the adversary requests the entire key with handle h.

The challenger scans T to ﬁnd the requested entry. If the handle refers

81

to a master key tuple, then the challenger returns ⊥. Otherwise, let’s

say the tuple is (h, S, SK, L). The challenger responds with SK and adds

the subset S to the set R.

Challenge: The adversary submits a challenge access structure A∗

with the restriction that no subset in R satisﬁes it. It also submits two mes-

sages M0, M1 of equal size. The challenger ﬂips a uniform coin c R← {0, 1} and

encrypts Mc under A∗ with a call to Encrypt(Mc, A∗). It sends the resulting

ciphertext CT∗ to the adversary.

Phase 2:

This is the same as Phase 1, except with the restriction

that the only allowed queries are Create and Reveal queries for secret keys

with attribute sets that do not satisfy A∗.

Guess:

The adversary outputs a bit c(cid:48) ∈ {0, 1}. We say it succeeds

if c(cid:48) = c.

Deﬁnition 4.10. A CP-ABE scheme is ((cid:96)MSK, (cid:96)SK)-master leakage secure if all

PPT attackers have at most a negligible advantage in λ in the MasterLeakAbe

game.

4.3.6 Three Properties for Leakage-Resilient Adaptive Security

To prove security of our leakage-resilient systems of Chapter 5, we will

ﬁrst deﬁne three properties. These are deﬁned similarly in both the IBE and

ABE cases. The only diﬀerence is that the keys correspond to identities in

the IBE case and attribute sets in the ABE case. Here, we will give the

82

deﬁnitions of semi-functional ciphertext invariance, the one semi-functional

key invariance, and semi-functional security in the ABE setting.

The MasterLeakC game is exactly the same as the MasterLeakAbe game

except that in the Challenge phase, the challenger uses EncryptSF instead

of Encrypt to create a semi-functional ciphertext, and returns this to the

adversary.

In the MasterLeakCK game the challenger again uses EncryptSF for

the challenge phase. However, the set of tuples T has a diﬀerent structure.

Each tuple holds for each key (master or secret) a normal and a semi-functional

version of it. In this game, all keys leaked or given to the attacker are semi-

functional. As we have noted above, the semi-functional key generation al-

gorithm takes as input a normal master key. Thus the challenger stores the

normal versions, as well the semi-functional ones so that it can use the normal

versions of master keys as input to KeyGen calls. More precisely, the challenger

additionally stores a semi-functional master key in tuple 0 by calling Key-

genSF(MSK, (cid:15)) after calling Setup. Thereafter, for all Create(h, X) queries,

the challenger makes an additional call to KeygenSF(MSK(cid:48), X), where MSK(cid:48)

is the normal version of the master key stored in tuple h. Leak and Reveal

queries act always on the semi-functional versions of each key.

The MasterLeakb game is similar to the MasterLeakCK game, with the

main diﬀerence being that the attacker can choose on which version of each key

to leak or reveal. In other words, on the ﬁrst leakage or reveal query on a key

of the augmented set T , the attacker tells the challenger whether it wants the

83

normal or the semi-functional version of the key. In order for the challenger

to keep track of the attacker’s choice on each key, we further augment each

tuple of T with a lock-value denoted by V ∈ N that can take one of the three

values:

• −1: That means that the attacker has not made a choice on this key yet

and the key is “unlocked”. This is the value the tuple gets, in a Create

query.

• 0: The attacker chose to use the normal version of the key on the ﬁrst

leakage or reveal query on it. All subsequent Leak and Reveal queries

act on the normal version.

• 1: The attacker chose the semi-functional version and the challenger

works as above with the semi-functional version.

To summarize, each tuple is of the form (h, X, K, (cid:101)K, L, V ) i.e. handle -

attribute set - normal key - semi-functional key - leakage - lock. For example,

the original master key is stored at the beginning of the game in the tuple

(0, U, MSK, KeygenSF(MSK, U ), 0, −1).

At some point, the attacker must decide on a challenge key which is

“unlocked”, V = −1, and tell this to the challenger. The challenger samples a

uniformly random bit b R← {0, 1} and sets V = b. Therefore, the attacker has

access to either the normal (if b = 0) or the semi-functional (if b = 1) version

of this key via Leak and Reveal queries. We note that if the attacker did not

84

make a choice for the original master key in tuple 0, it can choose this master

key as the challenge key.

The attacker is then allowed to resume queries addressed to either nor-

mal or semi-functional keys, with the usual restrictions (i.e. no leakage or

reveal queries on keys capable of decrypting the challenge ciphertext after the

attacker has seen the challenge ciphertext).

Semi-functional Ciphertext Invariance: We say that a dual system ABE

scheme ΠD has ((cid:96)MSK, (cid:96)SK)-semi-functional ciphertext invariance if for any

probabilistic polynomial time algorithm A, the advantage of A in the game

MasterLeakAbe is negligibly close to the advantage of A in the MasterLeakC

game. We denote this by:

(cid:12)
(cid:12)AdvMasterLeakAbe
A,ΠD

(λ, (cid:96)MSK, (cid:96)SK) − AdvMasterLeakC

A,ΠD

(λ, (cid:96)MSK, (cid:96)SK)(cid:12)

(cid:12) ≤ negl(λ).

Semi-functional Key Invariance: We say that a dual system ABE scheme

ΠD has ((cid:96)MSK, (cid:96)SK)-semi-functional key invariance if for any probabilistic poly-

nomial time algorithm A, the advantage of A in the MasterLeakC game is neg-

ligibly close to the advantage of A in the MasterLeakCK game. We denote this

by:

(cid:12)
(cid:12)AdvMasterLeakC
A,ΠD

(λ, (cid:96)MSK, (cid:96)SK) − AdvMasterLeakCK

A,ΠD

(λ, (cid:96)MSK, (cid:96)SK)(cid:12)

(cid:12) ≤ negl(λ).

One Semi-functional Key Invariance: We say that a dual system ABE

scheme ΠD has ((cid:96)MSK, (cid:96)SK)-one semi-functional key invariance if, for any prob-

85

abilistic polynomial time algorithm A, the advantage of A in the MasterLeakb

game with b = 0 is negligibly close to the advantage of A in the MasterLeakb

game with b = 1. We denote this by:

(cid:12)
(cid:12)AdvMasterLeak0
A,ΠD

(λ, (cid:96)MSK, (cid:96)SK) − AdvMasterLeak1

A,ΠD

(λ, (cid:96)MSK, (cid:96)SK)(cid:12)

(cid:12) ≤ negl(λ)

Semi-functional Security: We say that a dual system ABE scheme ΠD has

((cid:96)MSK, (cid:96)SK)-semi-functional security if for any probabilistic polynomial time

algorithm A, the advantage of A in the MasterLeakCK game is negligible. We

denote this by:

AdvMasterLeakCK
A,ΠD

(λ, (cid:96)MSK, (cid:96)SK) ≤ negl(λ).

The following theorems are proved below.

Theorem 4.11. If a dual system ABE scheme ΠD = ( Setup, Keygen, En-

crypt, Decrypt, KeygenSF, EncryptSF) has ((cid:96)MSK, (cid:96)SK) - semi - func-

tional ciphertext invariance, ((cid:96)MSK, (cid:96)SK) - semi - functional key invariance,

and ((cid:96)MSK, (cid:96)SK) - semi - functional security, then Π = ( Setup, Keygen,

Encrypt, Decrypt) is a ((cid:96)MSK, (cid:96)SK) - master - leakage secure ABE scheme.

Proof. The proof is straight-forward. We ﬁrst observe that playing the

MasterLeak game with system Π is exactly the same as playing the MasterLeak

game with system ΠD. The methods called are exactly the same. Therefore

we have that:

AdvMasterLeak
A,Π

(λ, (cid:96)MSK, (cid:96)SK) = AdvMasterLeak

A,ΠD

(λ, (cid:96)MSK, (cid:96)SK)

86

By semi-functional ciphertext invariance, we have that:

(cid:12)
(cid:12)AdvMasterLeak
A,ΠD

(λ, (cid:96)MSK, (cid:96)SK) − AdvMasterLeakC

A,ΠD

(λ, (cid:96)MSK, (cid:96)SK)(cid:12)

(cid:12) ≤ negl(λ).

By semi-functional key invariance, we have that:

(cid:12)
(cid:12)AdvMasterLeakC
A,ΠD

(λ, (cid:96)MSK, (cid:96)SK) − AdvMasterLeakCK

A,ΠD

(λ, (cid:96)MSK, (cid:96)SK)(cid:12)

(cid:12) ≤ negl(λ).

Thus, by the triangle inequality (and the fact that the sum of two

negligible functions is also a negligible function), we may conclude that

(cid:12)
(cid:12)AdvMasterLeak
A,ΠD

(λ, (cid:96)MSK, (cid:96)SK) − AdvMasterLeakCK

A,ΠD

(λ, (cid:96)MSK, (cid:96)SK)(cid:12)

(cid:12) ≤ negl(λ).

By semi-functional security, we know that

AdvMasterLeakCK
A,ΠD

(λ, (cid:96)MSK, (cid:96)SK) ≤ negl(λ).

Hence,

which implies that

AdvMasterLeak
A,ΠD

(λ, (cid:96)MSK, (cid:96)SK) ≤ negl(λ),

AdvMasterLeak
A,Π

(λ, (cid:96)MSK, (cid:96)SK) ≤ negl(λ).

(cid:3)

Theorem 4.12. If a dual system ABE scheme ΠD has ((cid:96)MSK, (cid:96)SK)-one semi-

functional key invariance, then it also has ((cid:96)MSK, (cid:96)SK)-semi-functional key in-

variance.

87

Proof. Suppose for contradiction that there is a PPT adversary A that breaks

the semi-functional key invariance property of our system, but ΠD has one

semi-functional key invariance. This means by deﬁnition that the diﬀerence

(cid:12)
(cid:12)AdvMasterLeakC
A,ΠD

(λ, (cid:96)MSK, (cid:96)SK) − AdvMasterLeakCK

A,ΠD

(λ, (cid:96)MSK, (cid:96)SK)(cid:12)
(cid:12)

(4.1)

is non-negligible. Then we will construct another PPT algorithm B that breaks

the one semi-functional key invariance of ΠD, which is a contradiction.

We denote by Q − 1 the maximum number of Create queries that A

makes. Thus, the total number of diﬀerent secret keys is Q (since we also

count the original master key). Since A is assumed to be polynomial-time, Q

is a polynomial in λ.

For q ∈ [0, Q] we deﬁne the game SFq to be like the MasterLeakC game

(with EncryptSF for the challenge phase), semi-functional versions for the

ﬁrst q diﬀerent keys, and normal versions for the remaining keys. The order

is deﬁned by the ﬁrst leakage or reveal query made on each key. As always,

master keys input to Keygen calls are normal. The semi-functional versions

are passed to A via leakage or reveal queries.

Notice that SF0 is the MasterLeakC game and SFQ is the MasterLeakCK

game. Hence, since the diﬀerence in advantages of SF0 and SFQ is non-

negligible in λ by (4.1) and Q is a polynomial in λ, there exists a q∗ ∈ [0, Q−1]

such that the diﬀerence

(cid:12)
(cid:12)AdvSFq∗
(cid:12)

A,ΠD

(λ, (cid:96)MSK, (cid:96)SK) − AdvSFq∗+1
A,ΠD

(λ, (cid:96)MSK, (cid:96)SK)

(cid:12)
(cid:12)
(cid:12)

88

is non-negligible. This means that the algorithm A has a non-negligible dif-

ference in the advantages when playing game SFq∗ and game SFq∗+1.

So, to create an algorithm B that breaks the one semi-functional key

invariance of ΠD, we use A in the MasterLeakb game. When A makes a key

request, B forwards this to the MasterLeakb challenger as follows. B requests

semi-functional keys for the ﬁrst q∗ keys, chooses the (q∗ + 1)-th key to be the

challenge key, and requests normal keys for the remaining keys.

Notice that if the MasterLeakb challenger picked b = 0, then A plays

the SFq∗ game. Otherwise, it plays the SFq∗+1 game. This means that

AdvMasterLeakb
B,ΠD

(λ, (cid:96)MSK, (cid:96)SK) = AdvSFq∗+b
A,ΠD

(λ, (cid:96)MSK, (cid:96)SK)

for

b ∈ {0, 1}

Therefore, B breaks the one semi-functional key invariance of ΠD, which is a

contradiction.

(cid:3)

4.4 Continual Leakage for IBE and ABE

If an IBE or ABE scheme also comes equipped with an update algorithm

which takes in a secret key and outputs a new, re-randomized key from the

same distribution generated by a fresh call to KeyGen, then the above security

deﬁnitions yields resilience to continual leakage “for free”. Essentially, the

many master keys and many keys per identity that our deﬁnition allows to

leak can be interpreted as updated versions of keys. Hence, each time a key is

updated, the attacker is allowed to obtain new leakage on the new version of

the key.

89

We now formally compare our security deﬁnition to the Continual Leak-

age Model (CLM) for leakage resilience. Recent results in this model have

appeared in [28] and [39]. This model allows for leakage on the randomness

generated during the calls of diﬀerent methods, as well as leakage on the keys

of the system. It is essentially a combination of the types of leakage allowed

in the “Only Computation Leaks” model and the memory leakage model. We

will show that our deﬁnition of security implies a form of continual leakage if

the scheme in question has a speciﬁc re-randomization property (our schemes

in Sec. 5 have this property).

In the continual leakage model, there is only one master key and one

secret key per user at any moment in time. Continual leakage on many mas-

ter and secret keys is achieved with two new additional algorithms, called

UpdateMK and UpdateSK. These update master and secret keys, respectively,

and as a result a brand new leakage “session” on the updated key is allowed.

We will show that if an IBE or ABE scheme has an extra UpdateSK algorithm

and a speciﬁc re-randomization property, then our deﬁnition of security implies

security in the CLM. The UpdateMK algorithm is going to be implemented by

our KeyGen algorithm with the empty string as input in the case of IBE and

the entire attribute universe in the case of ABE. The additional algorithm for

both is:

UpdateSK(SK) → SK(cid:48) This algorithm takes in a secret key, SK, and

outputs a re-randomized key, SK(cid:48), such that |SK(cid:48)| = |SK|.

Deﬁnition 4.13. An IBE (resp. ABE) scheme Π = (Setup, KeyGen, Encrypt,

90

Decrypt, UpdateSK) is called an IBE (ABE) with re-randomization if the fol-

lowing property holds:

For all MSK, PP generated by a call to Setup, for all master keys

MSK(cid:48), MSK(cid:48)(cid:48) generated by applying the KeyGen algorithm with the empty

string (the universe set) and a previously generated master key, for all identi-

ties ID (all attribute sets S), the distribution of a secret key SK(cid:48) generated by

the UpdateSK(KeyGen(MSK(cid:48), I)) method (by the UpdateSK(KeyGen(MSK(cid:48), S))

method) is indistinguishable from the distribution of a secret key SK generated

by KeyGen(MSK(cid:48)(cid:48), I) (by KeyGen(MSK(cid:48)(cid:48), S)).

The security deﬁnition of IBE schemes in the Continual Leakage Model

is deﬁned via the following game, called ClmIbe. This is proposed (informally)

in [28]. The CLM deﬁnition for ABE schemes is similar.

The game consists of three query phases, where in the ﬁrst the attacker

can make Extract queries on identities (similar to our Reveal queries) and

leakage queries on the master key. Also, it can ask for an update on the master

key. In the second phase, the attacker has decided on the challenge identity

and can make leakage or update queries on its secret key, in addition to the

previous queries. The third phase is like Phase 2 of the MasterLeak game; no

leakage queries are allowed.

The game is parameterized by the security parameter λ and ﬁve leakage

parameters

(ρG, ρU M , ρM , ρU S, ρS). These are meant to be leakage on the generation algo-

91

rithm, on the update procedure of the master key, on the master key, on the

update procedure of a secret key, and on the secret keys, respectively. As in

the MasterLeak game, the challenger has to keep track of the total leakage on

each master key and on every secret key. Since we have only one master key

at a time, there is no need for the challenger to store master keys in T . It has

a master key leakage counter denoted LMSK. The phases of the game are:

Setup - CLM: The challenger chooses “secret randomness” r and

“public randomness” p and calls Setup(1λ; r, p) → (PP, MSK). The adversary

speciﬁes a polynomial-time computable function f of constant output size such

that (cid:107)f (r, p)(cid:107) ≤ ρG · (cid:107)r(cid:107) for all r, p. The challenger sends to the adversary the

tuple (PP, f (r, p), p). Also it sets the master leakage counter LMSK = (cid:107)f (r, p)(cid:107)

and a handle counter H = 0. It initializes R = ∅.

Phase 1 - CLM:

In this phase, the adversary can make one of the

following queries to the challenger. All of them can be interleaved in any

possible way and therefore the input of a query can depend on the outputs of

all previous queries (adaptive security).

• Keygen(ID): The challenger adds the identity ID to R, since it should

be considered “revealed” from now on and responds with the output of

a call to KeyGen(MSK, ID).

• MasterLeak(f ): In this query, f is a polynomial-time computable func-

tion of constant output size such that LMSK + (cid:107)f (MSK)(cid:107) ≤ ρM · (cid:107)MSK(cid:107).

92

The adversary requests leakage from the master key here. The chal-

lenger responds with the value f (MSK) and updates LMSK to LMSK +

(cid:107)f (MSK)(cid:107). If LMSK + (cid:107)f (MSK)(cid:107) > ρM · (cid:107)MSK(cid:107), it responds with the

dummy value ⊥.

• UpdateMK(f ): Now the attacker requests an update (and leakage)

on the master key with a polynomial-time computable function f of

constant output size.

It should be true that (cid:107)f (MSK, r, p)(cid:107) ≤ ρU M ·

((cid:107)MSK(cid:107) + (cid:107)r(cid:107)) for all MSK, r, p where r, p are the secret and pub-

lic randomness, respectively, of the KeyGen method. The challenger
chooses randomness r, p and generates a new master key, (cid:91)MSK ← KeyGen

(MSK, (cid:15); r, p).

If LMSK + (cid:107)f (MSK, r, p)(cid:107) ≤ ρM · (cid:107)MSK(cid:107), it gives to

the attacker f (MSK, r, p). Finally, it sets LMSK = (cid:107)f (MSK, r, p)(cid:107) and
MSK ← (cid:91)MSK, in that order.

Challenge Identity - CLM:

In this phase, the attacker chooses the

challenge identity ID∗ /∈ R and the challenger creates a secret key for it:

SKID∗ ← KeyGen(M K, ID∗). Also it sets a leakage counter LSK = 0.

Phase 2 - CLM:

In this phase, we allow the following queries. The

ﬁrst three are same to the respective ones of Phase 1 -CLM.

• Keygen(ID): Obviously ID (cid:54)= ID∗ is required.

• MasterLeak(f )

• UpdateMK(f )

93

• Leak(f ):

In this query, f is a polynomial-time computable function

of constant output size such that LSK + (cid:107)f (SKID∗)(cid:107) ≤ ρS · (cid:107)SKID∗(cid:107).

The adversary requests leakage from the secret key of ID∗ here. The

challenger responds with the value f (SKID∗) and updates LSK to LSK +

(cid:107)f (SKID∗)(cid:107). If LSK + (cid:107)f (SKID∗)(cid:107) > ρS · (cid:107)SKID∗(cid:107), it responds with the

dummy value ⊥.

• UpdateSK(f ): Now the attacker requests an update, and leakage, on

the secret key of ID∗ with a polynomial-time computable function f

of constant output size.

It should be true that (cid:107)f (SKID∗, r, p)(cid:107) ≤

ρU S · ((cid:107)SK(cid:107) + (cid:107)r(cid:107)) for all SK, r, p where r, p are the secret and pub-

lic randomness, respectively, of the Keygen method. The challenger
chooses randomness r, p and generates a new secret key, (cid:92)SKID∗ ← KeyGen
(MSK, ID∗; r, p). If LSK + (cid:107)f (SKID∗, r, p)(cid:107) ≤ ρS · (cid:107)SKID∗(cid:107), it gives to

the attacker f (SKID∗, r, p). Finally, it sets LSK = (cid:107)f (SKID∗, r, p)(cid:107) and
SKID∗ ← (cid:92)SKID∗, in that order.

Challenge: The adversary submits two messages M0, M1 of equal

size. The challenger ﬂips a uniform coin c R← {0, 1} and encrypts Mc under

ID∗ with a call to Encrypt(M, ID). It sends the resulting ciphertext CT∗ to

the adversary.

Phase 3 - CLM: Now only Keygen(ID) queries with ID (cid:54)= ID∗

are allowed.

94

Guess:

The adversary outputs a bit c(cid:48) ∈ {0, 1}. We say it succeeds

if c(cid:48) = c.

We say that a scheme Π = (Setup, KeyGen, Encrypt, Decrypt, UpdateSK)

is (ρG, ρU M , ρM , ρU S, ρS)-secure in the CLM if any PPT adversary has at most

a negligible advantage in winning the ClmIbe game.

We will prove the following theorem:

Theorem 4.14. If an IBE system Π = (Setup, KeyGen, Encrypt, Decrypt,

UpdateSK) with re-randomization is ((cid:96)MSK, (cid:96)SK)-master-leakage secure, then

it is also

(cid:18)

0, 0,

(cid:96)MSK
(cid:107)MSK(cid:107)

, 0,

(cid:96)SK
(cid:107)SK(cid:107)

(cid:19)

- secure

in the Continual Leakage Model above.

Proof. To prove the theorem, we assume that we have a PPT attacker A

that breaks our system in the continual leakage model with parameters

(cid:16)

0, 0,

(cid:17)

(cid:96)SK
(cid:107)SK(cid:107)

(cid:96)MSK
(cid:107)MSK(cid:107), 0,
and update algorithms. We will construct a PPT algorithm B that uses A

. Notice that this attacker gets no leakage from the generation

and breaks the ((cid:96)MSK, (cid:96)SK)-master-leakage security of our system. B will play

the role of A’s challenger in the ClmIbe game.

Essentially, the main strategy of the new algorithm is to merge phases

1, Challenge Identity, 2 of the ClmIbe game into Phase 1 of the MasterLeak

game. It will use a handle hMSK to denote the “current” master key and a

handle hID∗ to denote the current secret key of the challenge identity. Also,

95

we state here that B chooses all randomness used to be private. Initially, it

sets hMSK = 0. B works as follows:

Setup: B executes the setup phase of MasterLeak game with its chal-

lenger and sends only the public parameters to A. Since no leakage is allowed

on the generation algorithm and our system does not use public randomness,

this is exactly what A expects.

Phase 1: For every KeyGen(ID) query made by A, B makes a Cre-

ate(hMSK, ID) → h(cid:48) query ﬁrst and a Reveal(h(cid:48)) → SK(cid:48) query afterwards. It

gives to A the secret key SK(cid:48). It is obvious that this is exactly the output of

KeyGen(MSK, ID), where MSK is the current master key.

For every MasterLeak(f ) query made by A, B makes a Leak(hMSK, f )

query. Since LMSK + (cid:107)f (MSK)(cid:107) ≤ ρM · (cid:107)MSK(cid:107) =⇒ LMSK + (cid:107)f (MSK)(cid:107) ≤

(cid:96)MSK, the challenger of the MasterLeak game has to provide B with the re-

quested leakage f (MSK). Notice that the update it makes to the L of the

tuple is the same as update A’s challenger should make on LMSK - thus legit-

imate in the view of A.

For every UpdateMK(f ) query made by A, B has only to update the

master key. That is because ρU M = 0 and thus f outputs nothing. To simulate

an update, it makes a Create(hMSK, (cid:15)) → h(cid:48) query. It sets hMSK ← h(cid:48), which

changes the current master key to the new one. The method called is exactly

the same, i.e. KeyGen(MSK, (cid:15)); hence A sees no diﬀerence.

At some point, A reaches the challenge phase. After sending the chal-

96

lenge identity ID∗, B makes a Create(hMSK, ID∗) → hID∗ query. The handle

hID∗ will point to the current secret key of the challenge identity. For the ad-

ditional queries of Phase 2 - CLM, B works as follows:

For every Leak(f ) query, B makes a Leak(hID∗, f ) query. Since LSK +

(cid:107)f (SKID∗)(cid:107) ≤ ρS · (cid:107)SKID∗(cid:107) =⇒ LSK + (cid:107)f (SKID∗)(cid:107) ≤ (cid:96)SK, the challenger of

the MasterLeak game has to provide B with the requested leakage f (SKID∗).

Notice that the update it makes to the L of the tuple is the same as update

A ’s challenger should make on LSK - thus legitimate in the view of A .

For every UpdateSK(f ) query, B has only to update the secret key

of ID∗. That is because ρU S = 0 and thus f outputs nothing.

Instead of

updating, it makes a Create(hMSK, ID∗) → h(cid:48) query.

It sets hID∗ ← h(cid:48),

which changes the current secret key to the new one. However, now the method

called is not what A expected. It expected the UpdateSK method, but B

implicitly called the KeyGen method. Since the output distributions of the two

methods are indistinguishable by the property of re-randomization, A cannot

have a non-negligible change in its advantage. Thus, the advantage of B will

still be non-negligible.

Challenge:

Here, B simply forwards to its challenger the two mes-

sages and the challenge identity provided by A . According to the MasterLeak

game, the challenger encrypt the message under the challenge identity and re-

turns the ciphertext to B . It responds to A with this ciphertext. It is obvious

that this is a correct simulation for A .

97

Phase 2:

In this phase A can make only KeyGen queries for ID (cid:54)=

ID∗. For each such query, B makes a Create(hMSK, I) → h(cid:48) query ﬁrst and

a Reveal(h(cid:48)) → SK(cid:48) query afterwards. It gives to A the secret key SK(cid:48). It is

obvious that this is exactly the output of KeyGen (MSK, I), where MSK is the

current master key.

Guess: B outputs A ’s guess bit.

The advantage of B in the MasterLeak game is exactly the same as

the advantage of A in ClmIbe. Thus, it breaks the ((cid:96)MSK, (cid:96)SK)-master-leakage

security.

(cid:3)

4.4.1 Leakage from Updates

We note here that using the same “guess and check” method of [28], we

can tolerate a small amount leakage on the generation and update procedures

in the Continual Leakage Model. More speciﬁcally, we can tolerate leakage

which is logarithmic in the security parameter λ by guessing a value for the

leakage and observing whether the attacker’s advantage noticeably decreases.

If not, we can use this value for the leakage during the key generation or

update in question, and continue the simulation. By limiting the leakage size

to logarithmic, we can eﬃciently check all possible leakage values and hence

we will be able to ﬁnd one that works in polynomial time. The details of this

argument are given in [28].

98

CHAPTER 5

Part I: Leakage-Resilient IBE and CP-ABE
Systems

Our IBE and ABE schemes [71] are suitable transformations of the Lewko-

Waters HIBE constructions [72], designed to sustain master and secret key

leakage from an arbitrary number of keys. To hide nominal semi-functionality

in the attacker’s view, we add vectors of dimension n to the front of the

ciphertexts and secret keys of the LW system. Notice in the construction

below that the last two elements of our secret keys and ciphertexts are very

similar to the elements in the LW system. Nominal semi-functionality now

corresponds to the vector of exponents of the semi-functional components of

the key being orthogonal to the vector of exponents of the semi-functional

components of the ciphertext. We can use the algebraic lemma of [28] to

assert that this orthogonality is hidden from attackers with suitably bounded

leakage. We note here that according to the lemma and our security game, the

leakage is not applied to both vectors at once, since then the dot product would

99

be trivial to leak. Finally, to allow leakage on the master key, we designed the

master key to be similar in form to regular secret keys.

Like the original LW scheme, our systems use a bilinear group whose

order is the product of three distinct primes. The role of the ﬁrst prime or-

der subgroup is to “carry” the necessary information of the plaintext message

and the secret information of each user or the master authority. The second

subgroup is used only in the proof to provide semi-functionality. The third

subgroup is used to additionally randomize secret keys. Each of these compo-

nents is orthogonal to the other two under the pairing operation.

5.1 Leakage-Resilient IBE

Our IBE system from [71] is the ﬁrst IBE scheme resistant to continual

leakage attacks on both the users’ secret keys and master secret key. It serves

as a stepping stone towards the more complicated CP-ABE construction of Sec.

5.2. It can also be extended to a continual-leakage-resilient HIBE construction

using the same techniques.

5.1.1 Construction

Our dual system IBE scheme consists of the following algorithms:

Setup(1λ) The setup algorithm generates a bilinear group G of com-

posite order N = p1p2p3, where p1, p2, p3 are three diﬀerent λ1,λ2,λ3-bit prime

100

numbers respectively1. Therefore, for every i ∈ {1, 2, 3} we have that 2λi−1 ≤

pi < 2λi. The subgroup of order pi in G is denoted by Gi. We assume that the

identities of users in our system are elements of ZN .

We let n be a positive integer greater than or equal to 2. The value of

n can be varied - higher values of n will lead to a better fraction of leakage

being tolerated (see Sec. 5.3), while lower values of n will yield a system with

fewer group elements in the keys and ciphertexts.

The algorithm picks 3 random generators (g1, u1, h1) ∈ G1 × G1 × G1

and one generator g3 ∈ G3.

It also picks n + 1 random exponents (α, x1,

x2, . . ., xn) R← Zn+1

N . It picks (r, y1, y2, . . ., yn) R← Zn+1

(cid:126)ρ = (ρ1, . . . , ρn+2) R← Zn+2

N , and a random element ρn+3

following public parameters and master key:

N , a random vector
R← ZN . It outputs the

PP = (N, g1, g3, u1, h1, e(g1, g1)α, gx1

1 , gx2

1 , . . . , gxn
1 )

MSK =

(cid:16) (cid:126)K ∗, K ∗(cid:17)

=

(cid:32)(cid:32)

gy1
1 , . . . , gyn

1 , gα

1 h−r
1

n
(cid:89)

i=1

g−xiyi
1

, gr
1

(cid:33)

(cid:33)

∗ g(cid:126)ρ

3, ur

1gρn+3

3

KeyGen(MSK, PP, X) We ﬁrst consider when X = (cid:15), the empty string.

Then this algorithm re-randomizes the master key by picking another (r(cid:48), y(cid:48)
1,

y(cid:48)
2, . . ., y(cid:48)

n) R← Zn+1

random element ρ(cid:48)

N , a random vector (cid:126)ρ(cid:48) = (cid:0)ρ(cid:48)
(cid:16) (cid:126)K ∗, K ∗(cid:17)

R← ZN . If MSK =

n+3

1, . . . , ρ(cid:48)

n+2

(cid:1) R← Zn+2

N , and a

, it outputs the new (same-

1The three λ’s depend on the security parameter and are chosen appropriately to get a

better leakage fraction (see Sec. 5.3.

101

sized) master key:

MSK(cid:48) =

(cid:16) (cid:126)K (cid:48), K (cid:48)(cid:17)

=

(cid:32)

K ∗ ∗

(cid:32)

gy(cid:48)
1 , . . . , gy(cid:48)

1 , h−r(cid:48)

1

n

1

n
(cid:89)

i=1

(cid:33)

, gr(cid:48)
1

∗ g

ρ(cid:48)
(cid:126)ρ(cid:48)
3 , K ∗ur(cid:48)
n+3
1 g
3

(cid:33)

g−xiy(cid:48)

i

1

If X = ID ∈ ZN , an identity, the algorithm picks n + 1 random

exponents (r(cid:48), z1, z2, . . . , zn) R← Zn+1

N . Also it picks (cid:126)ρ(cid:48) R← Zn+2

N

and outputs

the secret key:

SK = (cid:126)K1 = (cid:126)K ∗ ∗

(cid:32)

1 , gz2
gz1

1 , . . . , gzn

1 , (K ∗)−I(uID

1 h1)−r(cid:48)

g−xizi
1

, gr(cid:48)
1

(cid:33)

∗ g

(cid:126)ρ(cid:48)
3

n
(cid:89)

i=1

The terms g−xiy(cid:48)

i

1

and g−xizi
1

above are calculated by using the gxi terms

of PP.

It is very important to notice that with knowledge of α alone, one can

create properly distributed secret keys, because the random terms r, y1, . . ., yn,
ρn+3, (cid:126)ρ of the master key are all masked by the random terms r(cid:48), z1, . . . , zn, (cid:126)ρ(cid:48)

generated by the algorithm. However, instead of storing α, the master author-

ity now stores n + 3 elements of G.

Encrypt(M, ID) The encryption algorithm picks s R← ZN and outputs

the ciphertext:

CT =

(cid:16)

C0, (cid:126)C1

(cid:17)

=

= (cid:0)M · (e(g1, g1)α)s, (cid:0)(gx1

1 )s, . . . , (gxn

1 )s, gs

1, (uID

1 h1)s(cid:1)(cid:1) ∈ GT × Gn+2

Decrypt(CT, SK) To calculate the blinding factor e(g1, g1)αs, one com-

102

putes en+2( (cid:126)K1, (cid:126)C1). If the encryption and decryption are correct, we get:

en+2( (cid:126)K1, (cid:126)C1) = e(g1, g1)αse(g1, uID

1 h1)rse(g1, uID

1 h1)r(cid:48)s

· e(h1, g1)−rse(uID

1 , g1)−rse(uID

1 h1, g1)−r(cid:48)s

n
(cid:89)

i=1
n
(cid:89)

·

·

e(g1, g1)−xiyis

n
(cid:89)

e(g1, g1)−xizis

e(g1, g1)xiyis

i=1
n
(cid:89)

e(g1, g1)xizis

i=1
= e(g1, g1)αs

i=1

(Note that the G3 parts of the key do not contribute anything because they

are orthogonal to the ciphertext under e.)

Hence, the message is computed as:

M =

C0
en+2( (cid:126)K1, (cid:126)C1)

5.1.2 Semi-Functionality

All the ciphertexts, master keys, and secret keys generated by the above

algorithms are normal, where by normal we mean that they have no G2 parts.

On the other hand, a semi-functional key or ciphertext has G2 parts. We let

g2 denote a generator of G2. The remaining algorithms of our dual system

IBE are the following:

KeyGenSf(MSK, X) → (cid:101)K This algorithm calls ﬁrst the normal key
generation algorithm Keygen(MSK, X) to get a normal key MSK = ( (cid:126)K ∗,

K ∗) or SK = (cid:126)K1, depending on X.

103

In the former case, it picks (cid:126)θ R← Zn+2

N

and θ R← ZN and outputs

(cid:93)MSK =

(cid:16) (cid:126)K ∗ ∗ g(cid:126)θ

2, K ∗gθ
2

(cid:17)

In the latter case, it picks (cid:126)γ R← Zn+2

N

and outputs

(cid:102)SK = (cid:126)K1 ∗ g(cid:126)γ

2

EncryptSf(M, ID) → (cid:102)CT This algorithm calls ﬁrst the normal encryp-
tion algorithm Encrypt(M , ID) to get the ciphertext CT = (C0, (cid:126)C1). Then it
picks (cid:126)δ R← Zn+2

and outputs

N

(cid:102)CT =

(cid:16)

C0, (cid:126)C1 ∗ g(cid:126)δ

2

(cid:17)

.

Notice that the above algorithms need a generator g2 of the subgroup
, (cid:126)γ, (cid:126)δ the semi-functional parameters of

G2. We call the three terms

(cid:16)(cid:126)θ, θ

(cid:17)

the master key, secret key, and ciphertext, respectively. Notice that a se-

cret key that has been constructed using a semi-functional master key is

considered semi-functional ; not normal. For example, if someone uses the
(cid:16)(cid:126)θ, θ
master key (cid:93)MSK, with parameters

, to construct a secret key for iden-

(cid:17)

tity ID with KeyGen, then this will be semi-functional with parameters (cid:126)γ =

(cid:126)θ + (0, . . . , 0, −IDθ, 0). Normal secret keys do not have a G2 part.

The semi-functional keys are partitioned in nominal semi - functional

keys and in truly semi - functional keys, with respect to a speciﬁc semi -

functional ciphertext. In short, a nominal secret key can correctly decrypt the

104

ciphertext (by using Decrypt), while a nominal master key can generate a semi-

functional secret key that correctly decrypts the ciphertext. A semi-functional

secret key of identity IDk with parameters (cid:126)γ is nominal with respect to a
ciphertext for identity IDc with parameters (cid:126)δ if and only if

(cid:126)γ · (cid:126)δ = 0 mod p2 and IDk = IDc

It is easy to see that only then the decryption is correct, because we get

an extra term e(g2, g2)(cid:126)γ·(cid:126)δ by the pairing. A semi-functional master key with
parameters (cid:126)θ, θ is nominal with respect to a ciphertext for identity ID with

parameters (cid:126)δ if and only if

(cid:16)(cid:126)θ + (0, . . . , 0, −IDθ, 0)

(cid:17)

(cid:126)δ ·

= 0 mod p2.

5.1.3 Continual Leakage

For completeness, we give here the update algorithm for the secret keys.

It is clear that it satisﬁes the re-randomization property.

UpdateSK(SK) → SK(cid:48) The update algorithm picks n + 1 random ex-
N . For SK = (cid:126)K1, it outputs

ponents (r(cid:48), z1, z2, . . . , zn) R← Zn+1

and (cid:126)ρ(cid:48) R← Zn+2

N

the new secret key:

SK(cid:48) = (cid:126)K (cid:48)

1 = (cid:126)K1 ∗

(cid:32)

1 , gz2
gz1

1 , . . . , gzn

1 , (uID

1 h1)−r(cid:48)

g−xizi
1

, gr(cid:48)
1

(cid:33)

∗ g

(cid:126)ρ(cid:48)
3 .

n
(cid:89)

i=1

5.1.4 Security

We prove the following theorem:

105

Theorem 5.1. Under the assumptions Comp1, Comp2, Comp3 and for ((cid:96)MSK

= (n − 1 − 2c) log(p2), (cid:96)SK = (n − 1 − 2c) log(p2)), where c > 0 is a ﬁxed

positive constant, our dual system IBE scheme is ((cid:96)MSK, (cid:96)SK)-master-leakage

secure.

In order to prove that our system is ((cid:96)MSK, (cid:96)SK)-master-leakage secure,

we have to prove that it has semi-functional ciphertext invariance, one semi-

functional key invariance, and semi-functional security. Then according to

Theorems 4.11 and 4.12, it is ((cid:96)MSK, (cid:96)SK)-master-leakage secure. We will base

each of properties on one of our three complexity assumptions of subsection

3.2.2.

Our values of (cid:96)MSK and (cid:96)SK are based on the following lemma, and will

only become relevant in our proof of one semi-functional key invariance.

Semi-functional Ciphertext Invariance

Theorem 5.2. If the assumption Comp1 holds, our system has ((cid:96)MSK, (cid:96)SK)-

semi-functional ciphertext invariance.

Proof. We will build a PPT simulator B that breaks the assumption Comp1

with the help of a PPT attacker A that breaks the semi-functional ciphertext

invariance of our system.

The simulator B initially receives input from the assumption’s chal-

lenger, i.e. D1 = (N , G, GT , e, g1, g3) and a challenge term T , which is equal

either to gz

1 or gz
with A in the following way:

1gν

2 . Then it plays the MasterLeak or the MasterLeakC game

106

Setup phase: B picks (α, x1, x2, . . . , xn, a, b) R← Zn+3

N . It computes

u1 = ga

1, h1 = gb

1, e(g1, g1)α, gx1

1 , gx2

1 , . . ., and gxn

1 . It gives the public parame-

ters

PP = (N, g1, g3, u1, h1, e(g1, g1)α, gx1

1 , gx2

1 , . . . , gxn
1 )

to A where N, g1 and g3 are given by the challenger.

B also picks (r, y1, y2, . . . , yn) R← Zn+1

ρn+2) R← Zn+2

N , and a random element ρn+3

N , a random vector (cid:126)ρ = (ρ1, . . .,
R← ZN . It stores in tuple 0 the

normal master key:
(cid:16) (cid:126)K ∗, K ∗(cid:17)

MSK =

=

(cid:32)(cid:32)

gy1
1 , . . . , gyn

1 , gα

1 h−r
1

(cid:33)

g−xiyi
1

, gr
1

n
(cid:89)

i=1

∗ g(cid:126)ρ

3, ur

1gρn+3

3

(cid:33)

.

Phase 1: The simulator B can answer all of A’s queries, since it

knows the master key of tuple 0. It works according to the deﬁnition of the

game, by making the appropriate calls.

Challenge Phase: The adversary A gives B two messages M0 and

M1 and the challenge identity ID∗. The simulator B chooses c R← {0, 1} and

outputs the ciphertext:

CT =

(cid:16)

C0, (cid:126)C1

(cid:17)

= (cid:0)Mc · e (T, gα

1 ) , (cid:0)T x1, T x2, . . . , T xn, T, T aID∗+b(cid:1)(cid:1) ,

where T is the challenge term from the assumption.

Phase 2: B works in the same way as Phase 1.

2 , then the ciphertext is semi-functional, since

1 ) = M · e(g1, g1)αz

1gν

2 , gα
1 h1)zgν(aID∗+b)

2

If T = gz

1gν
C0 = Mc · e (gz
T aI ∗+b = (uI ∗
T = gz
1gν
2
T xi = (gxi

1 )zgνxi

2

for i ∈ {1, 2, . . . , n}

107

This implicitly sets s = z and (cid:126)δ = (νx1, νx2, . . . , νxn, ν, ν(aID∗ + b)). Ob-
viously, s is properly distributed since z R← ZN according to the assumption.
The vector (cid:126)δ is properly distributed in the attacker’s view because the mul-

tiplying factors (aI ∗ + b), x1, x2, . . . , xn are only seen modulo p1 in the public

parameters and not modulo p2. Thus, in A’s view, they are random mod-

ulo p2 by the Chinese Remainder Theorem. This means that B has properly

simulated the MasterLeakC game.

If T = gz

1, it is easy to see that the ciphertext is normal since it has no

G2 part, and B has properly simulated the MasterLeak game.

Hence, if A has a non-negligible diﬀerence in the advantages of these

two games, B can use it and break the assumption Comp1 with non-negligible

advantage.

(cid:3)

One Semi-functional Key Invariance

Theorem 5.3. If the assumption Comp2 holds, our system has ((cid:96)MSK, (cid:96)SK)-one

semi - functional key invariance.

Proof.

In order to prove this theorem we need the following two lemmas:

Lemma 5.4. If the assumption Comp2 holds, then for any PPT adversary A,

A’s advantage in the MasterLeakb game, where b = 0 or b = 1, changes only

by a negligible amount if we restrict it to making queries only on the challenge

identity and on identities that are not equal to the challenge identity modulo

p2 .

108

Proof. If there exists an adversary whose advantage changes by a non-negligible

amount under this restriction, we can ﬁnd a non-trivial factor of N with non-

negligible probability. This non-trivial factor can then be used to break the

assumption Comp2 (same proof as [72]).

The simulator plays the MasterLeakb game, where b = 0 or b = 1, using

the terms from the assumption Comp2 to create the semi-functional keys and

ciphertext. It works in a way similar to the simulator in the reduction shown

after the proof of the following lemma.

(cid:3)

Lemma 5.5. We suppose that the leakage is at most ((cid:96)MSK = (n − 1 −

2c) log(p2), (cid:96)SK = (n − 1 − 2c) log(p2)), where c > 0 is any ﬁxed positive con-

stant. Then, for any PPT adversary A, A’s advantage in the MasterLeak1

game changes only by a negligible amount when the truly semi-functional chal-

lenge key is replaced by a nominal semi-functional challenge key whenever A

declares the challenge key to be either a master key or a key for the same

identity as the challenge ciphertext.

Proof. We suppose there exists a PPT algorithm A whose advantage changes

by a non-negligible amount (cid:15) when the MasterLeak1 game changes as described

above. Using A, we will create a PPT algorithm B which will distinguish

between the distributions ((cid:126)δ, f ((cid:126)τ )) and ((cid:126)δ, f ((cid:126)τ (cid:48))) from Corollary B.1.1 with

non-negligible advantage (where m = n + 1 and p = p2). This will yield a

contradiction, since these distributions have a negligible statistical distance.

109

B simulates the game MasterLeak1 with A as follows.

It starts by

running the Setup algorithm for itself, and giving A the public parameters.

Since B knows the original master key and generators of all the subgroups, it

can make normal as well as semi-functional keys. Hence, it can respond to A’s

non-challenge Phase 1 queries by simply creating the queried keys.

With non-negligible probability, A must chose a challenge key in Phase

1 which is either a master key or matches the identity of the challenge cipher-

text.

(If it only did this with negligible probability, then the diﬀerence in

advantages whenever it declared the challenge key to be either a master key

or a key for the same identity as the challenge ciphertext would be negligible.)

B will not create this challenge key, but instead will encode the leakage

A asks for on this key in Phase 1 as a single polynomial time computable

function f with domain Zn+1

p2

and with an image of size 2(cid:96)SK. It can do this by

ﬁxing the values of all other keys and ﬁxing all other variables involved in the

challenge key (more details on this below). B then receives a sample ((cid:126)δ, f ((cid:126)Γ)),

where (cid:126)Γ is either distributed as (cid:126)τ or as (cid:126)τ (cid:48), in the notation of the corollary.

B will use f ((cid:126)Γ) to answer all of A’s leakage queries on the challenge key by

implicitly deﬁning the challenge key as follows.

If the challenge key is not a master key, B chooses two more random

values r1, r2 ∈ Zp2. If the challenge key is a master key, it chooses r1, r2, θ ∈
Zp2. We let g2 denote a generator of G2. B implicitly sets the G2 components
of the key to be g(cid:126)Γ(cid:48)

2 , where (cid:126)Γ(cid:48) is deﬁned to be

+ (0, . . . , 0, r1, r2) in

(cid:17)
(cid:16)(cid:126)Γ, 0

the case of a key which is not a master key, and is deﬁned to be

(cid:17)
(cid:16)(cid:126)Γ, 0, 0

+

110

(0, . . . , 0, r1, r2, 0) + (0, . . . , 0, θ) in the case of a master key. (Recall that (cid:126)Γ

is of length n + 1.) B deﬁnes the non-G2 components of the key to ﬁt their

appropriate distribution.

At some point, A declares the identity for the challenge ciphertext. If

the challenge key was not a master key and the challenge ciphertext identity

does not match the challenge key’s identity, then B aborts the simulation

and guesses whether (cid:126)Γ is orthogonal to (cid:126)δ randomly. However, the simulation

continues with non-negligible probability.

B chooses a random element t2 ∈ Zp2 subject to one of two constraints:

if the challenge key is a master key, it chooses t2 so that δn+1(r1 −IDθ)+t2r2 ≡

0 mod p2, where ID is the challenge ciphertext identity. If the challenge key

is for the identity ID, it chooses t2 so that δn+1r1 + t2r2 ≡ 0 mod p2.

It

then constructs the challenge ciphertext, using

+ (0, . . . , 0, 0, t2) as the
challenge vector (recall that (cid:126)δ is of length n + 1). Now, if (cid:126)Γ is orthogonal to

(cid:17)
(cid:16)(cid:126)δ, 0

(cid:126)δ, then the challenge key is nominally semi-functional (and well-distributed

as such).

If (cid:126)Γ is not orthogonal to (cid:126)δ, then the challenge key is truly semi-

functional (and also well-distributed).

It is clear that B can easily handle Phase 2 queries, since the chal-

lenge key cannot be queried on here when it is a master key or has the same

identity as the challenge ciphertext. Hence, B can use the output of A to

gain a non-negligible advantage in distinguishing the distributions ((cid:126)δ, f ((cid:126)τ ))

and ((cid:126)δ, f ((cid:126)τ (cid:48))). This violates Corollary B.1.1, since these distributions have a

negligible statistical distance for f with this output size.

(cid:3)

111

To prove Theorem 5.3, we will build a PPT simulator B that breaks the

assumption Comp2 with the help of a PPT attacker A that breaks one semi-

functional key invariance of our system. B will simulate the game MasterLeakb.

Initially the simulator B receives input from the assumption’s challenger, i.e.

D2 = (N, G, GT , e, g1, g3, gz

1gν

2 , gµ

2 gρ

3) and a challenge term T , which is equal

either to gw

1 gσ

3 or gw

1 gκ

2 gσ

3 . Algorithm B works as follows:

Setup phase: B picks (α, x1, x2, . . . , xn, a, b) R← Zn+3

N . It computes

u1 = ga

1, h1 = gb

1, e(g1, g1)α, gx1

1 , gx2

1 , . . ., and gxn

1 . It gives the public parame-

ters

PP = (N, g1, g3, u1, h1, e(g1, g1)α, gx1

1 , gx2

1 , . . . , gxn
1 )

to A where N, g1 and g3 are given by the challenger. No keys are stored in

tuple 0.

Phase 1: We recall that in game MasterLeakb, the challenger has to

store in each tuple both a normal and a semi-functional version of each key.

However, since for the challenge key our goal is to allow leakage on an unknown

version depending on the challenge, we postpone the creation of all keys until

the point where the attacker A decides that they should be normal, semi-

functional, or challenge. Therefore, each Create query returns a handle and

stores an unlocked tuple, but with the two key ﬁelds empty. Since the attacker

only gets the handle from each such query, it cannot tell the diﬀerence.

Also, our simulator will not store both versions of each key in the tuple,

in contrast to the game rules. It will store only the version that the attacker

112

chose to get leakage from (or reveal). But then one could ask how the simulator

is going to handle the Create(h, X) queries, when the h refers to a tuple with

a semi-functional master key. The answer is that for our system, knowledge of

α alone allows the creation of any type of key. Since the simulator knows α, it

always bypasses the normal Keygen algorithm and creates totally legitimate

keys.

Thus, in this phase, as well as in Phase 2, the simulator B has to

successfully store the appropriate key on six diﬀerent types of ﬁrst leakage or

reveal queries:

• A requested a normal master key: In this case B creates a normal mas-

ter key by picking (r, y1, y2, . . . , yn) R← Zn+1

(ρ1, . . . , ρn+2) R← Zn+2

N , and a random element ρn+3

N , a random vector (cid:126)ρ =
R← ZN .

It stores

the following key in the tuple along with lock-value V = 0:

MSK =

(cid:16) (cid:126)K ∗, K ∗(cid:17)

=

(cid:32)(cid:32)

gy1
1 , . . . , gyn

1 , gα

1 h−r
1

(cid:33)

g−xiyi
1

, gr
1

n
(cid:89)

i=1

(cid:33)

∗ g(cid:126)ρ

3, ur

1gρn+3

3

Obviously, this is properly distributed, since it the same method used in

the Setup algorithm and this is also the same distribution that occurs

when a normal master key is created by a call to the KeyGen algorithm

with the empty string and a previously created master key as input.

• A requested a semi-functional master key: As in the previous case, B

chooses (r, y1, y2, . . ., yn) R← Zn+1
R← ZN . Also it picks (cid:126)θ(cid:48) R← Zn

N , (cid:126)ρ = (ρ1, . . ., ρn+2) R← Zn+2

N , and
N and θ(cid:48) R← ZN and generates the

ρn+3

113

following key:

(cid:16) (cid:126)K ∗, K ∗(cid:17)

(cid:93)MSK =
(cid:32)(cid:32)

=

1 , . . . , gyn
gy1

1 , gα

1 h−r
1

(cid:33)

g−xiyi
1

, gr
1

n
(cid:89)

i=1

∗ (gµ

2 gρ

3)(cid:126)θ(cid:48) ∗ g(cid:126)ρ

3, ur

1(gµ

2 gρ

3)θ(cid:48)gρn+3

3

(cid:33)

where gµ

2 gρ

3 is given by the assumption’s challenger.

It is easy to see

that the G1, G3 parts are properly distributed. For the G2 part, the
semi-functional parameters are (cid:126)θ = µ(cid:126)θ(cid:48) and θ = µθ(cid:48). Thus, this part is

properly distributed as well.

• A requested a normal secret key: In this case, B picks (r(cid:48), z1, z2, . . .,

zn) R← Zn+1

N , and a random vector (cid:126)ρ(cid:48) R← Zn+2

N . It creates the following

key:

(cid:32)

SK = (cid:126)K1 =

1 , gz2
gz1

1 , . . . , gzn

1 , gα

1 (uID

1 h1)−r(cid:48)

g−xizi
1

, gr(cid:48)
1

(cid:33)

(cid:126)ρ(cid:48)
∗ g
3

n
(cid:89)

i=1

• A requested a semi-functional secret key: Now B picks (r(cid:48), z1, z2, . . .,
N , and a random vector (cid:126)γ(cid:48) R←

N , a random vector (cid:126)ρ(cid:48) R← Zn+2

zn) R← Zn+1

Zn+2

N . It generates the following key:

(cid:32)

(cid:102)SK = (cid:126)K1 =

gz1
1 , . . . , gzn

1 , gα

1 (uID

1 h1)−r(cid:48)

(cid:33)

g−xizi
1

, gr(cid:48)
1

n
(cid:89)

i=1

∗ (gµ

2 gρ

3) (cid:126)γ(cid:48) ∗ g

(cid:126)ρ(cid:48)
3

As before, it is easy to see that the G1, G3 parts are properly distributed
and, for the G2 part, the semi-functional parameters are (cid:126)γ = µ(cid:126)γ(cid:48). Thus,

this part is properly distributed as well.

• A requested to be challenged on a master key: Remember that now B

is supposed to ﬂip a coin and store either a normal or a semi-functional

114

master key. Instead of doing this, it will use the assumption’s challenge

term T to generate the master key. To do so, it picks (y(cid:48)

1, y(cid:48)

2, . . . , y(cid:48)

n) R←

N , (cid:126)ρ = (ρ1, . . . , ρn+2) R← Zn+2
Zn

N , and ρn+3

R← ZN and generates:

MSK =

(cid:16) (cid:126)K ∗, K ∗(cid:17)

=

(cid:32)(cid:32)

T y(cid:48)

1, . . . , T y(cid:48)

n, gα

1 T −b

(cid:33)

T −xiy(cid:48)

i, T

n
(cid:89)

i=1

(cid:33)

∗ g(cid:126)ρ

3, T agρn+3

3

As before, it is easy to see that the G3 part is properly distributed. We

will now argue that the G1 and G2 parts are also well-distributed.

If T = gw

1 gκ

2 gσ

3 , then for the G1 part, this sets (remember that u = ga

1

and h = gb

1):

r = w and yi = sy(cid:48)

i ∀i ∈ [1, n].

Thus, all parameters are properly distributed. For the G2 part, the

semi-functional parameters are:

(cid:16)

(cid:126)θ = κ

1, . . . , y(cid:48)
y(cid:48)

n, −b −

(cid:88)

(cid:17)

xiy(cid:48)

i, 1

and θ = κa

. Since all terms y(cid:48)

1, . . . , y(cid:48)

n, a, b are only seen modulo p1 in the public

parameters, they appear random modulo p2 here. Therefore, in this case,

B has formed a properly distributed semi-functional master key.

It is easy to see that if T = gw

1 gσ

3 , the G2 part above is omitted and B

has formed a properly distributed normal master key.

• A requested to be challenged on a secret key: Now B picks (z(cid:48)

1, z(cid:48)

2, . . .,

n) R← Zn
z(cid:48)

N , and a random vector (cid:126)ρ(cid:48) R← Zn+2

N . It stores the following key:

(cid:32)

SK = (cid:126)K1 =

T z(cid:48)

1, T z(cid:48)

2, . . . , T z(cid:48)

n, gα

1 T −(aID+b)

T −xiz(cid:48)

i, T

(cid:33)

∗ g

(cid:126)ρ(cid:48)
3 ,

n
(cid:89)

i=1

115

where ID is the identity of this key given by the adversary A.

If T = gw

1 gκ

2 gσ

3 , then this key is semi-functional with

r(cid:48) = w and zi = sz(cid:48)

i ∀i ∈ [1, n]

(cid:16)

(cid:126)γ = κ

1, . . . , z(cid:48)
z(cid:48)

n, −(aI + b) −

(cid:88)

(cid:17)

xiz(cid:48)

i, 1

For the same reasons as before, all vectors seem random in A’s view2.

That concludes Phase 1. We mention here that B works the same way

in Phase 2.

Challenge Phase:

In this phase, B has to create a semi-functional

ciphertext with EncryptSf. It gets two messages M0 and M1 and the challenge

identity ID∗ from A and chooses c R← {0, 1}. Then it generates the following

ciphertext:

(cid:103)CT =

(cid:16)

(cid:17)

=

C0, (cid:126)C1
= (cid:0)Mc · e ((gz

1gν

2 ), gα

1 ) , (cid:0)(gz

1gν

2 )x1, . . . , (gz

1gν

2 )xn, (gz

1gν

2 ), (gz

1gν

2 )aID∗+b(cid:1)(cid:1)

where gz

1gν

2 is given by the assumption’s challenger.

It is easy to see that the ciphertext’s parameters are

s = z

and (cid:126)δ = ν (x1, . . . , xn, 1, aID∗ + b) .

2We recall that the last two cases exclude each other. We cannot have both a master
key and a secret key picked by A as the challenge key. Thus, for example the term κ is only
seen once modulo p2.

116

Although, the s is obviously properly distributed, the semi-functional

parameters δ are not (if the challenge key is capable of decrypting the cipher-

text). We can argue that the terms x1, . . . , xn seem random modulo p2 to the

adversary (and ν) as before, but we can not do the same for aID∗ + b. This

happens, because it might be the case that a, b have been seen modulo p2 (if

the challenge key is the master key) or aID∗ + b is seen (if the identity of the

challenge key ID is equal to ID∗ modulo p2 or the identity of the challenge

key is the challenge identity). However, lemmas 5.4 and 5.5 assert that the

change in any adversary’s advantage is negligible.

Lemma 5.4 states that if the simulator B aborts and guesses a random

value for the assumption in case it detects that ID = ID∗ mod p2 and ID (cid:54)=

ID∗ (it can do that with N ), the loss in advantage is only a negligible amount.

Otherwise, the ciphertext is well-distributed when ID (cid:54)= ID∗, because the

aID + b in the secret key is uncorrelated to the aID∗ + b of the ciphertext.

On the other hand, notice that if A picks a master key as the chal-

lenge key, this will be nominally semi-functional with respect to the challenge

ciphertext (i.e. the following holds modp2):

(cid:16)(cid:126)θ + (0, . . . , 0, −ID∗θ, 0)

(cid:17)

(cid:126)δ ·

= ν (x1, . . . , xn, 1, aID∗ + b) · κ

(cid:16)

1, . . . , y(cid:48)
y(cid:48)

n, −aID∗ − b −

(cid:88)

(cid:17)

xiy(cid:48)

i, 1

= 0

The same happens when the challenge key is a secret key for identity

117

ID∗:

(cid:126)δ · (cid:126)γ = ν (x1, . . . , xn, 1, aID∗ + b) · κ

(cid:16)

1, . . . , z(cid:48)
z(cid:48)

n, −(aID∗ + b) −

(cid:88)

= 0 mod p2

(cid:17)

xiz(cid:48)

i, 1

Therefore, since (cid:126)δ modulo p2 has all terms random but one, it is dis-

tributed the same modulo p2 as if it were chosen uniformly at random from

the orthogonal complement of the key’s semi-functional parameters modulo

p2. Remember that the above is true, only if T = gw

1 gκ

2 gσ

3 and B simulates

the MasterLeak1 game. Then, according to Lemma 5.5, no PPT adversary

can distinguish this from a truly random vector. Thus, the ciphertext seems

properly distributed to the attacker.

In summary, if T = gw

1 gσ

3 , algorithm B simulates a game in which A’s

game, and if T = gw

advantage is only negligibly diﬀerent from its advantage in the MasterLeak0
3 , B simulates a game in which A’s advantage is only
negligibly diﬀerent from its advantage in the MasterLeak1 game. Hence, B

1 gκ

2 gσ

can use the output of A to break the assumption Comp2 with non-negligible

advantage.

(cid:3)

Semi-functional Security

Theorem 5.6. If the assumption Comp3 holds, our system has ((cid:96)MSK, (cid:96)SK)-

semi-functional security.

Proof. We will build a PPT simulator B that breaks the assumption Comp3

with the help of a PPT attacker A that breaks the semi-functional security of

our system.

118

The input from the assumption’s challenger to B is D3 = (N , G, GT ,

e, g1, g2, g3, gα

1 gν

2 , gz

1gµ

2 ) and a challenge term T which is either e(g1, g1)αz or

a random term of GT . Algorithm B works as follows:

Setup phase: B picks (x1, x2, . . . , xn, a, b) R← Zn+2
N .

It computes

u1 = ga

1, h1 = gb

as e(gα

1 gν

2 , g1).

1 , gx2

1, and gx1
1 , . . ., gxn
(Notice that now α is unknown to B.)

1 . The term e(g1, g1)α is computed

It gives the public

parameters PP = (N , g1, g3, u1, h1, e(g1, g1)α, gx1

1 , gx2

1 , . . ., gxn

1 ) to A.

Phase 1: Although our simulator does not know α, it can still create

properly distributed semi-functional keys, which are the only ones needed for

this game. Now it bypasses the KeyGenSf algorithm using the challenge term

1 gν
gα
2 .

For Create queries on a master key (as well as the key of tuple 0),

the simulator picks (r, y1, y2, . . . , yn, ρn+3, θ(cid:48)) R← Zn+3
(cid:126)ρ, (cid:126)θ(cid:48) R← Zn

N and constructs:

N

and two random vectors

M K =

(cid:16) (cid:126)K ∗, K ∗

u

(cid:17)

=

(cid:32)(cid:32)

gy1
1 , . . . , gyn

1 , (gα

1 gν

2 )h−r
1

(cid:33)

g−xiyi
1

, gr
1

n
(cid:89)

i=1

(cid:33)

∗ g (cid:126)θ(cid:48)

2 ∗ g(cid:126)ρ

3, ur

1gθ(cid:48)

2 gρ

3

Remember that gα

1 gν

2 is given by the assumption’s challenger. The above is a

properly distributed semi-functional master key, with semi-functional param-

eters (cid:126)θ = (0, . . . , 0, ν, 0) + (cid:126)θ(cid:48) and θ = θ(cid:48).

For all secret keys requested by the adversary on identity ID, the

simulator creates and stores the following semi-functional keys:

(cid:32)

SK = (cid:126)K1 =

gz1
1 , . . . , gzn

1 , (gα

1 gν

2 )(uID

1 h1)−r(cid:48)

(cid:33)

g−zixi
1

, gr(cid:48)
1

n
(cid:89)

i=1

119

∗ g

(cid:126)γ(cid:48)
2 ∗ g

(cid:126)ρ(cid:48)
3 ,

where the vectors (cid:126)ρ(cid:48), (cid:126)γ(cid:48) R← Zn

N and (r(cid:48), z1, . . . , zn) R← Zn+1

N

are picked in-

dependently for each generated key.

It is easy to see that the above is a

properly distributed semi-functional key with semi-functional parameters (cid:126)γ =

(0, . . . , 0, ν, 0) + (cid:126)γ(cid:48).

Challenge Phase: The adversary A gives B two messages M0 and

M1 and the challenge identity ID∗. The simulator B chooses c R← {0, 1} and

outputs the following ciphertext:

CT =

(cid:16)

(cid:17)

=

C0, (cid:126)C1
= (cid:0)Mc · T, (cid:0)(gz

1gµ

2 )x1, . . . , (gz

1gµ

2 )xn, (gz

1gµ

2 ), (gz

1gµ

2 )aID∗+b(cid:1)(cid:1) ,

where gz

1gµ

2 is given by the assumption’s challenger and T is the challenge term.

Phase 2: B works in the same way as Phase 1.

If T = e(g1, g1)αz, then we get a semi-functional ciphertext of Mc with

parameters:

s = z

and

(cid:126)δ = (µx1, . . . , µxn, µ, µ(aID∗ + b))

As before, (cid:126)δ is properly distributed since all terms x1, . . . , xn, aID∗ +b are ran-

dom modulo p2. Therefore, B has properly distributed game MasterLeakCK.

On the other hand, if T R← GT , the term C0 is entirely random and we

get a semi-functional ciphertext of a random message. Therefore, the value

of c is information-theoretically hidden and the probability of success of any

algorithm A in this game is exactly 1/2, since c R← {0, 1}. Thus, B can use the

120

output of A to break the assumption Comp3 with non-negligible advantage.

(cid:3)

This concludes the proof of Theorem 5.1.

5.2 Leakage-Resilient CP-ABE

5.2.1 Construction

The algorithms of our CP-ABE system are the following:

Setup(1λ, U) → (PP, MSK): The setup algorithm calls the bilinear

group generation algorithm for composite order groups G(1λ) → (N , p1, p2,

p3, g, G, GT , e).

It picks two random exponents α, a R← ZN . We note that U denotes the

universe of attributes. Therefore |U| is polynomial in the security parameter

λ and the scheme is a small universe construction. For each attribute i ∈ U, it

chooses random si

R← ZN . It also picks n random exponents x1, x2, . . . , xn

R←

ZN to get the required vectors. For the master key, it picks t∗, y1, . . . , yn ∈ ZN

and (cid:126)ρ R← Zn+1

N , ρn+2

R← ZN , ∀i ∈ U ρ(cid:48)
i

R← ZN for the G3 part.

It outputs the following public parameters and master key:

PP = (cid:0)N, g1, g3, ga

1, e(g1, g1)α, gx1

1 , . . . , gxn

1 , {Ti = gsi

1 }i∈U

(cid:1)

MSK =

(cid:16)

U, (cid:126)K ∗
1 , L∗, {K ∗
(cid:32)
(cid:32)

i }i∈U

(cid:17)

=

=

U,

1 , . . . , gyn
gy1

1 , gα

1 gat∗

1

(cid:110)

i gρ(cid:48)
T t∗

3

i

(cid:33)

(cid:111)

i∈U

∗ g(cid:126)ρ

3, gt∗

1 gρn+2

3

,

(cid:33)

g−xiyi
1

n
(cid:89)

i=1

121

Notice that (cid:126)K ∗

1 has n + 1 elements.

KeyGen(MSK, S, PP) → SK: S denotes a set of attributes, S ⊆ U.

The key generation algorithm chooses random values t, z1, . . . , zn ∈ ZN and

random exponents (cid:126)ρ R← Zn+1

N , ρn+2

R← ZN , ∀i ∈ S ρ(cid:48)
i

R← ZN for the G3 part.

The secret key it generates is the following:

SK =

(cid:16)

S, (cid:126)K1, L, {Ki}i∈S
(cid:32)
(cid:32)

(cid:17)

=

=

S, (cid:126)K ∗

1 ∗

gz1
1 , . . . , gzn

1 , gat
1

(cid:33)

g−xizi
1

n
(cid:89)

i=1

∗ g(cid:126)ρ

3, L∗gt

1gρn+2

3

,

(cid:110)

K ∗

i T t

i gρ(cid:48)

3

i

(cid:33)

(cid:111)

i∈S

The update or re-randomization of a secret key is done using the secret

key in question instead of the master secret key and the same attribute set S.

In case we want to re-randomize a master key, we use S = U.

Encrypt(M, (A, δ)) → CT: A is an n1 × n2 LSSS matrix and δ is a

mapping from each row Ax of A to an attribute δ(x) ∈ U. The algorithm

picks a random vector (cid:126)v = (s, v2, . . . , vn2) R← Zn2

N . For each row Ax, it picks a

random exponent rx

R← ZN . The ciphertext generated is the following:

(cid:16)

CT =

=

(A, δ), C0, (cid:126)C1, {Cx, Dx}x∈[n1]
(cid:18)

(A, δ), M · (e(g1, g1)α)s, ((gx1

(cid:17)

=

1 )s, . . . , (gxn

1 )s, gs

1) ,

(cid:110)

ga(cid:104)Ax,(cid:126)v(cid:105)
1

ρ(x) , grx
T −rx

1

(cid:111)

(cid:19)

x∈[n1]

Decrypt(CT, SK) → M : First the decryption algorithm computes con-

stants ωx ∈ ZN for every row of A (note that A is given in the ciphertext)

122

such that (cid:80)

it computes:

δ(x)∈S ωxAx = (1, 0, . . . , 0) ∈ Zn2

N . To calculate the blinding factor,

(cid:81)

δ(x)∈S

en+1( (cid:126)C1, (cid:126)K1)
(cid:0)e(Cx, L)e(Dx, Kδ(x))(cid:1)ωx =
e(g1, g1)αse(g1, g1)sat · (cid:81)n

=

=

e(g1, g1)αse(g1, g1)sat
e(g1, g1)at(cid:104)(cid:80)

δ(x)∈S ωxAx,(cid:126)v(cid:105)

=

i=1 e(g1, g1)−sxizi · (cid:81)n
δ(x)∈S (e(g1, g1)at(cid:104)Ax,(cid:126)v(cid:105)e(g1, g1)−rxsρ(x)te(g1, g1)rxsρ(x)t)ωx =

i=1 e(g1, g1)sxizi

(cid:81)

= e(g1, g1)αs

In the above calculation, the values t, zi are meant denote the exponents

of the secret key.

5.2.2 Semi-Functionality

In this section, we present the algorithms for creating semi-functional

ciphertexts and secret keys for our CP-ABEsystem. In contrast to our previous

systems, we now have two diﬀerent types of semi-functional keys, called Type

1 and Type 2. Hence we have two diﬀerent KeyGenSf algorithms. Another

diﬀerence is that for every attribute i ∈ U, random values qi

R← ZN are chosen

before the execution of any algorithm and are shared by the semi-functional

ciphertexts and keys - they work similar to public parameters for the semi-

functional algorithms. The algorithms are the following:

KeyGenSf 1(MSK, S) → (cid:101)K To create a semi-functional key of type 1,
this algorithm ﬁrst calls KeyGen(MSK, S) and gets the key K = (S, (cid:126)K1,L,

{Ki}i∈S) (Notice that this can be a master key, if S = U). Then it picks

123

(cid:126)γ R← Zn+1

N

and θ R← ZN and outputs

(cid:16)

(cid:101)K =

S, (cid:126)K1 ∗ g(cid:126)γ

2 , Lgθ
2,

(cid:110)

Kigθqi
2

(cid:111)

(cid:17)

i∈S

KeyGenSf 2(MSK, S) → (cid:101)K A semi-functional key of type 2 is generated

the same way but without the terms gθ

2 and gθqi

2

(i.e. we now set θ = 0). It

outputs

(cid:16)

(cid:101)K =

S, (cid:126)K1 ∗ g(cid:126)γ

2 , L, {Ki}i∈S

(cid:17)

EncryptSf(M, (A, δ)) → (cid:102)CT This algorithm ﬁrst calls the normal en-

cryption algorithm Encrypt(M , (A, δ)) to get the ciphertext CT = ((A, δ), C0,
(cid:126)C1, {Cx, Dx}x∈[n1]). Then it picks (cid:126)δ R← Zn+1
n2 is the number of columns of A), and for every row Ax of A, it chooses

N , a random vector (cid:126)u R← Zn2

N (recall

δ(cid:48)
x

R← ZN . It outputs

(cid:18)

(cid:102)CT =

(A, δ), C0, (cid:126)C1 ∗ g(cid:126)δ
2,

(cid:110)

Cxg

Ax·(cid:126)u+δ(cid:48)
2

xqρ(x)

, Dxg−δ(cid:48)

x

2

(cid:111)

(cid:19)

x∈[n1]

Notice the use of qρ(x), which are the same q’s used by the KeyGenSf 1

algorithm.

If we use the Decrypt algorithm to decrypt a semi-functional ciphertext

with a semi-functional key, we get the extra term

e(g2, g2)(cid:104)(cid:126)γ,(cid:126)δ(cid:105)−θu1,

where u1 denotes the ﬁrst coordinate of vector (cid:126)u picked during EncryptSf.

Hence we call a semi-functional key (of type 1 or type 2) nominally semi-

functional with respect to a semi-functional ciphertext if

(cid:69)

(cid:68)
(cid:126)γ, (cid:126)δ

−θu1 = 0 mod

p2.

124

5.2.3 Security Proof

Our ABE construction has two types of semi-functional key genera-

tion algorithms instead of one. We deﬁne here that the semi-functional key

generation algorithm used by game MasterLeakb generates keys of type 2. Es-

sentially the main idea is to convert all keys to semi-functional keys of type

2. Type 1 keys serve as a “stepping stone” between the games MasterLeak0

and MasterLeak1. Remember that if these two games are indistinguishable,

our scheme has one semi-functional key invariance. However, our assumptions

do not allow us to go in one step from one game to the other. To achieve

that, we add an intermediate game, called MasterLeak1/2, which is deﬁned the

exact same way as MasterLeakb, but with the diﬀerence that the challenger

always uses a semi-functional key of type 1 for the challenge key. All other

semi-functional keys are of type 2.

We now give the proofs of semi-functional ciphertext invariance, one

semi-functional key invariance (split in two parts), and semi-functional security

for our system.

Theorem 5.7. If the assumption Comp1 holds, our system has ((cid:96)MSK, (cid:96)SK)-

semi-functional ciphertext invariance.3

Proof. We assume we have a PPT attacker A which breaks semi-functional

ciphertext invariance of our system. We will create a PPT algorithm B which

breaks the assumption Comp1 with non-negligible advantage. The simulator

3For this theorem to be true the leakage bounds (cid:96)MSK, (cid:96)SK can take any values in N∪{0}.

125

B plays the MasterLeakAbe or the MasterLeakC game with the attacker A in

the following way:

Setup phase: B picks α, a R← ZN and for each attribute i ∈ U, it

chooses random si

R← ZN . It also picks n random exponents x1, x2, . . . , xn

R←

ZN . It gives the public parameters

PP = (N, g1, g3, ga

1, e(g1, g1)α, gx1

1 , . . . , gxn

1 , ∀i ∈ U Ti = gsi
1 )

to A, where N , g1, and g3 are given by the challenger.

Phase 1: Knowing α, the simulator can generate a normal master

key as in the Setup algorithm and execute all secret key queries (create, leaked,

keygen) with this master key.

Challenge Phase: The adversary A gives B two messages M0 and

M1 and an access structure, encoded as an n1 × n2 LSSS matrix: (A∗, δ∗).

The simulator B chooses random values v(cid:48)

R← ZN and for each row
2, . . . , v(cid:48)
n2
R← ZN . Using the v(cid:48) values, it creates the vector (cid:126)v(cid:48) =
(cid:1). It ﬂips a random coin c R← {0, 1} and outputs the ciphertext:

x of A∗ one value rx

A∗
(cid:0)1, v(cid:48)

2, . . . , v(cid:48)
n2

(cid:16)

CT =

=

(A∗, δ∗), C0, (cid:126)C1, ∀x Cx, ∀x Dx
(cid:18)

(A∗, δ∗), M · (e(T, gα

(cid:17)

=

∀x T aA∗

x· (cid:126)v(cid:48)T −r(cid:48)

xsδ∗(x), ∀x T r(cid:48)

1 ))s, (T x1, . . . , T xn, T ) ,
(cid:19)
,

x

where T is the challenge term from the assumption.

Phase 2: B works in the same way as Phase 1.

126

If T = gz

1gν

2 , then the ciphertext is semi-functional, since

2 , gα

1 ) = M · e(g1, g1)αz

C0 = Mc · e (gz
1gν
T xi = (gxi
1 )zgνxi
2
1gν
T = gz
2
x· (cid:126)v(cid:48)T −r(cid:48)
T aA∗
x = gzr(cid:48)
T r(cid:48)

x

x

1

xsδ∗(x) = gaA∗
· gνr(cid:48)

1

2

x·z (cid:126)v(cid:48)

xsδ∗(x)

−zr(cid:48)
g
1

x·aν (cid:126)v(cid:48)−νr(cid:48)

xsδ∗(x)

A∗
· g
2

for i ∈ {1, 2, . . . , n}

for every row x of A∗
for every row x of A∗

For the G1 part, this implicitly sets s = z, (cid:126)v = z(cid:126)v(cid:48) and rx = zr(cid:48)

x. Thus
all the G1 parts are properly distributed (remember that the ﬁrst coordinate

of (cid:126)v should be z).

For the G2 parts, this sets (cid:126)δ = ν (x1, . . . , xn, 1), (cid:126)u = aν (cid:126)v(cid:48), δ(cid:48)
x =
x, and qρ∗(x) = sρ∗(x). All the terms have been re-used only in the G1

−νr(cid:48)

part; hence they look random and uncorrelated modulo p2 in the adver-

sary’s view. In other words, uniform randomness of the semi-functional pa-

rameters follows from uniform randomness modulo p2 of the following terms:

x1, x2, . . . , xn, ν, a, v(cid:48)

2, . . . , v(cid:48)

n2, r(cid:48)

x, sδ∗(x). So this is a properly distributed semi-

functional ciphertext, and B has properly simulated the MasterLeakC game.

If on the other hand, if T = gz

1, it is easy to see that the cipher-
text is normal since it has no G2 parts and B has properly simulated the

MasterLeakAbe game.

(cid:3)

Theorem 5.8. If the assumption Comp2 holds, the diﬀerence between the ad-

vantages of any PPT attacker when playing the MasterLeak0 and MasterLeak1/2

games with leakage ((cid:96)MSK, (cid:96)SK) on our ABE system with the unique attribute

restriction is negligible in λ.

127

Proof. We suppose we have a PPT attacker A whose advantage changes non-

negligibly between these two games. We will create a PPT algorithm B which

breaks the assumption Comp2 with non-negligible advantage. The simulator

B will play either the MasterLeak0 or the MasterLeak1/2 game with the attacker

A. Recall that in the former game, all keys are either semi-functional of type 2

or normal (according to the attacker’s choice) and the challenge key is normal.

The latter game is the same, except the challenge key is semi-functional of

type 1.

Setup phase: B picks α, a R← ZN and for each attribute i ∈ U, it

chooses random si

R← ZN . It also picks n random exponents x1, x2, . . . , xn

R←

ZN . It gives the public parameters

PP = (N, g1, g3, ga

1, e(g1, g1)α, gx1

1 , . . . , gxn

1 , ∀i ∈ U Ti = gsi
1 )

to A, where N , g1, and g3 are given by the challenger.

Phase 1: Knowing α, the simulator can generate a normal master

key as in the Setup algorithm and answer all secret key queries for normal keys

(remember that A queries for either a semi-functional or a normal key).

For semi-functional keys (of type 2), the simulator picks t, z1, . . . , zn ∈

ZN and random exponents (cid:126)ρ R← Zn+1

N , ρn+2

R← ZN , ∀i ∈ S ρ(cid:48)
i

R← ZN for the

128

G3 part. It uses the following secret key:

SK =

(cid:16)

S, (cid:126)K1, L, ∀i ∈ S Ki
(cid:32)

(cid:32)

(cid:17)

=

=

S,

gz1
1 , . . . , gzn

1 , gα

1 gat
1

(cid:33)

g−xizi
1

n
(cid:89)

i=1

∗ (gµ

2 gρ

3)(cid:126)ρ, gt

1gρn+2

3

, ∀i ∈ S T t

i gρ(cid:48)

3

i

(cid:33)

,

where S is the set of attributes given by A and gµ

2 gρ

3 comes from the challenger.

It is easy to see that this is a properly distributed semi-functional key of type

2.

For the challenge key, the simulator has to either give a normal key

or a semi-functional key of type 1. To do this, it will use the assumption’s

challenge term T . It picks z(cid:48)

1, . . . , z(cid:48)

n ∈ ZN and random exponents (cid:126)ρ R← Zn+1
N ,

ρn+2

R← ZN , ∀i ∈ S ρ(cid:48)
i

R← ZN for the G3 part. It uses the secret key:

SK =

(cid:16)

S, (cid:126)K1, L, ∀i ∈ S Ki
(cid:32)

(cid:32)

(cid:17)

=

=

S,

T z(cid:48)

1, . . . , T z(cid:48)

n, gα

1 T a

(cid:33)

T −xiz(cid:48)

i

n
(cid:89)

i=1

∗ g(cid:126)ρ

3, T gρn+2

3

(cid:33)

, ∀i ∈ S T sigρ(cid:48)

i

3

It is easy to see that the G3 parts are properly distributed. For the G1 parts,

this always sets t = w and zi = sz(cid:48)

i for all i ∈ [1, n] (remember that T = gw

1 gσ
3

or gw

1 gκ

2 gσ

3 ). Thus this part is always well-distributed.

If T = gw

1 gκ

2 gσ

3 , the key has G2 parts as well and we can see that it is a

semi-functional key of type 1 with parameters:

(cid:16)

(cid:126)γ = κ

1, . . . , z(cid:48)
z(cid:48)

n, a −

(cid:88)

(cid:17)

xiz(cid:48)
i

, θ = κ and qi = si.

Since the terms z(cid:48)

1, . . . , z(cid:48)

n, κ, si are random modulo p2, the key is properly

distributed.

129

Challenge Phase: The adversary A gives B two messages M0 and

M1 and an access structure, encoded as an n1 × n2 LSSS matrix: (A∗, δ∗). The

simulator B chooses random values v(cid:48)

2, . . . , v(cid:48)
n2

R← ZN and for each row A∗

x of
R← ZN . Using the v(cid:48) values, it creates the vector (cid:126)v(cid:48) =
(cid:1). It ﬂips a random coin c R← {0, 1} and outputs the ciphertext:
(cid:17)

(A∗, δ∗), C0, (cid:126)C1, ∀x Cx, ∀x Dx

=

A∗ and one value r(cid:48)
x
(cid:0)1, v(cid:48)

2, . . . , v(cid:48)
n2
(cid:16)

CT =

= ((A∗, δ∗), M · (e((gz

1gν

2 ), gα

1 )), ((gz

1gν

2 )x1, . . . , (gz

1gν

2 )xn, (gz

1gν

2 )) ,

∀x (gz

1gν

2 )aA∗

x· (cid:126)v(cid:48)(gz

1gν

2 )−r(cid:48)

xsδ∗(x), ∀x (gz

1gν

2 )r(cid:48)

x

(cid:17)

,

where gz

1gν

2 is given from the assumption.

The ciphertext is semi-functional since

C0 = Mc · e (gz

1gν

2 , gα

1 ) = M · e(g1, g1)αz

(gz

1gν

2 )xi = (gxi

1 )zgνxi

2

for i ∈ {1, 2, . . . , n}

(gz

1gν

2 ) = gz

1gν
2

(gz

1gν

2 )aA∗

x· (cid:126)v(cid:48)(gz

1gν

2 )−r(cid:48)

xsδ∗(x) = gaA∗

x·z (cid:126)v(cid:48)

1

T −zr(cid:48)
δ∗(x) · g

x

x·aν (cid:126)v(cid:48)−νr(cid:48)

xsδ∗(x)

A∗
2

for every row x of A∗

(gz

1gν

2 )r(cid:48)

x = gzr(cid:48)

x

1

· gνr(cid:48)

x

2

for every row x of A∗

For the G1 parts, this implicitly sets s = z, (cid:126)v = z(cid:126)v(cid:48), and rx = zr(cid:48)

x. Thus

all are properly distributed (remember that the ﬁrst coordinate of (cid:126)v should be

z).

130

For the G2 parts, this sets (cid:126)δ = ν (x1, . . . , xn, 1), (cid:126)u = aν (cid:126)v(cid:48), δ(cid:48)

x = −νr(cid:48)
x

and qρ∗(x) = sρ∗(x).

First, notice that qδ∗(x) = sδ∗(x) as in the challenge key if it happens to

be of type 1. This is what we want since the qi values used by KeyGenSf 1 and

EncryptSf should be the same. We recall here that type 2 keys do not have qi

terms.

The remaining semi-functional parameters of both the challenge key (if

it is semi-functional of type 1) and the ciphertext are shown below:

Secret key

(cid:126)γ = κ (z(cid:48)

1, . . . , z(cid:48)

n, a − (cid:80) xiz(cid:48)
i)

θ = κ

(cid:126)δ = ν (x1, . . . , xn, 1)

Ciphertext
(cid:126)u = aν (cid:0)1, v(cid:48)

2, . . . , v(cid:48)
n2

(cid:1)

δx = −νr(cid:48)
x

We note that the ﬁrst term of vector (cid:126)u is always equal to aν. Both a

and ν are “seen” by the adversary modulo p2: in the last coordinate of (cid:126)γ and
(cid:126)δ, respectively (for the last of (cid:126)γ, we note that κ and all xi, z(cid:48)

i’s are seen in other

terms).

The ﬁrst and easier case is when the attributes of the key satisfy the

challenge access structure. Then this is nominal with respect to the ciphertext

because:

(cid:126)γ · (cid:126)δ − θu1 = κ

(cid:16)

1, . . . , z(cid:48)
z(cid:48)

n, a −

(cid:88)

(cid:17)

xiz(cid:48)
i

· ν (x1, . . . , xn, 1) − κaν = 0 mod p2

According to the rules of the game, this key can not be revealed to the

adversary, but only leakage is allowed on it.We can show that no PPT attacker

131

can have more than negligible advantage in distinguishing these two keys. The

required lemma is the following:

Lemma 5.9. We suppose the leakage is at most ((cid:96)MSK = (n−1−2c) log(p2), (cid:96)SK

= (n − 1 − 2c) log(p2)), where c > 0 is a ﬁxed positive constant. Then, for any

PPT adversary A, A’s advantage in the MasterLeak1 game changes only by a

negligible amount when the truly semi-functional challenge key is replaced by a

nominal semi-functional challenge key whenever A declares the challenge key

to have attributes which satisfy the challenge ciphertext’s access structure.

Proof. Throughout this proof we treat the master keys as a special form of

secret keys, i.e. the ones that have as attributes the entire universe U, which

satisﬁes all monotone access structures.

We suppose there exists a PPT algorithm A whose advantage changes

by a non-negligible amount (cid:15) when the MasterLeak1 game changes as described

above. Using A, we will create a PPT algorithm B which will distinguish

between the distributions ((cid:126)δ, f ((cid:126)τ )) and ((cid:126)δ, f ((cid:126)τ (cid:48))) from Corollary B.1.1 with

non-negligible advantage (where m = n + 1 and p = p2). This will yield a

contradiction, since these distributions have a negligible statistical distance.

B simulates the game MasterLeak1 with A as follows.

It starts by

running the Setupalgorithm for itself, and giving A the public parameters.

Since B knows the original master key and generators of all the subgroups, it

can make normal as well as semi-functional keys. Hence, it can respond to A’s

non-challenge Phase 1 queries by simply creating the queried keys.

132

With non-negligible probability, A must chose a challenge key in Phase

1 with attributes that satisfy the challenge ciphertext’s access structure. (If

it only did this with negligible probability, then the diﬀerence in advantages

whenever the attributes satisfy the access structure would be negligible.)

B will not create this challenge key, but instead will encode the leakage

A asks for on this key in Phase 1 as a single polynomial time computable

function f with domain Zn+1

p2

and with an image of size 2(cid:96)SK (or 2(cid:96)MSK). It

can do this by ﬁxing the values of all other keys and ﬁxing all other variables

involved in the challenge key (more details on this below). B then receives a

sample ((cid:126)δ, f ((cid:126)Γ)), where (cid:126)Γ is either distributed as (cid:126)τ or as (cid:126)τ (cid:48), in the notation

of the corollary. B will use f ((cid:126)Γ) to answer all of A ’s leakage queries on the

challenge key by implicitly deﬁning the challenge key as follows.

B chooses r1, r2 ∈ Zp2. We let g2 denote a generator of G2. B implicitly

sets the G2 components of the key to be g(cid:126)γ

2 and gθ

2, where (cid:126)γ, θ are deﬁned to

be

(cid:126)γ = (cid:126)Γ +

(cid:32) n

(cid:122) (cid:125)(cid:124) (cid:123)
0, . . . , 0, r1

(cid:33)

and θ = r2

Recall that (cid:126)Γ is of length n + 1; thus r1 is added to the last component
of (cid:126)Γ. B deﬁnes the non-G2 components of the key to ﬁt their appropriate

distribution.

At some point, A declares the access structure for the challenge ci-

phertext. If the challenge key had attributes that did not satisfy this access

133

structure, then B aborts the simulation and guesses whether (cid:126)Γ is orthogonal to

(cid:126)δ randomly. However, the simulation continues with non-negligible probability.

B chooses a random element t2 ∈ Zp2 subject to the constraint δn+1r1 −
It then constructs the challenge ciphertext, using (cid:126)δ and

t2r2 = 0 mod p2.
u1 = t2 as the challenge vector (recall that (cid:126)δ is of length n + 1). The remain-

ing parameters (semi-functional or not) are chosen according to EncryptSF

algorithm. Now, if (cid:126)Γ is orthogonal to (cid:126)δ, then the challenge key is nominally

semi-functional (and well-distributed as such).

If (cid:126)Γ is not orthogonal to (cid:126)δ,

then the challenge key is truly semi-functional (and also well-distributed).

It is clear that B can easily handle Phase 2 queries, since the chal-

lenge key cannot be queried on here when its attributes satisfy the challenge

ciphertext’s access structure. Hence, B can use the output of A to gain a non-

negligible advantage in distinguishing the distributions ((cid:126)δ, f ((cid:126)τ )) and ((cid:126)δ, f ((cid:126)τ (cid:48))).

This violates Corollary B.1.1, since these distributions have a negligible sta-

tistical distance for f with this output size.

(cid:3)

However, if the attributes of the key do not satisfy the challenge access

structure, the attacker can ask for the entire key to be revealed.

In this

scheme, we use the unique attribute restriction to argue that the value of

u1 = aν is information-theoretically hidden modulo p2.

Since the attributes of the key do not satisfy the challenge access struc-

ture, the rowspace R ⊆ Zn2

N formed by the rows of A∗, whose attributes are

134

in S, does not include the vector (1, 0, . . . , 0). Otherwise, one could ﬁnd ωx’s
such that (cid:80)

x = (1, 0, . . . , 0) and decrypt. This means that there

δ∗(x)∈S ωxA∗

is a vector (cid:126)w that is in the orthogonal complement of R, but not orthogonal

to (1, 0, . . . , 0). We can create a basis B of Zn2

N that includes (cid:126)w. Then we can
write (cid:126)u = f (cid:126)w + (cid:126)u(cid:48) where f ∈ ZN and (cid:126)u(cid:48) is generated by all the vectors of B

except (cid:126)w. But then we have that

u1 = (cid:126)u · (1, 0, . . . , 0) = f (cid:126)w · (1, 0, . . . , 0) + (cid:126)u(cid:48) · (1, 0, . . . , 0) .

Since (cid:126)u(cid:48) reveals no information about f and (cid:126)w is not orthogonal to (1, 0, . . . , 0),

the value of f is needed to determine the value of u1.

The only places where (cid:126)u (and hence f ) appears modulo p2 are in the

exponents of the form (see EncryptSf algorithm)

A∗

x · (cid:126)u + δ(cid:48)

xqδ∗(x)

for every row x

However, not all of these are aﬀected by the value of f . More speciﬁcally, we

know that the rows for which the attribute δ∗(x) is in S (i.e. one of the key’s

attributes), hide the value of f since (cid:126)w is orthogonal to R.

For the remaining rows, we know that with certainty minus a negligible

probability, all multiplicative factors δ(cid:48)

x are not equal to 0 mod p2 and thus the

value of f is “masked” by the term δ(cid:48)

xqδ∗(x). Here is where we use the restriction

that each attribute in the access structure appears only once: Each of these

qδ∗(x) factors masks f entirely if it appears only once, since they are random

modulo p2. But this is true because they appear only in the access structure

135

for which the unique attribute restriction holds and the only key that could

have these terms is the challenge key (type 1). Therefore, the value of u1 seems

random to the adversary, as well. (This is proven the same way in [68].)

Phase 2: B works in the same way as in Phase 1.

The conclusion is that the attacker A plays either the MasterLeak0 or

the MasterLeak1/2 game, depending on the assumption. Thus, if it has a non-

negligible diﬀerence in the advantages, B can break the assumption Comp2

with non-negligible advantage.

(cid:3)

Theorem 5.10. If the assumption Comp2 holds, the diﬀerence between the ad-

vantages of any PPT attacker when playing the MasterLeak1/2 and MasterLeak1

games with leakage ((cid:96)MSK, (cid:96)SK) on our ABE system is negligible in λ.4

Proof. We assume we have a PPT attacker A with a non-negligible diﬀerence

in advantage between these two games. We will build a PPT algorithm B

which breaks assumption 3.2.2 with non-negligible advantage. The simulator

in this reduction works in the same way as in the previous one, with only one

diﬀerence: it picks (cid:126)h R← Zn+1

N

and generates the challenge key as:

SK =

(cid:16)

S, (cid:126)K1, L, ∀i ∈ S Ki
(cid:32)

(cid:32)

(cid:17)

=

=

S,

T z(cid:48)

1, . . . , T z(cid:48)

n, gα

1 T a

(cid:33)

∀i ∈ S T sigρ(cid:48)

i

3

(cid:33)

T −xiz(cid:48)

i

n
(cid:89)

i=1

∗ (gµ

2 gρ

3)(cid:126)h ∗ g(cid:126)ρ

3, T gρn+2

3

,

4For this theorem to be true the leakage bounds (cid:96)MSK, (cid:96)SK can take any values in N∪{0}.

136

The only diﬀerence from the previous simulator is the term (gµ

2 gρ

3)(cid:126)h,

where gµ

2 gρ

3 is given by the assumption.

If T = gw

1 gκ

2 gσ

3 , the semi-functional parameters of the challenge key and

the ciphertext are:

1, . . . , z(cid:48)

(cid:126)γ = κ (z(cid:48)
(cid:126)δ = ν (x1, . . . , xn, 1)

n, a − (cid:80) xiz(cid:48)

i) + µ(cid:126)h θ = κ

(cid:126)u = aν (cid:126)v(cid:48)

As before, qi = si for both the key and the ciphertext as they should
be. Also the new term re-randomizes the G2 part of (cid:126)K1 so the key is no longer
nominally semi-functional with respect to the ciphertext, i.e. (cid:126)γ · (cid:126)δ − θu1 = 0
no longer holds. It is obvious that the extra vector µ(cid:126)h makes all parameters

random and uncorellated modulo p2. So in this case, the challenge key is a

well-distributed semi-functional key of type 1 and A plays game MasterLeak1/2

(all requested semi-functional keys of type 2, type 1 challenge key and the

remaining keys normal).

If T = gw

3 , the key is semi-functional of type 2 with parameters
(cid:126)γ = µ(cid:126)h. Thus A plays game MasterLeak1 (all requested semi-functional keys

1 gσ

and challenge key of type 2 and the remaining keys normal).

(cid:3)

By the two previous theorems we get immediately one-semi-functional

invariance:

Theorem 5.11. If the assumption Comp2 holds, our system has ((cid:96)MSK, (cid:96)SK)-

one semi-functional key invariance.

137

Proof. By theorems 5.8 and 5.10, we have that for any PPT adversary A

A,ΠABE

(cid:12)
(cid:12)AdvMasterLeak0
(cid:12)
(cid:12)
(cid:12)
(cid:12)Adv

MasterLeak1/2
A,ΠABE

(λ, (cid:96)MSK, (cid:96)SK) − Adv

MasterLeak1/2
A,ΠABE

(λ, (cid:96)MSK, (cid:96)SK)

(cid:12)
(cid:12)
(cid:12) ≤ negl(λ)

(λ, (cid:96)MSK, (cid:96)SK) − AdvMasterLeak1

A,ΠABE

(cid:12)
(cid:12)
(cid:12) ≤ negl(λ).
(λ, (cid:96)MSK, (cid:96)SK)

By the triangle inequality and the fact that the sum of two negligible functions

is negligible, we get one semi-functional key invariance.

(cid:3)

Theorem 5.12. If the assumption Comp3 holds, our system has ((cid:96)MSK, (cid:96)SK)-

semi-functional security.5

Proof. We assume we have a PPT attacker A which breaks semi-functional

security with non-negligible advantage. We will construct a PPT algorithm B

which breaks the assumption Comp3 with non-negligible advantage. As always,

B that plays either the MasterLeakCK game or a ﬁnal game with A , where

the advantage of any attacker is 0 in the ﬁnal game because the ciphertext is

an encryption of a random message, independent of the bit c.

Setup phase: B picks a R← ZN and for each attribute i ∈ U , it

chooses random si

R← ZN .

It will use α from the assumption’s term gα

1 gν
2 .

It also picks n random exponents x1, x2, . . . , xn

R← ZN .

It gives the public

parameters

PP = (N, g1, g3, ga

1, e(g1, g1)α = e(gα

1 gν

2 , g1), gx1

1 , . . . , gxn

1 , ∀i ∈ U Ti = gsi
1 )

5For this theorem to be true the leakage bounds (cid:96)MSK, (cid:96)SK can take any values in N∪{0}.

138

to A, where N , g1, and g3 are given by the challenger.

Phase 1: All keys generated by B should be semi-functional keys of

type 2. For each one, the simulator picks t, z1, . . . , zn ∈ ZN , a random vector
(cid:126)h R← Zn+1

R← ZN for the

R← ZN , ∀i ∈ S ρ(cid:48)
i

N , ρn+2

N for the G2 part and (cid:126)ρ R← Zn+1
G3 part. It creates the following secret key:

SK =

(cid:16)

S, (cid:126)K1, L, ∀i ∈ S Ki
(cid:32)

(cid:32)

(cid:17)

=

=

S,

gz1
1 , . . . , gzn

1 , (gα

1 gν

2 )gat
1

∀i ∈ S T t

i gρ(cid:48)

3

i

(cid:33)

,

(cid:33)

g−xizi
1

n
(cid:89)

i=1

∗ g(cid:126)h

2 ∗ g(cid:126)ρ

3, gt

1gρn+2

3

,

where S is the set of attributes given by A and gα

1 gν

2 comes from the

challenger. It is easy to see that this is a properly distributed semi-functional

key of type 2 with semi-functional parameters (cid:126)γ = (cid:126)h + (0, . . . , 0, ν).

Challenge Phase: The adversary A gives B two messages M0 and

M1 and an access structure, encoded as a n1 × n2 LSSS matrix: (A∗, δ∗). The

simulator B chooses random values v(cid:48)

R← ZN and for each row A∗
x
R← ZN . Using the v(cid:48) values, it creates the vector (cid:126)v(cid:48) =
(cid:1). It ﬂips a random coin c R← {0, 1} and outputs the ciphertext:

2, . . . , v(cid:48)
n2

of A∗, one value r(cid:48)
x
(cid:0)1, v(cid:48)

2, . . . , v(cid:48)
n2

(cid:16)

CT =

(A∗, δ∗), C0, (cid:126)C1, ∀x Cx, ∀x Dx

(cid:17)

=

= ((A∗, δ∗), M · e(T, gα

1 ), ((gz

1gµ

2 )x1, . . . , (gz

1gµ

∀x (gz

1gµ

2 )aA∗

x· (cid:126)v(cid:48)(gz

1gµ

2 )−r(cid:48)

xsδ∗(x), ∀x (gz

1gµ

2 )r(cid:48)

x

,

1gµ

2 )) ,

2 )xn, (gz
(cid:17)

where gz

1gµ

2 is given from the assumption and T is the challenge term.

139

The ciphertext is semi-functional since

(gz

1gµ

2 )xi = (gxi

1 )zgµxi

2

for i ∈ {1, 2, . . . , n}

(gz

1gµ

2 )aA∗

x· (cid:126)v(cid:48)(gz

1gµ

2 )−r(cid:48)

xsδ∗(x) = gaA∗

x·z (cid:126)v(cid:48)

1

T −zr(cid:48)
δ∗(x) · g

x

x·aµ (cid:126)v(cid:48)−µr(cid:48)

xsδ∗(x)

A∗
2

for every row x of A∗

(gz

1gµ

2 )r(cid:48)

x = gzr(cid:48)

x

1

· gµr(cid:48)

x

2

for every row x of A∗

For the G1 parts, this implicitly sets s = z, (cid:126)v = z(cid:126)v(cid:48), and rx = zr(cid:48)
x.
Thus all G1 parts are properly distributed (remember that the ﬁrst coordinate

of (cid:126)v should be z).

For the G2 parts, this sets (cid:126)δ = µ (x1, . . . , xn, 1), (cid:126)u = aµ(cid:126)v(cid:48), δ(cid:48)

x = −µr(cid:48)
x

and qδ∗(x) = sδ∗(x). These are properly distributed modulo p2 because the terms

x1, . . ., xn, µ, a, v(cid:48)

2, . . ., v(cid:48)

n2, r(cid:48)

x, sδ∗(x) are only seen modulo p1 elsewhere.

Phase 2: Here B works in the same way as in Phase 1.

If T = e(g1, g1)αz, the above is a properly distributed semi-functional

encryption of Mc. Otherwise, it is an encryption of a random message. Thus,

the advantage of any adversary in this case is 0.

(cid:3)

By theorems 5.7, 5.11, 5.12 we get that:

Theorem 5.13. Under the assumptions Comp1, Comp2, Comp3 and for ((cid:96)MSK

= (n − 1 − 2c) log(p2), (cid:96)SK = (n − 1 − 2c) log(p2)), where c > 0 is a ﬁxed posi-

tive constant, our dual system encryption ABE scheme is ((cid:96)MSK, (cid:96)SK)-master-

leakage secure.

140

5.3 Leakage Fraction

Our systems allow the same absolute amount of leakage for both the

master and the secret keys. That is, (cid:96)MSK = (cid:96)SK = (n − 1 − 2c) log p2 bits,

where n is an arbitrary integer greater than or equal to 2 and c is a ﬁxed

positive constant. Notice that the leakage depends only on the size of the

G2 subgroup, and not on the size of p1 or p3. Thus by varying the relative

sizes of the G1, G2, and G3 subgroups, we can achieve variable key sizes and

allow diﬀerent fractions of the key size to be leaked. We use the term “leakage

fraction” to mean the number of bits allowed to be leaked from a key divided

by the number of bits required to represent that key.

Recall that p1, p2, p3 are primes of λ1, λ2, λ3 bits, respectively, and N =

p1p2p3 is the order of our group G. We assume that each group element is

represented by approximately λ1 + λ2 + λ3 = Θ(log N ) bits. Then, by ﬁxing

λ1 = c1λ, λ2 = λ, and λ3 = c3λ, where λ is the security parameter and

c1, c3 are arbitrary positive constants, we get that the leakage fractions of our

systems are the following:

The leakage fraction can be made arbitrarily close to 1 by modifying

n, c1 and c3 (if we assume a ﬁxed universe size for ABE). Higher values of n give

a better leakage fraction, but larger public parameters, keys, and ciphertexts.

Smaller values of c1, c3 give a better leakage fraction, but also give fewer bits

of security in the G1 and G3 subspaces as a function of λ. We must choose λ

so that c1λ and c3λ are suﬃciently large.

141

Scheme

Master Key

Secret Key

IBE

ABE

n−1−2c
n+3

·

1
1+c1+c3

n−1−2c
n+2

·

1
1+c1+c3

n−1−2c
n+2+|U | ·

1
1+c1+c3

n−1−2c
n+2+|S| ·

1
1+c1+c3

Table 5.1: c, c1, c3 are arbitrary positive constants and n is an integer greater
than 2. For the ABE scheme, |U| is the total number of attributes in the
system, i.e. the size of the universe, and |S| is the number of attributes of
the key in question. Notice that in the ABE scheme we ignored the size of
the representations of U and S. They are included in the keys, but they are
considered public; thus not included in the leakage fraction.

142

CHAPTER 6

Part II: Three Practical Constructions

In this chapter we present three prime order group constructions with ad-

vanced features. Namely we present two large universe ABE constructions

[98], both proved selectively secure in the standard model under suitable prime

order q-type assumptions, and a multi-authority CP-ABE scheme [97], which

is statically secure in the random oracle model under a third q-type assump-

tion. All of the schemes were designed with three major goals: practicality,

augmented functionality, and suﬃciently strong security guarantees.

6.1 A Large-Universe KP-ABE System

In this section we present our large universe KP-ABE scheme from

[98]. We mention here that it can be converted to an HIBE scheme using non

repeating identities, “AND” policies and delegation capabilities (c.f. [74]). In

this setting the public parameters consist of the ﬁve terms (g, u, h, w, e(g, g)α),

143

which intuitively are utilized in two separate “layers” to achieve secure large

universe KP-ABE. In the “attribute layer”, the u, h terms provide a Boneh-

Boyen-style [21] hash function (uAh), while in the “secret sharing layer” the g

term holds the shares of the secret key α during key generations. The w term

is used to “bind” this layer to the u, h “attribute layer”.

6.1.1 Construction

Our scheme consists of the following four algorithms.

Setup(1λ) → (PP, MSK): The setup algorithm calls the group gener-

ator algorithm G(1λ) and gets the descriptions of the groups and the bilinear

mapping D = (p, G, GT , e), where p is the prime order of the groups G and

GT . The attribute universe is U = Zp.

Then the algorithm picks the random terms g, u, h, w R← G and α R← Zp.

It outputs

PP = (D, g, u, h, w, e(g, g)α)

MSK = (α)

KeyGen(MSK, (A, δ)) → SK:

Initially the algorithm picks (cid:126)y = (α, y2,

. . . , yn)(cid:62) where y2, . . . , yn

R← Zp. In the terminology of section 2.1, the master

secret key α is the secret to be shared among the shares. The vector of the

shares is

(cid:126)λ = (λ1, λ2, . . . , λ(cid:96))(cid:62) = A(cid:126)y

It then picks (cid:96) random exponents t1, t2, . . . , t(cid:96)

R← Zp and for every τ ∈ [(cid:96)]

144

it computes

Kτ,0 = gλτ wtτ

Kτ,1 = (cid:0)uδ(τ )h(cid:1)−tτ

Kτ,2 = gtτ

The secret key is SK = ((A, δ), {Kτ,0, Kτ,1, Kτ,2}τ ∈[(cid:96)]).

Encrypt(m, S = {A1, A2, . . . , Ak} ⊆ Zp) → CT:

Initially, the algo-

rithm picks k + 1 random exponents s, r1, r2, . . ., rk

R← Zp.

It computes

C = m · e(g, g)αs, C0 = gs, and for every τ ∈ [k] it computes

Cτ,1 = grτ

Cτ,2 = (uAτ h)rτ w−s

The ciphertext is CT = (S, C, C0, {Cτ,1, Cτ,2}τ ∈[k]).

Decrypt {SK, CT} → m: The algorithm ﬁnds the set of rows in M that

provide a share to attributes in S, i.e. I = {i : δ(i) ∈ S}. Then it calculate
constants {ωi ∈ Zp}i∈I such that (cid:80)
i-th row of the matrix A. According to the discussion in section 2.1, these

i∈I ωiAi = (1, 0, . . . , 0), where Ai is the

constants exist if the set S is an authorized set of the policy.

Then it calculates

B =

(cid:89)

i∈I

{e(C0, Ki,0)e(Cτ,1, Ki,1)e(Cτ,2, Ki,2)}ωi

where τ is the index of the attribute δ(i) in S (it depends on i). The algorithm

outputs m = C/B.

145

Correctness:
that (cid:80)

i∈I ωiλi = α. Therefore:

If the attribute set S of the ciphertext is authorized, we have

B =

(cid:89)

i∈I

e(g, g)sωiλie(g, w)stiωie(g, uδ(i)h)−rτ tiωie(g, uδ(i)h)rτ tiωie(g, w)−stiωi

= e(g, g)s (cid:80)

i∈I ωiλi = e(g, g)αs

6.1.2 Security Proof

We will prove the following theorem regarding the selective security of

our KP-ABE scheme:

Theorem 6.1. If the q-DPBDH1 assumption holds, then all PPT adversaries

with a challenge attribute set of size k, where k ≤ q, have a negligible advantage

in selectively breaking our scheme.

Proof. To prove the theorem we will assume that there exists a PPT attacker

A with a challenge attribute set that satisﬁes the restriction, which has a non

negligible advantage AdvA in selectively breaking our scheme. Using this at-

tacker we will build a PPT simulator B that attacks the q-DPBDH1 assumption

with a non negligible advantage.

Initialization: Initially, B receives the given terms from the assump-

tion and an attribute set S ∗ = {A∗

1, A∗

2, . . . , A∗

k} ⊆ U.

Setup: Now, the simulator B has to provide A the public parameters

of the system. In order to do that it implicitly sets the master secret key of the

146

scheme to be α = xy, where x, y are set in the assumption. Notice that this

way α is properly distributed. Then B picks the random exponents ˜u, ˜h R← Zp

and gives to A the following terms:

g = g
u = g ˜u · (cid:81)
i∈[k] gy/b2
e(g, g)α = e(gx, gy)

w = gx
i h = g˜h · (cid:81)

i∈[k] gxz/bi · (cid:81)

i∈[k]

(cid:16)

gy/b2

i

(cid:17)−A∗

i

Since x is information-theoretically hidden from A, because it is multiplied

by y in α, the term w is properly uniformly random in G. The terms u, h

are properly distributed due to ˜u, ˜h respectively. Notice that all terms can be

calculated by the simulator using suitable terms from the assumption and the

challenge set S ∗ given by A.

Query phases 1 and 2: The simulator has to produce secret keys

for policies requested by A, for which the set S ∗ is not authorized. In both

phases the treatment is the same. We describe here the way B works in order

to create a key for a policy (A, δ).

Since S ∗ is non authorized for (A, δ), there exists a vector (cid:126)w = (w1, w2,

. . ., wn)(cid:62) ∈ Zp

n such that w1 = 1 and (cid:104)Aτ , (cid:126)w(cid:105) = 0 for all τ ∈ [(cid:96)] such that

δ(τ ) ∈ S ∗ (c.f. section 2.1). The simulator calculates (cid:126)w using linear algebra.

The vector (cid:126)y that will be shared is implicitly

(cid:126)y = xy (cid:126)w + (0, ˜y2, ˜y3, . . . , ˜yn)(cid:62)

where ˜y2, ˜y3, . . . , ˜yn

R← Zp. This vector is properly distributed because its ﬁrst

component is xy = α and the remaining components are uniformly random in

147

Zp. Therefore for each row τ ∈ [(cid:96)] the share is

λτ = (cid:104)Aτ , (cid:126)y(cid:105) = xy(cid:104)Aτ , (cid:126)w(cid:105) + (cid:104)Aτ , (0, ˜y2, ˜y3, . . . , ˜yn)(cid:62)(cid:105) = xy(cid:104)Aτ , (cid:126)w(cid:105) + ˜λτ

As we mentioned above for each row τ for which δ(τ ) ∈ S ∗ it is true

that (cid:104)Aτ , (cid:126)w(cid:105) = 0. Therefore in this case λτ = ˜λτ = (cid:104)Aτ , (0, ˜y2, ˜y3, . . . , ˜yn)(cid:62)(cid:105);

hence its value is known to the simulator. In that case it picks tτ

R← Zp and

outputs the terms Kτ,0, Kτ,1, Kτ,2 as in the KeyGen algorithm.

On the other hand, for each row τ for which δ(τ ) /∈ S ∗ it picks ˜tτ

R← Zp

and sets implicitly

tτ = −y(cid:104)Aτ , (cid:126)w(cid:105) +

(cid:88)

i∈[k]

xzbi(cid:104)Aτ , (cid:126)w(cid:105)
δ(τ ) − A∗
i

+ ˜tτ

Since δ(τ ) /∈ S ∗ the above fractions are deﬁned and tτ is properly

distributed due to ˜tτ . The intuition behind this choice is that the y exponent

“raises” the power of w to the secret α = xy. However, this also results

to xyz/bi exponents from h. Thus, the cancellation is provided by the xzbi

exponents on the y/b2

i part. Now the simulator can compute the following

terms using the assumption:

Kτ,0 = gλτ wtτ

= gxy(cid:104)Aτ , (cid:126)w(cid:105)+˜λτ · g

−xy(cid:104)Aτ , (cid:126)w(cid:105)+(cid:80)

i∈[k]

x2zbi(cid:104)Aτ , (cid:126)w(cid:105)
δ(τ )−A∗
i

· w˜tτ

= g˜λτ ·

(cid:89)

(cid:16)

gx2zbi

(cid:17)(cid:104)Aτ , (cid:126)w(cid:105)/(δ(τ )−A∗
i )

· w˜tτ

i∈[n]

148

Kτ,1 = (uδ(τ )h)−tτ =


gδ(τ )˜u+˜h ·

=

(cid:89)

gxz/bi ·

i∈[k]
· (uδ(τ )h)−˜tτ
= gy(cid:104)Aτ , (cid:126)w(cid:105)(δ(τ )˜u+˜h) (cid:89)

i∈[k]

gy(δ(τ )−A∗

i )/b2

i

(cid:89)

i∈[k]

y(cid:104)Aτ , (cid:126)w(cid:105)−(cid:80)

i∈[k]

xzbi(cid:104)Aτ , (cid:126)w(cid:105)
δ(τ )−A∗
i





g−xzbi(δ(τ )˜u+˜h)(cid:104)Aτ , (cid:126)w(cid:105)/(δ(τ )−A∗
i )

(cid:89)

gxyz(cid:104)Aτ , (cid:126)w(cid:105)/bi (cid:89)

g−(xz)2bj (cid:104)Aτ , (cid:126)w(cid:105)/bi(δ(τ )−A∗
j )

i∈[k]
(cid:89)

gy2(cid:104)Aτ , (cid:126)w(cid:105)(δ(τ )−A∗

(i,j)∈[k,k]
i )/b2

i (cid:89)

g−xyz(cid:104)Aτ , (cid:126)w(cid:105)bj(δ(τ )−A∗

i )/b2

i (δ(τ )−A∗
j )

·

·

i∈[k]
· (uδ(τ )h)−˜tτ
= (gy)(cid:104)Aτ , (cid:126)w(cid:105)(δ(τ )˜u+˜h) (cid:89)

(i,j)∈[k,k]

(cid:0)gxzbi(cid:1)−(δ(τ )˜u+˜h)(cid:104)Aτ , (cid:126)w(cid:105)/(δ(τ )−A∗
i )

i∈[k]

g(xz)2bj /bi

(cid:17)−(cid:104)Aτ , (cid:126)w(cid:105)/(δ(τ )−A∗

j ) (cid:89)

(cid:16)

i )
(cid:17)(cid:104)Aτ , (cid:126)w(cid:105)(δ(τ )−A∗

gy2/b2

i

(cid:17)−(cid:104)Aτ , (cid:126)w(cid:105)(δ(τ )−A∗

i∈[k]
i )/(δ(τ )−A∗
j )

gxyzbj /b2

i

· (uδ(τ )h)−˜tτ

(cid:16)

(cid:16)

·

·

(cid:89)

(i,j)∈[k,k]

(cid:89)

(i,j)∈[k,k]
i(cid:54)=j

Kτ,2 = gtτ

= (gy)−(cid:104)Aτ , (cid:126)w(cid:105) ·

(cid:89)

i∈[k]

(cid:0)gxzbi(cid:1)(cid:104)Aτ , (cid:126)w(cid:105)/(δ(τ )−A∗
i )

· g˜tτ

Therefore B can reply to A’s query with the entire secret key SK =

((A, δ), {Kτ,0, Kτ,1, Kτ,2}τ ∈[(cid:96)]).

Challenge: The attacker will output a pair of messages (M0, M1)

of the same length.

In this phase the simulator ﬂips a random coin b R←

{0, 1} and sets implicitly s = z from the q-DPBDH1 assumption. Also, it sets

149

rτ = bτ for every level τ ∈ [k]. These parameters are properly distributed since

z, b1, . . . , bq are information-theoretically hidden from the attacker’s view. Now

the simulator can compute the following terms using the assumption:

C = Mb · T

C0 = gs = gz

Cτ,1 = grτ = gbτ

Cτ,2 = (uA∗

τ h)rτ · w−s

= gbτ (˜uA∗

τ +˜h) ·

(cid:89)

gxzbτ /bi (cid:89)

gybτ(A∗

k−A∗

i )/b2

i · g−xz

= (cid:0)gbτ (cid:1)˜uA∗

τ +˜h

i∈[k]
(cid:89)

·

i∈[k]
i(cid:54)=τ

i∈[k]

gxzbτ /bi (cid:89)

(cid:16)

gybτ /b2

i

(cid:17)A∗

τ −A∗
i

i∈[k]
i(cid:54)=τ

As one can see, the choice of rτ = bτ “raises” one of the xz/bi compo-

nents to xz and achieves the cancellation with w−s. The simulator hands over

the ciphertext CT =

(cid:16)

S ∗, C, C0, {Cτ,1, Cτ,2}τ ∈[k]

(cid:17)

to the attacker A.

Guess: After the query phase 2, where the simulator creates the secret

keys as described above, the attacker outputs a guess b(cid:48) for the challenge bit.

If b(cid:48) = b the simulator outputs 0, i.e.

it claims that the challenge term is

T = e(g, g)xyz. Otherwise, it outputs 1.

If T = e(g, g)xyz then A played the proper security game, because

C = Mb · T = Mb · e(g, g)αs. On the other hand, if T is a random term of GT

then all information about the message Mb is lost in the challenge ciphertext.

Therefore the advantage of A is exactly 0. As a result if A breaks the proper

security game with a non negligible advantage, then B has a non negligible

advantage in breaking the q-DPBDH1 assumption.

(cid:3)

150

6.2 A Large-Universe CP-ABE System

In this section we present our large universe CP-ABE construction from

[98]. The public parameters consist of the six group elements (g, u, h, w,

v, e(g, g)α), which intuitively are utilized in two separate “layers” to achieve

secure large universe CP-ABE. In the “attribute layer”, the u, h terms provide

a Boneh-Boyen-style [21] hash function (uAh), while in the “secret sharing

layer” the w term holds the secret randomness r during key generation and

the shares of the secret randomness s during encryption. The v term is used to

“bind” the two layers together. The g and e(g, g)α terms are used to introduce

the master secret key functionality and allow correct decryption.

We see here that the “layered” construction is the same as the KP-ABE

construction. However, we notice an extra term in binding the two main layers.

This is because the master secret key α is no longer split in shares during key

generation and is appearing as an exponent of the group generator g. Due to

the extra binding term we need the extra functionality in the more complex

assumption q-DPBDH2 provided by the powers of a.

6.2.1 Construction

Our scheme consists of the following four algorithms:

Setup(1λ) → (PP, MSK): The setup algorithm calls the group gener-

ator algorithm G(1λ) and gets the descriptions of the groups and the bilinear

mapping D = (p, G, GT , e), where p is the prime order of the groups G and

GT . The attribute universe is U = Zp.

151

Then the algorithm picks the random terms g, u, h, w, v R← G and α R←

Zp. It outputs

PP = (D, g, u, h, w, v, e(g, g)α)

MSK = (α)

KeyGen(MSK, S = {A1, A2, . . . , Ak} ⊆ Zp) → SK:

Initially, the key

generation algorithm picks k+1 random exponents r, r1, r2, . . . , rk

R← Zp. Then

it computes K0 = gαwr, K1 = gr, and for every τ ∈ [k]

Kτ,2 = grτ and Kτ,3 = (uAτ h)rτ v−r

The secret key output is SK = (S, K0, K1, {Kτ,2, Kτ,3}τ ∈[k]).

Encrypt(M ∈ GT , (A, δ)) → CT: The encryption algorithm takes the

plaintext message M and picks (cid:126)y = (s, y2, . . ., yn)(cid:62) R← Zn×1

p

. In the terminol-

ogy of section 2.1, s is the random secret to be shared among the shares. The

vector of the shares is

(cid:126)λ = (λ1, λ2, . . . , λ(cid:96))(cid:62) = M(cid:126)y

It then picks (cid:96) random exponents t1, t2, . . . , t(cid:96)

R← Zp and calculates

C = M · e(g, g)αs, C0 = gs, and for every τ ∈ [(cid:96)]

Cτ,1 = wλτ vtτ , Cτ,2 = (uδ(τ )h)−tτ and Cτ,3 = gtτ

The ciphertext output is CT = ((A, δ), C, C0, {Cτ,1, Cτ,2, Cτ,3}τ ∈[(cid:96)]).

Decrypt {SK, CT} → m: Firstly, the decryption algorithm calculates

the set of rows in A providing a share to attributes in S, i.e. I = {i : δ(i) ∈ S}.

152

Then it computes the constants {ωi ∈ Zp}i∈I such that (cid:80)
0), where Ai is the i-th row of the matrix A. According to the discussion in

i∈I ωiAi = (1, 0, . . .,

section 2.1, these constants exist if the set S is an authorized set of the policy.

Then it calculates

B =

(cid:81)

e(C0, K0)
i∈I {e(Ci,1, K1)e(Ci,2, Kτ,2)e(Ci,3, Kτ,3)}ωi

where τ is the index of the attribute δ(i) in S (it depends on i). The algorithm

outputs M = C/B.

Correctness:
that (cid:80)

i∈I ωiλi = s. Therefore:

If the attribute set S of the secret key is authorized, we have

B =

(cid:81)

e(g, g)αse(g, w)rs
i∈I e(g, w)rωiλie(g, v)rtiωie(g, uδ(i)h)−rτ tiωie(g, uδ(i)h)rτ tiωie(g, v)−rtiωi

=

e(g, g)αse(g, w)rs
e(g, w)r (cid:80)
i∈I ωiλi

= e(g, g)αs

6.2.2 Security Proof

We will prove the following theorem regarding the selective security of

our CP-ABE scheme:

Theorem 6.2. If the q-DPBDH2 assumption holds then all PPT adversaries

with a challenge matrix of size (cid:96)×n, where (cid:96), n ≤ q, have a negligible advantage

in selectively breaking our scheme.

153

Proof. To prove the theorem we will assume that there exists a PPT attacker A

with a challenge matrix that satisﬁes the restriction, which has a non negligible

advantage AdvA in selectively breaking our scheme. Using this attacker we will

build a PPT simulator B that attacks the q-DPBDH2 assumption with a non

negligible advantage.

Initialization: B receives the given terms from the assumption and a

challenge policy (A∗, δ∗) from A. We have that A∗ is an (cid:96) × n matrix, where

(cid:96), n ≤ q, and δ∗ : [(cid:96)] → Zp.

Setup: The simulator B has to provide A the public parameters of

the system.

In order to do that it implicitly sets the master secret key of

the scheme to be α = aq+1 + ˜α, where a, q are set in the assumption and

˜α R← Zp is a known to B random exponent. Notice that this way α is correctly

distributed and a is information-theoretically hidden from A. Then B picks

the random exponents ˜v, ˜u, ˜h R← Zp and using the assumption gives to A the

following public parameters:

g = g
v = g˜v · (cid:81)

(j,k)∈[(cid:96),n]

h = g˜h · (cid:81)

(j,k)∈[(cid:96),n]

(cid:16)

gak/bj
(cid:16)

gak/b2

j

(cid:17)A∗

j,k

(cid:17)−δ∗(j)A∗

j,k

w = ga
u = g ˜u · (cid:81)

(cid:16)

gak/b2

j

(cid:17)A∗

j,k

(j,k)∈[(cid:96),n]

e(g, g)α = e(ga, aaq ) · e(g, g) ˜α

Since a is information-theoretically hidden from A, the term w is properly

uniformly random in G. The terms v, u, h are properly distributed due to

˜v, ˜u, ˜h respectively. Notice that all terms can be calculated by the simulator

using suitable terms from the assumption and the challenge policy given by

154

A.

As one can see, the “attribute layer”, which consists of the terms u, h,

is made up of terms whose exponents have b2

i in the denominator, the “binder

term” v has bi, and the “secret sharing layer” w has only one power of a. This

scaling of the powers of bi will allow our simulator to properly simulate all

terms.

Query phases 1 and 2: Now the simulator has to produce secret

keys for non authorized sets of attributes requested by A. In both phases the

treatment is the same. We describe here the way B works in order to create a
key for an attribute set S = (cid:8)A1, A2, . . . , A|S|

(cid:9) received by A.

Since S is non authorized for (A∗, δ∗), there exists a vector (cid:126)w = (w1,

w2, . . ., wn)(cid:62) ∈ Zp

n such that w1 = −1 and (cid:104)A∗

i , (cid:126)w(cid:105) = 0 for all i ∈ I =

{i|i ∈ [(cid:96)] ∧ δ∗(i) ∈ S} (c.f.

section 2.1). The simulator calculates (cid:126)w using

linear algebra. Then it picks ˜r R← Zp and implicitly sets

r = ˜r + w1aq + w2aq−1 + . . . + wnaq+1−n = ˜r +

wiaq+1−i

(cid:88)

i∈[n]

This is properly distributed due to ˜r. Then using the suitable terms

from the assumption it calculates:

K0 = gαwr = gaq+1g ˜αga˜r (cid:89)

gwiaq+2−i = g ˜α (ga)˜r

K1 = gr = g ˜r (cid:89)

(cid:16)

gaq+1−i(cid:17)wi

i∈[n]

i∈[n]

(cid:16)

gaq+2−i(cid:17)wi

n
(cid:89)

i=2

155

Additionally, for all τ ∈ [|S|] it has to compute the terms Kτ,2 = grτ

and Kτ,3 = (uAτ h)rτ v−r. The common part v−r for these terms is the following:

v−r = v−˜r


g˜v (cid:89)

− (cid:80)



i∈[n] wiaq+1−i

gakA∗

j,k/bj



(j,k)∈[(cid:96),n]
(cid:16)

gaq+1−i(cid:17)−˜vwi

= v−˜r (cid:89)

i∈[n]

= v−˜r (cid:89)

(cid:16)

gaq+1−i(cid:17)−˜vwi

·

·

i∈[n]

(cid:124)

(cid:89)

g−wiA∗

j,kaq+1+k−i/bj

(i,j,k)∈[n,(cid:96),n]
(cid:89)

(cid:16)

(i,j,k)∈[n,(cid:96),n]
i(cid:54)=k
(cid:123)(cid:122)
Φ

gaq+1+k−i/bj

(cid:17)−wiA∗

j,k

(cid:125)

(cid:89)

·

g−wiA∗

j,iaq+1/bj

(cid:89)

= Φ ·

(i,j)∈[n,(cid:96)]
g−(cid:104) (cid:126)w,A∗

j (cid:105)aq+1/bj

= Φ ·

j∈[(cid:96)]
(cid:89)

j∈[(cid:96)]
δ∗(j) /∈S

g−(cid:104) (cid:126)w,A∗

j (cid:105)aq+1/bj

The Φ part can be calculated by the simulator using the assumption,

while the second part has to be canceled by the (uAτ h)rτ part. So for every

attribute Aτ ∈ S the simulator sets implicitly

rτ = ˜rτ + r ·

= ˜rτ + ˜r ·

(cid:88)

i(cid:48)∈[(cid:96)]
δ∗(i(cid:48)) /∈S

(cid:88)

i(cid:48)∈[(cid:96)]
δ∗(i(cid:48)) /∈S

bi(cid:48)
Aτ − δ∗(i(cid:48))

bi(cid:48)
Aτ − δ∗(i(cid:48))

+

wibi(cid:48)aq+1−i
Aτ − δ∗(i(cid:48))

(cid:88)

(i,i(cid:48))∈[n,(cid:96)]
δ∗(i(cid:48)) /∈S

156

Where ˜rτ

R← Zp and therefore rτ is properly distributed. The use of

the bi’s in the numerators of the fractions is explained by the “layer” intuition

presented before. Namely, these bi will cancel with the b2

i denominators in the

“attribute layer” and provide a cancellation for the unknown part of v−r.

Also, notice that rτ is well-deﬁned only for attributes in the speciﬁc

unauthorized set S or unrelated attributes (outside the policy), since the sum

is over the i(cid:48) such that δ∗(i(cid:48)) /∈ S. Therefore, for all Aτ ∈ S or Aτ /∈ δ∗([(cid:96)]), the

denominators Aτ − δ∗(i(cid:48)) are non zero. If the simulator tries to include more

attributes of the policy in the key (and possibly make a key for an authorized

set), he would have to divide by zero (c.f. Figure 6.1).

δ∗([(cid:96)])

S

Zp

Figure 6.1: The simulator can not create the components for attributes in the
gray area.

157

Therefore the ﬁrst part of Kτ,3 = (uAτ h)rτ v−r is:

(uAτ h)rτ =


g ˜uAτ +˜h (cid:89)

(j,k)∈[(cid:96),n]

˜r·(cid:80)



i(cid:48)∈[(cid:96)],δ∗(i(cid:48)) /∈S

bi(cid:48)
Aτ −δ∗(i(cid:48))

g(Aτ −δ∗(j))A∗

j,kak/b2
j




g ˜uAτ +˜h (cid:89)

·

(j,k)∈[(cid:96),n]

(cid:80)



(i,i(cid:48))∈[n,(cid:96)],δ∗(i(cid:48)) /∈S

wibi(cid:48) aq+1−i
Aτ −δ∗(i(cid:48))

g(Aτ −δ∗(j))A∗

j,kak/b2
j



· (uAτ h)˜rτ

= (Kτ,2/g ˜rτ )˜uAτ +˜h ·

(cid:89)

g ˜r(Aτ −δ∗(j))A∗

j,kbi(cid:48) ak/(Aτ −δ∗(i(cid:48)))b2
j

(i(cid:48),j,k)∈[(cid:96),(cid:96),n]
δ∗(i(cid:48)) /∈S

(cid:89)

·

g(Aτ −δ∗(j))wiA∗

j,kbi(cid:48) aq+1+k−i/(Aτ −δ∗(i(cid:48)))b2

j · (uAτ h)˜rτ

(i,i(cid:48),j,k)∈[n,(cid:96),(cid:96),n]
δ∗(i(cid:48)) /∈S
(cid:89)

= Ψ ·

g(Aτ −δ∗(j))wiA∗

j,ibj aq+1+i−i/(Aτ −δ∗(j))b2
j

(i,j)∈[n,(cid:96)]
δ∗(j) /∈S
(cid:89)

g(cid:104) (cid:126)w,A∗

j (cid:105)aq+1/bj

= Ψ ·

j∈[(cid:96)]
δ∗(j) /∈S

Where Ψ = (uAτ h)˜rτ · (Kτ,2/g ˜rτ )˜uAτ +˜h
(cid:89)

(cid:16)

gbi(cid:48) ak/b2

j

·

(cid:17)˜r(Aτ −δ∗(j))A∗

j,k/(Aτ −δ∗(i(cid:48)))

(i(cid:48),j,k)∈[(cid:96),(cid:96),n]
δ∗(i(cid:48)) /∈S

(cid:89)

·

(i,i(cid:48),j,k)∈[n,(cid:96),(cid:96),n]
δ∗(i(cid:48)) /∈S,(j(cid:54)=i(cid:48)∨i(cid:54)=k)

(cid:16)

gbi(cid:48) aq+1+k−i/b2

j

(cid:17)(Aτ −δ∗(j))wiA∗

j,k/(Aτ −δ∗(i(cid:48)))

and Kτ,2 = grτ = g ˜rτ ·

(cid:89)

(cid:0)gbi(cid:48) (cid:1)˜r/(Aτ −δ∗(i(cid:48)))

·

(cid:89)

(cid:16)

gbi(cid:48) aq+1−i(cid:17)wi/(Aτ −δ∗(i(cid:48)))

i(cid:48)∈[(cid:96)]
δ∗(i(cid:48)) /∈S

(i,i(cid:48))∈[n,(cid:96)]
δ∗(i(cid:48)) /∈S

The Ψ and Kτ,2 terms can be calculated using the suitable terms of our

158

assumption1. The second part of (uAτ h)rτ cancels exactly with the problematic

part of v−r. Therefore the simulator can calculate Kτ,2 and Kτ,3 for all Aτ ∈

S and hand over the secret key SK = (S, K0, K1, {Kτ,2, Kτ,3}τ ∈[|S|]) to the
attacker A.

Challenge: The attacker will output a pair of messages (M0, M1) of

the same length. In this phase the simulator ﬂips a random coin b R← {0, 1}

and constructs

C = Mb · T · e(g, gs) ˜α

and

C0 = gs

where T is the challenge term and gs the corresponding term of the

assumption.

The simulator sets implicitly (cid:126)y = (s, sa + ˜y2, sa2 + ˜y3, . . ., san−1 + ˜yn)(cid:62),

where ˜y2, ˜y3, . . ., ˜yn

R← Zp. We see that the secret s and the vector (cid:126)y are

properly distributed, since s was information theoretically hidden from A and

the ˜yi’s are picked uniformly at random. As a result, since (cid:126)λ = A∗(cid:126)y we have

that

λτ =

(cid:88)

i∈[n]

A∗

τ,isai−1 +

n
(cid:88)

i=2

A∗

τ,i ˜yi =

(cid:88)

i∈[n]

A∗

τ,isai−1 + ˜λτ

for each row τ ∈ [(cid:96)]. Notice that the terms ˜λτ = (cid:80)n

τ,i ˜yi are known
to the simulator. For each row the simulator B sets implicitly tτ = −sbτ . This

i=2 A∗

1Notice that for the products of Ψ we can have j = i(cid:48), but in that case the power of a is

diﬀerent than q + 1. So the simulator can use the gai/bj terms.

159

is properly distributed as well, because the bi’s are information theoretically

hidden from the attacker. Using the above, B calculates:

Cτ,1 = wλτ vtτ = w˜λτ ·

= w˜λτ · (cid:0)gsbτ (cid:1)−˜v

·

(cid:89)

i∈[n]
(cid:89)

i∈[n]

gA∗

τ,isai

· (cid:0)gsbτ (cid:1)−˜v

·

(cid:89)

g−A∗

j,kaksbτ /bj =

gA∗

τ,isai

·

(cid:89)

k∈[n]

(j,k)∈[(cid:96),n]
τ,kaksbτ /bτ ·

g−A∗

(cid:89)

g−A∗

j,kaksbτ /bj =

(j,k)∈[(cid:96),n]
j(cid:54)=τ

= w˜λτ · (cid:0)gsbτ (cid:1)−˜v

·

(cid:89)

(cid:16)

gsakbτ /bj

(cid:17)−A∗

j,k

(j,k)∈[(cid:96),n]
j(cid:54)=τ

Cτ,2 = (cid:0)uδ∗(τ )h(cid:1)tτ = (cid:0)gsbτ (cid:1)−(˜uδ∗(τ )+˜h)



·



(cid:89)

(j,k)∈[(cid:96),n]



−sbτ

g(δ∗(τ )−δ∗(j))A∗

j,kak/b2
j



= (cid:0)gsbτ (cid:1)−(˜uδ∗(τ )+˜h)

·

(cid:89)

(cid:16)

gsakbτ /b2

j

(cid:17)−(δ∗(τ )−δ∗(j))A∗

j,k

(j,k)∈[(cid:96),n]
j(cid:54)=τ

Cτ,3 = gtτ = (cid:0)gsbτ (cid:1)−1

Notice that by using tτ = −sbτ we “raised” the exponents of the

“binder” term v so that they cancel with the unknown powers of wλτ . There-

fore, the simulator hands over the ciphertext CT = ((A∗, δ∗), C, C0, {Cτ,1,

Cτ,2, Cτ,3}τ ∈[(cid:96)]) to the attacker A.

Guess: After the query phase 2, where the simulator creates the secret

keys as described above, the attacker outputs a guess b(cid:48) for the challenge bit.

If b(cid:48) = b the simulator outputs 0, i.e.

it claims that the challenge term is

T = e(g, g)saq+1. Otherwise, it outputs 1.

160

If T = e(g, g)saq+1 then A played the proper security game, because

C = Mb · T · e(g, gs) ˜α = Mb · e(g, g)αs. On the other hand, if T is a random

term of GT then all information about the message Mb is lost in the challenge

ciphertext. Therefore the advantage of A is exactly 0. As a result if A breaks

the proper security game with a non negligible advantage, then B has a non

negligible advantage in breaking the q-DPBDH2 assumption.

(cid:3)

6.3 A Large-Universe Multi-Authority CP-ABE Sys-

tem

Our scheme in [97] constitutes an augmented version of the Lewko-

Waters [73] CP-ABEconstruction and shares several of the existing techniques.

Namely in order to allow for multiple authorities and prevent collusion between

users’ keys it utilizes a hash function H that maps global identities to group

elements. This hash function is modeled as a Random Oracle in the security

proof. We combined this technique with the technique from [112] that used

a hash function F that hashes attributes to group elements; also modeled

as a Random Oracle. This way we achieved a large universe construction

and at the same time we overcome the restriction that each attribute is used

only once. This is because the policies are not any more controlled by the

authorities, but by the underlying attributes. And the Random Oracle usage

naturally overcomes the “one-time” restriction. Finally in order to “bound”

the diﬀerent ciphertext terms together we use two secret sharing vectors: one

that shares the secret z of the blinding factor and one that shares 0. In order

161

to decrypt someone has to use them both; therefore collusion on decryption

from diﬀerent users is prevented.

6.3.1 Construction

Our proposed scheme consists of the following ﬁve algorithms:

GlobalSetup(1λ) → GP: The global setup algorithm takes as input the

security parameter λ and chooses a bilinear group of prime order p ∈ Θ(2λ). It

also choses a function H mapping global identities GID to elements of G and

another function F mapping strings, interpreted as attributes, to elements of

G. Both of these functions will be modeled as random oracles in the security

proof.

We denote by UΘ the set of authorities and U the set of attributes.

We assume that each attribute belongs to only one authority and it is easy to

ﬁnd the corresponding authority. UΘ is of polynomial size, while U may be of

exponential size in the security parameter.

The algorithm outputs the global parameters GP = {p, G, H, F }.

AuthSetup(GP) → {PK, SK}: The authority setup algorithm chooses

two random exponents α, y ∈ Zp and publishes PK = {e(g, g)α, gy} as its

public key. It keeps SK = {α, y} as its secret key.

KeyGen(GID, θ, u, SK, GP) → {Kθ,u,GID, K(cid:48)

θ,u,GID}: The key genera-

tion algorithm takes as input the user’s global identiﬁer GID, the identiﬁer θ

of the authority, the attribute u to create a key for as well as the authority’s

162

secret key and the global parameters.

The algorithm ﬁrst chooses a fresh random t R← Zp and it computes:

Kθ,u,GID = gαθH(GID)yθF (u)t, K(cid:48)

θ,u,GID = gt

Encrypt(M, (A, ρ, δ), GP, {PK}) → CT: The encryption algorithm

takes in a message M , an (cid:96) × n access matrix A with ρ mapping its rows

to authorities and δ mapping rows to attributes for each authority. The al-

gorithm also takes in global parameters, and the public keys of the relevant

authorities. We use the notation (e(g, g)αθ, gyθ) to refer to the public key of

authority θ.

The algorithm ﬁrst chooses a random z ∈ Zp and a random vector
, where (cid:126)Ax

p with z as its ﬁrst entry. We let λx denote the share

(cid:68) (cid:126)Ax, (cid:126)v

(cid:69)

(cid:126)v ∈ Zn

is row x of A. It also chooses a random vector (cid:126)w ∈ Zn

p with 0 as its ﬁrst entry.

We let ωx denote the share

(cid:68) (cid:126)Ax, (cid:126)w

(cid:69)

.

For each row x of A, it chooses a random tx ∈ Zp. The ciphertext is

computed as:

C0 = M e(g, g)s

{C1,x = e(g, g)λxe(g, g)αρ(x)tx, C2,x = g−tx,

C3,x = gyρ(x)txgωx, C4,x = F (δ(x))tx}x∈[(cid:96)]

Decrypt(CT, {Kθ,u,GID}, GP) → M : We assume the ciphertext is en-

crypted under an access matrix (A, ρ, δ). To decrypt, the decryptor ﬁrst com-

163

putes H(GID). If the decryptor has the secret keys {Kρ(x),δ(x),GID} for a subset
of rows (cid:126)Ax of A such that (1, 0, . . . , 0) is in the span of these rows, then the

decryptor proceeds as follows:

For each such x, the decryptor computes:

C1,x · e(Kρ(x),δ(x),GID, C2,x) · e(H(GID), C3,x) · e(K(cid:48)

ρ(x),δ(x),GID, C4,x)

= e(g, g)λxe(H(GID), g)ωx

The decryptor then chooses constants cx ∈ Zp such that (cid:80)

x cx

(cid:126)Ax =

(1, 0, . . . , 0) and computes:

(cid:0)e(g, g)λxe(H(GID), g)ωx(cid:1)cx = e(g, g)z

(cid:89)

x

We recall that λx =

(cid:68) (cid:126)Ax, (cid:126)v

(cid:69)

and ωx =

(cid:68) (cid:126)Ax, (cid:126)w

(cid:69)

, where (cid:104)(1, 0, . . . , 0), (cid:126)v(cid:105) = s

and (cid:104) (cid:126)w, (1, 0, . . . , 0)(cid:105) = 0. The message can then be obtained as:

M = C0/e(g, g)z

Remark 6.3. Notice that for the users’ secret keys and the ciphertexts a re-

randomizing technique is applicable using only the public parameters. Namely,

if someone has a key (Kθ,u,GID, K(cid:48)

θ, u) by picking t(cid:48) R← Zp and constructing (Kθ,u,GIDF (u)t(cid:48), K(cid:48)

θ,u,GID), he can acquire a new key for (GID,
θ,u,GIDgt(cid:48)). For the

ciphertext the re-randomization can be done by picking new random vectors

(cid:126)v(cid:48), (cid:126)w(cid:48) with the ﬁrst element 0 and new t(cid:48)
x

R← Zp. Then the re-randomized terms

164

for row x are

(C1,xe(g, g)(cid:104) (cid:126)Ax,(cid:126)v(cid:48)(cid:105)e(g, g)αρ(x)t(cid:48)

x, C2,xg−t(cid:48)

x, C3,xgyρ(x)t(cid:48)

xg(cid:104) (cid:126)Ax, (cid:126)w(cid:48)(cid:105), C4,xF (δ(x))tx)

We will use these re-randomizing techniques in our security reduction to pro-

vide properly distributed components.

6.3.2 Security Proof

In our security proof we combined several techniques, which we think

might be of independent interest in the study of CP-ABE systems. The ﬁrst

technique allows the simulator of our reduction to isolate an unauthorized set of

rows and essentially ignore it for the remaining of the security reduction. It can

ignore the contributions of these rows even in the construction of the challenge

ciphertext.

In our case the simulator does that for the corrupt authorities,

which are controlled by the adversary. The claim that makes this technique

possible is shown below and the proof is in appendix B. The claim allows the

simulator to “zero-out” a subset of columns for the unauthorized set.

Claim 6.4. Let A ∈ Z(cid:96)×n

p

be the secret sharing matrix of a linear secret sharing

scheme for an access policy A and let C ⊆ [(cid:96)] be a non-authorized set of rows.

Let c ∈ N be the dimension of the subspace spanned by the rows of C.

Then the distribution of the shares {λx}x∈[(cid:96)] sharing the secret z ∈

Zp generated with the matrix A is the same as the distribution of the shares
x}x∈[(cid:96)] sharing the secret z ∈ Zp generated with some matrix A(cid:48), where

{λ(cid:48)

A(cid:48)

x,j = 0 for x ∈ C and j ∈ [n − c] (see ﬁgure 6.2).

165

Moreover A(cid:48) is computable from A in polynomial time.

Another technique utilized in the security proof is the “splitting” of the

unknown parameters to two diﬀerent vectors. Namely the secret sharing vector

(cid:126)v will hold the secret saq+1 on only the ﬁrst position and the zero sharing vector

(cid:126)w will hold the unknown terms saq, saq−1, . . . , sa2 on all positions but the ﬁrst.

During the generation of the secret keys these terms are “recombined” to give

a full series of q terms that are canceled by the attribute term.

Our main theorem is the following:

Theorem 6.5. If the q-DPBDHE assumption holds, then all PPT adversaries

with a challenge matrix of size at most q × q have a negligible advantage in

statically breaking our scheme in the Random Oracle Model.

Proof.

In order to prove the theorem we assume that there exists a PPT

adversary Adv that breaks the scheme with more than negligible advantage

and we show how to construct a PPT algorithm B that simulates the static

security game with Adv and breaks the q-DPBDHE assumption. Our simulator

works as follows:

Global Parameters:

Initially, it gets (D, T ) from its q-DPBDHE

challenger and sends the public parameters GP = (G, p, g) to Adv. The two

random oracles H, F will be programmed by the simulator.

Static security: According to the static security game, the attacker

Adv outputs a set of corrupt authorities CΘ ⊆ UΘ. It also outputs the sequence

166

A =










A1,1 A1,2
A2,1 A2,2
A3,1 A3,2
...
...
A(cid:96),1 A(cid:96),2










. . . A1,n
. . . A2,n
. . . A3,n
...
. . .
. . . A(cid:96),n

(cid:32) A(cid:48) =










0
A(cid:48)
2,1
0
...
A(cid:48)

(cid:96),1

. . .
. . . A(cid:48)
. . .
. . .
. . . A(cid:48)

A(cid:48)
0
2,n−c A(cid:48)
A(cid:48)
0
...
1,n−c A(cid:48)

1,n−c+1

2,n−c+1

3,n−c+1

...

1,n−c+1










1,n

2,n

3,n

. . . A(cid:48)
. . . A(cid:48)
. . . A(cid:48)
...
. . .
. . . A(cid:48)

(cid:96),n

Figure 6.2: Transformation of the policy matrix A to be used by the simulator.
Rows that belong to corrupted authorities are highlighted.

Q = {(GIDi, Si)}m

i=1 of the secret key queries, where Si ⊆ (UΘ \ CΘ) × U, and

sends two messages (M0, M1) ∈ G2

T with a challenge policy (A, ρ, δ), where

A ∈ Z(cid:96)×n

p

, ρ : [(cid:96)] → UΘ, and δ : [(cid:96)] → U.

Since we are in the Random Oracle Model, the attacker also outputs

a sequence LID of global identities for the H oracle queries and a sequence

L ⊆ U of attributes for the F oracle queries. W.l.o.g. we assume that all global

ID’s and all attributes present in Q are queried on their respective oracle.

In order to proceed, the simulator substitutes the secret sharing matrix

A with the matrix A(cid:48) from 6.4. After B calculates the matrix A(cid:48) (shown

in ﬁgure 6.2) where C = CΘ it proceeds to compute all the inputs to Adv.

According to the above claim, if B uses A(cid:48) instead of A in the simulation the

view of Adv in this game is information-theoretically the same as if it used the

given matrix A. In the remaining of the proof, we use n(cid:48) = n − c.

Authority Public Keys: The simulator has to provide the public

keys of all non-corrupted authorities. To do that it considers two cases:

167

If the authority in question, θ, is not in the challenge policy, i.e. θ /∈

ρ[(cid:96)] ∪ CΘ, the simulator B picks αθ, yθ

R← Zp itself and outputs the public key

(e(g, g)αθ, gyθ)

For each authority θ ∈ ρ[(cid:96)] \ CΘ, let X = {x|ρ(x) = θ} ⊆ [(cid:96)]. This is

the set of rows in the challenge policy that belong to authority θ. Then the

simulator B picks ˜αθ, ˜yθ

R← Zp and sets implicitly

αθ = ˜αθ +

(cid:88)

x∈X

bxaq+1A(cid:48)

x,1 and yθ = ˜yθ +

(cid:88)

n(cid:48)
(cid:88)

x∈X

j=2

bxaq+2−jA(cid:48)

x,j

It outputs the public key

(e(g, g)αθ, gyθ) =

(cid:32)

e(g, g) ˜αθ (cid:89)

e(gbxa, gaq )A(cid:48)

x,1, g ˜yθ (cid:89)

n(cid:48)
(cid:89)

(cid:16)

gbxaq+2−j (cid:17)A(cid:48)

x,j

(cid:33)

x∈X

x∈X

j=2

Since n(cid:48) = n − c ≤ q and (cid:96) ≤ q, the simulator can compute all these

terms using suitable terms of the assumption. Also due to ˜αθ ˜yθ these terms

are properly distributed.

H-Oracle Queries:

If the queried global identity GID is in LID but

not in {GIDi}i∈[m], then the simulator outputs a random element of G for

H(GID). These elements are not going to be used anywhere else.

If the queried global identity is equal to GIDi for some i and there is

no row x such that (ρ(x), δ(x)) ∈ Si (i.e.
shares), then the simulator picks ˜hi

R← Zp and outputs

if this user is not entitled to any

H(GIDi) = g˜hi · ga · ga2 · · · · · gan(cid:48)−1 = g˜hi

n(cid:48)
(cid:89)

k=2

gak−1

168

Otherwise, we should consider the case where for some rows X (cid:48) ⊆ [(cid:96)] it

is true that (ρ(x), δ(x)) ∈ Si. According to our restriction we know that the

set of these rows together with the set of the rows that belong to corrupted

authorities is non-authorized. This means that there exists a vector (cid:126)di ∈ Zn

p

such that the ﬁrst element is di,1 = 1 and the inner product of it with any of

the aforementioned rows is equal to zero.

Additionally, according to the construction of A(cid:48) we know that the set of

the corrupted rows spans the entire subspace of dimension c. That means the

vector (cid:126)di is orthogonal to any of the vectors (

n(cid:48)
(cid:122) (cid:125)(cid:124) (cid:123)
0, . . . , 0,

c
(cid:125)(cid:124)

(cid:122)
0, . . . , 0, 1, 0, . . . , 0) ∈ Zn
p .

(cid:123)

These are the vectors with exactly one “1” in one of the last c positions. This

implies that di,j = 0 for n − c + 1 ≤ j ≤ n. Hence
restrict the row (cid:126)A(cid:48)

= 0 even if we
x and the vector (cid:126)di to the ﬁrst n(cid:48) = n − c positions. We will

(cid:68) (cid:126)A(cid:48)

x, (cid:126)di

(cid:69)

denote this inner product by

(cid:68) (cid:126)A(cid:48)

x, (cid:126)di

(cid:69)

.

In this case the simulator picks ˜hi

R← Zp and outputs

H(GIDi) = g˜hi · (ga)di,2 · (ga2)di,3 · · · · · (gan(cid:48)−1)di,n(cid:48) = g˜hi

(cid:16)

gak−1(cid:17)di,k

n(cid:48)
(cid:89)

k=2

F -Oracle Queries: Let θ be the authority of the queried attribute

u. Then if θ /∈ ρ[(cid:96)] or θ ∈ CΘ, the simulator outputs a random element of G

for F (u) and stores the value so that he might reuse it in a secret key query.

If θ ∈ ρ[(cid:96)], let X = {x|ρ(x) = θ} ⊆ [(cid:96)]. Then if u /∈ δ[(cid:96)] (i.e. the

attribute is not used at the challenge policy), the simulator picks ˜fu

R← Zp and

169

outputs

F (u) = g ˜fug

(cid:80)

x∈X

(cid:80)

j∈[n(cid:48)] bxaq+1−j A(cid:48)

x,j = ˜fu

(cid:89)

(cid:89)

(cid:16)

gbxaq+1−j (cid:17)A(cid:48)

x,j

x∈X

j∈[n(cid:48)]

Otherwise, i.e. u ∈ δ[(cid:96)], let X (cid:48)(cid:48) = X\{x|δ(x) = u}. Therefore, X (cid:48)(cid:48) is the

set of rows that belong to authority θ but do not have u as the corresponding

attribute. Then the simulator picks ˜fu

R← Zp and outputs

F (u) = g ˜fug

(cid:80)

x∈X(cid:48)(cid:48)

(cid:80)

j∈[n(cid:48)] bxaq+1−j A(cid:48)

x,j = g ˜fu (cid:89)

(cid:89)

gbxaq+1−j (cid:17)A(cid:48)
(cid:16)

x,j

x∈X (cid:48)(cid:48)

j∈[n(cid:48)]

Secret Keys: Consider the query (GIDi, Si) where Si ⊆ UΘ × U.

First, consider the case where there is no row x such that (ρ(x), δ(x)) ∈

Si. Then according to the above H(GIDi) = g˜hig(cid:80)n

k=2 ak−1. We have to con-

sider two cases for each element (θ, u) of Si:

• θ /∈ ρ[(cid:96)]: Here the simulator knows αθ and yθ. Therefore it picks t R← Zp

and outputs

Kθ,u,GIDi = gαθH(GIDi)yθF (u)t and K (cid:48)

θ,u,GIDi

= gt

• θ ∈ ρ[(cid:96)]: Here we know that there is no row (θ, u) in the policy. Therefore

we have that u /∈ δ[(cid:96)] (remember that each attribute belongs to exactly

(cid:80)

j∈[n(cid:48)] bxaq+1−j A(cid:48)

x,j .

In this case

one authority); hence F (u) = g ˜fug

(cid:80)

x∈X

170

the simulator sets implicitly t = − (cid:80)

k∈[n(cid:48)] ak and computes the key

Kθ,u,GIDi = gαθH(GIDi)yθF (u)t

(cid:80)

= g

x∈X bxaq+1A(cid:48)

x,1g

(cid:80)

x∈X

(cid:80)n(cid:48)

j=2

(cid:80)n(cid:48)

k=2 bxaq+1+k−j A(cid:48)

x,j

· g− (cid:80)

x∈X

(cid:80)

j∈[n(cid:48)]

(cid:80)

k∈[n(cid:48)] bxaq+1+k−j A(cid:48)

x,j

· g ˜αθH(GIDi)˜yθ (gyθ)
(cid:80)n(cid:48)

j=2 bxaq+2−j A(cid:48)

x∈X

= g− (cid:80)

· g ˜αθH(GIDi)˜yθ (gyθ)

= g ˜αθH(GIDi)˜yθ (gyθ)

˜hi (cid:0)gt(cid:1) ˜fu

x,j g− (cid:80)
˜hi (cid:0)gt(cid:1) ˜fu
˜hi (cid:0)gt(cid:1) ˜fu

(cid:80)n(cid:48)

k=2 bxaq+kAx,1

x∈X

n(cid:48)
(cid:89)

(cid:16)

(cid:89)

·

gbxaq+2−j (cid:17)−A(cid:48)

x,j

·

n(cid:48)
(cid:89)

(cid:16)

(cid:89)

gbxaq+k(cid:17)−A(cid:48)

x,1

x∈X
= gt =

j=2
(cid:89)

(gak)−1

K (cid:48)

θ,u,GIDi

k∈[n(cid:48)]

x∈X

k=2

Finally it re-randomizes this key on t using the public parameters and

outputs the re-randomized key.

If there is a row x such that (ρ(x), δ(x)) ∈ Si, then H(GIDi) =

g˜hig(cid:80)n

k=2 ak−1di,k. We consider the following cases for each element (θ, u) of

Si:

• θ /∈ ρ[(cid:96)]: Here the simulator knows αθ and yθ. Therefore it picks t R← Zp

and outputs

Kθ,u,GIDi = gαθH(GIDi)yθF (u)t and K (cid:48)

θ,u,GIDi

= gt

171

• θ ∈ ρ[(cid:96)] and u /∈ δ[(cid:96)]: As before F (u) = g ˜fug

(cid:80)

x∈X

(cid:80)

j∈[n(cid:48)] bxaq+1−j A(cid:48)

x,j . The

simulator sets implicitly t = − (cid:80)

k∈[n(cid:48)] akdi,k and outputs

Kθ,u,GIDi = gαθH(GIDi)yθF (u)t

(cid:80)

= g

x∈X bxaq+1A(cid:48)

x,1g

(cid:80)

x∈X

(cid:80)n(cid:48)

j=2

(cid:80)n(cid:48)

k=2 bxaq+1+k−j A(cid:48)

x,j di,k

· g− (cid:80)

(cid:80)

j∈[n(cid:48)]

(cid:80)

x∈X

k∈[n(cid:48)] bxaq+1+k−j A(cid:48)

x,j di,k

· g ˜αθH(GIDi)˜yθ (gyθ)
(cid:80)n(cid:48)

j=2 bxaq+2−j A(cid:48)

x∈X

= g− (cid:80)

· g ˜αθH(GIDi)˜yθ (gyθ)
gbxaq+2−j (cid:17)−A(cid:48)

n(cid:48)
(cid:89)

(cid:89)

(cid:16)

x,j

=

˜hi (cid:0)gt(cid:1) ˜fu

x,j di,1g− (cid:80)
˜hi (cid:0)gt(cid:1) ˜fu

(cid:80)n(cid:48)

k=2 bxaq+kA(cid:48)

x,1di,k

x∈X

n(cid:48)
(cid:89)

(cid:16)

(cid:89)

·

gbxaq+k(cid:17)−A(cid:48)

x,1di,k

x∈X

j=2

x∈X

k=2

· g ˜αθH(GIDi)˜yθ (gyθ)

˜hi (cid:0)gt(cid:1) ˜fu

K (cid:48)

θ,u,GIDi

= gt =

(gak)−di,k

(cid:89)

k∈[n(cid:48)]

As before it re-randomizes this key on t using the public parameters and

outputs the re-randomized key.

• θ ∈ ρ[(cid:96)] and u ∈ δ[(cid:96)]: In this case we have

F (u) = g ˜fug

(cid:80)

x∈X(cid:48)(cid:48)

(cid:80)

j∈[n(cid:48)] bxaq+1−j A(cid:48)

x,j (with X (cid:48)(cid:48))

172

The simulator sets implicitly t = − (cid:80)

k∈[n(cid:48)] akdi,k and outputs

Kθ,u,GIDi = gαθH(GIDi)yθF (u)t

(cid:80)

= g

x∈X bxaq+1A(cid:48)

x,1g

(cid:80)

x∈X

(cid:80)n(cid:48)

j=2

(cid:80)n(cid:48)

k=2 bxaq+1+k−j A(cid:48)

x,j di,k

· g− (cid:80)

x∈X(cid:48)(cid:48)

(cid:80)

j∈[n(cid:48)]

(cid:80)

k∈[n(cid:48)] bxaq+1+k−j A(cid:48)

x,j di,k

· g ˜αθH(GIDi)˜yθ (gyθ)

˜hi (cid:0)gt(cid:1) ˜fu

(cid:80)

= g

x∈X\X(cid:48)(cid:48) bxaq+1(cid:104) (cid:126)A(cid:48)

x, (cid:126)di(cid:105)g

(cid:80)

x∈X\X(cid:48)(cid:48)

(cid:80)n(cid:48),n(cid:48)

j=2,k=2
j(cid:54)=k

bxaq+1+k−j A(cid:48)

x,j di,k

· g− (cid:80)

x∈X

(cid:80)n(cid:48)

j=2 bxaq+2−j A(cid:48)

(cid:80)n(cid:48)

k=2 bxaq+kA(cid:48)

x,1di,k

x∈X

x,j di,1g− (cid:80)
˜hi (cid:0)gt(cid:1) ˜fu

· g ˜αθH(GIDi)˜yθ (gyθ)
n(cid:48),n(cid:48)
(cid:89)

(cid:89)

(cid:16)

=

gbxaq+1+k−j (cid:17)A(cid:48)

x,j di,k

n(cid:48)
(cid:89)

(cid:16)

(cid:89)

·

gbxaq+2−j (cid:17)−A(cid:48)

x,j

x∈X

j=2

x∈X\X (cid:48)(cid:48)

j=2,k=2
j(cid:54)=k

n(cid:48)
(cid:89)

(cid:16)

(cid:89)

·

gbxaq+k(cid:17)−A(cid:48)

x,1di,k

k=2

x∈X
· g ˜αθH(GIDi)˜yθ (gyθ)

˜hi (cid:0)gt(cid:1) ˜fu

K (cid:48)

θ,u,GIDi

= gt =

(gak)−di,k

(cid:89)

k∈[n(cid:48)]

As before it re-randomizes this key on t using the public parameters

and outputs the re-randomized key. Notice that X \ X (cid:48)(cid:48) contains rows

that map to (θ, u) in the challenge policy. Therefore, according to our

discussion in the creation of the secret keys

(cid:68) (cid:126)Ax, (cid:126)di

(cid:69)

= 0.

Challenge Ciphertext: The ﬁrst part of the ciphertext is calculated

as C0 = Mb · T , where b R← {0, 1} is a random coin and T is the challenge term.

Thus the simulator B implicitly set z = saq+1.

173

The simulator also sets implicitly

(cid:126)v = (cid:0)saq+1, 0, . . . , 0(cid:1) ∈ Zn

p and (cid:126)w =






n(cid:48)
(cid:125)(cid:124)

(cid:122)
0, saq, . . . , saq−n(cid:48)+2, 0, . . . , 0

(cid:123)


 ∈ Zn


p

Therefore for a row x∗ ∈ [(cid:96)] that belongs to a corrupted authority we

have that λx∗ = 0 and ωx∗ = 0, due to the fact that these rows have all “0”s

in the ﬁrst n(cid:48) columns. Thus for these rows the simulator picks tx∗

R← Zp and

using the public key {e(g, g)αθ, gyθ} of the corrupted authority it computes:

C1,x∗ = e(g, g)λx∗ e(g, g)αρ(x∗)tx∗ = (e(g, g)αρ(x∗))tx∗

C2,x∗ = g−tx∗

C3,x∗ = gyρ(x∗)tx∗ gωx∗ = (gyρ(x∗))tx∗

C4,x∗ = F (δ(x∗))tx∗

On the other hand for a row x∗ that does not belong to corrupted

authorities, we have that λx∗ = saq+1 · A(cid:48)

j=2 saq+2−jA(cid:48)
each one of these rows B sets implicitly tx∗ = −s/bx∗ and computes:

x∗,1 and ωx∗ = (cid:80)n(cid:48)

x∗,j. For

C1,x∗ = e(g, g)λx∗ e(g, g)αρ(x∗)tx∗ = e(g, g)saq+1A(cid:48)

x∗,1e(g, g)− (cid:80)

x∈X sbxaq+1A(cid:48)

x∗,1/bx∗

(cid:89)

=

e(g, gsbxaq+1/bx∗ )−A(cid:48)

x∗,1

x∈X\{x∗}
C2,x∗ = g−tx∗ = gs/bx∗

174

C3,x∗ = gyρ(x∗)tx∗ gωx∗ = g− (cid:80)

x∈X

(cid:80)n(cid:48)

j=2 sbxaq+2−j A(cid:48)

x∗,j /bx∗ g

(cid:80)n(cid:48)

j=2 saq+2−j A(cid:48)

x∗,j

(cid:89)

n(cid:48)
(cid:89)

(cid:16)

gsbxaq+2−j /bx∗ (cid:17)−A(cid:48)

x∗,j

=

x∈X\{x∗}

j=2

C4,x∗ = F (δ(x∗))tx∗ = g− (cid:80)
(cid:89)

(cid:89)

(cid:16)

=

gsbxaq+1−j /bx∗ (cid:17)−A(cid:48)

x∗,j

(cid:80)

x∈X(cid:48)(cid:48)

j∈[n(cid:48)] sbxaq+1−j A(cid:48)

x∗,j /bx∗

x∈X (cid:48)(cid:48)

j∈[n(cid:48)]

Notice that x∗ /∈ X (cid:48)(cid:48). Therefore the simulator can compute C4,x∗.

Finally the simulator re-randomizes the ciphertext on the vectors (cid:126)v and (cid:126)w and

on the exponents t using the public parameters.

Guess:

If the attacker Adv correctly guessed the bit b, then the

simulator B outputs that the challenge term was e(g, g)saq+1. That is because

in this case it simulated the static security game perfectly.

If the attacker

did not guess the bit correctly, the simulator answer that T was a random

group element. In this case the simulator produced an encryption of a random

message. Therefore, if Adv is successful with more than negligible advantage,

so is B.

(cid:3)

175

CHAPTER 7

Implementations and Benchmarks

7.1 Charm Framework

We implemented our scheme in Charm [2]; a framework developed to

facilitate the rapid prototyping of cryptographic schemes and protocols.

It

is based on the Python language which allows the programmer to write code

similar to the theoretical descriptions. However, the routines that implement

the dominant group operations use the PBC library [76] (written natively in C)

and the time overhead imposed by the use of Python is usually less than 1%.

Charm also provides routines for applying and using LSSS schemes needed for

Attribute-Based systems. For more information on Charm we refer the reader

to [2, 32].

We tested several ABE constructions on all elliptic curve bilinear groups

provided by Charm, i.e. three super-singular symmetric EC groups and two

“MNT” [79] asymmetric EC groups. In Table 7.1 we present the approximate

176

security level each group provides with respect to the discrete log problem.

Although this does not necessarily translates to the security level of our as-

sumption (or the various assumptions of the other ABE schemes), it provides

an intuitive comparison between the security levels of the diﬀerent instanti-

ations. For more information on the security of discrete log and of q-type

assumptions we refer the reader to [48, 67, 83, 91].

Curve
SS512
SS1024
MNT159
MNT201
MNT224

Security Level (Bits)
80
112
70
90
100

Table 7.1: Approximate security levels in bits of the ECC groups supported
by the Charm framework. “SS” are super singular curves (symmetric bilinear
groups), while “MNT” are the Miyaji, Nakabayashi, Takano curves (asymmet-
ric bilinear groups). The number after the type of the curve denotes the size
of the base ﬁeld in bits.

7.2

Implementation Details

All Charm routines use formally asymmetric groups (although the un-

derlining groups might be symmetric) and therefore we translated our schemes

to the asymmetric setting. Namely, we have three groups G1, G2 and GT and

the pairing e is a function from G1 × G2 to GT . We note here that we tried

to implement our algorithms so that more operations are executed in the G1

group than in the G2 and that encryption consists mainly of operations in G1,

compared to key generation. The reason is that the time taken to execute

177

them in the G1 group is considerably smaller than G2 in speciﬁc asymmetric

groups such as the “MNT” groups.

The source code of our implementations can be found in [106]. All

our benchmarks were executed on a dual core Intel R(cid:13) Xeon R(cid:13) CPU W3503

@2.40GHz with 2.0GB RAM running Ubuntu R10.04 and Python3.2.3.

7.3 Benchmarks KP-ABE and CP-ABE

We compare our single-authority large universe constructions of Chap.

6 with the three known unbounded constructions on prime order groups. In

Table 7.2 we present time benchmarks in diﬀerent elliptic curve groups for

some sample policies (≈ size 4 attributes). Asymptotic results on the group

exponentiations are shown in Sec. 7.4.

Regarding the comparison between our schemes and prior works, we

notice the big gap between the timings of our constructions and prior ones.

This is due to the fact that dual vector spaces of high dimension (≈ 10 - 14)

are utilized, which increase the number of group operations by big factors. We

remind the reader that the OT schemes are fully secure, while the RW and

LW selectively secure.

Regarding the practicality, in general, of both our schemes we notice

that the KeyGen, Encrypt, and Decrypt times of our algorithms are relatively

small. They are all under 100ms, with the exception of the super singular 1024-

bit curve. Even for this curve the times for each algorithm are under the 700

178

msec mark. Although one would expect that as the policies and the attributes

sets grow bigger these times will increase, the additional overhead will grow

only linearly. Thus we believe that the two constructions constitute the most

practical implementations of large universe ABE, secure in the standard model.

7.4 Group Operations (Asymptotic) for KP-ABE and

CP-ABE

In Table 7.3, we demonstrate the asymptotic growth of the algorithms

of the schemes implemented. For the KP-ABE setting the number of group

operations during the key generation, encryption, and decryption calls depends

linearly on the number of rows in the policy, on the size of the attribute set

and the number of rows that are used during decryption, respectively. In the

CP-ABE setting the key generation time grows linearly with the size of the

attribute set and the encryption time with the number of rows in the policy.

Some constant factors might not correspond exactly to the factors that can be

derived from schemes in Sec. 6.2 and App. 6.1, because certain optimizations

have been applied so that common parts are only computed once (see the

source code in [106] for more details).

7.5 Benchmarks MA-CP-ABE

Regarding the comparisons of our MA-CP-ABE scheme to existing

schemes, there are three other schemes that provided expressive policies in

the multi-authority setting: the CP-ABE scheme of Lewko-Waters [73], the

179

Curve

Type

“SS512”

“SS1024”

“MNT159”

“MNT201”

“MNT224”

KP-ABE

CP-ABE

KP-ABE

CP-ABE

KP-ABE

CP-ABE

KP-ABE

CP-ABE

KP-ABE

CP-ABE

Scheme
RW [6.1]
LW [70]
OT [87]
RW [6.2]
OT [87]
RW [6.1]
LW [70]
OT [87]
RW [6.2]
OT [87]
RW [6.1]
LW [70]
OT [87]
RW [6.2]
OT [87]
RW [6.1]
LW [70]
OT [87]
RW [6.2]
OT [87]
RW [6.1]
LW [70]
OT [87]
RW [6.2]
OT [87]

Setup KeyGen Encrypt Decrypt
14.7
44.7
65.6
16.6
66.0
325.3
1098.8
1735.7
374.4
1740.4
36.4
125.2
178.4
41.5
183.5
49.7
173.6
251.5
57.4
251.8
60.9
215.6
309.8
74.4
310.7

49.1
642.3
924.4
32.9
922.9
626.3
9283.8
13389.3
431.0
13393.2
48.1
1666.3
2435.1
43.8
2396.2
59.2
2301.1
3338.3
58.7
3328.7
73.4
2896.0
4156.3
73.2
4140.0

30.7
483.4
933.5
52.0
938.5
396.8
6978.3
13582.0
669.3
13598.7
44.3
168.9
320.6
53.5
326.7
60.2
237.8
453.3
71.9
463.3
74.2
302.1
572.4
88.2
584.5

19.1
447.2
673.7
25.0
678.0
71.5
5553.3
7904.3
110.8
7898.9
21.1
692.2
930.7
23.5
929.9
28.4
929.8
1237.1
31.3
1235.1
34.2
1150.9
1514.9
37.9
1511.7

Table 7.2: Typical running times in milliseconds of each scheme. KeyGen
and Encrypt are called with attribute sets and policies of size 4, while Decrypt
with common attribute sets of size 2. “MNT” are the Miyaji, Nakabayashi,
Takano curves (asymmetric pairing groups), while “SS” are super singular
curves (symmetric pairing groups). The number after the type of the curve
denotes the size of the base ﬁeld in bits.

180

Type

Scheme

RW [6.1]

KP-ABE

LW [70]

OT [87]

RW [6.2]

OT [87]

CP-ABE

Algorithm
Setup
KeyGen
Encrypt
Decrypt
Setup
KeyGen
Encrypt
Decrypt
Setup
KeyGen
Encrypt
Decrypt
Setup
KeyGen
Encrypt
Decrypt
Setup
KeyGen
Encrypt
Decrypt

G1
0
4k
2m + 1
0
60
0
40m + 20
0
100
0
84m + 15
0
1
2m + 2
4k
0
100
0
84k + 15
0

G2
0
k
m + 1
0
80
60k
0
0
99
84k + 10
0
0
0
m + 1
k + 1
0
99
84m + 10
0
0

GT Pairings
1
0
1
n
2
0
2
10n
1
0
1
n
1
0
1
n
1
0
1
n

1
0
0
3n
1
0
0
10n
1
0
0
14n + 5
1
0
0
3n + 1
1
0
0
14n + 5

Table 7.3: Asymptotic growth of the exponentiations in the three groups and
the pairings. These are the dominant operations in each call. Notice the large
constant factors in the schemes utilizing the dual vector spaces. These are due
to the large dimensions of vectors. The k, m, n parameters denote the number
of rows of the policy, the size of the attribute set, and the rows utilized during
decryption, respectively.

181

prime order version of it [69], and the multi-authority signature scheme of

Okamoto - Takashima [89]. However, we decided to defer implementation and

benchmarking of them for several reasons. The ﬁrst scheme utilizes composite

order groups, which are several orders of magnitude slower than the prime

order groups that provide the same security level. We expect our scheme to

be signiﬁcantly faster. More information on the comparison between prime

and composite groups can be found in Sec. 3.3.4. In addition, Charm does not

support composite order groups. The other two schemes utilize dual pairing

vector spaces of high dimension and all their components (public parameters,

secret keys) consist of a large number of group elements which degrades their

eﬃciency. Secondly an one-use restriction per policy is imposed on each at-

tribute on the ﬁrst two systems. So even these schemes provide less ﬂexibility

than our construction. Finally, it is questionable the validity of the comparison

between a prime order group and a composite order group, when the underly-

ing elliptic curve is diﬀerent and/or diﬀerent optimizations have been applied

to them.

Instead of this, we validate the claim that our system provides sim-

ilar eﬃciency to existing single-authority ABE constructions, by providing

implementation results of two single-authority ABE schemes. These are the

Bethencourt-Sahai-Waters CP-ABE scheme [11] and the recent Waters CP-

ABE [112]. Both of them were implemented by the Charm authors as typical

examples. The former scheme is secure in the generic group model, while the

implementation of the latter uses the random oracle version of it.

182

In this section we present the timing results of our multi-authority

CP-ABE scheme. Since there are no other multi-authority large universe

CP-ABE schemes on prime order groups, we compare it versus two know and

established single-authority CP-ABE constructions and claim that our scheme

achieves similar timings. Timing results in milliseconds are shown in Table

7.4. We see that our scheme achieves similar operation times to the two estab-

lished single-authority schemes. In general, we attempted to keep execution

times for encryption and decryption relatively low, while the times for setup

and key generation can be signiﬁcantly higher, since they are called only once.

183

)
2
1
(
E
D

)
8
(
E
D

)
4
(
E
D

)
2
1
(
C
E

)
8
(
C
E

)
4
(
C
E

)
2
1
(
G
K

)
8
(
G
K

)
4
(
G
K

3
.
2
8

2
.
9
5

4
.
7
0
9
1

4
.
5
7
2
1

5
.
7
3
2

5
.
1
2
3

3
.
0
9
3

8
.
9
5
1

9
.
7
3
2

2
.
3
7
2

5
.
4
3

4
.
1
4
6

3
.
9
9

8
.
3
3
1

0
.
7
5
1

4
.
6
2
2

2
.
7
9
9
1

1
.
0
5
4

1
.
2
9
5

9
.
5
9
6

4
.
0
5
1

2
.
1
3
3
1

4
.
9
9
2

2
.
1
0
4

0
.
3
7
4

0
.
5
7

9
.
6
6
6

9
.
5
5
1

6
.
1
9
1

1
.
4
4
2

6
.
4
7
2

5
.
4
9
8
1

7
.
9
9
7

8
.
5
0
2
1

2
.
5
3
3
1

9
.
2
8
1

5
.
3
6
2
1

7
.
2
0
5

0
.
7
8
7

4
.
8
3
8

5
.
1
9

4
.
1
3
6

9
.
5
9
2

5
.
0
7
3

5
.
9
8
4

S
A

1
.
4

8
.
3
4

7
.
3

6
.
4

5
.
5

S
G

4
.
8

0
.
8
5

4
.
4
1

5
.
9
1

1
.
4
2

)
e
r
u
c
e
s

y
l
l
a
c
i
t
a
t
s

,
l
e
d
o
m
e
l
c
a
r
o
m
o
d
n
a
r

,
y
t
i
r
o
h
t
u
a
-
i
t
l
u
M

(

]
3
.
6

.
c
e
S
[

-

E
B
A
P
C
r
u
O

)
2
1
(
E
D

)
8
(
E
D

)
4
(
E
D

)
2
1
(
C
E

)
8
(
C
E

)
4
(
C
E

)
2
1
(
G
K

)
8
(
G
K

)
4
(
G
K

S
A

S
G

)
e
r
u
c
e
s

y
l
e
v
i
t
p
a
d
a

,
l
e
d
o
m
p
u
o
r
g

c
i
r
e
n
e
g

,
y
t
i
r
o
h
t
u
a
-
e
l
g
n
i
S
(

]
1
1
[

-

E
B
A
P
C
W
S
B

3
.
5
5

9
.
3
3
3
1

1
.
9
4
1

5
.
5
0
2

6
.
3
5
2

3
.
0
4

0
.
9
0
9

7
.
4
0
1

5
.
2
4
1

0
.
5
7
1

5
.
2
2

2
.
2
8
4

4
.
6
5

3
.
6
7

7
.
4
9

6
.
7
4
1

1
.
7
9
9

9
.
6
7
3

5
.
4
6
5

2
.
5
9
5

5
.
8
9

6
.
1
8
6

2
.
8
6
2

7
.
1
3
3

3
.
9
2
3

0
.
1
5

1
.
0
6
3

5
.
7
0
1

8
.
9
6
1

1
.
9
0
2

9
.
6
4
1

5
.
6
2
0
1

4
.
9
9
3

8
.
7
5
5

1
.
6
6
5

1
.
0
0
1

3
.
0
1
7

2
.
5
6
2

1
.
5
3
3

5
.
7
4
4

9
.
2
5

0
.
4
9
3

8
.
2
5
1

5
.
1
2
2

8
.
2
9
1

A
/
N

A
/
N

A
/
N

A
/
N

A
/
N

1
.
0
2

3
.
3
1
2

2
.
1
3

2
.
2
4

3
.
2
5

)
2
1
(
E
D

)
8
(
E
D

)
4
(
E
D

)
2
1
(
C
E

)
8
(
C
E

)
4
(
C
E

)
2
1
(
G
K

)
8
(
G
K

)
4
(
G
K

S
A

S
G

3
.
5
8

1
.
0
6

1
.
0
7
7
1

5
.
0
0
2
1

8
.
8
4
1

9
.
6
0
2

4
.
8
5
2

5
.
4
0
1

4
.
3
4
1

9
.
7
7
1

5
.
2
3

0
.
7
2
6

3
.
6
5

0
.
7
7

2
.
5
9

4
.
6
8
1

4
.
4
6
4
1

2
.
5
2
1

7
.
0
7
1

7
.
5
0
2

8
.
4
2
1

9
.
2
9
9

5
.
4
8

3
.
8
1
1

3
.
7
3
1

2
.
4
6

4
.
6
1
5

4
.
3
4

8
.
8
5

3
.
1
7

0
.
8
0
1

6
.
8
5
5

7
.
5
2

2
.
7
3

2
.
5
4

9
.
3
7

5
.
7
9
3

8
.
1
2

7
.
1
3

4
.
8
3

6
.
9
3

7
.
7
3
2

3
.
8
1

4
.
5
2

4
.
1
3

A
/
N

A
/
N

A
/
N

A
/
N

A
/
N

4
.
0
2

3
.
6
1
2

7
.
2
3

6
.
4
4

1
.
5
5

)
e
r
u
c
e
s

y
l
e
v
i
t
p
a
d
a

,
l
e
d
o
m
e
l
c
a
r
o
m
o
d
n
a
r

,
y
t
i
r
o
h
t
u
a
-
e
l
g
n
i
S
(

]
2
1
1
[

-

E
B
A
P
C
s
r
e
t
a

W

4
2
0
1
S
S

2
1
5
S
S

e
v
r
u
C

9
5
1
T
N
M

1
0
2
T
N
M

4
2
2
T
N
M

4
2
0
1
S
S

2
1
5
S
S

e
v
r
u
C

9
5
1
T
N
M

1
0
2
T
N
M

4
2
2
T
N
M

4
2
0
1
S
S

2
1
5
S
S

e
v
r
u
C

9
5
1
T
N
M

1
0
2
T
N
M

4
2
2
T
N
M

184

e
h
T

.
s
e
m
e
h
c
s

y
t
i
r
o
h
t
u
a

e
l
g
n

i
s

o
w
t

d
n
a

e
m
e
h
c
s

r
u
o

f
o

s
d
n
o
c
e
s
i
l
l
i

m
n
i

s
e
m

i
t

g
n
i
n
n
u
r

e
g
a
r
e
v
A

:
4
.
7

e
l
b
a
T

:

C
E

,
r
e
s
u

a

r
o
f

n
o
i
t
a
r
e
n
e
g

y
e
K

:

G
K

,
p
u
t
e
s

y
t
i
r
o
h
t
u
A

:
S
A

,
p
u
t
e
s

l
a
b
o
l
G

:
S
G

s
a

d
e
t
o
n
e
d

e
r
a

s

m
h
t
i
r
o
g
l
a

,

n
o
i
t
a
r
e
n
e
g

y
e
k

n

i

s
e
t
u
b
i
r
t
t
a

f
o

r
e
b
m
u
n

e
h
t

o
t

r
e
f
e
r

s
e
s
e
h
t
n
e
r
a
p

n
i

s
r
e
b
m
u
n

e
h
T

.
t
p
y
r
c
e
D

:

E
D

,
t
p
y
r
c
n
E

e

W

.

n
o
i
t
p
y
r
c
e
d

g
n

i
r
u
d

d
e
z
i
l
i
t
u

s
w
o
r

f
o

r
e
b
m
u
n

e
h
t

d
n
a

,
n
o
i
t
p
y
r
c
n
e

n
i

y
c
i
l
o
p

e
h
t

f
o

s
w
o
r

f
o

r
e
b
m
u
n

e
h
t

.
s
e
m

i
t

g
n

i

d
n
o
p
s
e
r
r
o
c

e
h
t

d
n
a

s
r
e
b
m
u
n

e
s
e
h
t

n
e
e
w
t
e
b

e
c
n
e
d
n
e
p
e
d

r
a
e
n
i
l

e
h
t

e
e
s

n
a
c

CHAPTER 8

Other Work and Future Directions

8.1 Other Work

Leakage-Resilient IBE In a joint work with Chow, Dodis, and Wa-

ters [36] we provide new constructions of leakage-resilient IBE in the standard

model. We apply a hash proof technique in the existing IBE schemes of Boneh-

Boyen, Waters, and Lewko-Waters. As a result, we achieve leakage-resilience

under the respective static assumptions of the original systems in the standard

model. The ﬁrst two systems are secure under the simple Decisional Bilinear

Diﬃe-Hellman assumption (DBDH). The ﬁrst system is selectively secure and

serves as a stepping stone to construct the fully secure system. This second

system is the ﬁrst leakage-resilient fully secure system under DBDH in the

Standard model. Finally the third system achieves full security with shorter

public parameters but is based on three non-standard static assumptions (sim-

ilar to the composite order group assumptions of Sec. 3.2.2). The eﬃciency of

185

our transformed systems is almost the same as the original ones.

Our main technique is diﬀerent than the technique presented in Chap.

5. The original systems used random secret keys with only one degree of

freedom, which was explorable to the secret key holder. This means that

the owner of the secret key could re-randomize his key arbitrarily without

knowing the secret parameters of the IBE system (the master secret key). In

this sense the information each key holds is deterministic. The new technique

we applied was to add another randomness to the secret keys, called “tag”,

coupled with some master secret key terms. As a result, the secret-key holder

can not anymore re-randomize his key (in this degree of freedom). The added

randomness allows the simulators of our security proofs to provide the attacker

leaked information from a properly distributed secret key with a tag of our

choice.

Obviously the ability of the simulator to create these secret keys allows

him to decrypt the challenge ciphertext. One would ask then why is the at-

tacker’s response useful to the simulator. The answer is that we use a standard

primitive in leakage-resilient constructions [5, 80] to “mask” the relationship

between the leakage of the secret key and the ciphertext. This primitive, called

extractor [82], makes it hard for any attacker to break the system given only a

bounded amount of leakage from the secret key when the simulator “injects”

the tag of the challenge identity to speciﬁc parts of the ciphertext.

Property-Preserving Encryption Processing on encrypted data is

a subject of rich investigation. Several new and exotic encryption schemes,

186

supporting a diverse set of features, have been developed for this purpose. In

a joint work with Omkant Pandey [92] we consider encryption schemes that

are suitable for applications such as data clustering on encrypted data.

In

such applications, the processing algorithm needs to learn certain properties

about the encrypted data to make decisions. Often these decisions depend

upon multiple data items, which might have been encrypted individually and

independently. Current encryption schemes do not capture this setting where

computation must be done on multiple ciphertexts to make a decision.

In this work, we seek encryption schemes which allow public computa-

tion of a pre-speciﬁed property P about the encrypted messages. That is, such

schemes have an associated property P of ﬁxed arity k, and a publicly com-

putable algorithm Test, such that Test(ct1, ct2, . . . , ctk) = P (m1, m2, . . . , mk),

where cti is an encryption of mi for i = 1, 2, . . ., k. Further, this requirement

holds even if the ciphertexts ct1, ct2, . . . , ctk were generated individually and

independently. We call such schemes property preserving encryption schemes.

Property preserving encryption (PPEnc) makes most sense in the symmetric

setting due to the requirement that Test is publicly computable.

In this work, we present a thorough investigation of property preserving

symmetric encryption. We start by formalizing several meaningful notions of

security for PPEnc. Somewhat surprisingly, we show that there exists a hier-

archy of security notions for PPEnc, indexed by integers η ∈ N, which does

not collapse. We also present a symmetric PPEnc scheme for encrypting vec-

tors in ZN of polynomial length. This construction supports the orthogonality

187

property: for every two vectors ((cid:126)x, (cid:126)y) it is possible to publicly learn whether

(cid:104)(cid:126)x, (cid:126)y(cid:105) = 0 (mod p). Our scheme is based on bilinear groups of composite

order.

8.2 Future Directions

Leakage - Resilient Functional Encryption The CP-ABE con-

struction that we presented in Chap. 5 supports any monotone Boolean for-

mula as the policy of the ciphertext. Although these policies are suﬃciently

expressive for many practical scenarios, a very interesting direction is to inves-

tigate further the limits on the expressiveness of ABE systems, which in this

case are referred to as Functional Encryption Schemes [24]. While the ultimate

goal would be to construct a scheme where the policies are arbitrary Turing

machines, the state-of-the-art systems provide functionality for regular lan-

guages [109] and circuits [50, 51, 55]. So far no leakage-resilient constructions

have been presented for these schemes and it would be intriguing to investigate

whether existing techniques for leakage resilience apply on these schemes.

Practical Implementations Another promising direction is the de-

signing and testing of more practical ABE systems similar to the ones of Chap.

6. Adding more advanced features combined with fast operations might open

the way to widespread deployment of ABE systems and / or functional encryp-

tion in general. As the work of Lewko - Waters [75] suggests, novel techniques

and / or groups are needed to achieve stronger security guarantees such as full

security,

188

Appendices

189

APPENDIX A

Generic Security of the Assumptions

In this section we consider the security of our assumptions in the generic group

model introduced by Shoup [104]. In this model the attacker does not receive

the actual representations of group elements in G or GT , but handles picked

from a suﬃciently large handle space. Whenever a new group element has

to be given to the attacker, he receives a uniformly random handle from the

handle space; not picked before. From now on this handle is “ﬁxed” to this

speciﬁc group element. The attacker is allowed to query for operations on the

handles he has already received. Then the challenger executes the operation

on the underlying group elements and returns either a freshly picked handle,

if the result is new, or an existing handle. The only operations available on

group elements to the attacker are multiplications in G or GT , pairings in G

and the equality checking of two group elements in G or GT by checking the

equality of handles. The main goal of the generic group model proofs is to

provide an indication of the absence of “security holes” which are independent

190

from the speciﬁc group representations.

A.1 Two General Theorems

The following theorem will provide an easier way to argue about the

security of our assumptions in the generic group model.

Deﬁnition A.1 (GT -monomial assumption). A GT -monomial assumption is

parameterized by a security parameter λ ∈ N.

It refers to a prime order

bilinear group D = (p, G, GT , e) with p = Θ(2λ), a matrix A ∈ ZL×K and two
target vectors ˜A0, ˜A1 ∈ Z1×K.

We require that ˜A0 (cid:54)= ˜A1 and that the natural numbers K, L and the the

absolute values of the integers in A, ˜A0 and ˜A1 are all polynomially bounded

in λ.

The assumption is deﬁned via a game between a challenger and an

adversary. Initially, the challenger picks K independent and uniformly random

variables X1, X2, . . . , XK

R← Zp. Then it constructs the following monomials

in these variables:

Yi =

(cid:89)

X Ai,j
j

j∈[K]

for all i ∈ [L]

, Z0 =

(cid:89)

˜A0
j
j

X

j∈[K]

and Z1 =

(cid:89)

˜A1
j
j

X

j∈[K]

Finally, the challenger picks g R← G and b R← {0, 1}. He sends to the

adversary the description of the group D = (p, G, GT , e), the matrix A, the
vectors ˜A0, ˜A1, the terms (cid:8)gYi(cid:9)

i∈[L], and the challenge term e(g, g)Zb. The

191

assumption claims that no PPT adversary has a non negligible advantage in

guessing the bit b.

We will prove the following theorem that refers to the generic security

of a GT -monomial assumption:

Theorem A.2. The above assumption is secure in the generic group model if

and only if for all i, j ∈ [L] it is true that ˜A0 (cid:54)= Ai + Aj and ˜A1 (cid:54)= Ai + Aj,

where Ai is the i-th row of A.

For the proof of the theorem A.2 we will use the following lemma:

Lemma A.3. Consider any linear combination of the form

T (X1, X2, . . . , XK) = ˜c0Z0 + ˜c1Z1 +

(cid:88)

ci,jYi · Yj

(i,j)∈[L,L]

with ˜c0, ˜c1, ci,j constants in Zp and T is not identically zero as a rational func-

tion in variables X1, X2, . . ., XK.

Then the probability that T (X1, X2, . . . , XK) = 0 (mod p) is negligible

in λ.

Proof. of lemma A.3 The proof is an immediate consequence of the Schwartz-

Zippel lemma and the fact that the total degree of each monomial is polyno-

mially bounded in λ. More speciﬁcally, consider the polynomial

T (cid:48)(X1, X2, . . . , XK) = T (X1, X2, . . . , XK) · C(X1, X2, . . . , XK)

where C(X1, X2, . . . , XK) = (cid:81) X di

i with di being the absolute value of the

minimum negative exponent of Xi in the monomials YiYj for any i, j and the

192

Z0, Z1, or 0 if Xi has only positive exponents. As a result T (cid:48) is a polynomial

in variables X1, X2, . . ., XK.

Since the absolute values of the elements of A, ˜A0, and ˜A1 are all polyno-

mially bounded in λ, the total degree of the polynomial T (cid:48) is also polynomially-

bounded in λ. Since T , and therefore T (cid:48), is not identically zero we can apply

the Schwartz-Zippel lemma: the probability that T (cid:48) becomes zero is at most

O(λc)/p = O(λc)/Θ(2λ) = negl(λ). This is equal to the probability that T is

zero or undeﬁned (when some Xi with di > 0 is instantiated to zero). There-

fore, the probability that T is zero is at most negligible in λ.

(cid:3)

Proof. of theorem A.2 We will prove the forward direction ﬁrst. Namely,

suppose that there exist i, j and b(cid:48) ∈ {0, 1} such that ˜Ab(cid:48) = Ai + Aj. W.l.o.g.

we assume b(cid:48) = 0. Since according to the deﬁnition of the assumption ˜A0 (cid:54)= ˜A1,

we conclude that ˜A1 (cid:54)= Ai + Aj.

The adversary can in polynomial time ﬁnd these i, j, because L is poly-

nomial, and request the handle of the term e(gYi, gYj ). If this handle is equal

to the handle of e(g, g)Zb of the challenge term, it outputs 0. Otherwise it

outputs 1.

Therefore, if b is indeed 0 the adversary is successful with certainty.

If it is the case that b = 1, the adversary makes a wrong guess only when

the handle of e(g, g)Z1 happens to be the same as the handle of e(gYi, gYj ).

According to the generic group model this is equivalent to Z1 = Yi · Yj (after

193

the instantiations). Since ˜A1 (cid:54)= Ai + Aj we get that the expression Z1 − Yi · Yj

is not identically zero. Therefore, according to lemma A.3 we conclude that

the error probability of the adversary when b = 1 is negl(λ). As a result the

advantage of the adversary is non negligible and the assumption not secure in

the generic group model.

For the backward direction we assume that there exists a PPT ad-

versary that breaks the assumption in the generic group model game. First,

we deﬁne a new security game where the random variables X1, X2, . . . , XK are

never instantiated and the handles returned to the adversary are the same only

when the rational functions of the Xi’s in the exponents of group elements are

formally equal. This game diﬀers from the real generic group model game only

when two diﬀerent linear combinations of monomials are instantiated to the

same value. Since the number of queries by the adversary is polynomial and

because of lemma A.3, the probability of this event is negligible. Therefore,

the adversary has a non negligible advantage in the modiﬁed game.

Since the only decision query he can ask is to compare the handles of

two terms, he can construct two terms T1, T2 ∈ GT such that T1 = T2 (in terms

of formal equality of the exponents) for one value of b but not for the other1.

According to the allowable operations and the terms given to adversary, T1

and T2 should be of the form e(g, g)S where S is a linear combination of the

set of monomials {Zb} ∪ {Yi · Yj}i,j∈[L].

1A decision in G can be expressed in terms of GT by pairing with the same element of G

194

W.l.o.g.

suppose that T1 is equal to T2 when b = 0 and diﬀerent

otherwise. Then if T1 = e(g, g)S1 and T2 = e(g, g)S2, we get that T1 = T2 =⇒

S1 = S2 =⇒ Z0 = S∗, where S∗ is a linear combination of only the monomials

{Yi · Yj}i,j∈[L]. The coeﬃcient of Z0 has to be non-zero because otherwise the

value of b would be information-theoretically hidden and the advantage of the

adversary would be zero in this game. Since the Z0 = S∗ is a formal equation

and Z0 is a monomial the only way this is possible is to have Z0 = Yi · Yj for
some i, j. Therefore, ˜A0 = Ai + Aj.

(cid:3)

The following corollary refers to a GT -monomial assumption where the

second challenge term is uniformly random from GT . The proof from theorem

A.2 is trivial and is omitted.

Corollary A.1.1. If ˜A1 = (0, 0, . . . , 0, 1) ∈ Z1×K and (cid:104) ˜A1, Ai(cid:105) = 0 for all i ∈ [L],

the corresponding GT -monomial assumption is secure in the generic group
model if and only if for all i, j ∈ [L] it is true that ˜A0 (cid:54)= Ai + Aj.

A.2 Proofs of Security in the Generic Group Model

Using the above corollary we show that our assumptions are secure in

the generic group model in lemmata A.5 and A.4.

Lemma A.4. The “q-DPBDH1” assumption is secure in the generic group

model.

Proof. q-DPBDH1 is a GT -monomial assumption with random variables x, y,

z, b1, b2, . . ., bq instead of X1, X2, . . ., XK−1. The matrix A and the target

195

vector ˜A0 for this assumption are shown in table A.1.

Type Given Terms Conditions

x y z

b1

b2

1

2

3

4

5

6

7

8

9

10

11

12

13

14

15

g
gx
gy
gz
g(xz)2
gbi
gxzbi
gxz/bi
gx2zbi
gy/b2
gy2/b2
gxzbi/bj
gybi/b2
gxyzbi/bj
g(xz)2bi/bj

j

i

i

0 0 0

1 0 0

0 1 0

0 0 1

2 0 2

0 0 0

1 0 1

1 0 1

2 0 1

0 1 0

0 2 0

∀i ∈ [q]

∀i ∈ [q]

∀i ∈ [q]

∀i ∈ [q]

∀i ∈ [q]

∀i ∈ [q]

. . .

. . .

. . .

. . .

. . .

. . .

bq

0

0

0

0

0

0

0

0

0

0

0

0

0

0

0

[i : 1]

[i : 1]

[i : (−1)]

[i : 1]

[i : (−2)]

[i : (−2)]

∀(i, j) ∈ [q, q] with i (cid:54)= j 1 0 1

[i : 1, j : (−1)]

∀(i, j) ∈ [q, q] with i (cid:54)= j 0 1 0

[i : 1, j : (−2)]

∀(i, j) ∈ [q, q] with i (cid:54)= j 1 1 1

[i : 1, j : (−1)]

∀(i, j) ∈ [q, q] with i (cid:54)= j 2 0 2

[i : 1, j : (−1)]

˜A0

e(g, g)xyz

1 1 1

0

0

. . .

0

Table A.1: Compact form of matrix A and target vector ˜A0 for the q-DPBDH1
assumption.

In order to prove the lemma we have to show that by adding any two

rows of matrix A we can not get the row vector ˜A0 = (1, 1, 1, 0, 0, . . . , 0).

We will mainly focus on the ﬁrst three columns of matrix A, i.e. the x, y, z

columns. First, we observe that the rows of types 5, 9, 11, and 15, can not be

196

used since they have at least one 2 in the ﬁrst three columns and all other rows

are positive in these columns. The rows 2 and 4 have “100” and “001” in the

ﬁrst three columns, respectively. Since there are no rows with “011” or “110”,

they can not be used to give the required “111”. Row 1 or a row of type 6 can

only be combined to a row of type 14, and vice versa, because the former have

“000” and the later “111”. But since a row of type 14 has [i : 1, j : (−1)] in

the bi columns, it can not be used to give all zeros in them. Finally, rows of

type 7, 8, or 12, that have “101” in the ﬁrst three columns, might be possibly

combined to row 3 or rows of type 10, or 13, and vice versa. However, this

still won’t give the target vector, because none of the partial vectors [i : 1],

[i : (−1)], and [i : 1, j : (−1)] can be added to any of the vectors (0, 0, . . . , 0),

[i : (−2)], and [i : 1, j : (−2)], and give the all zero vector in the bi columns.

Therefore, according to corollary A.1.1 the q-DPBDH1 assumption is

secure in the generic group model.

(cid:3)

Lemma A.5. The “q-DPBDH2” assumption is secure in the generic group

model.

Proof. First, notice that this is indeed a GT -monomial assumption with ran-

dom variables a, s, b1, b2, . . ., bq instead of X1, X2, . . ., XK−1. XK is the

uniformly random exponent of the second challenge term; not present in any

of the remaining terms. Thus corollary A.1.1 applies.

In table A.2 we denote by [i : x] and [i : x, i(cid:48) : y] the row vectors in

Z1×q with all components equal to 0, except the i-th component for the ﬁrst

197

vector and the i, i(cid:48)-th components for the second. The non zero elements are x

for the ﬁrst vector and x, y for the i, i(cid:48)-th positions, respectively, of the second

vector. The table shows a compact form of the matrix A where rows of similar

type are shown in one line.

Type Given Terms Conditions

1

2

3

4

5

6

7

8

9

g
gs
gai
gbj
gsbj
gaibj
gai/b2

j

gai/bj

gaibj /b2

j(cid:48)

10

gsaibj /bj(cid:48)

11

gsaibj /b2

j(cid:48)

∀i ∈ [q]

∀j ∈ [q]

∀j ∈ [q]

∀(i, j) ∈ [q, q]

∀(i, j) ∈ [q, q]

∀(i, j) ∈ [2q, q]

with i (cid:54)= q + 1
∀(i, j, j(cid:48)) ∈ [2q, q, q]

with j (cid:54)= j(cid:48)

∀(i, j, j(cid:48)) ∈ [q, q, q]

with j (cid:54)= j(cid:48)

∀(i, j, j(cid:48)) ∈ [q, q, q]

with j (cid:54)= j(cid:48)

a

0

0

i

0

0

i

i

i

i

i

i

s b1

b2

0

0

0

0

0

0

. . .

. . .

. . .

. . .

bq

0

0

0

[j : 1]

[j : 1]

[j : 1]

[j : (−2)]

[j : (−1)]

0

1

0

0

1

0

0

0

0 [j : 1, j(cid:48) : (−2)]

1 [j : 1, j(cid:48) : (−1)]

1 [j : 1, j(cid:48) : (−2)]

˜A0

e(g, g)saq+1

q + 1 1

0

0

. . .

0

Table A.2: Compact form of matrix A and target vector ˜A0 for the q-DPBDH2
assumption.

In order to prove the lemma we have to show that by adding any two

198

rows of matrix A we can not get the row vector ˜A0 = (q + 1, 1, 0, 0, . . . , 0). By

inspecting table A.2 we can easily see that we have to check only the rows of

types 2, 5, 10, and 11, which have 1 in the s column.

The only rows that can be added to row 2 and give all zero’s in the bi

columns are row 1 or rows of type 3. But in both of them we can not get the

q + 1 component in the a column. Rows of type 5 can be added only to rows

of type 8 and give only zeros in the bi columns. But the term with i = q + 1 is

excluded from rows of type 8; therefore the target vector can not be obtained.

Finally, rows of type 10 or 11 can not be added to one of the rows 1, 3, 4, 6,

7, 8, and 9 without having at least one non zero element in the bi columns.

That is because none of these rows have vectors of the form [j : (−1), j(cid:48) : 1] or

[j : (−1), j(cid:48) : 2], which are needed to cancel the bi components.

Therefore, according to corollary A.1.1 the q-DPBDH2 assumption is

secure in the generic group model.

(cid:3)

199

APPENDIX B

Proofs of Various Lemmas Used

B.1 A Useful Lemma for Leakage Analysis

Our analysis of the leakage resilience of our system will rely on the fol-

lowing lemma from [28], which is proven using the techniques from [16]. Below,

we let dist(X1, X2) denote the statistical distance of two random variables X1

and X2.

Lemma B.1. Let m, (cid:96), d ∈ N, m ≥ (cid:96) ≥ 2d and let p be a prime. Let X R←
(cid:1) denotes the

(cid:0)Z(cid:96)×d
p
set of (cid:96) × d matrices of rank d with entries in Zp. Let f : Zm×d

, and let T R← Rkd

(cid:1), where Rkd

, let Y R← Zm×d

p → W be some

(cid:0)Z(cid:96)×d
p

Zm×(cid:96)
p

p

function. Then:

as long as

dist ((X, f (X · T )), (X, f (Y ))) ≤ (cid:15),

(cid:18)

|W | ≤ 4 ·

1 −

(cid:19)

1
p

· p(cid:96)−(2d−1) · (cid:15)2.

200

More precisely, we will use the following corollary:

Corollary B.1.1. Let m ∈ N, m ≥ 3, and let p be a prime. Let (cid:126)δ R← Zm
p ,
p , and let (cid:126)τ (cid:48) be chosen uniformly randomly from the set of vectors in Zm

(cid:126)τ R← Zm

p

which are orthogonal to (cid:126)δ under the dot product modulo p. Let f : Zm

p → W

be some function. Then:

as long as

(cid:16)

(cid:17)
((cid:126)δ, f ((cid:126)τ (cid:48))), ((cid:126)δ, f ((cid:126)τ ))

dist

≤ (cid:15),

(cid:18)

|W | ≤ 4 ·

1 −

(cid:19)

1
p

· pm−2 · (cid:15)2.

Proof. We apply Lemma B.1 with d = 1 and (cid:96) = m − 1. Y then corresponds

to (cid:126)τ , while X corresponds to a basis of the orthogonal space of (cid:126)δ. We note
(cid:1). We note that
, since (cid:126)δ is chosen

that (cid:126)τ (cid:48) is then distributed as X · T , where T R← Rk1
X is determined by (cid:126)δ, and is distributed as X R← Zm×m−1

(cid:0)Zm−1×1
p

p

uniformly randomly from Zm

p . It follows that:

(cid:16)

(cid:17)
((cid:126)δ, f ((cid:126)τ (cid:48))), ((cid:126)δ, f ((cid:126)τ ))

dist

= dist ((X, f (X · T )), (X, f (Y ))) ≤ (cid:15).

(cid:3)

This corollary allows us to set (cid:96)MSK = (cid:96)SK = (n − 1 − 2c) log(p2) for our

construction (we’ll have n + 1 = m), where c is any ﬁxed positive constant (so

that (cid:15) := p−c
2

is negligible).

B.2 Proof of claim 6.4

In order to prove claim 6.4 we will use the following theorem:

201

Theorem B.2. Let A ∈ Z(cid:96)×n

p

be the secret sharing matrix of a linear secret

sharing scheme for an access policy A and L ∈ Zn×n

p

be a matrix such that:

• The ﬁrst row of L is (1, 0, . . . , 0) ∈ Zn
p .

• The lower right matrix L(cid:48) ∈ Z(n−1)×(n−1)

p

of L has rank n − 1.

Then the distribution of the shares {λx}x∈[(cid:96)] sharing the secret z ∈ Zp generated

with the matrix A is the same as the distribution of the shares {λ(cid:48)

x}x∈[(cid:96)] sharing

the secret z ∈ Zp generated with the matrix A · L.

Proof. Consider the distribution of the shares {λ(cid:48)

construction of LSS schemes, it is true that λ(cid:48)

x =

x}x∈[(cid:96)]. According to the
(cid:68) (cid:126)ALx, (cid:126)v
where (cid:126)ALx is the

(cid:69)

x-th row of the matrix AL and (cid:126)v is a random vector with its ﬁrst element

equal to z.

This implies that λ(cid:48)

x =

(cid:68) (cid:126)Ax, (cid:126)Lv

(cid:69)

, where (cid:126)Lv ∈ Zn

p is the vector acquired

by multiplying L with (cid:126)v. Since L has the ﬁrst row (1, 0, . . . , 0) we get that the

ﬁrst element of (cid:126)Lv is z. Moreover the remaining n − 1 elements are uniformly
(cid:69)

random from Zp because each one, say the i-th one, is equal to z ·Li,1 +
where (cid:126)L(cid:48)

i is the i-th row of L(cid:48) and (cid:126)v(cid:48) ∈ Zn−1

are the last n − 1 elements of (cid:126)v.

(cid:68)(cid:126)L(cid:48)

i, (cid:126)v(cid:48)

p

Since these are uniformly random and L(cid:48) is full rank, we get that

(cid:68)(cid:126)L(cid:48)

i, (cid:126)v(cid:48)

(cid:69)

is

uniformly random.

Therefore, (cid:126)Lv is distributed exactly the same as a secret sharing vector

of z. Thus the shares {λ(cid:48)

x} have the same distribution as the shares {λx}. (cid:3)

202

Proof of claim 6.4 To convert the matrix A to the target matrix A(cid:48) we will

apply theorem B.2. Let (cid:126)W1, (cid:126)W2, . . . , (cid:126)Wc be the ﬁrst c independent rows in C.

These rows form a basis of size c of the relevant subspace and they can be

computed from C in polynomial time using linear algebra operations.

Next we are going to extend this basis to size n such that the ﬁnal basis

spans the entire space. The ﬁrst step is to add the row (cid:126)U = (1, 0, . . . , 0) ∈ Zn
p
to the set. Since the set of rows in C is unauthorized, (cid:126)U is not in in the

subspace spanned by them and therefore this is a valid choice.

We continue by picking n − c − 1 rows, (cid:126)V1, (cid:126)V2, . . . , (cid:126)Vn−c−1, such that the

set

(cid:110)(cid:126)U , (cid:126)V1, (cid:126)V2, . . . , (cid:126)Vn−c−1, (cid:126)W1, (cid:126)W2, . . . , (cid:126)WW

(cid:111)

is a basis of Zn

p . Using linear algebra operations this can be done in polynomial

time as well.

Finally construct the matrix

L = (L(cid:48))−1 =














(cid:126)U
(cid:126)V1
. . .
(cid:126)Vn−c−1
(cid:126)W1
. . .
(cid:126)Wc



−1












∈ Zn×n
p

Using theorem B.2 we will argue that the matrix A(cid:48) = A · L will give

us same distribution for the {λx} shares. We should argue ﬁrst that the

203

matrix L satisﬁes the requirements of the theorem. This can be done by

trying to compute the inverse matrix, but one straightforward way is to use

the blockwise inversion formula shown in ﬁgure B.1.

(cid:20) A B
C D

(cid:21)−1

=

(cid:20) A−1 + A−1B(D − CA−1B)−1CA−1 −A−1B(D − CA−1B)−1

(cid:21)

−(D − CA−1B)−1CA−1

(D − CA−1B)−1

Figure B.1: Blockwise inversion formula

In our case we have A = [1], B = (0, 0, . . . , 0) ∈ Z1×(n−1)

p

, C =

(0, 0, . . . , 0)(cid:62) ∈ Z(n−1)×1

p

, and D is the lower right submatrix of L(cid:48) of size

(n − 1) × (n − 1). Therefore we have that

L =








1 0 . . . 0
0
...
0

D−1








Since D is of full rank, we can see that L satisﬁes the requirements

of theorem B.2. The only thing left to prove is that A(cid:48) has the required

form. That is, that for all rows (cid:126)A(cid:48)

x with x ∈ C, we have that the ﬁrst n − c
elements are equal to 0. We know that for ﬁxed x ∈ C the row (cid:126)Ax is a linear
combination of the basis rows { (cid:126)W1, (cid:126)W2, . . . , (cid:126)Wc}. Therefore (cid:126)Ax = (cid:80)
(cid:126)Wi
with γi constants in Zp.

i∈[c] γi

204

Finally, notice that for all k such that n − c + 1 ≤ k ≤ n we have that

n−c terms
(cid:122) (cid:125)(cid:124) (cid:123)
0, . . . , 0,

(

c terms
1 on the k-th position
(cid:125)(cid:124)

(cid:122)
0, . . . , 0, 1, 0, . . . , 0) · L(cid:48) = (cid:126)Wk

(cid:123)

=⇒ (cid:126)Wk · (L(cid:48))−1 = (

n−c terms
(cid:122) (cid:125)(cid:124) (cid:123)
0, . . . , 0,

c terms
1 on the k-th position
(cid:122)
(cid:123)
(cid:125)(cid:124)
0, . . . , 0, 1, 0, . . . , 0)

Therefore the row (cid:126)A(cid:48)

x = (cid:126)Ax · L = (cid:80)

i∈[c] γi

(cid:126)Zi, where

n−c terms
(cid:122) (cid:125)(cid:124) (cid:123)
0, . . . , 0,

(cid:126)Zi = (

c terms
1 on the i-th position
(cid:122)
(cid:123)
(cid:125)(cid:124)
0, . . . , 0, 1, 0, . . . , 0)

.

As a result the ﬁrst n − c elements of (cid:126)A(cid:48)

x are all equal to 0.

(cid:3)

205

APPENDIX C

Source Code

C.1 KP-ABE scheme of Sec. 6.1

1 ’’’
2 Rouselakis - Waters Unbounded Key - Policy Attribute -

Based Encryption

3
4 | From :
5 | Published in :
6 | Available from :
7 | Notes :

8
9 * type :
key )
10 * setting :

order
11 * assumption :

attribute - based encryption ( public

bilinear pairing group of prime

complex q - type assumption

12

13 : Authors :
14 : Date :
15 ’’’

16

Yannis Rouselakis

02/12

17 from toolbox . pairinggroup import *

206

18 from charm . cryptobase import *
19 from toolbox . secretutil import SecretUtil
20 from toolbox . ABEnc import *
21 from BenchmarkFunctions import *

22
23 debug = False
24 class KPABE_RW12 ( ABEnc ) :

25

26

27

28

29

30

31

32

33

34

35

36

37

38

39

40

41

42

43

44

45

46

47

48

49

def __init__ ( self , groupObj , verbose = False ) :

ABEnc . __init__ ( self )
global util , group
group = groupObj
util = SecretUtil ( group , verbose )

# Defining a function to pick explicit exponents in

the group

def exp ( self , value ) :

return group . init ( ZR , value )

def setup ( self ) :

# Due to assymmetry in the groups we prefer most

of the terms to be in G1

g = group . random ( G2 )
g2 , u , h , w = group . random ( G1 ) , group . random ( G1 ) ,

group . random ( G1 ) , group . random ( G1 )

alpha = group . random ( )
egg = pair ( g2 , g ) ** alpha
pp = { ’g ’:g , ’ g2 ’: g2 , ’u ’:u , ’h ’:h , ’w ’:w , ’ egg ’:

egg }

mk = { ’ alpha ’: alpha }
return ( pp , mk )

def keygen ( self , pp , mk , policy_str ) :

# the secret alpha will be shared according to

the policy

policy = util . createPolicy ( policy_str )
a_list = util . getAttributeList ( policy )
# print ("\ n \ n THE A - LIST IS " , a_list ,"\ n \ n ")

207

shares = util . calculateSharesDict ( mk [ ’ alpha ’] ,

policy ) # These are correctly set to be
exponents in Z_p ; Here alpha is shared

K0 , K1 , K2 = {} , {} , {}
for i in a_list :

inti = int ( util . strip_index ( i ) ) # NOTICE THE

CONVERSION FROM STRING TO INT

ri = group . random ( ZR )
K0 [ i ] = pp [ ’ g2 ’ ]** shares [ i ] * pp [ ’w ’ ]** ri
K1 [ i ] = ( pp [ ’u ’ ]** self . exp ( inti ) * pp [ ’h ’ ]) ** ri
K2 [ i ] = pp [ ’g ’ ]** ri

return { ’ Policy ’: policy_str , ’ K0 ’: K0 , ’ K1 ’: K1 , ’

K2 ’: K2 }

def encrypt ( self , pp , message , S ) :

# S is a list of attributes written as STRINGS i .

e . { ’1 ’ , ’2 ’ , ’3 ’ ,...}

s = group . random ()

C = message * ( pp [ ’ egg ’ ]** s )
C0 = pp [ ’g ’ ]** s
wS = pp [ ’w ’ ]** s

C1 , C2 = {} , {}
for i in S :

ti = group . random ()
C1 [ i ] = pp [ ’g ’ ]** ti
C2 [ i ] = ( pp [ ’u ’ ]** self . exp ( int ( i ) ) * pp [ ’h ’ ]) **

ti * wS
TO INT

# NOTICE THE CONVERSION FROM STRING

S = [ i for i in S ] # Have to be an array for util .

prune

return { ’S ’:S , ’C ’:C , ’ C0 ’: C0 , ’ C1 ’: C1 , ’ C2 ’: C2

}

50

51

52

53

54

55

56

57

58

59

60

61

62

63

64

65

66

67

68

69

70

71

72

73

74

75

76

77

208

def decrypt ( self , pp , sk , ct ) :

policy = util . createPolicy ( sk [ ’ Policy ’ ])
z = util . getCoefficients ( policy )
# print ("\ n \ n THE COEFF - LIST IS " , z ,"\ n \ n ")

pruned_list = util . prune ( policy , ct [ ’S ’ ])
# print ("\ n \ n THE PRUNED - LIST IS " , pruned_list ,"\

n \ n ")

if ( pruned_list == False ) :
return group . init ( GT ,1)

B = group . init ( GT ,1) # the identity element of GT
for i in range (0 , len ( pruned_list ) ) :

x = pruned_list [ i ]. getAttribute ( ) # without the

underscore

y = pruned_list [ i ]. getAttributeAndIndex ( ) #

with the underscore

B *= ( pair ( sk [ ’ K0 ’ ][ y ] , ct [ ’ C0 ’ ]) * pair ( sk [ ’
K1 ’ ][ y ] , ct [ ’ C1 ’ ][ x ]) / pair ( ct [ ’ C2 ’ ][ x ] , sk
[ ’ K2 ’ ][ y ] ) ) ** z [ y ]

return ct [ ’C ’] / B

def randomMessage ( self ) :

return group . random ( GT )

78

79

80

81

82

83

84

85

86

87

88

89

90

91

92

93

94

95

96

97

98

99

100

101

102 def main () :

103

104

105

106

107

108

109

curve = ’ MNT224 ’

groupObj = PairingGroup ( curve )
scheme = KPABE_RW12 ( groupObj )
# print (" Setup (" , curve ,") ")

ID = InitBenchmark ()

209

110

111

112

113

114

115

116

117

118

119

120

121

122

123

124

125

126

127

128

129

130

131

132

133

134

135

136

137

138

139

140

141

142

143

144

startAll ( ID )
( pp , mk ) = scheme . setup ()
EndBenchmark ( ID )

# print (" The Public Parameters are " , pp )
# print (" And the Master Key is " , mk )
# print (" Done !\ n ")
box1 = getResAndClear ( ID , " Setup ( " + curve + " ) " , " Done

! " )

# - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - -

policy = ’ (123 (cid:32) or (cid:32) 444) (cid:32) and (cid:32) (231 (cid:32) or (cid:32) 999) ’
# print (" Keygen (" , policy ,") ")

ID = InitBenchmark ()
startAll ( ID )
sk = scheme . keygen ( pp , mk , policy )
EndBenchmark ( ID )

# print (" The secret key is " , sk )
# print (" Done !\ n ")
box2 = getResAndClear ( ID , " Keygen ( " + policy + " ) " ,

" Done ! " )

# - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - -

m = group . random ( GT )
# print (" Encrypting the message " , m )
S = { ’ 123 ’ , ’ 842 ’ ,
# print (" Encrypt (" , str ( S ) ,") ")

’ 231 ’ , ’ 384 ’}

ID = InitBenchmark ()
startAll ( ID )
ct = scheme . encrypt ( pp ,m , S )
EndBenchmark ( ID )

210

145

146

147

148

149

150

151

152

153

154

155

156

157

158

159

160

161

162

163

164

165

# print (" The ciphertext is " , ct )
# print (" Done !\ n ")
box3 = getResAndClear ( ID , " Encrypt ( " + str ( S ) + " ) " , "

Done ! " )

# - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - -

# print (" Decrypt ")

ID = InitBenchmark ()
startAll ( ID )
res = scheme . decrypt ( pp , sk , ct )
EndBenchmark ( ID )

# print (" The resulting ciphertext is " , res )
if res == m :

fin = " Successful (cid:32) Decryption (cid:32) :) "

else :

fin = " Failed (cid:32) Decryption (cid:32) :( "

box4 = getResAndClear ( ID , " Decrypt " , fin )

print ( formatNice ( box1 , box2 , box3 , box4 ) )

166
167 if __name__ == ’ __main__ ’:

168

169

debug = True
main ()

C.2 CP-ABE scheme of Sec. 6.2

1 ’’’
2 Rouselakis - Waters Unbounded Ciphertext - Policy

Attribute - Based Encryption

3

4 | From :
5 | Published in :
6 | Available from :
7 | Notes :

8

211

9 * type :
key )
10 * setting :

order
11 * assumption :

attribute - based encryption ( public

bilinear pairing group of prime

complex q - type assumption

12
13 : Authors :
14 : Date :
15 ’’’

Yannis Rouselakis

02/12

16
17 from toolbox . pairinggroup import *
18 from charm . cryptobase import *
19 from toolbox . secretutil import SecretUtil
20 from toolbox . ABEnc import *
21 from BenchmarkFunctions import *

22
23 debug = False
24 class CPABE_RW12 ( ABEnc ) :

25

26

27

28

29

30

31

32

33

34

35

36

37

38

39

def __init__ ( self , groupObj , verbose = False ) :

ABEnc . __init__ ( self )
global util , group
group = groupObj
util = SecretUtil ( group , verbose )

# Defining a function to pick explicit exponents in

the group

def exp ( self , value ) :

return group . init ( ZR , value )

def setup ( self ) :

# Due to assymmetry in the groups we prefer most

of the terms to be in G1

g = group . random ( G2 )
g2 , u , h , w , v = group . random ( G1 ) , group . random (
G1 ) , group . random ( G1 ) , group . random ( G1 ) , group
. random ( G1 )

alpha = group . random ( )

212

40

41

42

43

44

45

46

47

48

49

50

51

52

53

54

55

56

57

58

59

60

61

62

63

64

65

66

67

68

69

egg = pair ( g2 , g ) ** alpha
pp = { ’g ’:g , ’ g2 ’: g2 , ’u ’:u , ’h ’:h , ’w ’:w , ’v ’:v ,

’ egg ’: egg }

mk = { ’ alpha ’: g2 ** alpha }
return ( pp , mk )

def keygen ( self , pp , mk , S ) :

# S is a list of attributes written as STRINGS i .

e . { ’1 ’ , ’2 ’ , ’3 ’ ,...}

r = group . random ( )
K0 = mk [ ’ alpha ’] * ( pp [ ’w ’ ]** r )
K1 = pp [ ’g ’ ]** r

vR = pp [ ’v ’ ]** r

K2 , K3 = {} , {}
for i in S :

ri = group . random ( )
K2 [ i ] = pp [ ’g ’ ]** ri
K3 [ i ] = ( pp [ ’u ’ ]** self . exp ( int ( i ) ) * pp [ ’h ’ ]) **
ri * vR # NOTICE THE CONVERSION FROM STRING
TO INT

S = [ s for s in S ] # Have to be an array for util .

prune

return { ’S ’:S , ’ K0 ’: K0 , ’ K1 ’: K1 , ’ K2 ’: K2 , ’ K3 ’:

K3 }

def encrypt ( self , pp , message , policy_str ) :

s = group . random ()

policy = util . createPolicy ( policy_str )
a_list = util . getAttributeList ( policy )
# print ("\ n \ n THE A - LIST IS " , a_list ,"\ n \ n ")
shares = util . calculateSharesDict (s , policy ) #

These are correctly set to be exponents in Z_p

C = message * ( pp [ ’ egg ’ ]** s )

213

C0 = pp [ ’g ’ ]** s

C1 , C2 , C3 = {} , {} , {}
for i in a_list :

inti = int ( util . strip_index ( i ) ) # NOTICE THE

CONVERSION FROM STRING TO INT
# print ( ’ The exponent is ’, inti )
ti = group . random ()
C1 [ i ] = pp [ ’w ’ ]** shares [ i ] * pp [ ’v ’ ]** ti
C2 [ i ] = ( pp [ ’u ’ ]** self . exp ( inti ) * pp [ ’h ’ ]) ** ti
C3 [ i ] = pp [ ’g ’ ]** ti

return { ’ Policy ’: policy_str , ’C ’:C , ’ C0 ’: C0 , ’ C1

’: C1 , ’ C2 ’: C2 , ’ C3 ’: C3 }

def decrypt ( self , pp , sk , ct ) :

policy = util . createPolicy ( ct [ ’ Policy ’ ])
z = util . getCoefficients ( policy )
# print ("\ n \ n THE COEFF - LIST IS " , z ,"\ n \ n ")

pruned_list = util . prune ( policy , sk [ ’S ’ ])
# print ("\ n \ n THE PRUNED - LIST IS " , pruned_list ,"\

n \ n ")

if ( pruned_list == False ) :
return group . init ( GT ,1)

B = group . init ( GT ,1)
for i in range ( len ( pruned_list ) ) :

x = pruned_list [ i ]. getAttribute ( ) # without the

underscore

y = pruned_list [ i ]. getAttributeAndIndex ( ) #

with the underscore

# print (x , y )
B *= ( pair ( ct [ ’ C1 ’ ][ y ] , sk [ ’ K1 ’ ]) * pair ( ct [
’ C2 ’ ][ y ] , sk [ ’ K2 ’ ][ x ]) / pair ( sk [ ’ K3 ’ ][ x ] ,
ct [ ’ C3 ’ ][ y ]) ) ** z [ y ]

70

71

72

73

74

75

76

77

78

79

80

81

82

83

84

85

86

87

88

89

90

91

92

93

94

95

96

97

98

99

214

return ct [ ’C ’] * B / pair ( sk [ ’ K0 ’] , ct [ ’ C0 ’ ])

def randomMessage ( self ) :

return group . random ( GT )

100

101

102

103

104

105
106 def main () :

107

108

109

110

111

112

113

114

115

116

117

118

119

120

121

122

123

124

125

126

127

128

129

130

131

132

133

134

curve = ’ MNT224 ’

groupObj = PairingGroup ( curve )
scheme = CPABE_RW12 ( groupObj )
# print (" Setup (" , curve ,") ")

ID = InitBenchmark ()
startAll ( ID )
( pp , mk ) = scheme . setup ()
EndBenchmark ( ID )

# print (" The Public Parameters are " , pp )
# print (" And the Master Key is " , mk )
# print (" Done !\ n ")
box1 = getResAndClear ( ID , " Setup ( " + curve + " ) " , " Done

! " )

# - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - -

S = { ’ 123 ’ , ’ 842 ’ ,
# print (" Keygen (" , str ( S ) ,") ")

’ 231 ’ , ’ 384 ’}

ID = InitBenchmark ()
startAll ( ID )
sk = scheme . keygen ( pp , mk , S )
EndBenchmark ( ID )

# print (" The secret key is " , sk )
# print (" Done !\ n ")

215

135

136

137

138

139

140

141

142

143

144

145

146

147

148

149

150

151

152

153

154

155

156

157

158

159

160

161

162

163

164

165

166

167

168

169

box2 = getResAndClear ( ID , " Keygen ( " + str ( S ) + " ) " ,

" Done ! " )

# - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - -

m = group . random ( GT )
policy = ’ (123 (cid:32) or (cid:32) 444) (cid:32) and (cid:32) (231 (cid:32) or (cid:32) 999) ’
# print (" Encrypt (" , policy ,") ")

ID = InitBenchmark ()
startAll ( ID )
ct = scheme . encrypt ( pp ,m , policy )
EndBenchmark ( ID )

# print (" The ciphertext is " , ct )
# print (" Done !\ n ")
box3 = getResAndClear ( ID , " Encrypt ( " + policy + " ) " , "

Done ! " )

# - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - -

# print (" Decrypt ")

ID = InitBenchmark ()
startAll ( ID )
res = scheme . decrypt ( pp , sk , ct )
EndBenchmark ( ID )

# print (" The resulting ciphertext is " , res )
if res == m :

fin = " Successful (cid:32) Decryption (cid:32) :) "

else :

fin = " Failed (cid:32) Decryption (cid:32) :( "

box4 = getResAndClear ( ID , " Decrypt " , fin )

print ( formatNice ( box1 , box2 , box3 , box4 ) )

216

170 if __name__ == ’ __main__ ’:

171

172

debug = True
main ()

C.3 MA-CP-ABE scheme of Sec. 6.3

1 ’’’
2 Rouselakis - Waters Unbounded Multi - Authority

Ciphertext - Policy Attribute - Based Encryption

3
4 | From :
5 | Published in :
6 | Available from :
7 | Notes :

8
9 * type :
key )
10 * setting :

order
11 * assumption :

attribute - based encryption ( public

bilinear pairing group of prime

complex q - type assumption

12
13 : Authors :
14 : Date :
15 ’’’

Yannis Rouselakis

11/12

16
17 from toolbox . pairinggroup import *
18 from charm . cryptobase import *
19 from toolbox . secretutil import SecretUtil
20 from toolbox . ABEnc import *
21 from BenchmarkFunctions import *

22

23 debug = False
24 class MAABE_RW12 () :

25

26

27

28

29

def randomMessage ( self ) :

return group . random ( GT )

217

30

31

32

33

34

35

36

37

38

39

40

41

42

43

44

45

46

47

48

49

50

51

52

53

54

55

56

57

58

59

60

61

62

63

64

65

# Defining a function to pick explicit exponents in

the group

def exp ( self , value ) :

return group . init ( ZR , value )

def getAuth ( self , x ) :
i = x . find ( " @ " )
if ( i == -1) :

print ( " Error : (cid:32) No (cid:32) @ (cid:32) char (cid:32) in (cid:32) [ auth@attr ] (cid:32) name " )
return

j = x . find ( " _ " )
if ( j == -1) :

return x [ i +1:]

else :

return x [ i +1: j ]

def getAttr ( self , attrWithUnderscore ) :
i = attrWithUnderscore . rfind ( " _ " )
if ( i == -1) :

return attrWithUnderscore

else :

return attrWithUnderscore [: i ]

def __init__ ( self , groupObj , verbose = False ) :

global util , group
group = groupObj
util = SecretUtil ( group , verbose )

def GlobalSetup ( self ) :

g1 = group . random ( G1 )
g2 = group . random ( G2 )
egg = pair ( g1 , g2 )
H = lambda x : group . hash (x , G2 )
F = lambda x : group . hash (x , G2 )
gp = { ’ g1 ’: g1 , ’ g2 ’: g2 , ’ egg ’: egg , ’H ’:H , ’F ’: F }

218

66

67

68

69

70

71

72

73

74

75

76

77

78

79

80

81

82

83

84

85

86

87

88

89

90

91

92

93

94

95

96

97

return gp

def AuthSetup ( self , gp , name ) :

alpha , y = group . random () , group . random ()
egga = gp [ ’ egg ’ ]** alpha
gy = gp [ ’ g1 ’ ]** y
pk = { ’ name ’: name , ’ egga ’: egga , ’ gy ’: gy }
sk = { ’ name ’: name , ’ alpha ’: alpha , ’y ’: y }
return ( pk , sk )

def KeyGenOne ( self , gp , gid , sk , attr ) :

# the

authority ’s name is included in the secret key

# check here if gid name is legal

# checking if attribute is legal
if ( sk [ ’ name ’] != self . getAuth ( attr ) ) :

print ( " Error : (cid:32) Attribute (cid:32) " , attr , " (cid:32) does (cid:32) not (cid:32)

belong (cid:32) to (cid:32) authority (cid:32) " , sk [ ’ name ’ ])

return

t = group . random ()
K = gp [ ’ g2 ’ ]** sk [ ’ alpha ’] * gp [ ’H ’ ]( gid ) ** sk [ ’y ’]

* gp [ ’F ’ ]( attr ) ** t

# K = gp [ ’ g2 ’]** sk [ ’ alpha ’] * gp [ ’ F ’]( attr ) ** t
KP = gp [ ’ g1 ’ ]** t

return { ’ user ’: gid , ’ auth ’: sk [ ’ name ’] , ’ attr ’:

attr , ’K ’:K , ’ KP ’: KP }

def KeyGen ( self , gp , gid , authSkChain , attributes ) :

# check here if gid name is legal

sks = {}
for attr in attributes :

auth = self . getAuth ( attr )

219

sk = self . KeyGenOne ( gp , gid , authSkChain [ auth ] ,

attr )
sks [ attr ] = sk

return { ’ GID ’: gid , ’ Attributes ’: attributes , ’

Chain ’: sks }

def Encrypt ( self , gp , pks , message , policy_str ) :

s = group . random ()
w = group . init ( ZR , 0) # 0 to be shared

# secret to be shared

policy = util . createPolicy ( policy_str )
a_list = util . getAttributeList ( policy )
# print ("\ n \ n THE A - LIST IS " , a_list ,"\ n \ n ")
# for i in a_list :
# print ( self . getAuth ( i ) )

secretShares = util . calculateSharesDict (s , policy
) # These are correctly set to be exponents in
Z_p

zeroShares = util . calculateSharesDict (w , policy )

C0 = message * ( gp [ ’ egg ’ ]** s )

C1 , C2 , C3 , C4 = {} , {} , {} , {}
for i in a_list :

auth = self . getAuth ( i )
attr = self . getAttr ( i ) # take out the possible

underscore

tx = group . random ()
C1 [ i ] = gp [ ’ egg ’ ]** secretShares [ i ] * pks [ auth ][

’ egga ’ ]** tx

C2 [ i ] = gp [ ’ g1 ’ ]**( - tx )
C3 [ i ] = pks [ auth ][ ’ gy ’ ]** tx * gp [ ’ g1 ’ ]**

zeroShares [ i ]

C4 [ i ] = gp [ ’F ’ ]( attr ) ** tx

98

99

100

101

102

103

104

105

106

107

108

109

110

111

112

113

114

115

116

117

118

119

120

121

122

123

124

125

126

127

220

128

129

130

131

132

133

134
135 #

136

137

return { ’ Policy ’: policy_str , ’ C0 ’: C0 , ’ C1 ’: C1 , ’

C2 ’: C2 , ’ C3 ’: C3 , ’ C4 ’: C4 }

def Decrypt ( self , gp , sk_chain , ct ) :
hgid = gp [ ’H ’ ]( sk_chain [ ’ GID ’ ])

policy = util . createPolicy ( ct [ ’ Policy ’ ])
z = util . getCoefficients ( policy )
print ("\ n \ n THE COEFF - LIST IS " , z ,"\ n \ n ")

pruned_list = util . prune ( policy , sk_chain [ ’

Attributes ’ ])

138 #

print ("\ n \ n THE PRUNED - LIST IS " , pruned_list ,"\ n \

n ")

139

140

141

142

143

144

145

146

147

148

149

150

151

152

if ( pruned_list == False ) :
return group . init ( GT ,1)

B = group . init ( GT ,1)
for i in range ( len ( pruned_list ) ) :

x = pruned_list [ i ]. getAttribute ( ) # without the

underscore

y = pruned_list [ i ]. getAttributeAndIndex ( ) #

with the underscore

# print (x , y )
# print ( z [ y ])
B *= ( ct [ ’ C1 ’ ][ y ] * pair ( ct [ ’ C2 ’ ][ y ] , sk_chain
[ ’ Chain ’ ][ x ][ ’K ’ ]) * pair ( ct [ ’ C3 ’ ][ y ] , hgid )
* pair ( sk_chain [ ’ Chain ’ ][ x ][ ’ KP ’] , ct [ ’ C4 ’

][ y ] ) ) ** z [ y ]

return ct [ ’ C0 ’ ]/ B

153 def prettyPrint ( initStr , myDict , tab = " " ) :
typesEnum = [ " ZP " , " G1 " , " G2 " , " GT " ]
if ( len ( initStr ) >0) :

154

155

156

print ( initStr )

221

157

158

159

160

161

162

163

164

165

166

167

168

169

170

for (k , v ) in myDict . items () :
if ( isinstance (v , dict ) ) :

print ( tab , k , " : (cid:32) " , type ( v ) )
prettyPrint ( " " , v , tab + " (cid:32) (cid:32) (cid:32) (cid:32) " )

elif ( isinstance (v , str ) ) :
print ( tab , k , " : (cid:32) " , v )
elif ( isinstance (v , set ) ) :
print ( tab , k , " : (cid:32) " , v )

elif ( isinstance (v , pairing ) ) :

print ( tab , k , " : (cid:32) " , typesEnum [ v . type ])

else :

print ( tab , k , " : (cid:32) " , type ( v ) )

if ( tab == " " ) :
print ( " \ n " )

171
172 def main () :

173

174

175

176

177

178

179

180

181

182

183

184

185

186

187

188

189

190

191

192

curve = ’ MNT224 ’

groupObj = PairingGroup ( curve )
scheme = MAABE_RW12 ( groupObj )
print ( " Curve (cid:32) = (cid:32) " , curve )

ID = InitBenchmark ()
startAll ( ID )
gp = scheme . GlobalSetup ()
EndBenchmark ( ID )
boxGS = getResAndClear ( ID , " GSetup ( " + curve + " ) " , "

Done ! " )

# prettyPrint (" The global parameters are " , gp )

pks , sks = {} , {}

ID = InitBenchmark ()
startAll ( ID )
( pk , sk ) = scheme . AuthSetup ( gp , " UT " )
EndBenchmark ( ID )

222

193

194

195

196

197

198

199

200

201

202

203

204

205

206

207

208

209

210

211

212

213

214

215

216

217

218

219

220

221

222

223

224

boxAS = getResAndClear ( ID , " ASetup ( " + " UT " + " ) " ,

" Done ! " )

pks [ pk [ ’ name ’ ]] = pk
sks [ sk [ ’ name ’ ]] = sk

( pk , sk ) = scheme . AuthSetup ( gp , " OU " )
pks [ pk [ ’ name ’ ]] = pk
sks [ sk [ ’ name ’ ]] = sk

# prettyPrint (" The authority public key chain is " ,

pks )

# prettyPrint (" The authority secret key chain is " ,

sks )

ID = InitBenchmark ()
startAll ( ID )
key = scheme . KeyGen ( gp , " YANNIS " , sks , { " STUDENT@UT

" , " PHD@UT " })
EndBenchmark ( ID )
boxKG = getResAndClear ( ID , " KeyGen " , " Done ! " )

# prettyPrint (" The secret key is " , key )

m = scheme . randomMessage ()
policy = ’( STUDENT@UT (cid:32) or (cid:32) PROFESSOR@OU ) (cid:32) and (cid:32) (

STUDENT@UT (cid:32) or (cid:32) MASTERS@OU ) ’

ID = InitBenchmark ()
startAll ( ID )
ct = scheme . Encrypt ( gp , pks , m , policy )
EndBenchmark ( ID )
boxEC = getResAndClear ( ID , " Encrypt " , " Done ! " )

# prettyPrint (" The ciphertext is " , ct )

ID = InitBenchmark ()

223

225

226

227

228

229

230

231

232

233

234

235

236

237

238

startAll ( ID )
res = scheme . Decrypt ( gp , key , ct )
EndBenchmark ( ID )

if res == m :

fin = " Successful (cid:32) Decryption (cid:32) :) "

else :

fin = " Failed (cid:32) Decryption (cid:32) :( "

boxDE = getResAndClear ( ID , " Decrypt " , fin )

# print ( fin )

print ( formatNice ( boxGS , boxAS , boxKG , boxEC , boxDE ) )

239
240 if __name__ == ’ __main__ ’:

241

242

debug = True
main ()

C.4

Implementation of Dual Vector Spaces

1 ’’’
2 Class to create the Dual Pairing Vector Spaces

3
4 : Authors :
5 : Date :
6 ’’’

Yannis Rouselakis

4/24/12

7
8 from toolbox . pairinggroup import *
9 from charm . cryptobase import *

10

11 debug = False
12 class DualVectorSpace () :

13

14

15

16

def __init__ ( self , groupObj , dim , psiSet = 0) :

global group
group = groupObj

# we will use Charm to do

the modular arithmetic for us

224

17

18

19

20

21

22

23

24

25

26

27

28

29

30

31

32

33

34

35

36

37

38

39

40

41

42

43

44

45

46

# global Base
# global Psi
d_i d * _i

# a 2 x dim x dim matrix

# the common inner product of all

if ( type ( psiSet ) == int ) :

self . Psi = group . random ( ZR )

else :

self . Psi = psiSet
self . Base = [ None ]*2
self . Base [0] = self . createRandomMatrix ( dim )
self . Base [1] = self . gaussElimin ( self . Base [0])

def getVector ( self , b , i ) :
return self . Base [ b ][ i ]

def getPsi ( self ) :
return self . Psi

def createRandomMatrix ( self , dim ) :

# this

function will return a random matrix in Z_p of
dimension dim x dim
return [ [ group . random ( ZR ) for i in range (0 , dim ) ]

for j in range (0 , dim ) ]

def gaussElimin ( self , mat ) :

work = [ ([ mat [ i ][ j ] for j in range (0 , len ( mat ) ) ]
+ [( self . Psi if ( i == j ) else group . init ( ZR , 0) )
for j in range (0 , len ( mat ) ) ] ) for i in range

(0 , len ( mat [0]) ) ]

# self . printOneBasis ( work )

(h , w ) = ( len ( work ) , len ( work [0]) )

# making it upper triangular
for i in range (0 , h ) :

for i2 in range ( i +1 , h ) :

225

47

48

49

50

51

52

53

54

55

56

57

58

59

60

61

62

63

64

65

66

67

68

69

70

71

72

73

74

75

76

77

78

79

80

c = work [ i2 ][ i ] / work [ i ][ i ]

# I should

check here for singular matrices ( no : negl

prob )

for j in range (i , w ) :

work [ i2 ][ j ] -= work [ i ][ j ] * c

# print ("")
# self . printOneBasis ( work )

# backsubstitution
for i in range (h -1 , 0 -1 , -1) :

# Normalize row i
c = work [ i ][ i ]
for j in range (i , w ) :

work [ i ][ j ] /= c

for i2 in range (0 , i ) :

c = work [ i2 ][ i ]
for j in range (i , w ) :

work [ i2 ][ j ] -= c * work [ i ][ j ]

# print ("")
# self . printOneBasis ( work )

# transposing + cropping
result = [ [ work [ i ][ j ] for i in range (0 , h ) ] for j

in range ( int ( w /2) , w ) ]

# print ("")
# self . printOneBasis ( result )
return result

def printBases ( self , full = False ) :

for b in range (0 ,2) :

if b ==0:

print ( " Normal (cid:32) Basis : " )

226

81

82

83

84

85

86

87

88

89

90

91

92

93

94

95

96

97

98

99

100

101

102

103

104

105

106

107

108

109

110

111

112

113

114

115

116

else :

print ( " Star (cid:32) Basis : " )

self . printOneBasis ( self . Base [ b ] , full )

def printOneBasis ( self , mat , full = False ) :

if full :

print ( mat [ i ])

else :

for i in range (0 , len ( mat ) ) :

bigStr = " [ "
for j in range (0 , len ( mat [ i ]) ) :
cut = ( int ( mat [ i ][ j ]) > 999)

smallStr = str ( int ( mat [ i ][ j ]) % 1000)
extraSp = 3 - len ( smallStr )

if cut :

bigStr += " .. "
for k in range (0 , extraSp ) :

bigStr += " 0 "

else :

bigStr += " (cid:32) (cid:32) "
for k in range (0 , extraSp ) :

bigStr += " (cid:32) "

bigStr += smallStr

if j !=( len ( mat [ i ]) -1) :

bigStr += " ,(cid:32) "

else :

bigStr += " ] "

print ( bigStr )

def checkOrthogonality ( self ) :

dim = len ( self . Base [0][0]) # getting the

dimension

227

res = [ [ group . init ( ZR , 0) for i in range (0 , dim ) ]

for j in range (0 , dim ) ]

# matrix multiplication ( the naive way )
for i in range (0 , dim ) :

for j in range (0 , dim ) :

curr = group . init ( ZR , 0)
for k in range (0 , dim ) :

curr += self . Base [0][ i ][ k ] * self . Base [1][ j

][ k ]

res [ i ][ j ] = curr

print ( " B (cid:32) times (cid:32) transpose (cid:32) B * " )
self . printOneBasis ( res , False )

117

118

119

120

121

122

123

124

125

126

127

128

129

130
131 def main () :

132

133

134

135

136

137

groupObj = PairingGroup ( ’ MNT224 ’)
DV = DualVectorSpace ( groupObj ,10)

DV . printBases ()

DV . checkOrthogonality () # visual check ;)

138
139 if __name__ == ’ __main__ ’:

140

141

debug = True
main ()

228

Index

ABE, 59–68

Ciphertext-Policy, 60
Key-Policy, 61
Multi-Authority, 63

Abstract, v
Access Structures, 24
Acknowledgments, iv
Appendices, 189
Attribute-Based Encryption,

see ABE

Bibliography, 243
Bilinear Groups, 40–55

Composite Order, 42
Prime Order, 41

Bounded Leakage Model, 31

Ciphertext-Policy ABE, see ABE
Composite Order Bilinear Groups,
see Bilinear Groups

Continual Leakage Model, 31
CP-ABE, see ABE

Elliptic Curves, 51–55
Exposure - Resilient Cryptography,

30

229

IBE, 57–59
Idenity-Based Encryption, see IBE

Key-Policy ABE, see ABE
KP-ABE, see ABE

Large Universe ABE, 65
Linear Secret-Sharing Schemes, 25

MA-CP-ABE, see ABE
Multi-Authority ABE, see ABE
Multi-Authority Attributes, 27

Nominal Semi-Functionality, 36

“Only Computation Leaks”, 30

Prime Order Bilinear Groups,

see Bilinear Groups

Semi-Functionality, 35
Small Universe ABE, 65

Unbounded ABE, 66

Bibliography

[1] A. Akavia, S. Goldwasser, and V. Vaikuntanathan. Simultaneous hard-

core bits and cryptography against memory attacks.

In TCC, pages

474–495, 2009.

[2] Joseph A. Akinyele, Matthew Green, and Avi Rubin. Charm: A frame-

work for rapidly prototyping cryptosystems. Cryptology ePrint Archive,

Report 2011/617, 2011. http://eprint.iacr.org/.

[3] Sattam S. Al-Riyami, John Malone-Lee, and Nigel P. Smart. Escrow-

free encryption supporting cryptographic workﬂow.

Int. J. Inf. Sec.,

5(4):217–229, 2006.

[4] J. Alwen, Y. Dodis, M. Naor, G. Segev, S. Walﬁsh, and D. Wichs. Public

- key encryption in the bounded - retrieval model.

In EUROCRYPT,

pages 113–134, 2010.

[5] J. Alwen, Y. Dodis, and D. Wichs. Leakage-resilient public-key cryp-

tography in the bounded-retrieval model.

In CRYPTO, pages 36–54,

2009.

230

[6] J. Alwen and L. Ibraimi. Leakage resilient ciphertext-policy attribute-

based encryption. manuscript, 2010.

[7] Walid Bagga, Reﬁk Molva, and Stefano Crosta. Policy-based encryption

schemes from bilinear pairings. In ASIACCS, page 368, 2006.

[8] Manuel Barbosa and Pooya Farshim. Secure cryptographic workﬂow in

the standard model. In INDOCRYPT, pages 379–393, 2006.

[9] Amos Beimel. Secure Schemes for Secret Sharing and Key Distribution.

PhD thesis, Dept. of Computer Science, Technion, 1996.

[10] M. Bellare, B. Waters, and S. Yilek.

Identity-based encryption secure

under selective opening attack. In TCC, 2011.

[11] John Bethencourt, Amit Sahai, and Brent Waters. Ciphertext-policy

attribute-based encryption.

In IEEE Symposium on Security and Pri-

vacy, pages 321–334, 2007.

[12] E. Biham, Y. Carmeli, and A. Shamir. Bug attacks.

In CRYPTO,

pages 221–240, 2008.

[13] E. Biham and A. Shamir. Diﬀerential fault analysis of secret key cryp-

tosystems. In CRYPTO, pages 513–525, 1997.

[14] I. Blake, G. Seroussi, N. Smart, and J. W. S. Cassels. Advances in

Elliptic Curve Cryptography (London Mathematical Society Lecture Note

Series). Cambridge University Press, New York, NY, USA, 2005.

231

[15] Ian F. Blake, G. Seroussi, and N. P. Smart. Elliptic curves in cryptog-

raphy. Cambridge University Press, New York, NY, USA, 1999.

[16] A. Boldyreva, S. Fehr, and A. O’Neill. On notions of security for deter-

ministic encryption, and eﬃcient constructions without random oracles.

In CRYPTO, pages 335–359, 2008.

[17] D. Boneh and X. Boyen.

Secure identity based encryption without

random oracles. In CRYPTO, pages 443–459, 2004.

[18] D. Boneh and D. Brumley. Remote timing attacks are practical. Com-

puter Networks, 48(5):701–716, 2005.

[19] D. Boneh, R. A. DeMillo, and R. J. Lipton. On the importance of

checking cryptographic protocols for faults.

In EUROCRYPT, pages

37–51, 1997.

[20] D. Boneh and M. Franklin.

Identity-based encryption from the weil

pairing. In CRYPTO, pages 213–229, 2001.

[21] Dan Boneh and Xavier Boyen. Eﬃcient selective-id secure identity-

based encryption without random oracles.

In EUROCRYPT, pages

223–238, 2004.

[22] Dan Boneh and Matthew K. Franklin. Identity-based encryption from

the weil pairing. SIAM J. Comput., 32(3):586–615, 2003.

extended

abstract in Crypto 2001.

232

[23] Dan Boneh, Craig Gentry, and Michael Hamburg. Space-eﬃcient iden-

tity based encryption without pairings. In FOCS, pages 647–657, 2007.

[24] Dan Boneh, Amit Sahai, and Brent Waters. Functional encryption:

Deﬁnitions and challenges. In TCC, pages 253–273, 2011.

[25] Dan Boneh and Brent Waters. Conjunctive, subset, and range queries

on encrypted data. In TCC, pages 535–554, 2007.

[26] Robert W. Bradshaw, Jason E. Holt, and Kent E. Seamons. Conceal-

ing complex policies with hidden credentials.

In ACM Conference on

Computer and Communications Security, pages 146–157, 2004.

[27] Z. Brakerski and S. Goldwasser. Circular and leakage resilient public-key

encryption under subgroup indistinguishability (or: Quadratic residuos-

ity strikes back). In CRYPTO, pages 1–20, 2010.

[28] Z. Brakerski, Y. T. Kalai, J. Katz, and V. Vaikuntanathan. Overcoming

the hole in the bucket: Public-key cryptography resilient to continual

memory leakage. In FOCS, pages 501–510, 2010.

[29] R. Canetti, Y. Dodis, S. Halevi, E. Kushilevitz, and A. Sahai. Exposure-

resilient functions and all-or-nothing transforms.

In EUROCRYPT,

pages 453–469, 2000.

[30] D. Cash, Y. Z. Ding, Y. Dodis, W. Lee, R. J. Lipton, and S. Walﬁsh.

Intrusion-resilient key exchange in the bounded retrieval model.

In

TCC, pages 479–498, 2007.

233

[31] Certivox. Miracl crypto sdk.

https://certivox.com/solutions/

miracl-crypto-sdk/.

[32] Charm. http://www.charm-crypto.com.

[33] Melissa Chase. Multi-authority attribute based encryption.

In TCC,

pages 515–534, 2007.

[34] Melissa Chase and Sherman S. M. Chow. Improving privacy and secu-

rity in multi-authority attribute-based encryption. In ACM Conference

on Computer and Communications Security, pages 121–130, 2009.

[35] Ling Cheung and Calvin C. Newport. Provably secure ciphertext policy

abe. In ACM Conference on Computer and Communications Security,

pages 456–465, 2007.

[36] S. Chow, Y. Dodis, Y. Rouselakis, and B. Waters. Practical leakage-

resilient identity-based encryption from simple assumptions.

In ACM

Conference on Computer and Communications Security, pages 152–161,

2010.

[37] Cliﬀord Cocks. An identity based encryption scheme based on quadratic

residues. In IMA Int. Conf., pages 360–363, 2001.

[38] D. Di Crescenzo, R. J. Lipton, and S. Walﬁsh. Perfectly secure password

protocols in the bounded retrieval model. In TCC, pages 225–244, 2006.

234

[39] Y. Dodis, K. Haralambiev, A. Lopez-Alt, and D. Wichs. Cryptography

against continuous memory attacks. In FOCS, pages 511–520, 2010.

[40] Y. Dodis, Y. Kalai, and S. Lovett. On cryptography with auxiliary

input. In STOC, pages 621–630, 2009.

[41] Y. Dodis and K. Pietrzak. Leakage-resilient pseudorandom functions

and side-channel attacks on feistel networks. In CRYPTO, pages 21–40,

2010.

[42] Y. Dodis, A. Sahai, and A. Smith. On perfect and adaptive security

in exposure-resilient cryptography.

In EUROCRYPT, pages 301–324,

2001.

[43] S. Dziembowski. Intrusion-resilience via the bounded-storage model. In

TCC, pages 207–224, 2006.

[44] S. Dziembowski and K. Pietrzak. Intrusion-resilient secret sharing. In

FOCS, pages 227–237, 2007.

[45] S. Dziembowski and K. Pietrzak. Leakage-resilient cryptography.

In

FOCS, pages 293–302, 2008.

[46] S. Faust, E. Kiltz, K. Pietrzak, and G. N. Rothblum. Leakage-resilient

signatures. In TCC, pages 343–360, 2010.

[47] David Mandell Freeman. Converting pairing-based cryptosystems from

composite-order groups to prime-order groups. In EUROCRYPT, pages

44–61, 2010.

235

[48] Steven D. Galbraith, Kenneth G. Paterson, Nigel P. Smart, and Nigel P.

Smart. Pairings for cryptographers. In Discrete Applied Mathematics,

2008.

[49] K. Gandolﬁ, C. Mourtel, and F. Olivier. Electromagnetic analysis:

Concrete results. In CHES, pages 251–261, 2001.

[50] Sanjam Garg, Craig Gentry, Shai Halevi, Amit Sahai, and Brent Wa-

ters. Attribute-based encryption for circuits from multilinear maps. In

CRYPTO, 2013.

[51] Sanjam Garg, Craig Gentry, Amit Sahai, and Brent Waters. Witness

encryption and its applications. In STOC, pages 467–476, 2013.

[52] C. Gentry and S. Halevi. Hierarchical identity based encryption with

polynomially many levels. In TCC, pages 437–456, 2009.

[53] Craig Gentry. Practical identity-based encryption without random ora-

cles. In EUROCRYPT, pages 445–464, 2006.

[54] S. Goldwasser and G. Rothblum. Securing computation against contin-

uous leakage. In CRYPTO, pages 59–79, 2010.

[55] Sergey Gorbunov, Vinod Vaikuntanathan, and Hoeteck Wee. Predicate

encryption for circuits. In STOC, 2013.

[56] Vipul Goyal, Abhishek Jain, Omkant Pandey, and Amit Sahai. Bounded

ciphertext policy attribute based encryption. In ICALP (2), pages 579–

591, 2008.

236

[57] Vipul Goyal, Omkant Pandey, Amit Sahai, and Brent Waters. Attribute

- based encryption for ﬁne - grained access control of encrypted data.

In ACM Conference on Computer and Communications Security, pages

89–98, 2006.

[58] A. Halderman, S. Schoen, N. Heninger, W. Clarkson, W. Paul, J. Ca-

landrino, A. Feldman, J. Applebaum, and E. Felten. Lest we remember:

Cold boot attacks on encryption keys. In USENIX Security Symposium,

pages 45–60, 2008.

[59] Y. Ishai, A. Sahai, and D. Wagner. Private circuits: Securing hardware

against probing attacks. In CRYPTO, pages 463–481, 2003.

[60] A. Juma and Y. Vahlis. On protecting cryptographic keys against side-

channel attacks. In CRYPTO, pages 41–58, 2010.

[61] J. Kamp and D. Zuckerman. Deterministic extractors for bit-ﬁxing

sources and exposure-resilient cryptography.

In FOCS, pages 92–101,

2003.

[62] Mauricio Karchmer, Avi Wigderson, and Avi Wigderson. On span

programs.

In Structure in Complexity Theory Conference, pages 102–

111, 1993.

[63] J. Katz and V. Vaikuntanathan. Signature schemes with bounded leak-

age resilience. In ASIACRYPT, pages 703–720, 2009.

237

[64] Jonathan Katz, Amit Sahai, and Brent Waters. Predicate encryption

supporting disjunctions, polynomial equations, and inner products.

In

EUROCRYPT, pages 146–162, 2008.

[65] P. C. Kocher. Timing attacks on implementations of diﬃe-hellman, rsa,

dss, and other systems. In CRYPTO, pages 104–113, 1996.

[66] P. C. Kocher, J. Jaﬀe, and B. Jun. Diﬀerential power analysis.

In

CRYPTO, pages 388–397, 1999.

[67] Arjen K. Lenstra, Eric R. Verheul, and Eric R. Verheul.

Selecting

cryptographic key sizes.

In Public Key Cryptography, pages 446–465,

2000.

[68] A. B. Lewko, T. Okamoto, A. Sahai, K. Takashima, and B. Waters.

Fully secure functional encryption: Attribute-based encryption and (hi-

erarchical) inner product encryption.

In EUROCRYPT, pages 62–91,

2010.

[69] Allison Lewko. Functional Encryption: New Proof Techniques and Ad-

vancing Capabilities. PhD thesis, The University of Texas at Austin,

2012.

[70] Allison B. Lewko. Tools for simulating features of composite order

bilinear groups in the prime order setting.

In EUROCRYPT, pages

318–335, 2012.

238

[71] Allison B. Lewko, Yannis Rouselakis, and Brent Waters. Achieving

leakage resilience through dual system encryption.

In TCC, pages 70–

88, 2011.

[72] Allison B. Lewko and Brent Waters. New techniques for dual system

encryption and fully secure hibe with short ciphertexts. In TCC, pages

455–479, 2010.

[73] Allison B. Lewko and Brent Waters. Decentralizing attribute-based

encryption. In EUROCRYPT, pages 568–588, 2011.

[74] Allison B. Lewko and Brent Waters. Unbounded hibe and attribute-

based encryption. In EUROCRYPT, pages 547–567, 2011.

[75] Allison B. Lewko and Brent Waters. Why proving hibe systems secure

is diﬃcult. IACR Cryptology ePrint Archive, 2013:68, 2013.

[76] Ben Lynn. The stanford pairing based crypto library. http://crypto.

stanford.edu/pbc.

[77] S. Micali and L. Reyzin. Physically observable cryptography. In TCC,

pages 278–296, 2004.

[78] Gerome Miklau and Dan Suciu. Controlling access to published data

using cryptography. In VLDB, pages 898–909, 2003.

[79] Atsuko Miyaji, Masaki Nakabayashi, and Shunzo Takano. Characteriza-

tion of elliptic curve traces under fr-reduction. In ICISC, pages 90–108,

2000.

239

[80] M. Naor and G. Segev. Public-key cryptosystems resilient to key leak-

age. In CRYPTO, pages 18–35, 2009.

[81] P. Q. Nguyen and I. Shparlinski. The insecurity of the digital signature

algorithm with partially known nonces. J. Cryptology, 15(3):151–176,

2002.

[82] Noam Nisan. Extracting randomness: How and why a survey. In IEEE

Conference on Computational Complexity, pages 44–58, 1996.

[83] National Institute of Standards and Technology. Digital signature stan-

dard (dss), June 2009. http://csrc.nist.gov/publications/fips/

fips186-3/fips_186-3.pdf.

[84] Tatsuaki Okamoto and Katsuyuki Takashima. Homomorphic encryp-

tion and signatures from vector decomposition. In Pairing, pages 57–74,

2008.

[85] Tatsuaki Okamoto and Katsuyuki Takashima. Hierarchical predicate

encryption for inner-products. In ASIACRYPT, pages 214–231, 2009.

[86] Tatsuaki Okamoto and Katsuyuki Takashima. Fully secure functional

encryption with general relations from the decisional linear assumption.

In CRYPTO, pages 191–208, 2010.

[87] Tatsuaki Okamoto and Katsuyuki Takashima. Adaptively attribute-

hiding (hierarchical) inner product encryption. In EUROCRYPT, pages

591–608, 2012.

240

[88] Tatsuaki Okamoto and Katsuyuki Takashima. Fully secure unbounded

inner-product and attribute-based encryption.

In ASIACRYPT, pages

349–366, 2012.

[89] Tatsuaki Okamoto and Katsuyuki Takashima. Decentralized attribute-

based signatures. In Public Key Cryptography, pages 125–142, 2013.

[90] Rafail Ostrovsky, Amit Sahai, and Brent Waters. Attribute-based en-

cryption with non-monotonic access structures. In ACM Conference on

Computer and Communications Security, pages 195–203, 2007.

[91] Dan Page, Nigel P. Smart, Frederik Vercauteren, and Frederik Ver-

cauteren. A comparison of mnt curves and supersingular curves.

In

IACR Cryptology ePrint Archive, page 165, 2004.

[92] Omkant Pandey and Yannis Rouselakis. Property preserving symmetric

encryption. In EUROCRYPT, pages 375–391, 2012.

[93] C. Petit, F.X. Standaert, O. Pereira, T. Malkin, and M. Yung. A

block cipher based pseudo random number generator secure against side-

channel key recovery. In ASIACCS, pages 56–65, 2008.

[94] K. Pietrzak. A leakage-resilient mode of operation. In EUROCRYPT,

pages 462–482, 2009.

[95] Matthew Pirretti, Patrick Traynor, Patrick McDaniel, and Brent Waters.

Secure attribute-based systems. In ACM Conference on Computer and

Communications Security, pages 99–112, 2006.

241

[96] J. Quisquater and D. Samyde. Electromagnetic analysis (ema): Mea-

sures and counter-measures for smart cards. In E-smart, pages 200–210,

2001.

[97] Yannis Rouselakis and Brent Waters. Eﬃcient large universe multi -

authority attribute - based encryption. Manuscript, 2012.

[98] Yannis Rouselakis and Brent Waters. Practical constructions and new

proof methods for large universe attribute-based encryption.

In ACM

Conference on Computer and Communications Security, 2013.

[99] A. Sahai and B. Waters. Fuzzy identity-based encryption.

In EURO-

CRYPT, pages 457–473, 2005.

[100] Adi Shamir.

Identity-based cryptosystems and signature schemes.

In

CRYPTO, pages 47–53, 1984.

[101] Adi Shamir.

Identity-based cryptosystems and signature schemes.

In

CRYPTO, pages 47–53, 1984.

[102] Emily Shen, Elaine Shi, and Brent Waters. Predicate privacy in encryp-

tion systems. In TCC, pages 457–473, 2009.

[103] Elaine Shi and Brent Waters. Delegating capabilities in predicate en-

cryption systems. In ICALP (2), pages 560–578, 2008.

[104] Victor Shoup. Lower bounds for discrete logarithms and related prob-

lems. In EUROCRYPT, pages 256–266, 1997.

242

[105] Nigel P. Smart. Access control using pairing based cryptography.

In

CT-RSA, pages 111–121, 2003.

[106] Source code of our constructions. www.cs.utexas.edu/~jrous.

[107] F.X. Standaert, T. Malkin, and M. Yung. A uniﬁed framework for the

analysis of side-channel key recovery attacks. In EUROCRYPT, pages

443–461, 2009.

[108] Lawrence C. Washington. Elliptic Curves: Number Theory and Cryp-

tography, Second Edition. Chapman & Hall/CRC, 2 edition, 2008.

[109] B. Waters. Functional encryption for regular languages. In CRYPTO,

pages 218–235, 2012.

[110] Brent Waters. Eﬃcient identity-based encryption without random ora-

cles. In EUROCRYPT, pages 114–127, 2005.

[111] Brent Waters. Dual system encryption: Realizing fully secure ibe and

hibe under simple assumptions. In CRYPTO, pages 619–636, 2009.

[112] Brent Waters. Ciphertext-policy attribute-based encryption: An ex-

pressive, eﬃcient, and provably secure realization. In Public Key Cryp-

tography, pages 53–70, 2011.

243

Vita

Ioannis “Yannis” Rouselakis was born in Athens, Greece on September 24,

1982, the son of Zoumpoulia I. Kriara and Konstantinos I. Rouselakis. Orig-

inally from Ierapetra, Crete, Yannis spent most of his childhood in Athens.

He received his B.E. degree in Electrical and Computer Engineering from the

National Technical University of Athens in 2007 with grade 9.74/10. He be-

gan his doctoral studies at the University of Texas at Austin in the spring of

2008.

Email address: johnysrouss@gmail.com

This dissertation was typeset with LATEX† by the author.

†LATEX is a document preparation system developed by Leslie Lamport as a special

version of Donald Knuth’s TEX Program.

244
