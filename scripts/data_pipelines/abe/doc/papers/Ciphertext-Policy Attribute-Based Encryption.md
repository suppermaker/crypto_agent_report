# Ciphertext-Policy Attribute-Based Encryption

Ciphertext-Policy Attribute-Based Encryption

John Bethencourt
Carnegie Mellon University
bethenco@cs.cmu.edu

Amit Sahai
UCLA
sahai@cs.ucla.edu

Brent Waters
SRI International
bwaters@csl.sri.com

Abstract

In several distributed systems a user should only be
able to access data if a user posses a certain set of cre-
dentials or attributes. Currently, the only method for
enforcing such policies is to employ a trusted server to
store the data and mediate access control. However, if
any server storing the data is compromised, then the
con(cid:12)dentiality of the data will be compromised. In this
paper we present a system for realizing complex access
control on encrypted data that we call Ciphertext-Policy
Attribute-Based Encryption. By using our techniques
encrypted data can be kept con(cid:12)dential even if the stor-
age server is untrusted; moreover, our methods are
secure against collusion attacks. Previous Attribute-
Based Encryption systems used attributes to describe
the encrypted data and built policies into user’s keys;
while in our system attributes are used to describe a
user’s credentials, and a party encrypting data deter-
mines a policy for who can decrypt. Thus, our meth-
ods are conceptually closer to traditional access control
methods such as Role-Based Access Control (RBAC).
In addition, we provide an implementation of our sys-
tem and give performance measurements.

1

Introduction

In many situations, when a user encrypts sensitive
data, it is imperative that she establish a speci(cid:12)c ac-
cess control policy on who can decrypt this data. For
example, suppose that the FBI public corruption of-
(cid:12)ces in Knoxville and San Francisco are investigating
an allegation of bribery involving a San Francisco lob-
byist and a Tennessee congressman. The head FBI
agent may want to encrypt a sensitive memo so that
only personnel that have certain credentials or at-
tributes can access it. For instance, the head agent
may specify the following access structure for accessing
this information: ((\Public Corruption Office"
AND (\Knoxville" OR \San Francisco")) OR

(management-level > 5) OR \Name: Charlie
Eppes").
By this, the head agent could mean that the memo
should only be seen by agents who work at the public
corruption o(cid:14)ces at Knoxville or San Francisco, FBI
o(cid:14)cials very high up in the management chain, and a
consultant named Charlie Eppes.

As illustrated by this example, it can be crucial that
the person in possession of the secret data be able to
choose an access policy based on speci(cid:12)c knowledge of
the underlying data. Furthermore, this person may
not know the exact identities of all other people who
should be able to access the data, but rather she may
only have a way to describe them in terms of descriptive
attributes or credentials.

Traditionally, this type of expressive access control
is enforced by employing a trusted server to store data
locally. The server is entrusted as a reference monitor
that checks that a user presents proper certi(cid:12)cation be-
fore allowing him to access records or (cid:12)les. However,
services are increasingly storing data in a distributed
fashion across many servers. Replicating data across
several locations has advantages in both performance
and reliability. The drawback of this trend is that it is
increasingly di(cid:14)cult to guarantee the security of data
using traditional methods; when data is stored at sev-
eral locations, the chances that one of them has been
compromised increases dramatically. For these reasons
we would like to require that sensitive data is stored in
an encrypted form so that it will remain private even
if a server is compromised.

Most existing public key encryption methods allow
a party to encrypt data to a particular user, but are
unable to e(cid:14)ciently handle more expressive types of en-
crypted access control such as the example illustrated
above.

Our contribution.
In this work, we provide the (cid:12)rst
construction of a ciphertext-policy attribute-based en-
cryption (CP-ABE) to address this problem, and give
the (cid:12)rst construction of such a scheme. In our system,

Authorized licensed use limited to: Univ of Calif Los Angeles. Downloaded on July 27, 2009 at 19:33 from IEEE Xplore.  Restrictions apply. 

2007 IEEE Symposium on Security and Privacy(SP'07)0-7695-2848-1/07 $20.00  © 2007a user’s private key will be associated with an arbi-
trary number of attributes expressed as strings. On
the other hand, when a party encrypts a message in our
system, they specify an associated access structure over
attributes. A user will only be able to decrypt a cipher-
text if that user’s attributes pass through the cipher-
text’s access structure. At a mathematical level, ac-
cess structures in our system are described by a mono-
tonic \access tree", where nodes of the access struc-
ture are composed of threshold gates and the leaves
describe attributes. We note that AND gates can be
constructed as n-of-n threshold gates and OR gates
as 1-of-n threshold gates. Furthermore, we can handle
more complex access controls such as numeric ranges
by converting them to small access trees (see discussion
in the implementation section for more details).

Our techniques. At a high level, our work is sim-
ilar to the recent work of Sahai and Waters [24] and
Goyal et al. [15] on key-policy attribute based encryp-
tion (KP-ABE), however we require substantially new
techniques. In key-policy attribute based encryption,
ciphertexts are associated with sets of descriptive at-
tributes, and users’ keys are associated with policies
(the reverse of our situation). We stress that in key-
policy ABE, the encryptor exerts no control over who
has access to the data she encrypts, except by her choice
of descriptive attributes for the data. Rather, she must
trust that the key-issuer issues the appropriate keys
In
to grant or deny access to the appropriate users.
other words, in [24, 15], the \intelligence" is assumed
to be with the key issuer, and not the encryptor. In our
setting, the encryptor must be able to intelligently de-
cide who should or should not have access to the data
that she encrypts. As such, the techniques of [24, 15]
do not apply to our setting, and we must develop new
techniques.

At a technical level, the main objective that we must
attain is collusion-resistance: If multiple users collude,
they should only be able to decrypt a ciphertext if at
least one of the users could decrypt it on their own. In
particular, referring back to the example from the be-
ginning of this Introduction, suppose that an FBI agent
that works in the terrorism o(cid:14)ce in San Francisco col-
ludes with a friend who works in the public corruption
o(cid:14)ce in New York. We do not want these colluders to
be able to decrypt the secret memo by combining their
attributes. This type of security is the sine qua non of
access control in our setting.

In the work of [24, 15], collusion resistance is in-
sured by using a secret-sharing scheme and embedding
independently chosen secret shares into each private
key. Because of the independence of the randomness

used in each invocation of the secret sharing scheme,
collusion-resistance follows. In our scenario, users’ pri-
vate keys are associated with sets of attributes instead
of access structures over them, and so secret sharing
schemes do not apply.

Instead, we devise a novel private key randomization
technique that uses a new two-level random masking
methodology. This methodology makes use of groups
with e(cid:14)ciently computable bilinear maps, and it is the
key to our security proof, which we give in the generic
bilinear group model [6, 28].

Finally, we provide an implementation of our system
to show that our system performs well in practice. We
provide a description of both our API and the structure
of our implementation. In addition, we provide several
techniques for optimizing decryption performance and
measure our performance features experimentally.

Organization. The remainder of our paper is struc-
tured as follows. In Section 2 we discuss related work.
In Section 3 we our de(cid:12)nitions and give background
on groups with e(cid:14)ciently computable bilinear maps.
We then give our construction in Section 4. We then
present our implementation and performance measure-
ments in Section 5. Finally, we conclude in Section 6.

2 Related Work

Sahai and Waters [24] introduced attribute-based
encryption (ABE) as a new means for encrypted ac-
cess control. In an attribute-based encryption system
ciphertexts are not necessarily encrypted to one par-
ticular user as in traditional public key cryptography.
Instead both users’ private keys and ciphertexts will be
associated with a set of attributes or a policy over at-
tributes. A user is able to decrypt a ciphertext if there
is a \match" between his private key and the cipher-
text. In their original system Sahai and Waters pre-
sented a Threshold ABE system in which ciphertexts
were labeled with a set of attributes S and a user’s pri-
vate key was associated with both a threshold param-
eter k and another set of attributes S 0. In order for a
user to decrypt a ciphertext at least k attributes must
overlap between the ciphertext and his private keys.
One of the primary original motivations for this was
to design an error-tolerant (or Fuzzy) identity-based
encryption [27, 7, 12] scheme that could use biometric
identities.

The primary drawback of the Sahai-Waters [24]
threshold ABE system is that the threshold semantics
are not very expressive and therefore are limiting for
designing more general systems. Goyal et al.
intro-
duced the idea of a more general key-policy attribute-

Authorized licensed use limited to: Univ of Calif Los Angeles. Downloaded on July 27, 2009 at 19:33 from IEEE Xplore.  Restrictions apply. 

2007 IEEE Symposium on Security and Privacy(SP'07)0-7695-2848-1/07 $20.00  © 2007In their construction a ci-
based encryption system.
phertext is associated with a set of attributes and a
user’s key can be associated with any monotonic tree-
access structure. 1 The construction of Goyal et al.
can be viewed as an extension of the Sahai-Waters tech-
niques where instead of embedding a Shamir [26] secret
sharing scheme in the private key, the authority embeds
a more general secret sharing scheme for monotonic ac-
cess trees. Goyal et. al. also suggested the possibility
of a ciphertext-policy ABE scheme, but did not o(cid:11)er
any constructions.
Pirretti et al.

[23] gave an implementation of
the threshold ABE encryption system, demonstrated
di(cid:11)erent applications of attribute-based encryption
schemes and addressed several practical notions such as
key-revocation. In recent work, Chase [11] gave a con-
struction for a multi-authority attribute-based encryp-
tion system, where each authority would administer a
di(cid:11)erent domain of attributes. The primary challenge
in creating multi-authority ABE is to prevent collusion
attacks between users that obtain key components from
di(cid:11)erent authorities. While the Chase system used the
threshold ABE system as its underlying ABE system at
each authority, the problem of multi-authority ABE is
in general orthogonal to (cid:12)nding more expressive ABE
systems.

In addition, there is a long history of access control
for data that is mediated by a server. See for exam-
ple,
[18, 14, 30, 20, 16, 22] and the references therein.
We focus on encrypted access control, where data is
protected even if the server storing the data is compro-
mised.

Collusion Resistance and Attribute-Based En-
cryption The de(cid:12)ning property of Attribute-Based
Encryption systems are their resistance to collusion
attacks. This property is critical for building cryp-
tographic access control systems; otherwise, it is im-
possible to guarantee that a system will exhibit the
desired security properties as there will exist devastat-
ing attacks from an attacker that manages to get a hold
of a few private keys. While we might consider ABE
systems with di(cid:11)erent (cid:13)avors of expressibility, prior
work [24, 15] made it clear that collusion resistance
is a required property of any ABE system.

Before attribute-based encryption was introduced
there were other systems that attempted to address
access control of encrypted data [29, 8] by using se-
cret sharing schemes
[17, 9, 26, 5, 3] combined with
identity-based encryption; however, these schemes did
not address resistance to collusion attacks. Recently,

1Goyal et al. show in addition how to construct a key-policy

ABE scheme for any linear secret sharing scheme.

Kapadia, Tsang, and Smith [19] gave a cryptographic
access control scheme that employed proxy servers.
Their work explored new methods for employing proxy
servers to hide policies and use non-monontonic access
control for small universes of attributes. We note that
although they called this scheme a form of CP-ABE,
the scheme does not have the property of collusion re-
sistance. As such, we believe that their work should not
be considered in the class of attribute-based encryption
systems due to its lack of security against collusion at-
tacks.

3 Background

We (cid:12)rst give formal de(cid:12)nitions for the security
of ciphertext policy attribute based encryption (CP-
ABE). Next, we give background information on bilin-
ear maps. Like the work of Goyal et al. [15] we de(cid:12)ne
an access structure and use it in our security de(cid:12)ni-
tions. However, in these de(cid:12)nitions the attributes will
describe the users and the access structures will be used
to label di(cid:11)erent sets of encrypted data.

3.1 De(cid:12)nitions

De(cid:12)nition 1 (Access Structure [1]) Let
fP1; P2; : : : ; Png be a set of parties. A collection
A (cid:18) 2fP1;P2;:::;Png is monotone if 8B; C : if B 2 A and
B (cid:18) C then C 2 A. An access structure (respectively,
monotone access structure) is a collection (respec-
tively, monotone collection) A of non-empty subsets
of fP1; P2; : : : ; Png, i.e., A (cid:18) 2fP1;P2;:::;Pngnf;g. The
sets in A are called the authorized sets, and the sets
not in A are called the unauthorized sets.

In our context, the role of the parties is taken by
the attributes. Thus, the access structure A will con-
tain the authorized sets of attributes. We restrict our
attention to monotone access structures. However, it
is also possible to (ine(cid:14)ciently) realize general access
structures using our techniques by having the not of an
attribute as a separate attribute altogether. Thus, the
number of attributes in the system will be doubled.
From now on, unless stated otherwise, by an access
structure we mean a monotone access structure.

An ciphertext-policy attribute based encryption
scheme consists of four fundamental algorithms: Setup,
Encrypt, KeyGen, and Decrypt. In addition, we allow
for the option of a (cid:12)fth algorithm Delegate.

Setup. The setup algorithm takes no input other
than the implicit security parameter.
It outputs the
public parameters PK and a master key MK.

Authorized licensed use limited to: Univ of Calif Los Angeles. Downloaded on July 27, 2009 at 19:33 from IEEE Xplore.  Restrictions apply. 

2007 IEEE Symposium on Security and Privacy(SP'07)0-7695-2848-1/07 $20.00  © 2007encryption

Encrypt(PK; M; A). The
algorithm
takes as input the public parameters PK, a message
M , and an access structure A over the universe of
attributes. The algorithm will encrypt M and produce
a ciphertext CT such that only a user that possesses a
set of attributes that satis(cid:12)es the access structure will
be able to decrypt the message. We will assume that
the ciphertext implicitly contains A.

Key Generation(MK; S). The key generation al-
gorithm takes as input the master key MK and a set of
attributes S that describe the key. It outputs a private
key SK.

Decrypt(PK; CT; SK). The decryption algorithm
takes as input the public parameters PK, a ciphertext
CT, which contains an access policy A, and a private
key SK, which is a private key for a set S of attributes.
If the set S of attributes satis(cid:12)es the access structure
A then the algorithm will decrypt the ciphertext and
return a message M .

Delegate(SK; ~S). The delegate algorithm takes as
input a secret key SK for some set of attributes S and
a set ~S (cid:18) S. It output a secret key ~SK for the set of
attributes ~S.

We now describe a security model for ciphertext-
policy ABE schemes. Like identity-based encryption
schemes [27, 7, 12] the security model allows the ad-
versary to query for any private keys that cannot be
used to decrypt the challenge ciphertext. In CP-ABE
the ciphertexts are identi(cid:12)ed with access structures and
the private keys with attributes. It follows that in our
security de(cid:12)nition the adversary will choose to be chal-
lenged on an encryption to an access structure A(cid:3) and
can ask for any private key S such that S does not
satisfy S(cid:3). We now give the formal security game.

Security Model for CP-ABE

Setup. The challenger runs the Setup algorithm and
gives the public parameters, PK to the adversary.

Phase 2. Phase 1 is repeated with the restriction that
none of sets of attributes Sq1+1; : : : ; Sq satisfy the
access structure corresponding to the challenge.

Guess. The adversary outputs a guess b0 of b.

The advantage of an adversary A in this game is
de(cid:12)ned as Pr[b0 = b] (cid:0) 1
2 . We note that the model
can easily be extended to handle chosen-ciphertext at-
tacks by allowing for decryption queries in Phase 1 and
Phase 2.

De(cid:12)nition 2 An ciphertext-policy attribute-based en-
cryption scheme is secure if all polynomial time adver-
saries have at most a negligible advantage in the above
game.

3.2 Bilinear Maps

We present a few facts related to groups with e(cid:14)-

ciently computable bilinear maps.

Let G0 and G1 be two multiplicative cyclic groups
of prime order p. Let g be a generator of G0 and e be
a bilinear map, e : G0 (cid:2) G0 ! G1. The bilinear map e
has the following properties:

1. Bilinearity:

for all u; v 2 G0 and a; b 2 Zp, we

have e(ua; vb) = e(u; v)ab.
2. Non-degeneracy: e(g; g) 6= 1.
We say that G0 is a bilinear group if the group op-
eration in G0 and the bilinear map e : G0 (cid:2) G0 ! G1
are both e(cid:14)ciently computable. Notice that the map
e is symmetric since e(ga; gb) = e(g; g)ab = e(gb; ga).

4 Our Construction

In this section we provide the construction of our
system. We begin by describing the model of access
trees and attributes for respectively describing cipher-
texts and private keys. Next, we give the description
of our scheme. Finally, we follow with a discussion of
security, e(cid:14)ciency, and key revocation. We provide our
proof of security in Appendix A.

Phase 1. The adversary makes repeated private keys
corresponding to sets of attributes S1; : : : ; Sq1 .

4.1 Our Model

Challenge. The adversary submits two equal length
messages M0 and M1. In addition the adversary
gives a challenge access structure A(cid:3) such that
none of the sets S1; : : : ; Sq1 from Phase 1 satisfy
the access structure. The challenger (cid:13)ips a random
coin b, and encrypts Mb under A(cid:3). The ciphertext
CT(cid:3) is given to the adversary.

In our construction private keys will be identi(cid:12)ed
with a set S of descriptive attributes. A party that
wishes to encrypt a message will specify through an
access tree structure a policy that private keys must
satisfy in order to decrypt.

Each interior node of the tree is a threshold gate and
(We note

the leaves are associated with attributes.

Authorized licensed use limited to: Univ of Calif Los Angeles. Downloaded on July 27, 2009 at 19:33 from IEEE Xplore.  Restrictions apply. 

2007 IEEE Symposium on Security and Privacy(SP'07)0-7695-2848-1/07 $20.00  © 2007that this setting is very expressive. For example, we
can represent a tree with \AND" and \OR" gates by
using respectively 2 of 2 and 1 of 2 threshold gates.) A
user will be able to decrypt a ciphertext with a given
key if and only if there is an assignment of attributes
from the private key to nodes of the tree such that the
tree is satis(cid:12)ed. We use the same notation as [15] to
describe the access trees, even though in our case the
attributes are used to identify the keys (as opposed to
the data).

Access tree T . Let T be a tree representing an ac-
cess structure. Each non-leaf node of the tree repre-
sents a threshold gate, described by its children and
If numx is the number of chil-
a threshold value.
dren of a node x and kx is its threshold value, then
0 < kx (cid:20) numx. When kx = 1, the threshold gate is
an OR gate and when kx = numx, it is an AND gate.
Each leaf node x of the tree is described by an attribute
and a threshold value kx = 1.

To facilitate working with the access trees, we de(cid:12)ne
a few functions. We denote the parent of the node x
in the tree by parent(x). The function att(x) is de(cid:12)ned
only if x is a leaf node and denotes the attribute asso-
ciated with the leaf node x in the tree. The access tree
T also de(cid:12)nes an ordering between the children of ev-
ery node, that is, the children of a node are numbered
from 1 to num. The function index(x) returns such
a number associated with the node x. Where the in-
dex values are uniquely assigned to nodes in the access
structure for a given key in an arbitrary manner.

Satisfying an access tree. Let T be an access tree
with root r. Denote by Tx the subtree of T rooted at
the node x. Hence T is the same as Tr.
If a set of
attributes (cid:13) satis(cid:12)es the access tree Tx, we denote it as
Tx((cid:13)) = 1. We compute Tx((cid:13)) recursively as follows.
If x is a non-leaf node, evaluate Tx0 ((cid:13)) for all children
x0 of node x. Tx((cid:13)) returns 1 if and only if at least
kx children return 1.
If x is a leaf node, then Tx((cid:13))
returns 1 if and only if att(x) 2 (cid:13).

4.2 Our Construction

Let G0 be a bilinear group of prime order p, and let
g be a generator of G0. In addition, let e : G0 (cid:2) G0 !
G1 denote the bilinear map. A security parameter, (cid:20),
will determine the size of the groups. We also de(cid:12)ne
the Lagrange coe(cid:14)cient (cid:1)i;S for i 2 Zp and a set, S,
of elements in Zp: (cid:1)i;S(x) =
x(cid:0)j
i(cid:0)j . We will
additionally employ a hash function H : f0; 1g(cid:3) ! G0
that we will model as a random oracle. The function

j2S;j6=i

Q

will map any attribute described as a binary string to
a random group element. Our construction follows.

Setup. The setup algorithm will choose a bilinear
group G0 of prime order p with generator g. Next
it will choose two random exponents (cid:11); (cid:12) 2 Zp. The
public key is published as:

PK = G0; g; h = g(cid:12); f = g1=(cid:12); e(g; g)(cid:11)

and the master key MK is ((cid:12); g(cid:11)). (Note that f is used
only for delegation.)

Encrypt(PK; M; T ). The encryption algorithm en-
crypts a message M under the tree access structure T .
The algorithm (cid:12)rst chooses a polynomial qx for each
node x (including the leaves) in the tree T . These
polynomials are chosen in the following way in a top-
down manner, starting from the root node R. For each
node x in the tree, set the degree dx of the polynomial
qx to be one less than the threshold value kx of that
node, that is, dx = kx (cid:0) 1.

Starting with the root node R the algorithm chooses
a random s 2 Zp and sets qR(0) = s. Then, it chooses
dR other points of the polynomial qR randomly to
de(cid:12)ne it completely. For any other node x, it sets
qx(0) = qparent(x)(index(x)) and chooses dx other points
randomly to completely de(cid:12)ne qx.

Let, Y be the set of leaf nodes in T . The ciphertext
is then constructed by giving the tree access structure
T and computing

CT =

(cid:0)

T ; ~C = M e(g; g)(cid:11)s; C = hs;
8y 2 Y : Cy = gqy(0); C 0

y = H(att(y))qy(0)

:

(cid:1)

KeyGen(MK; S). The key generation algorithm
will take as input a set of attributes S and output a
key that identi(cid:12)es with that set. The algorithm (cid:12)rst
chooses a random r 2 Zp, and then random rj 2 Zp
for each attribute j 2 S. Then it computes the key as

SK =

(cid:0)

D = g((cid:11)+r)=(cid:12);
8j 2 S : Dj = gr (cid:1) H(j)rj ; D0

j = grj

:

(cid:1)

Delegate(SK; ~S). The delegation algorithm takes in
a secret key SK, which is for a set S of attributes, and
another set ~S such that ~S (cid:18) S. The secret key is of
the form SK = (D; 8j 2 S : Dj; D0
j). The algorithm
chooses random ~r and ~rk8k 2 ~S. Then it creates a new
secret key as

~SK = ( ~D = Df ~r;

8k 2 ~S :

~Dk = Dkg ~rH(k)~rk ; ~D0

k = D0

kg ~rk ):

Authorized licensed use limited to: Univ of Calif Los Angeles. Downloaded on July 27, 2009 at 19:33 from IEEE Xplore.  Restrictions apply. 

2007 IEEE Symposium on Security and Privacy(SP'07)0-7695-2848-1/07 $20.00  © 2007The resulting secret key ~SK is a secret key for the
set ~S. Since the algorithm re-randomizes the key, a
delegated key is equivalent to one received directly from
the authority.

Decrypt(CT; SK). We specify our decryption pro-
cedure as a recursive algorithm. For ease of exposition
we present the simplest form of the decryption algo-
rithm and discuss potential performance improvements
in the next subsection.
de(cid:12)ne
(cid:12)rst

algorithm
a
DecryptNode(CT; SK; x) that takes as input a ci-
phertext CT = (T ; ~C; C; 8y 2 Y : Cy; C 0
y), a private
key SK, which is associated with a set S of attributes,
and a node x from T .

recursive

We

If the node x is a leaf node then we let i = att(x)

and de(cid:12)ne as follows: If i 2 S, then

DecryptNode(CT; SK; x) =

=

e(Di; Cx)
e(D0
i; C 0
x)
gr (cid:1) H(i)ri ; hqx(0)
(cid:0)
e(gri ; H(i)qx(0))

e

(cid:1)

= e(g; g)rqx(0):

If i =2 S, then we de(cid:12)ne DecryptNode(CT; SK; x) = ?.
We now consider the recursive case when x is a
non-leaf node. The algorithm DecryptNode(CT; SK; x)
then proceeds as follows: For all nodes z that are chil-
dren of x, it calls DecryptNode(CT; SK; z) and stores
the output as Fz. Let Sx be an arbitrary kx-sized set
of child nodes z such that Fz 6= ?. If no such set ex-
ists then the node was not satis(cid:12)ed and the function
returns ?.

Otherwise, we compute

Fx =

(0)

i;S

0
x

(cid:1)
z

F

;

where

i=index(z)
0
x=findex(z):z2Sxg

S

Yz2Sx

Yz2Sx

Yz2Sx

Yz2Sx

=

=

=

(e(g; g)r(cid:1)qz (0))

(cid:1)

i;S

0
x

(0)

(e(g; g)r(cid:1)qparent(z)(index(z)))

(cid:1)

i;S

0
x

(0)

(by construction)

e(g; g)

r(cid:1)qx(i)(cid:1)(cid:1)

(0)

i;S

0
x

= e(g; g)r(cid:1)qx(0)

(using polynomial interpolation)

and return the result.
Now that we

have

de(cid:12)ned

function
DecryptNode, we can de(cid:12)ne the decryption algo-
rithm. The algorithm begins by simply calling the
function on the root node R of the tree T . If the tree is
satis(cid:12)ed by S we set A = DecryptNode(CT; SK; r) =

our

e(g; g)rqR(0) = e(g; g)rs. The algorithm now decrypts
by computing

~C=(e(C; D)=A) = ~C=

e

(cid:16)

(cid:16)

hs; g((cid:11)+r)=(cid:12)

=e(g; g)rs

= M:

(cid:17)

(cid:17)

4.3 Discussion

We now provide a brief discussion about the security
intuition for our scheme (a full proof is given in Ap-
pendix A), our scheme’s e(cid:14)ciency, and how we might
handle key revocation.

Security intuition. As in previous attribute-based
encryption schemes the main challenge in designing our
scheme was to prevent against attacks from colluding
users. Like the scheme of Sahai and Waters [24] our
solution randomizes users private keys such that they
cannot be combined; however, in our solution the secret
sharing must be embedded into the ciphertext instead
to the private keys.
In order to decrypt an attacker
clearly must recover e(g; g)(cid:11)s. In order to do this the
attacker must pair C from the ciphertext with the D
component from some user’s private key. This will re-
sult in the desired value e(g; g)(cid:11)s, but blinded by some
value e(g; g)rs. This value can be blinded out if and
only if enough the user has the correct key compo-
nents to satisfy the secret sharing scheme embedded in
the ciphertext. Collusion attacks won’t help since the
blinding value is randomized to the randomness from
a particular user’s private key.

While we described our scheme to be secure against
chosen plaintext attacks, the security of our scheme
can e(cid:14)ciently be extended to chosen ciphertext at-
tacks by applying a random oracle technique such as
that of the the Fujisaki-Okamoto transformation [13].
Alternatively, we can leverage the delegation mecha-
nism of our scheme and apply the Cannetti, Halevi,
and Katz [10] method for achieving CCA-security.

E(cid:14)ciency. The e(cid:14)ciencies of the key generation and
encryption algorithms are both fairly straightforward.
The encryption algorithm will require two exponentia-
tions for each leaf in the ciphertext’s access tree. The
ciphertext size will include two group elements for each
tree leaf. The key generation algorithm requires two
exponentiations for every attribute given to the user,
and the private key consists of two group elements for
every attribute. In its simplest form, the decryption al-
gorithm could require two pairings for every leaf of the
access tree that is matched by a private key attribute
and (at most2) one exponentiation for each node along

2Fewer exponentiations may occur if there is an unsatis(cid:12)ed

internal node along the path.

Authorized licensed use limited to: Univ of Calif Los Angeles. Downloaded on July 27, 2009 at 19:33 from IEEE Xplore.  Restrictions apply. 

2007 IEEE Symposium on Security and Privacy(SP'07)0-7695-2848-1/07 $20.00  © 2007"a : 0***"

"a : *0**"

"a : **0*" "a : ***0"

Figure 1. Policy tree implementing the integer
comparison (cid:147)a < 11(cid:148).

a path from such a leaf to the root. However, there
might be several ways to satisfy a policy, so a more
intelligent algorithm might try to optimize along these
lines. In our implementation description in Section 5
we described various performance enhancements.

Key-revocation and numerical attributes. Key-
Revocation is typically a di(cid:14)cult issue in identity-
based encryption [27, 7] and related schemes. The core
challenge is that since the party encrypting the data
does not obtain the receiver’s certi(cid:12)cate on-line, he is
not able to check if the the receiving party is revoked.
In attribute-based encryption the problem is even more
tricky since several di(cid:11)erent users might match the de-
cryption policy. The usual solution is to append to
each of the identities or descriptive attributes a date
for when the attribute expires. For instance, Pirretti et
al. [23] suggest extending each attribute with an expi-
ration date. For example, instead of using the attribute
\Computer Science" we might use the attribute \Com-
puter Science: Oct 17, 2006".

This type of method has a several shortcomings.
Since the attributes incorporate an exact date there
must be agreement on this between the party encrypt-
ing the data and the key issuing authority. If we wish
for a party to be able to specify policy about revocation
dates on a (cid:12)ne-grained scale, users will be forced to go
often to the authority and maintain a large amount of
private key storage, a key for every time period.

Ideally, we would like an attribute-based encryption
system to allow a key authority to give out a single key
with some expiration date X rather than a separate key
for every time period before X. When a party encrypts
a message on some date Y , a user with a key expiring
on date X should be able to decrypt i(cid:11) X (cid:21) Y and
the rest of the policy matches the user’s attributes. In
this manner, di(cid:11)erent expiration dates can be given to
di(cid:11)erent users and there does not need to be any close

coordination between the parties encrypting data and
the authority.

This sort of functionality can be realized by extend-
ing our attributes to support numerical values and our
policies to support integer comparisons. To represent
a numerical attribute \a = k" for some n-bit integer k
we convert it into a \bag of bits" representation, pro-
ducing n (non-numerical) attributes which specify the
value of each bit in k. As an example, to give out a pri-
vate key with the 4-bit attribute \a = 9", we would in-
stead include \a : 1***", \a : *0***", \a : **0*", and
\a : ***1" in the key. We can then use policies of AND
and OR gates to implement integer comparisons over
such attributes, as shown for \a < 11" in Figure 1.
There is a direct correspondence between the bits of
the constant 11 and the choice of gates. Policies for (cid:20),
>, (cid:21), and = can be implemented similarly with at most
n gates, or possibly fewer depending on the constant.
It is also possible to construct comparisons between
two numerical attributes (rather than an attribute and
a constant) using roughly 3n gates, although it is less
clear when this would be useful in practice.

5

Implementation

In this section we discuss practical issues in imple-
menting the construction of Section 4, including several
optimizations, a description of the toolkit we have de-
veloped, and measurements of its performance.

5.1 Decryption E(cid:14)ciency Improvements

While little can be done to reduce the group opera-
tions necessary for the setup, key generation, and en-
cryption algorithms, the e(cid:14)ciency of the decryption al-
gorithm can be improved substantially with novel tech-
niques. We explain these improvements here and later
give measurements showing their e(cid:11)ects in Section 5.3.

Optimizing the decryption strategy. The recur-
sive algorithm given in Section 4 results in two pairings
for each leaf node that is matched by a private key at-
tribute, and up to one exponentiation for every node
occurring along the path from such a node to the root
(not including the root). The (cid:12)nal step after the recur-
sive portion adds an additional pairing. Of course, at
each internal node with threshold k, the results from
all but k of its children are thrown away. By consid-
ering ahead of time which leaf nodes are satis(cid:12)ed and
picking a subset of them which results in the satisfac-
tion of the entire access tree, we may avoid evaluating
DecryptNode where the result will not ultimately be
used.

Authorized licensed use limited to: Univ of Calif Los Angeles. Downloaded on July 27, 2009 at 19:33 from IEEE Xplore.  Restrictions apply. 

2007 IEEE Symposium on Security and Privacy(SP'07)0-7695-2848-1/07 $20.00  © 2007More precisely, let M be a subset of the nodes in an
access tree T . We de(cid:12)ne restrict(T ; M ) to be the ac-
cess tree formed by removing the following nodes from
T (while leaving the thresholds unmodi(cid:12)ed). First, we
remove all nodes not in M . Next we remove any node
not connected to the original root of T along with any
internal node x that now has fewer children than its
threshold kx. This is repeated until no further nodes
are removed, and the result is restrict(T ; M ). So given
an access tree T and a set of attributes (cid:13) that satis(cid:12)es
it, the natural problem is to pick a set M such that (cid:13)
satis(cid:12)es restrict(T ; M ) and the number of leaves in M
is minimized (considering pairing to be the most ex-
pensive operation). This is easily accomplished with a
straightforward recursive algorithm that makes a single
traversal of the tree. We may then use DecryptNode
on restrict(T ; M ) with the same result.

Direct computation of DecryptNode. Further
improvements may be gained by abandoning the
DecryptNode function and making more direct com-
Intuitively, we imagine (cid:13)attening out the
putations.
tree of recursive calls to DecryptNode, then combin-
ing the exponentiations into one per (used) leaf node.
Precisely, let T be an access tree with root r, (cid:13) be a
set of attributes, and M (cid:18) T be such that (cid:13) satis-
(cid:12)es restrict(T ; M ). Assume also that M is minimized
so that no internal node has more children than its
threshold. Let L (cid:18) M be the leaf nodes in M . Then
for each ‘ 2 L, we denote the path from ‘ to r as

(cid:26)(‘) = (‘; parent(‘); parent(parent(‘)); : : : r) :

Also, denote the set of siblings of a node x (including
itself) as sibs(x) = f y j parent(x) = parent(y) g. Given
this notation, we may proceed to directly compute the
result of
DecryptNode(CT; SK; r). First, for each ‘ 2 L, com-
pute z‘ as follows.

where

i=index(x)
S=f index(y) j y 2 sibs(x) g

z‘ =

(cid:1)i;S(0)

Yx2(cid:26)(‘)
x6=r

Then

further reductions (this
Merging pairings. Still
time in the number of pairings) are possible by com-
If att(‘1) =
bining leaves using the same attribute.
att(‘2) = i for some ‘1; ‘2 in L, then

z‘2

e(Di; C
e(D0

e(Di; C‘1 )
i; C 0
e(D0
) !
‘1
z‘1
)
‘1
0 z‘1
‘1
z‘1
e(Di; C
‘1
0 z‘1
e(D0
‘1

i; C

i; C

(cid:1) C

(cid:1) C

)

(cid:1)

=

=

z‘1

(cid:1)

i; C

e(Di; C
e(D0
z‘2
)
‘2
0 z‘2
‘2

)

:

) !

e(Di; C‘2 )
e(D0
i; C 0
‘2
z‘2
)
‘2
0 z‘2
‘2

)

Using this fact, we may combine all the pairings for
each distinct attribute in L, reducing the total pairings
to 2m, where m is the number of distinct attributes
appearing in L. Note, however, that the number of
exponentiations increases, and some of the exponenti-
ations must now be performed in G0 rather than G1.
Speci(cid:12)cally, if m0 is the number of leaves sharing their
attribute with at least one other leaf, we must perform
2m0 exponentiations in G0 and jLj (cid:0) m0 in G1, rather
than zero and jLj respectively. If exponentiations in G0
(an elliptic curve group) are slower than in G1 (a (cid:12)nite
(cid:12)eld of the same order), this technique has the poten-
tial to increase decryption time. We further investigate
this tradeo(cid:11) in Section 5.3.

5.2 The cpabe Toolkit

We have implemented the construction of Section 4
as a convenient set of tools we call the cpabe pack-
age [4], which has been made available on the web
under the GPL. The implementation uses the Pairing
Based Cryptography (PBC) library [21].3 The inter-
face of the toolkit is designed for straightforward invo-
cation by larger systems in addition to manual usage.
It provides four command line tools.

cpabe-setup

Generates a public key and a master key.

cpabe-keygen

Given a master key, generates a private key for a
set of attributes, compiling numerical attributes
as necessary.

DecryptNode(CT; SK; r) =

(cid:18)

Y‘2L
i=att(‘)

e(Di; C‘)
i; C 0
e(D0

‘) (cid:19)

z‘

cpabe-enc

:

Given a public key, encrypts a (cid:12)le under an access
tree speci(cid:12)ed in a policy language.

Using this method, the number of exponentiations in
the entire decryption algorithm is reduced from jM j(cid:0)1
(i.e., one for every node but the root) to jLj. The
number of pairings is 2jLj.

cpabe-dec

Given a private key, decrypts a (cid:12)le.

3PBC is in turn based on the GNU Multiple Precision arith-
metic library (GMP), a high performance arbitrary precision
arithmetic implementation suitable for cryptography.

Authorized licensed use limited to: Univ of Calif Los Angeles. Downloaded on July 27, 2009 at 19:33 from IEEE Xplore.  Restrictions apply. 

2007 IEEE Symposium on Security and Privacy(SP'07)0-7695-2848-1/07 $20.00  © 2007 
 
(cid:0) cpabe-keygen -o sara priv key pub key master key n

sysadmin it department (cid:1) office = 1431 (cid:1)(cid:2)(cid:1) hire date = (cid:1)(cid:4)(cid:3) date +%s (cid:3)

(cid:0) cpabe-keygen -o kevin priv key pub key master key n

business staff strategy team (cid:1) executive level = 7 (cid:1) n
(cid:1) office = 2362 (cid:1)(cid:2)(cid:1) hire date = (cid:1)(cid:4)(cid:3) date +%s (cid:3)

(cid:0) cpabe-enc pub key security report.pdf

(sysadmin and (hire date < 946702800 or security team)) or
(business staff and 2 of (executive level >= 5, audit group, strategy team))

Figure 2. Example usage of the cpabe toolkit. Two private keys are issued for various
sets of attributes (normal and numerical) using cpabe-keygen. A document is encrypted
under a complex policy using cpabe-enc.

The cpabe toolkit supports the numerical attributes
and range queries described in Section 4.3 and provides
a familiar language of expressions with which to specify
access policies. These features are illustrated in the
sample usage session of Figure 2.

In this example, the cpabe-keygen tool was (cid:12)rst
used to produce private keys for two new employees,
\Sara" and \Kevin". A mix of regular and numeri-
cal attributes were speci(cid:12)ed; in particular shell back-
ticks were used to store the current timestamp (in sec-
onds since 1970) in the \hire date" attribute. The
cpabe-enc tool was then used to encrypt a security
sensitive report under a complex policy (in this case
speci(cid:12)ed on the standard input). The policy allows de-
cryption by sysadmins with at least a certain seniority
(hired before January 1, 2000) and those on the secu-
rity team. Members of the business sta(cid:11) may decrypt
if they are in the audit group and the strategy team,
or if they are in one of those teams and are an execu-
tive of \level" (cid:12)ve or more. So in this example, Kevin
would be able to use the key stored as kevin priv key
to decrypt the resulting document, but Sara would not
be able to use hers to decrypt the document.

As demonstrated by this example, the policy lan-
guage allows the general threshold gates of the under-
lying scheme, but also provides AND and OR gates for
convenience. These are appropriately merged to sim-
plify the tree, that is, specifying the policy \(a and
b) and (c and d and e)" would result in a single gate.
The tools also handle compiling numerical attributes
to their \bag of bits" representation and comparisons
into their gate-level implementation.

5.3 Performance Measurements

We now provide some information on the perfor-
mance achieved by the cpabe toolkit. Figure 3 displays
measurements of private key generation time, encryp-
tion time, and decryption time produced by running
cpabe-keygen, cpabe-enc, and cpabe-dec on a range
of problem sizes. The measurements were taken on
a modern workstation.4 The implementation uses a
160-bit elliptic curve group based on the supersingular
curve y2 = x3 +x over a 512-bit (cid:12)nite (cid:12)eld. On the test
machine, the PBC library can compute pairings in ap-
proximately 5.5ms, and exponentiations in G0 and G1
take about 6.4ms and 0.6ms respectively. Randomly
selecting elements (by reading from the Linux kernel’s
/dev/urandom) is also a signi(cid:12)cant operation, requiring
about 16ms for G0 and 1.6ms for G1.

As expected, cpabe-keygen runs in time precisely
linear in the number of attributes associated with the
key it is issuing. The running time of cpabe-enc is also
almost perfectly linear with respect to the number of
leaf nodes in the access policy. The polynomial opera-
tions at internal nodes amount to a modest number of
multiplications and do not signi(cid:12)cantly contribute to
the running time. Both remain quite feasible for even
the largest problem instances.

The performance of cpabe-dec is somewhat more
interesting. It is slightly more di(cid:14)cult to measure in
the absence of a precise application, since the decryp-
tion time can depend signi(cid:12)cantly on the particular
access trees and set of attributes involved. In an at-
tempt to average over this variation, we ran cpabe-dec
on a series of ciphertexts that had been encrypted un-
der randomly generated policy trees of various sizes.

4The workstation’s processor is a 64-bit, 3.2 Ghz Pentium 4.

Authorized licensed use limited to: Univ of Calif Los Angeles. Downloaded on July 27, 2009 at 19:33 from IEEE Xplore.  Restrictions apply. 

2007 IEEE Symposium on Security and Privacy(SP'07)0-7695-2848-1/07 $20.00  © 2007)
s
d
n
o
c
e
s
(

y
e
k
e
t
a
v
i
r
p
e
t
a
r
e
n
e
g
o
t
e
m

i
t

 2

 1.5

 1

 0.5

 0

)
s
d
n
o
c
e
s
(

t
p
y
r
c
n
e
o
t
e
m

i
t

 3

 2.5

 2

 1.5

 1

 0.5

 0

naive
flatten
merge

)
s
d
n
o
c
e
s
(

t
p
y
r
c
e
d
o
t
e
m

i
t

 0.14

 0.12

 0.1

 0.08

 0.06

 0.04

 0.02

 0

 0

 10

 20

 30

 40

 50

 0

 20

 40

 60

 80

 100

 0

 20

 40

 60

 80

 100

attributes in private key

leaf nodes in policy

leaf nodes in policy

(a) Key generation time.

(b) Encryption time.

(c) Decryption time with various levels of
optimization.

Figure 3. Performance of the cpabe toolkit.

The trees were generated by starting with only a root
node, then repeatedly adding a child to a randomly
selected node until the desired number of leaf nodes
was reached. At that point random thresholds were se-
lected for each internal node. Since the time to decrypt
also depends on the particular attributes available, for
each run of cpabe-dec, we selected a key uniformly at
random from all keys satisfying the policy. This was
accomplished by iteratively taking random subsets of
the attributes appearing in leaves of the tree and dis-
carding those that did not satisfy it. A series of runs
of cpabe-dec conducted in this manner produced the
running times displayed in Figure 3 (c).

These measurements give some insight into the ef-
fects of the optimizations described in Section 5.1 (all
of which are implemented in the system). The line
marked \naive" denotes the decryption time result-
ing from running the recursive DecryptNode algorithm
and arbitrarily selecting nodes to satisfy each threshold
gate. By ensuring that the (cid:12)nal number of leaf nodes
is minimized when making these decisions and replac-
ing the DecryptNode algorithm with the \(cid:13)attened"
algorithm to reduce exponentiations, we obtain the im-
proved times denoted \(cid:13)atten". Perhaps most inter-
estingly, employing the technique for merging pairings
between leaf nodes sharing the same attribute, denoted
\merge", actually increases running time in this case,
due to fact that exponentiations are more expensive in
G0 than in G1.

In summary, cpabe-keygen and cpabe-enc run in
a predictable amount of time based on the number of
attributes in a key or leaves in a policy tree. The per-
formance of cpabe-dec depends on the speci(cid:12)c access
tree of the ciphertext and the attributes available in

the private key, and can be improved by some of the
optimizations considered in Section 5.1. In all cases,
the toolkit consumes almost no overhead beyond the
cost of the underlying group operations and random
selection of elements. Large private keys and policies
are possible in practice while maintaining reasonable
running times.

6 Conclusions and Open Directions

We created a system for Ciphertext-Policy Attribute
Based Encryption. Our system allows for a new type of
encrypted access control where user’s private keys are
speci(cid:12)ed by a set of attributes and a party encrypting
data can specify a policy over these attributes specify-
ing which users are able to decrypt. Our system allows
policies to be expressed as any monotonic tree access
structure and is resistant to collusion attacks in which
an attacker might obtain multiple private keys. Finally,
we provided an implementation of our system, which
included several optimization techniques.

In the future,

it would be interesting to con-
sider attribute-based encryption systems with di(cid:11)erent
types of expressibility. While, Key-Policy ABE and
Ciphertext-Policy ABE capture two interesting and
complimentary types of systems there certainly exist
other types of systems. The primary challenge in this
line of work is to (cid:12)nd a new systems with elegant forms
of expression that produce more than an arbitrary com-
bination of techniques.

One limitation of our system is that it is proved se-
cure under the generic group heuristic. We believe an
important endeavor would be to prove a system secure
under a more standard and non-interactive assump-

Authorized licensed use limited to: Univ of Calif Los Angeles. Downloaded on July 27, 2009 at 19:33 from IEEE Xplore.  Restrictions apply. 

2007 IEEE Symposium on Security and Privacy(SP'07)0-7695-2848-1/07 $20.00  © 2007 
 
 
 
 
 
 
 
 
 
 
tion. This type of work would be interesting even if
it resulted in a moderate loss of e(cid:14)ciency from our
existing system.

References

[1] A. Beimel. Secure Schemes for Secret Sharing and Key
Distribution. PhD thesis, Israel Institute of Technol-
ogy, Technion, Haifa, Israel, 1996.

[2] M. Bellare and P. Rogaway. Random oracles are prac-
tical: A paradigm for designing e(cid:14)cient protocols. In
ACM conference on Computer and Communications
Security (ACM CCS), pages 62{73, 1993.

[3] J. Benaloh and L. J. Generalized Secret Sharing
In Advances in Cryptol-
and Monotone Functions.
ogy { CRYPTO, volume 403 of LNCS, pages 27{36.
Springer, 1988.

[4] J. Bethencourt, A. Sahai, and B. Waters. The cpabe

toolkit. http://acsc.csl.sri.com/cpabe/.
[5] G. R. Blakley. Safeguarding cryptographic keys.

In
National Computer Conference, pages 313{317. Amer-
ican Federation of Information Processing Societies
Proceedings, 1979.

[6] D. Boneh, X. Boyen, and E.-J. Goh. Hierarchical iden-
tity based encryption with constant size ciphertext.
In R. Cramer, editor, EUROCRYPT, volume 3494 of
Lecture Notes in Computer Science, pages 440{456.
Springer, 2005.

[7] D. Boneh and M. Franklin.

Identity Based Encryp-
tion from the Weil Pairing. In Advances in Cryptology
{ CRYPTO, volume 2139 of LNCS, pages 213{229.
Springer, 2001.

[8] R. W. Bradshaw, J. E. Holt, and K. E. Seamons. Con-
cealing complex policies with hidden credentials.
In
ACM Conference on Computer and Communications
Security, pages 146{157, 2004.

[9] E. F. Brickell. Some ideal secret sharing schemes.
Journal of Combinatorial Mathematics and Combina-
torial Computing, 6:105{113, 1989.

[10] R. Canetti, S. Halevi, and J. Katz. Chosen Cipher-
In
text Security from Identity Based Encryption.
Advances in Cryptology { Eurocrypt, volume 3027 of
LNCS, pages 207{222. Springer, 2004.

[11] M. Chase. Multi-authority attribute-based encryp-
tion. In (To Appear) The Fourth Theory of Cryptog-
raphy Conference (TCC 2007), 2007.

[12] C. Cocks. An identity based encryption scheme based
on quadratic residues. In IMA Int. Conf., pages 360{
363, 2001.

[13] E. Fujisaki and T. Okamoto. Secure integration of
asymmetric and symmetric encryption schemes.
In
CRYPTO, pages 537{554, 1999.

[14] R. Gavriloaie, W. Nejdl, D. Olmedilla, K. E. Seamons,
and M. Winslett. No registration needed: How to use
declarative policies and negotiation to access sensitive
resources on the semantic web. In ESWS, pages 342{
356, 2004.

[15] V. Goyal, O. Pandey, A. Sahai, and B. Waters. At-
tribute Based Encryption for Fine-Grained Access
In ACM conference on
Conrol of Encrypted Data.
Computer and Communications Security (ACM CCS),
2006.

[16] H. Harney, A. Colgrove, and P. D. McDaniel. Princi-
ples of policy in secure groups. In NDSS, 2001.
[17] M. Ito, A. Saito, and T. Nishizeki. Secret Sharing
Scheme Realizing General Access Structure. In IEEE
Globecom. IEEE, 1987.

[18] M. H. Kang, J. S. Park, and J. N. Froscher. Access con-
trol mechanisms for inter-organizational work(cid:13)ow. In
SACMAT ’01: Proceedings of the sixth ACM sympo-
sium on Access control models and technologies, pages
66{74, New York, NY, USA, 2001. ACM Press.
[19] A. Kapadia, P. Tsang, and S. Smith. Attribute-based
publishing with hidden credentials and hidden policies.
In NDSS, 2007.

[20] J. Li, N. Li, and W. H. Winsborough. Automated
trust negotiation using cryptographic credentials. In
ACM Conference on Computer and Communications
Security, pages 46{57, 2005.

[21] B. Lynn. The Pairing-Based Cryptography (PBC) li-

brary.
http://crypto.stanford.edu/pbc.

[22] P. D. McDaniel and A. Prakash. Methods and limita-
tions of security policy reconciliation. In IEEE Sym-
posium on Security and Privacy, pages 73{87, 2002.

[23] M. Pirretti, P. Traynor, P. McDaniel, and B. Wa-
ters. Secure Atrribute-Based Systems. In ACM con-
ference on Computer and Communications Security
(ACM CCS), 2006.

[24] A. Sahai and B. Waters. Fuzzy Identity Based Encryp-
tion. In Advances in Cryptology { Eurocrypt, volume
3494 of LNCS, pages 457{473. Springer, 2005.

[25] J. T. Schwartz. Fast probabilistic algorithms for veri-
(cid:12)cation of polynomial identities. J. ACM, 27(4):701{
717, 1980.

[26] A. Shamir. How to share a secret. Commun. ACM,

22(11):612{613, 1979.

[27] A. Shamir. Identity Based Cryptosystems and Signa-
ture Schemes. In Advances in Cryptology { CRYPTO,
volume 196 of LNCS, pages 37{53. Springer, 1984.
[28] V. Shoup. Lower bounds for discrete logarithms and
related problems. In EUROCRYPT, pages 256{266,
1997.

[29] N. P. Smart. Access control using pairing based cryp-

tography. In CT-RSA, pages 111{121, 2003.

[30] T. Yu and M. Winslett. A uni(cid:12)ed scheme for resource
protection in automated trust negotiation. In IEEE
Symposium on Security and Privacy, pages 110{122,
2003.

[31] R. Zippel. Probabilistic algorithms for sparse polyno-
In E. W. Ng, editor, EUROSAM, volume 72
mials.
of Lecture Notes in Computer Science, pages 216{226.
Springer, 1979.

Authorized licensed use limited to: Univ of Calif Los Angeles. Downloaded on July 27, 2009 at 19:33 from IEEE Xplore.  Restrictions apply. 

2007 IEEE Symposium on Security and Privacy(SP'07)0-7695-2848-1/07 $20.00  © 2007A Security Proof

In this section, we use the generic bilinear group
model of [6, 28] and the random oracle model [2] to
argue that no e(cid:14)cient adversary that acts generically
on the groups underlying our scheme can break the se-
curity of our scheme with any reasonable probability.
At an intuitive level, this means that if there are any
vulnerabilities in our scheme, then these vulnerabilities
must exploit speci(cid:12)c mathematical properties of ellip-
tic curve groups or cryptographic hash functions used
when instantiating our construction.

While from a security standpoint, it would be prefer-
able to have a proof of security that reduces the
problem of breaking our scheme to a well-studied
complexity-theoretic problem, there is reason to believe
that such reductions will only exist for more complex
(and less e(cid:14)cient) schemes than the one we give here.
We also stress that ours is the (cid:12)rst construction which
o(cid:11)ers the security properties we are proposing here; we
strongly encourage further research that can place this
kind of security on a (cid:12)rmer theoretical foundation.

The generic bilinear group model. We follow [6]
here: We consider two random encodings  0;  1 of the
additive group Fp, that is injective maps  0;  1 : Fp !
f0; 1gm, where m > 3 log(p). For i = 0; 1 we write Gi =
f i(x) : x 2 Fpg. We are given oracles to compute
the induced group action on G0; G1 and an oracle to
compute a non-degenerate bilinear map e : G0 (cid:2) G0 !
G1. We are also given a random oracle to represent the
hash function H. We refer to G0 as a generic bilinear
group.

The following theorem gives a lower bound on the
advantage of a generic adversary in breaking our CP-
ABE scheme.

Theorem 1 Let  0;  1; G0; G1 be de(cid:12)ned as above.
For any adversary A, let q be a bound on the total num-
ber of group elements it receives from queries it makes
to the oracles for the hash function, groups G0 and G1,
and the bilinear map e, and from its interaction with
the CP-ABE security game. Then we have that the ad-
vantage of the adversary in the CP-ABE security game
is O(q2=p).

Proof. We (cid:12)rst make the following standard obser-
vation, which follows from a straightforward hybrid ar-
gument: In the CP-ABE security game, the challenge
ciphertext has a component ~C which is randomly either
M0e(g; g)(cid:11)s or M1e(g; g)(cid:11)s. We can instead consider a
modi(cid:12)ed game in which ~C is either e(g; g)(cid:11)s or e(g; g)(cid:18),
where (cid:18) is selected uniformly at random from Fp, and

the adversary must decide which is the case. It is clear
that any adversary that has advantage (cid:15) in the CP-
ABE game can be transformed into an adversary that
has advantage at least (cid:15)=2 in the modi(cid:12)ed CP-ABE
game. (To see this consider two hybrids: one in which
the adversary must distinguish between M0e(g; g)(cid:11)s
and e(g; g)(cid:18); another in which it must distinguish be-
tween e(g; g)(cid:18) and M1e(g; g)(cid:11)s. Clearly both of these
are equivalent to the modi(cid:12)ed game above.) From now
on, we will bound the adversary’s advantage in the
modi(cid:12)ed game.

We now introduce some notation for the simulation
of the modi(cid:12)ed CP-ABE game. Let g =  0(1) (we will
write gx to denote  0(x), and e(g; g)y to denote  1(y)
in the future).

At setup time, the simulation chooses (cid:11); (cid:12) at ran-
dom from Fp (which we associate with the integers from
0 to p (cid:0) 1). Note that if (cid:12) = 0, an event that happens
with probability 1=p, then setup is aborted, just as it
would be in the actual scheme. The public parame-
ters h = g(cid:12), f = g1=(cid:12), and e(g; g)(cid:11) are sent to the
adversary.

When the adversary (or simulation) calls for the
evaluation of H on any string i, a new random value
ti is chosen from Fp (unless it has already been cho-
sen), and the simulation provides gti as the response
to H(i).

When the adversary makes its j’th key generation
query for the set Sj of attributes, a new random value
r(j) is chosen from Fp, and for every i 2 Sj, new ran-
dom values r(j)
are chosen from Fp. The simulator
then computes: D = g((cid:11)+r(j))=(cid:12) and for each i 2 Sj,
we have Di = gr(j)+tir(j)
. These values
are passed onto the adversary.

i = gr(j)

and D0

i

i

i

When the adversary asks for a challenge, giving two
messages M0; M1 2 G1, and the access tree A, the sim-
ulator does the following. First, it chooses a random s
from Fp. Then it uses the linear secret sharing scheme
associated with A (as described in Section 4) to con-
struct shares (cid:21)i of s for all relevant attributes i. We
stress again that the (cid:21)i are all chosen uniformly and
independently at random from Fp subject to the lin-
ear conditions imposed on them by the secret sharing
scheme. In particular, the choice of the (cid:21)i’s can be per-
fectly simulated by choosing ‘ random values (cid:22)1; : : : (cid:22)‘
uniformly and independently from Fp, for some value
of ‘, and then letting the (cid:21)i be (cid:12)xed public linear com-
binations of the (cid:22)k’s and s. We will often think of
the (cid:21)i as written as such linear combinations of these
independent random variables later.

Finally, the simulation chooses a random (cid:18) 2 Fp,
and constructs the encryption as follows: ~C = e(g; g)(cid:18)

Authorized licensed use limited to: Univ of Calif Los Angeles. Downloaded on July 27, 2009 at 19:33 from IEEE Xplore.  Restrictions apply. 

2007 IEEE Symposium on Security and Privacy(SP'07)0-7695-2848-1/07 $20.00  © 2007titi0
tir(j)
i0
(cid:21)i(cid:21)i0
(cid:21)i
ti(cid:21)i
i r(j
r(j)
i0

0

)

(cid:21)iti0
ti
ti(cid:21)i(cid:21)i0
titi0 (cid:21)i(cid:21)i0
(r(j) + tir(j)
r(j)
i

i

)(r(j) + ti0 r(j
i0

0

)

)

titi0(cid:21)i0
(cid:11) + r(j)
(cid:21)i0 r(j) + (cid:21)i0tir(j)
ti(cid:21)ir(j)
(r(j) + tir(j)
s

i + titi0(cid:21)ir(j)
i0
)

)r(j
i0

i

i

0

tir(j) + titi0 r(j)
i0
(cid:11)s + sr(j)
(cid:21)ir(j)
i
ti(cid:21)ir(j)
i0
r(j) + tir(j)

i

Table 1. Possible query types from the adversary.

and C = hs. For each relevant attribute i, we have
i = gti(cid:21)i . These values are sent to the
Ci = g(cid:21)i , and C 0
adversary.

(Note, of course, that if the adversary asks for a de-
cryption key for a set of attributes that pass the chal-
lenge access structure, then the simulation does not
issue the key; similarly if the adversary asks for a chal-
lenge access structure such that one of the keys already
issued pass the access structure, then the simulation
aborts and outputs a random guess on behalf of the
adversary, just as it would in the real game.)

We will show that with probability 1 (cid:0) O(q2=p),
taken over the randomness of the the choice of variable
values in the simulation, the adversary’s view in this
simulation is identically distributed to what its view
would have been if it had been given ~C = e(g; g)(cid:11)s.
We will therefore conclude that the advantage of the
adversary is at most O(q2=p), as claimed.

When the adversary makes a query to the group ora-
cles, we may condition on the event that (1) the adver-
sary only provides as input values it received from the
simulation, or intermediate values it already obtained
from the oracles, and (2) there are p distinct values in
the ranges of both (cid:30)0 and (cid:30)1. (This event happens with
overwhelming probability 1(cid:0)O(1=p).) As such, we may
keep track of the algebraic expressions being called for
from the oracles, as long as no \unexpected collisions"
happen. More precisely, we think of an oracle query
as being a rational function (cid:23) = (cid:17)=(cid:24) in the variables
(cid:18); (cid:11); (cid:12); ti’s, r(j)’s, r(j)
’s, s, and (cid:22)k’s. An unexpected
collision would be when two queries corresponding to
two distinct formal rational functions (cid:17)=(cid:24) 6= (cid:17)0=(cid:24)0 but
where due to the random choices of these variables’ val-
ues, we have that the values of (cid:17)=(cid:24) and (cid:17)0=(cid:24)0 coincide.
We now condition on the event that no such unex-
pected collisions occur in either group G0 or G1. For
any pair of queries (within a group) corresponding to
distinct rational functions (cid:17)=(cid:24) and (cid:17)0=(cid:24)0, a collision oc-
curs only if the non-zero polynomial (cid:17)(cid:24)0 (cid:0) (cid:24)(cid:17)0 evaluates
to zero. Note that the total degree of (cid:17)(cid:24)0 (cid:0) (cid:24)(cid:17)0 is in our
case at most 5. By the Schwartz-Zippel lemma [25, 31],

i

the probability of this event is O(1=p). By a union
bound, the probability that any such collision happens
is at most O(q2=p). Thus, we can condition on no such
collision happening and still maintain 1 (cid:0) O(q2=p) of
the probability mass.

Now we consider what the adversary’s view would
have been if we had set (cid:18) = (cid:11)s. We will show that
subject to the conditioning above, the adversary’s view
would have been identically distributed. Since we are
in the generic group model where each group element’s
representation is uniformly and independently chosen,
the only way that the adversary’s view can di(cid:11)er in the
case of (cid:18) = (cid:11)s is if there are two queries (cid:23) and (cid:23) 0 into
G1 such that (cid:23) 6= (cid:23)0 but (cid:23)j(cid:18)=(cid:11)s = (cid:23)0j(cid:18)=(cid:11)s. We will
show that this never happens. Suppose not.

Recall that since (cid:18) only occurs as e(g; g)(cid:18), which
lives in G1, the only dependence that (cid:23) or (cid:23) 0 can have
on (cid:18) is by having some additive terms of the form (cid:13) 0(cid:18),
where (cid:13)0 is a constant. Therefore, we must have that
(cid:23) (cid:0) (cid:23)0 = (cid:13)(cid:11)s (cid:0) (cid:13)(cid:18), for some constant (cid:13) 6= 0. We can
then arti(cid:12)cially add the query (cid:23) (cid:0) (cid:23) 0 + (cid:13)(cid:18) = (cid:13)(cid:11)s to
the adversary’s queries. But we will now show that the
adversary can never construct a query for e(g; g)(cid:13)(cid:11)s
(subject to the conditioning we have already made),
which will reach a contradiction and establish the the-
orem.

What is left now is to do a case analysis based on
the information given to the adversary by the simula-
tion. For sake of completeness and ease of reference for
the reader, in Table 1 we enumerate over all rational
function queries possible into G1 by means of the bilin-
ear map and the group elements given the adversary in
the simulation, except those in which every monomial
involves the variable (cid:12), since (cid:12) will not be relevant to
constructing a query involving (cid:11)s. Here the variables i
and i0 are possible attribute strings, and the variables
j and j0 are the indices of secret key queries made by
the adversary. These are given in terms of (cid:21)i’s, not
(cid:22)k’s. The reader may check the values given in Table 1
against the values given in the simulation above.

In the group G1, in addition to the polynomials in
the table above, the adversary also has access to 1 and

Authorized licensed use limited to: Univ of Calif Los Angeles. Downloaded on July 27, 2009 at 19:33 from IEEE Xplore.  Restrictions apply. 

2007 IEEE Symposium on Security and Privacy(SP'07)0-7695-2848-1/07 $20.00  © 2007(cid:11). The adversary can query for arbitrary linear combi-
nations of these, and we must show that none of these
polynomials can be equal to a polynomial of the form
(cid:13)(cid:11)s. Recall that (cid:13) 6= 0 is a constant.

As seen above, the only way that the adversary
can create a term containing (cid:11)s is by pairing s(cid:12) with
((cid:11) + r(j))=(cid:12) to get the term (cid:11)s + sr(j). In this way,
the adversary could create a query polynomial contain-
j2T (cid:13)jsr(j), for some set T and constants
ing (cid:13)(cid:11)s +
(cid:13); (cid:13)j 6= 0.

P

cancel this term. Therefore, any adversary query
polynomial of this form cannot be of the form (cid:13)(cid:11)s.
(cid:3)

In order for the adversary to obtain a query poly-
nomial of the form (cid:13)(cid:11)s, the adversary must add other
linear combinations in order to cancel the terms of the
form

j2T (cid:13)jsr(j).

P

We observe (by referencing the table above) that
the only other term that the adversary has access to
that could involve monomials of the form sr(j) are ob-
tained by pairing r(j) + tir(j)
i with some (cid:21)i0 , since the
(cid:21)i0 terms are linear combinations of s and the (cid:22)k’s.

In this way, for sets T 0

j and constants (cid:13)(i;j;i0) 6= 0,
the adversary can construct a query polynomial of the
form:

(cid:13)(cid:11)s+

(cid:13)jsr(j) +

0

Xj2T

@

(cid:13)(i;j;i0)

(cid:16)

X(i;i0)2T 0

j

(cid:21)i0 r(j) + (cid:21)i0 tir(j)

i

(cid:17)

1

+other terms

A

Now, to conclude this proof, we do the following case
analysis:

Case 1 There exists some j 2 T such that the set of secret
jg do not allow for

shares Lj = f(cid:21)i0 : 9i : (i; i0) 2 T 0
the reconstruction of the secret s.
If this is true, then the term sr(j) will not be
canceled, and so the adversary’s query polynomial
cannot be of the form (cid:13)(cid:11)s.

Case 2 For all j 2 T the set of secret shares Lj = f(cid:21)i0 :
jg do allow for the reconstruction of

9i : (i; i0) 2 T 0
the secret s.

Fix any j 2 T . Consider Sj, the set of attributes
belonging to the j’th adversary key request. By
the assumption that no requested key should pass
the challenge access structure, and the properties
of the secret sharing scheme, we know that the set
L0
j = f(cid:21)i : i 2 Sjg cannot allow for the reconstruc-
tion of s.

Thus, there must exist at least one share (cid:21)i0 in Lj
such that (cid:21)i0 is linearly independent of L0
j when
written in terms of s and the (cid:22)k’s. By the case
analysis, this means that in the adversary’s query
there is a term of the form (cid:21)i0 tir(j)
for some i 2 Sj.
However, (examining the table above), there is no
term that the adversary has access to that can

i

Authorized licensed use limited to: Univ of Calif Los Angeles. Downloaded on July 27, 2009 at 19:33 from IEEE Xplore.  Restrictions apply. 

2007 IEEE Symposium on Security and Privacy(SP'07)0-7695-2848-1/07 $20.00  © 2007
