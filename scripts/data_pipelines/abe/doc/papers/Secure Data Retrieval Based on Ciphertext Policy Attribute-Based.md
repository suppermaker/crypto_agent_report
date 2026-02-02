# Secure Data Retrieval Based on Ciphertext Policy Attribute-Based

Secure Data Retrieval Based on Ciphertext Policy Attribute-Based
Encryption (CP-ABE) System for the DTNs

S. Roy, M. Chuah

Lehigh University
Bethlehem, PA, USA - 18015

Abstract. Mobile Nodes in some challenging net-
work scenarios suﬀer from intermittent connectivity
and frequent partitions e.g. battleﬁeld and disaster re-
covery scenarios. Disruption Tolerant Network (DTN)
technologies are designed to enable nodes in such envi-
ronments to communicate with one another. Several
application scenarios require a security design that
provides ﬁne grain access control to contents stored
in storage nodes within a DTN or to contents of the
messages routed through the network. In this paper,
we propose an access control scheme which is based on
the Ciphertext Policy Attributed-Based Encryption
(CP-ABE) approach. Our scheme provides a ﬂexible
ﬁne-grained access control such that the encrypted
contents can only be accessed by authorized users.
Two unique features our scheme provide are: (i) the
incorporation of dynamic attributes whose value may
change over time, and (ii) the revocation feature. We
also provide some performance results from our im-
plementation.

1

Introduction

The design of the current Internet service models is based
on a few assumptions such as (a) the existence of an end-
to-end path between a source and destination pair, and
(b) low round-trip latency between any node pair. How-
ever, these assumptions do not hold in some emerging
networks. Some examples [4] are: (i) battleﬁeld ad-hoc
networks in which wireless devices carried by soldiers op-
erate in hostile environments where jamming, environ-
mental factors and mobility may cause temporary discon-
nections, and (ii) vehicular ad-hoc networks where buses
are equipped with wireless modems and have intermittent
RF connectivity with one another.

In the above scenarios, an end-to-end path between a
source and a destination pair may not always exist where
the links between intermediate nodes may be opportunis-
tic, predictably connectable, or periodically connected.
To allow nodes to communicate with each other in these
extreme networking environments, recently the research
community has proposed a new architecture called the
disruption tolerant network (DTN). Several DTN rout-
ing schemes [3, 5, 10, 14] have been proposed. Typically,
the source node’s message may need to wait in the inter-
mediate nodes for substantial amount of time when there
is no connection to the ﬁnal destination. After the con-
nection is eventually established, the message is delivered
to the destination node.

In some application scenarios, there are some ‘storage
nodes’ (which may be mobile or static) in the network
where useful data is stored or replicated [6] so that other
regular mobile nodes (also called users) can access the
necessary information quickly and eﬃciently. A require-
ment in some security-critical applications is to design
an access control system to protect the conﬁdential data
stored in the storage nodes or contents of the conﬁdential
messages routed through the network. As an example, in
a battleﬁeld DTN, a storage node may have some con-
ﬁdential information which should be accessed only by
a member of ‘Battalion 6’ or a participant in ‘Mission
3’. Several current solutions [7, 9] follow the traditional
cryptographic-based approach where the contents are en-
crypted before being stored in storage nodes, and the de-
cryption keys are distributed only to authorized users. In
such approaches, ﬂexibility and granularity of content ac-
cess control relies heavily on the underlying cryptographic
primitives being used. It is hard to balance between the
complexity of key management and the granularity of ac-
cess control using any solutions that are based on the
conventional pairwise key or group key primitives. Thus,
we still need to design a scalable solution that can provide
ﬁne-grain access control.

In this paper, we describe a CP-ABE based encryp-
tion scheme that provides ﬁne-grained access control. In
a CP-ABE scheme, each user is associated with a set of
attributes based on which the user’s private key is gen-
erated. Contents are encrypted under an access policy
such that only those users whose attributes match the
access policy are able to decrypt. Our scheme can pro-
vide not only ﬁne-grained access control to each content
object but also more sophisticated access control seman-
tics e.g. “Captain or ((Battalion 6) or ((Mission 3) AND
(NOT User 1))”. Our solution builds on Bethencourt et
al.’s [1] CP-ABE scheme. One of the major improvements
achieved by our scheme over Bethencourt et al.’s [1] work
is that our scheme can eﬃciently revoke one or multiple
users. To introduce the revocation feature in our scheme,
we modify Bethencourt et al.’s CP-ABE construction to
incorporate the non-monotonic access structure proposed
by Ostrovsky et al. [13]. We note that Ostrovsky et al.
only used the non-monotonic access structure to design a
Key Policy Attribute-Based Encryption (KP-ABE) sys-
tem but not for a CP-ABE system. It is well known that
CP-ABE systems are far better than KP-ABE systems in

terms of the power of the encryptor to control who has
access to the data she encrypts [1].

In addition, our CP-ABE construction also addresses
the scenario where both static and dynamic attributes
may play a role in the data access policy. As an exam-
ple, in a battleﬁeld DTN, the soldiers can move from one
strategic region to another region, i.e., ‘location’ of a node
is a dynamic attribute. Some secret information may need
to be available only to the soldiers who belong to ‘Bat-
talion A’ (a static attribute), and are currently located in
‘Region B’ (a dynamic attribute).

Below we summarize the contributions made by this

paper:

– We propose a CP-ABE scheme which supports non-
monotonic access policy, so our scheme provides the
revocation feature. We also implement the basic prim-
itives of our scheme and report some performance
results. We further improve the performance of our
scheme by combining it with symmetric key systems.
Moreover, we provide some ideas for hiding the access
policy.

– We investigate the applicability of our CP-ABE
scheme in security-critical DTNs. We further extend
our scheme to incorporate static and dynamic at-
tributes in the access policy.

Organization. The rest of this paper is organized as fol-
lows: Section 2 presents the preliminaries of the ABE sys-
tems. In Section 3, we provide our CP-ABE construction
which supports the non-monotonic access structure. Sec-
tion 4 explains how our CP-ABE system can be applied to
ensure data conﬁdentiality in the DTN environment, and
we discuss the revocation issues in Section 5. In Section 6,
we extend our CP-ABE construction to support static
and dynamic attributes. Finally, we conclude in Section 7.

2 Attribute-Based Encryption (ABE)

Systems

the

research

has
proposed
Recently,
community
Attribute-based Encryption (ABE)
systems where
encryption and decryption are determined by the
attributes of the data and the recipients. An ABE
cryptosystem is designed to enable ﬁne-grained access
control of the encrypted data. It allows the encryptor to
attach attributes or policies to a message being encrypted
so that only the receiver(s) who is (are) assigned com-
patible policies or attributes can decrypt it. Formally,
the attributes can be considered as boolean variables
with arbitrary labels, and the policies are expressed
as conjunctions and disjunctions of attribute variables.
The ABE systems can be viewed as a generalization of
Identity Based Encryption (IBE) systems [2]. In IBE
systems, only one attribute is used which is the identity
of the receiver, whereas ABE systems enable the use of
multiple attributes simultaneously.

In fact, current ABE schemes are built by cleverly com-
bining the basic techniques of IBE with a linear secret
sharing scheme. In these schemes, we can write the ac-
cess policies in the form of a monotonic boolean formula
over the attribute variables [8, 1]. We have two alterna-
tives in enforcing the access policy. The access policy can
be embedded in the private key of a user, which results
in a cryptosystem called Key Policy ABE (KP-ABE) [8].
Alternatively, the access policy can be embedded in the
ciphertext, which results in the Ciphertext Policy ABE
(CP-ABE) system [1]. Both KP-ABE and CP-ABE sys-
tems ensure that a group of users cannot access any unau-
thorized data by colluding with each other.

Next, we summarize how the CP-ABE system works.

2.1 Ciphertext-policy ABE (CP-ABE)

In the CP-ABE scheme described in [1], each user is as-
sociated with a set of attributes and her private key is
generated based on these attributes. When encrypting a
message M , the encryptor speciﬁes an access structure
which is expressed in terms of a set of selected attributes
for M . The message is then encrypted based on the access
structure such that only those whose attributes satisfy
this access structure can decrypt the message. Unautho-
rized users are not able to decrypt the ciphertext even if
they collude. In [1], the access structure is sent in plain-
text. A CP-ABE scheme consists of the following four
algorithms:

1. Setup: This is a randomized algorithm that takes a
security parameter as input, and outputs the public
parameters P K and a master key M K. P K is used
for encryption and M K is used to generate user secret
keys and is known only to the central authority.
2. Encryption: This is a randomized algorithm that
takes as input a message M , an access structure T ,
and the public parameters P K. It outputs the cipher-
text CT .

3. KenGen: This is a randomized algorithm that takes
as input the set of a user (say X)’s attributes SX , the
master key M K and outputs a secret key SK that
identiﬁes with SX .

4. Decryption: This algorithm takes as input the cipher-
text CT , a secret key SK for an attribute set SX . If
SX satisﬁes the access structure embedded in CT , it
will return the original message M .

The security authority holds the master key M K and
publishes the public parameters P K. Using P K, a user
can encrypt an arbitrary message, M using any abitrary
access structure T based on a set of attributes, S. It is
worth noting that there is no speciﬁc public key for a
user in this system contrary to common public-private key
system such as RSA. Moreover, the size of the ciphertext
is of O(ST ), if there are ST nodes in the access tree, T . A
user’s secret key is determined by the subset of attributes

2

she owns. Hence, her private key size is O(τ ) if she owns
only τ attributes.

The work in Bethencourt et al.’s [1] CP-ABE system
only supports monotonic access structure in the access
policy. In other words, only positive attributes can be
present in the access tree, which limits the expressiveness
of the access policy. We would like to have a feature that
allows us to specify negative attributes in the access pol-
icy, that refers to the absence of the positive attributes.
As an example, a short access structure such as ‘NOT
Mission 2’ is satisﬁed by a user X’s set of attributes, SX
only if the attribute ‘Mission 2’ is not present in SX .

3 A CP-ABE system with the

non-monotonic access structure

We construct a CP-ABE scheme which supports the use
of positive and negative attributes. Our construction is
built on Bethencourt et al.’s work [1] and Ostrovsky et
al.’s [13] work. Speciﬁcally, we modify Bethencourt et al.’s
CP-ABE construction to accommodate a non-monotonic
access structure. We note that the non-monotonic access
structure proposed in Ostrovsky et al.’s scheme is only
for KP-ABE systems.

Recall that in a CP-ABE cryptosystem, a plaintext M
is encrypted based on an access tree structure T to gen-
erate a ciphertext CT . The private key of user X is iden-
tiﬁed with the set of X’s attributes, SX . A private key,
SK will be able to decrypt CT if the set of attributes,
SX assigned to SK satisﬁes the access tree T .

In our construction, positive attributes (e.g. ‘Comman-
der’) as well as negative attributes (e.g. ‘NOT Mission 2’)
can be present in T . However, private key components are
only assigned to positive attributes. That is, for any X,
SX does not contain any negative attribute.

3.1 Our Construction

To describe our construction, we use the terminology and
language as in [1, 13]. We start with describing the access
tree, T .

Each leaf node of the access tree T represents either a
positive or a negative attribute. Each internal node of T
represents a threshold gate, which can be an ‘AND’ gate
or an ‘OR’ gate in special cases. If numx is the number
of children of a node x and kx is its threshold value, then
0 < kx ≤ numx. We note that a threshold gate represents
an OR gate if kx = 1, and an AND gate if kx = numx. We
denote the parent of node x by parent(x). The function
att(x), which is deﬁned only for the leaf nodes, denotes
the attribute associated with a leaf node x.

In the access tree, we also deﬁne an ordering among
the child nodes of every node. The children of node x are
numbered from 1 to numx. We denote such a number
associated with node x by index(x).

We map each attribute to a unique integer in Z ∗
p ,
which could be done by using a collision-resistant hash

function F : {0, 1}∗ → Z ∗
p . As an example, if the at-
tribute in a leaf node x is ‘Commander’, then att(x) =
F (‘Commander’) ∈ Z ∗
p , and if the attribute in a leaf node
x is ‘NOT Mission 2’, then att(x) = F (‘Mission 2’) ∈ Z ∗
p .
Note that the ‘NOT’ part of an attribute in a node x is
not used to compute att(x). In the rest of Section 3, we
interchangeably use ‘attribute A’ and the corresponding
integer i = F (A).

We denote by Tx the subtree of T rooted at node x.
If a set of attributes S (represented by a subset of Z ∗
p )
satisﬁes the access tree Tx , we denote it as Tx(S) = 1.
We compute Tx(S) recursively as follows. If x is a non-leaf
node, evaluate Tcx (S) for each child node cx of x. Tx(S)
returns 1 if and only if at least kx child nodes return 1,
where kx is the threshold value of node x. If x is a leaf
node and denotes a positive attribute, then Tx(S) returns
1 if and only if att(x) ∈ S. On the other hand, if x is a
leaf node and denotes a negative attribute, then Tx(S)
returns 1 if and only if att(x) /∈ S.

Let G0 be a bilinear group of prime order p, and let g be
a generator of G0. In addition, let e : G0 × G0 → G1 de-
note the bilinear map. We also use a function H : Z ∗
p →
G0 to map any attribute to an element in G0 , where
H(i) = gi. Our crytosystem consists of the following al-
rogithms.

Setup. This algorithm chooses three random expo-
nents a, b, γ ∈ Zp. In the basic construction, a param-
eter d speciﬁes how many attributes every private key
has. (This constraint will be removed later.) One polyno-
mial v(x) of degree d is chosen at random subject to the
constraint that v(0) = b. The public parameters are as
follows:

P K = [G0, g, h = gb, hγ, f = g1/γ, e(h, g)a,

{gv(0), gv(1), . . . , gv(d)}].

We note that h is the same as gv(0), but for the sake of
clarity, we include both of them in the description of P K.
The master key M K is [b, γ, ga].

Encryption (P K, M, T ). The encryption algorithm
encrypts a message M , M ∈ G1 under the tree access
structure T . The algorithm ﬁrst chooses a polynomial qx
for each node x (including the leaves) in the tree T . These
polynomials are chosen in the following way in a top-down
manner, starting from the root node R. For each node x
in the tree, set the degree dx of the polynomial qx to be
one less than the threshold value kx of that node, that
is, dx = kx − 1. Starting with the root node R the al-
gorithm chooses a random s ∈ Zp and sets qR(0) = s.
Then, it chooses dR other points of the polynomial qR
randomly to deﬁne it completely. For any other node x,
it sets qx(0) = qparent(x)(index(x)) and chooses dx other
points randomly to completely deﬁne qx.

Let, Y 1 and Y 2 be the set of the leaf nodes in T with
positive attributes and negative attributes, respectively.
For each node y ∈ Y 2, we randomly choose uy from Zp.
We deﬁne a function V (i) : Zp → G0 as V (i) = gv(i).

3

Note that though v(i) is not known to the encryptor,
she can compute V (i) by interpolation using the set
{gv(0), gv(1), . . . , gv(d)} available in the public key, P K.
We also recall that function F maps each attribute to an
element in Z ∗
p . The ciphertext CT is then constructed by
providing the tree access structure T and computing the
other components as follows.

CT = [T, C1 = M e(h, g)as, C2 = (hγ)s,
∀ nodes y ∈ Y 1 : C1y = gqy(0), C2y = H(i)qy(0)
where i = F (att(y)), and
∀ nodes y ∈ Y 2 : C3y = hqy(0)+uy , C4y = (V (i))uy ,
C5y = guy where i = F (att(y))].
We note that the public key components e(h, g)a is used
to compute C1, and hγ is used to compute C2.

KeyGen (M K, S). The key generation algorithm will
take as input a set of attributes S ⊂ Z ∗
p and output a pri-
vate key that identiﬁes with S. The algorithm ﬁrst chooses
a random r ∈ Zp, and then random rj ∈ Zp for each at-
tribute j ∈ S. Then it computes the key as

SK =

[D = g(a+r)/γ, D1 = gr, ∀j ∈ S :
D1j = hr.H(j)rj , D2j = grj , D3j = (V (j))r]
We assume that the the size of set S is ﬁxed, which is
d, the maximum number of attributes associated with a
user. In practice, we can get around this restriction as
follows. If an user with Id X is associated with d0 at-
tributes where d0 < d, then we can just add (d − d0) ﬁller
attributes in X’s set of attributes such as “X : F iller1”,
“X : F iller2”, and others. We assume that d is a small
constant. To reduce the overhead when d is large, we can
adapt the optimization techniques present in Ostrovsky
et al.’s work [13].

Delegate(SK, ¯S). The delegation algorithm takes in
a secret key SK, which is for a set S of attributes, and
another set ¯S such that ¯S ⊂ S. The algorithm chooses
random ¯r and ¯rk ∀k ∈ ¯S. Then it creates a new secret
key as

¯SK = [ ¯D = D.f ¯r, ¯D1 = gr.g ¯r, ∀k ∈ ¯S :

¯D1k = D1k.h¯r.H(k) ¯rk , ¯D2k = D2k.g ¯rk ,
¯D3k = D3k.(V (k))¯r].
Decrypt(CT, SK). We specify our decryption proce-
dure as a recursive algorithm. For ease of exposition we
present the simplest form of the decryption algorithm. We
may adapt the optimizations reported in [1] to design a
more eﬃcient decryption algorithm; however, we do not
discuss that here.

We

deﬁne

algorithm
a
ﬁrst
DecryptNode(CT, SK, x)
input a ci-
that
phertext CT , a private key SK, which is associated with
a set S of attributes, and a node x from T .

recursive
takes as

If the node x is a leaf node, then we let i = att(x). Note
that x can contain a positive or negative attribute. If x
corresponds to a positive attribute and i ∈ S, then

DecryptN ode(CT, SK, x) =

e(D1i, C1x)
e(D2i, C2x)

=

e(hr.H(i)ri, gqx(0))
e(gri, H(i)qx(0))

=

e(hr, gqx(0)) × e(H(i)ri, gqx(0))
e(gri, H(i)qx(0))

= e(hr, gqx(0)) = e(h, g)rqx(0).

If x corresponds to a positive attribute and i /∈ S, then
we deﬁne DecryptN ode(CT, SK, x) =⊥, which indicates
that node x is not satisﬁed by SK.

On the other hand, if node x corresponds to a negative
attribute and i = att(x) /∈ S, then we say that node x is
satisﬁed by S. As an example, if the attribute in node x
is ‘NOT Mission 2’, then node x is satisﬁed by S only if
S does not contain i = F (‘Mission 2’).

The decryption procedure ﬁrst computes the following:
We consider the set S0 = S ∪ i. Note that |S0| = d + 1 and
recall that the degree of polynomial v underlying function
V is d. Using the points in S0 as an interpolation set,
we compute Lagrangian coeﬃcients {σj}j∈S0 such that
(cid:80)
j∈S0 σjv(j) = v(0) = b. Now the following function is

computed.

DecryptN ode(CT, SK, x)

=

(cid:81)

e(C5x,

e(D1, C3x)

j∈S (D3j)σj ).e(D1, C4x)σi

=

(cid:81)

e(gui,

e(gr, hqx(0)+ui )

j∈S (V (j))rσj ).e(gr, V (i)ui )σi

=

e(gr, hqx(0)).e(gr, hui )
P

e(gui, g

j∈S rσj v(j)).e(gr, guiv(i)σi)

=

e(h, g)rqx(0).e(g, g)rbui
P
e(g, g)uir
j∈S0 σj v(j)

= e(h, g)rqx(0)

If x corresponds to a negative attribute and i ∈ S, then
we deﬁne DecryptN ode(CT, SK, x) =⊥.

We now recursively compute DecryptN ode(CT, SK, x)
when x is a non-leaf node. For all nodes c that are
children of x, we compute DecryptN ode(CT, SK, c) and
store the output as Lc. Let Ux be an arbitrary kx-
sized set of child nodes c such that Lc 6=⊥. If no such
set exists then the node x was not satisﬁed and the
DecryptN ode(CT, SK, x) is set to ⊥. Otherwise, using
Langrange interpolation formula ∆ we compute Lx where
∆m,P (z) =

z−j
m−j as follows :

j∈P, j6=m

(cid:81)

Lx =

(cid:89)

c∈Ux

∆m,U 0
x
c

L

(0)

, where m = index(c)

and U 0

x = {index(c) : c ∈ Ux}

4

= e(h, g)rqx(0)

.

Now that we have deﬁned our function DecryptN ode,
we can deﬁne the decryption algorithm. The algorithm
begins by simply calling the function on the root node
R of the access tree T . If the tree is satisﬁed by S,
we set A = DecryptN ode(CT, SK, R) = e(h, g)rqR(0) =
e(h, g)rs. The algorithm now decrypts the ciphertext by
computing

C1/(e(C2, D)/A) = C1/(e(hγs, g(a+r)/γ)/e(h, g)rs)

=

M.e(h, g)as
e(h, g)as = M
Finally, we note that the above CP-ABE scheme also
supports any access tree with ‘NOT’ gate as an internal
node. We observe that repeated application of DeMor-
gan’s law can push down the ‘NOT’s to leaf nodes trans-
forming the original tree to another one where internal
gates are only threshold gates.

3.2 Eﬃciency of Our Construction

We now discuss the complexity of the algorithms pre-
sented above, such as setup, encryption and others. We
note that the most expensive operations are to compute
a pairing and the exponentiations. The Setup algorithm
will require one pairing operation and (d + 3) exponentia-
tions, where d is the number of attributes present in each
private key. Each public key contains (d + 5) group ele-
ments. The Encryption algorithm will require no pairing
operation. However, it will require two exponentiations to
generate C1 and C2. Moreover, for each positive leaf node
in the access tree, we will require two exponentiations. For
each negative leaf node, the Encryption algorithm will re-
quire (d + 4) exponentiations among which (d + 1) expo-
nentiations are needed for computing V (i) by Langrange
interpolation. If µ is the number of positive leaf nodes
and ν is the number of negative leaf nodes, the cipher-
text contains (2µ + 3ν + 2) group elements. The KeyGen
algorithm will require two exponentiations to generate D
and D1. Moreover, for each attribute, the KeyGen algo-
rithm will perform four exponentiations, so the total cost
of KeyGen is (4d + 2) exponentiations. Each private key
contains (3d + 2) group elements. The complexity of the
Decrypt algorithm depends on the speciﬁc private key
and the access tree pair as it is possible that a large and
complicated access tree could be satisﬁed with a small
number of attributes in the private key via a shortcut
way. For each positive leaf in the access tree that needs to
be decrypted we require two pairing operations whereas
for each negative leaf that needs to be decrypted we re-
quire (d+3) exponentiations and three pairing operations.
The Decrypt algorithm also requires one exponentiation
for each internal node in the access tree along a path for
such a leaf node to the root.

We have implemented our construction using the li-
braries previously developed by other researchers [11, 1].

We now discuss the performance of our implementation
running on a Intel Core (TM) 2 Quad 2.4 GHz worksta-
tion. Like the previous researcher [1], our implementation
uses a 160-bit elliptic curve group based on the supersin-
gular curve y2 = x3 + x over a 512-bit ﬁnite ﬁeld. We
report the time taken by the Setup, Encryption, Key-
Gen, and Decrypt algorithms. The reported value is the
average of 30 independent runs. We observe that in each
case, the 95% conﬁdence intervals are within 2% of the
reported value.

With d = 20, the time taken by the Setup algorithm
was 0.076 sec. With d = 20, the Encryption algorithm
took 1.332 sec when the number of positive attributes
in the access tree is µ = 15 and number of negative at-
tributes is ν = 10. With µ = 7 and ν = 3, the Encryption
algorithm took 0.672 sec. With d = 20, the time taken
by the KeyGen algorithm was 1.542 sec. With d = 20,
the Decrypt algorithm took 1.980 sec when the number
of positive attributes matched with the private key is
µ0 = 15 and number of negative attributes matched is
ν0 = 10. With µ0 = 7 and ν0 = 3, the Decrypt algorithm
took 0.844 sec.

3.3 Using our CP-ABE System together with

Symmetric Key systems

We observe that the maximum size (λ) of the message
M which can be encrypted by the above construction is
the same as the size of the elliptic curve group used. As
an example, in our implementation, λ = 160-bit. To en-
crypt any larger message we need to divide the message
into blocks of length λ and then encrypt these blocks one
by one. We observe that it is expensive to encrypt a big
ﬁle directly using the CP-ABE scheme, which involves
costly operations such as exponentiation and Weil pair-
ing. To reduce the encryption/decryption cost, we pro-
pose to combine our CP-ABE system with symmetric key
cryptosystems as described below.

For a data object π (which may be a ﬁle) of size larger
than λ, the encryptor generates a symmetric key ρ and
encrypts the object π with ρ to generate Eρ(π) using a
symmetric encryption scheme, E. E can be a block cipher
such as AES. Then the symmetric key ρ is encrypted using
our CP-ABE encryption scheme presented above. Then,
the encrypted object, Eρ(π), and the encrypted key is sent
to the storage nodes. The authorized users can retrieve
both pieces of information from the storage nodes, then
extract the ρ using the CP-ABE decryption scheme and
later use ρ to obtain the original object π.

We now discuss the execution time saving by such a
scheme. The total time required if we do not combine our
scheme with a symmetric key system is φ1 = L
λ .t1, where
t1 is the time taken by one CP-ABE encryption and L is
the size of the ﬁle to be encrypted. On the other hand,
the total time required if we combine our scheme with a
block cipher system is φ2 = L
λ0 .t2 + t1, where t2 is the
time taken by one symmetric encryption and λ0 is the

5

size of one block of the block cipher system. As t2 << t1,
φ2 << φ1 for a large ﬁle.

As an example, in our implementation, we use AES
with λ0 = 128 bit block size as the block cipher. For
one setting, we have measured that t1 is 0.670 sec and
t2 is negligible in comparison to it when the ﬁle size
varies from 1k, 10k to 100k bytes. Thus, we obtain the
following : φ1 = 4.188, 41.875, 418.750 sec, and φ2 =
0.670, 0.670, 0.670 sec for the three ﬁle sizes respectively.
φ2 remains virtually unchanged as the ﬁle size grows to
100k. We only observed a slightly larger φ2 = 0.740 sec
when we try a very large ﬁle of 10GB.

3.4 Keeping the Access Policy Hidden

We note that in our construction the ciphertext, CT con-
tains the access tree, T which is in the clear text. Re-
searchers always wish to make the access policy hidden,
if possible, so that the adversary does not have any clue
about the set of the intended receivers. We now make a
little modiﬁcation to our construction, which could keep
most of the access policy used in the ciphertext hidden.
The modiﬁcation of our construction is only in stat-
ing the access policy, which is described below while the
rest of the construction remains the same. Our modiﬁed
access tree, T does not contain any speciﬁc value of an
attribute—instead, T speciﬁes only the attribute name.
However, the ciphertext ﬁelds (e.g., C1y, C4y) are com-
puted using both the attribute names and the speciﬁc val-
ues. During decryption, the receiver X appends to each
matched attribute name in T its own value. So, X is able
to decrypt if and only if X is an authorized user . Assum-
ing an attribute could have multiple possible values in
the application domain, the modiﬁed scheme does not re-
veal the policy to the adversary yet enables the intended
retrieval.

As an example, say in a battleﬁeld DTN there are 10
battalions deployed and each battalion has 4 companies.
The battleﬁeld is divided into 100 regions which is also an
attribute. So, the attribute ‘Battalion’ can have 10 val-
ues such as ‘A’, ‘B’, and others, the attribute ‘Company’
can possibly possess 4 values such as ‘1’, ‘2’, and others,
and the attribute ‘Region’ can be assigned values such as
’1’, ‘2’, etc. Let the access policy is ((‘Battalion A’ AND
‘Company 2’) OR ‘Region 1’). In our modiﬁed scheme,
the access tree T which is in the clear text would read
((‘Battalion’ AND ‘Company’) OR ‘Region’).

We note that there is a recent work by Yu et al. [15],
which proposes a CP-ABE scheme with Hidden Policy.
We compare our modiﬁed scheme with Yu et al.’s scheme.
Yu et al.’s work assumes that each attribute is binary and
ensures that the adversary cannot conclude which binary
value is present in the access policy. The limitation of this
work is it does not support a general access policy while
it assumes that the access policy is the AND of all of
the attributes. The public key, private key, ciphertext is
of size O(N ), where N is the total number of attributes

present in the application domain. All operations such as
Setup, Encryption, KeyGen, and Decrypt require O(N )
computations. On the other hand, our scheme not only
supports general access policy but hides most of the access
policy. The public and private key is of size O(d), where
d is the number of attributes present in each private key,
which is typically a small constant. Operations such as
Setup, and KeyGen require O(d) computations while the
cost of Encryption and Decrypt operations is application
speciﬁc.

4 Securing Data in DTNs

Now we discuss how conﬁdential data can be protected
from unauthorized users in a DTN environment using our
CP-ABE scheme. First we provide our network and secu-
rity model and then discuss how our scheme can be used
to enforce a ﬁne-grained access control.

4.1 The Network and Security Model

Without loss of generality, we assume that each user is
a node in the DTN network. A user should be able to
access only those data that are allowed within her role.
As an example, in a battleﬁeld DTN the ‘captain’ may
have more access privilege than a common ‘soldier’ does,
and a ‘soldier’ should not be allowed to access some data
which is beyond her policy.

There may exist some ‘storage nodes’ (mobile or static)
in the network where useful data is stored or replicated
which other regular mobile nodes (also called users) might
need to access. In another situation, there may be a user
in the network who wants to send some conﬁdential mes-
sage to an intended subset of users. We observe that the
above two cases are equivalent from the security perspec-
tive while we want to ensure that an unauthorized user
cannot access the conﬁdential information.

We assume the existence of a central authority (CA) in
our setting, which can be realized by deploying a mobile
key server (MKS).

4.2 Applying CP-ABE

The basic idea is that the sender encrypts the data accord-
ing to the access tree, T . Each leaf node in T represents
an attribute, e.g., the context, the degree of importance,
the creation time, the owner, etc. The non-leaf nodes in
T are threshold gates of which AND or OR is a special
case. Each user X is assigned a set of attributes, SX by
the central authority. The ciphertext, CT is labeled with
an access tree T , and only if a user’s set of attributes, SX
satisfy T , she will be able to decrypt CT .

It is assumed that each user receives the P K from the
central authority, CA during the bootstrap phase. Dur-
ing the setup time each user also gets her private key (de-
cryption key) determined by her set of attributes from the

6

CA. As a result, the user does not need to contact CA
to obtain a grant every time she tries to decrypt some ci-
phertext, i.e., the user’s decryption power is embedded in
her private key. For the time being we assume that each
user only have static attributes which does not change
over time. In Section 6, we discuss how to handle users
with dynamic attributes while private keys have to be
refreshed.

Let us consider a battleﬁeld scenario where several bat-
talions of army are participating in some missions. Each
battalion has a ‘captain’ and several subordinate ‘sol-
diers’. Each ‘captain’ or ‘soldier’ is potentially moving
with a node capable of wireless communication. There
may or may not be any additional communication infras-
tructure such as a gateway or a moving ferry. The mem-
bers of the battalions are geographically intermingled and
form a sparse network where each member is a node in
the DTN layer. We refer to this scenario as Scenario 1.

Suppose the ‘captain’ of Battalion 6 wants to send a
conﬁdential command message M to an intended audi-
ence. To this end, the sender encrypts M with the ac-
cess tree as follows: ((‘Battalion 6’ AND ‘Mission 3’) OR
‘Captain’). An example of a few users and their sets of
attributes is given below.

– User 1 (the ‘captain’ of Battalion 4): ‘Battalion 4’,

‘Captain’

– User 2 (a ‘soldier’ of Battalion 6): ‘Battalion 6’, ‘Sol-

dier’, ‘Mission 3’

– User 3 (a ‘soldier’ of Battalion 4): ‘Battalion 4’, ‘Sol-

dier’, ‘Mission 3’

– User 4 (a ‘soldier’ of Battalion 4): ‘Battalion 4’, ‘Sol-

dier’, ‘Mission 3’

We observe that the attributes of users 1, and 2 satisfy
the access structure of the ciphertext and hence these
users will be able to decrypt it. However, as the access
structure is not satisﬁed by the set of attributes of user 3
or 4, they will not be able to decrypt this message.

If, in the above example, the access policy of the cipher-
text is (‘Battalion 6’ AND ‘Mission 3’), then only user 2
will be able to decrypt M but neither user 1 nor user 3
nor user 4 will.

We note that using this scheme, it is possible to embed
an arbitrarily complex access policy in a ciphertext. The
internal nodes of the access tree are threshold gates and
the leaves are the attributes. In general, a threshold gate
is of the nature of k-of-n, 1 ≤ k ≤ n.

Moreover, the key delegation property of CP-ABE
proves to be very useful in DTNs. This property allows
any user that has a key for a set of attributes, S to de-
rive a key for a smaller set of attributes, S0 ∈ S. As an
example, there may exist a regional key server, RKSi in
region i (possibly, one in each region) which can receive
the credentials from the M KS and can act as its delegate
in the corresponding region.

5 Revocation Issues

Revocation of users in cryptosystems is a well studied
but nontrivial problem [12]. Revocation is even more
challenging in attribute-based systems, given that each
attribute possibly belongs to multiple diﬀerent users,
whereas in traditional PKI systems public/private key
pairs are uniquely associated with a single user. In princi-
ple, in an ABE system, attributes, not users or keys, are
revoked.

Now we discuss how the revocation feature can be in-
corporated. A simple but constrained solution is to in-
clude a time attribute. This solution would require each
message to be encrypted with a modiﬁed access tree
T 0, which is constructed by augmenting the original ac-
cess tree T with an additional time attribute. The time
attribute, ζ represents the current ‘time period’. For-
mally, the new access structure T 0 is as follows: T 0 =
(T AND ζ). For example, ζ can be the ‘date’ attribute
whose value changes once every day. It is assumed that
each non-revoked user receives his fresh private keys cor-
responding to the ‘date’ attribute once everyday directly
from the mobile key server M KS (which is the central au-
thority) or via the regional delegates. With a hierarchical
access structure, the key delegation property of CP-ABE
can be exploited to reduce the dependency on the cen-
tral authority for issuing the new private keys to all users
every time interval.

There are signiﬁcant trade-oﬀs between the extra load
incurred by the authority for generating and communi-
cating the new keys to the users and the amount of time
that can elapse before a revoked user can be eﬀectively
purged. This above solution has the following problems:
(a) Each user X needs to periodically receive from the
central authority the fresh private key corresponding to
the time attribute, otherwise X will not be able to decrypt
any message. (b) It is a lazy revocation technique—the
revoked user is not purged from the system until the cur-
rent time period expires. (c) This scheme requires an im-
plicit time synchronization (a loose time synchronization
may be suﬃcient) among the authority and the users. To
address these issues, below we present a more practical
revocation scheme.

5.1 Exploiting Non-Monotonic Access

Structures

Our CP-ABE scheme, discussed in Section 3, can handle
any access structure that can be represented by a Boolean
formula involving AND, OR, NOT, and threshold opera-
tions. In particular, using a non-monotonic access struc-
ture it is possible to represent negative constraints in the
access policy. Let us assume that each user has an at-
tribute that represents his own ID. Then, the basic idea
for revoking users using the non-monotonic access struc-
ture is to attach a negative constraint to the ciphertext’s
access policy which include the IDs of the revoked users.

7

Fig. 1. A battleﬁeld DTN where several members of diﬀerent ranks from US Army and Navy are deployed. Each participant
is labeled with her corresponding rank. As an example, if a soldier S1 is from Platoon 3 belonging to Company Y of Battalion
C in the US Army, then her label is ACY.Plt3.S1. If a sender X wants to send a conﬁdential message to a subset of users, then
X embeds the corresponding access policy in the ciphertext. As an example, a message encrypted with the access policy such
as ((‘ACY’ OR ‘AAW’) AND ‘Region 2’) can be decrypted by ACY.Plt1.S3, ACY.Plt1.S2, AAW.Captain, and AAW.Plt3.S3.

Let us consider an example with 4 users where each user’s
set of attributes is given below:

AND ‘Battalion 4’)) will eﬀectively revoke User 1 from
the system. The modiﬁed access structure will be

– User 1 (the ‘captain’ of Battalion 4): ‘Battalion 4’,

T 0 = (((‘Battalion 6’ AND ‘Mission3’)OR ‘Captain’)

‘Captain’, ‘User 1’

– User 2 (a ‘soldier’ of Battalion 6): ‘Battalion 6’, ‘Sol-

AND (NOT (‘Captain’ AND ‘Battalion 4’)).

dier’, ‘Mission 3’, ‘User 2’

– User 3 (a ‘soldier’ of Battalion 4): ‘Battalion 4’, ‘Sol-

dier’, ‘Mission 3’, ‘User 3’

6 Handling the Static and Dynamic

– User 4 (a ‘soldier’ of Battalion 4): ‘Battalion 4’, ‘Sol-

Attributes in DTNs

dier’, ‘Mission 3’, ‘User 4’

Now if the ‘captain’ of Battalion 6 does not want to
allow User 2 to read his command message M , he encrypts
M with the following access policy: (((‘Battalion 6’ AND
‘Mission 3’) OR ‘Captain’) AND (NOT ‘User 2’) ). Thus,
User 2 is eﬀectively revoked from the system.

In general, this revocation technique would require each
message to be encrypted with a modiﬁed access tree T 0,
which is constructed by augmenting the original access
tree T with an additional list of revoked user IDs. For-
mally, the new access structure T 0 is as follows:

T 0 = (T AND ((NOT User X1) AND (NOT User X2)

. . . AND (NOT User Xm))),

where users X1, X2, . . . , Xm have been revoked.

We observe that if m users have to be revoked, the ci-
phertext’s access tree will contain additional m leaf nodes.
This scheme also allows us to revoke a set of attributes
(which may implicitly represent a set of users) instead of
an explicit list of users. In the above example, augment-
ing the original access formula T with (NOT (‘Captain’

We assume that the attributes of the DTN users (which
are also called nodes) in our CP-ABE system are of
two kinds—(i) static attributes whose value remain un-
changed for long time, and (ii) dynamic attributes which
need to be updated periodically. Figure 1 illustrates a bat-
tleﬁeld DTN sceneraio where a hierarchy of the static at-
tributes are used to specify the participating nodes. In ad-
dition, the whole network is divided into several regions.
The nodes move around and hence the nodes’ locations
(which is a dynamic attribute) change over time. A node
can be in ‘Region k1’ at time t1 and in ‘Region k2’ at time
t2. For example, the set of static attributes of Bob, which
is {‘Soldier’, ‘Platoon B’, ‘Battalion A’, ‘Army’ and ‘US-
Defense’} does not change over time whereas his dynamic
attribute ‘location’ changes from Region k1 at time t1 to
Region k3 at time t2.

Now, the problem we need to address is as follows: How
to enable an authorized user X to decrypt a message
which has been encrypted using an access tree consist-
ing of some static as well as dynamic attributes?

We observe that X needs to be periodically given the
private key corresponding to the current value of each of

8

Fig. 2. Designing two separate access trees—one represents the static attributes and another represents the dynamic attributes.

its dynamic attributes. We assume that once a user qual-
iﬁes for a new value of a dynamic attribute, e.g. it has en-
tered into a new ‘Region’, the user can get the credentials
for the new attribute from the local authority, RKSk. As
in a CP-ABE scheme the private keys are always ran-
domized before they are delivered, it is not possible for
the user X to combine the newly obtained key with the
static part of the previous key. This is because a secret-
sharing technique is used in the design of any CP-ABE
scheme to prevent collusion attacks.

One straightforward solution to the above problem is as
follows: Once the dynamic attribute of a user changes, the
user is given a new private key for both of the static and
dynamic attributes. This solution is expensive and it has
a critical problem—the user has to communicate with the
MKS (Mobile Key Server which is the central authority)
each time any of its dynamic attributes is changed. We
do not further discuss this ineﬃcient solution.

Now, we propose another two solutions to address the
above problem, which are applicable in diﬀerent scenarios.
In the ﬁrst solution, we assume that the security policy
is such that the local authority, RKSk should have the
privilege to decrypt all of the messages which have been
delivered to the local nodes in region k. As an example,
say the access policy embedded in a ciphertext is “(‘Cap-
tain’ OR ‘Mission 3’ AND ‘Region k’)”. If the set of the
local authority RKSk’s attributes contain all of these 3
attributes, RKSk can delegate the appropriate credential
to each local user X once X comes under the jurisdiction
of RKSk. That is, if a captain X can prove her identity
(or a user Y can prove her membership of ‘Mission 3’) to
RKSk, it can delegate to X (or Y ) a private key which
contains ‘Captain’, and ‘Region k’ (or ‘Mission 3’ and ‘Re-
gion k’). However, this assumption is not too practical in
many real-life scenarios, and hence in the rest of this sec-
tion we focus on our second solution which is applicable in
a more general setting—the set of a user’s attributes does
not necessarily belong to the set of the local authority’s
attributes.

Recall that in CP-ABE system, an access structure is
used to encrypt any message. We assume that the access
policy can be written in such a way that the set of static
and dynamic attributes are connected by an ‘AND’ gate,
which, in our belief, is the common case in practical sce-
narios. As an example, “((‘Captain’ OR ‘Mission 3’) AND
‘Region k’)” is such an access policy. We propose to divide
the access structure in two distinct parts—one tree, T 1
with the the static attributes and another tree, T 2 with
the dynamic attributes as shown in Figure 2. In T 1, we
introduce a dummy leaf node, named w, which represents
a dummy attribute on behalf of the whole set of dynamic
attributes present in T 2. Node w is considered to be a
positive attribute and it is connected to the root of the
other part of T 1 by an ‘AND’ gate. Let the message to be
encrypted be M . The encryptor X executes the function
Encryption(M, P K, T 1) to generate the ciphertext CT .
From the construction of our Encryption algorithm pre-
sented in Section 3, we see that there is a part in CT which
corresponds to the leaf node w in T 1. Let us call that part
CTw which is [C1w, C2w]. The rest of CT is referred to
by CT ∗, i.e., CT = [CTw, CT ∗]. To avoid any confusion,
we stress that CT ∗ = [T 1, C1, C2, {C1y, C2y | y ∈
Y 1}, {C3z, C4z, C5z | z ∈ Y 2}], where Y 1 is the set
of positive static attributes and Y 2 is the set of negative
static attributes.

Then, the encryptor X re-encrypts CTw according to
the dynamic attributes’ access tree, T 2. This is accom-
plished by calling the function Encryption(CTw, P K, T 2)
to generate the ciphertext, CT 0
w. Note that the public key
for both of the access trees are the same. The other part
of CT , i.e., CT ∗ is not re-encrypted. The ﬁnal ciphertext
is [CT 0

w, CT ∗].

To decrypt this ciphertext the receiver Y needs to have
private keys for the leaf nodes of both of the access trees.
A node can be given the corresponding private key related
to the static attributes tree, T 1 at the boot-up time. A
more challenging question is to determine how the private
keys related to the dynamic attributes can be distributed.
We discuss how this can be done using the ’location’ at-

9

ANDT2: Tree of Dynamic AttributesT1 : Tree of Static Attributes with a dummy node ww   Static AttributesDynamic AttributesT2T1Fig. 3. Hierarchy used for private key distribution corresponding to location attributes: The Mobile Key Server (MKS)
delegates the private key credential to the regional key servers (RKSk) which, in turn, send the credential to the local users
over several time periods.

tribute as an example. We assume that a node is given
its private key corresponding to its current location by
the regional key server (RKSk) after the node proves its
identity and presence to RKSk. We exploit the ‘delega-
tion’ property of CP-ABE to generate the private keys as
shown in Figure 3. Let there be n regions in the whole
network. We assume that in each region there is an RKS,
which has the responsibility of dynamic private key dis-
tribution in its region. From the M KS, each RKSk re-
ceives the private key for all of the attributes (i.e. for all
of the time periods) corresponding to Region k. Using
the delegation property, a RKS gives each local user the
corresponding fresh private key once in each time period.

An Example: Let us discuss an example which il-
lustrates how our scheme handles static and dynamic
attributes. This example involves a battleﬁeld scenario
where US Army and Allied Force are deployed to counter
an enemy force. The deployed participants may move
from one location to another location and form a DTN
via their wireless devices. In the perspective of US Army
and Allied Force, the battleﬁeld is divided into multiple
strategic regions, i.e., ‘Region 1’, ‘Region 2’, and so on.
Say the HQ wants to send a conﬁdential message only
to a few speciﬁc participants where the constraint is that
the receiver has to be either a ‘captain’ of Allied Force
or a ‘1st lieutenant’ in US Army enrolled in ‘Mission 3’.
An extra condition is that the receiver has to be present
in ‘Region k’. So, the access tree is as follows: ((‘captain’
AND ’Allied Force’) OR (‘1st lieutenant’ AND ‘US Army’
AND ‘Mission 3’)) AND (‘Region k’ AND ‘P eriod j’),
assuming that the current time period is ‘P eriod j’. To
achieve this access policy, we divide the access tree in two
parts and apply encryption twice as discussed before. Fol-
lowing the above notations, the static access tree is T 1 =
((‘captain’ AND ’Allied Force’) OR (‘1st lieutenant’ AND
‘US Army’ AND ‘Mission 3’)), and the dynamic access
tree is T 2 = (‘Region k’ AND ‘P eriod j’). The intended
receivers obtain the necessary private keys corresponding
to dynamic attributes from the regional key server RKSk.

10

7 Conclusion

We have presented a CP-ABE scheme which can be used
in DTNs. To introduce revocation facility in our scheme,
we have adapted Bethencourt et al.’s [1] construction to
accommodate the non-monotonic access structure pro-
posed by Ostrovsky et al. [13]. We have further extended
our CP-ABE construction to address the scenario where
both static and dynamic attributes are present. There are
several issues that warrant further studies. In this work,
we assume that the data object is encrypted using a sym-
metric key which is later encrypted using the CP-ABE
approach. Another approach is to encrypt the symmetric
key using a key encryption key (KEK) and later encrypt
the KEK using the CP-ABE approach. One may want to
compare the pros and cons of using the KEKs. Further-
more, we also assume that each user can revoke any user
using the negative attribute corresponding to that user’s
identiﬁer. It is assumed that any user who revokes another
user notiﬁes the central authority so that the central au-
thority can compile a list of revoked users periodically and
disseminate such information to the regional key servers.
Security analysis of such an approach needs to be studied
more carefully.

Acknowledgments This work has been supported by
DARPA under contract W15P7T-06-C-P430. Any opin-
ions, ﬁndings, and conclusions or recommendations ex-
pressed in this paper are those of the authors and do not
necessarily reﬂect the views of the sponsor of this work.

References

1. J. Bethencourt and others. Ciphertext-policy attribute-
based encryption. In Proceedings of IEEE SP, Oakland,
2007.

2. D. Boneh and M. Franklin.

from the weil pairing.
2003.

Identity-based encryption
In SIAM Journal of Computing,

3. J. Burgess and others. Maxprop: Routing for vehicle-
In Proceedings of

based disruption tolerant networks.
IEEE Infocom, 2006.

MKSRKSRKS RKSRKSPeriod 1Period 2Period m12kn..................Delegation over RegionsDelegation over Time4. M. Chuah and others. Enhanced disruption and fault tol-
erant network architecture for bundle delivery (EDIFY).
In Proceedings of IEEE Globecom, 2005.

5. M. Chuah and others. Node density-based adaptive rout-
ing scheme for disruption tolerant networks. In Proceed-
ings of IEEE Milcom, 2006.

6. M. Chuah and others. Performance evaluation of content-
based information retrieval schemes for dtns. In Proceed-
ings of IEEE Milcom, 2007.

7. M. K. et al. Plutus: scalable secure ﬁle sharing on un-
trusted storage. In Proceedings of ACM Usenix, 2002.
8. V. Goyal and others. Attribute-based encryption for ﬁne-
grained access control of encrypted data. In Proceedings
of ACM CCS, 2006.

9. A. Harrinton and C. Jensen. Cryptographic access con-
trol in a distributed ﬁle system. In Proceedings of ACM
SACMAT, 2003.

10. Lingren and others. Probabilistic routing in intermittently
connected networks. In Proceedings of Workshop on Ser-

vice Assurance with Partial and Intermittent Resources,
2004.

11. B. Lynn. The pairing-based cryptography (pbc) library.

In http://crypto.stanford.edu/pbc.

12. McDaniel and others. A response to “can we eliminate
certifacte revocation lists?”. In Proceedings of FC, 2000.
13. R. Ostrovsky, A. Sahai, and B. Waters. Attribute-based
encryption with non-monotonic access structures. In CCS
’07: Proceedings of the 14th ACM conference on Computer
and communications security, 2007.

14. M. M. B. Tariq and others. Message ferry route design for
sparse ad hoc networks with mobile nodes. In Proceedings
of ACM Mobihoc, 2006.

15. S. Yu, K. Ren, and W. Lou. Attribute-based content dis-
tribution with hidden policy. In Proceedings of the Fourth
Workshop on Secure Network Protocols (NPSEC), 2005.

11
