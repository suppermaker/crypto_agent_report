# Multi-Authority Registered Attribute-Based Encryption

Multi-Authority Registered Attribute-Based Encryption

George Lu
UT Austin
gclu@cs.utexas.edu

Brent Waters
UT Austin and NTT Research
bwaters@cs.utexas.edu

David J. Wu
UT Austin
dwu4@cs.utexas.edu

Abstract

Registered attribute-based encryption (ABE) enables fine-grained access control to encrypted data without a
trusted authority. In this model, users generate their own public keys and register their public key along with a set
of attributes with a key curator. The key curator aggregates the public keys into a short master public key that
functions as the public key for an ABE scheme.

A limitation of ABE (registered or centralized) is the assumption that a single entity manages all of the attributes
in a system. In many settings, the attributes belong to different organizations, making it unrealistic to expect that a
single entity manage all of them. In the centralized setting, this motivated the notion of multi-authority ABE, where
multiple independent authorities control their individual set of attributes. Access policies are then defined over
attributes across multiple authorities.

In this work, we introduce multi-authority registered ABE, where multiple (independent) key curators each
manage their individual sets of attributes. Users can register their public keys with any key curator, and access
policies can be defined over attributes from multiple key curators. Multi-authority registered ABE combines the
trustless nature of registered ABE with the decentralized nature of multi-authority ABE.

We start by constructing a multi-authority registered ABE scheme from composite-order pairing groups. This
scheme supports an a priori bounded number of users and access policies that can be represented by a linear secret
sharing scheme (which includes monotone Boolean formulas). Our construction relies on a careful integration of ideas
from pairing-based registered ABE and multi-authority ABE schemes. We also construct a multi-authority registered
ABE scheme that supports an unbounded number of users and arbitrary monotone policies using indistinguishability
obfuscation (and function-binding hash functions).

1 Introduction

Attribute-based encryption (ABE) [SW05, GPSW06] is a generalization of public-key encryption that enables fine-
grained access control to encrypted data. In a (ciphertext-policy) ABE scheme, each user’s key is associated with a set
of attributes (e.g., “faculty in the math department” and “resident in California”) while ciphertexts are associated
with policies (e.g., “residents in Georgia” and “faculty in Computer Science”). Only users whose attributes satisfy
the ciphertext policy are able to decrypt and learn the message. While ABE augments public-key encryption with
expressive fine-grained decryption capabilities, it also radically changes the trust model. Instead of users generating
their own individual keys, ABE assumes there is a central trusted authority who is responsible for generating the
decryption keys for each user. The central authority possesses a long-term secret used for key generation, and if this
long-term key is ever compromised or exfiltrated, the attacker immediately gains the ability to decrypt all ciphertexts
in the system.

Registration-based cryptography. The work of Garg, Hajiabadi, Mahmoody, and Rahimi [GHMR18] introduces
the concept of registration-based encryption as an alternative approach to augment public-key encryption with
fine-grained decryption capabilities without needing to rely on a trusted party. Specifically, [GHMR18] consider the
setting of identity-based encryption (where secret keys and ciphertexts are associated with identities and decryption

1

succeeds as long as the identities associated with the ciphertext and the secret key match). Instead of a trusted
authority generating decryption keys, in registration-based encryption, users generate their own public/private
key-pairs (just as in traditional public-key encryption). Then, the user registers their public key (along with their
identity) with a key curator. The key curator’s job is to aggregate all of the individual users’ keys into a single short
public key that functions as a public key for an identity-based encryption scheme. While the key curator is a central
authority, it does not possess any secrets. The entire key aggregation process is a deterministic and transparent
procedure. Thus, anyone can audit the state of the key curator and verify that it is behavior correctly.

Since the work of [GHMR18], many works have explored constructions of registration-based encryption from
different cryptographic assumptions as well as new designs with better concrete efficiency [GHM+19, GV20, CES21,
GKMR23, DKL+23, FKdP23]. The concept of registration-based cryptography has also been extended to the setting of
attribute-based encryption [HLWW23, FWW23, ZZGQ23, GLWW24, AT24, CHW25, ZZC+25, WW25], functional
encryption [FFM+23, BLM+24, DPY24, PS25], broadcast encryption [BZ14, FWW23, GLWW23, KMW23, CW24,
GKPW24, CHW25, WW25], and traitor tracing [BLM+24].

Registered ABE.
In this work, we focus on registered ABE, a notion first introduced in the work of Hohenberger,
Lu, Waters, and Wu [HLWW23]. In this setting, users generate their own public/private keys and then register their
public key together with a set of attributes with the key curator. Typically, we consider the key curator to be an
administrator that controls a set of attributes for an organization or a domain. When a user registers their public key,
the key curator would determine (possibly in collaboration with the user) which set of attributes are most appropriate.
As a concrete example, a company might run a registered ABE scheme to manage keys for their employees. When an
employee registers their public key with the system, the system administrator would assign the employee a set of
attributes according to their role and access control permissions within the company. Using registered ABE in place
of vanilla ABE ensures that there is no central point of failure within the system (e.g., the system administrator does
not have any secrets of its own).

The challenge: cross-domain policies.
Standard registered ABE works well when there is a single key curator
responsible for a collection of attributes within their particular domain. However, in many applications, access policies
might cross domain boundaries. For a concrete use case, one can imagine a collaborative research project between
multiple universities and government agencies. Here, access to sensitive data could be dictated by a combination of
institutional affiliation and role within each organization (e.g., faculty at a university with a government clearance).
To support such policies with standard registered ABE, we would require a single key curator that is responsible for
managing attributes for both institutions, which would in turn require coordination between the two. A more natural
solution would be to allow the two entities to individually manage their own attributes, but still support encryption
to policies that involve attributes across multiple domains.

Multi-authority ABE. A sequence of works [Cha07, LCLS08, MKE08, CC09, LW11] have shown how to extend
vanilla ABE to the multi-authority setting. In a multi-authority ABE scheme, there are many key-issuing authorities
and each authority is only responsible for issuing keys for the attributes in their domain. Moreover, during encryption,
the user can encrypt to policies defined over attributes from different authorities. Notably, the fully decentralized
scheme of Lewko and Waters [LW11] allows anyone to be an authority and does not require any interaction between
authorities. However, much like standard ABE, each authority still retains a long-term master secret key in order to
issue keys.

Registered multi-authority ABE.
In this work, we introduce a generalization of registered ABE to the multi-
authority setting. In this model, anyone can become a key curator. Each key curator has a set of attributes that they
manage, and users can register their public key with any number of key curators. We do not require any coordination
between key curators. During encryption, one can specify an access policy over any collection of attributes, which
can involve attributes from multiple independent key curators. As usual, decryption is successful only if the user
possesses a set of attributes that satisfy the access policy. Multi-authority registered ABE thus combines the trustless
nature of registered ABE with the support for cross-domain policies in multi-authority ABE.

2

1.1 Our Contributions

In this work, we formally initiate the study of multi-authority registered ABE.

Definitions and construction blueprint. Our first contribution is a formal definition that combines the features of
multi-authority ABE [LW11] with registered ABE [HLWW23]. We then describe a general template for constructing
multi-authority registered ABE by starting from a “slotted” version of the primitive (similar to [GHMR18, HLWW23])
that does not support dynamic registrations. In this model, we assume that all of the users register at the same time
and there is a key-aggregation algorithm that combines their public keys into the public key for a particular authority.
In the single-authority setting, it is straightforward to lift from the slotted scheme to the standard variant where users
can dynamically register using a power-of-two approach. The analogous transformation is much more complicated in
the multi-authority setting because each user can register for a different subset of authorities, and we do not allow any
coordination between authorities. Nonetheless, we show in Section 6 that using cover-free sets, we can generically
transform any slotted multi-authority registered ABE scheme into a full multi-authority registered ABE scheme. This
allows us to focus on constructing the simpler slotted notion of the primitive in the rest of the paper.

Slotted multi-authority registered ABE from pairings. Next, we show how to construct a slotted multi-authority
registered ABE scheme using composite-order pairing groups. Our scheme supports an a priori bounded number of
users (as is the case for all pairing-based registered ABE schemes [HLWW23, ZZGQ23, GLWW24, AT24]) and access
policies that can be described by a monotone Boolean formula (or more generally, any policy that admits a linear
secret sharing scheme). Our construction leverages ideas from the original registered ABE scheme from [HLWW23]
together with the multi-authority ABE scheme from [LW11]. A notable feature of our (slotted) multi-authority
registered ABE is that we do not need to rely on the random oracle model (in contrast to pairing-based multi-authority
ABE schemes such as [LW11]). We refer to Section 2 for a more detailed technical overview of our construction as
well as a discussion of how the semantics of multi-authority registered ABE allows us to achieve security in the
plain model (without random oracles). Note that multi-authority registered ABE does not imply multi-authority ABE
(just as registered ABE does not imply standard ABE), so our results do not imply a multi-authority centralized ABE
scheme without random oracles.

Multi-authority registered ABE from obfuscation. Our pairing-based construction inherits several of the
limitations that apply to all pairing-based registered ABE schemes: (1) it needs a large structured common reference
string; (2) it supports a restricted set of policies (e.g., monotone Boolean formulas); and (3) it imposes an a priori
bound on the total number of users. To show that it is feasible to overcome all of these limitations, we also
construct a multi-authority registered ABE scheme using indistinguishability obfuscation and function-binding hash
functions [FWW23]; the latter can be built from the learning with errors (LWE) assumption. Our obfuscation-based
construction has a transparent (i.e., public-coin) setup process and supports arbitrary policies and an arbitrary number
of users.

2 Technical Overview

In this work, we define the notion of multi-authority registered ABE and give constructions from bilinear groups
and indistinguishability obfuscation. Similar to multi-authority ABE [LW11], we assume that each user has a unique
(global) user identifier gid. The user identifier will be used to tie the decryption keys (across different authorities)
together. We also assume that each authority has a unique authority identifier aid. For ease of exposition, we focus
on the setting where each authority manages just one attribute. This way, we can view policies as functions over
authorities. We begin with the syntax of a multi-authority registered ABE scheme (and refer to Definition 4.1 for the
full definition):

• GlobalSetup(1𝜆) → (gpp, gep): The global setup algorithm takes the security parameter 𝜆 and outputs the

global public parameters gpp and a (compact) set of global encryption parameters gep.

3

• KeyGen(gpp, gid) → (pkgid

, skgid): The key-generation algorithm uses the global public parameters gpp and

the user identifier gid to generate a public/secret key-pair.

• RegPK(gpp, aux, gid, pkgid) → (mpk′, aux′): The registration algorithm uses the global public parameters gpp,
the current state of the key curator aux, the user identifier gid, and the associated public key pkgid, and outputs
a new master public key mpk′ and curator state aux′. We require this algorithm to be deterministic (so that it
is possible to audit the key curator).

• UpdateKey(gpp, aux, gid) → hskgid: The update algorithm takes the global public parameters gpp, the curator
state aux, and the identifier gid for the user requesting an update, and outputs a helper decryption key hskgid.

• Encrypt(gep, (𝑆enc, 𝜑), {(aid, mpkaid)}aid∈𝑆enc

, 𝑚) → ct: The encryption algorithm take the global encryption
parameters gep, a set of authority identifiers 𝑆enc, a policy function 𝜑 defined over those authorities, the master
public keys mpkaid associated with the authorities aid ∈ 𝑆enc, and a message 𝑚, and outputs a ciphertext ct.
• Decrypt(gpp, 𝑆, {(aid, skaid,gid, hskaid,gid)}aid∈𝑆, ct) → 𝑚: The decryption algorithm takes in the global public
parameters gpp, a set of authority identifiers 𝑆, and the secret keys skaid,gid and helper decryption keys hskaid,gid,
and a ciphertext ct, and outputs the message 𝑚.

The correctness requirement is that any user registered with a set of authorities that satisfy the access policy associated
with a ciphertext can successfully recover the message. Security says that any set of users who individually do not
satisfy the access policy cannot learn anything about the encrypted message.

Slotted multi-authority registered ABE. Much like in [HLWW23], our constructions of multi-authority registered
ABE will proceed in two steps: (1) we first construct a “slotted” version of the primitive; and (2) we show how to
generically upgrade the slotted primitive to the full primitive. The slotted multi-authority registered ABE scheme
makes the following simplifying assumptions:

• The slotted scheme supports a fixed number of users 𝐿 (which is provided as an explicit parameter to the setup

algorithm GlobalSetup).

• The scheme supports one-shot aggregation rather than incremental updates to the public key. Instead of the
RegPK, UpdateKey algorithms, the slotted scheme has a single Aggregate algorithm that takes as input the
global parameters gpp, and a set of 𝐿 public keys pk1
, . . . , gid𝐿. The aggregate
algorithm outputs a succinct master public key mpk and helper decryption keys hsk𝑖 for each of the users.

, . . . , pk𝐿 for user identifiers gid1

• Finally, the key-generation algorithm is associated with a specific slot index 𝑖 ∈ [𝐿]. Namely, in the slotted
multi-authority registered ABE scheme, the KeyGen algorithm takes a slot index 𝑖 ∈ [𝐿] as input instead of the
user identifier (the user identifier is now specified during aggregation).

The correctness requirement for the slotted scheme states that decryption is successful whenever a user is registered
with a set of authorities that satisfy the ciphertext’s access policy, and moreover, the associated public keys are
all registered to the same slot (across all authorities). The security requirement is that the adversary cannot learn
anything about an encrypted message if there is no single gid∗ and slot 𝑖∗ for which the adversary possesses an
authorized set of secret keys. In Section 6, we show how to compile any slotted multi-authority registered ABE
scheme into a standard multi-authority registered ABE scheme. We also provide an overview of this transformation
later in this section.

Multi-authority registered ABE from pairings. Our first construction of a slotted multi-authority registered ABE
will use composite-order pairing groups. In this setting, we have a cyclic group G of composite order 𝑁 = 𝑝1𝑝2𝑝3𝑝4
(where 𝑝1, 𝑝2, 𝑝3, 𝑝4 are distinct primes). By the Chinese Remainder Theorem, this group decomposes into a product
of groups G1 × G2 × G3 × G4 where |G𝑖 | = 𝑝𝑖 . This group will also be equipped with an efficiently-computable
non-degenerate bilinear map 𝑒 : G × G → G𝑇 . We refer to Section 3.1 for a formal definition.

We start with a simplified description of the slotted registered ABE scheme from [HLWW23]. This construction
will only support an and policy on two attributes a0 and a1 (i.e., the policy a0 ∧ a1). While this is a toy example, it will

4

suffice for illustrating some of the technical challenges involved in generalizing this to the multi-authority setting.
The [HLWW23] construction technically works over composite-order pairing groups, but for ease of exposition, we
just focus on the action in the G1 subgroup and omit the extra randomizing factors from the other subgroups (the
extra components are only needed for security, not correctness). Below, we write 𝑔 to be the generator of G1.

• Common reference string: The common reference string includes a description of the group description

along with the following components.

– General components: The CRS contains random group elements ℎ r← G and 𝑍 = 𝑒 (𝑔, 𝑔)𝛼 where

𝛼 r← Z𝑁 .

– Slot components: For each slot 𝑖 ∈ [𝐿], the CRS contains elements

𝐴𝑖 = 𝑔𝑡𝑖

,

𝐵𝑖 = 𝑔𝛼ℎ𝑡𝑖

, 𝑈𝑖 = 𝑔𝑢𝑖

r← Z𝑁 . These terms are used in both encryption and decryption. Having independent elements
where 𝑡𝑖, 𝑢𝑖
for each slot is necessary to defend against collusion attacks between users registered to different slots.
– Cross terms: Finally, for each pair of slots 𝑖 ≠ 𝑗 ∈ [𝐿], the CRS includes cross-terms 𝑊𝑗,𝑖 = 𝑔𝑡𝑖𝑢 𝑗 , which

are used for decryption.

• User keys: To sample a public key for slot 𝑖, the user samples 𝑟𝑖

for 𝑗 ≠ 𝑖 ∈ [𝐿]. The public and secret keys are then

r← Z𝑁 , and computes 𝑇𝑖 = 𝑔𝑟𝑖 and 𝑉𝑗,𝑖 = 𝐴𝑟 𝑗

𝑖

pk = (cid:0)𝑇𝑖 , {𝑉𝑗,𝑖 } 𝑗≠𝑖 (cid:1)

,

sk = 𝑟𝑖 .

• Aggregation: To aggregate a collection of 𝐿 public keys pk𝑖 = (𝑇𝑖, {𝑉𝑗,𝑖 } 𝑗≠𝑖 ) together with their associated
attributes 𝑆𝑖 ⊆ {a0, a1} into a single master public key, the key curator computes an aggregated public key ˆ𝑇
and for each 𝑏 ∈ {0, 1}, an attribute-specific encryption key ˆ𝑈𝑏 (associated with the attribute a𝑏):

ˆ𝑇 =

(cid:214)

𝑖 ∈ [𝐿]

𝑇𝑖

,

ˆ𝑈𝑏 =

(cid:214)

𝑈𝑖 .

𝑖 ∈ [𝐿]:a𝑏 ∉𝑆𝑖

Finally, the key-curator computes a set of “cross terms” which will be important for decryption:

ˆ𝑉𝑖 =

(cid:214)

𝑗≠𝑖

𝑉𝑗,𝑖

,

ˆ𝑊𝑖,𝑏 =

(cid:214)

𝑊𝑗,𝑖

𝑗≠𝑖:a𝑏 ∉𝑆 𝑗

The final master public key and helper decryption keys consists of the group elements
(cid:16) ˆ𝑇 , { ˆ𝑈𝑏 }𝑏 ∈ {0,1}

(cid:16) ˆ𝑉𝑖, { ˆ𝑊𝑖,𝑏 }𝑏 ∈ {0,1}

mpk =

hsk𝑖 =

(cid:17)

(cid:17)

,

.

• Encryption: To encrypt a message 𝜇, the encryptor samples randomness 𝑠 r← Z𝑁 , and two group elements

ℎ0, ℎ1 such that ℎ0ℎ1 = ℎ. Then, the encrypter constructs the following components:

– Message-embedding components: 𝐶1 = 𝜇 · 𝑍 𝑠 and 𝐶2 = 𝑔𝑠 .
– Slot-specific blinding: 𝐸slot = ˆ𝑇 −𝑠 .
– Attribute-specific blinding: For each 𝑏 ∈ {0, 1}, 𝐸attrib,𝑏 = ˆ𝑈 −𝑠
𝑏 .

The final ciphertext is then (𝐶1, 𝐶2, 𝐶3,0, 𝐶3,1) where1

𝐶3,0 = ℎ𝑠

0 · 𝐸slot · 𝐸attrib,0

, 𝐶3,1 = ℎ𝑠

1 · 𝐸slot · 𝐸attrib,1.

Recall that we are considering the conjunction policy a0 ∧ a1.

1Here, we slightly diverge from the construction of [HLWW23] by bundling the slot-specific and the attribute-specific components together (in
𝐶3,0 and 𝐶3,1). The work of [HLWW23] separate these into separate terms.

5

• Decryption: For a user in slot 𝑖 ∈ [𝐿] to decrypt, they should satisfy two requirements: (1) they know the
secret key for the public key for slot 𝑖, and (2) slot 𝑖 is registered to both attributes. These correspond to being
able to remove the slot-specific and attribute-specific blinding components respectively. To decrypt, the user
first computes

𝐶1
𝑒 (𝐶2, 𝐵𝑖 )

𝜇 · 𝑒 (𝑔, 𝑔)𝛼𝑠
𝑒 (𝑔, 𝑔)𝛼𝑠𝑒 (𝑔, ℎ)𝑠𝑡𝑖
This yields the message blinded by 𝑒 (𝑔, ℎ) −𝑠𝑡𝑖 . To cancel out the 𝑒 (𝑔, ℎ) −𝑠𝑡𝑖 term, we observe that 𝐶3,0, 𝐶3,1
essentially contain an additive secret sharing of ℎ𝑠 . Pairing with 𝐴𝑖 yields 𝑒 (𝑔, ℎ)𝑠𝑡𝑖 . However, pairing 𝐶3,0, 𝐶3,1
with 𝐴𝑖 also result in additional terms 𝑒 (𝐴𝑖, 𝐸slot) and 𝑒 (𝐴𝑖, 𝐸attrib,𝑏), respectively, which need to be removed as
follows:

𝜇
𝑒 (𝑔, ℎ)𝑠𝑡𝑖

=

=

.

– Slot check: First, we have

𝑔𝑡𝑖 , (cid:214)
𝑒 (𝐴𝑖, 𝐸slot) = 𝑒 (cid:169)
(cid:173)
𝑗 ∈ [𝐿]
(cid:171)

𝑔−𝑠𝑟 𝑗 (cid:170)
(cid:174)
(cid:172)

= 𝑒 (𝑔, 𝑔) −𝑠𝑡𝑖 (cid:205)𝑗 ∈ [𝐿] 𝑟 𝑗 .

We can equivalently write this as

𝑒 (𝐴𝑖, 𝐸slot) = 𝑒 (𝑔, 𝑔) −𝑠𝑡𝑖 (cid:205)𝑗 ≠𝑖 𝑟 𝑗 · 𝑒 (𝑔, 𝑔) −𝑠𝑡𝑖𝑟𝑖 ,

which we can express as follows:

𝑒 (𝐶2, ˆ𝑉𝑖 ) = 𝑒

(cid:33)

(cid:32)
𝑔𝑠, (cid:214)
𝑗≠𝑖
𝑖 ) = 𝑒 (𝑔𝑠, 𝑔𝑡𝑖𝑟𝑖 ) = 𝑒 (𝑔, 𝑔)𝑠𝑡𝑖𝑟𝑖

𝑔𝑡𝑖𝑟 𝑗

𝑒 (𝐶2, 𝐴𝑟𝑖

= 𝑒 (𝑔, 𝑔)𝑠𝑡𝑖 (cid:205)𝑗 ≠𝑖 𝑟 𝑗

This means

– Policy check: Next, we have

𝑒 (𝐴𝑖, 𝐸slot) · 𝑒 (𝐶2, ˆ𝑉𝑖 ) · 𝑒 (𝐶2, 𝐴𝑟𝑖

𝑖 ) = 1.

𝑔𝑡𝑖 , (cid:214)
𝑒 (𝐴𝑖, 𝐸attrib,𝑏) = 𝑒 (cid:169)
(cid:173)
(cid:171)

𝑗 ∈ [𝐿]:a𝑏 ∉𝑆 𝑗

𝑔−𝑠𝑢 𝑗 (cid:170)
(cid:174)
(cid:172)

= 𝑒 (𝑔, 𝑔) −𝑠𝑡𝑖 (cid:205)𝑗 ∈ [𝐿]:a𝑏 ∉𝑆 𝑗

𝑢 𝑗 .

If the user (for slot 𝑖) is authorized (for the policy a0 ∧ a1), then they possess attributes a0 and a1. In this
case, for all 𝑏 ∈ {0, 1}, a𝑏 ∈ 𝑆𝑖 . This means { 𝑗 ∈ [𝐿] : a𝑏 ∉ 𝑆 𝑗 } = { 𝑗 ≠ 𝑖 : a𝑏 ∉ 𝑆 𝑗 }. Now, by definition of
ˆ𝑊𝑖,𝑏, we have

𝑔𝑠, (cid:214)
𝑒 (𝐶2, ˆ𝑊𝑖,𝑏) = 𝑒 (cid:169)
(cid:173)
(cid:171)

𝑗≠𝑖:a𝑏 ∉𝑆 𝑗

𝑔𝑡𝑖𝑢 𝑗 (cid:170)
(cid:174)
(cid:172)

= 𝑒 (𝑔, 𝑔)

𝑠𝑡𝑖 (cid:205)𝑗 ∈ [𝐿]:a𝑏 ∉𝑆 𝑗

𝑢 𝑗 .

This means

𝑒 (𝐴𝑖, 𝐸attrib,𝑏) · 𝑒 (𝐶2, ˆ𝑊𝑖,𝑏) = 1.
Putting everything together, for 𝑏 ∈ {0, 1}, the decrypter first computes
𝐷a𝑏 = 𝑒 (𝐶3,𝑏, 𝐴𝑖 ) · 𝑒 (𝐶2, ˆ𝑉𝑖𝐴𝑟𝑖

𝑖

ˆ𝑊𝑖,𝑏)
𝑏, 𝐴𝑖 )𝑒 (𝐸slot, 𝐴𝑖 )𝑒 (𝐸attrib,𝑏, 𝐴𝑖 )𝑒 (𝐶2, ˆ𝑉𝑖 )𝑒 (𝐶2, 𝐴𝑟𝑖
𝑏, 𝐴𝑖 ).

= 𝑒 (ℎ𝑠
= 𝑒 (ℎ𝑠

𝑖 )𝑒 (𝐶2, ˆ𝑊𝑖,𝑏)

Finally, the decrypter outputs

𝐶1
𝑒 (𝐶2, 𝐵𝑖 )

· 𝐷a0 · 𝐷a1 =

𝜇
𝑒 (𝑔, ℎ)𝑠𝑡𝑖

· 𝑒 (ℎ𝑠, 𝐴𝑖 ) =

𝜇
𝑒 (𝑔, ℎ)𝑠𝑡𝑖

· 𝑒 (𝑔, ℎ)𝑠𝑡𝑖 = 𝜇.

6

Independent aggregation.
First, we observe that the aggregation algorithm in the above scheme already is naturally
decomposable. An authority (with associated attribute a) can take a collection of public keys pka,𝑖 = (𝑇a,𝑖, {𝑉a,𝑗,𝑖 } 𝑗≠𝑖 )
and compute the aggregated terms ˆ𝑇a, ˆ𝑈a, ˆ𝑉a,𝑖, ˆ𝑊a,𝑖 as in the single-authority scheme. When it comes time to encrypt,
the encrypter can compute the ciphertext components 𝐶1, 𝐶2 exactly as above. For the slot-specific and attribute-
specific components 𝐸slot and 𝐸attrib,𝑏 that comprise 𝐶3,𝑏, the encrypter would then use the aggregated components
ˆ𝑇a𝑏 , ˆ𝑈a𝑏 from the relevant authority a𝑏.

Preventing user collusion. The main security challenge in the multi-authority setting is preventing the adversary
from combining key components for different user identifiers gid across multiple authorities to decrypt an unauthorized
ciphertext. Of course, for correctness, the user should be able to combine key components for a common user identifier.
In multi-authority ABE, the standard approach to prevent collusion is to use a hash 𝐻 (gid) of the user identifier
as a source of common randomness to tie together the secret keys issued by different authorities for the same
gid [LW11, RW15, DKW21, DKW23, WWW22]. With the exception of [WWW22], the hash function is modeled as a
random oracle in the security analysis.

In the registration-based setting, the secret keys are chosen by the user rather than a central authority. Thus, to
bind the user keys to a particular gid, the key curator uses 𝐻 (gid) to derive the common randomness for each gid at
aggregation time. In particular, the key curator now computes the attribute-specific encryption key ˆ𝑈a as

ˆ𝑈a =

(cid:214)

𝑖 ∈ [𝐿]

𝐻 (gida,𝑖 ),

where 𝐻 (·) outputs a group element in G1 and gida,𝑖 is the user identifier registered to authority a on slot 𝑖. An
important distinction between the single-authority scheme sketched above and the multi-authority scheme is the fact
that in the attribute-specific encryption key, every slot index 𝑖 ∈ [𝐿] must be associated with some term 𝐻 (gidaid,𝑖 ).
This will be important to prevent collusion attacks (where a user tries to mix and match components associated with
different authorities). We contrast this with the single-authority setting where it was sufficient for the key curator to
omit 𝑈𝑖 for any slot 𝑖 associated with an user that does not possess the associated attribute. Finally, a straightforward
way in the multi-authority setting for ensuring every slot is associated with some gida,𝑖 is to have the key curator
associate a dummy key with any unused slot.

Returning now to the construction, in the ciphertext, to ensure 𝐸attrib,𝑏 only cancels out when the decrypter uses

the same user identifier gid, the encryptor additionally samples 𝑠0

r← Z𝑁 and computes

𝐸attrib,0 = ˆ𝑈 𝑠0
a0

,

𝐸attrib,1 = ˆ𝑈 −𝑠0
a1

.

The key observation is that 𝐻 (gida0,𝑖 )𝑠0 and 𝐻 (gida1,𝑖 ) −𝑠0 cancel out only when the same gid is associated with slot 𝑖.

Removing the random oracle. While the above change prevents collusion between users with different user
identifiers, it introduces additional obstacles for correctness. This is because in addition to computing the attribute-
specific encryption key ˆ𝑈a, each key curator also needs to compute the (aggregated) cross terms ˆ𝑊a,𝑖,𝑏 to allow users
to efficiently cancel out the attribute-specific blinding terms during decryption. In the single-authority scheme, the
key curator computes ˆ𝑊𝑖,𝑏 from the cross-terms 𝑊𝑗,𝑖 = 𝑔𝑡𝑖𝑢 𝑗 in the CRS. In our multi-authority scheme, we have
replaced the attribute-specific encryption key ˆ𝑈 = (cid:206)𝑖 ∈ [𝐿]:a∉𝑆𝑖
𝑈𝑖 with ˆ𝑈a = (cid:206)𝑖 ∈ [𝐿] 𝐻 (gida,𝑖 ), so it is no longer clear
which cross terms we would include in the CRS to ensure correctness. Indeed, the choice of cross terms seemingly
depends on the set of potential user identifiers.

However, we observe that in the (slotted) registration-based setting, our requirements on the hash function 𝐻
are in fact much weaker than that in the non-registered setting. This is because in regular multi-authority ABE,
authorities have the ability to issue secret-key components for any number of user identifiers, and the ability to find
any nontrivial algebraic relationship between the hashes of any pair of distinct identifiers could compromise security.
In the slotted registered setting, the slot-specific components already prevent keys registered to different slots
from being combined in a way that enables decryption. Suppose we hone in on a single slot. In this example where
the policy is a conjunction of two attributes, the decrypter can essentially use at most two different gid’s to try and
decrypt (one for each authority/attribute appearing in the challenge ciphertext). Thus, it suffices to rule out algebraic

7

relations between only two gid’s. As such, we can instantiate the hash function 𝐻 with a (keyed) 2-universal hash
function

𝐻 ( (cid:174)𝑈𝑖, gid) = 𝑈𝑖,0 · 𝑈 gid
𝑖,1

where (cid:174)𝑈𝑖 = (𝑈𝑖,0, 𝑈𝑖,1) and we sample (cid:174)𝑈𝑖
(𝑈 𝑡 𝑗
𝑖,1) and compute the cross terms as
𝑖,0

, 𝑈 𝑡 𝑗

r← G2 for each slot 𝑖. This way, we can simultaneously give out (cid:174)𝐾𝑖,𝑗 =

ˆ𝑊𝑖 =

(cid:214)

𝑗≠𝑖

𝐻 ( (cid:174)𝐾𝑗,𝑖, gid𝑖 ) =

𝐻 ( (cid:174)𝑈 𝑗, gid𝑖 )𝑡𝑖 .

(cid:214)

𝑗≠𝑖

More generally, for policies involving 𝑃 attributes, we would use a 𝑃-universal hash function. Putting everything
together, our slotted multi-authority registered ABE scheme (for policies involving up to 2 attributes) is defined as
follows:

• Common reference string: The common reference string includes a description of the group description

along with the following components:

– General components: The CRS contains random group elements ℎ r← G and 𝑍 = 𝑒 (𝑔, 𝑔)𝛼 where

𝛼 r← Z𝑁 .

– Slot components: For each slot 𝑖 ∈ [𝐿], the CRS contains elements

𝐴𝑖 = 𝑔𝑡𝑖

,

𝐵𝑖 = 𝑔𝛼ℎ𝑡𝑖

,

(cid:174)𝑈𝑖 = (𝑔𝑢𝑖,0, 𝑔𝑢𝑖,1)

where 𝑡𝑖, 𝑢𝑖,0, 𝑢𝑖,1
scheme, and (cid:174)𝑈𝑖 is the hash key used to protect against collusion attacks involving multiple gid’s.

r← Z𝑁 . The slot components 𝐴𝑖, 𝐵𝑖 serve the same purpose as in the single-authority

– Cross terms: Finally, for each pair of slots 𝑖 ≠ 𝑗, the CRS includes (cid:174)𝐾𝑗,𝑖 = (𝑔𝑡𝑖𝑢 𝑗,0, 𝑔𝑡𝑖𝑢 𝑗,1), which are used

for decryption.

• User keys: User keys are computed exactly as in the single authority scheme, where the user samples 𝑟𝑖

r← Z𝑁

and computes 𝑇𝑖 = 𝑔𝑟𝑖 and 𝑉𝑗,𝑖 = 𝐴𝑟 𝑗

𝑖

for 𝑗 ≠ 𝑖. The public and secret keys are then
pk = (cid:0)𝑇𝑖 , {𝑉𝑗,𝑖 } 𝑗≠𝑖 (cid:1)

sk = 𝑟𝑖 .

,

• Aggregation: To aggregate a collection of public keys pka,𝑖 = (cid:0)𝑇𝑖, {𝑉𝑗,𝑖 } 𝑗≠𝑖 (cid:1) along with their associated user
identifiers gida,𝑖 , the key curator (associated with the attribute a) first computes ˆ𝑇a = (cid:206)𝑖 ∈ [𝐿] 𝑇𝑖 . To encode the
gid’s associated with each slot, the key curator computes

ˆ𝑈a =

(cid:214)

𝑖 ∈ [𝐿]

𝑈𝑖,0 · 𝑈 gida,𝑖

𝑖,1

Finally, the key curator also computes the cross terms

ˆ𝑉a,𝑖 =

(cid:214)

𝑗≠𝑖

𝑉𝑗,𝑖

,

ˆ𝑊a,𝑖 =

𝐾𝑗,𝑖,0𝐾 gida,𝑖
𝑗,𝑖,1

(cid:214)

𝑗≠𝑖

The final master public key and helper decryption keys consists of group elements

mpka = ˆ𝑇a, ˆ𝑈a

,

hska,𝑖 = ˆ𝑉a,𝑖, ˆ𝑊a,𝑖

• Encryption: To encrypt a message 𝜇 under the access policy a0 ∧ a1, the encryptor first parses the two

attribute master public keys

and samples randomness 𝑠, 𝑠0
the following components:

mpka𝑏 = ˆ𝑇a𝑏 , ˆ𝑈a𝑏

r← Z𝑁 , along with two group elements ℎ0, ℎ1 such that ℎ0ℎ1 = ℎ. It the constructs

8

– Message-embedding components: 𝐶1 = 𝜇 · 𝑍 𝑠 and 𝐶2 = 𝑔𝑠 .
– Slot-specific blinding: 𝐸slot,0 = ˆ𝑇 −𝑠
– User-identifier-specific blinding: 𝐸gid,0 = ˆ𝑈 𝑠0
The final ciphertext is then (𝐶1, 𝐶2, 𝐶3,0, 𝐶3,1, 𝐶4) where
𝐶3,0 = ℎ𝑠

a0 and 𝐸slot,1 = ˆ𝑇 −𝑠
a1 .

, 𝐶3,1 = ℎ𝑠

0 · 𝐸slot · 𝐸gid,0

a0 and 𝐸gid,1 = ˆ𝑈 −𝑠0

a1

1 · 𝐸slot · 𝐸gid,1

.

, 𝐶4 = 𝑔𝑠0 .

• Decryption: To decrypt, a user in slot 𝑖 starts by computing

𝐶1
𝑒 (𝐶2, 𝐵𝑖 )

=

𝜇 · 𝑒 (𝑔, 𝑔)𝛼𝑠
𝑒 (𝑔, 𝑔)𝛼𝑠𝑒 (𝑔, ℎ)𝑠𝑡𝑖

=

𝜇
𝑒 (𝑔, ℎ)𝑠𝑡𝑖

.

As in the single authority scheme, the user can compute 𝑒 (𝐴𝑖, 𝐶3,0𝐶3,1) to obtain 𝑒 (𝑔, ℎ)𝑠𝑡𝑖 with extraneous terms
of the form 𝑒 (𝐴𝑖, 𝐸slot) and 𝑒 (𝐴𝑖, 𝐸gid,𝑏). Similar to the single-authority scheme, these terms can be removed via
the following procedures:

– Slot check: This process proceeds almost exactly as the single-authority version, where we use the fact

that

𝑒 (𝐴𝑖, 𝐸slot,b) · 𝑒 (𝐶2, ˆ𝑉a𝑏,𝑖 ) · 𝑒 (𝐶2, 𝐴𝑟𝑖
𝑖 ) = 1.
𝑖 ) requires knowledge of the secret key 𝑟𝑖 .
– Policy check: Although the definition of 𝐸gid is different from 𝐸attrib in the single-authority setting, we

Note that computing 𝑒 (𝐶2, 𝐴𝑟𝑖

can still write

In addition, for 𝑏 ∈ {0, 1},

This means

𝑔𝑡𝑖 , (cid:214)
𝑒 (𝐴𝑖, 𝐸gid,0) = 𝑒 (cid:169)
(cid:173)
𝑗 ∈ [𝐿]
(cid:171)

𝑔𝑠0 (𝑢 𝑗,0+𝑢 𝑗,1gida0,𝑗 ) (cid:170)
(cid:174)
(cid:172)
= 𝑒 (𝑔, 𝑔)𝑠0𝑡𝑖 (cid:205)𝑗 ∈ [𝐿] (𝑢 𝑗,0+𝑢 𝑗,1gida0,𝑗 )

𝑔𝑡𝑖 , (cid:214)
𝑒 (𝐴𝑖, 𝐸gid,1) = 𝑒 (cid:169)
(cid:173)
𝑗 ∈ [𝐿]
(cid:171)

𝑔−𝑠0 (𝑢 𝑗,0+𝑢 𝑗,1gida1,𝑗 ) (cid:170)
(cid:174)
(cid:172)
= 𝑒 (𝑔, 𝑔) −𝑠0𝑡𝑖 (cid:205)𝑗 ∈ [𝐿] (𝑢 𝑗,0+𝑢 𝑗,1gida1,𝑗 )

𝑒 (𝐶4, ˆ𝑊a𝑏,𝑖 ) = 𝑒 (𝑔, 𝑔)

𝑠0𝑡𝑖 (cid:205)𝑗 ≠𝑖 (𝑢 𝑗,0+𝑢 𝑗,1gida𝑏 ,𝑗 ) .

𝑒 (𝐴𝑖, 𝐸gid,0) · 𝑒 (𝐶4, ˆ𝑊a0,𝑖 ) −1 = 𝑒 (𝑔, 𝑔)𝑠0𝑡𝑖 (𝑢𝑖,0+𝑢𝑖,1gida0,𝑖 )
𝑒 (𝐴𝑖, 𝐸gid,1) · 𝑒 (𝐶4, ˆ𝑊a1,𝑖 ) = 𝑒 (𝑔, 𝑔) −𝑠0𝑡𝑖 (𝑢𝑖,0+𝑢𝑖,1gida1,𝑖 )

When gida0,𝑖 = gida1,𝑖 , then

𝑒 (𝐴𝑖, 𝐸gid,0) · 𝑒 (𝐶4, ˆ𝑊a0,𝑖 ) −1 · 𝑒 (𝐴𝑖, 𝐸gid,1) · 𝑒 (𝐶4, ˆ𝑊a1,𝑖 ) = 1.

Taken together, the decrypter first computes

𝐷a0 = 𝑒 (𝐶3,0, 𝐴𝑖 ) · 𝑒 (𝐶2, ˆ𝑉a0,𝑖𝐴𝑟𝑖
𝐷a1 = 𝑒 (𝐶3,1, 𝐴𝑖 ) · 𝑒 (𝐶2, ˆ𝑉a1,𝑖𝐴𝑟𝑖

𝑖 ) · 𝑒 (𝐶4, ˆ𝑊a0,𝑖 ) −1,
𝑖 ) · 𝑒 (𝐶4, ˆ𝑊a1,𝑖 ).

Then it outputs

𝐶1
𝑒 (𝐶2, 𝐵𝑖 )

· 𝐷a0 · 𝐷a1 = 𝜇.

9

Slotted to standard multi-authority registered ABE. To lift a slotted multi-authority registered ABE scheme to
a normal multi-authority ABE scheme (which supports dynamic user registration), we apply a similar “powers-of-two
transformation” as in [GHMR18, HLWW23]. However, the lack of coordination between authorities introduces several
additional complications. Recall the notion of slotted (multi-authority) registered ABE imposes a few important
limitations compared to the standard primitive:

• Handling dynamic registrations. The scheme supports one-shot aggregation rather than incremental
updates to the public key. In the single-authority setting, this is handled by instantiating 𝑘 = log 𝐿 schemes
where the 𝑖th scheme supports 2𝑖 users. By updating the master public keys associated with each scheme only
when a multiple of 2𝑖 keys are registered, we ensure that the number of key updates for any individual user is
logarithmic. At encryption time, the encrypter encrypts to all 𝑘 such schemes under the same access policy. In
the multi-authority setting, users may register their attributes with different authorities in an arbitrary order
and moreover, a single user’s keys might end up in different sub-schemes across different authorities (e.g., as
part of the 𝑖th master public key for one authority, and the 𝑗 th master public key for a different authority). Thus,
rather than having 𝑘 independent master public keys, we additionally need our schemes to support a policy
over all of the 𝑘 sub-schemes maintained by each authority. The challenge now is that our slotted approach
assumes the number of slots is the same across authorities, but the powers-of-two approach assumes authorities
maintain schemes with differing number of slots.

We solve this problem by padding (and virtualization). Namely, each authority in our scheme functions as 𝑘
“authorities” for the underlying slotted scheme (that supports 𝐿 users). At any point in time, the 𝑖th scheme
contains a maximum of 2𝑖 users, and the remaining slots will be filled by “dummy keys” (included as part of
the public parameters). This mimics the powers-of-two approach (which ensures users only need to retrieve
polylogarithmically-many decryption updates), but has the additional property that there is only a single slotted
scheme at all times; the authority is just managing (1 + log 𝐿) virtual authorities. When encrypting to an access
policy 𝜑, we replace it with an augmented policy 𝜑 ′ where each instance of the authority aid is replaced with
the tuple (cid:212)𝑖 ∈ [𝑘 ] (aid, 𝑖), where (aid, 𝑖) is the identifier for the 𝑖th virtual authority maintained by authority aid.

• Synchronizing slots across authorities. The key-generation algorithm for the slotted scheme is tied to
a specific slot 𝑖 ∈ [𝐿]. In the single-authority setting, the user first uses the CRS components to compute
the message blinded with the slot-specific randomness (specifically 𝑒 (𝑔, ℎ)𝑠𝑡𝑖 ), before using their secret key to
remove this term. In the multi-authority setting, without any additional coordination, users may be assigned
different “slots” for each authority and consequently, generate incompatible key components that are insufficient
for decryption. At the same time, since each slot for any given authority can only map to a single user, we
cannot hope to map arbitrary user identifiers into a polynomial number of slots without collisions. Our solution
is to use a cover-free family of sets (i.e., families of sets where no set is contained within the union of 𝑁 other
sets within the family) [KS64, EFF85]. Specifically, each gid is associated with a set 𝐹gid in the cover-free set
system. When generating a key, the user would generate |𝐹gid| copies, one for each slot 𝑖 ∈ 𝐹gid and register all
|𝐹gid| copies with the key curator (if another user has already registered their key in slot 𝑖, then the key curator
skips the key). The cover-free property ensures that for any gid∗ appearing in a given ciphertext, there always
exists some slot 𝑖∗ where gid∗ is the only gid mapped to that slot. This ensures decryption correctness and only
incurs polynomial overhead (in the total number of slots).

Security analysis. We prove security of our construction using the dual system methodology [Wat09, LW10],
where we step through a hybrid sequence and gradually replace the challenge ciphertext and the slot parameters (in
the CRS) with semi-functional versions. The invariant is that keys associated with semi-functional slots can decrypt
normal ciphertexts and keys associated with normal slots can decrypt semi-functional ciphertexts. However, keys
registered to semi-functional slots cannot decrypt semi-functional ciphertexts. Once the ciphertext and all of the slots
are in the semi-functional mode, we have removed the adversary’s ability to decrypt the challenge ciphertext, and
can directly argue semantic security. While this high-level blueprint has been successfully used to realize many forms
of ABE [Wat09, LW10, LOS+10, LW11, HLWW23, ZZGQ23, GLWW24], we highlight some of the technical challenges
unique to our setting:

10

• Enabling post-challenge corruptions: In registered ABE, the adversary can corrupt registered users at any
time and obtain their secret key. This can happen before as well as after seeing the challenge ciphertext. In
prior works on single-authority registered ABE, there was no need to consider post-challenge corruptions. This
is because once the adversary requests the challenge ciphertext, the adversary has fully determined which set
of registered users can and cannot decrypt. The work of [HLWW23] thus shows how to generically convert any
adversary that makes post-challenge corruption queries into one that corrupts all unauthorized users before
requesting the challenge ciphertext. Thus, without loss of generality, in normal registered ABE, there is no
need to separately handle post-challenge corruption queries. In multi-authority registered ABE, this approach
no longer applies and security against adversaries only making pre-challenge corruption queries does not
appear to generically imply security against adversaries that can make post-challenge corruption queries (see
Remark 4.7).

Fortunately, the bulk of the dual system argument is compatible with these post-challenge corruption queries.
The main exception to this is handling a “proof of well-formedness” attached to the public keys in our scheme
to ensure an adversary does not submit public keys outside the support of KeyGen. In [HLWW23], these proofs
are built using an explicit algebraic validity-check mechanism, while in [ZZGQ23], they attach a quasi-adaptive
non-interactive zero-knowledge (NIZK) proof to each public key. In both cases, these proofs of well-formedness
are tied to the particular construction and need to be carefully integrated into the security analysis. While
it seems plausible that these approaches generalize to the multi-authority registered ABE setting and still
allow us to prove security against post-challenge corruption queries, we opt for a simpler and more modular
approach. Namely, we first consider security against “semi-malicious” adversaries that are constrained to only
registering keys that are in the support of the honest key-generation algorithm (i.e., in the security game, the
adversary provides the key-generation randomness used to sample any key it chooses). We then show that
our dual-system proof strategy is sufficient to prove semi-malicious security even against adversaries that can
make post-challenge corruption queries. Finally, we show that any semi-maliciously-secure scheme can be
generically lifted to full security using standard (simulation-sound) non-interactive zero-knowledge (NIZK)
proofs of knowledge [Sah99, DDO+01].

• Delayed gid programming. When executing a dual-system proof strategy for multi-authority ABE (c.f.,
[LW11]), one typically switches the decryption keys from normal mode to semi-functional mode through a
sequence of hybrids. Each hybrid focuses on switching the keys associated with a single gid∗. For instance, in
the [LW11] analysis, to switch the keys associated with gid∗ from normal to semi-functional, their strategy
is to program 𝐻 (gid∗) to output an element in G1 × G2 (i.e., introduce a G2 component into 𝐻 (gid∗)). This
introduces an additional blinding factor into the secret keys associated with gid∗, which allows the reduction
to replace a normal key for gid∗ with a semi-functional one. Before moving on to the next gid∗∗ ≠ gid∗, they
need to first restore 𝐻 (gid∗) to outputting an element of G1. Otherwise, they cannot switch keys associated
with gid∗∗ to semi-functional ones. In our construction, we replace the random oracle 𝐻 with a keyed hash
function. This means the public parameters is already committing to the value of 𝐻 (gid) before knowing
exactly which user identifiers gid the adversary will query in the security proof. Thus, executing a similar
proof strategy [LW11] would require the adversary to pre-commit to the gid’s for which it will require keys.
This leads to a statically-secure scheme.

To prove adaptive security in this work, we instead rely on a delayed programming strategy. Like [LW11], we
inject additional randomness into the hash key (cid:174)𝑈𝑖 (for slot 𝑖). We then use this randomness in conjunction with
the encryption randomness to program the user-identifier-specific blinding factors 𝐸gid,𝑏 that appear in the
challenge ciphertext. The key observation is that the challenge ciphertext is constructed after the adversary has
selected the user identifier gid𝑖 associated with each slot 𝑖. We refer to Sections 5.2.4 and 5.2.5 for more details.

An unbounded scheme via obfuscation. To demonstrate the feasibility of multi-authority registered ABE that
can support an unbounded polynomial number of users as well as general circuit access policies, we construct such a
scheme from indistinguishability obfuscation (𝑖O). Our construction shares a similar high-level structure with the
obfuscation-based registered ABE scheme in [HLWW23]. Namely, the master public key mpka for each authority

11

(with attribute a) is a hash of the (gid, pk) pairs registered to that authority while the ciphertext is an obfuscated
program with the relevant authority master public keys mpka, the access policy 𝐶, and the message 𝜇 embedded
inside. The obfuscated program takes the following inputs:

• a set of attributes 𝑆 that satisfies the policy (i.e., 𝐶 (𝑆) = 1);

• a user identifier gid∗;

• a public key pk∗

a for each a ∈ 𝑆 together with the associated secret key sk∗
a;

• local openings of (gid∗, pk∗

a) to mpka for all a ∈ 𝑆

The obfuscated program checks that the policy is satisfied, that the secret keys are valid, and that the local openings are
valid. If all of the conditions pass, then the program outputs the message 𝜇. We give the formal details along with the
security proof in Section 7. Notably, we leverage function-binding hash functions [FWW23] to avoid a subexponential
security loss in the reduction (i.e., which would be incurred by a proof strategy that iterates over every possible user
identifier gid). Our proof technique here relies on function-binding hash functions for a new class of predicates which
we call unique-block-selection predicates (see Definition 7.3). We show how to construct function-binding hash
functions for this family of predicates using a leveled homomorphic encryption scheme in Appendix C; our approach
follows the same structure as earlier constructions of somewhere statistically binding hash functions [HW15] or
function-binding hash functions for disjunctions [FWW23]. In addition, to support post-challenge corruption queries,
we replace the public-key encryption scheme in the above sketch with a non-committing encryption scheme.

3 Preliminaries

We begin by introducing the notation we use in this work. Many of our conventions are taken directly from [HLWW23].
We write 𝜆 to denote the security parameter. For a positive integer 𝑛 ∈ N, we write [𝑛] to denote the set {1, . . . , 𝑛},
[0, 𝑛] to denote the set {0, . . . , 𝑛}, and Z𝑛 to denote the integers modulo 𝑛. For a set 𝑆, we write 2𝑆 to denote the
power set of 𝑆. For a finite set 𝑆, we write 𝑥 r← 𝑆 to denote sampling an element uniformly at random from 𝑆. We use
bold uppercase letters (e.g., A, B) to denote matrices and bold lowercase letters (e.g., u, v) to denote vectors. We use
non-boldface letters to refer to their components (e.g., v = [𝑣1, . . . , 𝑣𝑛] T). We write poly(𝜆) to denote a function that
is bounded by a fixed polynomial in 𝜆 and negl(𝜆) to denote a function that is 𝑜 (𝜆−𝑐 ) for all 𝑐 ∈ N. We say an event
occurs with overwhelming probability if its complement occurs with negligible probability. We say an algorithm is
efficient if it runs in probabilistic polynomial time in its input length.

Access structures and linear secret sharing. We recall the definition of monotone access structures and linear
secret sharing which we use in this work. Our presentation is taken verbatim from that of [HLWW23].
Definition 3.1 (Access Structure [Bei96]). Let 𝑆 be a set and let 2𝑆 denote the power set of 𝑆 (i.e., the set of all subsets
of 𝑆). An access structure on 𝑆 is a set A ⊆ 2𝑆 \ ∅ of non-empty subsets of 𝑆. We refer to the elements of A as the
authorized sets and those not in A as the unauthorized sets. We say an access structure is monotone if for all sets
𝑆1, 𝑆2 ∈ 2𝑆 , if 𝑆1 ∈ A and 𝑆1 ⊆ 𝑆2, then 𝑆2 ∈ A.
Definition 3.2 (Linear Secret Sharing Scheme [Bei96]). Let Φ be a set of parties. A linear secret sharing scheme over
a ring Z𝑁 for Φ is a pair (M, 𝜌), where M ∈ Zℓ ×𝑛
𝑁 is a “share-generating” matrix and 𝜌 : [ℓ] → Φ is a “row-labeling”
function. The pair (M, 𝜌) satisfy the following properties:

• Share generation: To share a value 𝑠 ∈ Z𝑁 , sample 𝑣2, . . . , 𝑣𝑛

r← Z𝑁 and define the vector v = [𝑠, 𝑣2, . . . , 𝑣𝑛] T.

Then, u = Mv is the vector of shares where 𝑢𝑖 ∈ Z𝑁 belongs to party 𝜌 (𝑖) for each 𝑖 ∈ [ℓ].

• Share reconstruction: Let 𝑆 ⊆ Φ be a set of parties and let 𝐼𝑆 = {𝑖 ∈ [ℓ] : 𝜌 (𝑖) ∈ 𝑆 } be the row indices
associated with 𝑆. Let M𝑆 ∈ Z|𝐼𝑆 | ×𝑛
be the matrix formed by taking the subset of rows in M that are indexed
by 𝐼𝑆 . If 𝑆 is an authorized set of parties, then there exists a vector 𝝎𝑆 ∈ Z|𝐼𝑆 |
1, where
1 = [1, 0, . . . , 0] denotes the first elementary basis vector. Conversely, if 𝑆 ⊆ Φ is an unauthorized set of parties,
eT

𝑁 such that 𝝎 T

𝑆 M𝑆 = eT

𝑁

12

1 is not in the row-span of M (i.e., there does not exist 𝝎𝑆 ∈ Z|𝑆 |
then eT
𝑆 is unauthorized, there exists a vector v∗ ∈ Z𝑛 where the first component 𝑣 ∗
vector v∗ is orthogonal to the rows of M associated with the attributes in 𝑆).

𝑁 where 𝝎 T

𝑆 M𝑆 = eT

1). Equivalently, when
1 = 1 such that M𝑆 v∗ = 0 (i.e., the

3.1 Composite-Order Pairing Groups

We now recall the notion of a composite-order pairing group along with the primary cryptographic assumptions we
use in this work.

Definition 3.3 (Four-Prime Composite-Order Bilinear Group [BGN05]). A (symmetric) four-prime composite-order
bilinear group generator is an efficient algorithm CompGroupGen that takes as input the security parameter 𝜆 and
outputs a description (G, G𝑇 , 𝑝1, 𝑝2, 𝑝3, 𝑝4, 𝑔, 𝑒) of a bilinear group where 𝑝1, 𝑝2, 𝑝3, 𝑝4 > 2𝜆 are distinct primes, G and
G𝑇 are cyclic groups of order 𝑁 = 𝑝1𝑝2𝑝3𝑝4, 𝑔 is a generator of G, and 𝑒 : G × G → G𝑇 is a non-degenerate bilinear
map (called the “pairing”). We require that the group operation in G and G𝑇 as well as the pairing operation be
efficiently computable.

Notation. Let G be a cyclic group with order 𝑁 = 𝑝1𝑝2𝑝3𝑝4 and generator 𝑔. In the following, we will write
G1 = ⟨𝑔𝑝2𝑝3𝑝4⟩ to denote the subgroup of G of order 𝑝1. We define G2, G3, G4 analogously. By the Chinese Remainder
Theorem, if 𝑔1, 𝑔2, 𝑔3, 𝑔4 are generators of G1, G2, G3, G4, respectively, then 𝑔1𝑔2𝑔3𝑔4 ∈ G is a generator of G, and
moreover, every element ℎ ∈ G can be uniquely written as 𝑔𝑥1
𝑔𝑥4
4 where 𝑥1 ∈ Z𝑝1, 𝑥2 ∈ Z𝑝2, 𝑥3 ∈ Z𝑝3, and
1
𝑥4 ∈ Z𝑝4. More generally, for 𝑖, 𝑗 ∈ {1, 2, 3, 4}, we write G𝑖,𝑗 = ⟨𝑔𝑁 /𝑝𝑖 𝑝 𝑗 ⟩ to be the subgroup of G of order 𝑝𝑖𝑝 𝑗 . We
define G𝑖,𝑗,𝑘 analogously. In the following description, we will say ℎ ∈ G has a non-trivial component in the G𝑖
subgroup if 𝑥𝑖 ≠ 0.

𝑔𝑥3
3

𝑔𝑥2
2

Generalized subgroup assumptions.
Security of our construction relies on several variants of the subgroup
decision assumptions introduced by Lewko and Waters [LW10] for constructing adaptively-secure (hierarchical)
identity-based encryption, and subsequently by Lewko et al. [LOS+10] for constructing adaptively-secure attribute-
based encryption. The first four assumptions are special cases of the generalized subgroup decision assumption from
Bellare et al. [BWY11]. Lewko and Waters previously showed that all of the assumptions hold in the generic bilinear
group model. The specific assumption we require are a subset of the assumptions from [GLWW23, Assumption 5.2].

Assumption 3.4 (Subgroup Decision Assumptions [LW10, GLWW23]). Let CompGroupGen be a four-prime
composite-order bilinear group generator. Let (G, G𝑇 , 𝑝1, 𝑝2, 𝑝3, 𝑝4, 𝑔, 𝑒) ← CompGroupGen(1𝜆), 𝑁 = 𝑝1𝑝2𝑝3𝑝4,
r← G4. We now define several pairs of assumptions
G = (G, G𝑇 , 𝑁 , 𝑔, 𝑒), and 𝑔1
D0, D1 where each distribution D𝑏 = (𝐷,𝑇𝑏) consists of a set of common components 𝐷 together with a challenge
element 𝑇𝑏. We say that such an assumption holds with respect to CompGroupGen if for all efficient adversaries A,
there exists a negligible function negl(·) such that for all 𝜆 ∈ N,

r← G3, and 𝑔4

r← G1, 𝑔2

r← G2, 𝑔3

| Pr[A (𝐷,𝑇0) = 1] − Pr[A (𝐷,𝑇1) = 1]| = negl(𝜆),

where the probability is taken over the choice of the common components 𝐷, the challenge element 𝑇𝑏, and the
adversary’s randomness.

Assumption 3.4a: Sample 𝑟 r← Z𝑁 , and let

𝐷 = (G, 𝑔1, 𝑔3, 𝑔4) ,

𝑇0 = 𝑔𝑟
1

,

𝑇1 = (𝑔1𝑔2)𝑟 .

Assumption 3.4b: Sample 𝑠12, 𝑠23, 𝑟 r← Z𝑁 , and let

𝐷 = (G, 𝑔1, 𝑔3, 𝑔4, (𝑔1𝑔2)𝑠12, (𝑔2𝑔3)𝑠23) ,

𝑇0 = (𝑔1𝑔3)𝑟 ,

𝑇1 = (𝑔1𝑔2𝑔3)𝑟 .

Assumption 3.4c: Sample 𝑠12, 𝑠24, 𝑟 r← Z𝑁 , and let

𝐷 = (G, 𝑔1, 𝑔3, 𝑔4, (𝑔1𝑔2)𝑠12, (𝑔2𝑔4)𝑠24) ,

𝑇0 = (𝑔1𝑔4)𝑟 ,

𝑇1 = (𝑔1𝑔2𝑔4)𝑟 .

13

Assumption 3.4d: Sample 𝛼, 𝑠, 𝜁1, 𝜁2, 𝑟 r← Z𝑁 , and let

(cid:16)

𝐷 =

G, 𝑔1, 𝑔2, 𝑔3, 𝑔4, 𝑔𝛼
1

𝑔𝜁1
2

, 𝑔𝑠
1

𝑔𝜁2
2

(cid:17)

,

𝑇0 = 𝑒 (𝑔1, 𝑔1)𝛼𝑠,

𝑇1 = 𝑒 (𝑔, 𝑔)𝑟 .

Remark 3.5 (Equivalence of Assumption 3.4b and Assumption 3.4c). Observe that Assumption 3.4b and Assumption
3.4c are equivalent up to relabeling of the primes 𝑝3, 𝑝4. For clarity in our reductions, we describe these as separate
assumptions.

4 Multi-Authority Registered ABE

In this section, we formally introduce the concept of multi-authority registered ABE. Our definition combines the
trustless feature of registered ABE [HLWW23], where individual users choose their own public/private keys, together
with the decentralized nature of multi-authority ABE [Cha07, LW11], where different and independent authorities
manage the attributes and public keys associated with their respective domains. For ease of exposition, we focus
on the setting where each authority has one attribute. This readily extends to the setting where we implement an
authority with 𝐾 attributes using 𝐾 single-attribute authorities. In our model, we associate each authority with a
unique authority identifier aid and each user with a unique user identifier gid. By associating a single attribute with
each authority, we can view an access policy as a mapping from a set of authority identifiers onto a Boolean value
(that indicates whether the policy is satisfied or not). We now give the formal definition:

Definition 4.1 (Multi-Authority Registered ABE). Let 𝜆 be a security parameter. Let AU = {AU𝜆 }𝜆∈N be a family
of authority identifiers, GID = {GID𝜆 }𝜆∈N be a family of global user identifiers, and Φ = {Φ𝜆 }𝜆∈N be a family
of access policies. We model each access policy (𝑆, 𝜑) ∈ Φ𝜆 as a Boolean-valued function 𝜑 : 2𝑆 → {0, 1} over a set
of authority identifiers 𝑆 ⊆ AU𝜆. A multi-authority registered ABE scheme ΠMA-RABE with authority identifiers
AU, user identifiers GID, and policy family Φ is a tuple of efficient algorithms ΠMA-RABE = (GlobalSetup, KeyGen,
RegPK, UpdateKey, Encrypt, Decrypt) with the following syntax:

• GlobalSetup(1𝜆) → (gpp, gep): On input the security parameter 𝜆, the global setup algorithm outputs a global
set of public parameters gpp and a set of succinct global encryption parameters gep. We assume the global
public parameters gpp and global encryption parameters gep implicitly contain a description of the security
parameter 1𝜆 and the message space M (where |M| ≥ 2).

• KeyGen(gpp, gid) → (pkgid

, skgid): On input the global public parameters gpp and the user identifier gid, the

key-generation algorithm outputs a public/secret key-pair pkgid and skgid.

• RegPK(gpp, aux, gid, pkgid) → (mpk′, aux′): On input the global public parameters gpp, a (possibly empty)
state aux, a user identifier gid, and a public key pkgid, the registration algorithm deterministically outputs an
updated master public key mpk′ and updated state aux′.

• UpdateKey(gpp, aux, gid) → hskgid: On input the global parameters gpp, a state aux, and a user identifier gid,

the update algorithm deterministically outputs a helper decryption key hskgid.

• Encrypt(gep, (𝑆enc, 𝜑), {(aid, mpkaid)}aid∈𝑆enc

, 𝑚) → ct: On input the global encryption parameters gep, an
access policy (𝑆enc, 𝜑) ∈ Φ𝜆 consisting of a set of authority identifiers 𝑆enc ⊆ AU𝜆 and a predicate 𝜑 : 2𝑆enc →
{0, 1}, the corresponding authority master public keys {(aid, mpkaid)}aid∈𝑆enc , and a message 𝜇 ∈ M, the
encryption algorithm outputs a ciphertext ct.

• Decrypt(gpp, 𝑆, {(aid, skaid,gid, hskaid,gid)}aid∈𝑆, ct) → 𝜇: On input the global public parameters gpp, a set of
authorities 𝑆 ⊆ AU𝜆, the corresponding set of secret keys skaid,gid, helper decryption keys hskaid,gid for the
authorities in 𝑆, and a ciphertext ct, the decryption algorithm either outputs a message 𝜇, where 𝜇 ∈ M ∪ {⊥}
is either a message or a special symbol ⊥ to indicate a decryption failure.

14

Remark 4.2 (Bounded Setup and Restricted Policy Families). We say a multi-authority registered ABE scheme
supports an a priori bounded number of users if GlobalSetup additionally takes a bound 1𝐿 and we only require
correctness where there is a maximum of 𝐿 registered users for each authority. Additionally, GlobalSetup can also
optionally take in an explicit policy index describing the class of access policies that the scheme supports. When
unspecified, this is assumed to be a function of the security parameter.

Correctness. Correctness for a multi-authority registered ABE scheme requires that any user who has registered
with a set of authorities 𝑆 ⊆ AU𝜆 that satisfies a ciphertext’s access policy 𝜑 (i.e., 𝜑 (𝑆) = 1) should be able to decrypt.
This is irrespective of the behavior of malicious users. Much like in multi-authority ABE, to distinguish between
different users and prevent collusion across users, we assume that each user has a unique identifier gid, and we only
support decryption with groups of keys issued under the same gid.

Update efficiency. Like other registration-based primitives [GHMR18, HLWW23, FFM+23, DPY24], when new
users join the system, existing users will periodically need to request (and update) helper decryption keys from
different authorities. Over the lifetime of the system, the number of updates each user needs to request should be
small (as a function of the total number of users). While previous approaches modeled this by requiring that the total
number of updates a user needs to make be polylogarithmic in the total number of registered users, we consider
a more general approach in this work. For example, our approach can capture fine-grained policies such as a user
should only have to update their key if at least 𝑇 users joined the system since their last update, and moreover, the
total number of updates each user has to make remain polylogarithmic in the total number of registered users.

To capture this more general notion of update efficiency, we introduce an IsReady : N3 → {0, 1} function that
determines whether a particular decryption key (skaid,gid, hskaid,gid) can be used to decrypt a given ciphertext ct
(encrypted with respect to the master public key mpkaid) or if an update is necessary. Specifically, the IsReady function
takes as input three parameters (𝑒, 𝑑, ℎ) defined as follows:

• The 𝑒 parameter is associated with the master public key mpkaid and corresponds to the total number of users

registered with authority aid at the time mpkaid was generated.

• The 𝑑 parameter corresponds to the number of users registered with authority aid immediately after user gid

registers with authority aid.

• The ℎ parameter corresponds to the number of users registered with authority aid at the time the last update

was generated.

The IsValid function outputs 1 if and only if a helper decryption key is “up to date” relative to a particular master
public key (i.e., can decrypt correctly). We require that the IsReady predicate satisfy the following basic invariant:

∀𝑒, 𝑑, ℎ ∈ N : ℎ ≥ 𝑒 ≥ 𝑑 =⇒ IsReady(𝑒, 𝑑, ℎ) = 1.

(4.1)

This invariant captures the following two properties:

• 𝑒 ≥ 𝑑 means the ciphertext was encrypted with respect to a master public key mpkaid constructed after user

gid registers with authority aid.

• ℎ ≥ 𝑒 says that the helper decryption key hskaid,gid is at least as recent as mpkaid (i.e., helper decryption keys
should be backwards compatible and be able to decrypt ciphertexts associated with older versions of the master
public key).

We remark that these are minimal requirements on the IsReady function, and we can impose more stringent require-
ments. For example, in Remark 4.4, we describe an IsReady function that corresponds to the standard requirement that
the total number of updates a user has to request from a given authority scale polylogarithmically with the number
of users registered with the particular authority. In contrast, an IsReady predicate that only satisfies the minimal
requirement from Eq. (4.1) could yield a scheme where users must retrieve an update from an authority whenever a
new user joins the system. Other choices of IsReady in turn capture different update efficiency requirements.

15

Definition 4.3 (Correctness and Compactness). Let ΠMA-RABE = (GlobalSetup, KeyGen, RegPK, UpdateKey, Encrypt,
Decrypt) be a multi-authority registered ABE scheme with authority identifiers AU = {AU𝜆 }𝜆∈N, user identifiers
GID = {GID𝜆 }𝜆∈N, and policy family Φ = {Φ𝜆 }𝜆∈N. For a security parameter 𝜆, an adversary A, and an IsReady
predicate satisfying Eq. (4.1), we define the correctness game between A and the challenger:

• Setup phase: The challenger starts by sampling the global parameters (gpp, gep) ← GlobalSetup(1𝜆) and
gives (gpp, gep) to A. The challenger also initializes a dictionary D that maps authority identifiers aid to tuples
(𝑐, 𝑘, 𝑗, (mpk0

, . . . , mpk𝑐 ), aux), where the components are defined as follows:

– 𝑐 represents the total number of users registered to this authority.
– 𝑘 = (𝑑, pkgid∗, skgid∗) is a tuple representing the target user identifier gid∗ ∈ GID𝜆. Here, 𝑑 ∈ N denotes
the number of users registered with authority aid immediately after gid∗ is registered, and (pkgid∗, skgid∗)
are the public/secret keys associated with gid∗ and authority aid (as sampled by the challenger in the
security game). If the adversary has not yet registered a target user, then 𝑘 = ⊥.

– 𝑗 = (ℎ, hskgid∗) is a tuple containing the counter value ℎ ∈ N when the helper decryption key hskgid∗ for
the target user gid∗ was last requested (for authority aid). If the adversary has not yet registered a target
user or requested an update, then 𝑗 = ⊥.

– (mpk0

, . . . , mpk𝑐 ) is the list of master public keys associated with the authority after each registration. In
other words, mpk0 is the initial master public key associated with authority aid (before any registrations)
and mpk𝑖 is the 𝑖th master public key after the first 𝑖 users have registered with aid.

– aux is the auxiliary state of authority aid.

Initially, for every authority aid ∈ AU𝜆, the challenger initializes 𝑐 = 0, 𝑘 = ⊥, 𝑗 = ⊥, mpk0 = ⊥, and aux = ⊥
and sets D[aid] := (𝑐, 𝑘, 𝑗, (mpk0), aux).

• Query phase: During the query phase, the adversary A is able to make the following queries:

– Non-target registration query: In a non-target registration query, the adversary A specifies a user
identifier gid ∈ GID𝜆, a public key pkgid, and an authority aid ∈ AU𝜆. The challenger responds as
follows:
1. The challenger retrieves (𝑐, 𝑘, 𝑗, (mpk0
2. The challenger registers the key by computing (mpk𝑐+1
3. The challenger updates its dictionary by setting D[aid] := (𝑐 + 1, 𝑘, 𝑗, (mpk0

, aux′) ← RegPK(gpp, aux, gid, pkgid).

, . . . , mpk𝑐 ), aux) ← D[aid].

, . . . , mpk𝑐+1), aux′) and

replies to A with (mpk𝑐+1

, aux′).

– Target registration query: In a target registration query, the adversary specifies a user identifier

gid∗ ∈ GID𝜆 and an authority aid ∈ AU𝜆. The challenger responds as follows:

1. If the adversary previously made a target registration query on any user identifier gid ≠ gid∗, then
the challenger halts with output 0. If the adversary previously made a non-target registration query
for gid∗ to authority aid, then the challenger also halts with output 0.

2. Otherwise, the challenger retrieves (𝑐, 𝑘, 𝑗, (mpk0
3. The challenger samples a public/secret key-pair (pkaid,gid∗, skaid,gid∗) ← KeyGen(gpp, gid∗) and then

, . . . , mpk𝑐 ), aux) ← D[aid].

registers pkaid,gid∗ by computing (mpk𝑐+1

, aux′) ← RegPK(gpp, aux, gid∗, pkaid,gid∗).

4. The challenger sets 𝑘 = (𝑐 + 1, pkaid,gid∗, skaid,gid∗) and updates its dictionary by setting D[aid] :=

(𝑐 + 1, 𝑘, 𝑗, (mpk0

, . . . , mpk𝑐+1), aux′) and replies to A with (mpk𝑐+1

, aux′, pkaid,gid∗, skaid,gid∗).

– Request update query: In a request-update query, the adversary specifies an authority identifier
aid. The challenger looks up (𝑐, 𝑘, 𝑗, (mpk0
, . . . , mpk𝑐 ), aux) ← D[aid]. If 𝑘 = ⊥, then the challenger
halts with output 0. Otherwise, the challenger parses 𝑘 = (𝑑, pkgid∗, skgid∗ ) and computes hsk′ ←
UpdateKey(gpp, aux, pkgid∗). It sets 𝑗 ′ = (𝑐, hsk′) and updates its dictionary by setting
D[aid] := (𝑐, 𝑘, 𝑗 ′, (mpk0

, . . . , mpk𝑐 ), aux).

16

• Challenge phase: During the challenge phase, the adversary A specifies an access policy (𝑆enc, 𝜑), a list
of indices {𝑒aid}aid∈𝑆enc indicating which public key to use for each authority, and a message 𝜇 ∈ M. The
challenger responds with a challenge ciphertext constructed as follows:
1. For each aid ∈ 𝑆enc, the challenger looks up (𝑐aid, 𝑘aid, 𝑗aid, (mpkaid,0

), auxaid) = D[aid]. If
𝑘aid = ⊥, then the challenger halts with output 0. Otherwise, it parses 𝑘aid = (𝑑aid, pkaid,gid∗, skaid,gid∗). If
𝑒aid > 𝑐aid for any aid ∈ 𝑆enc, then the challenger halts with outputs 0.

, . . . , mpkaid,𝑐aid

2. Otherwise, the challenger computes ct ← Encrypt(gep, (𝑆enc, 𝜑), {(aid, mpkaid,𝑒aid

sends to the adversary.

)}aid∈𝑆enc

, 𝑚), which it

The adversary then sends a set 𝑆 ⊆ 𝑆enc of authorities. Then, for each authority aid ∈ 𝑆, the challenger looks up
), auxaid) = D[aid]. The challenger then computes the output as follows:
(𝑐aid, 𝑘aid, 𝑗aid, (mpkaid,0

, . . . , mpkaid,𝑐aid

– If 𝑘aid = ⊥ or 𝑗aid = ⊥ for any aid ∈ 𝑆, the challenger outputs 0.
– For each aid ∈ 𝑆, the challenger parses 𝑘aid = (𝑑aid, pkaid,gid∗, skaid,gid∗) and 𝑗aid = (ℎaid, hskaid,gid∗ ). The

challenger checks that IsReady(𝑒aid, 𝑑aid, ℎaid) = 1 and outputs 0 if not.

– The challenger computes 𝜇′ ← Decrypt(gpp, 𝑆, {(aid, skaid, hskaid)}aid∈𝑆, ct). If 𝜑 (𝑆) = 1 and 𝜇′ ≠ 𝜇, then

the challenger outputs 1. Otherwise the challenger outputs 0.

Perfect correctness. We say that ΠMA-RABE is perfectly correct if for all (possibly unbounded) adversaries A,
Pr[𝑏 = 1] = 0 in the correctness game defined above.

Compactness. We say that ΠMA-RABE is compact if there exists a universal polynomial poly(·, ·) such that the length
of global encryption parameters gep and the length of the master public keys mpk in the above correctness game are
bounded by poly(𝜆, log 𝐿), where 𝐿 is an upper bound on the number of registration queries algorithm A makes to
any single authority.

Remark 4.4 (Polylogarithmic Update Efficiency). Previous notions of registration-based cryptographic primitives
(e.g., [GHMR18, HLWW23, FFM+23, DPY24]) require that the the number of updates a user has to make over the
lifetime of a system scales polylogarithmically with the total number of registered users. We can capture this property
in our framework by imposing a suitable combinatoric requirement on the IsReady function:

• There exists a family of intervals {[𝑠𝑖, 𝑡𝑖 ]}𝑖 ∈N and a universal polynomial poly(·) such that for all 𝐿 ∈ N,

– [𝐿] ⊆ (cid:208)𝑖 ∈ [ℓ ] [𝑠𝑖, 𝑡𝑖 ] where ℓ = poly(log 𝐿).
– If ℎ ∈ [𝑠𝑖, 𝑡𝑖 ] for some 𝑖 ∈ [ℓ], then for all 𝑑 ≤ 𝑒 ≤ 𝑡𝑖 , IsReady(𝑒, 𝑑, ℎ) = 1.

In other words, any sequence (of registrations) can be covered by a polylogarithmic number of intervals.
Moreover, updating at any point in an interval ensures that the helper decryption key remains up-to-date until
the number of keys exceeds the endpoint of the interval. Since only polylogarithmically-many intervals are
needed to cover the set [𝐿], each user only needs to update their key a polylogarithmic number of times.
This examples illustrates the flexibility of our approach for modeling the update efficiency requirement for a
registration-based cryptographic scheme. There are alternative efficiency requirements that we can also impose (and
capture) using our formalism.

Remark 4.5 (Succinct Decryption Keys). We say a multi-authority registered ABE scheme has succinct decryption
keys if the following properties hold:

• The size of the secret key skaid,gid and the helper decryption keys hskaid,gid in the system have bounded size

poly(𝜆, log 𝐿), where 𝐿 is the number of registered users.

• The Decrypt algorithm does not take the global parameters gpp as input.

We note that single-authority registered ABE schemes [HLWW23, FWW23, ZZGQ23, GLWW23, CHW25] all support
succinct decryption keys. The slotted multi-authority registered ABE scheme we construct (Sections 4.1 and 5) also
satisfies this requirement. However, our transformation from the slotted scheme to the full scheme in Section 6 does
not preserve this property in the multi-authority setting.

17

Multi-authority registered ABE security. The security definition of multi-authority registered ABE is similar
to that of plain registered ABE, where the adversary is permitted to register both honest and adversarially-chosen
keys with different authorities. When registering a public key, the adversary specifies a user identifier gid. We then
require semantic security for a challenge ciphertexts as long as the adversary does not possess a set of secret keys
under a common user identifier gid which satisfies the challenge policy. We now give the formal definition:

Definition 4.6 (Security). Let ΠMA-RABE = (GlobalSetup, KeyGen, RegPK, UpdateKey, Encrypt, Decrypt) be a multi-
authority registered ABE scheme with authority space AU = {AU𝜆 }𝜆∈N, user identifiers GID = {GID𝜆 }𝜆∈N, and
policy space Φ = {Φ𝜆 }𝜆∈N. For a security parameter 𝜆, an adversary A, and a bit 𝑏 ∈ {0, 1}, we define the following
game between A and the challenger:

• Setup phase: The challenger runs gpp ← GlobalSetup(1𝜆) and gives gpp to the adversary. The challenger
also initializes a list of honestly-generated keys K = ∅ and a dictionary D = ∅ that maps authority identifiers
aid ∈ AU𝜆 to the master public key and auxiliary state associated with the authority.

• Query phase: The adversary can now make the following queries:

– Register honest key: In an honest-key-registration query, the adversary specifies an authority identifier
, auxaid) = D[aid] and
, skaid,gid) ← KeyGen(gpp, gid). Then, the challenger registers (mpk′
, aux′
) ←
aid
). The challenger

aid ∈ AU𝜆 and a user identifier gid ∈ GID𝜆. The challenger looks up (mpkaid
samples a key (pkaid,gid
RegPK(gpp, auxaid, gid, pkaid,gid) and updates its public key D[aid] := (mpk′
replies to A with (mpk′

, aux′
aid
, pkaid,gid) and adds the entry (aid, gid, skaid,gid) to K.

, aux′

aid

aid

aid

aid

fier aid ∈ AU𝜆, a user identifier gid, and a public key pkgid. The challenger looks up (mpkaid
D[aid] and computes (mpk′
public key D[aid] := (mpk′

– Register corrupted key: In a corrupt-key-registration query, the adversary specifies an authority identi-
, auxaid) =
) ← RegPK(gpp, auxaid, gid, pkaid,gid). The challenger updates the
aid
) and replies to A with (mpk′
, aux′
– Corrupt honest key: In a corrupt-key-query, the adversary specifies an authority identifier aid ∈ AU𝜆
and a user identifier gid ∈ GID𝜆. If there exists an entry of the form (aid, gid, skaid,gid) in K for some
skaid,gid, then the challenger replies with skaid,gid. Otherwise, it replies with ⊥.

, aux′
aid
, aux′

aid

aid

aid

aid

).

– Challenge: In a challenge query, the adversary chooses two messages (𝜇∗
0
The challenger replies with ct ← Encrypt(gep, (𝑆enc, 𝜑 ∗), {mpkaid}aid∈𝑆enc
at most one challenge query.

, 𝜇∗

1) ∈ M and a policy (𝑆enc, 𝜑 ∗).
, 𝜇∗
𝑏). The adversary can make

After the adversary finishes making queries, it outputs a bit 𝑏′ ∈ {0, 1}, which is the output of the experiment.

For a user identifier gid ∈ GID𝜆, let 𝑆gid ⊆ 𝑆enc to be the set of authority identifiers aid ∈ 𝑆enc where the adversary
either made a corrupt-key-query or a corrupt-key-registration query on (aid, gid). We say that an adversary A is
admissible if 𝜑 ∗ (𝑆gid) = 0 for all gid ∈ GID𝜆. We say that a multi-authority registered ABE scheme is secure if for
all efficient and admissible adversaries A, there exists a negligible function negl(·) such that for all 𝜆 ∈ N, we have
that | Pr[𝑏′ = 1 | 𝑏 = 0] − Pr[𝑏′ = 1 | 𝑏 = 1]| = negl(𝜆) in the above security game.

Remark 4.7 (Post-Challenge Corruption Queries). Definition 4.6 allows the adversary to make additional corruption
queries after it makes the challenge query. One may recall that in the setting of (single-authority) registered
ABE [HLWW23], it suffices to consider security without post-challenge corruption queries. As shown in [HLWW23,
Lemma 4.10], security without post-corruption corruption queries generically implies security with post-corruption
queries. This is because the adversary can always issue corruption queries on all of the keys registered to attribute sets
𝑆 that do not satisfy its challenge policy right before it chooses the challenge ciphertext (since the policy associated
with the challenge ciphertext completely determines whether a particular attribute set is corruptible or not). However,
in the multi-authority setting, the adversary has the additional flexibility of corrupting individual attributes (registered
to different authorities). As a result, we cannot rely on this argument to conclude that security without post-challenge
corruption queries implies security with post-challenge corruption queries.

As a simple example, suppose an adversary registers honest keys for user gid to two attributes 𝑎1 and 𝑎2 and
chooses (𝑎1 ∧ 𝑎2) as its challenge policy. In the multi-authority setting, the adversary is allowed to corrupt either

18

attribute 𝑎1 or attribute 𝑎2. As long as it does not corrupt both of them, then the set of keys it possesses remains
insufficient to decrypt the challenge ciphertext. Importantly, the adaptive adversary could choose to corrupt 𝑎1 or 𝑎2
after it sees the challenge ciphertext. The analogous notion in the single-authority setting means that the adversary
can either choose to corrupt the user (and learn the key for 𝑎1 and 𝑎2) or not corrupt the user (and learn neither of
the keys). The ability to selective corrupt individual attribute keys is a key difference between the single-authority
and the multi-authority settings, and this distinction is the reason we explicitly consider and analyze post-challenge
corruption queries throughout this work.

4.1 Slotted Multi-Authority Registered ABE

To construct multi-authority registered ABE, we follow the [HLWW23] template of first defining a slotted version
where each authority supports a bounded number of users 𝐿. In this model, users generate their public keys for a
particular slot 𝑖 ∈ [𝐿]. Then, given 𝐿 public keys pk1
, . . . , pk𝐿 (one for each slot), the authority can aggregate them
into a master public key mpk. Note that aggregation takes all 𝐿 keys at once. Unlike Definition 4.1, there is no notion
of users dynamically joining the system in a slotted multi-authority registered ABE scheme. We show in Section 6 how
to generically transform a slotted multi-authority registered ABE scheme into a standard multi-authority registered
ABE scheme.

Definition 4.8 (Slotted Multi-Authority Registered ABE). Let 𝜆 be a security parameter. Let AU = {AU𝜆 }𝜆∈N be
a family of authority identifiers, GID = {GID𝜆 }𝜆∈N be a family of global user identifiers, and Φ = {Φ𝜆 }𝜆∈N be a
family of access policies. We model each access policy (𝑆, 𝜑) ∈ Φ𝜆 as a Boolean-valued function 𝜑 : 2𝑆 → {0, 1} over
a set of authority identifiers 𝑆 ⊆ AU𝜆. A slotted multi-authority registered ABE scheme ΠsMA-RABE with authority
identifiers AU, user identifiers GID, and policy family Φ is a tuple of efficient algorithms ΠsMA-RABE = (GlobalSetup,
KeyGen, IsValid, Aggregate, Encrypt, Decrypt) with the following syntax:

• GlobalSetup(1𝜆, 1𝐿) → (gpp, gep): On input the security parameter 𝜆 and the number of slots 𝐿, the global
setup algorithm outputs a global set of public parameters gpp and a global encryption parameters gep. We
assume gep is implicitly included in gpp and moreover, that gep contain an implicit description of the security
parameter 1𝜆 and the message space M (where |M| ≥ 2).

• KeyGen(gpp, 𝑗) → (pk𝑗, sk𝑗 ): On input the public parameters gpp and a target slot 𝑗 ∈ [𝐿], the key-generation

algorithm outputs a public/secret key-pair pk𝑗 and sk𝑗 .

• IsValid(gpp, 𝑗, pk𝑗 ) → 𝑏: On input the public parameters gpp, a slot index 𝑗, and a public key pk𝑗 , the validity-

checking algorithm outputs a bit 𝑏 ∈ {0, 1}.

• Aggregate(gpp, {( 𝑗, gid𝑗, pk𝑗 )} 𝑗 ∈ [𝐿]) → (mpk, {( 𝑗, hsk𝑗 )} 𝑗 ∈ [𝐿]): On input the public parameters gpp together
with 𝐿 global user identifiers gid𝑗 and public keys pk𝑗 , the aggregation algorithm deterministically outputs a
master public key mpk and a set of helper decryption keys {( 𝑗, hsk𝑗 )} 𝑗 ∈ [𝐿].

• Encrypt(gep, (𝑆enc, 𝜑), {(aid, mpkaid)}aid∈𝑆enc

, 𝜇) → ct: Given the global encryption parameters gep, an access
policy (𝑆enc, 𝜑) ∈ Φ𝜆 consisting of a set of authority identifiers 𝑆enc ⊆ AU𝜆 and a predicate 𝜑 : 2𝑆enc → {0, 1},
a collection of authority master public keys {(aid, mpkaid)}aid∈𝑆enc , and a message 𝜇, the encryption algorithm
outputs a ciphertext ct.

• Decrypt(gpp, 𝑆, 𝑗, {(aid, skaid, hskaid)}aid∈𝑆, ct) → 𝜇: Given the global public parameters gpp, a set of authorities
𝑆 ⊆ AU𝜆, a decryption slot 𝑗, a set of secret keys and helper decryption keys {(aid, skaid, hskaid)}aid∈𝑆 , and a
ciphertext ct, the decryption algorithm outputs a message 𝜇 ∈ M.

Moreover, the above algorithms should satisfy the following properties:

• Completeness: For all 𝜆, 𝐿 ∈ N and all indices 𝑖 ∈ [𝐿],

(cid:20)

Pr

IsValid(gpp, 𝑗, pk𝑗 ) = 1 :

gpp ← GlobalSetup(1𝜆, 1𝐿)
(pk𝑗, sk𝑗 ) ← KeyGen(gpp, 𝑗)

(cid:21)

= 1.

19

• Correctness: Take any 𝜆, 𝐿 ∈ N, any (gpp, gep) in the support of GlobalSetup(1𝜆, 1𝐿), any policy (𝑆enc, 𝜑) ∈ Φ𝜆,
any decryption index 𝑗 ∗ ∈ [𝐿], any target user identifier gid∗ ∈ GID𝜆, any decryption set 𝑆 ∗ ⊆ 𝑆enc where
, sk𝑗 ∗,aid) in the support of KeyGen(1𝜆, 𝑗 ∗) associated with
𝜑 (𝑆 ∗) = 1, any collection of key-pairs (pk𝑗 ∗,aid
authorities aid ∈ 𝑆 ∗, any collection of user identifiers {( 𝑗, aid, gid𝑗,aid)} ( 𝑗,aid) ∈ [𝐿]\{ 𝑗 ∗ } ×𝑆enc, any collection of
public keys {( 𝑗, aid, pk𝑗,aid)} ( 𝑗,aid) ∈ [𝐿]\{ 𝑗 ∗ } ×𝑆enc where IsValid(gpp, 𝑗, pk𝑗,aid) = 1, and any message 𝜇 ∈ M.
Then, define the following quantities:
– For all aid ∈ 𝑆enc, let (mpkaid

, hsk1,aid, . . . , hsk𝐿,aid) = Aggregate(gpp, {( 𝑗, gid𝑗,aid

, pk𝑗,aid)} 𝑗 ∈ [𝐿]) where

gid𝑗 ∗,aid = gid∗.

– Let ct ← Encrypt(gep, (𝑆enc, 𝜑), {(aid, mpkaid)}aid∈𝑆enc

, 𝜇).

Then ΠsMA-RABE is correct if

Pr[Decrypt(gpp, 𝑆 ∗, 𝑗 ∗, {(aid, sk𝑗 ∗,aid, hsk𝑗 ∗,aid)}aid∈𝑆 ∗, ct) = 𝜇] = 1.

• Compactness: There exists a universal polynomial poly(·, ·) such that the length of the global encryption param-
eter gep output by Setup(1𝜆, 1𝐿) and the length of the master public keys |mpkaid| output by Aggregate(gpp, ·)
satisfy |gep|, |mpkaid| = poly(𝜆, log 𝐿).

• Security: Let 𝑏 ∈ {0, 1} be a bit. For an adversary A, define the following security game between A and a

challenger:

– Setup phase: On input the security parameter 1𝜆, the adversary A begins by outputting the number
of slots 1𝐿. The challenger then samples (gpp, gep) ← GlobalSetup(1𝜆, 1𝐿) and gives gpp and gep to A.
The challenger also initializes a counter ctr = 0, an (empty) dictionary D = ∅, and an (empty) set C = ∅.

– Pre-challenge query phase: Adversary A can now issue the following queries:

∗ Key-generation query: In a key-generation query, the adversary specifies a slot index 𝑖 ∈ [𝐿].
, skctr) ←
, skctr) to the

The challenger responds by incrementing the counter ctr ← ctr + 1, sampling (pkctr
KeyGen(gpp, 𝑖) and replies with (ctr, pkctr) to A. The challenger adds ctr ↦→ (𝑖, pkctr
dictionary D.

∗ Key-corruption query: In a key-corruption query, the adversary specifies an index 1 ≤ 𝑐 ≤ ctr. In

response, the challenger looks up the tuple (𝑖′, pk′, sk′) ← D[𝑐] and replies to A with sk′.
– Challenge phase: In the challenge phase, the adversary first specifies a policy (𝑆enc, 𝜑) ∈ Φ𝜆. For each
authority aid ∈ 𝑆enc and each slot 𝑖 ∈ [𝐿], the adversary specifies a tuple (𝑐𝑖,aid, gid𝑖,aid
𝑖,aid) where
either 𝑐𝑖,aid ∈ {1, . . . , ctr} to reference a challenger-generated key or 𝑐𝑖,aid = ⊥ to reference a key outside
this set. We require that every honestly-generated key 𝑐𝑖,aid ∈ {1, . . . , ctr} appear at most once. The
adversary also specifies two messages 𝜇∗
1 ∈ M. The challenger responds by constructing pk𝑖,aid as
0
follows:

, pk∗

, 𝜇∗

∗ If 𝑐𝑖,aid ∈ {1, . . . , ctr}, then the challenger looks up D[𝑐𝑖,aid] = (𝑖′, pk′, sk′) and sets pk𝑖,aid = pk′. The

challenger adds (𝑖, aid) to C if the adversary issued a key-corruption query on index 𝑐𝑖,aid.

𝑖,aid and adds (𝑖, aid) to C.

∗ If 𝑐𝑖,aid = ⊥, then the challenger sets pk𝑖,aid = pk∗
∗ Finally, the challenger checks IsValid(gpp, 𝑖, pk𝑖,aid) = 1. If not, the challenger halts with output 0>
, pk𝑖,aid)}𝑖 ∈ [𝐿]) for all
The challenger computes (mpkaid
aid ∈ 𝑆enc and replies with the challenge ciphertext ct∗ ← Encrypt(gep, (𝑆enc, 𝜑 ∗), {(aid, mpkaid)}aid∈𝑆enc
, 𝜇∗
Since Aggregate is deterministic and can be run by A itself, there is no need to provide (mpk, hsk1, . . . , hsk𝐿)
to A. Similarly, there is no advantage to allowing the adversary to select the challenge policy and messages
after seeing the aggregated key.

, hskaid,1, . . . , hskaid,𝐿) = Aggregate(gpp, {(gid𝑖,aid

𝑏).

– Post-challenge query phase: Adversary A can now issue the following queries:

∗ Key-corruption query: These are handled as in the pre-challenge query phase. If the index 𝑐 = 𝑐𝑖,aid
corresponds to a counter value that the adversary provided to the challenger in the challenge phase,
then the challenger adds (𝑖, aid) to the corruption set C.

20

– Output phase: At the end of the experiment, algorithm A outputs a bit 𝑏′ ∈ {0, 1}, which is the output

of the experiment.

We say an adversary A is admissible if there does not exist a global id gid∗ and slot 𝑖∗ ∈ [𝐿] such that the set of
attributes {aid : (𝑖∗, aid) ∈ C ∧ gid𝑖,aid = gid∗} satisfies policy 𝜑 ∗. Finally, we say that ΠsMA-RABE is secure if for
all polynomials 𝐿 = 𝐿(𝜆) and all efficient and admissible adversaries A, there exists a negligible function negl(·)
such that for all 𝜆 ∈ N, |Pr[𝑏′ = 1 : 𝑏 = 0] − Pr[𝑏′ = 1 : 𝑏 = 1] | = negl(𝜆) in the above security experiment.

Semi-malicious correctness and security. The correctness and security requirements for a slotted multi-authority
registered ABE scheme considers adversarially-chosen public keys. We also consider a weaker correctness and security
requirement where the corresponding properties only hold for public keys that are in the support of the honest
key-generation algorithm. These correspond to “semi-malicious” variants of the original properties. In Appendix A,
we show that any semi-maliciously-secure scheme can be generically transformed into one that satisfies Definition 4.8
by attaching a NIZK proof of knowledge of the encryption randomness to each public key.

Definition 4.9 (Semi-Malicious Correctness and Security). We say a slotted multi-authority registered ABE scheme
ΠsMA-RABE is semi-maliciously secure if in the challenge phase of the security game from Definition 4.8, the adversary
is additionally required to provide the randomness for any public key that it samples itself. In other words, in the
challenge phase:

• Challenge phase: Specifically, if the adversary specifies a tuple (𝑐𝑖,aid, gid𝑖,aid

, pk∗
phase where 𝑐𝑖,aid = ⊥, the adversary must also provide randomness 𝑟𝑖,aid. where pk∗
If the adversary provides an incorrect or malformed 𝑟𝑖,aid, then the challenger halts with output 0.

𝑖,aid) during the challenge
𝑖,aid = KeyGen(gpp, 𝑖; 𝑟𝑖,aid).

Along similar lines, we say that ΠsMA-RABE satisfies semi-malicious correctness if the correctness requirement is
relaxed to only consider collection of public keys {pk𝑖 }𝑖 ∈ [𝐿] where pk𝑖 is in the support of KeyGen(gpp, 𝑖). Since
neither semi-malicious correctness nor semi-malicious security references an explicit IsValid function, we can omit
the IsValid function and completeness requirements when considering a semi-maliciously secure scheme.

5 Constructing Slotted Multi-Authority Registered ABE from Pairings

In this section, we show how to construct a slotted multi-authority registered ABE scheme that supports access
structures that possess a linear secret sharing scheme (Definition 3.2). Our construction relies on a composite-order
pairing group. For simplicity, we impose a one-use restriction on the policy where we assume that each attribute
is used at most once in the policy. For a fixed value 𝑘, we can transform any one-use scheme into a 𝑘-use scheme
via the [LOS+10] approach of introducing 𝑘 duplicate copies of each attribute. We then show that our scheme is
semi-maliciously secure (Definition 4.9), which we can boost to full security using NIZK proofs (see Appendix A).

Construction 5.1 (Slotted Multi-Authority Attribute-Based Registration-Based Encryption.). Let CompGroupGen be
a four-prime composite-order bilinear group generator. Let AU = {AU𝜆 }𝜆∈N be a universe of authority identifiers
and GID = {GID𝜆 }𝜆∈N be the set of user identifiers where GID𝜆 = {0, 1}𝜆. Let Φ = {Φ𝜆 }𝜆∈N be a family of access
policies where Φ𝜆 consists of access policies (𝑆enc, (M, 𝜌)) that can be described by a single-use2 linear secret sharing
scheme (M, 𝜌) over a maximum of 𝑃 = 𝑃 (𝜆) attributes. We index the rows of M with the elements of 𝑆enc (under a
canonical ordering). Our construction will rely on the following 𝑃-wise independent hash function mapping a user
identifier gid ∈ [2𝜆] to a group element:

• 𝐻 ( (cid:174)𝑈 , gid): On input a vector of group elements (cid:174)𝑈 = (𝑈1, . . . , 𝑈𝑃 ) and a user identifier gid ∈ [2𝜆], output

𝐻 ( (cid:174)𝑈 , gid) :=

(cid:214)

𝑖 −1

𝑈 gid
𝑖

.

𝑖 ∈ [𝑃 ]

In other words, 𝐻 ( (cid:174)𝑈 , gid) can be viewed as evaluating a polynomial whose coefficients are determined by (cid:174)𝑈 at
the point gid.

2Specifically, this means the row-labeling function 𝜌 is an injective mapping.

21

We construct a slotted multi-authority registered ABE scheme ΠsMA-RABE = (GlobalSetup, KeyGen, Aggregate,
Encrypt, Decrypt) with authority identifiers AU, user identifiers GID, and policy family Φ as follows:3

• GlobalSetup(1𝜆, 1𝐿): On input the security parameter 𝜆 and the number of slots 𝐿, the setup algorithm starts by
sampling (G, G𝑇 , 𝑝1, 𝑝2, 𝑝3, 𝑝4, 𝑔, 𝑒) ← CompGroupGen(1𝜆). The setup algorithm now constructs the following
quantities:

– Let G = (G, G𝑇 , 𝑁 , 𝑔1, 𝑔3, 𝑔4, 𝑒) to be the (public) group description, where 𝑁 = 𝑝1𝑝2𝑝3𝑝4.
– Sample random exponents 𝛼, 𝛽 r← Z𝑁 and set group elements ℎ = 𝑔𝛽
1 and 𝑍 = 𝑒 (𝑔1, 𝑔1)𝛼 .
– For each slot index 𝑖 ∈ [𝐿], construct the following elements.

r← Z𝑁 .

∗ Sample exponents 𝑡𝑖, 𝜏𝑖
∗ For each 𝑎 ∈ [𝑃], sample 𝑢𝑖,𝑎
∗ For each 𝑖, 𝑗 ∈ [𝐿] where 𝑖 ≠ 𝑗 and 𝑎 ∈ [𝑃], sample 𝛾 𝑗,𝑖,𝑎
∗ Define the group elements 𝐴𝑖 = (𝑔1𝑔3)𝑡𝑖 and 𝐵𝑖 = 𝑔𝛼
1
∗ For 𝑗 ≠ 𝑖 ∈ [𝐿] and 𝑎 ∈ [𝑃], let 𝐽𝑗,𝑖,𝑎 = 𝑈 𝑡𝑖

r← Z𝑁 .
ℎ𝑡𝑖 (𝑔3𝑔4)𝜏𝑖 .

r← Z𝑁 and set 𝑈𝑖,𝑎 = (𝑔1𝑔4)𝑢𝑖,𝑎 . Let (cid:174)𝐾𝑖 = (𝑈𝑖,1, . . . , 𝑈𝑖,𝑃 )

𝑗,𝑎 (𝑔3𝑔4)𝛾 𝑗,𝑖,𝑎 and let (cid:174)𝐽𝑗,𝑖 = (𝐽𝑗,𝑖,1, . . . , 𝐽𝑗,𝑖,𝑃 ).

– Output the global public parameters

(cid:16)

gpp =

G , 𝑍 , 𝑔 , ℎ , {(𝐴𝑖, 𝐵𝑖, (cid:174)𝑈𝑖 }𝑖 ∈ [𝐿], { (cid:174)𝐽𝑗,𝑖 } 𝑗≠𝑖 ∈ [𝐿]

(cid:17)

(5.1)

and global encryption parameters gep = (G, 𝑍, 𝑔, ℎ). The message space for the scheme is G𝑇 .

• KeyGen(gpp, 𝑖): On input the global parameters gpp (with components given by Eq. (5.1)) and a slot index
1 . Then for each 𝑗 ≠ 𝑖, it computes

r← Z𝑁 and computes 𝑇𝑖 = 𝑔𝑟𝑖

𝑖 ∈ [𝐿], the key-generation algorithm samples 𝑟𝑖
the cross terms 𝑉𝑗,𝑖 ← 𝐴𝑟𝑖

𝑗 . Finally, it outputs the public key pk𝑖 and the secret key sk𝑖 defined as follows:

pk𝑖,aid = (𝑇𝑖, {𝑉𝑗,𝑖 } 𝑗≠𝑖 ∈ [𝐿])

and sk𝑖 = 𝑟𝑖 .

Note that key generation does not tie keys to specific attributes or user identifiers.

• Aggregate(gpp, (gid1

, pk1), . . . , (gid𝐿, pk𝐿)): On input the global parameters gpp (with components given by
Eq. (5.1)), a collection of 𝐿 global identifiers gid𝑖 and associated public keys pk𝑖 = (𝑇𝑖, {𝑉𝑗,𝑖 } 𝑗≠𝑖 ∈ [𝐿]), the
aggregation algorithm computes the following components:

ˆ𝑇 =

(cid:214)

𝑗 ∈ [𝐿]

𝑇𝑗

,

ˆ𝑉𝑖 =

(cid:214)

𝑗≠𝑖

𝑉𝑖,𝑗

, 𝑄 =

(cid:214)

𝑗 ∈ [𝐿]

𝐻 ( (cid:174)𝑈 𝑗, gid𝑗 )

,

𝑅𝑖 =

𝐻 ( (cid:174)𝐽𝑗,𝑖, gid𝑗 ).

(cid:214)

𝑗≠𝑖

Finally, it outputs the master public key mpk and the slot-specific helper decryption keys hsk𝑖 where

mpk = (cid:0) ˆ𝑇 , 𝑄 (cid:1)

and hsk𝑖 = (cid:0)mpk, 𝑖, ˆ𝑉𝑖, 𝑅𝑖 (cid:1).

• Encrypt(gep, (𝑆enc, (M, 𝜌)), {(aid, mpkaid)}aid∈𝑆enc

an access policy (𝑆enc, (M, 𝜌)), authority master public keys mpkaid = (cid:0) ˆ𝑇aid, 𝑄aid
the encryption algorithm starts by sampling a secret exponent 𝑠
components as follows:

, 𝜇): On input the global master public key gep = (G, 𝑍, 𝑔, ℎ),
(cid:1), and a message 𝜇 ∈ G𝑇 ,
r← Z𝑁 . Then it constructs the ciphertext

– Message-embedding components: First, let 𝐶1 = 𝜇 · 𝑍 𝑠 and 𝐶2 = 𝑔𝑠
1.
– Policy-specific components: Sample v r← Z𝑛

𝑁 with 𝑣1 = 𝑠 and w r← Z𝑛

aid ∈ 𝑆enc, sample 𝜂aid

r← Z𝑝 and let

𝑁 with 𝑤1 = 0. Then, for each

where mT

aid

∈ Z𝑛

aidw

aidv ˆ𝑇 −𝑠
aid

𝐶3,aid ← ℎmT

and 𝐶4,aid ← 𝑔−m⊤
𝑄 mT
aid
𝑁 denotes the aidth row of M. It then outputs the ciphertext
ct = (cid:0)(𝑆enc, (M, 𝜌)), 𝐶1, 𝐶2, {(aid, 𝐶3,aid, 𝐶4,aid)}aid∈𝑆enc

𝑔𝜂aid
4

1

aidw

,

(cid:1).

3As noted in Definition 4.9, we do not require an IsValid function if we are only considering semi-malicious correctness and security.

22

• Decrypt(gpp, 𝑆, 𝑖, {(aid, skaid, hsk𝑖,aid)}aid∈𝑆, ct): On input the global public parameters gpp (with components
given by Eq. (5.1)), a set of authorities 𝑆 ⊆ AU𝜆, a slot 𝑖 ∈ [𝐿], a set of secret keys skaid = 𝑟𝑖,aid, helper keys
hsk𝑖,aid = (cid:0)mpkaid

(cid:1), where mpkaid = (cid:0) ˆ𝑇aid, 𝑄aid

(cid:1), and the ciphertext

, 𝑖, ˆ𝑉𝑖,aid, 𝑅𝑖,aid

ct = (cid:0)(𝑆enc, (M, 𝜌)), 𝐶1, 𝐶2, {(aid, 𝐶3,aid, 𝐶4,aid)}aid∈𝑆enc

(cid:1)

where M ∈ Z𝑃 ′ ×𝑛

𝑁

, the decryption algorithm proceeds as follows:

– If 𝑆 does not satisfy the policy (𝑆enc, (M, 𝜌)), then the decryption algorithm outputs ⊥.
– Otherwise, parse 𝑆 = {aid1, . . . , aid|𝑆 | }. Let M𝑆 be the matrix formed by taking the subset of rows in M
𝑁 be a vector such that

indexed by the image of elements of 𝑆 under 𝜌. Since 𝑆 is authorized, let 𝝎𝑆 ∈ Z|𝑆 |
𝝎 T

𝑆 M𝑆 = eT
1.

– For each row 𝑗 ∈ [|𝑆 |] of M𝑆 , compute the associated row component

𝐷 𝑗 = 𝑒 (𝐶3,aid𝑗 , 𝐴𝑖 ) · 𝑒 (cid:0)𝐶2, ˆ𝑉𝑖,aid𝑗 · 𝐴

𝑟𝑖,aid𝑗
𝑖

(cid:1) · 𝑒 (𝐶4,aid𝑗 , 𝑅𝑖,aid𝑗 ).

Finally, output

𝐶1
𝑒 (𝐶2, 𝐵𝑖 )

·

(cid:214)

𝐷𝜔𝑆,𝑗
𝑗

.

𝑗 ∈ [ |𝑆 | ]

(5.2)

5.1 Correctness and Compactness

Theorem 5.2 (Correctness). Construction 5.1 satisfies semi-malicious correctness (Definition 4.9).

Proof. Take any security parameter 𝜆 ∈ N, slot parameter 𝐿 ∈ N, and index 𝑖 ∈ [𝐿]. Consider the following
components in the correctness experiment:

• Let (gpp, gep) ← Setup(1𝜆, 1𝐿, 1𝑃 ) where

(cid:16)

gpp =

G , 𝑍 , 𝑔 , ℎ , {(𝐴𝑖, 𝐵𝑖, (cid:174)𝑈𝑖 }𝑖 ∈ [𝐿], { (cid:174)𝐽𝑗,𝑖 } 𝑗≠𝑖 ∈ [𝐿]

(cid:17)

and gep = (G, 𝑍, 𝑔, ℎ).

By construction, the slot components can be written as 𝐴𝑖 = (𝑔1𝑔3)𝑡𝑖 and 𝐵𝑖 = 𝑔𝛼
1
be written as (cid:174)𝐾𝑖 = (𝑈𝑖,1, . . . , 𝑈𝑖,𝑃 ) where 𝑈𝑖,𝑎 = (𝑔1𝑔4)𝑢𝑖,𝑎 and (cid:174)𝐽𝑗,𝑖 = (𝐽𝑗,𝑖,1, . . . , 𝐽𝑗,𝑖,𝑃 ) where 𝐽𝑗,𝑖,𝑎 = 𝑈 𝑡𝑖

ℎ𝑡𝑖 (𝑔3𝑔4)𝜏𝑖 . The hash key can
𝑗,𝑎 (𝑔3𝑔4)𝛾 𝑗,𝑖,𝑎 .
• Take any (pk𝑖, sk𝑖 ) in the support of KeyGen(gpp, 𝑖). Then, we can write sk𝑖 = 𝑟𝑖 and pk𝑖 = (cid:0)𝑇𝑖, 𝑄𝑖, 𝑅𝑖, {𝑉𝑗,𝑖 } 𝑗≠𝑖 (cid:1)

where

𝑇𝑖 = 𝑔𝑟𝑖
1

, 𝑉𝑗,𝑖 = 𝐴𝑟𝑖

𝑗 = (𝑔1𝑔3)𝑡 𝑗 𝑟𝑖 .

(5.3)

• Take any 𝑗 ∗ ∈ [𝐿] and any set of public keys {pk𝑗,aid} 𝑗≠𝑗 ∗ ∈ [𝐿] in the support of KeyGen(gpp, 𝑗). We can write

pk𝑗,aid = (cid:0)𝑇𝑗,aid, {𝑉𝑗,𝑖,aid}𝑖 ∈ [𝐿]\{ 𝑗 }

• For each aid, let (mpkaid

(cid:1) where 𝑇𝑗,aid = 𝑔𝑟𝑖,aid

and 𝑉𝑗,𝑖,aid = 𝐴𝑟𝑖,aid

𝑗

.

1
, hsk1,aid, . . . , hsk𝐿,aid) = Aggregate(gpp, (gid1,aid

, pk1,aid), . . . , (gid𝐿,aid

, pk𝐿,aid)). The

master public key mpkaid and the 𝑖th slot-specific helper decryption key hsk𝑖,aid can be written as follows:

mpkaid = (cid:0) ˆ𝑇aid, 𝑄aid

(cid:1)

and hsk𝑖,aid = (cid:0)mpkaid

, 𝑖, ˆ𝑉𝑖,aid, 𝑅𝑖,aid

(cid:1),

where

ˆ𝑇aid =

(cid:214)

𝑗 ∈ [𝐿]

𝑇𝑗,aid

,

ˆ𝑉𝑖,aid =

𝑉𝑖,𝑗,aid

, 𝑄aid =

(cid:214)

𝑗≠𝑖

(cid:214)

𝑗 ∈ [𝐿]

𝐻 ( (cid:174)𝐾𝑗, gid𝑗 )

,

𝑅𝑖,aid =

𝐻 ( (cid:174)𝐽𝑗,𝑖, gid𝑗 ).

(cid:214)

𝑗≠𝑖

23

• Take any message 𝜇 ∈ G𝑇 , policy (𝑆enc, (M, 𝜌)) ∈ Φ𝜆, and set of public keys {mpkaid}aid∈𝑆enc . Let ct ←

Encrypt(gep, (𝑆enc, (M, 𝜌)), {mpkaid}aid∈𝑆enc

, 𝜇). Then,

ct = (cid:0)(𝑆enc, (M, 𝜌)), 𝐶1, 𝐶2, {(aid, 𝐶3,aid, 𝐶4,aid)}aid∈𝑆enc

(cid:1),

where

𝐶1 = 𝜇 · 𝑍 𝑠 , 𝐶2 = 𝑔𝑠
1

, 𝐶3,aid = ℎmT

aidv ˆ𝑇 −𝑠
aid

aidw

𝑄 mT
aid

𝑔𝜂aid
4

, 𝐶4,aid = 𝑔−m⊤

aid

1

𝑢

.

We now show that Decrypt(gpp, {skaid, hsk𝑖,aid}aid∈𝑆, 𝑆, 𝑖, ct) outputs 𝜇. Denote the elements as 𝑆 = {aid1, . . . , aid|𝑆 | }.
Let M𝑆 be the matrix formed by taking the subset of rows in M indexed by 𝑆. By assumption, we know that 𝑆 satisfies
the policy, so let 𝝎𝑆 ∈ Z|𝑆 |
𝑆 M𝑆 = eT
1. We break up the decryption relation (Eq. (5.2)) into
several pieces and analyze them individually:

𝑁 be a vector such that 𝝎 T

• For each row 𝑗 ∈ [|𝑆 |], we have

𝐷 𝑗 = (cid:0)𝑒 (𝐶3,aid𝑗 , 𝐴𝑖 ) · 𝑒 (𝐶2, ˆ𝑉𝑖,aid𝑗 · 𝐴

𝑟𝑖,aid𝑗
𝑖

) · 𝑒 (𝐶4,aid𝑗 , 𝑅𝑖,aid𝑗 )(cid:1).

We consider each of the individual components:

– First consider 𝑒 (𝐶3,aid𝑗 , 𝐴𝑖 ). Since ℎ2 ∈ G1 and ˆ𝑇 , 𝑄aid ∈ G1,4, this means 𝐶3,aid𝑗 ∈ G1,4. Since 𝐴𝑖 ∈ G1,3,
the pairing 𝑒 (𝐶3,aid𝑗 , 𝐴𝑖 ) only contains components in the order-𝑝1 subgroup of the target group. Thus,
we can write

𝑒 (𝐶3,aid𝑗 , 𝐴𝑖 ) = 𝑒

(cid:18)
ℎmT

aid𝑗 v ˆ𝑇 −𝑠
aid𝑗

𝑄

mT

aid

aid𝑗 w
𝜂aid𝑗
𝑔
4

(cid:19)

, (𝑔1𝑔3)𝑡𝑖

ℎmT
= 𝑒 (cid:169)
(cid:173)
(cid:171)
= 𝑒 (𝑔1, ℎ)

aid𝑗 v (cid:214)

𝑇 −𝑠
ℓ,aid𝑗

(cid:214)

ℓ ∈ [𝐿]

𝐻 ( (cid:174)𝐾ℓ, gid𝑗 )mT

aid𝑗 w, 𝑔𝑡𝑖
1

ℓ ∈ [𝐿]

(cid:170)
(cid:174)
(cid:172)

𝑡𝑖 mT

aid𝑗 v · 𝑒 (𝑔1, 𝑔1) −𝑠𝑡𝑖 ·(cid:205)ℓ 𝑟 𝑗,aid𝑗 ·

(cid:214)

𝑒

ℓ ∈ [𝐿]

(cid:16)
𝑔, 𝐻 ( (cid:174)𝐾ℓ, gid𝑗 )

(cid:17)𝑡𝑖 mT

aid𝑗 w

.

𝑟𝑖,aid𝑗
– Next, we compute 𝑒 (𝐶2, ˆ𝑉𝑖,aid𝑗 · 𝐴
𝑖
subgroup of the target group:

). Since 𝐶2 ∈ G1, this term only contains components in the order-𝑝1

𝑟𝑖,aid𝑗
𝑒 (𝐶2, ˆ𝑉𝑖,aid𝑗 · 𝐴
𝑖

) = 𝑒

(cid:32)
𝑔𝑠
1

𝑟𝑖,aid𝑗
, 𝐴
𝑖

·

(cid:214)

𝑟ℓ,aid𝑗
𝐴
𝑖

(cid:33)

ℓ≠𝑖

= 𝑒 (𝑔1, 𝐴𝑖 )𝑠 (cid:205)ℓ ∈ [𝐿] 𝑟ℓ,aid𝑗
= 𝑒 (𝑔1, 𝑔1)𝑠𝑡𝑖 (cid:205)ℓ ∈ [𝐿] 𝑟ℓ,aid𝑗 .

– Finally, we compute 𝑒 (𝐶4,aid𝑗 , 𝑅𝑖,aid𝑗 ). Since 𝐶4,aid𝑗 ∈ G1, this term only contains components in the

order-𝑝1 subgroup of the target group:

𝑒 (𝐶4,aid𝑗 , 𝑅𝑖,aid𝑗 ) = 𝑒

(cid:33)

𝐻 ( (cid:174)𝐽ℓ,𝑖, gid𝑗 )

(cid:32)
𝑔

1

−mT

aid𝑗 w

, (cid:214)
ℓ≠𝑖
𝑒 (𝑔1, 𝐻 ( (cid:174)𝐽ℓ,𝑖, gid𝑗 ))

−mT

aid𝑗 w

𝑒 (𝑔1, 𝐻 ( (cid:174)𝐽ℓ,𝑖, gid𝑗 ))

−mT

aid𝑗 w.

=

=

(cid:214)

ℓ≠𝑖
(cid:214)

ℓ≠𝑖

Combining these three equations, and using the fact that 𝐻 ( (cid:174)𝐽ℓ,𝑖, gid) = 𝐻 ( (cid:174)𝐾ℓ, gid)𝑡𝑖 , we can write

𝐷 𝑗 = 𝑒 (𝑔1, ℎ)

𝑡𝑖 mT

aid𝑗 v · 𝑒 (𝑔1, 𝐻 ( (cid:174)𝐾𝑖, gid𝑖 ))

𝑡𝑖 mT

aid𝑗 w.

(5.4)

24

• Using Eq. (5.4), we can write

(cid:214)

𝐷𝜔𝑆,𝑗
𝑗

𝑗 ∈ [ |𝑆 | ]

= 𝑒 (𝑔1, ℎ)𝑡𝑖 𝝎T

𝑆 MT

𝑆 v · 𝑒 (𝑔1, 𝐻 ( (cid:174)𝐾𝑖, gid𝑖 ))𝑡𝑖 𝝎T

𝑆 MT

𝑆 w.

Since 𝝎 T

𝑆 M𝑆 = eT

1, 𝑣1 = 𝑠, and 𝑤1 = 0, this expression is equal to 𝑒 (𝑔1, ℎ)𝑠𝑡𝑖 . This means

𝐶1
𝑒 (𝐶2, 𝐵𝑖 )

·

(cid:214)

𝐷𝜔𝑆,𝑗
𝑗

=

𝑗 ∈ [ |𝑆 | ]

𝜇 · 𝑒 (𝑔1, 𝑔1)𝛼𝑠
𝑒 (𝑔1, 𝑔1)𝛼𝑠𝑒 (𝑔1, ℎ)𝑠𝑡𝑖

· 𝑒 (𝑔1, ℎ)𝑠𝑡𝑖 = 𝜇.

□

Theorem 5.3 (Compactness). Construction 5.1 is compact.

Proof. This follow by inspection. Both the global encryption parameters gpp output by GlobalSetup and the authority
□
master public keys output by Aggregate consist of a constant number of group elements.

Theorem 5.4. Suppose Assumption 3.4 holds with respect to CompGroupGen. Then Construction 5.1 satisfies semi-
malicious security (Definition 4.9).

We give the proof of Theorem 5.4 in the next section (Section 5.2).

5.2 Security Analysis of Construction 5.1 (Proof of Theorem 5.4)

Similar to many previous pairing-based registered ABE schemes [HLWW23, ZZGQ23, GLWW24, AT24], our security
analysis follows the classic dual-system methodology [Wat09, LW10]. In this setting, we define a notion of semi-
functional slots and semi-functional ciphertexts. Generally speaking, the semi-functional components have additional
blinding factors in the G2 subgroups. When a key registered to a semi-functional slot is used to decrypt a normal
ciphertext or vice versa, the G2 component is only present in the semi-functional key but not in the ciphertext (or
vice versa), and decryption works as usual. However, when a key associated with a semi-functional slot is used to
decrypt a semi-functional ciphertext, then there are random G2 components in both the key and in the ciphertext. In
this case, decryption fails, and in fact, we can argue that the randomness in the G2 component suffices to blind the
message. More precisely, the semi-functional ciphertexts in our scheme have the following form:

(cid:16)

ct =

(M, 𝜌) , 𝐶1 , 𝐶2𝑔𝜁2

2

, (cid:8)(cid:0)aid, 𝐶3,𝑘𝑔𝜁3,𝑘

2

, 𝐶4,𝑘 (cid:1)(cid:9)

𝑘 ∈ [𝐾 ]

(cid:17)

,

where 𝜁2, 𝜁3,𝑘 ∈ Z𝑁 . Analogously, the components associated with a semi-functional slot in our scheme will have the
following structure:

𝐴𝑖 = 𝑔𝑡𝑖
1

𝑔𝜏𝑖
3

,

𝐵𝑖 = 𝑔𝛼
1

ℎ𝑡𝑖 (𝑔2𝑔3𝑔4)𝜏 ′
𝑖 .

5.2.1 Main Hybrids

We now give the formal hybrid structure for our security analysis. Each experiment is parameterized implicitly by a
security parameter 𝜆, a bit 𝑏 ∈ {0, 1}, and an adversary A. We begin by describing the main hybrids we use in our
security analysis:

• Hyb(𝑏 )

main steps here:

real: This is the semi-malicious security game where the challenger encrypts message 𝜇∗

𝑏. We recall the

– Setup phase: In the setup phase, the adversary A sends the slot count 1𝐿 and the authority bound 1𝑃 to
the challenger. The challenger starts by initializing a counter ctr ← 0 and an (empty) dictionary D to
keep track of the key-generation queries. The challenger then samples (gpp, gep) ← GlobalSetup(1𝜆, 1𝐿)
as follows:

∗ Let (G, G𝑇 , 𝑝1, 𝑝2, 𝑝3, 𝑝4, 𝑔, 𝑒) ← CompGroupGen(1𝜆). Let 𝑁 = 𝑝1𝑝2𝑝3𝑝4 and G = (G, G𝑇 , 𝑁 , 𝑔, 𝑒) be

the group description.

25

∗ Sample generators 𝑔1
∗ For each 𝑖 ∈ [𝐿], 𝑎 ∈ [𝑃], and 𝑗 ≠ 𝑖 ∈ [𝐿], sample 𝑡𝑖, 𝜏𝑖, 𝑢𝑖,𝑎, 𝛾 𝑗,𝑖,𝑎

r← G3, 𝑔4

r← G1, 𝑔3

r← G4, exponents 𝛼, 𝛽, and let ℎ = 𝑔𝛽
1 .

r← Z𝑁 . Then, define

𝐴𝑖 = (𝑔1𝑔3)𝑡𝑖

,

𝐵𝑖 = 𝑔𝛼
1

𝐴𝛽
𝑖 (𝑔3𝑔4)𝜏𝑖

,

(cid:174)𝑈𝑖 = (𝑈𝑖,1, . . . , 𝑈𝑖,𝑃 ) where 𝑈𝑖,𝑎 = (𝑔1𝑔4)𝑢𝑖,𝑎 .

For 𝑖 ∈ [𝐿] and 𝑗 ≠ 𝑖 ∈ [𝐿], compute the hash-function cross terms

(cid:174)𝐽𝑗,𝑖 = (𝐽𝑗,𝑖,1, . . . , 𝐽𝑗,𝑖,𝑃 ) where 𝐽𝑗,𝑖,𝑎 = 𝑈 𝑡𝑖

𝑗,𝑎 (𝑔3𝑔4)𝛾 𝑗,𝑖,𝑎 .

∗ Finally, compute 𝑍 = 𝑒 (𝑔1, 𝑔1)𝛼 and set

(cid:16)

gpp =

G , 𝑍 , 𝑔 , ℎ , {(𝐴𝑖, 𝐵𝑖, (cid:174)𝑈𝑖 }𝑖 ∈ [𝐿], { (cid:174)𝐽𝑗,𝑖 } 𝑗≠𝑖 ∈ [𝐿]

(cid:17)

(5.5)

and the global encryption parameters gep = (G, 𝑍, 𝑔, ℎ).

– Query phase: The challenger responds to the adversary’s queries as follows:

∗ Key-generation query: When algorithm A makes a key-generation query on a slot 𝑖, the challenger
r← Z𝑁 . It then computes 𝑇𝑖 ← 𝑔𝑟ctr
1
for 𝑗 ≠ 𝑖. The challenger sets the public key to be pkctr = (𝑇𝑖, {𝑉𝑗,𝑖 } 𝑗≠𝑖 ∈ [𝐿]) and
, skctr) to the

starts by incrementing the counter ctr ← ctr + 1 and samples 𝑟ctr
and 𝑉𝑗,𝑖 ← 𝐴𝑟ctr
𝑗
responds with (ctr, 𝑖, pkctr). It defines skctr = 𝑟ctr and adds the mapping ctr ↦→ (𝑖, pkctr
dictionary D.

∗ Corruption query: If the adversary makes a corruption query on an index 1 ≤ ctr∗ ≤ ctr, the

challenger looks up the entry (𝑖′, pk′, sk′) ← D[ctr∗] and replies to A with sk′.

– Challenge phase: In the challenge phase, the adversary specifies a set of authorities 𝑆enc ⊆ AU,
and 𝜌 : 𝑆enc → [𝑃 ′], and two messages
1 ∈ G𝑇 . In addition, for each slot 𝑖 ∈ [𝐿] and attribute aid ∈ 𝑆enc, the adversary A specifies a tuple
𝑖,aid) to the challenger. The challenger sets up the public keys pk𝑖,aid as follows:

an associated challenge policy 𝜑 ∗ = (M, 𝜌) where M ∈ Z𝑃 ′ ×𝑛
𝜇∗
0
(𝑐𝑖,aid, gid𝑖,aid

, pk∗

, 𝜇∗

𝑁

∗ If 𝑐𝑖,aid ∈ {1, . . . , ctr}, the challenger looks up the entry D[𝑐𝑖,aid] = (𝑖′, aid′, pk′, sk′). If 𝑖 = 𝑖′ and
aid = aid′, the challenger sets pk𝑖,aid = pk′ and 𝑟𝑖,aid = sk′. Otherwise, the challenger aborts with
output 0.

∗ If 𝑐𝑖,aid = (⊥, 𝑟𝑖,aid), then the challenger checks that pk∗

𝑖,aid = KeyGen(gpp, 𝑖; 𝑟𝑖,aid) outputs 1. If not,

the challenger aborts with output 0. Otherwise, it sets pk𝑖,aid = pk∗

𝑖,aid.

For each public key pk𝑖,aid, the challenger parses it as pk𝑖,aid = (𝑇𝑖,aid, {𝑉𝑗,𝑖,aid} 𝑗≠𝑖 ∈ [𝐿]). Next, the challenger
computes the aggregated components:

ˆ𝑇aid =

(cid:214)

𝑗 ∈ [𝐿]

𝑇𝑗,aid

, 𝑄aid =

(cid:214)

𝑗 ∈ [𝐿]

𝐻 ( (cid:174)𝑈 𝑗, gid𝑗,aid).

r← Z𝑁 . Then, for each aid ∈ 𝑆enc, the challenger samples 𝜂aid

r← Z𝑁 and

The challenger samples 𝑠
constructs the challenge ciphertext components as follows:
∗ Message-embedding components: First, let 𝐶1 = 𝜇∗
∗ Policy-specific components: Sample 𝑣2, . . . , 𝑣𝑛, 𝑤2, . . . 𝑤𝑛

𝑏 · 𝑍 𝑠 and 𝐶2 = 𝑔𝑠
1.

r← Z𝑁 for the linear secret sharing
scheme and let v = [𝑠, 𝑣2, . . . , 𝑣𝑛] T and w = [0, 𝑤2, . . . 𝑤𝑛] T. Then, for each aid ∈ 𝑆enc, sample a
blinding factor 𝜂aid

r← Z𝑁 . Let

𝐶3,aid = ℎmT

aidv ˆ𝑇 −𝑠
aid

aidw

𝑄 mT
aid

𝑔𝜂aid
4

and 𝐶4,aid = 𝑔−m⊤

aidw

1

,

where mT

aid
The challenger replies with

∈ Z𝑛

𝑁 denotes the 𝜌 (aid)th row of M.

ct∗ = (cid:0)(𝑆enc, (M, 𝜌)), 𝐶1, 𝐶2, {(aid, 𝐶3,aid, 𝐶4,aid)}aid∈𝑆enc

(cid:1).

26

– Post-challenge query phase: The challenger responds to queries using the same procedure as in the

pre-challenge query phase described above.

– Output phase: At the end of the game, the adversary outputs a bit 𝑏′ ∈ {0, 1}, which is also the output of

the experiment.
: Same as Hyb(𝑏 )

• Hyb(𝑏 )
real except for the following (primarily syntactic) changes:
0
– Challenge phase: The challenger constructs the ciphertext components as described in Hyb(𝑏 )

real except it

modifies the distribution of the policy-specific components:

∗ Policy-specific components: Sample 𝑣2, . . . , 𝑣𝑛, 𝑤2, . . . 𝑤𝑛

r← Z𝑁 and let v = [𝑠, 𝑣2, . . . , 𝑣𝑛] T and

w = [0, 𝑤2, . . . 𝑤𝑛] T. Then, for each aid ∈ 𝑆enc, sample a blinding factor 𝜂aid

r← Z𝑁 and set

𝐶3,aid = (𝑔𝑠

1)𝛽mT

aidv′ − (cid:205)𝑖 ∈ [𝐿] 𝑟𝑖,aid · (𝑄aid)mT

aidw𝑔𝜂aid
4

and 𝐶4,aid = 𝑔−mT

aidw

1

.

, except the challenge ciphertext is replaced by a semi-functional ciphertext. Specifically,

• Hyb(𝑏 )
1

: Same as Hyb(𝑏 )
0

in the challenge phase, the challenger proceeds as follows:

– Challenge phase: The challenger then constructs the challenge ciphertext components as follows:

∗ Message-embedding components: First, let 𝐶1 = 𝜇∗
∗ Policy-specific components: Sample 𝑣2, . . . , 𝑣𝑛, 𝑤2, . . . 𝑤𝑛

𝑏 · 𝑍 𝑠 and 𝐶2 = (𝑔1𝑔2)𝑠 .

r← Z𝑁 and let v = [𝑠, 𝑣2, . . . , 𝑣𝑛] T and

w = [0, 𝑤2, . . . 𝑤𝑛] T. Then, for each aid ∈ 𝑆enc, sample a blinding factor 𝜂aid

r← Z𝑁 and set

𝐶3,aid = ((𝑔1𝑔2)𝑠 )𝛽mT

aidv′ −(cid:205)𝑖 ∈ [𝐿] 𝑟𝑖,aid · (𝑄aid)mT

aidw𝑔𝜂aid
4

and 𝐶4,aid = 𝑔−mT

aidw

1

.

• Hyb(𝑏 )
2,ℓ

for ℓ ∈ [0, 𝐿]: Same as Hyb(𝑏 )
2

, except the challenger change the first ℓ slots to semi-functional.

Specifically, during the setup phase, for all 𝑖 ≤ ℓ, the challenger sets the slot component 𝐵𝑖 as

The rest of the public parameters (as well as the challenge ciphertext), are generated as in Hyb(𝑏 )
1

.

𝐵𝑖 = 𝑔𝛼
1

𝐴𝛽
𝑖 (𝑔2𝑔3𝑔4)𝜏𝑖 .

• Hyb(𝑏 )

rand: Same as Hyb(𝑏 )

2,𝐿 except when constructing the challenge ciphertext, the challenger samples 𝐶1

r← G𝑇 .

Importantly, this distribution is independent of the message.

We write Hyb(𝑏 )
adversary A (and the implicit security parameter 𝜆).

𝑖

(A) to denote the random variable corresponding to the output of an execution of Hyb(𝑏 )

𝑖 with

5.2.2 Proofs of Main Hybrids

In this section, we show that the output distributions of each adjacent pair of adjacent hybrid experiments in
Section 5.2.1 are indistinguishable.
Lemma 5.5. For all adversaries A, all 𝑏 ∈ {0, 1}, and all 𝜆 ∈ N,

Proof. The only difference between Hyb(𝑏 )
1) − (cid:205)𝑖 ∈ [𝐿] 𝑟𝑖,aid
in 𝐶3,aid. By construction, in both experiments, for every 𝑖 ∈ [𝐿] and attribute aid ∈ 𝑆enc, we have that 𝑇𝑖,aid = 𝑔𝑟𝑖,aid
.
Otherwise, the challenger in both experiments abort. In this case,

, the challenger replaces ˆ𝑇 −𝑠

aid with (𝑔𝑠

1

Pr[Hyb(𝑏 )
real
real and Hyb(𝑏 )

(A) = 1] = Pr[Hyb(𝑏 )
0
is that in Hyb(𝑏 )
0

0

(A) = 1]

ˆ𝑇 −𝑠
aid = (cid:169)
(cid:173)
𝑖 ∈ [𝐿]
(cid:171)
Thus, these experiments are identical.

(cid:214)

𝑔𝑟𝑖,aid
1

(cid:170)
(cid:174)
(cid:172)

−𝑠

= 𝑔

(cid:205)𝑖 ∈ [𝐿]𝑟𝑖,aid
1

· (−𝑠 )

= (𝑔𝑠

1) − (cid:205)𝑖 ∈ [𝐿] 𝑟𝑖,aid .

□

27

Lemma 5.6. Suppose Assumption 3.4a holds with respect to CompGroupGen. Then, for all efficient adversaries A and
𝑏 ∈ {0, 1}, there exists a negligible function negl(·) such that for all 𝜆 ∈ N,

(cid:12)
(cid:12) Pr[Hyb(𝑏 )

0

(A) = 1] − Pr[Hyb(𝑏 )
1

(A) = 1](cid:12)

(cid:12) = negl(𝜆).

Proof. Suppose there exists an efficient adversary A that distinguishes between Hyb(𝑏 )
0
advantage 𝜀. We use A to construct an adversary B that breaks Assumption 3.4a with the same advantage:

and Hyb(𝑏 )

1 with non-negligible

1. At the beginning of the game, algorithm B receives a challenge (G, 𝑔1, 𝑔3, 𝑔4,𝑇 ) where G = (G, G𝑇 , 𝑁 , 𝑔, 𝑒),
1 or 𝑇 = (𝑔1𝑔2)𝑠 for some 𝑠 r← Z𝑁 . The components that depend on

𝑔1 ∈ G1, 𝑔3 ∈ G3, 𝑔4 ∈ G4, and either 𝑇 = 𝑔𝑠
the challenge element 𝑇 is colored for clarity.

2. Algorithm B starts running algorithm A and receives the slot bound 1𝐿 as well as the authority bound 1𝑃 .
3. Algorithm B samples 𝛼, 𝛽 r← Z𝑁 . It sets 𝑍 ← 𝑒 (𝑔1, 𝑔1)𝛼 , and ℎ ← 𝑔𝛽
1 .
r← Z𝑁 . Algorithm B constructs the slot
4. For each 𝑖 ∈ [𝐿], 𝑎 ∈ [𝑃], and 𝑗 ≠ 𝑖 ∈ [𝐿], sample 𝑡𝑖, 𝜏𝑖, 𝑢𝑖,𝑎, 𝛾 𝑗,𝑖,𝑎

components as follows:

𝐴𝑖 = (𝑔1𝑔3)𝑡𝑖

,

𝐵𝑖 = 𝑔𝛼
1

𝐴𝛽
𝑖 (𝑔3𝑔4)𝜏𝑖

,

(cid:174)𝑈𝑖 = (𝑈𝑖,1, . . . , 𝑈𝑖,𝑃 ) where 𝑈𝑖,𝑎 = (𝑔1𝑔4)𝑢𝑖,𝑎 .

For 𝑖 ∈ [𝐿] and 𝑗 ≠ 𝑖 ∈ [𝐿], it computes the hash-function cross terms

(cid:174)𝐽𝑗,𝑖 = (𝐽𝑗,𝑖,1, . . . , 𝐽𝑗,𝑖,𝑃 ) where 𝐽𝑗,𝑖,𝑎 = 𝑈 𝑡𝑖

𝑗,𝑎 (𝑔3𝑔4)𝛾 𝑗,𝑖,𝑎 .

Algorithm B gives the global parameters

(cid:16)

gpp =

G , 𝑍 , 𝑔 , ℎ , {(𝐴𝑖, 𝐵𝑖, (cid:174)𝑈𝑖 }𝑖 ∈ [𝐿], { (cid:174)𝐽𝑗,𝑖 } 𝑗≠𝑖 ∈ [𝐿]

(cid:17)

and the global encryption parameters gep = (G, 𝑍, 𝑔, ℎ). to the adversary A. It also initializes a counter ctr = 0
and an (empty) dictionary D to keep track of the key-generation queries.

5. In the query phase, algorithm B responds to the adversary’s queries as in Hyb(𝑏 )
0

. Namely, when
algorithm A makes a key-generation query on a slot 𝑖, algorithm B increments the counter ctr = ctr + 1
for 𝑗 ≠ 𝑖. The challenger sets the public
and samples 𝑟𝑖
key to be pkctr = (𝑇𝑖, {𝑉𝑗,𝑖 } 𝑗≠𝑖 ∈ [𝐿]) and responds with (ctr, pkctr). It defines skctr = 𝑟𝑖 and adds the mapping
ctr ↦→ (𝑖, pkctr
, skctr) to the dictionary D. If the adversary A makes a corruption query on an index 1 ≤ ctr′ ≤ ctr,
the challenger looks up the entry (𝑖′, pk′, sk′) = D[ctr′] and replies to A with sk′.

r← Z𝑁 . It then computes 𝑇𝑖 = 𝑔𝑟𝑖

1 , and 𝑉𝑗,𝑖 = 𝐴𝑟𝑖

and Hyb(𝑏 )
1

𝑗

6. In the challenge phase, after A specifies a set of authorities 𝑆enc ⊆ AU, an associated challenge policy
1 ∈ G𝑇 . In addition, for each each
and 𝜌 : 𝑆enc → [𝑃 ′], and two messages 𝜇∗
0
, pk∗
𝑖,aid). Algorithm B sets up the

𝜑 ∗ = (M, 𝜌) where M ∈ Z𝑃 ′ ×𝑛
, 𝜇∗
slot 𝑖 ∈ [𝐿] and attribute aid ∈ 𝑆enc, it also specifies a tuple (𝑐𝑖,aid, gid𝑖,aid
public keys pk𝑖,aid as in Hyb(𝑏 )
:

, Hyb(𝑏 )
1

𝑁

0

• If 𝑐𝑖,aid ∈ {1, . . . , ctr}, the challenger looks up the entry D[𝑐𝑖,aid] = (𝑖′, pk′, sk′). If 𝑖 = 𝑖′, the challenger

sets pk𝑖,aid = pk′ and 𝑟𝑖,aid = sk′. Otherwise, the challenger aborts with output 0.

• If 𝑐𝑖,aid = (⊥, 𝑟𝑖,aid), then the challenger checks that pk∗
aborts with output 0. Otherwise, it sets pk𝑖,aid = pk∗
𝑖,aid.

𝑖,aid = KeyGen(gpp, 𝑖; 𝑟𝑖,aid). If not, the challenger

Finally, for each index 𝑖 ∈ [𝐿] and aid ∈ 𝑆enc, algorithm B parses pk𝑖,aid = (𝑇𝑖,aid, {𝑉𝑗,𝑖,aid} 𝑗≠𝑖 ∈ [𝐿]).

7. Algorithm B constructs the challenge ciphertext as follows:

• Message-embedding components: Set 𝐶1 = 𝜇∗

𝑏 · 𝑒 (𝑔1,𝑇 )𝛼 and 𝐶2 = 𝑇 .

28

• Policy-specific components: Sample 𝑣2, . . . , 𝑣𝑛, 𝑤2, . . . 𝑤𝑛

r← Z𝑁 and let v′ = [1, 𝑣2, . . . , 𝑣𝑛] T and w =

[0, 𝑤2, . . . 𝑤𝑛] T. Then, for each aid ∈ 𝑆enc, sample blinding factor 𝜂aid

r← Z𝑁 and set

𝐶3,aid = 𝑇 𝛽mT

𝑘 v′ −(cid:205)𝑖 ∈ [𝐿] 𝑟𝑖,aid · (𝑄aid)mT

aidw𝑔𝜂aid
4

and 𝐶4,𝑘 = 𝑔−mT

aidw

1

.

8. At the end of the game, algorithm A outputs a bit 𝑏′ ∈ {0, 1}, which B also outputs.

Observe that 𝑒 (𝑔1,𝑇 )𝛼 = 𝑒 (𝑔1, 𝑔1)𝛼𝑠 regardless of whether 𝑇 = 𝑔𝑠
simulates an execution of Hyb(𝑏 )
0
algorithm B breaks Assumption 3.4a with the same advantage 𝜀.

1 or 𝑇 = (𝑔1𝑔2)𝑠 . If 𝑇 = 𝑔𝑠

. Alternatively, when 𝑇 = (𝑔1𝑔2)𝑠 , algorithm B perfectly simulates Hyb(𝑏 )

1, then algorithm B perfectly
. Thus,
□

1

Lemma 5.7. For all adversaries A, 𝑏 ∈ {0, 1}, and all 𝜆 ∈ N,
(cid:12) = (cid:12)

(cid:12)
(cid:12) Pr[Hyb(𝑏 )

(A) = 1](cid:12)

1

(cid:12) Pr[Hyb(𝑏 )

2,0 (A) = 1](cid:12)
(cid:12).

Proof. Experiments Hyb(𝑏 )
1

and Hyb(𝑏 )

2,0 are identical by definition.

□

Lemma 5.8. Suppose Assumption 3.4 holds with respect to CompGroupGen. Then, for all ℓ ∈ [𝐿], all efficient adversaries
A, and all 𝑏 ∈ {0, 1}, there exists a negligible function negl(·) such that for all 𝜆 ∈ N,

2,ℓ −1(A) = 1] − Pr[Hyb(𝑏 )
To prove Lemma 5.8, we will define a sequence of intermediate hybrids. We defer this to Section 5.2.3.

2,ℓ (A) = 1](cid:12)

(cid:12)
(cid:12) Pr[Hyb(𝑏 )

(cid:12) = negl(𝜆).

Lemma 5.9. Suppose Assumption 3.4d holds with respect to CompGroupGen. Then for all efficient adversaries A, and
all 𝑏 ∈ {0, 1}, there exists a negligible function negl(·) such that for all 𝜆 ∈ N,

(cid:12)
(cid:12) Pr[Hyb(𝑏 )

2,𝐿 (A) = 1] − Pr[Hyb(𝑏 )

rand

(A) = 1](cid:12)

(cid:12) = negl(𝜆).

Proof. Suppose there exists an efficient adversary A where (cid:12)
non-negligible 𝜀. We use A to construct an adversary B that breaks Assumption 3.4d with the same advantage:

2,𝐿 (A) = 1] − Pr[Hyb(𝑏 )

(cid:12) Pr[Hyb(𝑏 )

(A) = 1](cid:12)

(cid:12) = 𝜀 for some

rand

𝑔𝜁1
2 , 𝑌 = 𝑔𝑠

𝑔𝜁2
2 for some 𝛼, 𝑠, 𝜁1, 𝜁2

1. First, algorithm B receives a challenge (G, 𝑔1, 𝑔2, 𝑔3, 𝑔4, 𝑋, 𝑌,𝑇 ) where G = (G, G𝑇 , 𝑁 , 𝑔, 𝑒), 𝑔1 ∈ G1, 𝑔2 ∈ G2,
r← Z𝑁 , and either 𝑇 = 𝑒 (𝑔1, 𝑔1)𝛼𝑠 or 𝑇 = 𝑒 (𝑔, 𝑔)𝑟 ,

𝑔3 ∈ G3, 𝑔4 ∈ G4, 𝑋 = 𝑔𝛼
1
where 𝑟 r← Z𝑁 . The components that depend on the challenge elements 𝑋, 𝑌,𝑇 are colored for clarity.
2. Algorithm B starts running algorithm A and receives the slot bound 1𝐿 as well as the authority bound 1𝑃 .
3. Algorithm B samples 𝛽 r← Z𝑁 . It sets 𝑍 = 𝑒 (𝑔1, 𝑋 ), and ℎ = 𝑔𝛽
1 .
4. For each 𝑖 ∈ [𝐿], 𝑎 ∈ [𝑃], and 𝑗 ≠ 𝑖 ∈ [𝐿], algorithm B samples 𝑡𝑖, 𝜏𝑖, 𝑢𝑖,𝑎, 𝛾 𝑗,𝑖,𝑎

r← Z𝑁 . Algorithm B constructs

1

the (semi-functional) slot components as follows:

𝐴𝑖 = (𝑔1𝑔3)𝑡𝑖

,

𝐵𝑖 = 𝑋𝐴𝛽

𝑖 (𝑔2𝑔3𝑔4)𝜏𝑖

,

(cid:174)𝑈𝑖 = (𝑈𝑖,1, . . . , 𝑈𝑖,𝑃 ) where 𝑈𝑖,𝑎 = (𝑔1𝑔4)𝑢𝑖,𝑎 .

For 𝑗 ≠ 𝑖 ∈ [𝐿], it computes the hash-function cross terms

(cid:174)𝐽𝑗,𝑖 = (𝐽𝑗,𝑖,1, . . . , 𝐽𝑗,𝑖,𝑃 ) where 𝐽𝑗,𝑖,𝑎 = 𝑈 𝑡𝑖

𝑗,𝑎 (𝑔3𝑔4)𝛾 𝑗,𝑖,𝑎 .

Algorithm B gives the global parameters

(cid:16)

gpp =

G , 𝑍 , 𝑔 , ℎ , {(𝐴𝑖, 𝐵𝑖, (cid:174)𝑈𝑖 }𝑖 ∈ [𝐿], { (cid:174)𝐽𝑗,𝑖 } 𝑗≠𝑖 ∈ [𝐿]

(cid:17)

and the global encryption parameters gep = (G, 𝑍, 𝑔, ℎ). to the adversary A. It also initializes a counter ctr = 0
and an (empty) dictionary D to keep track of the key-generation queries.

29

5. In the query phase, algorithm B responds to the adversary’s queries as in Hyb(𝑏 )

rand. Namely, when
algorithm A makes a key-generation query on a slot 𝑖, algorithm B increments the counter ctr = ctr + 1
and samples 𝑟𝑖
for 𝑗 ≠ 𝑖. The challenger sets the public
key to be pkctr = (𝑇𝑖, {𝑉𝑗,𝑖 } 𝑗≠𝑖 ∈ [𝐿]) and responds with (ctr, pkctr). It defines skctr = 𝑟𝑖 and adds the mapping
, skctr) to the dictionary D. If the adversary A makes a corruption query on an index 1 ≤ ctr′ ≤ ctr,
ctr ↦→ (𝑖, pkctr
the challenger looks up the entry (𝑖′, pk′, sk′) = D[ctr′] and replies to A with sk′.

r← Z𝑁 . It then computes 𝑇𝑖 = 𝑔𝑟𝑖

1 , and 𝑉𝑗,𝑖 = 𝐴𝑟𝑖

2,𝐿 and Hyb(𝑏 )

𝑗

6. In the challenge phase, after A specifies a set of authorities 𝑆enc ⊆ AU, an associated challenge policy
1 ∈ G𝑇 . In addition, for each each
and 𝜌 : 𝑆enc → [𝑃 ′], and two messages 𝜇∗
0
, pk∗
𝑖,aid). Algorithm B sets up the

𝜑 ∗ = (M, 𝜌) where M ∈ Z𝑃 ′ ×𝑛
, 𝜇∗
slot 𝑖 ∈ [𝐿] and attribute aid ∈ 𝑆enc, it also specifies a tuple (𝑐𝑖,aid, gid𝑖,aid
2,𝐿 , Hyb(𝑏 )
public keys pk𝑖,aid as in Hyb(𝑏 )
rand:

𝑁

• If 𝑐𝑖,aid ∈ {1, . . . , ctr}, the challenger looks up the entry D[𝑐𝑖,aid] = (𝑖′, pk′, sk′). If 𝑖 = 𝑖′, the challenger

sets pk𝑖,aid = pk′ and 𝑟𝑖,aid = sk′. Otherwise, the challenger aborts with output 0.

• If 𝑐𝑖,aid = (⊥, 𝑟𝑖,aid), then the challenger checks that pk∗
aborts with output 0. Otherwise, it sets pk𝑖,aid = pk∗
𝑖,aid.

𝑖,aid = KeyGen(gpp, 𝑖; 𝑟𝑖,aid). If not, the challenger

Finally, for each index 𝑖 ∈ [𝐿] and aid ∈ 𝑆enc, algorithm B parses pk𝑖,aid = (𝑇𝑖,aid, {𝑉𝑗,𝑖,aid} 𝑗≠𝑖 ∈ [𝐿]).

7. Algorithm B constructs the challenge ciphertext as follows:
• Message-embedding components: Set 𝐶1 = 𝜇∗
• Policy-specific components: Sample 𝑣2, . . . , 𝑣𝑛, 𝑤2, . . . 𝑤𝑛

𝑏 · 𝑇 and 𝐶2 = 𝑌 .

[0, 𝑤2, . . . 𝑤𝑛] T. Then, for each aid ∈ 𝑆enc, sample blinding factor 𝜂aid

r← Z𝑁 and set

r← Z𝑁 and let v′ = [1, 𝑣2, . . . , 𝑣𝑛] T and w =

, 𝐶4,aid = 𝑔−mT
1
8. At the end of the game, algorithm A outputs a bit 𝑏′ ∈ {0, 1}, which B also outputs.

aidv′ −(cid:205)𝑖 ∈ [𝐿] 𝑟𝑖,aid · (𝑄aid)mT

𝐶3,aid = 𝑌 𝛽mT

aidw𝑔𝜂aid
4

aidw

.

We now show that depending on the challenge 𝑇 , algorithm B either simulates an execution of Hyb(𝑏 )
where 𝜁2 mod 𝑝2 plays the role of 𝑠 mod 𝑝2:

2,𝐿 or Hyb(𝑏 )

rand

• First, 𝑍 = 𝑒 (𝑔1, 𝑋 ) = 𝑒 (𝑔1, 𝑔𝛼
1

𝑔𝜁1
2 ) = 𝑒 (𝑔1, 𝑔1)𝛼 .

• Consider the components of the global public parameters gpp:
𝐵𝑖 = 𝑋𝐴𝛽

𝑔𝜁1
𝐴𝛽
𝑖 (𝑔2𝑔3)𝜏𝑖 = 𝑔𝛼
𝑖 (𝑔2𝑔3𝑔4)𝜏𝑖 = 𝑔𝛼
1
2
𝑔𝜁2
2 )𝑔3)𝛿𝑖,aid,

1

𝑃𝑖,aid = (𝑌𝑔3)𝛿𝑖,aid = ((𝑔𝑠
1

𝑖 𝑔𝜁1+𝜏𝑖
𝐴𝛽

2

(𝑔3𝑔4)𝜏𝑖

r← Z𝑁 . Since 𝜏𝑖

where 𝜏𝑖, 𝛿𝑖,aid
𝐴𝑖, (cid:174)𝑈𝑖, (cid:174)𝐽𝑗,𝑖 are sampled using the same procedure as in Hyb(𝑏 )
of gpp are correctly distributed.

r← Z𝑁 , the distributions of 𝜏𝑖 +𝜁1 and 𝜏𝑖 are identical. Since the other components
rand, we conclude that these components

2,𝐿 and Hyb(𝑏 )

• Algorithm B answers the queries using the same procedure as Hyb(𝑏 )
• Next, the challenge ciphertext components 𝐶2, 𝐶3,aid, 𝐶4,aid are distributed exactly as in Hyb(𝑏 )

2,𝐿 and Hyb(𝑏 )
rand.

r← Z𝑁 in Hyb(𝑏 )

2,𝐿 or Hyb(𝑏 )

rand where
rand, the distribution of 𝑠 mod 𝑝2 and

2,𝐿 or Hyb(𝑏 )

𝜁2 mod 𝑝2 plays the role of 𝑠 mod 𝑝2. Since 𝑠
𝜁2 mod 𝑝2 are identical.

Consider now the distribution of the challenge 𝑇 :

𝑏 · 𝑍 𝑠 . In this case, algorithm B correctly simulates experiment Hyb(𝑏 )
• If 𝑇 = 𝑒 (𝑔1, 𝑔2)𝛼𝑠 , then 𝐶1 = 𝜇∗
3,𝐿 .
• If 𝑇 = 𝑒 (𝑔1, 𝑔2)𝑟 where 𝑟 r← Z𝑁 , the distribution of 𝐶1 is uniform in G𝑇 , and algorithm B correctly simulates

𝑏 · 𝑇 = 𝜇∗

experiment Hyb(𝑏 )
rand.

Thus, algorithm B breaks Assumption 3.4d with the same distinguishing advantage as A and the claim follows. □

Combining Lemmas 5.5 to 5.9, Theorem 5.4 holds, as required.

□

30

5.2.3 Proof of Lemma 5.8

In this section, we give the proof of Lemma 5.8. To do so, we first define a sequence of intermediate hybrid experiments:

• iHyb(𝑏 )

ℓ,0 : Same as Hyb(𝑏 )

2,ℓ −1 except the challenger makes some syntactic changes on how the cross terms (cid:174)𝐽𝑗,ℓ are

generated. Specifically, for 𝑗 ≠ ℓ ∈ [𝐿], the challenger sets

(cid:174)𝐽𝑗,ℓ = (𝐽𝑗,ℓ,1, . . . , 𝐽𝑗,ℓ,𝑃 ) where 𝐽𝑗,ℓ,𝑎 = 𝐴𝑢 𝑗,𝑎

ℓ

(𝑔3𝑔4)𝛾 𝑗,ℓ,𝑎 .

• iHyb(𝑏 )

ℓ,1 : Same as iHyb(𝑏 )

ℓ,0 , except the challenger introduces a G2 component to 𝐴ℓ . Specifically, the challenger
sets 𝐴ℓ = (𝑔1𝑔2𝑔3)𝑡ℓ . Note that this modification propagates to all terms that depend on 𝐴ℓ (e.g., 𝐵ℓ and 𝐽𝑗,ℓ ).

• iHyb(𝑏 )

ℓ,2 : Same as iHyb(𝑏 )

challenge ciphertext:

ℓ,1 , except the challenger adds a gid-specific blinding value to the G2,4 subgroup of the

– Let GSℓ be the set of user identifiers gid ∈ {0, 1}𝜆 registered to slot ℓ in the challenge ciphertext. Without
, . . . , gid𝑃 be a fixed (e.g. lexicographic) ordering
, gid2

loss of generality, we assume |GSℓ | = 𝑃.4 Let gid1
on the elements of GSℓ .
𝑁 . Define 𝑗aid ∈ [𝑃] to be the index where gid𝑗aid
– For gid𝑗 ∈ GSℓ , sample w𝑗
– When preparing the challenge ciphertext, the challenger now constructs 𝐶3,aid as

= gidℓ,aid.

r← Z𝑛

𝐶3,aid = ((𝑔1𝑔2)𝑠 )𝛽mT

aidv′ −(cid:205)𝑖 ∈ [𝐿] 𝑟𝑖,aid · (𝑄aid)mT

aidw (𝑔2𝑔4)mT

aidw𝑗

aid 𝑔𝜂aid
4

.

• iHyb(𝑏 )

ℓ,3 : Same as iHyb(𝑏 )

ℓ,2 , but the challenger randomizes the G2 component of 𝐵ℓ by computing

𝐵ℓ = 𝑔𝛼𝐴𝛽

ℓ (𝑔2𝑔3𝑔4)𝜏ℓ .

• iHyb(𝑏 )

ℓ,4 : Same as iHyb(𝑏 )

ℓ,3 , but the challenger removes the gid-specific blinding factor from the challenge

ciphertext. Namely, the challenger now constructs 𝐶3,aid as:

𝐶3,aid = ((𝑔1𝑔2)𝑠 )𝛽mT

aidv′ −(cid:205)𝑖 ∈ [𝐿] 𝑟𝑖,aid · (𝑄aid)mT

aidw 𝑔𝜂aid
4

.

ℓ,4 , but the challenger removes the G2 subgroup component from 𝐴ℓ . Namely, the

ℓ,5 , but the challenger reverts to sampling (cid:174)𝐽𝑗,ℓ as before. Namely, the challenger computes

(cid:174)𝐽𝑗,ℓ = (𝐽𝑗,ℓ,1, . . . , 𝐽𝑗,ℓ,𝑃 ) where 𝐽𝑗,ℓ,𝑎 = 𝑈 𝑡ℓ

𝑗,𝑎 (𝑔3𝑔4)𝛾 𝑗,ℓ,𝑎 .

We now show that each pair of adjacent hybrids are indistinguishable.

Lemma 5.10. For all ℓ ∈ [𝐿], all adversaries A, all 𝑏 ∈ {0, 1}, and all 𝜆 ∈ N,

2,ℓ −1(A) = 1] = Pr[iHyb(𝑏 )
4There is a maximum of 𝑃 authorities associated with the challenge ciphertext, so in the security game, there can be at most 𝑃 user identifiers
associated with any single slot (e.g., if the slot is associated with a different gid for every authority). If GSℓ contains fewer than 𝑃 user identifiers,
the challenger pads GSℓ with arbitrary authorities until it contains exactly 𝑃 (distinct) authorities.

ℓ,0 (A) = 1].

Pr[Hyb(𝑏 )

31

• iHyb(𝑏 )

ℓ,5 : Same as iHyb(𝑏 )
challenger sets 𝐴ℓ = (𝑔1𝑔3)𝑡ℓ .
ℓ,6 : Same as iHyb(𝑏 )

• iHyb(𝑏 )

in iHyb(𝑏 )
Proof. The only difference between the two experiment is the challenger replaces 𝑈 𝑡ℓ
ℓ,0
when constructing 𝐽𝑗,ℓ,𝑎 for all 𝑎 ∈ [𝑃]. In both experiments, 𝑈 𝑗,𝑎 = (𝑔1𝑔4)𝑢 𝑗,𝑎 and 𝐴ℓ = (𝑔1𝑔3)𝑡ℓ . Then, in Hyb(𝑏 )
2,ℓ −1,
we can write

𝑗,𝑎 in Hyb(𝑏 )

2,ℓ −1 with 𝐴𝑢 𝑗,𝑎

ℓ

𝑗,𝑎 (𝑔3𝑔4)𝛾 𝑗,ℓ,𝑎 = 𝑔𝑢 𝑗,𝑎𝑡ℓ
𝑈 𝑡ℓ

1

𝑔𝑢 𝑗,𝑎𝑡ℓ
4

(𝑔3𝑔4)𝛾 𝑗,ℓ,𝑎 = 𝑔𝑢 𝑗,𝑎𝑡ℓ

1

𝑔𝛾 𝑗,ℓ,𝑎
3

𝑔𝑢 𝑗,𝑎𝑡ℓ +𝛾 𝑗,ℓ,𝑎
4

.

On the other hand, in iHyb(𝑏 )
ℓ,0 ,

𝐴𝑢 𝑗,𝑎
ℓ

(𝑔3𝑔4)𝛾 𝑗,ℓ,𝑎 = 𝑔𝑢 𝑗,𝑎𝑡ℓ

1

𝑔𝑢 𝑗,𝑎𝑡ℓ
3

(𝑔3𝑔4)𝛾 𝑗,ℓ,𝑎 = 𝑔𝑢 𝑗,𝑎𝑡ℓ

1

𝑔𝑢 𝑗,𝑎𝑡ℓ +𝛾 𝑗,ℓ,𝑎
3

𝑔𝛾 𝑗,ℓ,𝑎
4

.

These terms are identical in the G1 subgroup and only differ in the G3 and G4 subgroups. However, the exponents
𝛾 𝑗,ℓ,𝑎 are uniformly random (over Z𝑁 ) and only appear in 𝐽𝑗,ℓ,𝑎. Thus, over the randomness of 𝛾 𝑗,ℓ,𝑎, the G3 and G4
components of both these terms are uniformly random and independent of all other components in both cases. We
□
conclude that these two distributions are identically distributed.

Lemma 5.11. Suppose Assumption 3.4b holds with respect to CompGroupGen. Then, for all ℓ ∈ [𝐿], all efficient and
admissible adversaries A, and all 𝑏 ∈ {0, 1}, there exists a negligible function negl(·) such that for all 𝜆 ∈ N,

(cid:12)
(cid:12) Pr[iHyb(𝑏 )

ℓ,1 (A) = 1] − Pr[iHyb(𝑏 )

ℓ,0 (A) = 1](cid:12)

(cid:12) = negl(𝜆).

Proof. Suppose that there exists an efficient adversary A that can distinguish these two experiments with non-
negligible advantage 𝜀. We use A to construct an adversary B that breaks Assumption 3.4b with the same advantage:

1. At the beginning of the game, algorithm B receives a challenge (G, 𝑔1, 𝑔3, 𝑔4, 𝑋, 𝑌,𝑇 ) where G = (G, G𝑇 , 𝑁 , 𝑔, 𝑒),
𝑔1 ∈ G1, 𝑔3 ∈ G3, 𝑔4 ∈ G4, 𝑋 = (𝑔1𝑔2)𝑠12, 𝑌 = (𝑔2𝑔3)𝑠23 and 𝑠12, 𝑠23
r← Z𝑁 , and either 𝑇 = (𝑔1𝑔3)𝑟 or
𝑇 = (𝑔1𝑔2𝑔3)𝑟 for some 𝑟 r← Z𝑁 . The components that depend on the challenge elements 𝑋, 𝑌,𝑇 are colored
for clarity.

2. Algorithm B starts running algorithm A and receives the slot bound 1𝐿 as well as the authority bound 1𝑃 .
3. Algorithm B samples 𝛼, 𝛽 r← Z𝑁 . It sets 𝑍 = 𝑒 (𝑔1, 𝑔1)𝛼 and ℎ = 𝑔𝛽
1 .
4. For each 𝑖 ∈ [𝐿], 𝑎 ∈ [𝑃], and 𝑗 ≠ 𝑖 ∈ [𝐿], algorithm B samples 𝑡𝑖, 𝜏𝑖, 𝑢𝑖,𝑎, 𝛾 𝑗,𝑖,𝑎

r← Z𝑁 . Algorithm B constructs

the (semi-functional) slot components as follows:

• For 𝑖 < ℓ, algorithm B sets

𝐴𝑖 = (𝑔1𝑔3)𝑡𝑖

,

𝐵𝑖 = 𝑔𝛼
1

𝐴𝛽
𝑖 𝑌 𝜏𝑖𝑔𝜏𝑖

4

,

(cid:174)𝑈𝑖 = (𝑈𝑖,1, . . . , 𝑈𝑖,𝑃 ) where 𝑈𝑖,𝑎 = (𝑔1𝑔4)𝑢𝑖,𝑎 .

• For 𝑖 = ℓ, algorithm B sets

𝐴ℓ = 𝑇

,

𝐵ℓ = 𝑔𝛼
1

𝐴𝛽
ℓ (𝑔3𝑔4)𝜏ℓ

,

(cid:174)𝑈𝑖 = (𝑈𝑖,1, . . . , 𝑈𝑖,𝑃 ) where 𝑈𝑖,𝑎 = (𝑔1𝑔4)𝑢𝑖,𝑎 .

• For 𝑖 > ℓ, algorithm B sets

𝐴𝑖 = (𝑔1𝑔3)𝑡𝑖

,

𝐵𝑖 = 𝑔𝛼
1

𝐴𝛽
𝑖 (𝑔3𝑔4)𝜏𝑖

,

(cid:174)𝑈𝑖 = (𝑈𝑖,1, . . . , 𝑈𝑖,𝑃 ) where 𝑈𝑖,𝑎 = (𝑔1𝑔4)𝑢𝑖,𝑎 .

Note that the exponent 𝑟 from the challenge plays the role of 𝑡ℓ .

5. For 𝑗 ≠ ℓ ∈ [𝐿], algorithm B computes the hash-function cross terms as follows:

(cid:174)𝐽𝑗,ℓ = (𝐽𝑗,ℓ,1, . . . , 𝐽𝑗,ℓ,𝑃 ) where 𝐽𝑗,ℓ,𝑎 = 𝐴𝑢 𝑗,𝑎

ℓ

(𝑔3𝑔4)𝛾ℓ,𝑗,𝑎 .

For all 𝑖 ∈ [𝐿] \ {ℓ } and all 𝑗 ≠ 𝑖, it sets the hash-function cross terms as follows:

(cid:174)𝐽𝑗,𝑖 = (𝐽𝑗,𝑖,1, . . . , 𝐽𝑗,𝑖,𝑃 ) where 𝐽𝑗,𝑖,𝑎 = 𝑈 𝑡𝑖

𝑗,𝑎 (𝑔3𝑔4)𝛾 𝑗,𝑖,𝑎 .

32

Algorithm B gives the global parameters

(cid:16)

gpp =

G , 𝑍 , 𝑔 , ℎ , {(𝐴𝑖, 𝐵𝑖, (cid:174)𝑈𝑖 }𝑖 ∈ [𝐿], { (cid:174)𝐽𝑗,𝑖 } 𝑗≠𝑖 ∈ [𝐿]

(cid:17)

and the global encryption parameters gep = (G, 𝑍, 𝑔, ℎ). to the adversary A. It also initializes a counter ctr ← 0
and an (empty) dictionary D to keep track of the key-generation queries.

6. In the query phase, algorithm B responds to the adversary’s queries as in iHyb(𝑏 )

ℓ,1 . Namely, when
algorithm A makes a key-generation query on a slot 𝑖, algorithm B increments the counter ctr = ctr + 1
for 𝑗 ≠ 𝑖. The challenger sets the public
and samples 𝑟𝑖
key to be pkctr = (𝑇𝑖, {𝑉𝑗,𝑖 } 𝑗≠𝑖 ∈ [𝐿]) and responds with (ctr, pkctr). It defines skctr = 𝑟𝑖 and adds the mapping
ctr ↦→ (𝑖, pkctr
, skctr) to the dictionary D. If the adversary A makes a corruption query on an index 1 ≤ ctr′ ≤ ctr,
the challenger looks up the entry (𝑖′, pk′, sk′) = D[ctr′] and replies to A with sk′.

r← Z𝑁 . It then computes 𝑇𝑖 = 𝑔𝑟𝑖

1 , and 𝑉𝑗,𝑖 = 𝐴𝑟𝑖

ℓ,0 and iHyb(𝑏 )

𝑗

7. In the challenge phase, after A specifies a set of authorities 𝑆enc ⊆ AU, an associated challenge policy
1 ∈ G𝑇 . In addition, for each each
and 𝜌 : 𝑆enc → [𝑃 ′], and two messages 𝜇∗
0
, pk∗
𝑖,aid). Algorithm B sets up the

𝜑 ∗ = (M, 𝜌) where M ∈ Z𝑃 ′ ×𝑛
, 𝜇∗
slot 𝑖 ∈ [𝐿] and attribute aid ∈ 𝑆enc, it also specifies a tuple (𝑐𝑖,aid, gid𝑖,aid
, iHyb(𝑏 )
public keys pk𝑖,aid as in iHyb(𝑏 )
ℓ,1 :
ℓ,0

𝑁

• If 𝑐𝑖,aid ∈ {1, . . . , ctr}, the challenger looks up the entry D[𝑐𝑖,aid] = (𝑖′, pk′, sk′). If 𝑖 = 𝑖′, the challenger

sets pk𝑖,aid = pk′ and 𝑟𝑖,aid = sk′. Otherwise, the challenger aborts with output 0.

• If 𝑐𝑖,aid = (⊥, 𝑟𝑖,aid), then the challenger checks that pk∗
aborts with output 0. Otherwise, it sets pk𝑖,aid = pk∗
𝑖,aid.

𝑖,aid = KeyGen(gpp, 𝑖; 𝑟𝑖,aid). If not, the challenger

Finally, for each index 𝑖 ∈ [𝐿] and aid ∈ 𝑆enc, algorithm B parses pk𝑖,aid = (𝑇𝑖,aid, {𝑉𝑗,𝑖,aid} 𝑗≠𝑖 ∈ [𝐿]).

8. Algorithm B constructs the challenge ciphertext as follows:

• Message-embedding components: Set 𝐶1 = 𝜇∗
• Policy-specific components: Sample 𝑣2, . . . , 𝑣𝑛, 𝑤2, . . . 𝑤𝑛

𝑏 · 𝑒 (𝑔1, 𝑋 )𝛼 and 𝐶2 = 𝑋 .

[0, 𝑤2, . . . 𝑤𝑛] T. Then, for each aid ∈ 𝑆enc, it samples blinding factor 𝜂aid

r← Z𝑁 and sets

r← Z𝑁 and let v′ = [1, 𝑣2, . . . , 𝑣𝑛] T and w =

, 𝐶4,𝑘 = 𝑔−mT
9. At the end of the game, algorithm A outputs a bit 𝑏′ ∈ {0, 1}, which B also outputs.

𝑘 v′ −(cid:205)𝑖 ∈ [𝐿] 𝑟𝑖,aid · (𝑄aid)mT

𝐶3,aid = 𝑋 𝛽mT

aidw𝑔𝜂aid
4

1

aidw

.

In the above reduction, the challenge exponents 𝑟, 𝑠12 ∈ Z𝑁 play the roles of 𝑡ℓ, 𝑠 ∈ Z𝑁 in the underlying hybrids.
Thus, depending on the choice of 𝑇 , either 𝐴ℓ = 𝑇 = (𝑔1𝑔3)𝑡ℓ or 𝐴ℓ = 𝑇 = (𝑔1𝑔2𝑔3)𝑡ℓ . The former corresponds to the
distribution of 𝐴ℓ in iHyb(𝑏 )
ℓ,0 while the latter corresponds to the distribution of 𝐴ℓ in iHyb(𝑏 )
ℓ,1 . It suffices to argue that
the remaining components are simulated exactly as required:

• First, the only other component of the public parameters gpp that is not generated using the same procedure as
in iHyb(𝑏 )
ℓ,1 are the components 𝐵𝑖 for 𝑖 < ℓ. For such 𝐵𝑖 , observe that as long as 𝑠23 ≠ 0 mod 𝑝2 and
𝑠23 ≠ 0 mod 𝑝3 (which holds with overwhelming probability over the choice of 𝜏 r← Z𝑁 ), then the distributions

ℓ,0 and iHyb(𝑏 )

{(𝑔2𝑔3)𝑠23𝜏𝑖 : 𝜏𝑖

r← Z𝑁 }

and

{(𝑔2𝑔3)𝜏𝑖 : 𝜏𝑖

r← Z𝑁 }

are identically distributed. Since 𝜏𝑖 is only revealed in the G2 and G3 subgroup here, the distribution of 𝐵𝑖 is
distributed exactly as in the real scheme.

• Next, consider the challenge ciphertext. The reduction computes

𝐶1 = 𝜇∗

𝑏 · 𝑒 (𝑔1, (𝑔1𝑔2)𝑠12)𝛼 = 𝜇∗
ℓ,0 and iHyb(𝑏 )
which is exactly its distribution in iHyb(𝑏 )
ℓ,0 and iHyb(𝑏 )
exactly as described in iHyb(𝑏 )
ℓ,1 .

𝑏 · 𝑒 (𝑔1, 𝑔1)𝛼𝑠12 = 𝜇∗

𝑏 · 𝑍 𝑠12,

ℓ,1 . The remaining ciphertext components are generated

33

Thus, with overwhelming probability, algorithm B correctly simulates an execution of iHyb(𝑏 )
spondingly, algorithm B breaks Assumption 3.4b with advantage at least 𝜀 − negl(𝜆).

ℓ,0 or iHyb(𝑏 )

ℓ,1 . Corre-
□

Lemma 5.12. Suppose Assumption 3.4c holds with respect to CompGroupGen. Then for all ℓ ∈ [𝐿], all efficient
adversaries A, all 𝑏 ∈ {0, 1}, and all 𝜆 ∈ N,

(cid:12)
(cid:12) Pr[iHyb(𝑏 )

ℓ,2 (A) = 1] − Pr[iHyb(𝑏 )

ℓ,1 (A) = 1](cid:12)

(cid:12) = negl(𝜆).

To prove Lemma 5.12, we will define another sequence of intermediate hybrids that iterates over each user identifier
gid𝑗 ∈ GSℓ registered to slot ℓ of the challenge ciphertext. We defer this to Section 5.2.4.

Lemma 5.13. For all ℓ ∈ [𝐿], all efficient and admissible adversaries A, and all 𝑏 ∈ {0, 1}, there exists a negligible
function negl(·) such that for all 𝜆 ∈ N,

(cid:12)
(cid:12) Pr[iHyb(𝑏 )

ℓ,3 (A) = 1] − Pr[iHyb(𝑏 )
ℓ,3 (A) and iHyb(𝑏 )

ℓ,2 (A) = 1](cid:12)

(cid:12) = negl(𝜆).

Proof. We show that the distributions iHyb(𝑏 )
will rely on the additional G2,4 randomization introduced in iHyb(𝑏 )
the two experiments is the distribution of component 𝐵ℓ in the G2 subgroup:

ℓ,2 (A) are statistically indistinguishable. This argument
ℓ,2 . By construction, the only difference between

𝐵ℓ = 𝑔𝛼
1
𝐵ℓ = 𝑔𝛼
1

𝐴𝛽
ℓ (𝑔3𝑔4)𝜏ℓ
𝐴𝛽
ℓ (𝑔2𝑔3𝑔4)𝜏ℓ

in iHyb(𝑏 )
ℓ,2
in iHyb(𝑏 )
ℓ,3

.

In both experiments, 𝐴ℓ = (𝑔1𝑔2𝑔3)𝑡ℓ . Suppose that 𝑡ℓ ≠ 0 mod 𝑝2. Since 𝑡ℓ
probability. Consider the following relabeling of the variables in iHyb(𝑏 )
ℓ,2 :

r← Z𝑁 , this holds with all but negligible

• Let 𝜎 (𝛽 ) ∈ Z𝑁 be the unique value where 𝜎 (𝛽 ) = 0 mod 𝑝1𝑝3𝑝4 and 𝜎 (𝛽 ) = (𝑡ℓ ) −1𝜏ℓ mod 𝑝2. Suppose we write

𝛽 = 𝛽 ′ + 𝜎 (𝛽 ) where 𝛽 ′ r← Z𝑁 .

• Let 𝜎 (w) ∈ Z𝑛

𝑁 be the unique value where 𝜎 (w) = 0 mod 𝑝1𝑝3𝑝4 and 𝜎 (w) = −𝑠 · 𝜎 (𝛽 ) · v′ mod 𝑝2. For each

𝑗 ∈ [𝑃], let w𝑗 = w′

𝑗 + 𝜎 (w) where w′
𝑗

r← Z𝑛
𝑁 .

By construction, these substitutions preserve the distribution of 𝛽 and w1, . . . , w𝑃 in iHyb(𝑏 )
components in the adversary’s view with this variable substitution:

ℓ,2 . Consider the remaining

• Consider the components in the global public parameters. First, ℎ = 𝑔𝛽

1 = 𝑔𝛽 ′

1 . Next 𝐴𝑖 = (𝑔1𝑔3)𝑡𝑖 for all 𝑖 ≠ ℓ

and 𝐴ℓ = (𝑔1𝑔2𝑔3)𝑡ℓ . Consider the distribution of each 𝐵𝑖 :
𝐴𝛽
𝑖 (𝑔2𝑔3𝑔4)𝜏𝑖 = 𝑔𝛼
1

𝐴𝛽 ′
𝑖 (𝑔2𝑔3𝑔4)𝜏𝑖 .

– If 𝑖 < ℓ, then 𝐵𝑖 = 𝑔𝛼
1
– If 𝑖 = ℓ, then

𝐵ℓ = 𝑔𝛼
1

𝐴𝛽
ℓ (𝑔3𝑔4)𝜏ℓ = 𝑔𝛼

1

𝑔𝑡ℓ 𝛽
1

𝑔𝑡ℓ 𝛽
2

𝑔𝑡ℓ 𝛽
3

(𝑔3𝑔4)𝜏ℓ = 𝑔𝛼
1

𝑔𝑡ℓ 𝛽 ′
1

𝑔𝑡ℓ 𝛽 ′+𝜏ℓ
2

𝑔𝑡ℓ 𝛽 ′
3

(𝑔3𝑔4)𝜏ℓ = 𝑔𝛼
1

𝐴𝛽 ′
ℓ (𝑔2𝑔3𝑔4)𝜏ℓ ,

since 𝛽 = 𝛽 ′ mod 𝑝1𝑝3𝑝4 and 𝛽 = 𝛽 ′ + (𝑡ℓ ) −1𝜏ℓ mod 𝑝2.
3 = 𝑔𝛼

– If 𝑖 > ℓ, then 𝐵𝑖 = 𝑔𝛼
1

𝐴𝛽 ′
𝑖 (𝑔3𝑔4)𝜏𝑖 .

𝐴𝛽
𝑖 𝑔𝜏𝑖

1

The remaining components in the global public parameters gpp do not depend on 𝛽 or w1, . . . , w𝑃 , and are
thus unchanged.

• Next, when responding to key-generation queries, the challenger does not need to refer to the exponents 𝛽 or
w1, . . . , w𝑃 . Thus, the challenger’s responses to the key-generation queries are unaffected by this substitution.

34

• Finally, consider the components in the challenge ciphertext. The components 𝐶1, 𝐶2, 𝐶4,aid for aid ∈ 𝑆enc are
constructed without referring to the exponents 𝛽 or w1, . . . , w𝑃 . Thus, it suffices to consider the ciphertext
components 𝐶3,aid. For clarity, we will write

𝐶3,aid = (𝑔1𝑔2)𝑠𝛽mT

aidv′

(𝑔2𝑔4)mT

aidw𝑗

aid · 𝐶 ′

3,aid

.

where 𝐶 ′
Then, we have

3,aid represents the remaining components that can be constructed without referring to 𝛽, w1, . . . , w𝑃 .

𝐶3,aid = (𝑔1𝑔2)𝑠𝛽mT

aidv′

= 𝑔

= 𝑔

aidv′

aidv′

𝑠𝛽mT
1
𝑠𝛽 ′mT
1
𝑠𝛽 ′mT
1

𝑠𝛽mT
𝑔
2
𝑠 (𝛽 ′+𝜎 (𝛽 ) )mT
𝑔
2
𝑠𝛽 ′mT
𝑔
2
aidv′

aidv′+mT

aidv′

= 𝑔
= (𝑔1𝑔2)𝑠𝛽 ′mT

3,aid

(𝑔2𝑔4)mT
aidv′+mT
aidw𝑗

aidw𝑗

aid · 𝐶 ′
𝑔mT
4
aidv′+mT

aidw𝑗

(w′
𝑗

aid

aid

aid

· 𝐶 ′
3,aid
−𝑠𝜎 (𝛽 ) v′ )

aid

aidw′

𝑗

aid

aid

· 𝐶 ′

3,aid

aidw′

𝑗

𝑔mT

4
aid · 𝐶 ′

.

3,aid

(𝑔2𝑔4)mT

aidw′

𝑗

aidw′

𝑗

𝑔mT

4

aid

· 𝐶 ′

3,aid

using the fact that 𝜎 (w) = −𝑠𝜎 (𝛽 ) v′ mod 𝑝2 and 𝜎 (𝛽 ) = 𝜎 (w) = 0 mod 𝑝1𝑝4.

With this relabeling of variables, we have recovered the ciphertext distribution in iHyb(𝑏 )
w′
1

𝑃 ). Thus, the distributions iHyb(𝑏 )

ℓ,2 are statistically close.

ℓ,3 and iHyb(𝑏 )

, . . . , w′

ℓ,3 (with randomness 𝛽 ′,
□

Lemma 5.14. Suppose Assumption 3.4c holds with respect to CompGroupGen. Then for all ℓ ∈ [𝐿], all efficient
adversaries A, and all 𝑏 ∈ {0, 1}, there exists a negligible function negl(·) such that for all 𝜆 ∈ N,

(cid:12)
(cid:12) Pr[iHyb(𝑏 )

ℓ,4 (A) = 1] − Pr[iHyb(𝑏 )

ℓ,3 (A) = 1](cid:12)

(cid:12) = negl(𝜆).

Proof. This follows from a similar argument as the proof of Lemma 5.12.

□

Lemma 5.15. Suppose Assumption 3.4b holds with respect to CompGroupGen. Then, for all ℓ ∈ [𝐿], all efficient
adversaries A, and all 𝑏 ∈ {0, 1}, there exists a negligible function negl(·) such that for all 𝜆 ∈ N,

(cid:12)
(cid:12) Pr[iHyb(𝑏 )

ℓ,5 (A) = 1] − Pr[iHyb(𝑏 )

ℓ,4 (A) = 1](cid:12)

(cid:12) = negl(𝜆).

Proof. This follows from a similar argument as the proof of Lemma 5.11.

Lemma 5.16. For all ℓ ∈ [𝐿], all adversaries A, all 𝑏 ∈ {0, 1}, and all 𝜆 ∈ N,

Pr[iHyb(𝑏 )

ℓ,6 (A) = 1] = Pr[Hyb(𝑏 )

2,ℓ (A) = 1].

Proof. This follows from a similar argument as the proof of Lemma 5.10.

Lemma 5.8 now follows by appealing to Lemmas 5.10 to 5.16.

□

□

□

5.2.4 Proof of Lemma 5.13 (GID Hybrids)
In this section, we give the proof of Lemma 5.13. To do so, we define a set of intermediate hybrids between iHyb(𝑏 )
ℓ,2 and
iHyb(𝑏 )
ℓ,3 (see Section 5.2.3), where we iterate over the user identifiers gid𝑗 ∈ GSℓ associated with slot ℓ of the challenge
ciphertext. At a high level, our argument proceeds by first introducing a random G2 subgroup component to 𝐻 (gid𝑗 ).
Then, we use the fact that gid𝑗 cannot be authorized on slot ℓ to show that this is statistically indistinguishable from
directly randomizing the challenge ciphertext component 𝐶3,aid for slots registered to gid𝑗 . We can then undo the
𝐻 (gid𝑗 ) randomization and proceed to the next user identifier. We now describe the intermediate hybrid experiments
we use. Each hybrid in this sequence is indexed by 𝑗 ∈ [𝑃].

35

• gHyb(𝑏,ℓ )
𝑗,0

for 𝑗 ∈ [𝑃]: Same as iHyb(𝑏 )

the challenger samples w𝑗

r← Z𝑛

𝑁 and sets

ℓ,1 , but for all 𝑗aid < 𝑗 (recall 𝑗aid ∈ [𝑃] is the index where gid𝑗aid

= gidℓ,aid),

𝐶3,aid = ((𝑔1𝑔2)𝑠 )𝛽mT

aidv′ −(cid:205)𝑖 ∈ [𝐿] 𝑟𝑖,aid · (𝑄aid)mT

aidw (𝑔2𝑔4)mT

aidw𝑗

aid 𝑔𝜂aid
4

.

• gHyb(𝑏,ℓ )
𝑗,1

: Same as gHyb(𝑏,ℓ )
𝑗,0

, except the challenger randomizes the G2,4 component of the hash key used to

compute 𝑄aid. Specifically, for each 𝑖 ∈ [𝑃], the challenger samples 𝜁ℓ,𝑖

r← Z𝑁 . Next it computes

(cid:174)𝑈 ′

ℓ = (𝑈 ′
ℓ,1

, . . . , 𝑈 ′

ℓ,𝑃 ) where 𝑈 ′

ℓ,𝑖 = 𝑈ℓ,𝑖 (𝑔2𝑔4)𝜁ℓ,𝑖 .

Then, when constructing the challenge ciphertext, the challenger computes

𝑄aid = 𝐻 ( (cid:174)𝑈 ′

ℓ , gidℓ,aid) ·

(cid:214)

𝑗 ∈ [𝐿]\{ℓ }

𝐻 ( (cid:174)𝑈 𝑗, gid𝑗,aid).

• gHyb(𝑏,ℓ )
𝑗,2

: Same as gHyb(𝑏,ℓ )
𝑗,1

challenger samples 𝜅 𝑗

r← Z𝑁 and for all aid where 𝑗aid = 𝑗, it sets

, but the challenger introduces a gid-specific blinding factor. Specifically, the

𝑄aid = 𝐻 ( (cid:174)𝑈 ′

ℓ , gidℓ,aid) · (𝑔2𝑔4)𝜅 𝑗 ·

(cid:214)

𝑗 ∈ [𝐿]\{ℓ }

𝐻 ( (cid:174)𝑈 𝑗, gid𝑗,aid).

• gHyb(𝑏,ℓ )
𝑗,3

: Same as gHyb(𝑏,ℓ )
𝑗,2

, but the challenger removes the hash key randomization from 𝑄aid. Specifically,

when preparing the challenge ciphertext, the challenger now computes

𝑄aid =

(cid:40)(cid:206)𝑗 ∈ [𝐿] 𝐻 ( (cid:174)𝑈 𝑗, gid𝑗,aid) · (𝑔2𝑔4)𝜅 𝑗
(cid:206)𝑗 ∈ [𝐿] 𝐻 ( (cid:174)𝑈 𝑗, gid𝑗,aid)

𝑗aid = 𝑗
𝑗aid ≠ 𝑗 .

• gHyb(𝑏,ℓ )
𝑗,4

: Same as gHyb(𝑏,ℓ )
𝑗,3
Specifically, the challenger samples w𝑗
follows:

, but the challenger introduces w𝑗

𝑁 in 𝐶3,aid for all aid where 𝑗aid = 𝑗.
𝑁 . Then, for all aid where 𝑗aid = 𝑗, the challenger defines 𝐶3,aid as

r← Z𝑛

r← Z𝑛

𝐶3,aid = ((𝑔1𝑔2)𝑠 )𝛽mT

aidv′ −(cid:205)𝑖 ∈ [𝐿] 𝑟𝑖,aid · (𝑄aid)mT

aidw (𝑔2𝑔4)mT

aidw𝑗

aid 𝑔𝜂aid
4

.

• gHyb(𝑏,ℓ )
𝑗,5

: Same as gHyb(𝑏,ℓ )
𝑗,4

challenger now sets

, but the challenger re-introduces the hash key randomization. Namely, the

𝑄aid =

(cid:40)𝐻 ( (cid:174)𝑈 ′
𝐻 ( (cid:174)𝑈 ′

ℓ , gidℓ,aid) · (cid:206)𝑗 ∈ [𝐿]\{ℓ } 𝐻 ( (cid:174)𝑈 𝑗, gid𝑗,aid) · (𝑔2𝑔4)𝜅 𝑗
ℓ , gidℓ,aid) · (cid:206)𝑗 ∈ [𝐿]\{ℓ } 𝐻 ( (cid:174)𝑈 𝑗, gid𝑗,aid)

𝑗aid = 𝑗
𝑗aid ≠ 𝑗

• gHyb(𝑏,ℓ )
𝑗,6

: Same as gHyb(𝑏,ℓ )
𝑗,5

, except the challenger removes the gid-specific blinding factor from 𝑄aid for all

aid where 𝑗aid = 𝑗. Specifically for all aid where 𝑗aid = 𝑗, the challenger sets

𝑄aid = 𝐻 ( (cid:174)𝑈 ′

ℓ , gidℓ,aid) ·

(cid:214)

𝑗 ∈ [𝐿]\{ℓ }

𝐻 ( (cid:174)𝑈 𝑗, gid𝑗,aid)

We now show that each pair of adjacent hybrids are indistinguishable.

Lemma 5.17. For all ℓ ∈ [𝐿], all adversaries A, all 𝑏 ∈ {0, 1}, and all 𝜆 ∈ N,

Pr[iHyb(𝑏 )

ℓ,1 (A) = 1] = Pr[gHyb(𝑏,ℓ )
1,0

(A) = 1].

36

Proof. Since there does not exist any indices 𝑗 ∈ [𝑃] where 𝑗 < 1, these two experiments are identical by definition. □

Lemma 5.18. Suppose Assumption 3.4c holds with respect to CompGroupGen. Then, for all ℓ ∈ [𝐿], all 𝑗 ∈ [𝑃], all
efficient adversaries A, and all 𝑏 ∈ {0, 1}, there exists a negligible function negl(·) such that for all 𝜆 ∈ N,

(cid:12)
(cid:12) Pr[gHyb(𝑏,ℓ )
𝑗,1

(A) = 1] − Pr[gHyb(𝑏,ℓ )
𝑗,0

(A) = 1](cid:12)

(cid:12) = negl(𝜆).

To prove Lemma 5.18, we will define another sequence of intermediate hybrid experiments to introduces the re-
randomization factors into the G2,4-subgroup of the hash key components. This step corresponds to the “delayed gid
programming” alluded to in Section 2. We give this hybrid sequence and analysis in Section 5.2.5.

Lemma 5.19. For all ℓ ∈ [𝐿], all 𝑗 ∈ [𝑃], all adversaries A, all 𝑏 ∈ {0, 1}, and all 𝜆 ∈ N,

Pr[gHyb(𝑏,ℓ )
𝑗,2

(A) = 1] = Pr[gHyb(𝑏,ℓ )
𝑗,1

(A) = 1].

Proof. We show that the distributions gHyb(𝑏,ℓ )
(A) and gHyb(𝑏,ℓ )
(A) are identically distributed. By construction,
𝑗,1
𝑗,2
the only difference between the two experiments is the additional (𝑔2𝑔4)𝜅 𝑗 blinding term in 𝑄aid in gHyb(𝑏,ℓ )
(A)
𝑗,2
whenever 𝑗aid = 𝑗. In the following, we will interpret each user identifier gid ∈ {0, 1}𝜆 with an integer in the range
[2𝜆]. Then, let Vℓ ∈ Z𝑃 ×𝑃

be the Vandermonde matrix associated with the elements GSℓ = {gid1

, . . . gid𝑃 }:

𝑁

Vℓ =

gid1
gid2
...
gid𝑃

gid2
1
gid2
2
...
gid2
𝑃

· · ·
· · ·
. . .
· · ·

1


1


...



1



gid𝑃 −1
1
gid𝑃 −1
2
...
gid𝑃 −1
𝑃











∈ Z𝑃 ×𝑃
𝑁 .

, . . . , gid𝑃 are unique and moreover, gid𝑖 ≤ 2𝜆 < 𝑝𝑘 for all 𝑘 ∈ {1, 2, 3, 4}, we conclude that gid𝑖 ≠ 0 mod 𝑝𝑘
ℓ,𝑖 denote

Since gid1
for all 𝑘. Correspondingly, det(Vℓ ) = (cid:206)𝑖≠𝑗 (gid𝑖 − gid𝑗 ) ≠ 0 mod 𝑝𝑘 . In this case, Vℓ is invertible. Now, let vT
the 𝑖th row of Vℓ . Then, for any vector u = [𝑢1, . . . , 𝑢𝑃 ] T, we have

𝑔vT

ℓ,𝑖 u = 𝐻 ( (cid:174)𝑈 , gid𝑖 ) where (cid:174)𝑈 = (𝑔𝑢1, . . . , 𝑔𝑢𝑃 ).

Consider now the following relabeling of the variables in gHyb(𝑏,ℓ )
𝑗,1

:

• Let 𝝈 (𝜻 ℓ ) = (𝜎 (𝜁ℓ,1 ), . . . , 𝜎 (𝜁ℓ,𝑃 ) ) ∈ Z𝑃

𝑁 be the unique vector where 𝝈 (𝜻 ℓ ) = 0 mod 𝑝1𝑝3 and

𝜎 (𝜻 ℓ ) = 𝜅 𝑗 V−1

ℓ e𝑗 mod 𝑝2𝑝4,

where e𝑗 is the 𝑗 th standard basis vector.

• Now, for 𝑖 ∈ [𝑃], let 𝜻 ℓ = 𝜻 ′

ℓ + 𝝈 (𝜻 ℓ ) where 𝜻 ′
ℓ

r← Z𝑃
𝑁 .

Observe that the distribution of 𝜻 = [𝜁ℓ,1, . . . , 𝜁ℓ,𝑃 ] T remains uniform over Z𝑃
components in gHyb(𝑏,ℓ )
so this is the only component whose definition changes. Let uℓ = [𝑢ℓ,1, . . . , 𝑢ℓ,𝑃 ] T. Then, under this substitution,

𝑁 . Consider the distribution of the
𝑗,1 under this substitution. By design, the exponents 𝜁ℓ,𝑖 only appears in the definition of 𝑄aid,

𝑄aid = 𝐻 ( (cid:174)𝑈 ′

ℓ , gidℓ,aid) ·

𝐻 ( (cid:174)𝑈 𝑗, gid𝑗,aid)

(cid:214)

= (𝑔1𝑔4)vT

ℓ,𝑗

aid

𝑗≠ℓ
uℓ (𝑔2𝑔4)vT

ℓ,𝑗

(cid:214)

𝜻 ℓ ·

aid

𝐻 ( (cid:174)𝑈 𝑗, gid𝑗,aid)

= (𝑔1𝑔4)vT

ℓ,𝑗

aid

uℓ (𝑔2𝑔4)vT

ℓ,𝑗

aid

𝑗≠ℓ
ℓ +𝜅 𝑗 V−1

(𝜻 ′

ℓ e𝑗 ) ·

(cid:214)

𝑗≠ℓ

𝐻 ( (cid:174)𝑈 𝑗, gid𝑗,aid)

37

Now,

𝜅 𝑗 vT

ℓ,𝑗aid

V−1

ℓ e𝑗 = 𝜅 𝑗 eT

𝑗aid

e𝑗 =

(cid:40)𝜅 𝑗
0

𝑗aid = 𝑗
otherwise.

.

We conclude that for all aid where 𝑗aid = 𝑗,

𝑄aid = (𝑔1𝑔4)vT

ℓ,𝑗

aid

uℓ (𝑔2𝑔4)vT

ℓ,𝑗

aid

𝜻 ′
ℓ +𝜅 𝑗 ·

(cid:214)

= 𝐻 ( (cid:174)𝑈 ′

ℓ , gidℓ,aid) · (𝑔2𝑔4)𝜅 𝑗 ·

(cid:214)

𝑗≠ℓ

𝐻 ( (cid:174)𝑈 𝑗, gid𝑗,aid)

𝑗≠ℓ
𝐻 ( (cid:174)𝑈 𝑗, gid𝑗,aid),

where (cid:174)𝑈 ′

ℓ = (𝑈 ′
ℓ,1

, . . . , 𝑈 ′

ℓ,𝑃 ) and 𝑈 ′

ℓ,𝑖 = (𝑔1𝑔4)𝑢ℓ,𝑖 (𝑔2𝑔4)𝜁 ′

ℓ,𝑖 = 𝑈ℓ,𝑖 (𝑔2𝑔4)𝜁 ′

ℓ,𝑖 . For aid where 𝑗aid ≠ 𝑗, we have

𝑄aid = (𝑔1𝑔4)vT

ℓ,𝑗

aid

uℓ (𝑔2𝑔4)vT

ℓ,𝑗

aid

𝜻 ′
ℓ ·

(cid:214)

𝑗≠ℓ

𝐻 ( (cid:174)𝑈 𝑗, gid𝑗,aid)

= 𝐻 ( (cid:174)𝑈 ′

ℓ , gidℓ,aid) ·

(cid:214)

𝑗≠ℓ

𝐻 ( (cid:174)𝑈 𝑗, gid𝑗,aid)

This precisely coincides with the distribution of 𝑄aid in gHyb(𝑏,ℓ )
gHyb(𝑏,ℓ )
𝑗,1

and gHyb(𝑏,ℓ )
𝑗,2

are identical.

ℓ,2 with randomness 𝜻 ′

ℓ . Thus, the distributions
□

Lemma 5.20. Suppose Assumption 3.4c holds with respect to CompGroupGen. Then for all ℓ ∈ [𝐿], all 𝑗 ∈ [𝑃], all
efficient adversaries A, and all 𝑏 ∈ {0, 1}, there exists a negligible function negl(·) such that for all 𝜆 ∈ N,

(cid:12)
(cid:12) Pr[gHyb(𝑏,ℓ )
𝑗,3

(A) = 1] − Pr[gHyb(𝑏,ℓ )
𝑗,2

(A) = 1](cid:12)

(cid:12) = negl(𝜆).

Proof. This follows from a similar argument as the proof of Lemma 5.18. Note that the additional (𝑔2𝑔4)𝜁ℓ,𝑖 introduced
in gHyb(𝑏,ℓ )
□
𝑗,2

(A) can be simulated using the component (𝑔2𝑔4)𝑠24 given out in Assumption 3.4c.

Lemma 5.21. For all ℓ ∈ [𝐿], all 𝑗 ∈ [𝑃], all admissible adversaries A, and all 𝑏 ∈ {0, 1}, there exists a negligible
function negl(·) such that for all 𝜆 ∈ N,

(cid:12)
(cid:12) Pr[gHyb(𝑏,ℓ )
𝑗,4

(A) = 1] − Pr[gHyb(𝑏,ℓ )
𝑗,3

(A) = 1](cid:12)

(cid:12) = negl(𝜆).

(A) and gHyb(𝑏,ℓ )
𝑗,4

Proof. We show that the distributions gHyb(𝑏,ℓ )
(A) are statistically indistinguishable. By construc-
𝑗,3
tion, the only difference between the two experiments is the addition of a (𝑔2𝑔4)mT
aidw𝑗 blinding term in the ciphertext
components 𝐶3,aid where 𝑗aid = 𝑗. We show that these two distributions are identical conditioned on 𝑠, 𝜅 𝑗 ≠ 0 mod 𝑝2.
r← Z𝑁 , we conclude that the two experiments are statistically
Since the challenger in both experiments samples 𝑠, 𝜅 𝑗
indistinguishable. Formally, consider the following relabeling of the elements in gHyb(𝑏,ℓ )
(A) (where we assume
𝑗,3
𝑠, 𝜅 𝑗 ≠ 0 mod 𝑝2):

• Let 𝜎 (w) ∈ Z𝑛

𝑁 be the unique value where 𝜎 (w) = 0 mod 𝑝1𝑝3𝑝4 and 𝜎 (w) = (𝜅 𝑗 ) −1 · (w𝑗 − 𝑤1 · w∗) mod 𝑝2. Let
1 = 0 and

𝑤1 ∈ Z𝑁 be the first component of w𝑗 . Suppose we write w = w′ + 𝜎 (w) for some w′ r← Z𝑛
w𝑗

𝑁 where w′

r← Z𝑛
𝑁 .

• Let ASℓ,𝑗 ⊆ 𝑆enc be the set of attributes aid ∈ 𝑆enc associated with the challenge ciphertext where gidℓ,aid = gid𝑗 ,
and let Nℓ be the set of attributes aid where where slot (ℓ, aid) is not in the corruption set C: namely, Nℓ =
{aid | (ℓ, aid) ∉ C}.

• For aid ∈ ASℓ,𝑗 , let 𝜎 (𝜂aid ) ∈ Z𝑁 be the unique value where 𝜎 (𝜂aid ) = 0 mod 𝑝1𝑝2𝑝3 and 𝜎 (𝜂aid ) = mT

aidw𝑗 mod 𝑝4.

Suppose we write 𝜂aid = 𝜂′
aid

+ 𝜎 (𝜂aid ) .

38

• For aid ∈ Nℓ ∩ ASℓ,𝑗 , let 𝜎 (𝑟ℓ,aid ) ∈ Z𝑁 be the unique value where 𝜎 (𝑟ℓ,aid ) = 0 mod 𝑝1𝑝3𝑝4 and 𝜎 (𝑟ℓ,aid ) =

−𝑠 −1 · mT

𝑤1 · w∗ mod 𝑝2. Suppose we write 𝑟ℓ,aid = 𝑟 ′

aid

+ 𝜎 (𝑟ℓ,aid ) .

ℓ,aid

By construction, observe that these substitutions preserve the distribution of w and 𝑟ℓ,aid in gHyb(𝑏,ℓ )
(note that the
𝑗,1
first coefficient of 𝜎 (w) is 0, so 𝑤1 · 𝑤 ∗ has the same first coefficient as w𝑗 ). Consider now the distribution of the
𝐶3,aid terms in gHyb(𝑏,ℓ )
𝑗,3 under this relabeling (note that this relabeling only affects the terms 𝐶3,aid in the challenge
ciphertext):

• For aid ∉ ASℓ,𝑗 , recall that

𝑄aid =

(cid:214)

𝑖 ∈ [𝐿]

𝐻 ( (cid:174)𝑈𝑖, gid𝑖,aid).

(5.6)

For all 𝑖 ∈ [𝐿] and 𝑗 ∈ [𝑃], 𝑈𝑖,𝑗 ∈ G1,4, This means 𝑄aid ∈ G1,4. Thus,

aidw

𝑄 mT
aid

aidw′+𝜎 (w)

= 𝑄 mT

aid

= 𝑄 mT

aidw′

aid

.

Finally, the distributions of 𝜂aid and 𝑟aid are unchanged for aid ∉ ASℓ,𝑗 , so we conclude that the distributions
are identical in this case.

• Suppose aid ∈ ASℓ,𝑗 ∩ Nℓ . For these attributes, we use the fact that the only component that depends on
𝑟ℓ,aid mod 𝑝2 is the challenge ciphertext component 𝐶3,aid. In this case, the term 𝑟ℓ,aid mod 𝑝2 present in ˆ𝑇 −𝑠
aid
serves as fresh randomness in the G2 subgroup to blind the value of w. First, we have

𝑄aid =

(cid:214)

𝑖 ∈ [𝐿]

𝐻 ( (cid:174)𝑈𝑖, gid𝑖,aid) · (𝑔2𝑔4)𝜅 𝑗 .

Thus, using the fact that 𝑈𝑖,𝑗 ∈ G1,4 and the fact that w = w′ + 𝜎 (w) , we have

aidw

𝑄 mT
aid

= 𝑄 mT

aid

aid

(w′+𝜎 (w) )

(cid:214)

= (cid:169)
(cid:173)
𝑖 ∈ [𝐿]
(cid:171)

mT
aid

(w′+𝜎 (w) )

𝐻 ( (cid:174)𝑈𝑖, gid𝑖,aid) · (𝑔2𝑔4)𝜅 𝑗 (cid:170)
(cid:174)
(cid:172)

= (𝑔2𝑔4)𝜅 𝑗 mT

aid

(cid:214)

(w′+𝜎 (w) ) · (cid:169)
(cid:173)
𝑖 ∈ [𝐿]
(cid:171)

𝐻 ( (cid:174)𝑈𝑖, gid𝑖,aid)(cid:170)
(cid:174)
(cid:172)

mT
aid

(w′+𝜎 (w) )

= (𝑔2𝑔4)mT

aid

𝜅 𝑗 w′

(𝑔2𝑔4)mT

aid

𝜅 𝑗 𝜎 (w)

(cid:214)

· (cid:169)
(cid:173)
𝑖 ∈ [𝐿]
(cid:171)

𝐻 ( (cid:174)𝑈𝑖, gid𝑖,aid)(cid:170)
(cid:174)
(cid:172)
mT

aidw′

= (𝑔2𝑔4)mT

aid

𝜅 𝑗 w′𝑔mT
2

aid

(w𝑗 −𝑤1w∗ )

(w𝑗 −𝑤1w∗ )

= 𝑔mT

aid

2

· (𝑄aid)mT

aidw′ .

(cid:214)

· (cid:169)
(cid:173)
𝑖 ∈ [𝐿]
(cid:171)

𝐻 ( (cid:174)𝑈𝑖, gid𝑖,aid)(cid:170)
(cid:174)
(cid:172)

mT

aidw′

(5.7)

Next, using the fact that 𝑟ℓ,aid = 𝑟 ′

ℓ,aid

+ 𝜎 (𝑟ℓ,aid ) , we have

((𝑔1𝑔2)𝑠 ) −𝑟ℓ,aid = ((𝑔1𝑔2)𝑠 ) −𝑟 ′
= ((𝑔1𝑔2)𝑠 ) −𝑟 ′

−𝜎 (𝑟ℓ,aid )

ℓ,aid

ℓ,aid𝑔mT
2

aid

𝑤1 ·w∗

.

Finally, substituting 𝜂aid = 𝜂′
aid

+ 𝜎 (𝜂aid ) yields

𝑔𝜂aid
4 = 𝑔

4

𝜂′

aid

+𝜎𝜂

aid

39

= 𝑔

𝜂′

aid

4

aidw𝑗

𝑔mT
4

.

(5.8)

(5.9)

Consider now the value of 𝐶3,aid with this setting of variables. Using Eqs. (5.7) to (5.9), we now have

𝐶3,aid = ((𝑔1𝑔2)𝑠 )𝛽mT
= ((𝑔1𝑔2)𝑠 )𝛽mT
= ((𝑔1𝑔2)𝑠 )𝛽mT

aidv′ −𝑟ℓ,aid −(cid:205)𝑖≠ℓ 𝑟𝑖,aid · (𝑄aid)mT
𝑤1w∗
−(cid:205)𝑖≠ℓ 𝑟𝑖,aid𝑔mT
aidv′ −𝑟 ′
2
−(cid:205)𝑖≠ℓ 𝑟𝑖,aid · (𝑄aid)mT

aidv′ −𝑟 ′

ℓ,aid

ℓ,aid

aid

aidw · 𝑔𝜂aid

4

· (𝑄aid)mT
𝜂′
aidw′
· 𝑔

aid

aid

aidw′ 𝑔mT
2
· (𝑔2𝑔4)mT

4

aidw𝑗 .

(w𝑗 −𝑤1w∗ )

· 𝑔

𝜂′

aid

4

aidw𝑗

𝑔mT
4

This is the ciphertext distribution in gHyb(𝑏,ℓ )

𝑗,4 with randomness w′, 𝜂aid, 𝑟 ′

ℓ,aid.

• Suppose aid ∈ ASℓ,𝑗 ∩ Nℓ . In this case, the adversary knows the randomness 𝑟ℓ,aid, so we rely on the linear
secret sharing scheme. Specifically, since the adversary’s set of attributes do not satisfy the challenge policy,
there exists a vector w∗ such that w∗ has first coefficient 1 and is orthogonal to maid for rows corresponding to
these attributes. Similar to the previous case, we again use Eqs. (5.7) and (5.9) to rewrite 𝐶3,aid:
aidv′ −(cid:205)𝑖 ∈ [𝐿] 𝑟𝑖,aid · (𝑄aid)mT
aidv−(cid:205)𝑖 ∈ [𝐿] 𝑟𝑖,aid · (𝑄aid)mT
aidv′ −(cid:205)𝑖 ∈ [𝐿] 𝑟𝑖,aid · (𝑄aid)mT
aidv′ −(cid:205)𝑖 ∈ [𝐿] 𝑟𝑖,aid · (𝑄aid)mT

𝐶3,aid = ((𝑔1𝑔2)𝑠 )𝛽mT
= ((𝑔1𝑔2)𝑠 )𝛽mT
= ((𝑔1𝑔2)𝑠 )𝛽mT
= ((𝑔1𝑔2)𝑠 )𝛽mT

aidw′ 𝑔mT
2
𝜂′
· 𝑔

· 𝑔
(w𝑗 −𝑤1w∗ )

4
aidw′+𝜎 (w)

· (𝑔2𝑔4)mT

· 𝑔
aidw𝑗 𝑔−mT
2

aidw · 𝑔𝜂aid

𝑔mT
4

aidw′

𝑤1w∗

aidw𝑗

+𝜎 (𝜂

aid )

𝜂′

𝜂′

aid

aid

aid

aid

aid

4

4

4

.

By definition of w∗, we have mT

aidw∗ = 0 for aid ∈ ASℓ,𝑗 ∩ Nℓ . This means
aidv′ −(cid:205)𝑖 ∈ [𝐿] 𝑟𝑖,aid · (𝑄aid)mT

aidw′

· 𝑔

𝜂′

aid

𝐶3,aid = ((𝑔1𝑔2)𝑠 )𝛽mT

· (𝑔2𝑔4)mT

aidw𝑗 .

4

Once again, we have recovered the ciphertext distribution in gHyb(𝑏,ℓ )

𝑗,4 with randomness w′, 𝜂aid, 𝑟 ′

ℓ,aid.

In all three cases, we conclude that with this relabeling of variables, we recover the ciphertext distribution in gHyb(𝑏,ℓ )
𝑗,4
□
(with randomness w′, 𝜂aid, 𝑟 ′
Lemma 5.22. Suppose Assumption 3.4c holds with respect to CompGroupGen. Then for all ℓ ∈ [𝐿], all 𝑗 ∈ [𝑃], all
efficient adversaries A, and all 𝑏 ∈ {0, 1}, there exists a negligible function negl(·) such that for all 𝜆 ∈ N,

ℓ,aid). Thus, the distributions gHyb(𝑏,ℓ )
𝑗,3

and gHyb(𝑏,ℓ )
𝑗,4

are statistically close.

(cid:12)
(cid:12) Pr[gHyb(𝑏,ℓ )
𝑗,5
Proof. This follows from a similar argument as the proof of Lemma 5.18.

(A) = 1] − Pr[gHyb(𝑏,ℓ )
𝑗,4

(A) = 1](cid:12)

(cid:12) = negl(𝜆).

□

Lemma 5.23. For all ℓ ∈ [𝐿], all 𝑗 ∈ [𝑃], all adversaries A, and all 𝑏 ∈ {0, 1}, there exists a negligible function negl(·)
such that for all 𝜆 ∈ N,

(cid:12)
(cid:12) Pr[gHyb(𝑏,ℓ )
𝑗,6
Proof. This follows from a similar argument as the proof of Lemma 5.19.

(A) = 1] − Pr[gHyb(𝑏,ℓ )
𝑗,5

(A) = 1](cid:12)

(cid:12) = negl(𝜆).

□

Lemma 5.24. Suppose Assumption 3.4c holds with respect to CompGroupGen. Then for all ℓ ∈ [𝐿], all 𝑗 ∈ [𝑃], all
efficient adversaries A, and all 𝑏 ∈ {0, 1}, there exists a negligible function negl(·) such that for all 𝜆 ∈ N,
𝑗+1,0(A) = 1] − Pr[gHyb(𝑏,ℓ )
𝑗,6

(cid:12)
(cid:12) Pr[gHyb(𝑏,ℓ )
Proof. This follows from a similar argument as the proof of Lemma 5.18.

(cid:12) = negl(𝜆).

(A) = 1](cid:12)

□

Lemma 5.25. For all ℓ ∈ [𝐿], all 𝑗 ∈ [𝑃], all adversaries A, and all 𝑏 ∈ {0, 1}, for all 𝜆 ∈ N,

ℓ,2 (A) = 1] = Pr[gHyb(𝑏,ℓ )
𝑃 +1,0
Proof. Since 𝑃 + 1 > 𝑃, all of the user identifiers gid registered to slot ℓ (i.e., the elements of GSℓ ) have a gid-specific
□
blinding component. Thus these hybrids are identical experiments.

Pr[iHyb(𝑏 )

(A) = 1].

Lemma 5.12 now follows from Lemmas 5.17 to 5.25 and a hybrid argument.

□

40

5.2.5 Proof of Lemma 5.18 (Delayed gid Programming)
In this section, we give the proof of Lemma 5.18. The goal in this sequence of hybrids is to introduce fresh G2,4
randomness into the hash key 𝑈ℓ that only appears for a single user identifier gidℓ,aid. To do so, we first introduce
randomization in the G2,4 subgroup to the hash key in the public parameters. Then, we rely on the additional
randomness together with the randomness in the challenge ciphertext component 𝐶3,aid to re-randomize the G2,4
component of 𝐻 (gidℓ,aid). We then remove the G2,4 re-randomization from the public parameters, leaving only the
fresh statistical re-randomization in 𝐶3,aid. This is the “delayed gid programming” technique described in Section 2.
We now define the intermediate hybrid experiments between gHyb(𝑏,ℓ )
, where we iterate over the
𝑗,0
identifiers gid𝑗 ∈ GSℓ . Our hybrid sequence is additionally indexed by 𝑖∗ ∈ [𝑃].

and gHyb(𝑏,ℓ )
𝑗,1

• kHyb(𝑏,ℓ,𝑗 )

𝑖∗,0

for 𝑖∗ ∈ [𝑃]: Same as gHyb(𝑏,ℓ )
𝑗,0

in the first 𝑖∗ − 1 components of (cid:174)𝑈 ′

, but the challenger introduces fresh randomness in the G2,4 subgroup
r← Z𝑁 and sets

ℓ . Specifically, after sampling 𝑈𝑖,𝑎 the challenger samples 𝜁ℓ,𝑎

𝑈 ′

ℓ,𝑎 =

(cid:40)𝑈ℓ,𝑎 (𝑔2𝑔4)𝜁ℓ,𝑎
𝑈ℓ,𝑎

𝑎 < 𝑖∗
𝑎 ≥ 𝑖∗,

The challenger sets

(cid:174)𝑈 ′

ℓ = (𝑈 ′
ℓ,1

, . . . , 𝑈 ′

ℓ,𝑃 ) where 𝑈 ′

ℓ,𝑖 = 𝑈ℓ,𝑖 (𝑔2𝑔4)𝜁ℓ,𝑖 .

When constructing 𝑄aid, the challenger now sets

𝑄aid = 𝐻 ( (cid:174)𝑈 ′

ℓ , gidℓ,aid) ·

(cid:214)

𝑗 ∈ [𝐿]\{ℓ }

𝐻 ( (cid:174)𝑈 𝑗, gid𝑗,aid).

• kHyb(𝑏,ℓ,𝑗 )

𝑖∗,1
(𝑔1𝑔2𝑔4)𝑢ℓ,𝑖∗ .

: Same as kHyb(𝑏,ℓ,𝑗 )

𝑖∗,0

, except the challenger introduces a G2 component to 𝑈ℓ,𝑖∗: namely, 𝑈ℓ,𝑖∗ =

• kHyb(𝑏,ℓ,𝑗 )

: Same as kHyb(𝑏,ℓ,𝑗 )

𝑖∗,1

𝑖∗,2

, except the challenger randomizes the G2,4 component of 𝑈 ′

ℓ,𝑖∗: specifically, the

challenger samples 𝜁ℓ,𝑖∗

r← Z𝑁 and sets 𝑈 ′

ℓ,𝑖∗ = 𝑈ℓ,𝑖∗ (𝑔2𝑔4)𝜁ℓ,𝑖∗ .

We now show that each pair of adjacent hybrids are indistinguishable.

Lemma 5.26. For all ℓ ∈ [𝐿], 𝑗 ∈ [𝑃], all adversaries A, all 𝑏 ∈ {0, 1}, and all 𝜆 ∈ N,

Pr[kHyb(𝑏,ℓ,𝑗 )

1,0

(A) = 1] = Pr[gHyb(𝑏,ℓ )
𝑗,0

(A) = 1]

Proof. By construction, the definition of (cid:174)𝑈 ′
two experiments are identically distributed.

ℓ in gHyb(𝑏,ℓ )
𝑗,0

is identical to (cid:174)𝑈ℓ in kHyb(𝑏,ℓ,𝑗 )

1,0

. Thus, the output of these
□

Lemma 5.27. Suppose Assumption 3.4c holds with respect to CompGroupGen. Then for all ℓ ∈ [𝐿], all 𝑗, 𝑖∗ ∈ [𝑃], all
efficient adversaries A, and all 𝑏 ∈ {0, 1}, there exists a negligible function negl(·) such that for all 𝜆 ∈ N,

(cid:12)
(cid:12) Pr[kHyb(𝑏,ℓ,𝑗 )

𝑖∗,1

(A) = 1] − Pr[kHyb(𝑏,ℓ,𝑗 )

𝑖∗,0

(A) = 1](cid:12)

(cid:12) = negl(𝜆).

Proof. Suppose there exists an efficient adversary A that can distinguish these two experiments with non-negligible
advantage 𝜀. We use A to construct an adversary B that breaks Assumption 3.4c with nonnegligible advantage:

1. At the beginning of the game, algorithm B receives a challenge (G, 𝑔1, 𝑔3, 𝑔4, 𝑋, 𝑌,𝑇 ) where G = (G, G𝑇 , 𝑁 , 𝑔, 𝑒),
𝑔1 ∈ G1, 𝑔3 ∈ G3, 𝑔4 ∈ G4, 𝑋 = (𝑔1𝑔2)𝑠12 , 𝑌 = (𝑔2𝑔4)𝑠24 for some 𝑠12, 𝑠24
r← Z𝑁 , and either 𝑇 = (𝑔1𝑔4)𝑟 or
𝑇 = (𝑔1𝑔2𝑔4)𝑟 for some 𝑟 r← Z𝑁 . The components that depend on the challenge elements 𝑋, 𝑌,𝑇 are colored
for clarity.

2. Algorithm B starts running algorithm A and receives the slot bound 1𝐿 as well as the authority bound 1𝑃 .

41

3. Algorithm B samples 𝛼, 𝛽 r← Z𝑁 . It sets 𝑍 = 𝑒 (𝑔1, 𝑔1)𝛼 , and ℎ = 𝑔𝛽
1 .
4. For each slot 𝑖 ∈ [𝐿], 𝑎 ∈ [𝑃], and 𝑗 ≠ 𝑖 ∈ [𝐿], algorithm B samples 𝑡𝑖, 𝜏𝑖, 𝑢𝑖,𝑎, 𝛾 𝑗,𝑖,𝑎

of 𝑢ℓ,𝑖∗, which algorithm B does not sample).

r← Z𝑁 (with the exception

• For 𝑖 < ℓ, algorithm B sets

𝐴𝑖 = (𝑔1𝑔3)𝑡𝑖

,

𝐵𝑖 = 𝑔𝛼
1

𝐴𝛽
𝑖 𝑌 𝜏𝑖𝑔𝜏𝑖

3

,

(cid:174)𝑈𝑖 = (𝑈𝑖,1, . . . , 𝑈𝑖,𝑃 ) where 𝑈𝑖,𝑎 = (𝑔1𝑔4)𝑢𝑖,𝑎 .

• For 𝑖 = ℓ, algorithm B sets

𝐴ℓ = (𝑋𝑔3)𝑡𝑖

,

Additionally, for 𝑖′ ≠ 𝑖∗ ∈ [𝑃], algorithm B samples 𝑢ℓ,𝑖′
sets 𝑈ℓ,𝑖∗ = 𝑇 .

𝐴𝛽
ℓ (𝑔3𝑔4)𝜏ℓ .

𝐵ℓ = 𝑔𝛼
1
r← Z𝑁 , and sets 𝑈ℓ,𝑖′ = (𝑔1𝑔4)𝑢ℓ,𝑖′ . Algorithm B

• For 𝑖 > ℓ, algorithm B sets

𝐴𝑖 = (𝑔1𝑔3)𝑡𝑖

,

𝐵𝑖 = 𝑔𝛼
1

𝐴𝛽
𝑖 (𝑔3𝑔4)𝜏𝑖

,

(cid:174)𝑈𝑖 = (𝑈𝑖,1, . . . , 𝑈𝑖,𝑃 ) where 𝑈𝑖,𝑎 = (𝑔1𝑔4)𝑢𝑖,𝑎 .

5. For 𝑗 ≠ ℓ ∈ [𝐿], algorithm B computes the hash-function cross terms as follows:

(cid:174)𝐽𝑗,ℓ = (𝐽𝑗,ℓ,1, . . . , 𝐽𝑗,ℓ,𝑃 ) where 𝐽𝑗,ℓ,𝑎 = 𝐴𝑢 𝑗,𝑎

ℓ

(𝑔3𝑔4)𝛾ℓ,𝑗,𝑎

For all 𝑖 ∈ [𝐿] \ {ℓ } and all 𝑗 ≠ 𝑖, it sets the hash-function cross terms as follows:

(cid:174)𝐽𝑗,𝑖 = (𝐽𝑗,𝑖,1, . . . , 𝐽𝑗,𝑖,𝑃 ) where 𝐽𝑗,𝑖,𝑎 = 𝑈 𝑡𝑖

𝑗,𝑎 (𝑔3𝑔4)𝛾 𝑗,𝑖,𝑎 .

Algorithm B gives the global parameters

(cid:16)

gpp =

G , 𝑍 , 𝑔 , ℎ , {(𝐴𝑖, 𝐵𝑖, (cid:174)𝑈𝑖 }𝑖 ∈ [𝐿], { (cid:174)𝐽𝑗,𝑖 } 𝑗≠𝑖 ∈ [𝐿]

(cid:17)

to the adversary A. It also initializes a counter ctr ← 0 and an (empty) dictionary D to keep track of the
key-generation queries.

6. In the query phase, algorithm B responds to the adversary’s queries as in kHyb(𝑏,ℓ,𝑗 )

. Namely,
when algorithm A makes a key-generation query on a slot 𝑖, algorithm B increments the counter ctr = ctr + 1
for 𝑗 ≠ 𝑖. The challenger sets the public
and samples 𝑟𝑖
key to be pkctr = (𝑇𝑖, {𝑉𝑗,𝑖 } 𝑗≠𝑖 ∈ [𝐿]) and responds with (ctr, pkctr). It defines skctr = 𝑟𝑖 and adds the mapping
ctr ↦→ (𝑖, pkctr
, skctr) to the dictionary D. If the adversary A makes a corruption query on an index 1 ≤ ctr′ ≤ ctr,
the challenger looks up the entry (𝑖′, pk′, sk′) = D[ctr′] and replies to A with sk′.

r← Z𝑁 . It then computes 𝑇𝑖 = 𝑔𝑟𝑖

1 , and 𝑉𝑗,𝑖 = 𝐴𝑟𝑖

and kHyb(𝑏,ℓ,𝑗 )

𝑖∗,0

𝑖∗,1

𝑗

7. In the challenge phase, after A specifies a set of authorities 𝑆enc ⊆ AU, an associated challenge policy
1 ∈ G𝑇 . In addition, for each each
and 𝜌 : 𝑆enc → [𝑃 ′], and two messages 𝜇∗
0
, pk∗
𝑖,aid). Algorithm B sets up the

𝜑 ∗ = (M, 𝜌) where M ∈ Z𝑃 ′ ×𝑛
, 𝜇∗
slot 𝑖 ∈ [𝐿] and attribute aid ∈ 𝑆enc, it also specifies a tuple (𝑐𝑖,aid, gid𝑖,aid
public keys pk𝑖,aid as in kHyb(𝑏,ℓ,𝑗 )

, kHyb(𝑏,ℓ,𝑗 )

𝑁

:

𝑖∗,0

𝑖∗,1

• If 𝑐𝑖,aid ∈ {1, . . . , ctr}, the challenger looks up the entry D[𝑐𝑖,aid] = (𝑖′, pk′, sk′). If 𝑖 = 𝑖′, the challenger

sets pk𝑖,aid = pk′ and 𝑟𝑖,aid = sk′. Otherwise, the challenger aborts with output 0.

• If 𝑐𝑖,aid = (⊥, 𝑟𝑖,aid), then the challenger checks that pk∗
aborts with output 0. Otherwise, it sets pk𝑖,aid = pk∗
𝑖,aid.

𝑖,aid = KeyGen(gpp, 𝑖; 𝑟𝑖,aid). If not, the challenger

Finally, for each index 𝑖 ∈ [𝐿] and aid ∈ 𝑆enc, algorithm B parses pk𝑖,aid = (𝑇𝑖,aid, {𝑉𝑗,𝑖,aid} 𝑗≠𝑖 ∈ [𝐿]).

42

8. Next, to simulate the challenge ciphertext, algorithm B first samples 𝜁ℓ,𝑖

r← Z𝑁 for all 𝑖 < 𝑖∗. Then, it constructs

𝑈 ′

ℓ,𝑎 =

(cid:40)𝑈ℓ,𝑎𝑌 𝜁ℓ,𝑎
𝑈ℓ,𝑎

𝑎 < 𝑖∗
𝑎 ≥ 𝑖∗.

Algorithm B then sets (cid:174)𝑈 ′
the challenge ciphertext as follows:

ℓ = (𝑈 ′
ℓ,1

, . . . , 𝑈 ′

ℓ,𝑃 ). Next, algorithm B samples w𝑗 ′

r← Z𝑛

𝑁 for all 𝑗 ′ < 𝑗. It constructs

• Message-embedding components: Set 𝐶1 = 𝜇∗
• Policy-specific components: Sample 𝑣2, . . . , 𝑣𝑛, 𝑤2, . . . 𝑤𝑛

𝑏 · 𝑒 (𝑔1, 𝑋 )𝛼 and 𝐶2 = 𝑋 .

[0, 𝑤2, . . . 𝑤𝑛] T. Then, for each aid ∈ 𝑆enc, it samples blinding factor 𝜂aid

r← Z𝑁 and sets

r← Z𝑁 and let v′ = [1, 𝑣2, . . . , 𝑣𝑛] T and w =

𝑄aid = 𝐻 ( (cid:174)𝑈 ′

ℓ , gidℓ,aid) ·

(cid:214)

𝑖 ∈ [𝐿]\{ℓ }

𝐻 ( (cid:174)𝑈𝑖, gid𝑖,aid)

3,aid = 𝑋 𝛽mT
𝐶 ′

𝑘 v′ −(cid:205)𝑖 ∈ [𝐿] 𝑟𝑖,aid · (𝑄aid)mT

aidw𝑔𝜂aid
4

.

Then, it constructs the challenge ciphertext components as

𝐶3,aid ←

(cid:40)𝐶 ′
𝐶 ′

3,aid

3,aid

· 𝑌 mT

aidw𝑗 ′

gidℓ,aid = gid𝑗 ′ ∧ 𝑗 ′ < 𝑗
otherwise

, 𝐶4,𝑘 = 𝑔mT

aidw

1

.

9. At the end of the game, algorithm A outputs a bit 𝑏′ ∈ {0, 1}, which B also outputs.

In the above reduction, the challenge exponents 𝑟, 𝑠12 ∈ Z𝑁 play the roles of 𝑢ℓ,𝑗, 𝑠 ∈ Z𝑁 in the underlying hybrids,
respectively. First, we argue that the components of the global public parameters gpp are correctly simulated:

• First, consider the component 𝐴ℓ in the public parameters gpp. Hybrids kHyb(𝑏,ℓ,𝑗 )

(𝑔1𝑔2𝑔3)𝑡ℓ . The reduction algorithm sets 𝐴ℓ = ((𝑔1𝑔2)𝑠12𝑔3)𝑡ℓ = (𝑔1𝑔2)𝑠12𝑡ℓ 𝑔𝑡ℓ
(which holds with overwhelming probability over 𝑠12

r← Z𝑁 ), these distributions are uniform over Z𝑁 .

and gHyb(𝑏,ℓ )
set 𝐴ℓ =
𝑗,1
3 . As long as 𝑠12 ≠ 0 mod 𝑝1, 𝑝2,

𝑗,0

• Next, consider the elements 𝐵𝑖 where 𝑖 < ℓ. Hybrids kHyb(𝑏,ℓ,𝑗 )

The reduction sets 𝐵𝑖 = 𝑔𝛼
1
probability over the choice of 𝑠24

𝐴𝛽
𝑖 (𝑔2𝑔4)𝑠24𝜏𝑖𝑔𝜏𝑖

𝐴𝛽
and kHyb(𝑏,ℓ,𝑗 )
𝑖 (𝑔2𝑔3𝑔4)𝜏𝑖 .
3 . As long as 𝑠24 ≠ 0 mod 𝑝2, 𝑝4 (which holds with overwhelming

set 𝐵𝑖 = 𝑔𝛼
1

𝑗,1

𝑗,0

r← Z𝑁 ), these distributions are uniform over Z𝑁 .

Finally, if 𝑇 = (𝑔1𝑔4)𝑟 , then algorithm B simulates the public parameters according to the distribution in kHyb(𝑏,ℓ,𝑗 )
𝑗,0
If 𝑇 = (𝑔1𝑔2𝑔4)𝑟 , then algorithm B simulates the public parameters according to the distribution in kHyb(𝑏,ℓ,𝑗 )
. It
suffices now to argue that the components of the challenge ciphertext are correctly simulated:

𝑗,1

.

• First, 𝐶1 = 𝜇∗
kHyb(𝑏,ℓ,𝑗 )
𝑗,0

𝑏 · 𝑒 (𝑔1, (𝑔1𝑔2)𝑠12)𝛼 = 𝜇∗
and kHyb(𝑏,ℓ,𝑗 )
𝑗,1

.

𝑏 · 𝑒 (𝑔1, 𝑔1)𝛼𝑠12 = 𝑍 𝑠12, which is distributed according to the specification of

• Finally, consider the distribution of 𝐶3,aid. In the reduction, algorithm B simulates the re-randomization

components (𝑔2𝑔4)mT

aidw𝑗 ′ and 𝑈 ′

ℓ,𝑖 = 𝑈ℓ,𝑖 (𝑔2𝑔4)𝜁ℓ,𝑖 as

𝑌 mT

aidw𝑗 ′ = (𝑔2𝑔4)mT
ℓ,𝑖 = 𝑈ℓ,𝑖𝑌 𝜁ℓ,𝑖 = 𝑈ℓ,𝑖 (𝑔2𝑔4)𝑠24𝜁ℓ,𝑖 ,
𝑈 ′

aid

(𝑠24w𝑗 ′ )

respectively. However, since 𝜁ℓ,𝑖 and w𝑗 ′ are only used in the construction of the challenge ciphertext, and
moreover, they are independent and uniform. Thus, as long as 𝑠24 ≠ 0 mod 𝑝2 and 𝑠24 ≠ 0 mod 𝑝4, these two
distributions are identically distributed.

43

We conclude that with overwhelming probability, algorithm B simulates the challenge ciphertext components exactly
as required in kHyb(𝑏,ℓ,𝑗 )
. Correspondingly, algorithm B breaks Assumption 3.4c with advantage at
□
least 𝜀 − negl(𝜆).

and kHyb(𝑏,ℓ,𝑗 )

𝑗,1

𝑗,0

Lemma 5.28. For all ℓ ∈ [𝐿] and 𝑗, 𝑖∗ ∈ [𝑃], all adversaries A, and all 𝑏 ∈ {0, 1}, there exists a negligible function
negl(·) such that for all 𝜆 ∈ N,

(cid:12)
(cid:12) Pr[kHyb(𝑏,ℓ,𝑗 )

𝑖∗,2

(A) = 1] − Pr[kHyb(𝑏,ℓ,𝑗 )

(A) = 1](cid:12)

(cid:12) = negl(𝜆)

Proof. We show that the distributions kHyb(𝑏,ℓ,𝑗 )
will rely on the G2,4 randomization introduced in kHyb(𝑏,ℓ,𝑗 )
experiments is the distribution of 𝑈 ′

𝑖∗,1

𝑖∗,1

𝑖∗,1
and kHyb(𝑏,ℓ,𝑗 )

ℓ,𝑖∗ in the G2,4 subgroup. In kHyb(𝑏,ℓ,𝑗 )

,

𝑖∗,1
ℓ,𝑖∗ = 𝑈ℓ,𝑖∗ = (𝑔1𝑔2𝑔4)𝑢ℓ,𝑖∗
𝑈 ′

are statistically indistinguishable. This argument

𝑖∗,2
. By construction, the only difference between the two

while in kHyb(𝑏,ℓ,𝑗 )

𝑖∗,2

,

ℓ,𝑖∗ = 𝑈ℓ,𝑖∗ (𝑔2𝑔4)𝜁ℓ,𝑖∗ = 𝑔𝑢ℓ,𝑖∗
𝑈 ′

1

(𝑔2𝑔4)𝑢ℓ,𝑖∗ +𝜁ℓ,𝑖∗ .

Suppose that 𝑢ℓ,𝑖∗ + (cid:205)𝑖<𝑖∗ 𝜁ℓ,𝑖 ≠ 0 mod 𝑝2. Since 𝑢ℓ,𝑖∗
the following relabeling of the variables in kHyb(𝑏,ℓ,𝑗 )
𝑖∗,1

:

r← Z𝑁 , this holds with overwhelming probability. Consider now

• Let 𝜋 (w) ∈ Z𝑁 be the unique value where 𝜋 (w) = 1 mod 𝑝1𝑝3𝑝4 and

𝜋 (w) = (cid:0)𝑢ℓ,𝑖∗ + 𝜁ℓ,𝑖∗ (cid:1) 𝑢 −1

ℓ,𝑖∗ mod 𝑝2.

Suppose we write w = w′ · 𝜋 (w) for some w′ r← Z𝑛

𝑁 (with first coefficient 0).

• Let 𝜋 (𝜁 ) = (𝜋 (w) ) −1 ∈ Z𝑁 . For 𝑖 < 𝑖∗ suppose we write 𝜁ℓ,𝑖 = 𝜁 ′

ℓ,𝑖 · 𝜋 (𝜁 ) for some 𝜁 ′
ℓ,𝑖

r← Z𝑁 .

• For aid ∈ 𝑆enc, let 𝜎 (𝜂aid ) ∈ Z𝑁 be the unique value where
𝜎 (𝜂aid ) = 0 mod 𝑝1𝑝2𝑝3
𝑖∗
𝜎 (𝜂aid ) = 𝜁ℓ,𝑖∗ · gid
ℓ,aid · mT

aidw′ mod 𝑝4.

Suppose we write 𝜂aid = 𝜂′
aid

+ 𝜎 (𝜂aid ) for some 𝜂′
aid

r← Z𝑁 .

Since w is a uniform random vector with first coefficient 0, these substitutions preserve the distribution of w, 𝜁ℓ,𝑖, 𝜂aid
in kHyb(𝑏,ℓ,𝑗 )
. By construction, these components only affect the value of 𝐶3,aid. Thus, consider the value of 𝐶3,aid
with this substitution. To simplify the exposition, we express 𝐶3,aid as

𝑖∗,1

where 𝐶 ′
can write

3,aid represents the remaining components that can be considered without referring to w, 𝜁ℓ,𝑖, 𝜂aid. Then, we

𝐶3,aid = (𝑄aid)mT

aidw · 𝑔𝜂aid

4

· 𝐶 ′

3,aid

aidw · 𝑔𝜂aid

4

· 𝐶 ′

3,aid

𝐶3,aid = (𝑄aid)mT
(cid:32)
𝐻 ( (cid:174)𝑈 ′

=

ℓ , gidℓ,aid) ·

(cid:33) mT

aidw′𝜋 (w)

𝐻 ( (cid:174)𝑈𝑖, gid𝑖,aid)

· 𝑔

𝜂′

aid

4

+𝜎 (𝜂

aid )

· 𝐶 ′

3,aid

(cid:214)

𝑖≠ℓ
(cid:33)

(cid:32) (cid:32)

=

(cid:214)

𝑖<𝑖∗

(𝑈 ′

ℓ,𝑖 )gid

𝑖
ℓ,aid

· (𝑈 ′

𝑖∗
ℓ,𝑖∗)gid
ℓ,aid ·

(cid:32)

(cid:214)

𝑖>𝑖∗

(𝑈 ′

ℓ,𝑖 )gid

𝑖
ℓ,aid

(cid:33)

(cid:214)

·

𝑖≠ℓ

𝐻 ( (cid:174)𝑈𝑖, gid𝑖,aid)

(cid:33) mT

aidw′ ·𝜋 (w)

𝜂′
𝑔

aid

4

aid )

𝑔𝜎 (𝜂
4

· 𝐶 ′

3,aid

(5.10)

= ˜𝑈 ·

(cid:32)

(cid:214)

𝑖≠ℓ

𝐻 ( (cid:174)𝑈𝑖, gid𝑖,aid)

(cid:33) mT

aidw′ ·𝜋 (w)

𝜂′
𝑔

aid

4

· 𝐶 ′

3,aid

,

44

where

˜𝑈 =

(cid:32) (cid:32)

(cid:214)

𝑖<𝑖∗

(cid:32) (cid:32)

(cid:214)

=

(𝑈ℓ,𝑖 (𝑔2𝑔4)𝜁ℓ,𝑖 )gid

𝑖
ℓ,aid

(𝑈ℓ,𝑖 (𝑔2𝑔4)𝜁ℓ,𝑖 )gid

𝑖
ℓ,aid

(cid:33)

(cid:33)

· (𝑔1𝑔2𝑔4)𝑢ℓ,𝑖∗ gid

𝑖∗
ℓ,aid ·

· (𝑔1𝑔2𝑔4)𝑢ℓ,𝑖∗ gid

𝑖∗
ℓ,aid ·

(cid:32)

(cid:32)

(cid:214)

𝑖>𝑖∗

(cid:214)

𝑖>𝑖∗

𝑖
ℓ,aid

𝑈 gid
ℓ,𝑖

𝑖
ℓ,aid

𝑈 gid
ℓ,𝑖

(cid:33) (cid:33) mT

aidw′ ·𝜋 (w)

aid )

𝑔𝜎 (𝜂
4

(cid:33) (cid:33) mT

aidw′ ·𝜋 (w)

𝑖∗
ℓ,aidmT

aidw′

𝜁ℓ,𝑖∗ gid
𝑔
4

(5.11)

𝑖<𝑖∗
For all 𝑖 ≠ 𝑖∗, we have 𝑈ℓ,𝑖 ∈ G1,4. This means
𝑈ℓ,𝑖 (𝑔2𝑔4)𝜁ℓ,𝑖 (cid:17) gid
(cid:16)

𝑖
ℓ,aidmT

aidw′𝜋 (w)

(𝑔1𝑔2𝑔4)𝑢ℓ,𝑖∗ gid

𝑖∗
ℓ,aidmT

aidw′ ·𝜋 (𝑤)

𝑖
ℓ,aidmT

aidw′𝜋 (w)

𝑈 gid
ℓ,𝑖

ℓ,𝑖 𝜋 (𝜁 ) (cid:17) gid

𝑖
ℓ,aidmT

aidw′𝜋 (w)

𝑖∗
ℓ,aidmT
aidw′𝑔gid
2

aidw′ (𝑢ℓ,𝑖∗ +𝜁ℓ,𝑖∗ )

(𝑔2𝑔4)𝜁 ′
𝑖
ℓ,aidmT

aidw′

𝑖
ℓ,aidmT

aidw′

= 𝑈 gid
ℓ,𝑖

(cid:16)

ℓ,𝑖 )gid

= (𝑈ℓ,𝑖 (𝑔2𝑔4)𝜁 ′
= (𝑔1𝑔4)𝑢ℓ,𝑖∗ gid
𝑖∗
ℓ,aidmT
(cid:17) gid

𝑖∗
ℓ,aidmT

=

(cid:16)
𝑈ℓ,𝑖∗𝑔𝜁ℓ,𝑖∗
2
𝑖
ℓ,aidmT

= 𝑈 gid
ℓ,𝑖

aidw′

aidw′

Thus, we can now write Eq. (5.11) as

(cid:32) (cid:32)

(cid:214)

˜𝑈 =

(𝑈ℓ,𝑖 (𝑔2𝑔4)𝜁ℓ,𝑖 )gid

𝑖
ℓ,aid

(cid:33)

· (𝑔1𝑔2𝑔4)𝑢ℓ,𝑖∗ gid

𝑖∗
ℓ,aid ·

𝑖<𝑖∗
= 𝐻 ( (cid:174)𝑈 ′′

ℓ , gidℓ,aid)mT

aidw′,

(cid:33) (cid:33) mT

aidw′ ·𝜋 (w)

(cid:32)

(cid:214)

𝑖>𝑖∗

𝑖
ℓ,aid

𝑈 gid
ℓ,𝑖

𝑖∗
ℓ,aidmT

aidw′

𝜁ℓ,𝑖∗ gid
𝑔
4

with an effective hash key (cid:174)𝑈 ′′

ℓ defined as follows:

ℓ = (cid:0)𝑈 ′′
(cid:174)𝑈 ′′
ℓ,1

, . . . , 𝑈 ′′
ℓ,𝑃

(cid:1) where 𝑈 ′′

ℓ,𝑎 =

Using the fact that 𝑈𝑖,𝑎 ∈ G1,4 for all 𝑖 ≠ ℓ, we can now write Eq. (5.10) as

ℓ,𝑎

𝑈ℓ,𝑎 (𝑔2𝑔4)𝜁 ′

𝑈ℓ,𝑎 (𝑔2𝑔4)𝜁ℓ,𝑎

𝑈ℓ,𝑎


𝑎 < 𝑖∗
𝑎 = 𝑖∗
𝑎 > 𝑖∗.

𝐶3,aid = ˜𝑈 ·

(cid:32)

(cid:214)

𝑖≠ℓ

𝐻 ( (cid:174)𝑈𝑖, gid𝑖,aid)

(cid:33) mT

aidw′ ·𝜋 (w)

𝜂′
𝑔

aid

4

· 𝐶 ′

3,aid

(cid:32)

=

𝐻 ( (cid:174)𝑈 ′′

ℓ , gidℓ,aid) ·

(cid:32)

(cid:214)

𝑖≠ℓ

𝐻 ( (cid:174)𝑈𝑖, gid𝑖,aid)

(cid:33)(cid:33) mT

aidw′

· 𝑔

𝜂′

aid

4

𝑖∗,1

and kHyb(𝑏,ℓ,𝑗 )

𝑖∗,2 with randomness w′, 𝜁 ′

This is precisely the distribution of 𝐶3,aid in kHyb(𝑏,ℓ,𝑗 )
distributions kHyb(𝑏,ℓ,𝑗 )
Lemma 5.29. Suppose Assumption 3.4c holds with respect to CompGroupGen. Then for all ℓ ∈ [𝐿], all 𝑗, 𝑖∗ ∈ [𝑃], all
efficient adversaries A, and all 𝑏 ∈ {0, 1}, there exists a negligible function negl(·) such that for all 𝜆 ∈ N,
𝑖∗+1,0 (A) = 1] − Pr[kHyb(𝑏,ℓ,𝑗 )

aid. Thus, we conclude that the
□

(cid:12)
(cid:12) Pr[kHyb(𝑏,ℓ,𝑗 )
Proof. This follows from a similar argument as the proof of Lemma 5.27.

are statistically close.

(cid:12) = negl(𝜆).

(A) = 1](cid:12)

ℓ,𝑖, 𝜂′

𝑖∗,2

𝑖∗,2

Lemma 5.30. For all ℓ ∈ [𝐿], 𝑗 ∈ [𝑃], all adversaries A, all 𝑏 ∈ {0, 1}, and all 𝜆 ∈ N,

ℓ,1 (A) = 1] = Pr[kHyb(𝑏,ℓ,𝑗 )
𝑃 +1,0
Proof. Since 𝑃 + 1 > 𝑃, these experiments are identical by construction.

Pr[iHyb(𝑏 )

(A) = 1].

Lemma 5.18 now follows from Lemmas 5.26 to 5.30 and a hybrid argument.

45

□

□

□

6 Lifting a Slotted Scheme to an Unslotted Scheme

To compile our slotted multi-authority registered ABE scheme into a standard multi-authority registered ABE (see
Definition 4.1), we employ a similar “powers of two” transformation similar to the one proposed in [HLWW23]
(and implicitly used in earlier works on registration-based cryptography [GHMR18, GHM+19]). At a high level, the
[HLWW23] compiler instantiates a series of slotted schemes where the number of slots in the 𝑖th scheme is 2𝑖 . When
users join the system, their key is added to each of the underlying schemes, and aggregation occurs whenever a
scheme fills up (for scheme 𝑖, this occurs after 2𝑖 users have joined the system). Each time scheme 𝑖 fills up, the
public key for scheme 𝑖 is updated. Spacing out the number of slots by powers of two ensures that the public keys
associated with the larger schemes are not updated too frequently. This ensures the number of decryption updates a
user requires scales logarithmically with the number of registered users.

Extending this transformation to the multi-authority setting introduces a number of new challenges. The main
challenge is the fact that the authorities are independent, and each authority could issue keys to different sets of
registered users (recall that a user only registers with authorities for which they have the corresponding attribute).
Thus, to extend the [HLWW23] transformation to this setting, we need to tackle two key challenges:

• Associating a common slot for each user. First, we have to ensure that for any user identifier gid, there is a
common slot index 𝑖∗ such that gid is registered in slot 𝑖∗ across all of the target authorities. This is required
because the underlying slotted multi-authority registered ABE scheme only supports decryption when the
user’s keys are registered to the same slot across all of the authorities.

• Users aggregated in different schemes for different authorities. Second, since each authority serves a
differing number of users, a user registered to slot 𝑖∗ might be aggregated as part of different slotted multi-
authority registered ABE schemes. Recall in the basic powers-of-two approach from [HLWW23], there are
𝑂 (log 𝐿) slotted schemes (each supporting a different power-of-two number of slots). Correctness for the
underlying slotted multi-authority registered ABE scheme only supports decryption when a user is registered
to the same slotted scheme across all of the authorities. Unfortunately, even if each user has a unique index 𝑖∗
that is shared across all authorities, the powers-of-two transformation does not ensure that the slot 𝑖∗ is always
aggregated as part of the same slotted scheme across all of the authorities. Which slotted scheme contains 𝑖∗
for each authority is a function of the number of users registered with the particular authority, and this can
vary across authorities.

We tackle these challenge as follows:

• Cover-free sets. To address the first issue, we have each user register to multiple slots at each authority.
Specifically, for each user identifier gid, we associate a set of indices 𝑆gid. For each authority with whom the
user (with identifier gid) wishes to register, the user would register their key in every unused slot in 𝑆gid. Next,
if we choose the sets 𝑆gid from a cover-free family of sets [KS64], this ensures that every gid can be associated
with a slot 𝑖∗ ∈ [𝐿] that is not covered by the union 𝑆gid1
∪ · · · ∪ 𝑆gid𝐿 of up to 𝐿 other user identifiers
, . . . , gid𝐿 ≠ gid. Note that in our construction, the space of user identifiers is exponential in 𝜆 while the
gid1
number of slots maintained by each authority is polynomially-bounded. (This is the reason we cannot simply
use gid as the slot index for the user).

∪ 𝑆gid2

• Using a single slotted scheme. To handle the second issue, we consider a different variant of the powers-
of-two approach where we use a single copy of a slotted multi-authority registered ABE scheme with 𝐿 slots
(as opposed to log 𝐿 copies that each support a different power-of-two number of users). Next, we split each
authority into log 𝐿 “virtual” sub-authorities, where the 𝑖th virtual sub-authority is responsible for up to 2𝑖
users, exactly as in the original powers-of-two approach. The unused slots for the 𝑖th virtual sub-authority are
padded with a key for a dummy user (included as part of the global parameters). The 𝑖th virtual sub-authority
effectively functions as a slotted scheme with 2𝑖 slots. Next, during encryption, one encrypts to the policy that
replaces each authority with a disjunction over the log 𝐿 virtual sub-authorities associated with the authority
(i.e., it suffices to have a key associated with any virtual sub-authority of the authority). In this approach, there
is just a single slotted scheme, and as such, we can rely on correctness of the underlying slotted scheme.

46

Cover-free families. We now recall the notion of a cover-free family of sets [KS64] that we use.

Definition 6.1 (Cover-Free Family [KS64, Wei23]). Let 𝑋 be a set, and F ⊂ 2𝑋 be a family of subsets of 𝑋 . Then, we
say (𝑋, F ) is an 𝑟 -cover free family if for all distinct 𝐴, 𝐵1, . . . 𝐵𝑟 ∈ F we have that 𝐴 ⊈ (cid:208)𝑖 ∈ [𝑟 ] 𝐵𝑖 .
Fact 6.2 (Cover-Free Family [EFF85, Example 3.2]). For any prime power 𝑞 and any integer 𝑡 < 𝑞, there exists a
𝑟 -cover-free family (𝑋, F ) where 𝑟 = ⌊𝑞/(𝑡 − 1)⌋, |𝑋 | = 𝑞2, and |F | = 𝑞𝑡 . Moreover, there exists an explicit and
efficient algorithm that takes as input an index 𝑖 ∈ [𝑞𝑡 ] and outputs the 𝑖th set in F .

Lemma 6.3 (Cover-Free Family). Let 𝜆 be a security parameter and suppose GID ⊆ {0, 1}𝜆. Then, for all polynomially-
bounded 𝑟 = 𝑟 (𝜆), there exists an efficiently-computable 𝑟 -cover free family (𝑋, F ) where |𝑋 | = poly(𝜆) together with
an efficient injective mapping 𝑓 : GID → F . Moreover, we can take 𝑋 = [|𝑋 |].

Proof. Take any prime power 𝑞 ∈ [𝑟𝜆, 2𝑟𝜆] and set 𝑡 = 𝜆 + 1. Then Fact 6.2 yields an 𝑠-cover free family (𝑋, F ) where
|𝑋 | = 𝑞2 = 𝑂 (𝑟 2𝜆2), |F | = 𝑞𝜆+1 > 2𝜆 ≥ |GID|, and 𝑠 = ⌊𝑞/(𝑡 − 1)⌋ ≥ 𝑟 . Since 𝑠 ≥ 𝑟 , we conclude that (𝑋, F ) is also
𝑟 -cover free. Finally, the mapping 𝑓 : GID → F is simply the explicit and efficient algorithm from Fact 6.2 (namely,
𝑓 (gid) is the gidth set in F ). Since |𝑋 | = poly(𝜆, 𝑟 ), we can always relabel the elements of 𝑋 with their index in the
lexicographic ordering of the elements of 𝑋 . This means we can always take 𝑋 = [|𝑋 |] without loss of generality. □

Lifting a slotted scheme to an unslotted scheme. We now describe our transformation:

Construction 6.4 (Slotted Multi-Authority Registered ABE to Unslotted Scheme). Let 𝜆 be a security parameter.
Let 𝐿 = 𝐿(𝜆) be the number of users, AU = {AU𝜆 }𝜆∈N be a set of authority identifiers, and GID = {GID𝜆 }𝜆∈N
be a set of global user identifiers where |GID𝜆 | ≤ 2𝜆. We use the following conventions and primitives in our
construction:

• Without loss of generality, we assume that the bound on the number of users 𝐿 = 2ℓ is a power of two. Rounding

the bound to the next power of two incurs at most a factor of 2 overhead.

• Let AU′ = {AU′

𝜆 } be a set of authority identifiers where AU′

𝜆 = AU𝜆 × [0, ℓ]. Next, let ΠsRABE =
(sRABE.GlobalSetup, sRABE.KeyGen, sRABE.IsValid, sRABE.Aggregate, sRABE.Encrypt, sRABE.Decrypt) be a
slotted multi-authority registered ABE scheme with authority identifiers AU′ and global identifier space GID.
For ease of exposition, we will assume that ΠsRABE supports single-use monotone Boolean formulas where
there is an a priori bounded number of users per policy (e.g., Construction 5.1). Let 𝑃 = 𝑃 (𝜆) be a bound on the
maximum number of authorities associated with each policy.

• The multi-authority registered ABE scheme will internally maintain ℓ + 1 slotted ABE schemes, where the 𝑘 th

scheme is a slotted scheme that will “support” 2𝑘 users.

• Each authority maintains auxiliary data auxaid = (ctraid, D0,aid, D1,aid, D2,aid, mpkaid) which contains the follow-

ing data:

– A counter ctraid that keeps track of the number of registered users in the system.
– A dictionary D0,aid that maps global identifiers gid to a counter ctr (indicating the number of registered
gid to which user gid was registered.
– A dictionary D1,aid that maps a slot index 𝑖 ∈ 𝑋 to a pair (gid, pk) which specifies the public key assigned

users at the time user gid registered) together with the set of slots 𝐹 ′

to slot 𝑖 and the associated user identifier gid.

– A dictionary D2,aid that maps a scheme index 𝑘 ∈ [0, ℓ] and a user identifier gid to the helper decryption

keys associated with scheme 𝑘 and gid.

– The current master public key mpkaid = (ctr, mpk0

, . . . , mpkℓ ).

If aux = ⊥, we parse it as (ctr, D0, D1, D2, mpk) where ctr = 0, D0, D1, D2 = ∅, and mpk = (0, ⊥, . . . , ⊥). This
corresponds to a fresh scheme with no registered users.

47

• The master public keys mpkaid associated with each authority will take the form of (ctr, mpk0

, . . . mpkℓ ), where
ctr is the total number of users registered to this authority, and each mpk𝑘 is a master public key of the
underlying slotted scheme ΠsRABE.

• The helper decryption keys hskaid,gid will take the form of (ctr, 𝐹 ′
gid

, hsk0, . . . hskℓ ), where ctr is a counter
(indicating the number of registered users at the time user gid registered), 𝐹 ′
gid is the set of slots to which user
gid was registered, and each hsk𝑘 is a collection of helper decryption keys for the underlying slotted scheme
ΠsRABE associated with slots 𝑖 ∈ 𝐹 ′

gid.

We now construct a multi-authority registered ABE scheme ΠMA-RABE = (GlobalSetup, KeyGen, RegPK, UpdateKey,
Encrypt, Decrypt) as follows:

• GlobalSetup(1𝜆, 1𝐿, 1𝑃 ): On input the security parameter 𝜆, a bound 𝐿 = 2ℓ on the number of users, and a

bound 𝑃 on the number of users appearing in a policy, the setup algorithm proceeds as follows:

– First, the setup algorithm instantiates an (𝐿 ·𝑃)-cover free family of sets (𝑋, F ) where |F | ≥ 2𝜆 ≥ |GID𝜆 |.

Let 𝑓 : GID → F be the associated injective mapping (see Lemma 6.3). Recall that 𝑋 = [|𝑋 |].

– Next, it runs the setup algorithm for the slotted scheme:

(sRABE.gpp, sRABE.gep) ← sRABE.GlobalSetup(1

𝜆, 1|𝑋 |, 1

𝑃 ·ℓ ).

– Finally, it samples “dummy” public keys for each slot 𝑗 ∈ [|𝑋 |] and 𝑘 ∈ [0, ℓ]:

(pk′

𝑗,𝑘, sk′

𝑗,𝑘 ) ← sRABE.KeyGen(sRABE.gpp, 𝑗).

It outputs the global public parameters

gpp = (sRABE.gpp, 𝑓 , {( 𝑗, 𝑘, pk′

𝑗,𝑘 )} 𝑗 ∈𝑋 ,𝑘 ∈ [0,ℓ ])

and the global encryption parameters gep = sRABE.gep. The message space M is the same as that associated
with sRABE.gpp.

• KeyGen(gpp, gid): On input the common reference string gpp = (sRABE.gpp, 𝑓 , {( 𝑗, 𝑘, pk′

𝑗,𝑘 )} 𝑗 ∈𝑋 ,𝑘 ∈ [0,ℓ ]) and
the user identifier gid, the key-generation algorithm first computes 𝐹gid = 𝑓 (gid) ⊆ 𝑋 . Then, for each index
𝑖 ∈ 𝐹gid and 𝑘 ∈ [0, ℓ], it generates (pk𝑖,𝑘, sk𝑖,𝑘 ) ← sRABE.KeyGen(sRABE.gpp, 𝑖). Output

pk = ({(𝑖, 𝑘, pk𝑖,𝑘 )}𝑖 ∈𝐹gid,𝑘 ∈ [0,ℓ ])

and sk = (gid, {(𝑖, 𝑘, sk𝑖,𝑘 )}𝑖 ∈𝐹gid,𝑘 ∈ [0,ℓ ]).

• RegPK(gpp, auxaid, gid, pkgid): On input the public parameters gpp = (sRABE.gpp, 𝑓 , {( 𝑗, 𝑘, pk′

𝑗,𝑘 )} 𝑗 ∈𝑋 ,𝑘 ∈ [0,ℓ ]),
the auxiliary data aux = (ctr, D0, D1, D2, mpk) for an authority, a user identifier gid, and a public key pk =
({(𝑖, 𝑘, pk𝑖,𝑘 )}𝑖 ∈𝐹gid,𝑘 ∈ [0,ℓ ]), the registration algorithm proceeds as follows:

– First, it checks that 𝐹gid = 𝑓 (gid). Otherwise, the algorithm halts and outputs the current auxiliary data

aux and master public key mpk.

– For each 𝑖 ∈ 𝐹gid and 𝑘 ∈ [0, ℓ], check that sRABE.IsValid(sRABE.gpp, 𝑖, pk𝑖,𝑘 ) = 1. Otherwise, the

algorithm halts and outputs the current auxiliary data aux and master public key mpk.

– If D0 [gid] ≠ ⊥, the algorithm halts and outputs the current auxiliary data aux and master public key mpk.
– Define 𝐹 ′

gid = {𝑖 | 𝑖 ∈ 𝐹gid ∧ D1 [𝑖] = ⊥}. Set D0 [gid] = (ctr, 𝐹 ′

). Then, for each 𝑖 ∈ 𝐹 ′

gid, set

gid

D1 [𝑖] = (gid, {(𝑘, pk𝑖,𝑘 )}𝑘 ∈ [0,ℓ ]).

– For each 𝑘 ∈ [0, ℓ], check if ctr + 1 = 0 mod 2𝑘 . If so, the registration algorithm performs the following

update procedure:

48

∗ For all 𝑖 ∈ 𝑋 , the registration algorithm first looks up (gid𝑖, {(𝑘 ′, pk𝑖,𝑘 ′ )}𝑘 ′ ∈ [0,ℓ ]) = D1 [𝑖]. If it is the

case that D0 [gid𝑖 ] ∈ [ctr − 2𝑘 + 1, ctr], then set

pk∗

𝑖 = pk𝑖,𝑘

and gid∗

𝑖 = gid𝑖 .

Otherwise, if D0 [gid𝑖 ] ∉ [ctr − 2𝑘 + 1, ctr] or if D1 [𝑖] = ⊥, let

pk∗

𝑖 = pk′
𝑖,𝑘

and gid∗

𝑖 = 0.

∗ Compute the aggregated parameters

(mpk∗

𝑘, {(𝑖, hsk∗

𝑖,𝑘 )}𝑖 ∈𝑋 ) = sRABE.Aggregate(cid:0)sRABE.gpp, (gid∗

1

, pk∗

1), . . . , (gid∗
|𝑋 |

, pk∗

|𝑋 | )(cid:1).

∗ For each user identifier gid where D0 [gid] = (ctrgid, 𝐹 ′
gid

) and ctrgid ∈ [ctr − 2𝑘 + 1, ctr], set

D2 [gid, 𝑘] = (cid:8)(𝑖, hsk∗

𝑖,𝑘 ) | 𝑖 ∈ 𝐹 ′
gid

(cid:9).

∗ Update mpk𝑘 = mpk∗
𝑘

– Finally, the registration algorithm increments ctr = ctr + 1 and outputs the new master public key

mpk = (ctr, mpk0

, . . . , mpkℓ ) along with the updated auxiliary data aux = (ctr, D0, D1, D2, mpk).

• UpdateKey(gpp, auxaid, gid): On input the global public parameters gpp = (sRABE.gpp, 𝑓 , {( 𝑗, 𝑘, pk′

𝑗,𝑘 )} 𝑗 ∈𝑋 ,𝑘 ∈ [0,ℓ ]),

the auxiliary data auxaid = (ctraux, D0, D1, D2, mpk) for an authority, and a user identifier gid, the update algo-
) = D0 [gid]. Then, for each 𝑘 ∈ [0, ℓ], the update algorithm sets hsk𝑘 = D2 [gid, 𝑘]
rithm looks up (ctrgid, 𝐹 ′
gid
, hsk0, . . . , hskℓ (cid:1).
and outputs the helper decryption key hskgid = (cid:0)ctrgid, 𝐹 ′

gid

• Encrypt(gep, (𝑆enc, 𝜑), {mpkaid}aid∈𝑆enc

policy (𝑆enc, 𝜑), the master public keys mpkaid = (ctraid, mpkaid,0
aid ∈ 𝑆enc, and a message 𝜇 ∈ M, the encryption algorithm first construct a new authority set

, 𝜇): On input the encryption parameters gep = sRABE.gep, an access
, . . . , mpkaid,ℓ ) associated with authorities

𝑆 ′
enc = {(aid, 𝑘) | aid ∈ 𝑆enc, 𝑘 ∈ [0, ℓ]}.
Then, it construct the extended policy 𝜑 ′ by substituting each appearance of attribute aid in the policy 𝜑 with
the clause (cid:0)(cid:212)𝑘 ∈ [0,ℓ ] (aid, 𝑘)(cid:1). It then computes

ct′ ← sRABE.Encrypt(sRABE.gep, (𝑆 ′
It outputs the ciphertext ct = (cid:0)ct′, {(aid, ctraid)}aid∈𝑆enc

enc
(cid:1).

, 𝜑 ′), {(aid, mpkaid,𝑘 )} (aid,𝑘 ) ∈𝑆 ′

enc

, 𝜇).

• Decrypt(gpp, 𝑆, {(aid, skaid, hskaid,gid)}aid∈𝑆, ct): On input the global parameters

gpp = (sRABE.gpp, 𝑓 , {( 𝑗, 𝑘, pk′

𝑗,𝑘 )} 𝑗 ∈𝑋 ,𝑘 ∈ [0,ℓ ]),

a set of attributes 𝑆 ⊆ 𝑆enc, a collection of secret keys skaid = (gid, {(𝑖, 𝑘, skaid,𝑖,𝑘 )}𝑖 ∈𝐹gid,𝑘 ∈ [0,ℓ ]), a collection of
helper keys hskaid = (ctraid,gid, 𝐹 ′
, hskaid,gid,0, . . . , hskaid,gid,ℓ ), and a ciphertext ct = (ct′, {(aid, ctraid)}aid∈𝑆enc),
the decryption algorithm proceeds as follows:

aid,gid

aid∈𝑆 𝐹 ′

– Take any 𝑖∗ ∈ (cid:209)
– For each aid ∈ 𝑆, let 𝑘aid to be the index of the most significant bit where ctraid and ctraid,gid differ.
– If hskaid,gid,𝑘aid = ⊥, abort and output ⊥. Otherwise, parse

gid,aid. If no such 𝑖∗ exists, output ⊥.

hskaid,gid,𝑘aid = {(𝑖, hskaid,𝑖,𝑘aid ) | 𝑖 ∈ 𝐹 ′

gid,aid}.

Output

𝑚 = sRABE.Decrypt(sRABE.gpp, 𝑆, 𝑖∗, {(aid, skaid,𝑖∗,𝑘aid

, hskaid,𝑖∗,𝑘aid)}aid∈𝑆, ct′).

49

Correctness, compactness, and efficiency. Recall the correctness game from Definition 4.3. We will show if
the underlying slotted scheme ΠsRABE satisfies completeness, correctness and compactness, then the transformed
scheme from Construction 6.4 also satisfies perfect correctness, compactness, and efficiency. To help analyze our
construction, we use [HLWW23, Claim 6.4], which we restate below.
Claim 6.5 ([HLWW23, Claim 6.4]). Let 𝑥, 𝑦 < 2ℓ+1−1 be nonnegative integers with binary representations 𝑥 = 𝑥ℓ · · · 𝑥1𝑥0
and 𝑦 = 𝑦ℓ · · · 𝑦1𝑦0. Suppose 𝑥 < 𝑦. Let 𝑘𝑥,𝑦 = max{𝑘 ∈ [0, ℓ] : 𝑥𝑘 ≠ 𝑦𝑘 }. Namely, 𝑘𝑥,𝑦 is the index of the most significant
bit on which 𝑥 and 𝑦 differ. Then 𝑘𝑥,𝑦 ≤ 𝑘𝑥,𝑦+1. Moreover, if 𝑘𝑥,𝑦 < 𝑘𝑥,𝑦+1, then 𝑦 + 1 = 0 mod 2𝑘𝑥,𝑦+1
Theorem 6.6 (Correctness). Suppose ΠsRABE is complete and perfectly correct. Then Construction 6.4 is a perfectly
correct MA-RABE scheme with respect to the following IsReady function:

IsReady(𝑒, 𝑑, ℎ) =

(cid:40)

1 ℎ ≥ 2𝑘𝑑,𝑒
otherwise,
0

where 𝑘𝑑,𝑒 is as defined in Claim 6.5.

Proof. We first recall the correctness game from Definition 4.3 instantiated with Construction 6.4:

• Setup phase: The challenger receives parameters (1𝜆, 1𝐿, 1𝑃 ), and generates the global parameters

gpp = (sRABE.gpp, 𝑓 , {( 𝑗, 𝑘, pk′

𝑗,𝑘 )} 𝑗 ∈𝑋 ,𝑘 ∈ [0,ℓ ])

and gep = sRABE.gep

by computing Setup(1𝜆, 1𝐿, 1𝑃 ). Then, the challenger initializes a dictionary D mapping authority identifiers
aid to a tuple (𝑐, 𝑘, 𝑗, (mpk0

, . . . , mpk𝑐 ), aux), where the components are defined as follows:

– 𝑐 represents the total number of users registered to this authority.
– 𝑘 = (𝑑, pkgid∗, skgid∗) is a tuple representing the target user identifier gid∗ ∈ GID𝜆. Here, 𝑑 ∈ N denotes
the number of users registered with authority aid immediately after gid∗ is registered, and (pkgid∗, skgid∗)
are the public/secret keys associated with gid∗ and authority aid (as sampled by the challenger in the
security game). If the adversary has not yet registered a target user, then 𝑘 = ⊥.

– 𝑗 = (ℎ, hskgid∗) is a tuple containing the counter value ℎ ∈ N when the helper decryption key hskgid∗ for
the target user gid∗ was last requested (for authority aid). If the adversary has not yet registered a target
user or requested an update, then 𝑗 = ⊥.

, . . . , mpk𝑐 ) is the list of master public keys associated with the authority after each registration.

– (mpk0
– aux is the auxiliary state of authority aid.

At the beginning of the correctness game, the challenger initializes 𝑐 = 0, 𝑘 = ⊥, 𝑗 = ⊥, mpk0 = ⊥ and aux = ⊥.

• Query phase: During the query phase, the adversary A is able to make the following queries:

– Register non-target key query: In a non-target-key registration query, the adversary A specifies a user
identifier gid, a public key pkgid = ({(𝑖, 𝑘, pk𝑖,𝑘 )}𝑖 ∈𝐹gid,𝑘 ∈ [0,ℓ ]), and an authority aid ∈ AU. The challenger
first retrieves the entry (𝑐, 𝑘, 𝑗, (mpk0
, . . . mpk𝑐 ), aux) = D[aid] and computes RegPK(gpp, aux, gid, pkgid)
as follows:

∗ The challenger parses aux = (ctraux, D0, D1, D2, mpk).
∗ The challenger checks that 𝐹gid = 𝑓 (gid). If not, the challenger outputs the current auxiliary data

aux and master public key mpk.

∗ For each 𝑖 ∈ 𝐹gid, 𝑘 ∈ [0, ℓ], the challenger checks that IsValid(sRABE.gpp, 𝑖, pk𝑖,𝑘 ) = 1. Otherwise,

the challenger outputs the current auxiliary data aux and master public key mpk.

∗ If D0 [gid] ≠ ⊥, the challenger outputs the current auxiliary data aux and master public key mpk.
∗ Define 𝐹 ′

| 𝑖 ∈ 𝐹gid ∧ D1 [𝑖] = ⊥}. Set D0 [gid] = (ctr, 𝐹 ′
gid

), and for each 𝑖 ∈ 𝐹 ′

gid, set

gid = {𝑖
D1 [𝑖] = (cid:0)gid, {pk𝑖,𝑘 }𝑘 ∈ [0,ℓ ]

(cid:1).

50

∗ For all 𝑘 ∈ [0, ℓ], the challenger checks if ctr + 1 = 0 mod 2𝑘 . If so, then it performs the following

updates:

· For all 𝑖 ∈ 𝑋 , the challenger first looks up (gid𝑖, {(𝑘 ′, pk𝑖,𝑘 ′ )}𝑘 ′ ∈ [0,ℓ ]) = D1 [𝑖]. If it is the case that

D0 [gid𝑖 ] ∈ [ctr − 2𝑘 + 1, ctr], then set

Otherwise, if D0 [gid𝑖 ] ∉ [ctr − 2𝑘 + 1, ctr] or if D1 [𝑖] = ⊥, let

(cid:102)pk𝑖 = pk𝑖,𝑘

and (cid:102)gid𝑖 = gid𝑖 .

(cid:102)pk𝑖 = pk′
𝑖,𝑘

and (cid:102)gid𝑖 = 0.

· Compute the aggregated parameters

( (cid:103)mpk𝑘, {(𝑖, (cid:103)hsk𝑖,𝑘 )}𝑖 ∈𝑋 ) = sRABE.Aggregate(cid:0)sRABE.gpp, ( (cid:102)gid1

, (cid:102)pk1), . . . , ( (cid:102)gid|𝑋 |

, (cid:102)pk|𝑋 | )(cid:1).

· For each user identifier gid where D0 [gid] = (ctrgid, 𝐹 ′
gid

) and ctrgid ∈ [ctr − 2𝑘 + 1, ctr], set

D2 [gid, 𝑘] = (cid:8)(𝑖, (cid:103)hsk𝑖,𝑘 ) | 𝑖 ∈ 𝐹 ′

gid

(cid:9).

· Update mpk𝑘 = mpk∗
𝑘

∗ Finally, the challenger increments ctr = ctr + 1 and outputs the new master public key mpk𝑐+1 =

(ctr, mpk0

, . . . mpkℓ ) and updated auxiliary data aux′ = aux.
The challenger updates its auxiliary data by setting D[aid] := (𝑐 + 1, 𝑘, (mpk0
and replies to A with (mpk𝑐+1

, aux′).

, . . . mpk𝑐, mpk𝑐+1), aux′)

– Register target key query: In a target-key registration query, the adversary specifies a target user
identifier gid∗ and an authority aid. If the adversary has made a previous register-target-key query with a
user identifier gid ≠ gid∗, then the challenger outputs ⊥. In addition, if the adversary has already made
a registration query for gid∗ to authority aid, then the challenger also replies with ⊥. Otherwise, the
challenger retrieves (𝑐, 𝑘, (mpk0

, . . . mpk𝑐 ), aux) = D[aid]. Then, it samples

(pkaid,gid∗, skaid,gid∗) ← KeyGen(gpp, gid∗),
gid∗ ,𝑘 ∈ [0,ℓ ]) and skaid,gid∗ = (gid∗, {sk𝑖,𝑘,aid}𝑖 ∈𝐹

gid∗ ,𝑘 ∈ [0,ℓ ]). The challenger
where pkaid,gid∗ = ({pk𝑖,𝑘,aid}𝑖 ∈𝐹
register this key using the same procedure described above for registering a non-target-key. Afterwards it
updates

D[aid] = (𝑐 + 1, (𝑑, pk, sk, hsk), (mpk0

, . . . mpk𝑐, mpk𝑐+1), aux′),

where 𝑑 = 𝑐 +1, pk = pkaid,gid∗, and sk = skaid,gid∗. The challenger replies to A with (mpk𝑐+1
skaid,gid∗).

, aux′, pkaid,gid∗,

– Request update query: In a request update query, the adversary sends an authority identifier aid.
The challenger looks up (𝑐, (𝑑, pkgid∗, skgid∗), (ℎ, hskgid∗), (mpk0
, . . . , mpk𝑐 ), aux) = D[aid]. If 𝑑 = ⊥, the
challenger halts and returns 0. Otherwise, the challenger computes hsk′ ← UpdateKey(gpp, aux, pk) and
updates ℎ = 𝑐 and hsk = hsk′ in D[aid].

• Challenge phase: During the challenge phase, the adversary A makes an encryption query in the form of a pol-
icy (𝑆enc, 𝜑), a list of indices {𝑒aid}aid∈𝑆enc , and a message 𝑚. For each aid ∈ 𝑆enc, the challenger looks up D[aid] =
), auxaid). If for any 𝑖, 𝑒aid > 𝑐aid, output
(𝑐aid, (𝑑aid, pkaid,gid∗, skaid,gid∗), (ℎaid, hskaid,gid∗), (mpkaid,0
⊥. Otherwise, the challenger responds with the ciphertext ct ← Encrypt(gep, (𝑆enc, 𝜑), {(aid, mpkaid,𝑒aid
)}aid∈𝑆enc
𝑚) computed as follows:

, . . . , mpkaid,𝑐aid

,

– For each aid ∈ 𝑆enc, parse mpkaid,𝑒aid
– Let 𝑆 ′

= (ctr, mpkaid,0

, . . . mpkaid,ℓ ).

enc = {(aid, 𝑘) | aid ∈ 𝑆enc, 𝑘 ∈ [0, ℓ]} and 𝜑 ′ be the policy obtained by substituting each appearance

of attribute aid in 𝜑 with the clause (cid:0)(cid:212)𝑘 ∈ [0,ℓ ] (aid, 𝑘)(cid:1).

51

– Compute the ciphertext ct′ ← sRABE.Encrypt(gep, (𝑆 ′
– Set ct = (ct′, {(aid, ctraid)}aid∈𝑆enc).

enc

, 𝜑 ′), {((aid, 𝑘)mpkaid,𝑘 )} (aid,𝑘 ) ∈𝑆 ′

enc

, 𝑚).

Adversary A then replies with a set 𝑆 ⊆ 𝑆enc of authorities. The challenger evaluates the decryption algorithm
Decrypt(gpp, 𝑆, {(aid, skaid,gid∗, hskaid,gid∗)}aid∈𝑆,ct) as follows:

– For each aid ∈ 𝑆, check that 𝑑aid ≠ ⊥ and IsReady(𝑒aid, 𝑑aid, ℎaid) = 1. Otherwise, abort with output 0.
– Parse

skaid,gid∗ = (gid∗, {(𝑖, 𝑘, skaid,𝑖,𝑘 )}𝑖 ∈𝐹
hskaid,gid∗ = (ctraid,gid∗, 𝐹 ′

gid∗ ,𝑘 ∈ [0,ℓ ])
aid,gid∗, hskaid,gid∗,0, . . . hskaid,gid∗,ℓ ).

– For each aid ∈ 𝑆, let 𝑘aid to be the index of the most significant bit which ctraid and ctraid,gid differ (where

bits are 0-indexed starting from the least significant bit).

– If hskaid,gid∗,𝑘aid = ⊥, output 𝑚′ = ⊥. Otherwise, recall hskaid,gid∗,𝑘aid = {(𝑖, hskaid,𝑖,𝑘aid )}𝑖 ∈𝐹 ′
– Compute 𝑚′ = sRABE.Decrypt(sRABE.gpp, {skaid,𝑖∗,𝑘aid hskaid,𝑖∗,𝑘aid }aid∈𝑆, ct′).

aid,gid∗ .

If 𝑆 satisfies 𝜑 and 𝑚′ ≠ 𝑚, the challenger outputs 𝑏 = 1. Otherwise, the challenger outputs 𝑏 = 0.

We begin by showing the following invariant:
Lemma 6.7. Let aux = (ctraux, D0, D1, D2, mpk) be the auxiliary data for an arbitrary authority aid at any point in the
correctness game after the adversary has made a target-key registration query. Write mpk = (ctraux, mpk0
, . . . mpkℓ ).
Let pk∗
𝑖,𝑘 }𝑖 ∈𝐹gid,𝑘 ∈ [0,ℓ ]) be the target key the challenger sampled in the register-target-key query. Then
aid,gid∗, it holds that mpk𝑘 ′ was the output of a call to sRABE.Aggregate(gpp, ·) on a tuple of keys and user
for all 𝑖′ ∈ 𝐹 ′
𝑖′,𝑘 ′, gid∗) where 𝑘 ′ is the index of the most significant bit where D0 [gid∗] and
identifiers that included the target key (pk∗
ctraid differ.

gid = (gid∗, {pk∗

Proof. We prove Lemma 6.7 via induction. The base case corresponds to the state of the challenger immediately after
the adversary registers the target key. Let auxaid = (ctraid, D0, D1, D2, mpkaid) be the auxiliary data at the beginning
of the adversary’s first target-key registration query. We start by showing the invariant holds immediately following
the query:

• In a target-key registration query, algorithm A sends the user identifier gid∗ and the authority aid.

• The challenger runs KeyGen(gpp, gid∗). This is done by first computing 𝐹gid∗. Then, for each 𝑘 ∈ [0, ℓ]
𝑖,𝑘 ← sRABE.KeyGen(sRABE.gpp, 𝑖). This yields the public key

and 𝑖 ∈ 𝐹gid∗, the challenger computes pk∗
pk∗ = (gid, {(𝑖, 𝑘, pk∗
𝑖,𝑘 )}𝑖 ∈𝐹

gid∗ ,𝑘 ∈ [0,ℓ ]).

• Next, the challenger registers the key it just computed using RegPK(gpp, auxaid, gid∗, pk∗). By completeness of
ΠsRABE, we have that for all 𝑘 ∈ [0, ℓ], sRABE.IsValid(cid:0)sRABE.gpp, 𝑖, pk∗
𝑖,𝑘 ) = 1. Recall further that gid∗ has not
been registered to authority aid before (otherwise the target-key query aborts). Thus, D0 [gid∗] = ⊥ and RegPK
aid,gid∗ and sets D0 [gid∗] = ctraid before incrementing ctraid by one.
continues execution, where it computes 𝐹 ′

• Take any arbitrary 𝑖 ∈ 𝐹 ′

. This
means the (𝑘 ′)th bit is 1 in ctraid, as otherwise ctraid = 0 mod 2𝑘 ′+1 but 0 in D0 [gid∗]. By construction, this
means pk∗

aid,gid∗. Let 𝑘 ′ be the index of the most significant bit where ctraid = 0 mod 2𝑘 ′

𝑖,𝑘 ′ has been aggregated into mpk𝑘 ′ .

Next, we consider the auxiliary state auxaid after each subsequent non-target-key registration query made by A. Since
the only queries that affect auxaid are non-target-key registration queries, we ignore the encryption and decryption
queries in the following analysis.

52

• Let auxaid = (ctraid, D0, D1, D2, mpkaid) and mpkaid = (ctraid, mpkaid,0

, . . . , mpkaid,ℓ ) be the auxiliary state and
master public key at the time of the key-generation query. The inductive hypothesis is that the invariant
holds for auxaid: namely, mpkaid,𝑘 ′ was aggregated with pk∗
aid,gid∗ where 𝑘 ′ is the index of the most
significant differing bit between ctraid and D0 [gid∗].

𝑖,𝑘 ′ for 𝑖 ∈ 𝐹 ′

• In a non-target-key registration query, algorithm A sends a public key pk to be registered. First, if this key
fails the IsValid check or is associated with an existing user identifier, the challenger aborts and mpkaid is
unchanged. In this case, the inductive hypothesis continues to hold.

• Suppose pk passes all of the validity checks. Let 𝑘 ′′ be the index of the most significant bit for which ctraid + 1
(i.e., the value of the counter after pk is registered) differs from D0 [gid∗]. By Claim 6.5, 𝑘 ′ ≤ 𝑘 ′′. We now
consider two possibilities:

– Suppose 𝑘 ′ = 𝑘 ′′. This means that the (𝑘 ′)th bit of ctr and ctr + 1 are the same. Correspondingly, this
is unchanged by the registration

means that (ctraid mod 2𝑘 ′ ) + 1 < 2𝑘 ′
algorithm. Thus our inductive hypothesis is preserved.

. Thus, mpk′

= mpkaid,𝑘old

aid,𝑘old

– Suppose 𝑘 ′ < 𝑘 ′′. By Claim 6.5, this means that ctraid + 1 = 0 mod 2𝑘 ′′

. By construction, this means
the challenger will increment ctraid and invoke sRABE.Aggregate on all gid where D0 [gid] ∈ [ctraid −
2𝑘 ′′ + 1, ctraid]. Since gid was registered in mpk𝑘 ′ , this means D0 [gid∗] must have been in the range
[ctraid − 2 · 2𝑘 ′ + 1, ctraid − 2𝑘 ′ ]. Since 𝑘 ′′ ≥ 𝑘 ′ + 1, we conclude ctraid − 2𝑘 ′′ + 1 ≤ ctraid − 2 · 2𝑘 ′ + 1, and so
D[gid∗] ∈ [ctraid − 2𝑘 ′′ + 1, ctraid], and as such, will be aggregated in the updated mpk𝑘 ′′ . Once more, the
induction hypothesis holds.

The above argument shows that if the invariant holds at the beginning of a non-target-key registration query, then it
□
continues to hold after the query. Lemma 6.7 now follows by induction.

To complete the proof, we now argue if an adversary causes this scheme to output 1 in the multi-authority registered
ABE correctness game, then it has found some set of inputs which violates correctness of the underlying slotted
multi-authority registered ABE correctness. This follows from the following observations:

aid∈𝑆 𝐹 ′

• First, the set (cid:209)

aid,gid∗ is nonempty (i.e., there exists an index 𝑖∗ where 𝑖∗ ∈ (cid:209)

aid,gid∗). To see this,
recall that the access policy contains at most 𝑃 authorities. Each authority can register up to 𝐿 user identifiers.
Thus, the maximum number of user identifiers that can be registered to an authority appearing in the challenge
ciphertext is 𝐿 · 𝑃. Since (𝑋, F ) is (𝐿 · 𝑃)-cover-free, there exists an index 𝑖∗ ∈ 𝐹gid∗ and 𝑖∗ ∉ 𝐹gid for all other
aid,gid∗ for all aid ∈ 𝑆.
user identifiers gid registered with authorities aid ∈ 𝑆. By construction, this means 𝑖∗ ∈ 𝐹 ′
• If the attribute set 𝑆 satisfies the policy 𝜑, then the attribute set {(aid, 𝑘aid)}aid∈𝑆 satisfies policy 𝜑 ′. This also
follows by construction. Namely, each clause (cid:0)(cid:212)𝑘 ∈ [0,ℓ ] (aid, 𝑘)(cid:1) in 𝜑 ′ is fulfilled by any (aid, 𝑘), and in particular,
by (aid, 𝑘aid). Thus, 𝜑 ′ is satisfied as long as 𝜑 is satisfied by 𝑆.

aid∈𝑆 𝐹 ′

• For all aid ∈ 𝑆, the target identifier gid∗ is registered with master public key mpkaid,𝑘aid

. Since the correctness
game did not abort in the decryption step, for all aid ∈ 𝑆, it holds that 𝑑aid ≠ ⊥. Since this is only updated
in target-key queries, the adversary must have submitted a valid target-key registration query to aid. This
property now follows from Lemma 6.7.

• The helper decryption keys in D2 [gid∗, 𝑘aid] correspond to helper decryption keys of mpkaid,𝑘aid

. Furthermore,
hskaid,gid∗,𝑘aid ≠ ⊥. Observe that D2 [gid∗, 𝑘aid] is set when mpkaid,𝑘aid
is aggregated. In addition, it is never
updated, as subsequent calls to update mpkaid,𝑘aid
will be on disjoint intervals user identifiers. Next, observe
that since the challenger outputs 𝑏 = 1, it must be the case that IsReady(𝑒aid, 𝑑aid, ℎaid) = 1 for all aid ∈ 𝑆. This
means ℎ ≥ 2

aid = 2𝑘aid , and thus, was updated after D2 [gid∗, 𝑘aid] was set.

𝑘𝑑

aid

,ℎ

Taken together, we can see that for all aid ∈ 𝑆, the master public key mpkaid,𝑘aid
keys hskaid,𝑖∗,𝑘aid are generated by invoking Aggregate with input (gid∗, pkaid,𝑖∗,𝑘aid
keys for slot 𝑖∗). Furthermore, pkaid,𝑖∗,𝑘aid

and the associated helper decryption
) (and taking the helper decryption
is a valid key (as otherwise RegPK does not aggregate it). Moreover,

53

sRABE.Decrypt was invoked on a set of authorities that satisfy the access policy, so if the correctness experiment
returned 1, it must be the case that sRABE.Decrypt returned a message 𝑚′ ≠ 𝑚. This violates correctness of the
□
underlying slotted scheme.

Theorem 6.8 (Compactness). Suppose ΠsRABE is compact. Then Construction 6.4 is compact.

Proof. Observe that the master public key mpk simply consists of an ℓ-bit counter indicating the current number
of registered users along with ℓ + 1 master public keys mpk0
, . . . , mpkℓ for the underlying slotted scheme. Since
each mpk𝑖 is a public key for a slotted scheme with |𝑋 | slots supporting 𝑃 · ℓ authorities, the length of each mpk𝑖 is
bounded by poly(𝜆, log |𝑋 |, 𝑃 · ℓ) by compactness of ΠsRABE. Since |𝑋 |, 𝑃 ∈ poly(𝜆), ℓ = log 𝐿, the overall size of each
mpk is bounded by poly(𝜆, log 𝐿). The compactness of the global encryption parameters follows similarly from the
□
compactness of the underlying slotted scheme.

Theorem 6.9 (Polylogarithmic Update Efficiency). The IsReady predicate in Eq. (4.1) satisfies the polylogarithmically-
efficiency requirements from Remark 4.4.

Proof. We consider each requirement separately:

• Observe that if 𝑒 ≥ 𝑑, then 𝑘𝑒,𝑑 is a bit which 𝑒 = 1. Thus 2𝑘𝑒,𝑑 ≤ 𝑒, so if ℎ ≥ 𝑒, IsReady is satisfied.

• Consider the intervals [1, 1], [2, 3], . . . , [2𝑖 −1, 2𝑖 − 1] of successive powers of 2. First, we can see [𝐿] =
(cid:208)𝑖 ∈ [ ⌈log 𝐿+1⌉ ] [2𝑖 −1, 2𝑖 −1]. Fix some ℎ ∈ [2𝑖 −1, 2𝑖 −1]. Since 𝑒 ≤ 2𝑖 −1, the most significant bit of 𝑒 which has value
1 must be at most bit 𝑖 − 1. Thus, 𝑘𝑒,𝑑 ≤ 𝑖 − 1, and so 2𝑘𝑒,𝑑 ≤ 2𝑖 −1 ≤ ℎ. We conclude that IsReady(𝑒, 𝑑, ℎ) = 1. □

Theorem 6.10 (Security). Suppose ΠsRABE is secure. Then Construction 6.4 is secure.

Proof. Suppose there is an adversary A that breaks security of the multi-authority registered ABE scheme. We use
A to construct an efficient algorithm B for the underlying slotted scheme:

• Setup phase: Algorithm B starts running A on security parameter 1𝜆. Algorithm A outputs the number of

slots 1𝐿 and the maximum policy size 1𝑃 . Algorithm B then proceeds as follows:

– As in the construction, we assume without loss of generality that 𝐿 = 2ℓ is a power of two.
– Algorithm B instantiates an (𝐿 · 𝑃)-cover free family of sets (𝑋, F ) where |F | ≥ 2𝜆 exactly as in

Construction 6.4. Let 𝑓 : GID → F be the associated injective mapping.

– Algorithm B initializes dictionaries D0 to map authorities aid to their state and master public key, D1 to
map public keys of the underlying slotted scheme pk𝑖 to their challenger-assigned counter value ctr, D2
to map (aid, gid) pairs to the associated public keys that were registered, and D3 to map master public
keys mpk to the set of public keys and user identifiers with which they were associated.

– Algorithm B defines RegPK′, which behaves exactly as RegPK. However, after each invocation of

(mpk, {hsk}) ← sRABE.Aggregate(sRABE.gpp, (gid1

, pk1), . . . , (gid|𝑋 |

, pk|𝑋 | )),

it sets D3 [mpk] = (cid:0)(D1 [pk1], gid1

, pk1), . . . , (D1 [pk|𝑋 | ], gid|𝑋 |

, pk|𝑋 | )(cid:1).

– Algorithm B sends the slot count 1|𝑋 | and the maximum policy size 1𝑃 · (ℓ+1) to the challenger and receives

global public parameters sRABE.gpp and the encryption parameters sRABE.gep.

– For each slot index 𝑗 ∈ 𝑋 and each 𝑘 ∈ [0, ℓ], algorithm B submits a key-generation query on index 𝑘 to

the challenger. The challenger responds with (ctr′
𝑗,𝑘

, pk′

𝑗,𝑘 ). Algorithm B updates D1 [pk′

𝑗,𝑘 ] = ctr′
𝑗,𝑘

– Algorithm B sets

gpp = (sRABE.gpp, 𝑓 , {( 𝑗, 𝑘, pk′

𝑗,𝑘 )} 𝑗 ∈𝑋 ,𝑘 ∈ [0,ℓ ])

and gep = sRABE.gep. It gives (gpp, gep) to A.

• Pre-challenge query phase: Algorithm B simulates the queries made by A as follows:

54

– Register honest key query: When algorithm A makes a registration query on an authority aid and
user identifier gid, algorithm B first computes 𝐹gid. Then, for each 𝑖 ∈ 𝐹gid and 𝑘 ∈ [0, ℓ], it makes a key-
generation query on index 𝑖 to the challenger and receives (ctr𝑖,𝑘, pk𝑖,𝑘 ). Algorithm B sets D1 [pk𝑖,𝑘 ] = ctr𝑖,𝑘
and constructs pkgid = (gid, {(𝑖, 𝑘, pk𝑖,𝑘 )}𝑖 ∈𝐹gid,𝑘 ∈ [0,ℓ ]). Algorithm B then looks up (mpk, aux) = D0 [aid]
and computes

(mpk′, aux′) ← RegPK′ (gpp, aux, gid, pkgid).
Algorithm B updates D0 [aid] = mpk′, aux′, D2 [aid, gid] = pkgid and returns (mpk′, aux′, pkgid) to A.
– Register corrupt key query: When algorithm A makes a corrupted registration query on authority aid,
user identifier gid, and public key pkgid, algorithm B first looks up (mpk, aux) = D0 [aid]. Then it computes
(mpk′, aux′) ← RegPK′ (gpp, aux, gid, pkgid). Parsing pkgid = (gid, {(𝑖, 𝑘, pk𝑖,𝑘 )}𝑖 ∈𝐹gid,𝑘 ∈ [0,ℓ ]), algorithm
B sets D1 [pk𝑖,𝑘 ] = ⊥ for all 𝑖 ∈ 𝐹gid and 𝑘 ∈ [0, ℓ]. Finally, algorithm B updates D0 [aid] = (mpk′, aux′)
and responds with (mpk′, aux′, pkgid) to A.

– Corrupt honest key query: When algorithm A makes a corruption query on authority aid and user
identifier gid, algorithm B looks up pkgid = D2 [aid, gid], and parses pkgid = (gid, {pk𝑖,𝑘 }𝑖 ∈𝐹gid,𝑘 ∈ [0,ℓ ]).
For each 𝑖 ∈ 𝐹gid and 𝑘 ∈ [0, ℓ], algorithm B makes a key-corruption query on ctr𝑖,𝑘 = D1 [pk𝑖,𝑘 ] to the
challenger and receives sk𝑖,𝑘 . Algorithm B responds with skgid = (gid, {(𝑖, 𝑘, sk𝑖,𝑘 )}𝑖 ∈𝐹gid,𝑘 ∈ [0,ℓ ]).

• Challenge phase: When algorithm A makes a challenge query with messages (𝜇∗
0

algorithm B makes a challenge query of its own as follows:

, 𝜇∗

1) and a policy (𝑆enc, 𝜑),

– First, algorithm B defines the challenge authority set to be 𝑆 ′

enc = {(aid, 𝑘)}aid∈𝑆enc,𝑘 ∈ [0,ℓ ]. It defines the
challenge policy 𝜑 ′ by replacing each appearance of attribute aid in 𝜑 with the clause (cid:0)(cid:212)𝑘 ∈ [0,ℓ ] (aid, 𝑘)(cid:1).
Algorithm B outputs the challenge policy (𝑆 ′

– Next, for each aid ∈ 𝑆enc, algorithm B looks up (mpkaid

It parses mpkaid =
, . . . , mpkaid,ℓ ). For each aid ∈ 𝑆enc and 𝑘 ∈ [0, ℓ], algorithm B specifies the tuple

(ctraid, mpkaid,0
D3 [mpkaid,𝑘 ] as the set of keys associated with authority (aid, 𝑘).

enc

, 𝜑 ′) and the messages 𝜇∗
0
, auxaid) = D0 [aid].

, 𝜇∗
1.

The challenger replies with a ciphertext ct′. Algorithm B replies to A with ct = (ct′, {(aid, ctraid)}aid∈𝑆enc).

• Post-challenge query phase: Algorithm B answers the post-challenge queries using the same procedure as

the pre-challenge queries.

• Output phase: At the end of the game, algorithm A outputs a bit 𝑏′ ∈ {0, 1}, which B also outputs.

We will observe that if A is an admissible adversary for the non-slotted multi-authority registered ABE security
game, then algorithm B is an admissible adversary for the slotted security game. Recall that A is admissible if there
does not exist a user identifier gid∗ such that the set of corrupted attributes satisfy policy 𝜑. We will show that a
non-admissible adversary B corresponds to a non-admissible A (which would be a contradiction). Suppose that B
submits a sequence of queries such that there exists gid∗ for which the set of corrupted attributes 𝑆 ′
gid∗ satisfies 𝜑 ′.
Let 𝑆gid∗ = {aid | (aid, 𝑘) ∈ 𝑆 ′
gid∗ }. By construction of B, this can only happen if A made a registration query on
(gid∗, aid). We consider two cases:

• Suppose adversary A made an honest-key registration query on (gid∗, aid). Suppose B returns key pkgid∗ =
(gid∗, {(𝑖, 𝑘, pk𝑖,𝑘 )}𝑖 ∈𝐹
gid∗ ,𝑘 ∈ [0,ℓ ]). Observe that since each pk𝑖,𝑘 is set to its corresponding counter value, these
keys will correspond to uncorrupted keys in mpkaid so long as B does not submit a corruption query on them,
which can only occur through A making a corrupt-key query on (gid∗, aid). In this case, this would also
corrupt (gid∗, aid) for B.

• Suppose adversary A made a corrupted-key registration query on (gid∗, aid). Observe in this case, the key
pkgid∗ = (gid∗, {(𝑖, 𝑘, pk𝑖,𝑘 )}𝑖 ∈𝐹
gid∗ ,𝑘 ∈ [0,ℓ ]) submitted by A has D1 [pk𝑖,𝑘 ] set to ⊥. As such, when B constructs
the challenge query, these slots will have counter value set to ⊥, meaning they are also be corrupted in B’s
challenge as well.

55

gid∗ satisfies 𝜑 ′, then 𝑆gid∗ satisfies 𝜑, in
Observe that in either case, aid ∈ 𝑆gid∗. Finally, by construction of 𝜑 ′, if 𝑆 ′
which case adversary A is also not admissible, as required. Finally, algorithm B perfectly simulates an execution of
the registered ABE security game for A, so taken together, we can conclude that assuming security of the underlying
□
ΠsRABE scheme, the above construction is a secure multi-authority registered ABE scheme.

7 Multi-Authority Registered ABE from Obfuscation

In this section, we show how to construct an adaptively-secure multi-authority registered ABE supporting monotone
Boolean circuit policies for an unbounded number of users using indistinguishability obfuscation (𝑖O) [BGI+01],
function-binding hash functions [FWW23], computational secret sharing (CSS) for monotone Boolean circuits
[Yao89, VNS+03], and non-committing encryption [CFGN96]. We note these primitives are all implied by 𝑖O together
with (leveled) homomorphic encryption.

7.1 Building Blocks

We start by recalling the definitions of the building blocks we use in our construction.

Definition 7.1 (Indistinguishability Obfuscation [BGI+01, GGH+13]). Let C = {C𝜆 }𝜆∈N be a family of polynomial-size
circuits. An indistinguishability obfuscator 𝑖O is an efficient algorithm that takes as input the security parameter 𝜆, a
circuit 𝐶 ∈ C𝜆 and outputs a circuit 𝐶 ′. An 𝑖O scheme should satisfy the following properties:

• Functionality-preserving: For all security parameters 𝜆 ∈ N, all 𝐶 ∈ C𝜆, and all inputs 𝑥, we have that

𝐶 ′ (𝑥) = 𝐶 (𝑥) where 𝐶 ′ ← 𝑖O (1𝜆, 𝐶).

• Security: For all efficient (possibly non-uniform) adversaries A = (Samp, A′), there exists a negligible function

negl(·) such that the following holds: if for all security parameters 𝜆 ∈ N,

Pr[∀𝑥, 𝐶0(𝑥) = 𝐶1(𝑥) : (𝐶0, 𝐶1, st) ← Samp(1

𝜆)] = 1 − negl(𝜆),

then

(cid:12)
(cid:12) Pr[A′ (st, 𝑖O (1

𝜆, 𝐶0)) = 1] − Pr[A′ (st, 𝑖O (1

𝜆, 𝐶1)) = 1](cid:12)

(cid:12) = negl(𝜆),

where (𝐶0, 𝐶1, st) ← Samp(1𝜆).

Definition 7.2 (Function Binding Hash Function [FWW23]). Let 𝜆 be a security parameter. A function binding (FB)
hash function with block length ℓblk = ℓblk (𝜆), output length ℓout = ℓout (𝜆), function class F = {F𝜆 }𝜆∈N where F𝜆
consists of functions 𝑓 : ({0, 1}ℓblk )∗ → {0, 1}ℓout , hash length ℓhash = ℓhash (𝜆), and opening length ℓopen = ℓopen (𝜆) is a
tuple of efficient algorithms ΠFB = (Setup, SetupBinding, Hash, Open, Verify) with the following syntax:

• Setup(1𝜆, 𝑁 ) → hk: On input the security parameter 𝜆, and the bound on the number of blocks 𝑁 ≤ 2𝜆 (in

binary), the setup algorithm outputs a hash key hk.

• SetupBinding(1𝜆, 𝑁 , 𝑓 ) → hk: On input the security parameter 𝜆, a bound on the number of blocks 𝑁 ≤ 2𝜆 (in

binary), and a function 𝑓 ∈ F𝜆 the setup algorithm outputs a hash key hk.

• Hash(hk, x) → ℎ: On input the hash key hk and a message x = (𝑥1, . . . , 𝑥𝑛) ∈ ({0, 1}ℓblk)𝑛 for some 𝑛 ≤ 𝑁 , the

hash algorithm deterministically outputs a hash ℎ ∈ {0, 1}ℓhash.

• Open(hk, x, 𝑖) → 𝜋𝑖 : On input the hash key hk, an input x ∈ ({0, 1}ℓblk )𝑛, and an index 𝑖 ∈ [𝐿], the open

algorithm outputs an opening 𝜋𝑖 ∈ {0, 1}ℓopen .

• Verify(hk, ℎ, 𝑆, {(𝑖, 𝑥𝑖, 𝜋𝑖 )}𝑖 ∈𝑆 ) → {0, 1}: On input the hash key hk, a hash value ℎ ∈ {0, 1}ℓhash, a set of indices
𝑆 ⊆ [𝑁 ], and the values 𝑥𝑖 ∈ {0, 1}ℓblk , and openings 𝜋𝑖 ∈ {0, 1}ℓopen associated with said indices, the verification
algorithm outputs a bit 𝑏 ∈ {0, 1} indicating whether it accepts or rejects.

We require the following properties:

56

• Correctness: For all security parameters 𝜆 ∈ N, all block sizes ℓblk = ℓblk (𝜆), all integers 𝑁 ∈ N, all index sets

𝑆 ⊆ [𝑛] for any 𝑛 ≤ 𝑁 , and any x ∈ ({0, 1}ℓblk )𝑁 ,

Verify(hk, ℎ, 𝑆, {(𝑖, 𝑥𝑖, 𝜋𝑖 )}𝑖 ∈𝑆 ) = 1 :

Pr








hk ← Setup(1𝜆, 𝑁 )
ℎ ← Hash(hk, x)
𝜋𝑖 ← Open(hk, x, 𝑖)

= 1.








• Computational function hiding: For a bit 𝑏 ∈ {0, 1} and an adversary A, define the function hiding game as

follows:

1. On input the security parameter 1𝜆, algorithm A outputs the number of blocks 𝑁 ∈ N (in binary) and a

function 𝑓 ∈ F𝜆.

2. The challenger samples hk0 ← Setup(1𝜆, 𝑁 ), hk1 ← SetupBinding(1𝜆, 𝑁 , 𝑓 ) and gives hk𝑏 to A.
3. Algorithm A outputs a bit 𝑏′ ∈ {0, 1}, which is also the output of the experiment.

We require that for all efficient adversaries A, there exists a negligible function negl(·) such that for all 𝜆 ∈ N,

|Pr[𝑏′ = 1 : 𝑏 = 0] − Pr[𝑏′ = 1 : 𝑏 = 1] | = negl(𝜆)

in the function hiding game.

• Statistically function binding: For a security parameter 𝜆, we say that a hash key hk is (statistically) function
binding on a function 𝑓 ∈ F𝜆 if for all inputs x ∈ ({0, 1}ℓblk )𝑛 and setting ℎ = Hash(hk, x), there does not exist
a set 𝑆 ⊆ 𝑁 and {(𝑥 ∗

𝑖 )}𝑖 ∈𝑆 where

𝑖 , 𝜋 ∗

– Verify(hk, ℎ, 𝑆, {(𝑖, 𝑥 ∗
– For all x′ such that 𝑥 ′

𝑖 , 𝜋 ∗
𝑖 = 𝑥 ∗

𝑖 )}𝑖 ∈𝑆 ) = 1

𝑖 , 𝑓 (x′) ≠ 𝑓 (x).

We say a scheme ΠFB is statistically function binding if there exists a negligible function negl(·) such that for
all 𝜆 ∈ N, 𝑁 ≤ 2𝜆, and all 𝑓 ∈ F𝜆,

Pr[hk is function binding for 𝑓 : hk ← SetupBinding(1

𝜆, 𝑁 , 𝑓 )] = 1 − negl(𝜆).

• Succinctness: The hash length ℓhash and opening length ℓopen are fixed polynomials in the security parameter

𝜆 (and independent of 𝑁 ).

In this work, we consider function-binding hash functions for the family of unique-block-selection predicates, which
we define below:
Definition 7.3 (Unique Block Selection). Let ℓblk = ℓblk(𝜆) be an input length parameter and 𝑔 : {0, 1}ℓblk → {0, 1} be
a predicate. We say a function 𝑓𝑔 is a unique-block-selection function if it can be written as

𝑓𝑔 (𝑥1, . . . , 𝑥𝑛) =

if 𝑔(𝑥𝑖 ) = 1 and ∀𝑗 ≠ 𝑖 ∈ [𝑛] : 𝑔(𝑥 𝑗 ) = 0

(cid:40)𝑥𝑖
⊥ otherwise.

We say F = {F𝜆 }𝜆∈N is the class of all unique block selection functions with input length ℓblk = ℓblk(𝜆) and predicate
size 𝑠 = 𝑠 (𝜆) if F𝜆 contains all functions 𝑓𝑔 : {0, 1}ℓblk → {0, 1} where the function 𝑔 can be computed by a Boolean
circuit of size 𝑠.

In Appendix C, we show how to construct a function-binding hash function for the class of unique-block-selection
predicates (where the predicates 𝑔 can be computed by polynomial-size Boolean circuits) using leveled homomorphic
encryption. Our construction follows the same approach as that used to construct somewhere statistically binding
hash functions [HW15] and function-binding hash functions for disjuctions of block-wise functions [FWW23].

57

Definition 7.4 (Non-Committing Encryption [CFGN96]). Let 𝜆 be a security parameter. A (weak)-non-committing
encryption scheme with message space M = {M𝜆 }𝜆∈N is a tuple of efficient algorithms ΠNCE = (KeyGen, Encrypt,
Decrypt, CTSim, RSim) with the following syntax:

• KeyGen(1𝜆) → (pk, sk): On input the security parameter 𝜆, the key-generation algorithm outputs a public key

pk and secret key sk.

• Encrypt(pk, 𝑚) → ct: On input a public key pk and a message 𝑚 ∈ M, the encryption algorithm outputs a

ciphertext ct.

• Decrypt(sk, ct) → 𝑚: On input a secret key sk and a ciphertext sk, the encryption algorithm outputs a message

𝑚 (which could be a special symbol ⊥).

• CTSim(1𝜆) → (pk, ct, td): On input the security parameter 𝜆, the ciphertext-simulation algorithm outputs a

simulated public key pk, a simulated ciphertext ct, along with a trapdoor td.

• RSim(td, 𝑚) → 𝑟 : On input a trapdoor td and a message 𝑚, the randomness-simulation algorithm outputs a

string 𝑟 ∈ {0, 1}𝜌 . Here, 𝜌 = 𝜌 (𝜆) is the number of bits of randomness the KeyGen algorithm takes.

We require ΠNCE satisfy the following properties:

• Correctness: For all security parameters 𝜆, all messages 𝑚 ∈ M, we have that

(cid:20)

Pr

Decrypt(sk, ct) = 𝑚 :

(pk, sk) ← KeyGen(1𝜆)
ct ← Encrypt(pk, 𝑚)

(cid:21)

= 1.

• Simulatability: For a bit 𝑏 ∈ {0, 1} and an adversary A, we define the simulation security experiment as

follows:

1. If 𝑏 = 0, the challenger samples randomness 𝑟 r← {0, 1}𝜌 and computes (pk, sk) = KeyGen(1𝜆; 𝑟 ). If 𝑏 = 1,

it samples (pk, ct, td) ← CTSim(1𝜆). It sends pk to A.

2. Algorithm A outputs a message 𝑚 ∈ M.
3. If 𝑏 = 0, the challenger computes ct ← Encrypt(pk, 𝑚). If 𝑏 = 1, it computes 𝑟 ← RSim(td, 𝑚). The

challenger replies to A with (ct, 𝑟 ).

4. Algorithm A responds with a bit 𝑏′, which is the output of the experiment.

We require that for all efficient adversaries A, there exists a negligible function negl(·) such that for all 𝜆 ∈ N,

|Pr[𝑏′ = 1 : 𝑏 = 0] − Pr[𝑏′ = 1 : 𝑏 = 1] | = negl(𝜆)

in the simulatability game.

Weak non-committing encryption can be constructed from any simulatable public-key encryption scheme [DN00],
which in turn can be constructed from most number theoretic assumptions, including the decisional Diffie-Hellman
(DDH) assumption over pairing free groups [DN00] or the learning with errors (LWE) assumption [GPV08].

Definition 7.5 (Computational Secret Sharing for Monotone Circuits [Yao89, VNS+03]). Let 𝜆 be a security parameter.
A computational secret sharing (CSS) scheme for monotone Boolean circuits with secret space S = {S𝜆 }𝜆∈N is a pair
of efficient algorithms ΠCSS = (Share, Recon) with the following syntax:

• Share(1𝜆, 𝐶, 𝑠) → (sh1, . . . , sh𝑛): On input the security parameter 𝜆, a monotone Boolean circuit 𝐶 : {0, 1}𝑛 →
{0, 1}, and a secret 𝑠 ∈ S𝜆, the share algorithm outputs a set of shares (sh1, . . . , sh𝑛), where sh𝑖 is the “share”
associated with the 𝑖th input to 𝐶.

• Recon(𝐶, 𝑥, {(𝑖, sh𝑖 )}𝑖:𝑥𝑖 =1) → 𝑠: On input a Boolean circuit 𝐶 : {0, 1}𝑛 → {0, 1}, an input 𝑥 ∈ {0, 1}𝑛, and a set

of shares {(𝑖, sh𝑖 )}𝑖:𝑥𝑖 =1, the reconstruction algorithm outputs a secret 𝑠.

58

We require ΠCSS satisfy the following properties:

• Correctness: For all security parameters 𝜆 ∈ N, secrets 𝑠 ∈ S𝜆, and all monotone Boolean circuits 𝐶 : {0, 1}𝑛 →

{0, 1}, and inputs 𝑥 ∈ {0, 1}𝑛 where 𝐶 (𝑥) = 1, we have that

Pr[Recon(𝐶, 𝑥, {(𝑖, sh𝑖 )}𝑖:𝑥𝑖 =1) = 𝑠 : (sh1, . . . , sh𝑛) ← Share(1

𝜆, 𝐶, 𝑠)] = 1

• Adaptive security: For a bit 𝑏 ∈ {0, 1} and an adversary A, define the adaptive secret sharing security game

as follows:

1. On input the security parameter 1𝜆, algorithm A chooses a monotone Boolean circuit 𝐶 : {0, 1}𝑛 → {0, 1}

and a pair of secrets 𝑠0, 𝑠1 ∈ S𝜆.

2. The challenger samples (sh1, . . . , sh𝑛) ← Share(1𝜆, 𝐶, 𝑠𝑏).
3. The adversary can now adaptively request shares from the challenger. Namely, the adversary can send an

index 𝑖 ∈ [𝑛] to the challenger and the challenger replies with the associated share sh𝑖 .

4. At the end of the game, the adversary A outputs a bit 𝑏′ ∈ {0, 1}, which is the output of the experiment.
Let 𝑥 ∈ {0, 1}𝑛 be the bit-vector where 𝑥𝑖 = 1 for all indices 𝑖 ∈ [𝑛] on which the adversary A requested a share.
We say the adversary A is admissible if 𝐶 (𝑥) = 0. Then, the secret sharing scheme satisfies adaptive security if
for all efficient and admissible adversaries A, there exists a negligible function negl(·) such that for all 𝜆 ∈ N,

|Pr[𝑏′ = 1 : 𝑏 = 0] − Pr[𝑏′ = 1 : 𝑏 = 1] | = negl(𝜆)

in the adaptive security game.

The works of [Yao89, VNS+03] showed how to construct statically secure computational secret sharing schemes from
public-key encryption. In the static security setting, the adversary has to commit to the shares it wants to see at the
beginning of the experiment. A recent work of Lu and Waters [LW25] show how to generically lift a statically-secure
computational secret sharing scheme into an adaptively-secure scheme (with an overhead that is quadratic in the
number of parties).

7.2 Slotted Multi-Authority Registered ABE for Monotone Boolean Circuits

Similar to our pairing-based construction from Section 5, we first show how to construct a “slotted” version of
our multi-authority registered ABE scheme using indistinguishability obfuscation (and the additional primitives
described above). Then, we can apply a generic transformation (e.g., Construction 6.4) to obtain the general notion
(Definition 4.1). Note that unlike our pairing-based construction (Construction 5.1), our obfuscation-based scheme
does not require that users register to the same slot across different authorities. In fact, the key-generation procedure
in our obfuscation-based scheme will not require keys to be generated with respect to a slot. This means we can avoid
the need for cover-free sets when lifting to the unslotted scheme. This is important to be able to support an unbounded
number of users (recall that the use of cover-free sets in Construction 5.1 imposed a bound on the maximum number
of parties). In Appendix B, we describe a slimmed-down version of the slotted-to-unslotted transformation that does
not rely on cover-free sets (under the assumption that the underlying slotted scheme does not require users to have a
common slot when registering to different authorities).

Construction 7.6 (Slotted Multi-Authority Attribute-Based Registration-Based Encryption.). Let 𝜆 be a security
parameter. Let AU = {AU𝜆 }𝜆∈N be a universe of authority identifiers. Let M𝜆 = {0, 1}𝜆 and GID𝜆 = {0, 1}𝜆. Let
Φ = {Φ𝜆 }𝜆∈N be a family of access policies where Φ𝜆 consists of access policies (𝑆enc, 𝐶) where 𝐶 : 2|𝑆enc | → {0, 1} is
an arbitrary monotone Boolean circuit. Our construction relies on the following primitives.

• Let 𝑖O be a secure indistinguishability obfuscation scheme for general Boolean circuits.

• Let ΠCSS = (CSS.Share, CSS.Recon) be a computational secret sharing scheme with secret space S = {S𝜆 }𝜆∈N
where S𝜆 = {0, 1} for all 𝜆 ∈ N. We write |S| to denote the share size for ΠCSS. Note that |S| is a function of the
security parameter 𝜆.

59

• Let ΠNCE = (NCE.KeyGen, NCE.Encrypt, NCE.Decrypt, NCE.CTSim, NCE.RSim) be a non-committing encryp-
tion scheme with message space MNCE = {0, 1} |S| . Let 𝜌 be the randomness complexity of NCE.KeyGen and
|pkNCE| be the size of the public keys for ΠNCE. Note that 𝜌 = 𝜌 (𝜆) and |pkNCE| are both functions of the
security parameter 𝜆.

• For a parameter 𝑅 ∈ N, let H𝑅 = {𝐻𝑅 : {0, 1}𝜆 → [𝑅]} be a family of universal hash families. We assume that

the functions in {H𝑅′ }𝑅′ ≤𝑅 can be computed by a Boolean circuit of size 𝑠 H (𝑅).

• Let ΠFB = (FB.Setup, FB.SetupBinding, FB.Hash, FB.Open, FB.Verify) be a a function-binding hash for the
family of unique-block-selection predicates (Definition 7.3) with block length ℓblk = 𝜆 + |pkNCE| and predicate
size 𝑠 = 𝑠 H (2𝜆) + 2𝜆.

We construct a slotted multi-authority registered ABE scheme ΠsMA-RABE = (GlobalSetup, KeyGen, Aggregate,
Encrypt, Decrypt) with authority identifiers AU, user identifier space GID = {GID𝜆 }𝜆∈N, message space
M = {M𝜆 }𝜆∈N, and policy family Φ as follows:

• GlobalSetup(1𝜆, 𝐿): On input the security parameter 𝜆 and the number of slots 𝐿 (in binary), the setup algorithm

runs hk ← FB.Setup(1𝜆, 𝐿) and outputs the global public parameters gpp = hk.5

• KeyGen(gpp): On input the global public parameters gpp, the key-generation algorithm samples 𝑟 r← {0, 1}𝜌

and (pkNCE

, skNCE) ← NCE.KeyGen(1𝜆; 𝑟 ). It outputs the public key pk = pkNCE and secret key sk = 𝑟 .

• IsValid(gpp, pk): On input the global public parameters gpp, and a public key pk, the validation algorithm

outputs 1 as long as |pk| = |pkNCE|.

• Aggregate(gpp, (gid1

, pk1), . . . , (gid𝐿, pk𝐿)): On input the global public parameters gpp = hk and 𝐿 user identi-

fiers gid𝑖 and associated public keys pk𝑖 , the aggregation algorithm computes the master public key

mpk = ℎaid = FB.Hash(hk, ((gid1

, pk1), . . . , (gid𝐿, pk𝐿))).

Here we treat each pair (gid𝑖, pk𝑖 ) as a binary string of length {0, 1}𝜆+|pkNCE | . Then, for each user 𝑖 ∈ [𝐿], the
aggregation algorithm computes openings

𝜋𝑖 ← FB.Open(cid:0)hk, (cid:0)(gid1

, pk1), . . . , (gid𝐿, pk𝐿)(cid:1), 𝑖(cid:1).

It sets the helper secret key to hsk𝑖 = (𝑖, gid𝑖, pk𝑖, 𝜋𝑖 ). Finally, it outputs mpk and hsk𝑖 for all 𝑖 ∈ [𝐿].

• Encrypt(gpp, (𝑆enc, 𝐶), {(aid, mpkaid)}aid∈𝑆enc

, 𝜇): On input global public parameters gpp = hk, a set of author-
ities 𝑆enc, a monotone Boolean circuit 𝐶 : 2|𝑆enc | → {0, 1}, the public key mpkaid for each aid ∈ 𝑆enc, and a
message 𝜇 ∈ {0, 1}𝜆, the encryption algorithm defines the following program:

5Since the size of the global public parameters scales polylogarithmically with the number of users, there is no need to distinguish between the
global public parameters gpp and the encryption parameters gep. For simplicity, when describing our scheme, we can always take gep = gpp.
Thus, when describing (and analyzing) the scheme, we always substitute gep with gpp.

60

Constants: Hash key hk, set 𝑆enc, master public keys {(aid, mpkaid)}aid∈𝑆enc, a monotone Boolean circuit
𝐶 : 2𝑆enc → {0, 1}, and a message 𝜇 ∈ {0, 1}𝜆

Inputs: A decryption set 𝑆 ⊆ 𝑆enc and for each aid ∈ 𝑆, a secret key skaid and a helper decryption key
hskaid.

1. For each aid ∈ 𝑆, let mpkaid = ℎaid, skaid = 𝑟aid, and hskaid = (𝑖aid, gidaid
2. Output 𝜇 if the following checks pass:

, pkaid

, 𝜋aid).

– 𝐶 (𝑆) = 1.
– There exists gid∗ = gidaid for all aid ∈ 𝑆.
– FB.Verify(hk, ℎaid, 𝑆ind, {(𝑖aid, (gid∗, pkaid), 𝜋aid)}aid∈𝑆 ) = 1 where 𝑆ind = {𝑖aid | aid ∈ 𝑆 }.
– For each aid ∈ 𝑆, pkaid = pk′
If any of the checks fail, output ⊥.

aid) = NCE.KeyGen(1𝜆; 𝑟aid).

aid where let (pk′

, sk′

aid

Figure 1: Program Embed[hk, 𝑆enc, {(aid, mpkaid)}aid∈𝑆enc

, 𝐶, 𝜇].

, 𝐶, 𝜇] is padded to the maximum size of any
We assume that the circuit Embed[gpp, 𝑆enc, {(aid, mpkaid)}aid∈𝑆enc
program that appears in the proof of Theorem 7.11. The encryption algorithm then computes the obfuscated
program 𝐶 ′ ← 𝑖O (1𝜆, Embed[hk, 𝑆enc, {(aid, mpkaid)}aid∈𝑆enc

, 𝐶, 𝜇]) and outputs ct = 𝐶 ′.

• Decrypt(𝑆, {(aid, skaid, hskaid)}aid∈𝑆, ct): On input the attribute set 𝑆, the secret keys skaid and helper de-
cryption keys hskaid for attributes aid ∈ 𝑆, and a ciphertext ct = 𝐶 ′, the decryption algorithm outputs
𝜇 = 𝐶 ′ (𝑆, {(aid, skaid, hskaid)}aid∈𝑆 ).

Theorem 7.7 (Completeness). Construction 7.6 satisfies completeness.

Proof. Since the IsValid function outputs 1 on any public key of length |pkNCE|, and by definition |pkNCE| is the size
□
of NCE public keys, IsValid outputs 1 on any pk in the support of KeyGen.

Theorem 7.8 (Correctness). If 𝑖O is correct and ΠFB is complete, then Construction 7.6 is correct.

Proof. Take any 𝜆, 𝐿 ∈ N, any decryption index 𝑗 ∗ ∈ [𝐿], and any gpp = hk in the support of GlobalSetup. Take any
policy (𝑆enc, 𝐶) and decryption set 𝑆 ∗ ⊆ 𝑆enc where 𝐶 (𝑆 ∗) = 1. Take any target user identifier gid∗ ∈ GID𝜆 and
any collection of key-pairs (pkaid,𝑗 ∗, skaid,𝑗 ∗) in the support of KeyGen(1𝜆) for aid ∈ 𝑆 ∗. Take any collection of user
identifiers {( 𝑗, aid, gid𝑗,aid)} ( 𝑗,aid) ∈ [𝐿]\{ 𝑗 ∗ }×𝑆enc and for each aid ∈ 𝑆enc, let

(mpkaid

, hsk1,aid, . . . , hsk𝐿,aid) = Aggregate(gpp, {( 𝑗, gid𝑗,aid

, pk𝑗,aid)} 𝑗 ∈ [𝐿]),

where gid𝑗 ∗,aid = gid∗. Take any message 𝜇 and let ct ← Encrypt(gep, (𝑆enc, 𝐶), {(aid, mpkaid)}aid∈𝑆enc
, 𝜇). Consider
now Decrypt(𝑆 ∗, {(aid, sk𝑗 ∗,aid, hsk𝑗 ∗,aid)}aid∈𝑆 ∗, ct). By definition, the ciphertext ct is an obfuscation of the program
Embed[hk, 𝑆enc, {(aid, mpkaid)}aid∈𝑆enc

, 𝐶, 𝜇]. By correctness of the obfuscation scheme, it suffices to show that

Embed[hk, 𝑆enc, {(aid, mpkaid)}aid∈𝑆enc

, 𝐶, 𝜇] (𝑆 ∗, {(aid, sk𝑗 ∗,aid, hsk𝑗 ∗,aid)}aid∈𝑆 ∗) = 𝜇.

We check the conditions:

• By assumption, 𝐶 (𝑆 ∗) = 1, so the first condition is satisfied.

• By construction, the user identifier associated with hsk𝑗 ∗,aid is gid𝑗 ∗,aid = gid∗, so the second condition is

satisfied.

61

• By definition of Aggregate, we have

mpkaid = ℎaid = FB.Hash(hk, ((gid1,aid

, pk1,aid), . . . , (gid𝐿,aid

, pk𝐿,aid)))

and hsk𝑖,aid = (𝑖, gid𝑖,aid

, pk𝑖,aid
, 𝜋𝑖,aid) where
𝜋𝑖,aid ← FB.Open(hk, ((gid1,aid

, pk1,aid), . . . , (gid𝐿,aid

, pk𝐿,aid)), 𝑖).

Thus, for all aid ∈ 𝑆 ∗, FB.Verify(hk, ℎaid, 𝑆 ∗
ind
ΠFB. Thus, the third condition holds.

, {(𝑖aid, (gid∗, pk𝑗 ∗aid), 𝜋 𝑗 ∗,aid)}aid∈𝑆 ∗

ind

) = 1 by perfect correctness of

• Finally, by construction of KeyGen(1𝜆), we have that (pk𝑗 ∗,aid

condition holds.

, sk) = NCE.KeyGen(1𝜆; sk𝑗 ∗,aid), and so the last

Since all of the conditions are satisfied, Embed outputs 𝜇, as required.

□

Theorem 7.9 (Compactness). If ΠFB is succinct, then Construction 7.6 is compact.
, pk1), . . . (gid𝐿, pk𝐿)),
Proof. In Construction 7.6, the master public key is a function-binding hash on the input ((gid1
and the global parameters is a hash key. The function-binding hash function needs to support the class of unique-
block-selection predicates with predicate size 𝑠 = 𝑠 H (2𝜆). If we instantiate the universal hash family H𝑅 with the
classic Carter-Wegman construction [CW79] (i.e., evaluate a random linear function modulo a prime 𝑅′ ≥ 2𝜆 and then
reduce modulo 𝑅 where). In this case, the size of the circuit 𝑠 H (𝑅) is poly(𝜆, log 𝑅). Correspondingly, 𝑠 (2𝜆) = poly(𝜆).
In this case, succinctness of ΠFB ensures that the size of the global parameters as well as the size of the master public
□
key is at most poly(𝜆), as required.

Theorem 7.10 (Succinct Decryption Keys). If ΠFB is succinct, then Construction 7.6 has succinct decryption keys.
Proof. By construction, the secret keys skaid in Construction 7.6 are simply secret keys for ΠNCE on messages of
length |S|, where |S| is the share size for the computational secret sharing scheme ΠCSS. Since all of these primitives
are instantiated independently of the number of users 𝐿, the size of skaid depends only on the security parameter 𝜆
and not the total number of users. In addition, the helper decryption keys hskaid output by Aggregate are openings of
a function-binding hash function. By succinctness of ΠFB, the size of these components scale polylogarithmically
with the number of users 𝐿. Note also that the decryption algorithm does not take the global parameters gpp as input
(though even if it did, the global parameters for Construction 7.6) are also succinct. Correspondingly, we conclude
□
that the scheme has succinct decryption keys.

7.3 Security Analysis of Construction 7.6

In this section, we give the security proof for Construction 7.6. Specifically, we prove the following theorem:
Theorem 7.11 (Security). If 𝑖O is secure, ΠFB satisfies computational function hiding and statistical function binding,
ΠCSS is adaptively secure, and ΠNCE is simulatable, then Construction 7.6 is secure.

Proof. To prove Theorem 7.11, we will use a hybrid argument. We begin with a sequence of “outer” hybrids that
highlights the general structure of our argument. Specifically, we modify the obfuscated program in the ciphertext
to incrementally removes the ability for certain user identifiers to decrypt. To avoid the need to iterate over an
exponential number of user identifiers (which would require an exponential number of hybrids), we take advantage of
the fact that the number of users that the adversary can register in the security game is always polynomially-bounded
(since the adversary is polynomially-bounded). This means we can partition the space of user identifiers GID𝜆 into
polynomially-many disjoint subsets by hashing them into a polynomial-size set. By picking this set to be large enough
(but still polynomial in the total number of registered user identifiers), we can ensure that all of the registered user
identifiers gid are mapped onto distinct values under the hash function; this in turn allows us to prove security using
a hybrid argument that analyzes one hash value at a time (of which there are at most a polynomial number). We now
define our sequence of hybrid experiments. Each experiment is parameterized by an (implicit) security parameter 𝜆, a
bit 𝑏 ∈ {0, 1}, and an adversary A. We let 𝐵 A be an upper bound on the running time of adversary A (and thus, the
number of unique user identifiers gid that the adversary might choose). Since A is efficient, we can bound 𝐵 A ≤ 2𝜆/2.

62

• Hyb(𝑏 )

real: This is the real security game where the challenger encrypts message 𝜇∗
𝑏. We recall the main steps here:
– Setup phase: In the setup phase, the adversary A sends the slot count 1𝐿 to the challenger.6 The challenger
then samples the global parameters gpp = hk ← FB.Setup(1𝜆, 𝐿) which is sent to the adversary. The
challenger also initializes a counter ctr = 0 and an (empty) dictionary D = ∅ to keep track of key-generation
queries.

– Query phase: The challenger responds to the adversary’s queries as follows:

∗ Key-generation query: When algorithm A makes a key-generation query, the challenger starts
r← {0, 1}𝜌 and sets (pk, sk) =
by incrementing the counter ctr = ctr + 1.
NCE.KeyGen(1𝜆; 𝑟ctr). The challenger sets the public key to be pkctr = pk and responds with
(ctr, pkctr). It defines skctr = 𝑟ctr and adds the mapping ctr ↦→ (𝑖, pkctr

It then samples 𝑟ctr

, skctr) to D.

∗ Corruption query: If the adversary makes a corruption query on an index 1 ≤ ctr∗ ≤ ctr, the

challenger looks up the entry (𝑖′, pk′, sk′) ← D[ctr∗] and replies to A with sk′.

– Challenge phase: In the challenge phase, the adversary specifies a set of authorities 𝑆enc ⊆ AU and
enc → {0, 1} is a monotone Boolean circuit, and two messages
1 ∈ {0, 1}𝜆. For each slot 𝑖 ∈ [𝐿] and authority aid ∈ 𝑆enc, the adversary also specifies a tuple

a challenge policy (𝑆enc, 𝐶) where 𝐶 : 2𝑆
𝜇∗
0
(𝑐𝑖,aid, gid𝑖,aid

𝑖,aid). The challenger sets up the public keys pk𝑖,aid as follows:

, pk∗

, 𝜇∗

∗ If 𝑐𝑖,aid ∈ {1, . . . , ctr}, the challenger looks up the entry D[𝑐𝑖,aid] = (𝑖′, aid′, pk′, sk′). If 𝑖 = 𝑖′ and

aid = aid′, the challenger sets pk𝑖,aid = pk′. Otherwise, the challenger aborts with output 0.

∗ If 𝑐𝑖,aid = ⊥, then the challenger sets pk𝑖,aid = pk∗

𝑖,aid.

The challenger computes the master public key for each authority aid ∈ 𝑆enc as

mpkaid = FB.Hash(hk, (gid1,aid

, pk1,aid), . . . , (gid𝐿,aid

, pk𝐿,aid)).

The challenger then constructs the challenge ciphertext by constructing the obfuscated program

𝐶 ′ ← 𝑖O (Embed[gpp, 𝑆enc, {(aid, mpkaid)}aid∈𝑆enc

, 𝐶, 𝜇∗

𝑏]).

It responds to A with the ciphertext ct = 𝐶 ′.

– Post-challenge query phase: Same as the pre-challenge query phase.
– Output phase: At the end of the game, the adversary outputs a bit 𝑏′ ∈ {0, 1}, which is also the output of

• Hyb(𝑏 )
1

the experiment.
: Same as Hyb(𝑏 )
𝐻 r← H𝑅 where 𝑅 = 𝐵2
where gid𝑖,aid ≠ gid𝑖,′aid′ and 𝐻 (gid𝑖,aid) = 𝐻 (gid𝑖,′aid′ ).

real, except during the setup phase, the challenger samples a universal hash function
A. During the challenge phase, the challenger aborts if there exists (𝑖, aid) ≠ (𝑖, aid′)

• Hyb(𝑏 )

2,𝑗 for 𝑗 ∈ [0, 𝐵2

A]: Same as Hyb(𝑏 )

1

ciphertext as

, except in the challenge phase, the challenger constructs the challenge

ct = 𝐶 ′ ← 𝑖O (1

𝜆, Embed′

𝑗 [hk, 𝑆enc, {(aid, mpkaid)}aid∈𝑆enc

, 𝐶, 𝜇∗

𝑏, 𝐻 ])

where Embed′

𝑗 is defined as follows:

6Later on in the security game, the adversary needs to specify a public key for each slot 𝑖 ∈ [𝐿]. For this reason, the number of slots an efficient
adversary can choose is ultimately going to be polynomially-bounded. Thus, without loss of generality, we still require the adversary provide the
number of slots in unary rather than binary.

63

Constants: Hash key hk, set 𝑆enc, master public keys {(aid, mpkaid)}aid∈𝑆enc, a monotone Boolean circuit
𝐶 : 2𝑆enc → {0, 1}, a message 𝜇 ∈ {0, 1}𝜆, and a hash function 𝐻 : GID𝜆 → [𝐵2

A]

Inputs: A decryption set 𝑆 ⊆ 𝑆enc and for each aid ∈ 𝑆, a secret key skaid and a helper decryption key
hskaid.

1. For each aid ∈ 𝑆, let mpkaid = ℎaid, skaid = 𝑟aid, and hskaid = (𝑖aid, gidaid
2. Output 𝜇 if the following checks pass:

, pkaid

, 𝜋aid).

– 𝐶 (𝑆) = 1.
– There exists gid∗ = gidaid for all aid ∈ 𝑆.
– FB.Verify(hk, ℎaid, 𝑆ind, {(𝑖aid, (gid∗, pkaid), 𝜋aid)}aid∈𝑆 ) = 1 where 𝑆ind = {𝑖aid | aid ∈ 𝑆 }.
– 𝐻 (gid∗) > 𝑗.
– For each aid ∈ 𝑆, pkaid = pk′
If any of the checks fail, output ⊥.

aid) = NCE.KeyGen(1𝜆; 𝑟aid).

aid where let (pk′

, sk′

aid

Figure 2: Program Embed′

𝑗 [hk, 𝑆enc, {(aid, mpkaid)}aid∈𝑆enc

, 𝐶, 𝜇, 𝐻 ].

• Hyb(𝑏 )

rand: Same as Hyb(𝑏 )

2,(𝐵A ) 2, except the challenger computes the challenge ciphertext as 𝐶 ′ ← 𝑖O (1𝜆, Bot),
where Bot is the program that outputs ⊥ on all inputs. Note that as usual, the program is padded to the
maximum size of any program that appears in the proof of Theorem 7.11.

As usual, for an adversary A, we write Hyb(𝑏 ) (A) to denote the output distribution of an execution of Hyb(𝑏 ) with
adversary A. We now analyze each adjacent pair of hybrid distributions.
(A) = 1] ≤ 2 · Pr[Hyb(𝑏 )
Lemma 7.12. For all adversaries A, Pr[Hyb(𝑏 )
1
real

(A) = 1].

Proof. By universality of H𝑅, for any pair of distinct user identifiers gid0 ≠ gid1 ∈ {0, 1}𝜆, we have

Pr[𝐻 (gid0) = 𝐻 (gid1)] ≤

1
𝑅

=

.

1
𝐵2
A

Since the total number of user identifiers appearing in the challenge phase can be bounded by the running time of the
adversary 𝐵 A, we can union bound the probability of any collision by

1
𝐵2
A

·

(cid:19)

(cid:18)𝐵 A
2

≤

𝐵2
A
2

1
𝐵2
A

=

.

1
2

□

Lemma 7.13. Suppose 𝑖O is secure. Then for all efficient adversaries A and all 𝑏 ∈ {0, 1}, there exists a negligible
function negl(·) such that for all 𝜆 ∈ N,

(cid:12)
(cid:12) Pr[Hyb(𝑏 )

1

(A) = 1] − Pr[Hyb(𝑏 )

2,0 (A) = 1](cid:12)

(cid:12) = negl(𝜆).

Proof. By construction, these hybrids only differ in the distribution of the challenge ciphertext. In Hyb(𝑏 )
1
challenge ciphertext is an obfuscation of Embed whereas in Hyb(𝑏 )
construction, the Embed′
these programs are functionally equivalent, so indistinguishability follows by 𝑖O security.

, the
2,0 , it is an obfuscation of the program Embed0. By
0 program introduces an additional check that 𝐻 (gid∗) > 0, which is always satisfied. Thus,
□

64

Lemma 7.14. Suppose 𝑖O is secure, ΠFB satisfies computational function hiding and statistical function binding, ΠCSS is
adaptively secure, and ΠNCE is simulatable, Then for all efficient adversaries A, all 𝑏 ∈ {0, 1}, and all 𝑗 ∈ [𝐵2
A], there
exists a negligible function negl(·) such that for all 𝜆 ∈ N,

(cid:12)
(cid:12) Pr[Hyb(𝑏 )

2,𝑗 −1(A) = 1] − Pr[Hyb(𝑏 )

2,𝑗 (A) = 1](cid:12)

(cid:12) = negl(𝜆).

To prove Lemma 7.14, we will define a sequence of intermediate hybrids. We defer this to Section 7.3.1.
Lemma 7.15. Suppose 𝑖O is secure. Then for all efficient adversaries A and all 𝑏 ∈ {0, 1}, there exists a negligible
function negl(·) such that for all 𝜆 ∈ N,

(cid:12)
(cid:12) Pr[Hyb(𝑏 )
2,𝐵2
A

(A) = 1] − Pr[Hyb(𝑏 )
rand

(A) = 1](cid:12)

(cid:12) = negl(𝜆).

Proof. By construction, these hybrids only differ in the distribution of the challenge ciphertext. In Hyb(𝑏 )
2,𝐵2
A
challenge ciphertext is an obfuscation of the program Embed′
𝐵2
A
construction, Embed′
𝐵2
A
is [𝐵2
equivalent and the lemma follows via 𝑖O security.

, the
rand, it is an obfuscation of Bot. By
A. However, since the range of 𝐻
always outputs ⊥. Thus, these programs are functionally
□

whereas in Hyb(𝑏 )
will output something other than ⊥ only if 𝐻 (gid∗) > 𝐵2

A], this check is never satisfied. As such, Embed′

𝐵2
A

Lemma 7.16. For all adversaries A, Pr[Hyb(0)
rand

(A) = 1] = Pr[Hyb(1)
rand

(A) = 1].

Proof. By definition, the challenger’s behavior in these two experiments is independent of the bit 𝑏. As such, the
□
output distributions of the experiments are identically distributed.

Since 𝐵 A = poly(𝜆), Theorem 7.11 now follows by combining Lemmas 7.12 to 7.16.

□

7.3.1 Proof of Lemma 7.14
In the section, we show that hybrids Hyb(𝑏 )
indistinguishable. To do so, we introduce a sequence of intermediate hybrids:

2,𝑗 −1 to Hyb(𝑏 )
2,𝑗

from the proof of Theorem 7.11 are computationally

• iHyb(𝑏 )

𝑗,0 : Same as Hyb(𝑏 )

for the predicate

2,𝑗 −1, except the challenger defines the unique-block-selection (Definition 7.3) function 𝑓𝑔

𝑔 = 𝑔𝐻,𝑗 ((gid, pk)) =

(cid:40)

1 𝐻 (gid) = 𝑗
0 otherwise.

(7.1)

for the hash function 𝐻 ∈ H𝑅 sampled in Hyb(𝑏 )
1

. Then, it defines the hash key to be hk ← SetupBinding(1𝜆, 𝐿, 𝑓𝑔).

• iHyb(𝑏 )

𝑗,1 : Same as iHyb(𝑏 )

𝑗,0 , except during the challenge phase, the challenger computes

Next, for each aid ∈ 𝑆enc, if there exists a unique index 𝑖∗

(sh1, . . . , sh|𝑆enc | ) ← CSS.Share(1

𝜆, 𝐶, 1).
aid where 𝐻 (cid:0)gid𝑖∗

,aid

aid

(cid:1) = 𝑗, then set

ctaid ← NCE.Encrypt(pk𝑖∗,aid

, shaid).

Otherwise, set ctaid = ⊥. Note that if an index 𝑖∗
aid exists, then it is necessarily unique (otherwise, there is
a collision in 𝐻 and the challenger halts the experiment). Finally, the challenger constructs the challenge
ciphertext as

ct = 𝐶 ′ ← 𝑖O (Embed′′

𝑗 [gpp, 𝑆enc, {(aid, mpkaid)}aid∈𝑆enc

, 𝐶, 𝜇∗

𝑏, 𝐻, {(aid, ctaid)}aid∈𝑆enc])

where Embed′′
𝑗

is defined as follows:

65

Constants: Hash key hk, set 𝑆enc, master public keys {(aid, mpkaid)}aid∈𝑆enc, a monotone Boolean circuit
𝐶 : 2𝑆enc → {0, 1}, a message 𝜇 ∈ {0, 1}𝜆, a hash function 𝐻 : GID𝜆 → [𝐵2
A], and ciphertexts ctaid for
each aid ∈ 𝑆enc

Inputs: A decryption set 𝑆 ⊆ 𝑆enc and for each aid ∈ 𝑆, a secret key skaid and a helper decryption key
hskaid.

1. For each aid ∈ 𝑆, let mpkaid = ℎaid, skaid = 𝑟aid, and hskaid = (𝑖aid, gidaid
2. Output 𝜇 if the following checks pass:

, pkaid

, 𝜋aid).

– 𝐶 (𝑆) = 1.
– There exists gid∗ = gidaid for all aid ∈ 𝑆.
– FB.Verify(hk, ℎaid, 𝑆ind, {(𝑖aid, (gid∗, pkaid), 𝜋aid)}aid∈𝑆 ) = 1. where 𝑆ind = {𝑖aid | aid ∈ 𝑆 }.
– 𝐻 (gid∗) > 𝑗.
– If 𝐻 (gid∗) = 𝑗, then for all aid ∈ 𝑆, check that the following conditions hold:

, skaid) = NCE.KeyGen(1𝜆; 𝑟aid);

∗ (pkaid
∗ CSS.Recon(𝐶, 𝑆, {(aid, shaid)}aid∈𝑆 ) = 1 where shaid ← NCE.Decrypt(skaid, ctaid).

– For each aid ∈ 𝑆, pkaid = pk′
If any of the checks fail, output ⊥.

aid where let (pk′

aid

, sk′

aid) = NCE.KeyGen(1𝜆; 𝑟aid).

Figure 3: Program Embed′′

𝑗 [hk, 𝑆enc, {(aid, mpkaid)}aid∈𝑆enc

, 𝐶, 𝜇, 𝐻, {(aid, ctaid)}aid∈𝑆enc ].

• iHyb(𝑏 )

𝑗,2 : Same as iHyb(𝑏 )

𝑗,1 , except the challenger answers the key-generation queries using simulated keys.
In the challenge phase, the challenger uses simulated ciphertexts for the uncorrupted keys. Specifically, the
challenger in this experiment behaves as follows:

– Setup phase: Same as in iHyb(𝑏 )
𝑗,1 .
– Query phase: The challenger responds to the adversary’s queries as follows:

∗ Key-generation query: When algorithm A makes a key-generation query, the challenger starts by
, ctctr, tdctr) ← NCE.CTSim(1𝜆) and
, ctctr, tdctr, ⊥) to the

incrementing the counter ctr ← ctr + 1. It then computes (pkctr
responds with (ctr, pkctr). The challenger then adds the mapping ctr ↦→ (𝑖, pkctr
dictionary D.

∗ Corruption query: If the adversary makes a corruption query on an index 1 ≤ ctr∗ ≤ ctr, the
challenger looks up the entry (𝑖′, pk′, ct′, td′, sk′) = D[ctr∗]. If sk′ ≠ ⊥, then it returns sk′. Otherwise,
the challenge computes 𝑟 ′ ← NCE.RSim(td′, 0), and updates the mapping ctr ↦→ (𝑖′, pk′, ct′, td′, 𝑟 ′)
in D. The challenger replies with sk′ = 𝑟 ′.

∗ If the index 𝑖∗

– Challenge phase: During the challenge phase, for each aid ∈ 𝑆enc, the challenger proceeds as follows:
,aid ∈ [ctr], the challenger looks up the entry (𝑖∗, pk∗, ct∗, td∗, sk∗) =
D[𝑐𝑖∗
aid), the challenger
sets ctaid = ct∗. If sk∗ ≠ ⊥ (i.e., the adversary corrupted the key), then the challenger computes
ctaid ← NCE.Encrypt(pk𝑖∗,aid

,aid]. If sk∗ = ⊥ (i.e., the adversary specified an uncorrupted key for index 𝑖∗

, shaid) exactly as in iHyb(𝑏 )
𝑗,1 .

aid exists, and 𝑐𝑖∗

aid

aid

∗ Otherwise, if the index 𝑖∗

aid exists, but 𝑐𝑖∗

aid

,aid ∉ [ctr] (i.e., the adversary chose the key for index 𝑖∗

aid),

then the challenger computes ctaid ← NCE.Encrypt(pk𝑖∗,aid

, shaid) exactly as in iHyb(𝑏 )
𝑗,1 .

aid exists, the challenger sets ctaid = ⊥ as in iHyb(𝑏 )
Finally, if no such index 𝑖∗
phase proceeds as in iHyb(𝑏 )
𝑗,1 .

𝑗,1 . The rest of the challenge

66

– Post-challenge query phase: Same as the pre-challenge query phase, except when responding to

corruption queries, the challenger uses the following modified procedure:

∗ Corruption query:

If the adversary makes a corruption query on an index 1 ≤ ctr∗ ≤ ctr, the
challenger looks up the entry (𝑖′, pk′, ct′, td′, sk′) = D[ctr∗]. If sk′ ≠ ⊥, return sk′. Otherwise, if
,aid) = 𝑗, compute 𝑟 ′ ← NCE.RSim(td′, shaid). If
there exists 𝑖∗
not, compute 𝑟 ′ ← NCE.RSim(td′, 0). In either case, update the mapping ctr ↦→ (𝑖, pk′, ct′, td′, 𝑟 ′) in
D and reply with sk′ = 𝑟 ′.

aid such that ctr∗ = 𝑐𝑖∗

,aid and 𝐻 (cid:0)gid𝑖∗

aid

aid

• iHyb(𝑏 )

𝑗,3 : Same as iHyb(𝑏 )

Namely, in the challenge phase, the challenger now samples (sh1, . . . , sh|𝑆enc | ) ← CSS.Share(1𝜆, 𝐶, 0).

𝑗,2 , except during the challenge phase, the challenger uses a secret sharing of 0 instead.

• iHyb(𝑏 )

𝑗,4 : Same as iHyb(𝑏 )

scheme (instead of simulating them). Specifically, the challenger in this experiment proceeds as follows:

𝑗,3 , except the challenger answers the key-generation queries according to the real

– Setup phase: Same as in iHyb(𝑏 )
𝑗,3 .
– Pre-challenge query phase: The challenger answers the queries exactly as in Hyb(𝑏 )

real. Namely, it

proceeds as follows:

∗ Key-generation query: When algorithm A makes a key-generation query, the challenger starts
r← {0, 1}𝜌 and sets (pk, sk) =
by incrementing the counter ctr = ctr + 1.
NCE.KeyGen(1𝜆; 𝑟ctr). The challenger sets the public key to be pkctr = pk and responds with
(ctr, pkctr). It defines skctr = 𝑟ctr and adds the mapping ctr ↦→ (𝑖, pkctr

It then samples 𝑟ctr

, skctr) to D.

∗ Corruption query: If the adversary makes a corruption query on an index 1 ≤ ctr∗ ≤ ctr, the

challenger looks up the entry (𝑖′, pk′, sk′) ← D[ctr∗] and replies to A with sk′.

– Challenge phase: As in iHyb(𝑏 )

𝑗,3 , the challenger now computes. (sh1, . . . , sh|𝑆enc | ) ← CSS.Share(1𝜆, 𝐶, 0),

Next, for each aid ∈ 𝑆enc, if there exists a unique index 𝑖∗

aid where 𝐻 (cid:0)gid𝑖∗

,aid

aid

(cid:1) = 𝑗, then it sets

ctaid ← NCE.Encrypt(pk𝑖∗,aid

, shaid).

Otherwise, set ctaid = ⊥. Finally, the challenger constructs the challenge ciphertext as

ct = 𝐶 ′ ← 𝑖O (Embed′′

𝑗 [gpp, 𝑆enc, {(aid, mpkaid)}aid∈𝑆enc

, 𝐶, 𝜇∗

𝑏, 𝐻, {(aid, ctaid)}aid∈𝑆enc ]).

– Post-challenge query phase: Same as the pre-challenge query phase.

• iHyb(𝑏 )

𝑗,5 : Same as iHyb(𝑏 )
the challenge ciphertext as

𝑗,4 , except the challenger no longer computes the ciphertexts ctaid. Instead, it generates

ct = 𝐶 ′ ← 𝑖O (Embed′

𝑗 [hk, 𝑆enc, {(aid, mpkaid)}aid∈𝑆enc

, 𝐶, 𝜇∗

𝑏, 𝐻 ])

where Embed′ is the program from Fig. 2.

Lemma 7.17. Suppose ΠFB is computationally function-hiding. Then for all efficient adversaries A, bits 𝑏 ∈ {0, 1}, and
𝑗 ∈ [𝐵2

A], there exists a negligible function negl(·) such that for all 𝜆 ∈ N,

(cid:12)
(cid:12) Pr[Hyb(𝑏 )

2,𝑗 −1(A) = 1] − Pr[iHyb(𝑏 )

𝑗,0 (A) = 1](cid:12)

(cid:12) = negl(𝜆).

Proof. The only difference between Hyb(𝑏 )
and in binding mode in iHyb(𝑏 )
there exists an efficient adversary A such that that can distinguish Hyb(𝑏 )
𝜀. We use A to construct an adversary B that breaks function hiding of ΠFB with the same advantage:

𝑗,0 is the challenger samples hk in “normal” mode in Hyb(𝑏 )
2,𝑗 −1
𝑗,0 . The claim thus follows by the function hiding property of ΠFB. Formally, suppose
𝑗,0 with non-negligible advantage

2,𝑗 −1 and iHyb(𝑏 )

2,𝑗 −1 and iHyb(𝑏 )

67

1. Algorithm B starts by running algorithm A. Algorithm A outputs the number of slots 𝐿 ∈ N.

2. Algorithm B samples a universal hash function 𝐻 r← H𝑅, and outputs the message length 𝐿 and challenge

function 𝑓𝑔. It receives a hash key hk from the challenger.

3. Algorithm B sets crs = hk and gives crs to A.
4. Algorithm B simulates the rest of Hyb(𝑏 )

2,𝑗 −1 and iHyb(𝑏 )

A outputs a bit 𝑏′ ∈ {0, 1}, which B also outputs.

𝑗,0 exactly as prescribed. At the end of the game, adversary

By construction, if hk ← FB.Setup(1𝜆, 𝐿), then algorithm B perfectly simulates Hyb(𝑏 )
hk ← FB.SetupBinding(1𝜆, 𝐿, 𝑓𝑔), algorithm B perfectly simulates iHyb(𝑏 )
with the same advantage 𝜀, and the claim follows.

2,𝑗 −1 for A. Likewise, if
𝑗,0 for A. Thus, algorithm B succeeds
□

Lemma 7.18. Suppose 𝑖O is secure, ΠNCE and ΠCSS are correct, and ΠFB is statistically function-binding. Then for all
A], there exists a negligible function negl(·) such that for all 𝜆 ∈ N,
efficient adversaries A, bits 𝑏 ∈ {0, 1}, and 𝑗 ∈ [𝐵2

(cid:12)
(cid:12) Pr[iHyb(𝑏 )

𝑗,0 (A) = 1] − Pr[iHyb(𝑏 )

𝑗,1 (A) = 1](cid:12)

(cid:12) = negl(𝜆).

Proof. Recall the difference between these two hybrids is the use of program Embed′
with all but negligible probability, these programs are functionally equivalent. Observe that Embed′
the following additional checks when 𝐻 (gid∗) = 𝑗:
, skaid) = KeyGen(1𝜆; 𝑟aid).

• (pkaid
• CSS.Recon(𝐶, 𝑆, {(aid, shaid)}aid∈𝑆 ) = 1 where shaid ← NCE.Decrypt(skaid, ctaid).

𝑗 and Embed′′

𝑗 . We will argue that
𝑗 only performs

Let 𝑆 ∗, {(aid, sk∗
aid
with additional abort conditions, it must be the case that if Embed′

aid)}aid∈𝑆 ∗ be an arbitrary input to these two programs. Since Embed′′

, hsk∗

, hsk∗

𝑗

𝑗 (𝑆 ∗, {(aid, sk∗
aid

aid)}aid∈𝑆 ∗) = ⊥, then

is the same as Embed′
𝑗

Embed′′

𝑗 (𝑆 ∗, {(aid, sk∗
aid

, hsk∗

aid)}aid∈𝑆 ∗) = ⊥.
aid)}aid∈𝑆 ∗) = 𝜇∗

Thus, consider some input where Embed′
hsk∗

𝑗 (𝑆 ∗, {(aid, sk∗
aid

, hsk∗

aid

aid

, 𝜋 ∗

, gid∗, pk∗
aid

) and consider two cases:

aid = (𝑖∗
• Suppose for all aid ∈ 𝑆 ∗, there exists a public key associated with some gidaid where 𝐻 (gidaid) = 𝑗 and moreover,
aid. In this case, the ciphertext ctaid is
aid)

,aid = pk∗
, shaid), where (sh1, . . . , sh|𝑆enc | ) ← CSS.Share(1𝜆, 𝐶, 1). Since (pk∗

the associated public key in the challenge phase satisfies pk𝑖∗
aid
computed as ctaid ← Encrypt(pk∗
aid
are in the support of NCE.KeyGen, by perfect correctness of ΠNCE,

, sk∗

aid

𝑏. First, we parse sk∗

aid = 𝑟 ∗

aid and

NCE.Decrypt(sk∗
aid

, ctaid) = shaid.

Since 𝐶 (𝑆 ∗) = 1 (otherwise, Embed𝑗 would already output ⊥), by perfect correctness of ΠCSS, we have that
CSS.Recon(𝐶, 𝑆 ∗, {shaid}aid∈𝑆 ∗) = 1. Thus, the additional checks of Embed′′

𝑗 pass and so

Embed′

𝑗 (𝑆 ∗, {(aid, sk∗
aid

, hsk∗

aid)}aid∈𝑆 ∗) = Embed′′

𝑗 (𝑆 ∗, {(aid, sk∗
aid

, hsk∗

aid)}aid∈𝑆 ∗).

• Otherwise, suppose there exists some aid ∈ 𝑆 ∗ where the above condition does not hold. From the check in
Hyb(𝑏 )
, the function 𝐻 is injective on the user identifiers selected by the adversary. Thus, for every aid in
1
, pk𝑖,aid)}aid∈𝑆enc ) = ⊥ or there exists a key pk𝑖∗,aid aggregated in
𝑆enc, it must be the case that 𝑓𝑔 ({(aid, gid𝑖,aid
the challenge to some gidaid where 𝐻 (gidaid) = 𝑗. If ΠNCE is function binding, in the former case, there does
not exist a valid opening to ℎaid (with overwhelming probability over the choice of the hash key hk), and in
the latter case, the only possible opening is to pk𝑖∗,aid. Thus, such an aid existing only occurs when hk is not
function binding on 𝑓𝐻,𝑗 , which occurs with negligible probability.

68

Taking together, we can see that Embed′
hybrid then follows from 𝑖O security.

𝑗, Embed′′

𝑗 are functionally equivalent with all but negligible probability. This
□

Lemma 7.19. Suppose ΠNCE is simulatable. Then for all efficient adversaries A, bits 𝑏 ∈ {0, 1}, and 𝑗 ∈ [𝐵2
exists a negligible function negl(·) such that for all 𝜆 ∈ N,

A], there

(cid:12)
(cid:12) Pr[iHyb(𝑏 )

𝑗,1 (A) = 1] − Pr[iHyb(𝑏 )

𝑗,2 (A) = 1](cid:12)

(cid:12) = negl(𝜆).

Proof. To show this, we introduce a sequence of sub-hybrids, where we incrementally replace key-generation queries
answered using the real encryption algorithm be be answered using the simulated one.

• HybNCE(𝑏,𝑗 )
ctr′

: Same as iHyb(𝑏 )

𝑗,1 , except when ctr ≤ ctr′, the challenger samples keys as in iHyb(𝑏 )
𝑗,2 . Specifically,
the challenger initializes two dictionaries D, D′. We now give the differences relative to iHyb(𝑏 )
𝑗,1 :

– Query phase: The challenger responds to the adversary’s queries as follows:

∗ Key-generation query: When algorithm A makes a key-generation query, the challenger starts by
, ctctr, tdctr) ← NCE.CTSim(1𝜆),
, ctctr, tdctr, skctr = ⊥) to the dictionary D′, and responds with (ctr, pkctr). Other-

incrementing the counter ctr = ctr + 1. If ctr ≤ ctr′ it computes (pkctr
adds ctr ↦→ (𝑖, pkctr
wise, the challenger proceeds as in iHyb(𝑏 )
𝑗,1

∗ Corruption query: If the adversary makes a corruption query on an index 1 ≤ ctr∗ ≤ min(ctr, ctr′),
the challenger looks up the entry (𝑖′, pk′, ct′, td′, sk′) ← D′ [ctr∗]. If sk′ ≠ ⊥, return sk′. Otherwise,
the challenge computes 𝑟 ′ ← RSim(td′, 0), sets sk′ = 𝑟 ′ (and updates the entry D′ [ctr∗] accordingly)
and then returns sk′. If ctr∗ > ctr′, the challenger proceed as iHyb(𝑏 )
𝑗,1

– Challenge Phase: The challenge phase proceeds as in iHyb(𝑏 )

aid exists, and
,aid ∈ [min(ctr, ctr′)], thc challenger looks up the entry (𝑖∗, pk∗, ct∗, td∗, sk∗) = D′ [ctr∗]. If sk∗ = ⊥, set
aid exists, set ctaid = ⊥.

𝑐𝑖∗
ctaid = ct∗. Otherwise, compute ctaid ← NCE.Encrypt(pk𝑖∗,aid

, shaid). If no such 𝑖∗
– Post-Challenge Query Phase: Same as the pre-challenge query phase, except:

𝑗,1 , except for each aid ∈ 𝑆enc, if 𝑖∗

aid

∗ Corruption query: If the adversary makes a corruption query on an index 1 ≤ ctr∗ ≤ min(ctr, ctr′),
the challenger looks up the entry (𝑖′, pk′, ct′, td′, sk′) = D′ [ctr∗]. If sk′ ≠ ⊥, return sk′. Otherwise, if
,aid, compute 𝑟 ′ ← RSim(td′, shaid). If not or ctr > ctr′, compute
there exists 𝑖∗
𝑟 ′ ← RSim(td′, 0). In either case, set sk′ = 𝑟 ′ and return sk′ (and update the entry D′ [ctr∗].

aid such that ctr∗ = 𝑐𝑖∗

aid

Claim 7.20. Suppose ΠNCE is simulatable. Then for all efficient adversaries A, bits 𝑏 ∈ {0, 1}, 𝑗 ∈ [𝐵2
A], and ctr′ ∈ [𝑄 A],
where 𝑄 A is a bound on the number of queries the adversary makes, there exists a negligible function negl(·) such that
for all 𝜆 ∈ N,

(cid:12)
(cid:12) Pr[HybNCE(𝑏,𝑗 )

ctr′ −1(A) = 1] − Pr[HybNCE(𝑏,𝑗 )

ctr′ (A) = 1](cid:12)

(cid:12) = negl(𝜆).

Proof. Suppose that there exists an efficient adversary A that can distinguish these two experiments with non-
negligible probability 𝜀. We use A to construct an adversary B that breaks simulation security of ΠNCE with the same
advantage:

1. Setup phase: Algorithm B receives the challenge public key pk∗, and runs A. The challenger simulates the

setup phase exactly as in HybNCE(𝑏,𝑗 )
ctr′ −1.

2. Query phase: The challenger responds to the adversary’s queries as follows:

• Key-generation query: When algorithm A makes a key-generation query, the challenger starts by
incrementing the counter ctr ← ctr + 1. If ctr = ctr′, respond with (ctr′, pk∗). Otherwise, it proceeds as in
HybNCE(𝑏,𝑗 )
ctr′ −1.

• Corruption query: If the adversary makes a corruption query on an index ctr′, algorithm B makes a
query on message 𝑚∗ = 0 to its challenger. The challenger responds with (ct∗, 𝑟 ∗). Algorithm B returns
𝑟 ∗ to A. Otherwise, algorithm B proceeds as in HybNCE(𝑏,𝑗 )
ctr′ −1.

69

3. Challenge Phase: The challenge phase proceeds exactly as in HybNCE(𝑏,𝑗 )

ctr′ −1, except for each aid ∈ 𝑆enc, if 𝑖∗
aid
exists and 𝑐𝑖∗
,aid = ctr′ and has not yet been corrupted, algorithm B queries the challenger on the message
𝑚∗ = shaid. The challenger responds with (ct∗, 𝑟 ∗). Algorithm B sets ctaid = ct∗. Otherwise, it sets ctaid as in
HybNCE(𝑏,𝑗 )
ctr′ −1.

aid

4. Post-challenge query phase: Same as the pre-challenge query phase, except:

• Corruption query: If the adversary makes a corruption query on index ctr′ and ctr′ refers to a public
key that is associated with the challenge ciphertext (i.e., chosen by the adversary) and has not yet been
corrupted, algorithm B returns the corresponding 𝑟 ∗. If ctr′ was not included in the ciphertext, then B
queries the challenger on message 𝑚∗ = 0 and receives (ct∗, 𝑟 ∗). Algorithm B responds with 𝑟 ∗. For other
indices, algorithm B proceeds as in HybNCE(𝑏,𝑗 )
ctr′ −1.

We argue that when 𝑏 = 0, this is exactly HybNCE(𝑏,𝑗 )
consider a few cases.

ctr′ −1 and when 𝑏 = 1, this is exactly HybNCE(𝑏,𝑗 )

ctr′

. To see this, we

• Suppose ctr′ was never corrupted. In this case, algorithm A only receives pk∗ which corresponds exactly to
the output of KeyGen or CTSim when 𝑏 = 0 or 𝑏 = 1. This is how the public key is generated in HybNCE(𝑏,𝑗 )
ctr′ −1
and HybNCE(𝑏,𝑗 )
ctr′

, respectively.

• Suppose index ctr′ was corrupted in a pre-challenge query. In this case, when 𝑏 = 1, algorithm B receives
. When 𝑏 = 0, the value 𝑟 ∗ is the randomness

(ct∗, 𝑟 ∗) generated from RSim(td, 0), exactly as in HybNCE(𝑏,𝑗 )
ctr′
used in KeyGen, which is distributed according to HybNCE(𝑏,𝑗 )
ctr′ −1.

• Suppose index ctr′ was corrupted in a post-challenge query. Here, either ctr′ is in the ciphertext, in which case
. When
ctr′ −1. On the other hand, when
□

when 𝑏 = 1, algorithm B receives (ct∗, 𝑟 ∗) generated from RSim(td, shaid), exactly as in HybNCE(𝑏,𝑗 )
ctr′
𝑏 = 0, this ciphertext component is an honest encryption of shaid, as in HybNCE(𝑏,𝑗 )
ctr′ is not in the ciphertext, the execution and analysis is identical to pre-challenge queries.

Completing the proof. Let 𝑄 A be a bound on the number of key generation queries adversary A makes. By
construction, hybrids HybNCE(𝑏,𝑗 )
𝑗,2 respectively. Since 𝑄 A is
□
polynomially bounded, Lemma 7.19 follows by a hybrid argument.

are identical to iHyb(𝑏 )

and HybNCE(𝑏,𝑗 )
𝑄A

𝑗,1 and iHyb(𝑏 )

0

Lemma 7.21. Suppose ΠCSS is secure. Then for all efficient admissible adversaries A, bits 𝑏 ∈ {0, 1}, and 𝑗 ∈ [𝐵2
there exists a negligible function negl(·) such that for all 𝜆 ∈ N,

A],

(cid:12)
(cid:12) Pr[iHyb(𝑏 )

𝑗,2 (A) = 1] − Pr[iHyb(𝑏 )

𝑗,3 (A) = 1](cid:12)

(cid:12) = negl(𝜆).

Proof. Suppose that there exists an efficient adversary A that can distinguish these two experiments with non-
negligible probability 𝜀. We use A to construct an adversary B that breaks adaptive security of ΠCSS with the same
advantage:

1. Setup phase: Algorithm B starts running A and simulates an execution of iHyb(𝑏 )

𝑗,2 . Algorithm B implements

the setup phase exactly as described in iHyb(𝑏 )
𝑗,2 .
2. Query Phase: B proceeds exactly as iHyb(𝑏 )
𝑗,2 .
3. Challenge Phase: B proceeds as in iHyb(𝑏 )

𝑗,2 , except when generating the shares, algorithm B queries the
challenger on the circuit 𝐶 and the challenge secrets 𝑠0 = 1 and 𝑠1 = 0. Then, for each aid ∈ 𝑆enc, if 𝑖∗
aid exists, and
,aid ∈ [ctr], algorithm B looks up (𝑖∗, pk∗, ct∗, td∗, sk∗) = D[ctr∗]. If sk∗ = ⊥, it sets ctaid = ct∗. Otherwise,
𝑐𝑖∗
algorithm B submits the index aid to the challenger and receives the share shaid. Finally, algorithm B computes
ctaid ← NCE.Encrypt(pk𝑖∗,aid

aid exists, algorithm B sets ctaid = ⊥.

, shaid). If no such 𝑖∗

aid

70

4. Post-challenge query phase: Algorithm B proceeds as iHyb(𝑏 )

𝑗,2 , except when answering corruption queries,

it proceeds as follows:

• Corruption query: If the adversary makes a corruption query on an index 1 ≤ ctr∗ ≤ ctr, the challenger
looks up the entry (𝑖′, pk′, ct′, td′, sk′) = D[ctr∗]. If sk′ ≠ ⊥, return sk′. Otherwise, if there exists 𝑖∗
aid
such that ctr∗ = 𝑐𝑖∗
,aid, algorithm B submits the index aid to the challenger. The challenger replies with
shaid and algorithm B computes 𝑟 ′ ← RSim(td′, shaid). If the index 𝑖∗
aid does not exist, then algorithm B
computes 𝑟 ′ ← RSim(td′, 0). In either case, algorithm B sets sk′ = 𝑟 ′ (and updates the entry in D). It
replies to A with sk′.

aid

5. Output phase: At the end of the experiment, algorithm A outputs a bit 𝑏′ ∈ {0, 1}, which algorithm B also

outputs.

By construction, algorithm B only queries the challenger for shares on indices aid where 𝑖∗
aid exists. By construction,
this corresponds to indices where the associated user identifier gid∗ is registered to a particular (corrupted) attribute.
Since A is admissible, the set of attributes associated with any user identifier gid cannot satisfy policy 𝐶. As such,
algorithm B is an admissible CSS adversary. By construction, we see that depending on whether the shares are of the
value 𝑠0 = 0 or 𝑠1 = 1, algorithm B either perfectly simulates an execution of iHyb(𝑏 )
□

𝑗,2 or iHyb(𝑏 )

𝑗,3 , as required.

Lemma 7.22. Suppose ΠNCE is simulatable. Then, for all efficient adversaries A, bits 𝑏 ∈ {0, 1}, and 𝑗 ∈ [𝐵2
exists a negligible function negl(·) such that for all 𝜆 ∈ N,

A], there

(cid:12)
(cid:12) Pr[iHyb(𝑏 )

𝑗,3 (A) = 1] − Pr[iHyb(𝑏 )

𝑗,4 (A) = 1](cid:12)

(cid:12) = negl(𝜆).

Proof. Follows from a similar argument as the proof of Lemma 7.19.

□

Lemma 7.23. Suppose 𝑖O is secure, ΠNCE and ΠCSS are correct, and FB is statistically function-binding. Then, for all
A], there exists a negligible function negl(·) such that for all 𝜆 ∈ N,
efficient adversaries A, bits 𝑏 ∈ {0, 1}, and 𝑗 ∈ [𝐵2

(cid:12)
(cid:12) Pr[iHyb(𝑏 )

𝑗,4 (A) = 1] − Pr[iHyb(𝑏 )

𝑗,5 (A) = 1](cid:12)

(cid:12) = negl(𝜆).

Proof. This follows from a similar argument as the proof of Lemma 7.18. However, since {(aid, shaid)}aid∈𝑆enc is a
secret sharing of 0, by perfect correctness of ΠCSS, CSS.Recon will never return 1, and so Embed′
𝑗 will always return
⊥ when 𝐻 (gid∗) = 𝑗.
□

Lemma 7.24. Suppose ΠFB is computationally function-hiding. Then for all efficient adversaries A, bits 𝑏 ∈ {0, 1}, and
𝑗 ∈ [𝐵2

A], there exists a negligible function negl(·) such that for all 𝜆 ∈ N,
2,𝑗 (A) = 1](cid:12)

𝑗,5 (A) = 1] − Pr[Hyb(𝑏 )

(cid:12)
(cid:12) Pr[iHyb(𝑏 )

(cid:12) = negl(𝜆).

Proof. This follows from a similar argument as the proof of Lemma 7.17.

Combining Lemmas 7.17 to 7.19 and 7.21 to 7.24, we conclude Lemma 7.14 holds.

□

□

Acknowledgments

Brent Waters is supported by NSF CNS-1908611, CNS-2318701, and a Simons Investigator award. David J. Wu is
supported by NSF CNS-2140975, CNS-2318701, a Sloan Fellowship, a Microsoft Research Faculty Fellowship, and a
Google Research Scholar award.

71

References

[AT24]

Nuttapong Attrapadung and Junichi Tomida. A modular approach to registered ABE for unbounded
predicates. In CRYPTO, 2024.

[Bei96]

Amos Beimel. Secure Schemes for Secret Sharing and Key Distribution. PhD thesis, Technion, 1996.

[BFM88]

[BGI+01]

Manuel Blum, Paul Feldman, and Silvio Micali. Non-interactive zero-knowledge and its applications
(extended abstract). In STOC, 1988.

Boaz Barak, Oded Goldreich, Russell Impagliazzo, Steven Rudich, Amit Sahai, Salil P. Vadhan, and
Ke Yang. On the (im)possibility of obfuscating programs. In CRYPTO, 2001.

[BGN05]

Dan Boneh, Eu-Jin Goh, and Kobbi Nissim. Evaluating 2-DNF formulas on ciphertexts. In TCC, 2005.

[BLM+24]

Pedro Branco, Russell W. F. Lai, Monosij Maitra, Giulio Malavolta, Ahmadreza Rahimi, and Ivy K. Y. Woo.
Traitor tracing without trusted authority from registered functional encryption. In ASIACRYPT, 2024.

[BWY11] Mihir Bellare, Brent Waters, and Scott Yilek. Identity-based encryption secure against selective opening

attack. In TCC, 2011.

[BZ14]

[CC09]

Dan Boneh and Mark Zhandry. Multiparty key exchange, efficient traitor tracing, and more from
indistinguishability obfuscation. In CRYPTO, 2014.

Melissa Chase and Sherman S. M. Chow. Improving privacy and security in multi-authority attribute-
based encryption. In ACM CCS, 2009.

[CES21]

Kelong Cong, Karim Eldefrawy, and Nigel P. Smart. Optimizing registration based encryption. In IMACC,
2021.

[CFGN96] Ran Canetti, Uriel Feige, Oded Goldreich, and Moni Naor. Adaptively secure multi-party computation.

In STOC, 1996.

[Cha07]

Melissa Chase. Multi-authority attribute based encryption. In TCC, 2007.

[CHK03]

Ran Canetti, Shai Halevi, and Jonathan Katz. A forward-secure public-key encryption scheme.
EUROCRYPT, 2003.

In

[CHW25]

Jeffrey Champion, Yao-Ching Hsieh, and David J. Wu. Registered ABE and adaptively-secure broadcast
encryption from succinct LWE. In CRYPTO, 2025.

[CW79]

Larry Carter and Mark N. Wegman. Universal classes of hash functions. J. Comput. Syst. Sci., 18(2), 1979.

[CW24]

Jeffrey Champion and David J. Wu. Distributed broadcast encryption from lattices. In TCC, 2024.

[DDO+01] Alfredo De Santis, Giovanni Di Crescenzo, Rafail Ostrovsky, Giuseppe Persiano, and Amit Sahai. Robust

non-interactive zero knowledge. In CRYPTO, 2001.

[DKL+23] Nico Döttling, Dimitris Kolonelos, Russell W. F. Lai, Chuanwei Lin, Giulio Malavolta, and Ahmadreza
Rahimi. Efficient laconic cryptography from learning with errors. In EUROCRYPT, 2023.

[DKW21]

Pratish Datta, Ilan Komargodski, and Brent Waters. Decentralized multi-authority ABE for DNFs from
LWE. In EUROCRYPT, 2021.

[DKW23]

Pratish Datta, Ilan Komargodski, and Brent Waters. Decentralized multi-authority ABE for NC1 from
computational-BDH. Journal of Cryptology, 36(2), 2023.

[DN00]

Ivan Damgård and Jesper Buus Nielsen. Improved non-committing encryption schemes based on a
general complexity assumption. In CRYPTO, 2000.

72

[DPY24]

[EFF85]

Pratish Datta, Tapas Pal, and Shota Yamada. Registered FE beyond predicates: (attribute-based) linear
functions and more. In ASIACRYPT, 2024.

Paul Erdős, Peter Frankl, and Zoltán Füredi. Families of finite sets in which no set is covered by the
union of 𝑟 others. Israel J. Math, 51(1-2), 1985.

[FFM+23] Danilo Francati, Daniele Friolo, Monosij Maitra, Giulio Malavolta, Ahmadreza Rahimi, and Daniele

Venturi. Registered (inner-product) functional encryption. In ASIACRYPT, 2023.

[FKdP23]

Dario Fiore, Dimitris Kolonelos, and Paola de Perthuis. Cuckoo commitments: Registration-based
encryption and key-value map commitments for large spaces. In ASIACRYPT, 2023.

[FLS90]

Uriel Feige, Dror Lapidot, and Adi Shamir. Multiple non-interactive zero knowledge proofs based on a
single random string (extended abstract). In FOCS, 1990.

[FWW23] Cody Freitag, Brent Waters, and David J. Wu. How to use (plain) witness encryption: Registered ABE,

flexible broadcast, and more. In CRYPTO, 2023.

[Gen09]

Craig Gentry. A fully homomorphic encryption scheme. PhD thesis, Stanford University, USA, 2009.

[GGH+13]

Sanjam Garg, Craig Gentry, Shai Halevi, Mariana Raykova, Amit Sahai, and Brent Waters. Candidate
indistinguishability obfuscation and functional encryption for all circuits. In FOCS, 2013.

[GHM+19] Sanjam Garg, Mohammad Hajiabadi, Mohammad Mahmoody, Ahmadreza Rahimi, and Sruthi Sekar.

Registration-based encryption from standard assumptions. In PKC, 2019.

[GHMR18] Sanjam Garg, Mohammad Hajiabadi, Mohammad Mahmoody, and Ahmadreza Rahimi. Registration-

based encryption: Removing private-key generator from IBE. In TCC, 2018.

[GKMR23] Noemi Glaeser, Dimitris Kolonelos, Giulio Malavolta, and Ahmadreza Rahimi. Efficient registration-based

encryption. In ACM CCS, 2023.

[GKPW24] Sanjam Garg, Dimitris Kolonelos, Guru-Vamsi Policharla, and Mingyuan Wang. Threshold encryption

with silent setup. In CRYPTO, 2024.

[GLWW23] Rachit Garg, George Lu, Brent Waters, and David J. Wu. Realizing flexible broadcast encryption: How to

broadcast to a public-key directory. In ACM CCS, 2023.

[GLWW24] Rachit Garg, George Lu, Brent Waters, and David Wu. Reducing the CRS size in registered ABE systems.

In CRYPTO, 2024.

[GOS06]

[GOS12]

Jens Groth, Rafail Ostrovsky, and Amit Sahai. Perfect non-interactive zero knowledge for NP.
EUROCRYPT, 2006.

In

Jens Groth, Rafail Ostrovsky, and Amit Sahai. New techniques for noninteractive zero-knowledge. J.
ACM, 59(3), 2012.

[GPSW06] Vipul Goyal, Omkant Pandey, Amit Sahai, and Brent Waters. Attribute-based encryption for fine-grained

access control of encrypted data. In ACM CCS, 2006.

[GPV08]

Craig Gentry, Chris Peikert, and Vinod Vaikuntanathan. Trapdoors for hard lattices and new crypto-
graphic constructions. In STOC, 2008.

[GV20]

Rishab Goyal and Satyanarayana Vusirikala. Verifiable registration-based encryption. In CRYPTO, 2020.

[HLWW23] Susan Hohenberger, George Lu, Brent Waters, and David J. Wu. Registered attribute-based encryption.

In EUROCRYPT, 2023.

73

[HW15]

Pavel Hubácek and Daniel Wichs. On the communication complexity of secure function evaluation with
long output. In ITCS, 2015.

[KMW23] Dimitris Kolonelos, Giulio Malavolta, and Hoeteck Wee. Distributed broadcast encryption from bilinear

groups. In ASIACRYPT, 2023.

[KS64]

William H. Kautz and Richard C. Singleton. Nonrandom binary superimposed codes. IEEE Trans. Inf.
Theory, 10(4), 1964.

[LCLS08] Huang Lin, Zhenfu Cao, Xiaohui Liang, and Jun Shao. Secure threshold multi authority attribute based

encryption without a central authority. In INDOCRYPT, 2008.

[LOS+10]

Allison B. Lewko, Tatsuaki Okamoto, Amit Sahai, Katsuyuki Takashima, and Brent Waters. Fully secure
functional encryption: Attribute-based encryption and (hierarchical) inner product encryption.
In
EUROCRYPT, 2010.

[LPWW20] Benoît Libert, Alain Passelègue, Hoeteck Wee, and David J. Wu. New constructions of statistical NIZKs:

Dual-mode DV-NIZKs and more. In EUROCRYPT, 2020.

[LW10]

Allison B. Lewko and Brent Waters. New techniques for dual system encryption and fully secure HIBE
with short ciphertexts. In TCC, 2010.

[LW11]

Allison B. Lewko and Brent Waters. Decentralizing attribute-based encryption. In EUROCRYPT, 2011.

[LW25]

George Lu and Brent Waters. How to make any computational secret sharing scheme adaptively secure.
In CRYPTO, 2025.

[Mer89]

Ralph C. Merkle. A certified digital signature. In CRYPTO, 1989.

[MKE08]

Sascha Müller, Stefan Katzenbeisser, and Claudia Eckert. Distributed attribute-based encryption. In
ICISC, 2008.

[PS25]

[RW15]

[Sah99]

Tapas Pal and Robert Schädlich. Registered functional encryption for attribute-weighted sums with
access control. IACR Cryptol. ePrint Arch., 2025.

Yannis Rouselakis and Brent Waters. Efficient statically-secure large-universe multi-authority attribute-
based encryption. In Financial Cryptography, 2015.

Amit Sahai. Non-malleable non-interactive zero knowledge and adaptive chosen-ciphertext security. In
FOCS, 1999.

[SW05]

Amit Sahai and Brent Waters. Fuzzy identity-based encryption. In EUROCRYPT, 2005.

[VNS+03]

Vinod Vaikuntanathan, Arvind Narayanan, K. Srinathan, C. Pandu Rangan, and Kwangjo Kim. On the
power of computational secret sharing. In INDOCRYPT, 2003.

[Wat09]

Brent Waters. Dual system encryption: Realizing fully secure IBE and HIBE under simple assumptions.
In CRYPTO, 2009.

[Wei23]

Ruizhong Wei. On cover-free families. arXiv, 2023.

[WW25]

Hoeteck Wee and David J. Wu. Unbounded distributed broadcast encryption and registered ABE from
succinct LWE. In CRYPTO, 2025.

[WWW22] Brent Waters, Hoeteck Wee, and David J. Wu. Multi-authority ABE from lattices without random oracles.

In TCC, 2022.

[Yao89]

Andrew Chi-Chih Yao. Unpublished manuscript, 1989.

74

[ZZC+25]

Ziqi Zhu, Kai Zhang, Zhili Chen, Junqing Gong, and Haifeng Qian. Black-box registered ABE from
lattices. IACR Cryptol. ePrint Arch., 2025.

[ZZGQ23] Ziqi Zhu, Kai Zhang, Junqing Gong, and Haifeng Qian. Registered ABE via predicate encodings. In

ASIACRYPT, 2023.

A Semi-Malicious Security to Full Security

In this section, we describe a simple compiler to generically lift a multi-authority registered ABE scheme with
semi-malicious security (Definition 4.9) to one that satisfies the standard security notion (Definition 4.6). Recall that
in the semi-malicious security game, the adversary is required to provide the key-generation randomness for the keys
it chooses in the security game. The idea is to simply have users attach a non-interactive zero-knowledge (NIZK)
proof of knowledge of the key-generation randomness to its public key. In the security proof, the reduction algorithm
extracts the key-generation randomness and relies on security of the underlying semi-malicious scheme.

Simulation-sound extractable NIZKs. We start by recalling the formal definition of a simulation-sound extractable
NIZK argument [BFM88, FLS90, Sah99, DDO+01].
Definition A.1 (Simulation-Sound Extractable NIZK). Let R : {0, 1}𝑛 × {0, 1}ℎ → {0, 1} be an NP relation (where
𝑛 = 𝑛(𝜆) and ℎ = ℎ(𝜆) are polynomials). A simulation-sound extractable NIZK for R is a tuple of efficient algorithms
ΠNIZK = (CRSGen, Prove, Verify) with the following syntax:

• CRSGen(1𝜆) → crs: On input the security parameter 𝜆, the common reference string generation algorithm

outputs a common reference string crs.

• Prove(crs, 𝑥, 𝑤) → 𝜋: On input a common reference string crs, a statement 𝑥 ∈ {0, 1}𝑛, and a witness

𝑤 ∈ {0, 1}ℎ, the prover algorithm outputs a proof 𝜋.

• Verify(crs, 𝑥, 𝜋) → 𝑏: On input a common reference string crs, a statement 𝑥 ∈ {0, 1}𝑛, and a proof 𝜋, the

verification algorithm outputs a bit 𝑏 ∈ {0, 1}.

Moreover, we require ΠNIZK satisfy the following properties:

• Completeness: For all 𝜆 ∈ N, statements 𝑥 ∈ {0, 1}𝑛, witnesses 𝑤 ∈ {0, 1}𝑤 where R (𝑥, 𝑤) = 1, it holds that

(cid:20)

Pr

Verify(crs, 𝑥, 𝜋) = 1 :

crs ← CRSGen(1𝜆)
𝜋 ← Prove(crs, 𝑥, 𝑤)

(cid:21)

= 1.

• Perfect soundness: For all adversaries A and all 𝜆 ∈ N,
(cid:20)

Pr

Verify(crs, 𝑥, 𝜋) = 1 ∧ 𝑥 ∉ 𝐿 :

crs ← CRSGen(1𝜆)
(𝑥, 𝜋) ← A (1𝜆, crs)

(cid:21)

= 0.

• Computational zero-knowledge: There exists an efficient simulator S = (S1, S2) such that for all efficient

adversaries A, there exists a negligible function negl(·) such that for all 𝜆 ∈ N,

(cid:12)
(cid:12) Pr (cid:2)A O0 (crs,·,·) (crs) = 1 : crs ← CRSGen(1
(cid:12)
where the oracles O0 and O1 are defined as follows:

𝜆)(cid:3)−Pr (cid:2)A O1 (stS,·,·) (crs) = 1 : (crs, stS) ← S1(1

𝜆)(cid:3) (cid:12)
(cid:12) = negl(𝜆),
(cid:12)

– O0(crs, 𝑥, 𝑤): On input a common reference string crs, a statement 𝑥 ∈ {0, 1}𝑛, and a witness 𝑤 ∈ {0, 1}ℎ,

output Prove(crs, 𝑥, 𝑤) if R (𝑥, 𝑤) = 1. Otherwise, if R (𝑥, 𝑤) = 0, output ⊥.

– O1(stS, 𝑥, 𝑤): On input the simulation state stS, a statement 𝑥 ∈ {0, 1}𝑛, and a witness 𝑤 ∈ {0, 1}ℎ, output

S2(stS, 𝑥) if R (𝑥, 𝑤) = 1. Otherwise, if R (𝑥, 𝑤) = 0, output ⊥.

75

• Simulation-sound extractability: There exists an efficient extraction algorithm E such that for all efficient

adversaries A, there exists a negligible function negl(·) such that for all 𝜆 ∈ N,

Pr



Verify(crs, 𝑥, 𝜋) = 1 ∧ R (𝑥, 𝑤) = 0 ∧ (𝑥, 𝜋) ∉ Q :





(crs, stS) ← S1(1𝜆)
(𝑥, 𝜋) ← A S2 (stS,·) (crs)
𝑤 ← E (stS, 𝑥, 𝜋)








= negl(𝜆),

where S = (S1, S2) is the zero-knowledge simulator (from the computational zero-knowledge requirement)
and Q is the set of queries 𝑥 and simulated outputs 𝜋 made by A to the S2 oracle.

Constructions of simulation-sound extractable NIZKs. A number of works [CHK03, GOS06, GOS12, LPWW20]
have shown how to construct NIZKs for general NP languages from standard bilinear map assumptions (e.g., the
subgroup decision assumption in composite-order pairing groups or the 𝑘-linear assumption in prime-order pairing
groups). Moreover, we can achieve simulation-sound extractability via standard compilers (based on public-key
encryption and one-time signatures [Sah99, DDO+01]).

Compiling semi-malicious security to full security. We now describe our compiler to lift a semi-malicious
multi-authority registered ABE scheme into a fully secure multi-authority registered ABE scheme.
Construction A.2 (Semi-Malicious Multi-Authority Registered ABE to Full Security). Let ΠSM = (SM.GlobalSetup,
SM.KeyGen, SM.Aggregate, SMEncrypt, SM.Decrypt) be a semi-maliciously secure slotted multi-authority registered
ABE scheme on authority identifier space AU = {AU𝜆 }, user identifier space GID = {GID𝜆 }, and policy space
Φ = {Φ𝜆 }. Let ΠNIZK = (CRSGen, Prove, Verify) be a simulation-sound extractable NIZK for the relation

R ((gpp, pk, 𝑖), (sk, 𝑟 )) = 1

if and only if

(pk, sk) = SM.KeyGen(gpp, 𝑖; 𝑟 ).

Let S = (S1, S2) be the associated zero-knowledge simulator and E be the extractor (see Definition A.1). We construct
a slotted multi-authority registered ABE scheme ΠsMA-RABE = (GlobalSetup, KeyGen, IsValid, Aggregate, Encrypt,
Decrypt) with authority identity space AU, user identifier space GID, and policy space Φ as follows:

• GlobalSetup(1𝜆, 1𝐿): On input the security parameter 𝜆 and the slot bound 𝐿, the setup algorithm initializes

the underlying semi-malicious scheme and generates the common reference string for the NIZK:

– Sample (SM.gpp, SM.gep) ← SM.GlobalSetup(1𝜆, 1𝐿).
– Sample crs ← CRSGen(1𝜆).

Output gpp = (SM.gpp, crs) and gep = SM.gep.

• KeyGen(gpp, 𝑖): On input the global public parameters gpp = (SM.gpp, crs), a slot index 𝑖 ∈ [𝐿], the key-
generation algorithm runs the underlying semi-malicious key generation algorithm and then provides a NIZK
proof that the key is well-formed:

– Let 𝜌 be a bound on the number of bits of randomness taken by SM.KeyGen(SM.gpp, ·). Sample 𝑟

{0, 1}𝜌 and (SM.pk, SM.sk) = SM.KeyGen(SM.gpp, 𝑖; 𝑟 ).

r←

– Construct a proof 𝜋 ← Prove(crs, (SM.gpp, SM.pk, 𝑖), (SM.sk, 𝑟 )).

Output the public key pk = (SM.pk, 𝜋) and the secret key sk = SM.sk.

• IsValid(gpp, 𝑖, pk): On input the global public parameters gpp = (SM.gpp, crs), the slot index 𝑖 ∈ [𝐿], and a

public key pk, the validity checking algorithm outputs Verify(crs, (SM.gpp, SM.pk, 𝑖), 𝜋).

• Aggregate(gpp, (gid1

, pk1), . . . , (gid𝐿, pk𝐿)): On input the global public parameters gpp = (SM.gpp, crs) and a
collection of pairs (gid𝑖, pk𝑖 ) for 𝑖 ∈ [𝐿], the aggregation algorithm simply runs the underlying semi-malicious
aggregation algorithm. In more detail, it computes and outputs

(mpk, hsk1, . . . , hsk𝐿) = SM.Aggregate(SM.gpp, (gid1

, SM.pk1), . . . , (gid𝐿, SM.pk𝐿)).

76

• Encrypt(gep, (𝑆enc, 𝜑), {(aid, mpkaid)}aid∈𝑆enc

, 𝜇): On input the encryption parameters gep = SM.gep, the policy

(𝑆enc, 𝜑), a collection of authority public keys mpkaid, and a message 𝜇, the encryption algorithm output
ct ← SM.Encrypt(SM.gep, (𝑆enc, 𝜑), {(aid, mpkaid)}aid∈𝑆enc

, 𝜇).

• Decrypt(gpp, 𝑆, 𝑖, {(aid, skaid, hskaid)}aid∈𝑆, ct): On input the global public parameters gpp = (SM.gpp, crs), a
set of authorities 𝑆, an index 𝑖 ∈ [𝐿], and a collection of secret keys skaid and helper decryption keys hskaid for
aid ∈ 𝑆, and a ciphertext ct, the decryption algorithm outputs

𝑚 ← SM.Decrypt(SM.gpp, 𝑆, 𝑖, {(aid, skaid, hskaid)}aid∈𝑆, ct).

Theorem A.3 (Completeness, Correctness, and Compactness). If ΠNIZK is complete, then Construction A.2 is complete.
Moreover, if ΠSM satisfies correctness and compactness, and ΠNIZK satisfies perfect soundness, then Construction A.2 is
correct and compact.
Proof. We show each property individually. Completeness follows by completeness of the NIZK ΠNIZK while correct-
ness and compactness are directly inherited from the underlying semi-malicious scheme.
• Completeness: By construction IsValid(gpp, 𝑖, (SM.pk, 𝜋)) simply checks that

Verify(crs, (SM.gpp, SM.pk, 𝑖), 𝜋) = 1,

where 𝜋 = Prove(crs, (SM.gpp, SM.pk, 𝑖), (SM, sk, 𝑟 )) and (SM.pk, SM.sk) = SM.KeyGen(SM.gpp, 𝑖; 𝑟 ). By
construction of the relation R, we have R ((SM.gpp, SM.pk, 𝑖), (SM, sk, 𝑟 )) = 1. Completeness now follows
from perfect completeness of ΠNIZK.

• Correctness: Observe that the output of Aggregate, Encrypt, and Decrypt are exactly the same as the
underlying semi-malicious scheme. Moreover, by perfect soundness of ΠNIZK, every public key pk where
IsValid(gpp, 𝑖, pk) is in the support of KeyGen(gpp, 𝑖) (and thus, the support of SM.KeyGen(SM.gpp, 𝑖)). Cor-
rectness now by correctness of the underlying semi-malicious scheme.

• Compactness: Since the global encryption parameters and the master public keys are exactly the same as the
□

underlying semi-malicious scheme, this follows from compactness of the underlying scheme.

Theorem A.4 (Security). Suppose ΠSM is a semi-maliciously-secure multi-authority registered ABE scheme and ΠNIZK
is a simulation-sound extractable NIZK. Then Construction A.2 is a secure multi-authority registered ABE scheme.

Proof. To argue security of our slotted multi-authority registered ABE scheme, we define a sequence of hybrid
experiments. Each experiment is parameterized by an implicit security parameter 𝜆, a bit 𝑏 ∈ {0, 1}, and an adversary
A:

: This is the standard multi-authority ABE security experiment. We recall the main steps here:

• Hyb(𝑏 )
0
– Setup phase: On input the security parameter 1𝜆, adversary A sends the slot count 1𝐿 to the challenger.
The challenger samples gpp and gep according to the specification of the real setup algorithm. Specifically,
it samples (SM.gpp, SM.gep) ← SM.GlobalSetup(1𝜆, 1𝐿) and crs ← CRSGen(1𝜆). The challenger sends
gpp = (SM.gpp, crs) and gep = SM.gep to the adversary. The challenger also initializes a counter ctr ← 0,
a dictionary D, a set of honest authorities H ← ∅, and a set of tuples C ← ∅.
– Pre-challenge query phase: Adversary A can now issue the following queries:

∗ Key-generation query: In a key-generation query, the adversary specifies a slot index 𝑖 ∈ [𝐿].
r← {0, 1}𝜌 , and

The challenger responds by incrementing the counter ctr ← ctr + 1, sampling 𝑟ctr
computing

(SM.pkctr

, SM.skctr) = SM.KeyGen(SM.gpp, 𝑖; 𝑟ctr)
𝜋ctr ← Prove(crs, (SM.pkctr

, SM.gpp, 𝑖), (SM.skctr, 𝑟ctr)).

It replies with pkctr = (ctr, (SM.pkctr
ctr ↦→ (𝑖, (SM.pkctr

, 𝜋ctr), SM.skctr) to the dictionary D.

, 𝜋ctr)) to A. In addition, the challenger adds the mapping

77

∗ Key-corruption query: In a key-corruption query, the adversary specifies an index 1 ≤ 𝑐 ≤ ctr. In

response, the challenger looks up the tuple (𝑖′, pk′, sk′) = D[𝑐] and replies to A with sk′.

– Challenge phase: In the challenge phase, the adversary specifies a challenge policy (𝑆enc, 𝜑 ∗) and two mes-
𝑖,aid).

1 ∈ M. For each aid ∈ 𝑆enc and slot 𝑖 ∈ [𝐿], the adversary specifies a tuple (𝑐𝑖,aid, gid𝑖,aid

sages 𝜇∗
0
The challenger responds by constructing pk𝑖,aid = SM.pk𝑖,aid

, 𝜋𝑖,aid as follows:

, pk∗

, 𝜇∗

∗ If 𝑐𝑖,aid ∈ {1, . . . , ctr}, then the challenger looks up (𝑖′, aid′, pk′, sk′) = D[𝑐𝑖,aid] and sets pk𝑖,aid = pk′.
The challenger adds (𝑖, aid) to C if the adversary issued a key-corruption query on index 𝑐𝑖,aid.

∗ If 𝑐𝑖,aid = ⊥, then the challenger adds (𝑖, aid) to C
∗ In both cases, the challenger then checks that IsValid(gpp, 𝑖, pk𝑖,aid) = 1. Specifically, the challenger
, SM.gpp, 𝑖), 𝜋𝑖,aid) = 1. If not, the challenger halts with output 0.
, hsk1,aid, . . . , hsk𝐿,aid) ← SM.Aggregate(SM.gpp, {(𝑖, SM.pk𝑖,aid)}𝑖 ∈ [𝐿])

The challenger computes (mpkaid
for all aid ∈ 𝑆enc and replies with the ciphertext ct∗ ← Encrypt(gep, (𝑆enc, 𝜑 ∗){mpkaid}aid∈𝑆enc

checks that Verify(crs, (SM.pk𝑖,aid

𝑏).

, 𝜇∗

– Post-challenge query phase: Adversary A can now issue the following queries:

∗ Key-corruption query: Same as in the pre-challenge query phase. If the adversary corrupts a key
with index 𝑐𝑖,aid and the adversary specified 𝑐𝑖,aid in the challenge phase, then the challenger adds
(𝑖, aid) to the corruption set C.

– Output phase: At the end of the experiment, algorithm A outputs a bit 𝑏′ ∈ {0, 1}, which is the output

of the experiment.

• Hyb(𝑏 )
1

: In this experiment, except the challenger uses a simulated CRS in the global parameters and simulated

proofs when answering key-generation queries. The specific changes are as follows:

– Setup phase: Same as Hyb(𝑏 )
0

(S1, S2) is the simulator associated with ΠNIZK.

, except the challenger now samples (crs, stS) ← S1(1𝜆), where S =

– Pre-challenge query phase:

∗ Key-generation query: When algorithm A makes a key-generation query, the challenger replaces
, SM.gpp, 𝑖)).

the proof with a simulated one. Specifically, it now computes 𝜋ctr ← S2(stS, (SM.pkctr

• Hyb(𝑏 )
2

: Same as Hyb(𝑏 )
1

, except in the challenge phase, the challenger aborts if the adversary A produces a
key that is valid (as determined by the IsValid function), but the extraction algorithm fails to produce the key-
generation randomness associated with the provided key. Specifically, the challenger performs the additional
check in the challenge phase:

– Challenge phase: In addition to checking that Verify(crs, (SM.pk𝑖,aid

lenger additionally checks that either

, SM.gpp, 𝑖), 𝜋𝑖,aid) = 1, the chal-

∗ SM.KeyGen(SM.gpp, 𝑖; 𝑟𝑖,aid) = (SM.pk𝑖,aid

, SM.skaid) where

(SM.skaid, 𝑟𝑖,aid) ← E (stS, (SM.pk𝑖,aid

, SM.gpp, 𝑖), 𝜋𝑖,aid)

∗ (SM.pk𝑖,aid

, 𝜋𝑖,aid) = (SM.pkctr𝑖,aid
If either check fails, the challenger aborts with output 0.

, 𝜋ctr𝑖,aid ) for some ctr𝑖,aid ∈ [ctr].

Lemma A.5. Suppose ΠNIZK satisfies computational zero knowledge. Then, for all efficient adversaries A and all
𝑏 ∈ {0, 1}, there exists a negligible function negl(·) such that for all 𝜆 ∈ N,

(cid:12)
(cid:12) Pr[Hyb(𝑏 )

1

(A) = 1] − Pr[Hyb(𝑏 )
0

(A) = 1](cid:12)

(cid:12) ≤ negl(𝜆).

Proof. Suppose there exists an adversary A which can distinguish between Hyb(𝑏 )
1 with non-negligible
0
probability. We use A to construct an adversary B that breaks computational zero knowledge with the same
advantage:

and Hyb(𝑏 )

78

• At the beginning of the game, algorithm B receives a common reference string crs, and has access to a prover

oracle O (·, ·).

• Algorithm B starts running A and simulates an execution of the multi-authority registered ABE security game

as follows:

– Setup Phase: Same as Exp(𝑏 )
0
the global parameters gpp.

, except algorithm B uses crs received from the challenger when constructing

– Pre-challenge query phase:

∗ Key-generation query: Same as Hyb(𝑏 )
0

, except algorithm B generates the proof 𝜋ctr by querying

its oracle. Namely, algorithm B computes 𝜋ctr ← O ((SM.pkctr

, SM.gpp, 𝑖), (SM.skctr, 𝑟ctr)).

∗ Key-corruption query: Algorithm B responds to key-corruption queries exactly as described in

Hyb(𝑏 )
0

and Hyb(𝑏 )
1

.

– Challenge phase: Algorithm B implements the challenge phase exactly as described in Hyb(𝑏 )
0

Hyb(𝑏 )
1

.

and

– Post-challenge query phase: Algorithm B responds to post-challenge queries exactly as described in

Hyb(𝑏 )
0

and Hyb(𝑏 )
1

.

– Output phase: At the end of the game, algorithm A outputs a bit 𝑏′ ∈ {0, 1}, which B also outputs.

By construction, if the CRS is generated using CRSGen and the oracle is implemented by Prove(crs, ·, ·), then algorithm
B perfectly simulates Hyb(𝑏 )
. The claim
0
□
follows.

. If the CRS and the proofs are simulated, then B perfectly simulates Hyb(𝑏 )
1

Lemma A.6. Suppose ΠNIZK satisfies simulation-sound extractability. Then, for all efficient adversaries A and all
𝑏 ∈ {0, 1}, there exists a negligible function negl(·) such that for all 𝜆 ∈ N,

(cid:12)
(cid:12) Pr[Hyb(𝑏 )

2

(A) = 1] − Pr[Hyb(𝑏 )
1

(A) = 1](cid:12)

(cid:12) = negl(𝜆).

Proof. We define an intermediate sequence of hybrid experiments. Let 𝑆enc = {aid1, . . . , aid|𝑆enc | } be the challenge set
of authorities. Then, we define an intermediate experiment as follows:

• Hyb(𝑏 )

1,(𝑖∗,𝑎∗ ) : Same as Hyb(𝑏 )
– Challenge phase: For slots where 𝑖 < 𝑖∗ or where (𝑖 = 𝑖∗ and aid = aid𝑎 for some 𝑎 < 𝑎∗), the challenger

except the challenger implements the challenge phase as follows:

1

additionally checks that either

∗ SM.KeyGen(SM.gpp, 𝑖; 𝑟𝑖,aid) = (SM.pk𝑖,aid

, SM.skaid) where

(SM.skaid, 𝑟𝑖,aid) ← E (stS, (SM.pk𝑖,aid

, SM.gpp, 𝑖), 𝜋𝑖,aid)

∗ (SM.pk𝑖,aid

, 𝜋𝑖,aid) = (SM.pkctr𝑖,aid

, 𝜋ctr𝑖,aid ) for some ctr𝑖,aid ∈ [ctr].

If either check fails, then the challenger halts with output 0.

1,(1,1) is identical to Hyb(𝑏 )

Observe that Hyb(𝑏 )
. Now we show that adjacent
experiments are computationally indistinguishable as long as ΠNIZK is simulation-sound extractable. Suppose there
exists an adversary A which can distinguish between Hyb(𝑏 )
1,(𝑖∗,𝑎∗ ) with non-negligible probability.
We use A to construct an adversary for the simulation-sound extractability game:

1,(𝐿,|𝑆enc |+1) is identical to Hyb(𝑏 )
1,(𝑖∗,𝑎∗ −1) and Hyb(𝑏 )

and Hyb(𝑏 )

1

2

• On input the security parameter 1𝜆 and the common reference string crs, algorithm B starts simulating an
. In the setup phase, it uses crs to simulate the public parameters gpp.

execution of Hyb(𝑏 )
1

• When answering key-generation queries, algorithm B uses oracle access to S2(stS, ·) to simulate the proof 𝜋ctr.

Everything else is simulated according to the specification of Hyb(𝑏 )
1

.

79

• In the challenge phase, let aid∗ = aid𝑎∗. After A outputs its challenge tuples (𝑐𝑖∗,aid∗, gid𝑖∗,aid∗, pk𝑖∗,aid∗), parse
pk𝑖∗,aid∗ = SM.pk𝑖∗,aid∗, 𝜋𝑖∗,aid∗ and output the statement (SM.pk𝑖∗,aid∗, SM.gpp, 𝑖∗) along with the proof 𝜋𝑖∗,aid∗).

By construction, algorithm B perfectly simulates an execution of Hyb(𝑏 )
1,(𝑖∗,𝑎∗ ) for algorithm A. Next,
the only difference between the two experiments is the additional check for index 𝑖 = 𝑖∗ and 𝑎 = 𝑎∗ in Hyb(𝑏 )
1,(𝑖∗,𝑎∗ ) .
Thus, if the outputs of this experiment are different, then A must have produced a public key SM.pk𝑖∗,aid∗ and a proof
𝜋𝑖∗,aid∗ such that the following three conditions all hold:

1,(𝑖∗,𝑎∗ −1) and Hyb(𝑏 )

• SM.pk𝑖∗,aid∗ was not the result of a prior key-generation query;
• (SM.pk𝑖∗,aid∗, SM.skaid) ≠ SM.KeyGen(SM.gpp, 𝑖∗; 𝑟𝑖∗,aid∗), where

(SM.skaid, 𝑟𝑖∗,aid∗) ← E (stS, (SM.pk𝑖∗,aid∗, SM.gpp, 𝑖∗), 𝜋𝑖∗,aid∗);

• Verify(crs, (SM.pk𝑖∗,aid∗, SM.gpp, 𝑖∗), 𝜋𝑖∗,aid∗) = 1.

This means B breaks simulation-sound extractability of ΠNIZK and the claim holds. Finally, since there are |𝑆enc|
1,(𝑖∗ −1,|𝑆enc | ) and Hyb(𝑏 )
authorities (i.e., 𝑎 ∈ [|𝑆enc|]), experiments Hyb(𝑏 )
1,(𝑖∗,1) are identical. The claim now follows by a
□
hybrid argument.

Lemma A.7. Suppose ΠSM is a semi-maliciously-secure multi-authority registered ABE scheme. Then, for all efficient
and admissible adversaries A, there exists a negligible function negl(·) such that for all 𝜆 ∈ N,

(cid:12)
(cid:12) Pr[Hyb(1)

2

(A) = 1] − Pr[Hyb(0)
2

(A) = 1](cid:12)

(cid:12) = negl(𝜆).

Proof. Suppose there exists an efficient algorithm A that can distinguish between experiments Hyb(0)
and Hyb(1)
2
2
with non-negligible advantage. We use A to construct an efficient algorithm B that achieves the same advantage:

• Setup phase: On input the security parameter 1𝜆, algorithm B starts running A on the same security parameter.
Algorithm A outputs the number of slots 1𝐿, which algorithm B forwards to the challenger. The challenger
responds with SM.gpp and SM.gep. Algorithm B samples (crs, stS) ← S1(1𝜆) and sets gpp = (SM.gpp, crs)
and gep = SM.gep. It gives gpp and gep to A. In addition, algorithm B also initializes an empty dictionary Q.

• Pre-challenge query phase: Algorithm B responds to queries as follows:

– Key-generation query: After algorithm A outputs an index 𝑖, algorithm B makes a key-generation
query to its challenger. The challenger responds with a pair (ctr, SM.pk𝑖 ). Algorithm B runs 𝜋𝑖 ←
S2(stS, (SM.gpp, SM.pk𝑖, 𝑖)), and adds the mapping (SM.pk𝑖, 𝜋𝑖 ) ↦→ ctr to Q. Algorithm B replies to A
with (ctr, (SM.pk𝑖, 𝜋𝑖 )).

– Key-corruption query: When A makes a key-corruption query on a counter value 𝑐, algorithm B makes
a key-corruption query on the same counter 𝑐. The challenger responds with SM.sk, which algorithm B
forwards to A.

• Challenge phase: In the challenge phase, the adversary specifies a policy (𝑆enc, 𝜑 ∗) and two messages
1 ∈ M. In addition, for each aid ∈ 𝑆enc and slot 𝑖 ∈ [𝐿], the adversary specifies a tuple (𝑐𝑖,aid, gid𝑖,aid
𝑖,aid).
1 to its challenger. It constructs the

, pk∗

, 𝜇∗

, 𝜇∗

𝜇∗
0
Algorithm B forwards the policy (𝑆enc, 𝜑 ∗) and challenge messages 𝜇∗
0
challenge tuples for each aid ∈ 𝑆enc and slot 𝑖 ∈ [𝐿] as follows:
– If 𝑐𝑖,aid ∈ [ctr], algorithm B simply forwards (𝑐𝑖,aid, gid𝑖,aid
– If 𝑐𝑖,aid = ⊥, algorithm B parses pk𝑖,aid = (SM.pk𝑖,aid

, pk∗

𝑖,aid) to its challenger.
, 𝜋𝑖,aid). We consider two possibilities:

1. If SM.pk𝑖,aid = SM.pkctr𝑖,aid
the tuple (ctr𝑖,aid, gid𝑖,aid

, SM.pk𝑖,aid) to C.

and 𝜋𝑖,aid = 𝜋ctr𝑖,aid for some ctr𝑖,aid ∈ [ctr], then algorithm B forwards

80

2. Otherwise, algorithm B runs (SM.sk𝑖,aid, 𝑟𝑖,aid) ← E (stS, (SM.gpp, SM.pk𝑖,aid
, SM.sk𝑖,aid),

SM.KeyGen(SM.gpp, 𝑖; 𝑟𝑖,aid) ≠ (SM.pk𝑖,aid
then algorithm B aborts with output 0. Otherwise it gives the tuple (⊥, 𝑟𝑖,aid, gid𝑖,aid
its challenger.

, 𝑖), 𝜋𝑖,aid). If

, SM.pk𝑖,aid) to

The challenger responds with a challenge ciphertext ct∗, which B forwards to A.

• Post-challenge query phase: Algorithm B responds to post-challenge queries using the same procedure as

in the pre-challenge query phase.

• Output phase: At the end of the game, algorithm A outputs a bit 𝑏′ ∈ {0, 1}, which B also outputs.

By construction, algorithm B perfectly simulates an execution of the semi-malicious multi-authority registered ABE
security game. Since algorithm B corrupts the same set of keys as A, it is admissible whenever A is admissible. As
such, if ct∗ is an encryption of 𝜇∗
, whereas if ct∗ is an
□
encryption of 𝜇∗

0, then algorithm B perfectly simulates an execution of Hyb(0)

1, then algorithm B perfectly simulates an execution of Hyb(1)

. The claim follows.

2

2

Theorem A.4 now follows from Lemmas A.5 to A.7.

□

B Lifting a Slotted to an Unslotted Scheme (Unbounded)

In this section, we give a simplified version of the transformation from Section 6 that supports an unbounded
number of users (i.e., this transformation can be applied to our 𝑖O construction from Construction 7.6 to obtain a
multi-authority registered ABE scheme that supports an unbounded number of users). Since our 𝑖O scheme does not
require public keys to be generated with respect to a particular slot, and decryption correctness holds regardless of
which “slots” a particular user identifier are registered to between authorities, we can omit the use of cover-free sets
in the transformation below. For this reason, this transformation also preserves the succinct decryption property in
the underlying scheme.

Construction B.1 (Slotted Multi-Authority Registered ABE to Unslotted Scheme). Let 𝜆 be a security parameter.
Let 𝐿 = 𝐿(𝜆) be the number of users, AU = {AU𝜆 }𝜆∈N be a set of authority identifiers, and GID = {GID𝜆 }𝜆∈N
be a set of global user identifiers where |GID𝜆 | ≤ 2𝜆. We use the following conventions and primitives in our
construction:

• Without loss of generality, we assume that the bound on the number of users 𝐿 = 2ℓ is a power of two. Rounding

the bound to the next power of two incurs at most a factor of 2 overhead.

• Let AU′ = {AU′

𝜆 } be a set of authority identifiers where AU′

𝜆 = AU𝜆 × [0, ℓ]. Next, let ΠsRABE =
(sRABE.GlobalSetup, sRABE.KeyGen, sRABE.IsValid, sRABE.Aggregate, sRABE.Encrypt, sRABE.Decrypt) be a
slotted multi-authority registered ABE scheme with authority identifiers AU′ and global identifier space GID.
For ease of exposition, we will assume that ΠsRABE supports polynomial-size Boolean circuits.

• The multi-authority registered ABE scheme will internally maintain ℓ + 1 slotted ABE schemes, where the
𝑘 th scheme is a slotted scheme that will “support” 2𝑘 users. The slotted scheme will have authority identifier
universe AU′ = AU × [0, ℓ].

• Each authority contains auxiliary data auxaid = (ctraid, D0,aid, D1,aid, mpkaid) which contains the following data:

– A counter ctraid that keeps track of the number of registered users in the system.
– A dictionary D0,aid that maps global identifiers gid to a counter ctr (indicating the number of registered

users at the time user gid registered).

– A dictionary D1,aid that maps a counter value ctr to the corresponding set of public keys and helper

decryption keys (gid, {(𝑘, pk𝑘, hsk𝑘 )}𝑘 ∈ [0,ℓ ]).

81

– The current master public key mpkaid = (ctr, mpk0

, . . . , mpkℓ ).

If aux = ⊥, we parse it as (ctr, D0, D1, mpk) where ctr = 0, D0, D1 = ∅, and mpk = (0, ⊥, . . . , ⊥). This
corresponds to a fresh scheme with no registered users.

• The master public keys mpkaid associated with each authority will take the form of (ctr, mpk0

, . . . mpkℓ ), where
ctr is the total number of users registered to this authority, and each mpk𝑘 is a master public key of the
underlying slotted scheme ΠsRABE.

• Helper decryption keys hskaid,gid will take the form of (ctr, hsk0, . . . hskℓ ), where ctr is a counter (indicating
the number of registered users at the time user gid registered) and each hsk𝑘 is a helper decryption key for the
underlying slotted scheme ΠsRABE.

We now construct a multi-authority registered ABE scheme ΠMA-RABE = (GlobalSetup, KeyGen, RegPK, UpdateKey,
Encrypt, Decrypt) as follows:

• Setup(1𝜆, 𝐿): On input the security parameter 𝜆, and a bound on the number of users 𝐿 = 2ℓ , the setup algorithm

runs the setup algorithm for the slotted scheme:

sRABE.gpp ← sRABE.GlobalSetup(1

𝜆, 1

𝐿).

Then, it samples “dummy” public keys for each slot 𝑗 ∈ [𝐿] and 𝑘 ∈ [0, ℓ]:

(cid:0)pk′

𝑗,𝑘, sk′
𝑗,𝑘

(cid:1) ← sRABE.KeyGen(sRABE.gpp, 𝑗).

It outputs the global public parameters

gpp = (sRABE.gpp, {pk′

𝑗,𝑘 } 𝑗 ∈ [𝐿],𝑘 ∈ [0,ℓ ]).

• KeyGen(gpp, gid): On input the common reference string gpp = sRABE.gpp and a user identifier gid, the
key-generation algorithm generates several public/secret key-pairs for the underlying scheme. Specifically,
for 𝑘 ∈ [0, ℓ], it generates (pk𝑘, sk𝑘 ) ← sRABE.KeyGen(sRABE.gpp). Output pk = {(𝑘, pk𝑘 )}𝑘 ∈ [0,ℓ ] and
sk = {(𝑘, sk𝑘 )}𝑘 ∈ [0,ℓ ].

• RegPK(gpp, auxaid, gid, pk): On input the common reference string gpp = (sRABE.gpp, {pk′

𝑗,𝑘 } 𝑗 ∈ [𝐿],𝑘 ∈ [0,ℓ ]),
the auxiliary data aux = (ctr, D0, D1, mpk), a user identifier gid and a public key pk = ({(𝑘, pk𝑘 )}𝑘 ∈ [0,ℓ ]), the
registration algorithm proceeds as follows:

– For each 𝑘 ∈ [0, ℓ], check that sRABE.IsValid(sRABE.gpp, pk𝑘 ) = 1. Otherwise, the algorithm halts and

outputs the current auxiliary data aux and master public key mpk.

– If D0 [gid] ≠ ⊥, the algorithm halts and outputs the current auxiliary data aux and master public key mpk.

Otherwise, update D0 [gid] = ctr.

– For 𝑘 ∗ ∈ [0, ℓ], check if ctr + 1 = 0 mod 2𝑘 ∗

. If so, registration algorithm performs the following update

procedure:

∗ For 𝑖 ∈ [ctr − 2𝑘 + 1, ctr], look up (gid𝑖, {(pk𝑖,𝑘, hsk𝑖,𝑘 )}𝑘 ∈ [0,ℓ ]) = D0 [𝑖], and set

Otherwise set

pk∗

𝑖 = pk𝑖,𝑘 ∗

and gid∗

𝑖 = gid𝑖 .

pk∗

𝑖 = pk′
𝑖,𝑘

and gid𝑖 = 0.

∗ Compute the aggregated parameters

(cid:0)mpk∗

𝑘, {(𝑖, hsk∗

𝑖,𝑘 )}𝑖 ∈ [𝐿]

(cid:1) = sRABE.Aggregate(sRABE.gpp, (gid∗
1

, pk∗

1), . . . , (gid∗

𝐿, pk∗

𝐿)).

∗ For each 𝑖 ∈ [ctr − 2𝑘 + 1, ctr], update hsk𝑖,𝑘 ∗ = hsk∗

ctr,𝑘 ∗ in D1. Finally, update mpk𝑘 = mpk∗

𝑘

82

– Finally, the registration algorithm increments ctr = ctr + 1 and outputs the new master public key

mpk = (ctr, mpk0

, . . . mpkℓ ) and updated auxiliary data aux = (ctr, D0, D1, mpk).

• UpdateKey(gpp, auxaid, gid): On input the global public parameters gpp, the auxiliary data for an authority
auxaid = (ctraux, D0, D1, mpk), and a user identifier gid, the update algorithm looks up ctrgid = D0 [gid]. It then
looks up (gid, {(pk𝑘, hsk𝑘 }𝑘 ∈ [0,ℓ ]) = D1 [ctrgid]. The update algorithm outputs (ctrgid, hsk0, . . . , hskℓ ).

• Encrypt(gpp, (𝑆enc, 𝜑), {(aid, mpkaid)}aid∈𝑆enc

policy 𝜑, the master public keys mpkaid = (ctraid, mpkaid,0
algorithm generates a new authority set

, 𝜇): On input the global parameters gpp, a set of authorities 𝑆enc, a
, . . . , mpkaid,ℓ ), and a message 𝜇 ∈ M, the encryption

𝑆 ′
enc = {(aid, 𝑘) | aid ∈ 𝑆enc, 𝑘 ∈ [0, ℓ]},

and constructs the extended policy 𝜑 ′ by substituting each appearance of attribute aid in the policy 𝜑 with the
clause (cid:0)(cid:212)𝑘 ∈ [0,ℓ ] (aid, 𝑘)(cid:1). It then computes

ct′ ← sRABE.Encrypt(gpp, (𝑆 ′

enc

, 𝜑 ′), {((aid, 𝑘), mpkaid,𝑘 )} (aid,𝑘 ) ∈𝑆 ′

enc

, 𝜇).

It outputs the ciphertext (ct′, {ctraid}aid∈𝑆enc ).

• Decrypt(𝑆, {(skaid, hskaid,gid)}aid∈𝑆, ct): On input the attribute set 𝑆 ⊆ 𝑆enc, a collection of secret keys skaid =

(gid, {skaid,𝑘 }𝑘 ∈ [0,ℓ ]), a collection of helper keys

hskaid = (ctraid,gid, hskaid,gid,0, . . . , hskaid,gid,ℓ ),

and a ciphertext ct = (ct′, {ctraid}aid∈𝑆enc), the decryption algorithm proceeds as follows:

– For each aid ∈ 𝑆, let 𝑘aid be the index of the most significant bit where ctraid and ctraid,gid differ.
– If hskaid,gid,𝑘aid = ⊥, abort and output ⊥.

Otherwise, output sRABE.Decrypt({skaid,𝑘aid hskaid,𝑘aid }aid∈𝑆, ct′).

The correctness and security analysis follow analogously to that of Construction 6.4 (see Section 6).

C Function-Binding Hash Functions for Unique Block Selection

In this section, we show how to construct a function-binding hash function (Definition 7.2) for the unique-block-
selection predicate (Definition 7.3) we need in Construction 7.6. Our construction uses leveled homomorphic
encryption in a similar way as constructions of somewhere statistically binding hash functions [HW15] and function-
binding hash functions for disjunctions of block-wise predicates [FWW23]. We start by recalling the notion of leveled
homomorphic encryption we use.

Definition C.1 (Leveled Homomorphic Encryption). A leveled homomorphic encryption (LHE) scheme [Gen09]
with message space M = {M𝜆 } is a tuple ΠLHE = (KeyGen, Encrypt, Decrypt, Eval) with the following syntax:

• KeyGen(1𝜆, 1𝐿) → (pk, sk): On input the security parameter 𝜆 and a depth bound 𝐿, the key-generation

algorithm outputs a public/secret key-pair (pk, sk).

• Encrypt(pk, 𝑚) → ct: On input a public key pk and a message 𝑚 ∈ M𝜆, the encryption algorithm outputs a

ciphertext ct.

• Decrypt(sk, ct) → 𝑚/⊥: On input a secret key sk and a ciphertext ct, the decryption algorithm outputs a

message 𝑚 or ⊥ in case of decryption error.

• Eval(pk, 𝐶, ct) → ct′: On input a public key pk, a Boolean circuit 𝐶 : M𝜆 → M𝜆, the evaluation algorithm

outputs a ciphertext ct′. This algorithm is deterministic.

83

Moreover, we require ΠLHE satisfy the following properties:

• Correctness: For all 𝜆, 𝐿 ∈ N and 𝑥 ∈ M, and Boolean circuits 𝐶 : M → M of depth at most 𝐿:

Pr



Decrypt(sk, ct′) = 𝐶 (𝑥) :





(pk, sk) ← KeyGen(1𝜆, 1𝐿)
ct ← Encrypt(pk, 𝑥)
ct′ ← Eval(pk, 𝐶, ct)

= 1.








• Compactness: There exists a polynomial 𝑝Eval such that for all 𝜆, 𝐿 ∈ N, all (pk, sk) ← KeyGen(1𝜆, 1𝐿), all

inputs 𝑥 ∈ M, ciphertexts ct ← Encrypt(pk, 𝑥) and circuits 𝐶 of depth ≤ 𝐿,

|Eval(pk, 𝐶, ct)| ≤ 𝑝Eval (𝜆, 𝐿, |𝐶 (𝑥)|).

• Semantic security: For a bit 𝑏 ∈ {0, 1} and an adversary A, we define the semantic security game as follows:

1. On input the security parameter 1𝜆, the adversary A outputs a depth bound 1𝐿.
2. The challenger samples (pk, sk) ← KeyGen(1𝜆, 1𝐿) and replies to A with pk.
3. The adversary A outputs two messages 𝑚0, 𝑚1 ∈ M. The challenger responds with ct ← Encrypt(pk, 𝑚𝑏).
4. The adversary outputs a bit 𝑏′ ∈ {0, 1}, which is the output of the experiment.

We say the encryption scheme is semantically secure if for all efficient adversaries A, there exists a negligible
function negl(·) such that for all 𝜆 ∈ N,

|Pr[𝑏′ = 1 | 𝑏 = 0] − Pr[𝑏′ = 1 | 𝑏 = 1] | = negl(𝜆).

• Polylogarithmic decryption depth: There exists a polynomial 𝑝Decrypt such that for all 𝜆, 𝐿 ∈ 𝑁 and
all (pk, sk) in the support of KeyGen(1𝜆, 1𝐿), the decryption circuit computing Decrypt(sk, ·) has depth ≤
𝑝Decrypt (log 𝜆, log 𝐿).

Binary tree notation.
Similar to [FWW23], we use a Merkle-tree like structure [Mer89] in our construction. First,
a Merkle tree of depth ℓ is a complete binary tree with 2ℓ leaf nodes. We say the leaf nodes are at level 0 and the root
node is at level ℓ. We associate each leaf node with an arbitrary fixed-length value. The values of internal nodes in
levels 𝑘 ∈ [ℓ] are obtained by applying a two-to-one hash function to the two values associated with its child nodes.
We index the nodes by a pair (𝑘, 𝑖) ∈ [0, ℓ] × [1, 2ℓ −𝑘 ], where 𝑘 denotes the level and 𝑖 denotes the node index within
the level. Under our conventions, the node (𝑘, 𝑖) is the parent node of (𝑘 − 1, 2𝑖 − 1) and (𝑘 − 1, 2𝑖).

It is often helpful to refer to structured collections of nodes, such as paths or sub-trees. For a leaf node at index 𝑖,
let path(𝑖) be the set of nodes along the path from leaf 𝑖 to the root. For a set of leaves 𝑆, we define ST(𝑆) to denote
the union of all paths associated with the leaves in 𝑆. A node’s sibling sib(𝑘, 𝑖) is defined to be the (unique) node with
the same parent ((𝑘, 𝑖 + 1) when 𝑖 = 1 mod 2 and (𝑘, 𝑖 − 1) otherwise). Finally, we use dangling(𝑆) or dangling(𝑖) to
denote the set of siblings of ST(𝑆) or path(𝑖) respectively.

Construction C.2 (Function-Binding Hash). Let 𝜆 be a security parameter. Without loss of generality, we assume that
the maximum number of blocks 𝑁 is always a power of two. We construct a function-binding hash with block length
ℓblk ∈ poly(𝜆) for the class of family of unique-block-selection functions (Definition 7.3) induced by polynomial-size
predicates (of size at most 𝑠 = 𝑠 (𝜆)). We define the following building blocks and conventions:

• Let ΠLHE = (LHE.KeyGen, LHE.Encrypt, LHE.Decrypt, LHE.Eval) be a leveled homomorphic encryption scheme.

Our construction will require encrypting messages of the following form:

– The first type of messages is a pair (𝑐, 𝑥𝑖 ), where 𝑐 ∈ {0, 1, 2} and 𝑥𝑖 ∈ {0, 1}ℓblk .
– The second type of messages consists of a secret key for the ΠLHE scheme.

We take the message space of ΠLHE to be sufficiently large enough to encrypt both types of messages.

84

• For a block 𝑥𝑖 ∈ {0, 1}ℓ

𝑔 : {0, 1}ℓblk → {0, 1} and outputs

blk, let 𝐶𝑥𝑖 (𝑔) be the universal circuit that takes as input the describe of a predicate

𝐶𝑥𝑖 (𝑔) =

(cid:40)

(1, 𝑥𝑖 )
(0, 0ℓblk )

𝑔(𝑥𝑖 ) = 1
otherwise.

Let 𝑑0 be the depth of the universal circuit 𝐶𝑥𝑖 for evaluating circuits of size at most 𝑠 = 𝑠 (𝜆). Note that
𝑑0 = poly(𝑠) ∈ poly(𝜆).

• Let 𝐶merge,𝑑 [ct0, ct1] (sk) be a circuit (parameterized by depth 𝑑) that takes as input an LHE secret key sk

(supporting depth 𝑑 computation) and first computes

(𝑐0, 𝑥0) = LHE.Decrypt(sk, ct0)
(𝑐1, 𝑥1) = LHE.Decrypt(sk, ct1).

Then it outputs

𝐶merge,𝑑 [ct0, ct1] (sk) =




• For 𝑘 ∈ [ℓ], we recursively define 𝑑𝑘 to be the depth of the circuit 𝐶merge,𝑑𝑘 −1 [ct0, ct1] (sk). Note that 𝑑0 is
defined as above. Since ΠLHE supports polylogarithmic-depth decryption, the circuit 𝐶merge,𝑑𝑘 −1 [ct0, ct1] can be
implemented in 𝑝Decrypt(log 𝜆, log 𝑑𝑘 −1) + 𝑂 (1) depth, meaning we can write 𝑑𝑘 = poly(𝜆, log 𝑘).

𝑐0 = 1 ∧ 𝑐1 = 0
𝑐0 = 0 ∧ 𝑐1 = 1
𝑐0 = 0 ∧ 𝑐1 = 0
otherwise.

(1, 𝑥0)
(1, 𝑥1)
(0, 0ℓblk )
(2, 0ℓblk )

We now construct the function-binding hash function ΠFB = (Setup, SetupBinding, Hash, Open, Verify) as follows:
• Setup(1𝜆, 𝑁 ): On input the security parameter 𝜆 and a bound 𝑁 = 2ℓ on the number of inputs, the setup
algorithm samples encryption keys (pk𝑘, sk𝑘 ) ← LHE.Setup(1𝜆, 1𝑑𝑘 ) for each 𝑘 ∈ [0, ℓ]. Then, it computes the
ciphertext ct0 ← LHE.Encrypt(pk0
, 𝑔⊥), where 𝑔⊥ is the function that outputs 0 on all inputs. For each 𝑘 ∈ [ℓ],
compute ct𝑘 ← LHE.Encrypt(pk𝑘, ⊥). Finally, it outputs hk = {(𝑘, pk𝑘, ct𝑘 )}𝑘 ∈ [0,ℓ ].

• SetupBinding(1𝜆, 𝑁 , 𝑔): On input the security parameter 𝜆, a bound 𝑁 = 2ℓ on the number of inputs, and
a predicate 𝑔, the setup algorithm samples encryption keys (pk𝑘, sk𝑘 ) ← LHE.Setup(1𝜆, 1𝑑𝑘 ) for each 𝑘 ∈
[0, ℓ]. Then, it computes the ciphertext ct0 ← LHE.Encrypt(pk0
, 𝑔). For each 𝑘 ∈ [ℓ], it computes ct𝑘 ←
LHE.Encrypt(pk𝑘, sk𝑘 −1). Finally, it outputs hk = {(𝑘, pk𝑘, ct𝑘 )}𝑘 ∈ [0,ℓ ].

• Hash(hk, x): On input a hash key hk = {(𝑘, pk𝑘, ct𝑘 )}𝑘 ∈ [0,ℓ ] and an input x = (𝑥1, . . . , 𝑥𝑛) for 𝑛 ≤ 𝑁 , the hash
algorithm constructs a Merkle tree (on 𝑁 nodes). First, it associates a ciphertext with each of the 𝑁 leaf nodes:

– If 𝑖 ≤ 𝑛, set ct𝑖,0 = LHE.Eval(pk0
– If 𝑖 > 𝑛, set ct𝑖,0 = LHE.Encrypt(pk0

, 𝐶𝑥𝑖 , ct0).

, (0, 0ℓblk); 0𝜆) using fixed randomness 0𝜆.

Then, for each 𝑘 ∈ [ℓ] and 𝑖 ∈ [2ℓ −𝑘 ], the hash algorithm computes the value of each internal node (𝑘, 𝑖) as
follows:

ct𝑘,𝑖 = LHE.Eval(pk𝑘, 𝐶merge,𝑑𝑘 −1 [ct𝑘 −1,2𝑖 −1, ct𝑘 −1,2𝑖 ], ct𝑘 ).

(C.1)

The output is the value of the root note ℎ = (ctℓ,1, 𝑛).

• Open(hk, x, 𝑖): On input the hash key hk and an input x = (𝑥1, . . . , 𝑥𝑛), the prover constructs the Merkle tree

as in Hash. Then it outputs the opening 𝜋𝑖 as the values of the nodes in dangling(𝑖).

• Verify(hk, ℎ, 𝑆, {(𝑖, 𝑥𝑖, 𝜋𝑖 )}𝑖 ∈𝑆 ): On input the hash key hk, the hash ℎ = (ct∗, 𝑛), a set of indices 𝑆 ⊆ [𝑛], and the
values 𝑥𝑖 and openings 𝜋𝑖 for each index 𝑖 ∈ 𝑆, the verification algorithm proceeds as follows for each 𝑖 ∈ 𝑆:

– Compute the leaf node ct𝑖,0 = LHE.Eval(pk0

, 𝐶𝑥𝑖 , ct0).

85

– Next, it parses 𝜋𝑖 to be the value of the the nodes in dangling(𝑖). For each 𝑘 ∈ [ℓ], it finds the sibling of
the previous level’s node in dangling(𝑖), and recomputes path(𝑖) using Eq. (C.1). Whenever there exists
an index 𝑖′ where path(𝑖) intersects dangling(𝑖′), the verification algorithm checks that the associated
values match.

This proceeds until it computes the value ctℓ,1 associated with the root node. The verification algorithm outputs
1 if ct∗ = ctℓ,1 and outputs 0 otherwise.

Theorem C.3 (Correctness). Construction C.2 is correct.

Proof. By construction, the Open and Verify algorithms compute path(𝑖) on the same inputs and using the same
procedure. Since these are deterministic algorithm, they will always produce the same root, so correctness holds. □

Theorem C.4 (Computational Function Hiding). Suppose ΠLHE is semantically secure. Then Construction C.2 satisfies
computational function hiding.

Proof. We start by defining a modified Setup𝑘 ′ algorithm indexed by 𝑘 ′ ∈ [ℓ]:

• Setup𝑘 ′ (1𝜆, 𝑁 , 𝑔) On input the security parameter 𝜆 and a bound 𝑁 = 2ℓ on the number of inputs, the setup
algorithm samples encryption keys (pk𝑘, sk𝑘 ) ← LHE.Setup(1𝜆, 1𝑑𝑘 ) for each 𝑘 ∈ [0, ℓ]. Then, it computes the
ciphertext ct0 ← LHE.Encrypt(pk0
, 𝑔) For each 𝑘 ∈ [𝑘 ′], it computes ct𝑘 ← LHE.Encrypt(pk𝑘, sk𝑘 −1). Other-
wise, for 𝑘 ∈ [𝑘 ′ + 1, ℓ], it computes ct𝑘 ← LHE.Encrypt(pk𝑘, ⊥). Finally, it outputs hk = {(𝑘, pk𝑘, ct𝑘 )}𝑘 ∈ [0,ℓ ].

We will argue through a sequence of hybrids that the hash keys output by Setup𝑘 ′ −1 and Setup𝑘 ′ are computationally
indistinguishable for all 𝑘 ′ ∈ [ℓ]. Since the hash key output by Setupℓ is exactly SetupBinding, function hiding
follows. More formally, we define a series of hybrids as follows:

• Hyb(𝑏 )
𝑘 ′

: This is the computational function hiding game, where the challenger samples the hash key hk using

Setup𝑘 ′ instead of SetupBinding. Formally, the experiment proceeds as follows:

1. On input the security parameter 1𝜆, algorithm A outputs the number of blocks 𝑁 ∈ N (in binary) and a

predicate function 𝑔.

2. The challenger samples hk0 ← Setup(1𝜆, 𝑁 ), hk1 ← Setup𝑘 ′ (1𝜆, 𝑁 , 𝑔) and gives hk𝑏 to A.
3. Algorithm A outputs a bit 𝑏′ ∈ {0, 1}, which is also the output of the experiment.

Lemma C.5. Suppose ΠLHE is semantically secure. Then for all efficient adversaries A, there exists a negligible function
negl(·) such that for all 𝜆 ∈ N

(cid:12)
(cid:12)Pr[Hyb(0)
(cid:12)

0

(A) = 1] − Pr[Hyb(1)
0

(A) = 1]

(cid:12)
(cid:12) = negl(𝜆).
(cid:12)

Proof. Assume there exists an efficient adversary A which has with non-negligible advantage 𝜀 in Hyb(𝑏 )
0
to construct a new adversary B that breaks semantic security of ΠLHE with the same advantage:

. We use A

• On input the security parameter 1𝜆, algorithm B starts by sending the depth parameter 1𝑑0 to the challenger.

The challenger replies with the public key pk∗
0.

• Algorithm B begins running A on the same security parameter. Algorithm A sends a length parameter 𝑁 and

a predicate 𝑔.

• Algorithm B chooses 𝑔⊥ and 𝑔 as its challenge messages and receives a challenge ciphertext ct∗.
• Algorithm B constructs hk as in Setup(1𝜆, 𝑁 ), but sets pk0 = pk∗ and ct0 = ct∗. It gives hk to A.
• At the end of the game, algorithm A outputs a bit 𝑏′ ∈ {0, 1}, which B also outputs.

86

By construction, if ct∗ is an encryption of 𝑔⊥, then hk is generated according to the specification of Setup, whereas
if ct∗ is an encryption of 𝑔, then hk is generated according to the specification of Setup0. Note that since ct1 is an
encryption of ⊥ (and not sk0) in both Setup and Setup0, algorithm B can perfectly simulate Hyb(𝑏 )
. Thus, algorithm
□
B breaks semantic security with the same advantage as A, which proves the claim.

0

Lemma C.6. Suppose ΠLHE is semantically secure. Then for all 𝑘 ′ ∈ [ℓ], all 𝑏 ∈ {0, 1}, and all efficient adversaries A,
there exists a negligible function negl(·) such that for all 𝜆 ∈ N,

(cid:12)
(cid:12)Pr[Hyb(𝑏 )
(cid:12)

𝑘 ′ −1

(A) = 1] − Pr[Hyb(𝑏 )

𝑘 ′ (A) = 1]

(cid:12)
(cid:12) = negl(𝜆).
(cid:12)

Proof. This follows from a similar argument as the proof of Lemma C.5. Assume there exists an efficient adversary A
that can distinguish Hyb(𝑏 )
𝑘 ′ −1 from Hyb(𝑏 )
𝑘 ′ with non-negligible advantage 𝜀. We use A to construct a new adversary
B that breaks semantic security of ΠLHE with the same advantage:

• On input the security parameter 1𝜆, algorithm B starts by sending the depth parameter 1𝑑𝑘 to the challenger.

The challenger replies with the public key pk∗
𝑘 ′ .

• Algorithm B starts running A on the same security parameter. Algorithm A sends a length parameter 𝑁 and

a predicate 𝑔.

• Algorithm B samples (pk𝑘 ′ −1

, sk𝑘 ′ −1) ← LHE.Setup(1𝜆, 1𝑑𝑘′ −1), and sends challenge messages ⊥ and sk𝑘 ′ −1 to

the challenger. The challenger replies with a ciphertext ct∗.

• Algorithm B constructs hk0 according to the specification of Setup(1𝜆, 𝑁 ) and hk1 according to the specification
𝑘 ′ and ct∗ received from the previous steps in place of

of Setup𝑘 ′ −1(1𝜆, 𝑁 , 𝑔) except it substitutes pk𝑘 ′ −1, pk∗
pk𝑘 ′ −1

, pk𝑘 ′ and ct𝑘 ′ , respectively. Finally, it forwards hk𝑏 to A.

• At the end of the game, algorithm A outputs a bit 𝑏′ ∈ {0, 1}, which B also outputs.

By construction, if ct∗ is an encryption of ⊥, then hk1 is generated according to the specification of Setup𝑘 ′ −1, whereas
if ct∗ is an encryption of sk𝑘 ′ −1, then hk1 is generated according to the specification of Setup𝑘 ′ . As before, note that
since ct𝑘 ′+1 is an encryption of ⊥ (and not sk𝑘 ′ ) in both Setup𝑘 ′ −1 and Setup𝑘 ′ , so algorithm B can perfectly simulate
these hybrids. Thus, algorithm B breaks semantic security with the same advantage as A, which proves the claim. □

Combining Lemmas C.5 and C.6, we conclude Construction C.2 satisfies computational function hiding.

□

Theorem C.7 (Statistical Function Binding). Suppose ΠLHE satisfies perfect correctness. Then Construction C.2 satisfies
statistical function binding.

Proof. Our construction is in fact perfectly function binding. To reason about this, we first show the following
invariant:
Lemma C.8. Let 𝑔 be any predicate (of circuit size at most 𝑠 = 𝑠 (𝜆)) and suppose the hash key is sampled as hk ←
SetupBinding(1𝜆, 𝑁 , 𝑔) for some 𝑁 = 2ℓ . Take any input x = (𝑥1, . . . , 𝑥𝑛) where 𝑛 ≤ 𝑁 and let ℎ = Hash(hk, x). Let
𝑖 )}𝑖 ∈𝑆 be a collection of values and openings for an arbitrary subset of leaf nodes 𝑆 ⊆ [𝑛]. Suppose moreover that
{(𝑖, 𝑥 ∗

𝑖 , 𝜋 ∗

Verify(hk, ℎ, 𝑆, {(𝑖, 𝑥 ∗

𝑖 , 𝜋 ∗

𝑖 )}𝑖 ∈𝑆 ) = 1.

Recall that each proof 𝜋 ∗
following invariant holds for all of the nodes along ST(𝑆)7:

𝑖 contains the values of the nodes in dangling(𝑖). This is sufficient to compute path(𝑖). Then, the

• Let (𝑘, 𝑖) be an arbitrary node in ST(𝑆). Then, the associated value ct𝑘,𝑖 is an encryption of (𝑐∗, 𝑥 ∗), where the

following properties hold:

1. If 𝑐∗ = 0, then there are no leaf nodes 𝑥 𝑗 where 𝑔(𝑥 𝑗 ) = 1.

7Recall that ST(𝑆 ) denotes the union of all paths from the nodes in 𝑆 to the root.

87

2. If 𝑐∗ = 1, there is at most one leaf node 𝑥 𝑗 in the sub-tree rooted at (𝑘, 𝑖) where 𝑔(𝑥 𝑗 ) = 1. In addition:

(a) If such an 𝑥 𝑗 exists, then 𝑥 𝑗 = 𝑥 ∗.
(b) If the sub-tree rooted at (𝑘, 𝑖) is complete, such an 𝑥 𝑗 exists.

3. If 𝑐∗ = 2 and the sub-tree rooted at (𝑘, 𝑖) is complete, there are at least two leaf nodes 𝑥 𝑗, 𝑥 𝑗 ′ where 𝑗 ≠ 𝑗 ′ and

𝑔(𝑥 𝑗 ) = 1 = 𝑔(𝑥 𝑗 ′ ).

Proof. We argue that this invariant holds for the nodes in ST(𝑆) inductively (from the leaves to the root):

• Base case: Suppose 𝑘 = 0. Recall that for a leaf node 𝑥 𝑗 , this hash is computed by homomorphically evaluating
𝐶𝑥 𝑗 on ct0, where ct0 an encryption of the function 𝑔. By definition of 𝑔, this produces an encryption of (1, 𝑥 𝑗 )
when 𝑔(𝑥 𝑗 ) = 1 and an encryption of (0, ⊥) otherwise. Since this is the only leaf node in this sub-tree, the
invariant holds.

• Inductive step: Consider an arbitrary node (𝑘, 𝑖) ∈ ST(𝑆). We consider two cases:

– Suppose both child nodes of (𝑘, 𝑖) are in ST(𝑆). First, we can apply our invariant to the ciphertexts
associated with these two child nodes, ct𝑘 −1,2𝑖 −1, ct𝑘 −1,2𝑖 . By construction, from Eq. (C.1), the value ct𝑘,𝑖 is
obtained by homomorphically evaluating 𝐶merge,𝑑𝑘 −1 [ct𝑘 −1,2𝑖 −1, ct𝑘 −1,2𝑖 ] on ct𝑘 . By perfect correctness of
ΠLHE, this will decrypt to some pair of values (𝑐0, 𝑥0) and (𝑐1, 𝑥1) respectively. We consider the following
sub-cases:

∗ Suppose 𝑐0 = 𝑐1 = 0. From the induction hypothesis (Condition 1), this means (𝑘 − 1, 2𝑖 − 1) and
(𝑘 − 1, 2𝑖) have no leaves which satisfy predicate 𝑔. Since these are the only children of (𝑘, 𝑖), it
follows that (𝑘, 𝑖) also has no such leaves that satisfy 𝑔. In this case, 𝐶merge,𝑑𝑘 −1 [ct𝑘 −1,2𝑖 −1, ct𝑘 −1,2𝑖 ]
outputs (0, 0ℓblk ). Correspondingly, the induction invariant is preserved.

∗ Suppose 𝑐0 = 1 and 𝑐1 = 0. In this case, 𝐶merge,𝑑𝑘 −1 [ct𝑘 −1,2𝑖 −1, ct𝑘 −1,2𝑖 ] outputs (1, 𝑥0). We argue that
this satisfies the induction invariant. By the induction hypothesis (Conditions 1 and 2), the node
(𝑘 − 1, 2𝑖 − 1) has at most one child which satisfies 𝑔 while the node (𝑘 − 1, 2𝑖) has none. This means
(𝑘, 𝑖) also has at most one child that satisfies the predicate, which satisfies Condition 2. We now
consider the additional property:

· If the sub-tree rooted at (𝑘, 𝑖) contains a leaf 𝑥 𝑗 that satisfies the predicate 𝑔, then it must be
contained in the sub-tree rooted at (𝑘 − 1, 2𝑖 − 1). By the induction hypothesis (Condition 2a),
this means 𝑥 𝑗 = 𝑥0, so Condition 2a continues to hold.

· Next, suppose the sub-tree rooted at (𝑘, 𝑖) is complete. This also means the sub-tree rooted at

(𝑘 − 1, 2𝑖 − 1) is also complete, so Condition 2b continues to hold.

∗ Suppose 𝑐0 = 0 and 𝑐1 = 1. This proceeds analogous to the previous case.
∗ Finally, suppose that either 𝑐0 = 2, 𝑐1 = 2, or 𝑐0 = 𝑐1 = 1. In this case, 𝐶merge,𝑑𝑘 −1 [ct𝑘 −1,2𝑖 −1, ct𝑘 −1,2𝑖 ]
outputs (2, 0ℓblk ). If the sub-tree rooted at (𝑘, 𝑖) is not complete, then Condition 3 holds vacuously.
Consider the case where the sub-tree rooted at (𝑘, 𝑖) is complete. This means that the sub-trees
rooted at (𝑘 − 1, 2𝑖 − 1) and (𝑘 − 1, 2𝑖) are also complete. By the induction hypothesis, this means that
either there are at least two leaves which satisfy 𝑔 in one of the sub-trees (applying Condition 3 of
the induction invariant when 𝑐0 = 2 or 𝑐1 = 2) or there is exactly one such leaf node in each sub-tree
(applying Condition 2b to both sub-trees when 𝑐0 = 𝑐1 = 1). In either case, there are at least two leaf
nodes in the sub-tree rooted at (𝑘, 𝑖) that satisfy the predicate, and the claim holds.

– Suppose that only one child of (𝑘, 𝑖) is in ST(𝑆). By construction, this means the sub-tree rooted at
(𝑘, 𝑖) cannot be complete. Without loss of generality, suppose (𝑘 − 1, 2𝑖 − 1) ∈ ST(𝑆). This means
In this case, we simply apply our induction invariant to (𝑘 − 1, 2𝑖 − 1).
(𝑘 − 1, 2𝑖) ∈ dangling(𝑆).
As in the previous case, let (𝑐0, 𝑥0) be the decryption of ct𝑘 −1,2𝑖 −1, and let (𝑐∗, 𝑥 ∗) be the output of
𝐶merge,𝑑𝑘 −1 [ct𝑘 −1,2𝑖 −1, ct𝑘 −1,2𝑖 ]. We consider two sub-cases:

∗ Suppose 𝑐0 = 0. By the induction hypothesis, there are no leaves 𝑥 𝑗 in the sub-tree rooted at
(𝑘 − 1, 2𝑖 − 1) such that 𝑔(𝑥 𝑗 ) = 1. Since (𝑘 − 1, 2𝑖) is a dangling node, the only leaves of (𝑘, 𝑖) in
ST(𝑆) are the leaves in the sub-tree rooted at (𝑘 − 1, 2𝑖 − 1). Thus, we conclude there are no leaves in

88

the sub-tree rooted at (𝑘, 𝑖) where 𝑔(𝑥 𝑗 ) = 1. This satisfies the induction invariant whether 𝑐∗ = 0 or
𝑐∗ = 1.

∗ Suppose 𝑐0 = 1. By the induction hypothesis, there is at most one leaf 𝑥 𝑗 in the sub-tree rooted at
(𝑘 − 1, 2𝑖 − 1) where 𝑔(𝑥 𝑗 ) = 1. By construction of 𝐶merge, if 𝑐0 = 1, then 𝑐∗ ≥ 1. Since (𝑘 − 1, 2𝑖 − 1)
is a dangling node and has no leaves in the sub-tree rooted at ST(𝑆), we again conclude that there is
at most one leaf in the sub-tree rooted at (𝑘, 𝑖) where 𝑔(𝑥 𝑗 ) = 1. Moreover, note that if the sub-tree
rooted at (𝑘 − 1, 2𝑖 − 1) contains such a leaf node 𝑥 𝑗 , then by our induction hypothesis (Condition 2a),
we have 𝑥0 = 𝑥 𝑗 . By construction of 𝐶merge, if 𝑐∗ = 1, then it will also be the case that 𝑥 ∗ = 𝑥0 = 𝑥 𝑗 , as
□
required.

Corollary C.9. Suppose the hash key is sampled as hk ← SetupBinding(1𝜆, 𝑁 , 𝑔) for some 𝑁 = 2ℓ . Take any input
x = (𝑥1, . . . , 𝑥𝑛) where 𝑛 ≤ 𝑁 and let ℎ = (ct∗, 𝑛) = Hash(hk, x). Then, the ciphertext ct∗ is an encryption of (𝑐∗, 𝑥 ∗)
where

• 𝑐∗ = 0 if 𝑔(𝑥 𝑗 ) = 0 for all 𝑗 ∈ [𝑛];

• 𝑐∗ = 1 if there exists a unique index 𝑗 ∈ [𝑛] where 𝑔(𝑥 𝑗 ) = 1 and moreover 𝑥 𝑗 = 𝑥 ∗; and

• 𝑐∗ = 1 if there exist 𝑗 ≠ 𝑗 ′ ∈ [𝑛] where 𝑔(𝑥 𝑗 ) = 1 = 𝑔(𝑥 𝑗 ′ ).

Proof. This follows by applying Lemma C.8 to the set of “real” openings {(𝑖, 𝑥𝑖, Open(hk, x, 𝑖))}𝑖 ∈ [𝑛]. By correctness
□
(Theorem C.3), this is a verifying set of openings, so we can apply our invariant to ctℓ,1 = ct∗.

Now that we have established this invariant, we will show the contrapositive of the statistical function binding
statement. Namely, take any hk ← SetupBinding(1𝜆, 𝑁 , 𝑔), any input x = (𝑥1, . . . 𝑥𝑛) where 𝑛 ≤ 𝑁 , and let ℎ =
(ct∗, 𝑛) = Hash(hk, x). Take set of input/opening pairs {(𝑖, 𝑥 ∗
𝑖 , 𝜋 ∗
𝑖 )}𝑖 ∈𝑆 ) = 1.
We now show that we can always find an extension x′ = (𝑥 ′
𝑖 for all 𝑖 ∈ 𝑆 and for which
1
𝑓𝑔 (x) = 𝑓𝑔 (x′). For notational convenience, let 𝑥 0, 𝑥 1 ∈ {0, 1}ℓblk be arbitrary values where 𝑔(𝑥 0) = 0 and 𝑔(𝑥 1) = 1. In
addition, let pk′ be an arbitrary fixed public key. We consider the following cases based on the number of indices
𝑖 ∈ [𝑛] where 𝑔(𝑥𝑖 ) = 1:

𝑖 )}𝑖 ∈𝑆 such that Verify(hk, ℎ, 𝑆, {(𝑖, 𝑥 ∗
𝑖 = 𝑥 ∗
, . . . , 𝑥 ′

𝑛) where 𝑥 ′

𝑖 , 𝜋 ∗

• Suppose |{𝑖 ∈ [𝑛] : 𝑔(𝑥𝑖 ) = 1}| = 0. In this case 𝑓𝑔 (x) = ⊥. By Corollary C.9, we conclude ct∗ is an encryption
𝑖 )}𝑖 ∈𝑆 verifies with respect to the same root ℎ, we can appeal to Lemma C.8 to

of the pair (0, 𝑥 𝑗 ). Since {(𝑖, 𝑥 ∗
conclude that for all 𝑖 ∈ 𝑆, 𝑔(𝑥 ∗

𝑖 , 𝜋 ∗
𝑖 ) = 0. Thus, we can define the extension x′ = (𝑥 ′
1

, . . . 𝑥 ′

𝑛) where

𝑥 ′
𝑖 =

(cid:40)𝑥 ∗
𝑖
𝑥 0

𝑖 ∈ 𝑆
𝑖 ∉ 𝑆.

(C.2)

Since 𝑔(𝑥 ∗

𝑖 ) = 0 = 𝑔(𝑥 0), we conclude that 𝑓𝑔 (x′) = ⊥, making this a satisfying extension.

• Suppose |{𝑖 ∈ [𝑛] : 𝑔(𝑥𝑖 ) = 1}| = 1. Let 𝑖∗ ∈ [𝑛] be the unique index for which 𝑔(𝑥𝑖∗) = 1. Then, by definition,
𝑓𝑔 (x) = 𝑥𝑖∗. By Corollary C.9, the ciphertext ct∗ is also an encryption of (1, 𝑥𝑖∗). Since {(𝑖, 𝑥 ∗
𝑖 )}𝑖 ∈𝑆 verifies
with respect to the same root ℎ, we can appeal to Lemma C.8 to conclude that there is at most one index 𝑖′ ∈ 𝑆
where 𝑥 ∗

𝑖′ ) = 1. We consider the two possibilities:

𝑖′ where 𝑔(𝑥 ∗

𝑖 , 𝜋 ∗

– Suppose that 𝑔(𝑥 ∗

𝑖 ) = 0 for all 𝑖 ∈ 𝑆. By Lemma C.8, we conclude that 𝑆 ≠ [𝑛]; specifically if 𝑆 = [𝑛], then
the root node of ST(𝑆) is a complete tree in which case Lemma C.8 stipulates that there is exactly one leaf
𝑖′ where 𝑔(𝑥 ∗
node 𝑥 ∗
𝑖′ ) = 1. Now take 𝑖′′ ∈ [𝑛] to be the smallest index in [𝑛] \ 𝑆. We define our extension
, . . . , 𝑥 ′
x′ = (𝑥 ′
𝑛) as
1

𝑥 ′
𝑖 =

By construction, 𝑓𝑔 (x′) = 𝑥𝑖∗, as required.





𝑥 ∗
𝑖
𝑥𝑖∗
𝑥 0

𝑖 ∈ 𝑆
𝑖 = 𝑖′′
otherwise.

89

– Suppose there exists exactly one index 𝑖′ ∈ 𝑆 where 𝑔(𝑥 ∗

manes ct∗ is an encryption of (1, 𝑥 ∗
perfectly correct, this means 𝑥𝑖∗ = 𝑥 ∗
By construction, this satisfies 𝑓𝑔 (x′) = 𝑥 ∗

𝑖′ ) = 1. From Condition 2a of Lemma C.8, this
𝑖′ ). As argued above, ct∗ is also an encryption of (1, 𝑥𝑖∗). Since ΠLHE is
𝑛) as in Eq. (C.2).

𝑖′ . Thus, we can define the extension x′ = (𝑥 ′
1

, . . . 𝑥 ′

𝑖′ = 𝑥𝑖∗, as required.

• Suppose |{𝑖 ∈ [𝑛] : 𝑔(𝑥𝑖 ) = 1}| > 1. By definition, this means 𝑓𝑔 (x) = ⊥. By Corollary C.9, this means ct∗ is an

encryption of the form (2, 𝑥 ∗). We again consider the number of indices 𝑖 ∈ 𝑆 for which 𝑔(𝑥 ∗

𝑖 ) = 1:

– Suppose for all 𝑖 ∈ 𝑆, we have 𝑔(𝑥 ∗

𝑖 ) = 0. In this case, we can again take x′ as in Eq. (C.2) to be our
extension. In this case 𝑓𝑔 (x′) = ⊥. Technically, x′ does not contain any blocks which satisfy the predicate
whereas x contains more than two blocks. However, the behavior of 𝑓𝑔 is the same in these two cases.

– Suppose there is exactly one index 𝑖′ ∈ 𝑆 where 𝑔(𝑥 ∗

𝑖′ ) = 1. Similar to above, we can appeal to Lemma C.8
to conclude that 𝑆 ≠ [𝑛] (if 𝑆 = [𝑛], then Lemma C.8 implies that ct∗ is an encryption of the form (1, 𝑥 ∗)).
As such, we can define our extension x′ = (𝑥 ′
1

, . . . , 𝑥 ′

𝑛) as

𝑥 ′
𝑖 =

(cid:40)𝑥 ∗
𝑖
𝑥 1

𝑖 ∈ 𝑆
otherwise.

By construction, this means 𝑓𝑔 (x′) = ⊥, as required.

– Suppose there are at least two indices 𝑖 ≠ 𝑖′ ∈ 𝑆 where 𝑔(𝑥 ∗

𝑖 ) = 1 = 𝑔(𝑥 ∗

in Eq. (C.2) to be our extension. By construction, this means 𝑓𝑔 (x′) = 0, as required.

𝑖′ ). Then, we can again take x′ as
□

Theorem C.10 (Succinctness). Suppose ΠLHE is compact and has polylogarithmic decryption depth. Then Construc-
tion C.2 is succinct.

Proof. Recall the hash consists of an encryption of a tuple (𝑐, 𝑥𝑖 ) of length ℓblk + log 𝑁 which supports a computation
of depth 𝑑ℓ ≤ poly(𝜆, log ℓ). Since ℓblk = poly(𝜆), compactness of ΠLHE allows us to bound the size of the ciphertext
by poly(𝜆, log 𝑁 ). Next, each opening contains up to log 𝑁 ciphertexts. As argued above, each ciphertext has size
□
poly(𝜆, log 𝑁 ), so the overall opening has size poly(𝜆, log 𝑁 ), as required.

90
