# Fast Revocable Attribute-Based Encryption with Data Integrity for Internet of Things

5
2
0
2

p
e
S
5
2

]

R
C
.
s
c
[

1
v
6
9
7
0
2
.
9
0
5
2
:
v
i
X
r
a

Fast Revocable Attribute-Based Encryption with Data Integrity for
Internet of Things

Yongjiao Lia, Liang Zhub, Yalin Denga, Qikun Zhangc, Zhenlei Wanga,∗ and Zhu Caod,e,∗

aKey Laboratory of Smart Manufacturing in Energy Chemical Process, Ministry of Education, East China University of Science and
Technology, Shanghai, 200237, China
bSoftware Engineering Institute, East China Normal University, Shanghai, 200062, China
cSchool of Computer and Communication Engineering, Zhengzhou University of Light Industry, Zhengzhou, 450002, China
dCollege of Electronics and Information Engineering, Tongji University, Shanghai , 201804, China
eShanghai Research Institute for Intelligent Autonomous Systems, Tongji University, Shanghai, 201210, China

A R T I C L E I N F O

A B S T R A C T

Keywords:
Revocable attribute-based encryption
data integrity
adaptive security

Efficient and secure revocable attribute-based encryption (RABE) is vital for ensuring flexible and
fine-grained access control and data sharing in cloud storage and outsourced data environments
within the Internet of Things (IoT). However, current RABE schemes often struggle to achieve
an optimal balance between efficiency, security, dynamic scalability, and other important features,
which hampers their practical application. To overcome these limitations, we propose a fast RABE
scheme with data integrity for IoT that achieves adaptive security with multiple challenge ciphertexts.
Our scheme supports the revocation of authorized users and transfers the computationally heavy
revocation processes to the cloud, thereby easing the computational burden on IoT devices. Moreover,
it consistently guarantees the integrity and correctness of data. We have demonstrated its adaptive
security within the defined security model with multiple challenge ciphertexts and optimized its
performance. Experimental results indicate that our scheme provides better performance than existing
solutions. Under the same access policy, our scheme reduces computational consumption by 7 to 9
times compared to previous schemes.

1. Introduction

With the rapid growth of network and information tech-
nologies, the Internet of Things (IoT) is overwhelmed with
data and devices, creating a heavy workload for local sys-
tems [1, 2]. Cloud computing and storage have gained popu-
larity as they reduce this burden by allowing data outsourc-
ing and sharing [3]. However, these solutions bring security
risks [4, 5]. As a result, encryption technologies are used
to secure data. Traditional methods like AES or public-key
encryption only allow decryption by users with the corre-
sponding key, which is inadequate for fine-grained sharing
and access among a large user base [6, 7]. Attribute-based
encryption (ABE) addresses this by enabling one-to-many
data sharing based on specific attributes, allowing more
flexible and detailed access control [8]. Therefore, attribute-
based encryption is widely used in scenarios requiring data
access control.

With the continuous evolution of network environments
and application demands, ABE schemes have been pro-
gressively expanded and improved. Enhancements such as
policy expressiveness [9, 10], privacy protection [11, 2, 12],

⋆ The authors declare no conflict of interest in this work.
⋆ This work is supported by the Natural Science Foundation of Shanghai
under Grant 25ZR1402098, the startup fund from East China University
of Science and Technology under Grant YH0142234, the National Key
Research and Development Program of China (2023YFB3307800) and the
National Natural Science Foundation of China (Key Program: 62136003).

∗Corresponding author

E-mail address: wangzhen_l@ecust.edu.cn (Z. Wang);

caozhu@tongji.edu.cn (Z. Cao)

ORCID(s):

scalability [13, 14], and security [15, 16] have enriched
the functionality of ABE while accelerating the develop-
ment of data sharing and access control technologies. In
practice, users involved in data sharing and access are not
constant. Issues such as user departure, key leakage, and
malicious attacks necessitate the revocation of decryption
rights [17, 18, 19]. Thus, revocation mechanisms have be-
come a key focus in ABE schemes. However, some existing
ABE schemes do not address revocation mechanisms, which
greatly limits their application. While some schemes do
consider revocation, they revoke user access by changing
or invalidating attributes [20]. Yet, altering attributes can
affect a large number of users, resulting in significant per-
formance degradation. Other schemes implement revocation
by embedding a revocation list into the ciphertext [21, 22],
allowing only users not on the list to decrypt the cipher-
text. While this approach avoids the high cost of attribute
changes, embedding a revocation list greatly increases the
size of the ciphertext and computational overhead, especially
in scenarios requiring large-scale user revocation.

The approach [23] periodically removes expired entries
from the revocation list to reduce ciphertext size. How-
ever, computational overhead remains high, and associating
list indices with users could expose privacy information
or enable security attacks. To avoid the efficiency losses
and security risks posed by revocation lists, an improved
revocation method is proposed [5, 17, 24]. This method
periodically distributes key update materials to non-revoked
users and embeds timestamps in the keys to facilitate regular
updates, thus achieving revocation. However, the frequent
communication between the key authority and non-revoked

Yongjiao Li et al.: Preprint submitted to Elsevier

Page 1 of 16

 
 
 
 
 
 
Fast Revocable Attribute-Based Encryption with Data Integrity for Internet of Things

users significantly increases both computational and com-
munication overhead. Additionally, the revocation process
is delayed, as it requires waiting for the updated materials,
which severely limits the usability of RABE.

To reduce the computational load on resource-constrained
terminals, certain revocation mechanisms [5, 25, 26] out-
source the revocation operation to cloud servers, shifting
the computation and communication to resource-rich clouds
and improving RABE performance. However, since cloud
servers are semi-trusted, they may introduce risks such
as operational errors or dishonesty in executing revoca-
tion, compromising the integrity of encrypted data. Some
schemes [27, 28] do not consider data integrity protection,
which may lead to wasted computational resources. Other
schemes [25, 26, 29] address data integrity by verifying the
ciphertext and the message within the ciphertext to ensure
the integrity of the data. To the best of our knowledge,
RFAME-DI [25] is currently the most efficient RABE
scheme with data integrity, but it still incurs high compu-
tational consumption.

To address this issue, we propose a scheme called
RFABEO-DI that offers significant improvements over the
RFAME-DI [25] in terms of efficiency, achieving the new
state-of-the-art RABE scheme with data integrity. Com-
pared to RFAME-DI [25], we add a multi-use attribute
feature with minimal extra cost in our work, allowing users
to reuse attributes for decrypting multiple data without
re-verification, thus reducing computational and commu-
nication overhead. Furthermore, the ability to repeatedly
use the same attribute within complex access structures
significantly improves the expressiveness of access policies.
This flexibility makes it easier to define complex access
rights involving multiple departments, roles, or permission
combinations in practical applications. These make the
scheme particularly suitable for efficient access control and
decryption in resource-constrained IoT systems.

Compared to RFAME-DI [25] and RABE-DI [26], our
approach enhances security by achieving adaptive secu-
rity for many-ciphertext, making it more suitable for sys-
tems that require robust global security for handling mas-
sive amounts of data. Furthermore, we present an adaptive
chosen-plaintext attack (CPA) security model for many chal-
lenge ciphertexts and provide a security proof to ensure the
robustness of the system. Moreover, our scheme improves
upon the data integrity protection methods used in RFAME-
DI [25] and RABE-DI [26]. Unlike the methods in [25, 26],
where data owner (DO) randomly selects 𝑚𝑠𝑔′ (used for
integrity verification) and encrypts it using the same algo-
rithm applied to the plaintext 𝑚𝑠𝑔, our scheme leverages
the ciphertext component 𝑒(𝑔1, 𝑔2)𝛼𝑠1 of the encrypted 𝑚𝑠𝑔
to encrypt 𝑚𝑠𝑔′, eliminating the need for additional com-
putations. This approach not only ensures the functionality
of data integrity verification but also reduces computational
overhead.

Similar to the schemes in [25, 26], our approach employs
ciphertext delegation, allowing a semi-trusted cloud server
(CS) to efficiently handle revocation without compromising

ciphertext security. The CS can directly update the access
policy of a ciphertext, and any tampered result will be
detected by the data user (DU), ensuring data integrity after
revocation. Specifically, when the DO intends to revoke a
user’s access to a ciphertext 𝐶𝑇 , it selects a new access
structure ̃𝔸 and generates a delegation 𝐷𝐺 based on ̃𝔸,
which is sent to the CS. Then CS re-encrypts 𝐶𝑇 using 𝐷𝐺,
producing an updated ciphertext 𝐶𝑇 ′. Only users satisfying
the new access structure 𝔸′—a Boolean combination of 𝔸
(the original structure) and ̃𝔸—can decrypt 𝐶𝑇 ′, thereby en-
forcing revocation. Compared to revocation methods based
on revocation lists [21] or key updates broadcast [17], our
approach reduces both computational and communication
overhead, allows faster response to revocation and enhances
privacy protection.

In summary, the contributions of this paper are five-fold:

• Attribute usage: RFABEO-DI supports multi-use of
attributes, enhancing the expressiveness of access
policies. It imposes no restrictions on attribute size
and allows arbitrary strings to be used as attributes.

• Security: RFABEO-DI is proven to be adaptively se-
cure under the multi-ciphertext CPA model by reduc-
ing it to the adaptively secure scheme [16]. Moreover,
we prove that our scheme ensures data integrity and
supports fine-grained forward and backward security.

• Data integrity: RFABEO-DI is designed to preserve
data integrity, ensuring that any improper or malicious
revocation carried out by the CS can be efficiently
detected by the DU.

• Revocation: RFABEO-DI enables efficient revocation
by delegating the revocation to the CS. The DO only
needs to generate and transmit a delegation to the CS,
which specifies how the revocation should be carried
out.

• Efficiency: RFABEO-DI reduces key and ciphertext
sizes by 66% and 83%, speeds up encryption and
revocation by at least 85% and 89%, respectively,
and requires only 3 pairing operations for decryption,
compared to RFAME-DI [25], as demonstrated by our
PyCharm 5.0-based implementation.

Furthermore, we also perform a property-based compar-
ison of our scheme with other RABE schemes [21, 26, 25,
24] as shown in Table 1.

2. Related work

Since Sahai and Waters introduced Attribute-Based En-
cryption (ABE) in [30], the field has advanced significantly.
The main variants, CP-ABE (Ciphertext-Policy ABE) [2, 5]
and KP-ABE (Key-Policy ABE) [16, 28, 31], were devel-
oped to enhance flexibility and expressiveness. In 2011,
Waters [32] released the first practical ABE, paving the way
for real-world applications. Recently, many schemes [11, 33,

Yongjiao Li et al.: Preprint submitted to Elsevier

Page 2 of 16

Fast Revocable Attribute-Based Encryption with Data Integrity for Internet of Things

Table 1
Comparison of different RABE schemes

Scheme

Revocation type Data integrity Attribute space Arbitrary attributes

Security

[25]
[26]
[21]
[24]
Ours

Re-encryption
Re-encryption
Direct
Indirect
Re-encryption

Yes
Yes
No
No
Yes

Unbounded
Bounded
Bounded
Bounded
Unbounded

Yes
No
No
No
Yes

Adaptive
Selective
Selective
Selective
Adaptive

Many-Ciphertext
security
No
No
No
No
Yes

Attribute
multi-use
No
No
No
No
Yes

Decryption
computation cost
Constant (6𝑃 𝑎𝑖𝑟)
Linear
Linear
Constant (𝐸𝑥𝑝)
Constant (3𝑃 𝑎𝑖𝑟)

34] have been applied to cloud storage and outsourced access
control, encrypting data using ABE before storing it on
cloud servers (CS) to ensure confidentiality and fine-grained
access control. However, they overlook user revocation. In
dynamic environments, it is crucial to revoke user access
promptly. Ma et al. [20] proposed a revocable authentication
and access control protocol that revokes users by altering or
invalidating attributes. However, since multiple users may
share the same attributes, any changes or revocations of
attributes can impact the access rights of several users. Some
schemes [21, 22] embed a revocation list in the ciphertext,
allowing only non-revoked users access. This avoids the
impact of attribute changes on others but increases ciphertext
size, especially with larger revocation lists. Others use binary
tree structures [18, 35] for revocation, but the ciphertext size
increases with the number of revoked users.

To reduce ciphertext size, several approaches have been
proposed. Luo et al. [23] added timestamps to the revocation
list, reducing the ciphertext size by removing expired entries.
However, this only partially addresses the issue, and privacy
risks remain due to correlations in the revocation list that
could expose sensitive information. Alejandro et al. [5, 17,
36] proposed a revoke method by periodically broadcasting
keys or key update materials to non-revoked users. While it
does not increase ciphertext size, the periodic broadcasts can
delay revocation and impose significant computational and
communication overhead on users, making it unsuitable for
resource-constrained environments.

To reduce the high computational costs caused by re-
vocation, Meng et al. [4, 24, 37] introduced server-assisted
revocable ABE, delegating revocation tasks to semi-trusted
servers. The approach in [5] further improves efficiency by
outsourcing part of the encryption and decryption operations
to the server, while [19, 28, 36] combine a novel puncturable
encryption, allowing the server to embed access restric-
tions into the ciphertext during revocation. These methods
significantly reduce user overhead and improve revocation
efficiency. However, since servers are semi-trusted, data
integrity after revocation remains a concern, the third-party
servers may not actively or might erroneously perform revo-
cation tasks in order to save their computational resources,
potentially causing performance issues and data security
threats. To ensure data integrity, Panwar et al. [14, 38] pro-
posed a blockchain-based revocable access control scheme
that leverages the immutability of blockchain to guarantee
data integrity and track malicious users. However, generat-
ing and reading/writing on the blockchain requires signif-
icant computational resources. Other schemes [20, 25, 29]

ensure data integrity by verifying the ciphertext, revoked
ciphertext, and data, which not only reduces overhead but
also detects malicious behavior. While these methods are
efficient, there is still potential for further performance opti-
mization.

Furthermore, the security of RABE schemes is also
crucial. Several lattice-based revocable ABE schemes have
emerged [8, 18, 23, 31]. While these schemes can withstand
quantum attacks, they are considerably less practical and
efficient compared to number-theoretic and elliptic curve-
based encryption schemes [10, 15, 16]. Many existing ellip-
tic curve-based ABE schemes [26, 39] offer only selective
security, ensuring safety under specific attack scenarios.
Xiong et al. [4, 9] introduced an efficient, unbounded RABE
scheme with adaptive security. This scheme requires no pre-
set parameters and uses Arithmetic Span Programs (ASP)
for access structures, enabling revocable fine-grained access
control and proving adaptive security under a dual system.
Similarly, RFAME-DI [25] meets these criteria while ensur-
ing policy expressiveness and unlimited attributes and policy
types, with decryption needing only 6 bilinear pairings.
Ahmad et al. [15, 16, 40] enhanced these features (excluding
revocability) by adding the multi-use attribute, reducing
ciphertext/key sizes, and accelerating decryption speed, es-
pecially in [16], where decryption takes just 2 to 3 bilinear
pairings. Other approaches [16, 41] optimize the adaptive
security model and prove the security of ABE schemes under
general standard assumptions. While these schemes improve
the efficiency of [4, 25], they lack a revocation mechanism.
In summary, while ABE has been widely researched,
existing revocable schemes often focus on revocation mecha-
nisms without balancing efficiency, security, and scalability.
Scheme [25] offers a good trade-off among expressiveness,
flexibility, user revocation, unboundedness, data integrity,
fast decryption, and adaptive security. Building on [25], we
propose RFABEO-DI, a fast and scalable revocable ABE
scheme that improves expressiveness, efficiency, and secu-
rity while supporting multi-ciphertext security.

3. Preliminaries

We start by defining some notation used throughout this
paper. For integers 𝑚 and 𝑛 where 𝑚 ≤ 𝑛, [𝑚, 𝑛] denotes
the set {𝑚, 𝑚 + 1, ..., 𝑛}. If 𝑚 = 1, we use [𝑛] to refer to
denotes the set {0, 1, ..., 𝑝 − 1},
[1, 𝑛]. For a prime 𝑝, ℤ𝑝
with arithmetic operations performed modulo 𝑝. ℤ∗
denotes
𝑝
the set {1, ..., 𝑝 − 1}, which is the subset of ℤ𝑝
excluding 0.
Additionally, we use lowercase boldface letters to denote row

Yongjiao Li et al.: Preprint submitted to Elsevier

Page 3 of 16

Fast Revocable Attribute-Based Encryption with Data Integrity for Internet of Things

vectors, with
indicating the concatenation of row vectors.
The notation 𝐯[𝑖] indicates the 𝑖-th element of the vector 𝐯.

||

3.1. Bilinear pairings

Assumed that (𝑝, 𝐺1, 𝐺2, 𝐺𝑇 , 𝑒, 𝑔1, 𝑔2) is a prime order
bilinear group system. (𝐺1, 𝐺2, 𝐺𝑇 ) is an asymmetric bilin-
, 𝐺2
ear group of prime order 𝑝, 𝑔1
respectively. There is a pairing 𝑒 ∶ 𝐺1 × 𝐺2 → 𝐺𝑇
satisfies
the following conditions.

are generators of 𝐺1

and 𝑔2

1) Bilinear: 𝑒(𝑢𝑥, 𝑣𝑦) = 𝑒(𝑢, 𝑣)𝑥𝑦 for all 𝑢 ∈ 𝐺1

, 𝑣 ∈ 𝐺2

2) Non-degenerate: 𝑒(𝑢, 𝑣) ≠ 1 whenever 𝑢, 𝑣 ≠ 1.
3) Computable: It is very efficient to calculate 𝑒(𝑢, 𝑣) for

and 𝑥, 𝑦 ∈ ℤ∗
𝑝

.

all 𝑢 ∈ 𝐺1

, 𝑣 ∈ 𝐺2

.

3.2. Discrete Logarithm problem

Let (𝑝, 𝐺, 𝐺𝑇 , 𝑒, 𝑔) be a 𝑞-order bilinear group system.
Given a tuple (𝑝, 𝐺, 𝐺𝑇 , 𝑒, 𝑔, 𝑔𝜁 ), where 𝑔 ∈ 𝐺, 𝜁 ∈ ℤ∗
.
𝑝
The discrete logarithm problem indicates that a probabilis-
tic polynomial time (PPT) adversary  has a negligible
advantage in finding the integer 𝜁. In formal terms, the
advantage of such an adversary Pr[𝐴(𝑝, 𝐺, 𝐺𝑇 , 𝑒, 𝑔, 𝑔𝜁 ) = 𝜁]
is negligible.

3.3. Access structure

The access structure [42] mandates that permissions are
granted to an attribute set once its criteria are satisfied. The
following statement provides a precise definition.

Definition 1. (Access Structure) Let  be the attribute
universe. 𝔸 represents an access structure, which is the
nonempty subsets of  , 𝔸 ⊆ 2 ∖{0}. The access structure
is monotone if any 𝐵, 𝐶 ⊆  , 𝐵 ⊆ 𝐶 and 𝐵 ∈ 𝔸, then
𝐶 ∈ 𝔸. Monotonicity implies that a larger attribute set leads
to greater privileges. Thus, adding attributes to an attribute
set will not reduce its privileges but will instead enhance its
power.

Definition 2. (Access Control Policy) Boolean formulas
are commonly used to model access control. A boolean for-
mula is an access policy expression composed of AND gate,
OR gate, and attributes. Let  ⊆  be a set of attributes. We
say that  satisfies a Boolean formula if setting all inputs in
the formula that correspond to attributes in  to true and
all other inputs to false makes the formula evaluate to true.
Monotone span programs (MSP) form a more general class
of functions that include Boolean formulas. We encode an
access structure by a policy 𝔸 = (𝑀, 𝜋) (𝑀 ∈ ℤ
and
𝜋 ∶ [𝑛1] →  ), which corresponds to a boolean formula.
The number of rows and columns of the matrix is determined
by the boolean formula. 𝜋 is a function that maps 𝑀’s row
to a specific attribute. Note that 𝜋 is not injective, we use the
notation 𝜌(𝑖) ∶= |{𝑧|𝜋(𝑧) = 𝜋(𝑖), 𝑧 ≤ 𝑖}|
to denote the 𝜌(𝑖)-
th occurrence of attribute 𝜋(𝑖). Let 𝐼 = {𝑖|𝑖 ∈ [𝑛1], 𝜋(𝑖) ∈
} be the indices of the rows in 𝑀 that correspond to
. (𝑀, 𝜋) accepts 𝑆 if and only if the vector (1, 0, ..., 0)
can be expressed as a linear combination of the rows in
𝑀 associated with 𝑆. In other words, there exist constants
𝑖∈𝐼 𝜃𝑖𝑀𝑖 = (1, 0, ..., 0), where
𝜃𝑖 ∈ ℤ𝑃
𝑀𝑖

for 𝑖 ∈ 𝐼 such that ∑

is the 𝑖th row of 𝑀.

𝑛1×𝑛2
𝑃

Figure 1: The System Model

4. System architecture and definitions
4.1. System architecture

As shown in Figure 1, our RFABEO-DI scheme provides
secure, efficient, and flexible attribute-based encryption with
support for revocation. The scheme requires four entities,
namely, data owner (DO), data user (DU), trusted authority
center (AC), and cloud server (CS).

1) AC is fully trusted and handles the setup of the entire
system and generates all public parameters. Additionally, it
uses the master private key to issue private keys to the DUs.
2) CS is a semitrusted entity and offers data management
services. It stores and manages the ciphertext uploaded
by DO. Upon receiving a revocation request from DO, it
performs the ciphertext revocation operation to update the
ciphertext.

3) DO defines the access structure and policy for the
data, determining which users with specific attributes can
access it. Additionally, DO encrypts the data according to
the defined access policy and sends the encrypted ciphertext
to CS.

4) DU selects the ciphertext and matches it with the
access policy. It decrypts the ciphertext using a compliant
key to obtain the plaintext. Additionally, the DU verifies the
integrity of the data before and after decryption to maintain
the system’s efficiency, security, and accuracy.

Yongjiao Li et al.: Preprint submitted to Elsevier

Page 4 of 16

Trusted authority centerData ownersData usersCloud servers① Broadcast public parametersBroadcast public parametersSend private key②EncryptDefine access structureTransform    to MSPEncrypt dataUpload encrypted dataDGDefine new access structureTransform    to MSPCompute delegationSend delegationObtain new access structureObtain MSP for    ：Revoke ciphertext⑥Revoke⑦ Update ciphertextDownload ciphertext⑪Obtain plaintext⑩Decrypt Broadcast public parameters①①③⑧⑨④Generate delegation⑤⑨Download ciphertext()ABCD(,)MCT()BEF(,)MDG'(())(())ABCDBEF'''(,)M'CTFast Revocable Attribute-Based Encryption with Data Integrity for Internet of Things

4.2. Threat model

In the system, the AC is trusted and uncompromised,
while the CS is semi-trusted. The CS will correctly store
user data but may not actively or could erroneously per-
form computation tasks in order to save its computational
resources. Below, we outline the adversary’s objectives and
attack strategies.

Adversary’s Attack Scope. In this scheme, the adver-
sary attacks the protocol’s security in two main ways. The
first attack focuses on data confidentiality, where the adver-
sary attempts to decrypt the ciphertext without a valid key
to access and manipulate the data illegally. This adversary
can be any entity that obtains information related to the
ciphertext and keys during any phase of the protocol to
break the encryption. The second attack targets the entire
encryption system to compromise data integrity, causing all
entities to fail in retrieving the plaintext and disrupting the
system’s normal operation. This adversary can be the CS or
other malicious entities attempting to corrupt data integrity
by generating incorrect revocable ciphertexts or performing
man-in-the-middle attacks. However, it is important to note
that the CS does not provide the original ciphertext to
revoked users, and attributes cannot be shared between DOs
to obtain keys with privileges beyond those of the DO, as
such behavior would be detected by the AC.

4.3. Syntax description of RFABEO-DI

We define our ABE algorithm and add features for
ciphertext revocation and data integrity verification (i.e.,
RFABEO-DI scheme). In constructing this scheme, we first
present FABEO-DI, an ABE scheme that ensures data in-
tegrity. Next, we introduce the RFABEO-DI scheme, which
incorporates ciphertext revocation. The scheme includes the
following seven algorithms.

Setup(1𝜆) → (𝑝𝑝, 𝑚𝑠𝑘). AC inputs the security parame-
ter 1𝜆 into the setup algorithm, which outputs the system’s
public parameters 𝑝𝑝 and the master secret key 𝑚𝑠𝑘.

KeyGen(𝑝𝑝, 𝑚𝑠𝑘, ) → 𝑠𝑘. AC inputs 𝑝𝑝, 𝑚𝑠𝑘, and the
attribute set  into the key generation algorithm, which
outputs a private key 𝑠𝑘 for the DU.

Encrypt(𝑝𝑝, 𝔸, 𝑚𝑠𝑔) → 𝐶𝑇 . DO encrypts the message
𝑚𝑠𝑔 under the access structure 𝔸. It inputs 𝑝𝑝, 𝔸 and 𝑚𝑠𝑔
into the encryption algorithm, which outputs the ciphertext
𝐶𝑇 .

Decrypt𝑜𝑟(𝑠𝑘, 𝐶𝑇 ) → 𝑚𝑠𝑔. DU inputs its private key
𝑠𝑘 and the original ciphertext 𝐶𝑇 into the Decrypt𝑜𝑟()
algorithm. 𝑠𝑘 corresponds to  and 𝐶𝑇 corresponds to
𝔸. The message 𝑚𝑠𝑔 is decrypted only if  matches 𝔸.
The algorithm outputs 𝑚𝑠𝑔 if the DU’s computed checksum
matches the one in 𝐶𝑇 (i.e., data integrity).

Delegate(𝑝𝑝, ̃𝔸) → 𝐷𝐺. DO chooses a new delegated
access structure ̃𝔸 for revoking the ciphertext and inputs ̃𝔸
into the delegation algorithm. This algorithm calculates and
outputs the delegation 𝐷𝐺 related to ̃𝔸 for CS.

Revoke(𝑝𝑝, 𝐶𝑇 , 𝐷𝐺) → 𝐶𝑇 ′. CS inputs the original
ciphertext 𝐶𝑇 and the delegation 𝐷𝐺 into the revoke al-
gorithm, which outputs a new ciphertext 𝐶𝑇 ′. 𝐶𝑇 ′ cor-
responds to an access structure 𝔸′, derived by combining
the boolean formulas for 𝔸 and ̃𝔸 in 𝐷𝐺 using an AND
operation.

Decrypt𝑟𝑒(𝑠𝑘′, 𝐶𝑇𝑐𝑠𝑢𝑚, 𝐶𝑇 ′) → 𝑚𝑠𝑔. DU provides the
key 𝑠𝑘′ corresponding to the attribute set  ′ =  ∪ ̃
( ̃ corresponding to ̃𝔸), the checksum 𝐶𝑇𝑐𝑠𝑢𝑚
(i.e., 𝑐𝑠𝑢𝑚
in 𝐶𝑇 ) from the original ciphertext 𝐶𝑇 , and the revoked
ciphertext 𝐶𝑇 ′ as inputs. If the checksums in 𝐶𝑇 and 𝐶𝑇 ′
do not match, it indicates that the data has been tampered
with or corrupted, and the output is ⊥. If the checksums
match and  ′ matches 𝔸′, the algorithm will output the
message 𝑚𝑠𝑔.

4.4. Security model

The RFABEO-DI scheme involves four security models,

which are described separately below.

Many-Ciphertext IND-CPA Security. We define secu-
rity by a game 𝐼𝑁𝐷−𝐶𝑃 𝐴 involving a challenger  and
an adversary . The RFABEO-DI scheme achieves Many-
Ciphertext CPA security when the probability that  wins
the subsequent game is negligible.

𝑆𝑒𝑡𝑢𝑝: This step can only be queried once and it must be
the first query. The challenger  runs Setup to obtain system
public parameters and the master secret key. Then  returns
the system public parameters to .

𝑖

(

𝑄𝑢𝑒𝑟𝑦:  makes multiple secret key queries. For the 𝑖-th
cannot satisfy the access structure
selected in the challenge phase) to , which runs KeyGen
and return it to . Additionally,  makes

query,  provides 
𝑖
𝔸∗
𝑗
to obtain 𝑠𝑘𝑖
multiple delegation queries and receives delegations 𝑑𝑡𝑖

𝐶ℎ𝑎𝑙𝑙𝑒𝑛𝑔𝑒:  makes multiple ciphertext queries. For
and an access
, then sends them to .  runs Encrypt to
and sends it to , where 𝛽 ∈ {0, 1} is chosen
is for a

the 𝑗-th query,  selects a message 𝑚𝑠𝑔𝑗
structure 𝔸∗
𝑗
generate 𝐶𝑇 ∗
𝑗𝛽
randomly. 𝐶𝑇 ∗
𝑗0
random message of the same length.

is the ciphertext of 𝑚𝑠𝑔, and 𝐶𝑇 ∗
𝑗1

.

𝑄𝑢𝑒𝑟𝑦: This phase is the same as the above.
𝐺𝑢𝑒𝑠𝑠:  outputs its guess 𝛽′.  wins the game if the

guess 𝛽′ = 𝛽.

Definition 3. A RABE scheme is adaptively many-

ciphertext secure if for all efficient ,

𝐴𝑑𝑣𝐼𝑁𝐷−𝐶𝑃 𝐴



(𝜆) = | Pr[𝛽 = 𝛽′] − 1∕2|

(1)

is negligible in 𝜆.

Forward Secure against Many-Ciphertext IND-CPA.
Forward security requires that if any subset of a DU’s
decryption attributes is revoked, the DU should no longer
be able to access ciphertexts generated before or after the
revocation. We define security by a game 𝐹 𝑆−𝐼𝑁𝐷−𝐶𝑃 𝐴
involving a challenger  and an adversary . The RFABEO-
DI scheme achieves forward security against many-ciphertext
CPA when the probability that  wins the subsequent game
is negligible.

Yongjiao Li et al.: Preprint submitted to Elsevier

Page 5 of 16

Fast Revocable Attribute-Based Encryption with Data Integrity for Internet of Things

𝑆𝑒𝑡𝑢𝑝: This step can only be queried once and it must be
the first query. The challenger  runs Setup to obtain system
public parameters and the master secret key. Then  returns
the system public parameters to .

𝑄𝑢𝑒𝑟𝑦 (Pre-revocation): This phase is carried out ac-

cording to the following two steps.

(1)  makes multiple secret key queries. For the 𝑖-th
to , which runs KeyGen to obtain 𝑠𝑘𝑖

query,  provides 
𝑖
and return it to .

(2)  makes multiple ciphertext queries. For the 𝑗-th
and an access structure 𝔸∗
𝑗
. This implies that 
obtained in the above Step
and 𝔸∗
. Then  sends 𝑚𝑠𝑔𝑗
𝑗
, where 𝛽1 ∈ {0, 1}
is the ciphertext of 𝑚𝑠𝑔, and 𝐶𝑇 ∗
𝑗1

query,  selects a message 𝑚𝑠𝑔𝑗
such that the attribute set 
𝑖
can leverage the secret key 𝑠𝑘𝑖
(1) to decrypt the message 𝑚𝑠𝑔𝑗
to .  runs Encrypt to generate 𝐶𝑇 ∗
𝑗𝛽1
is chosen randomly. 𝐶𝑇 ∗
𝑗0
is for a random message of the same length.

satisfies 𝔸∗
𝑗

𝑖

. The attribute set 

.  runs Delegate by inputting ̃𝔸𝑗

𝑅𝑒𝑣𝑜𝑐𝑎𝑡𝑖𝑜𝑛:  revokes a ciphertext by appending a new
access structure ̃𝔸𝑗
to
generate a delegation 𝐷𝐺. Then  inputs 𝐶𝑇 ∗
and 𝐷𝐺
𝑗𝛽1
to the Revoke algorithm to generate the revoked ciphertext
corresponding to the access
𝐶𝑇 ′
𝑗𝛽1
from  no longer satisfies the updated access
policy 𝔸∗
𝑗
structure 𝔸′
𝑗 = 𝔸∗

for 𝐶𝑇 ′
𝑗𝛽1
𝑄𝑢𝑒𝑟𝑦 (Post revocation):  makes multiple ciphertext
and
does
to .  runs Encrypt
, where 𝛽2 ∈ {0, 1} is chosen randomly.
is for a random

queries. For the 𝑗-th query,  selects a message 𝑚𝑠𝑔∗
𝑗
an access structure 𝔸∗∗
𝑗
not satisfy 𝔸∗∗
.  sends 𝑚𝑠𝑔∗
𝑗
𝑗
to generate 𝐶𝑇 ∗∗
𝑗𝛽2
𝐶𝑇 ∗∗
𝑗0
message of the same length.

is the ciphertext of 𝑚𝑠𝑔∗, and 𝐶𝑇 ∗∗
𝑗1

such that the attribute set 
𝑖

𝑗 𝐴𝑁𝐷 ̃𝔸𝑗

and 𝔸∗∗
𝑗

.

𝐶ℎ𝑎𝑙𝑙𝑒𝑛𝑔𝑒: Similarly in 𝑅𝑒𝑣𝑜𝑐𝑎𝑡𝑖𝑜𝑛,  runs Delegate
to generate a delegation 𝐷𝐺. Then  inputs
and 𝐷𝐺 to the Revoke algorithm to generate the

by inputting ̃𝔸𝑗
𝐶𝑇 ∗∗
𝑗𝛽2
revoked ciphertext 𝐶𝑇 ′
𝑗𝛽2
to .

. Finally,  sends 𝐶𝑇 ′
𝑗𝛽1

and 𝐶𝑇 ′
𝑗𝛽2

𝐺𝑢𝑒𝑠𝑠:  outputs its guess 𝛽′
1
Definition 4. A RABE scheme is forward secure against

and 𝛽′
2

.

many-ciphertext CPA if for all efficient ,

𝐴𝑑𝑣𝐹 𝑆−𝐼𝑁𝐷−𝐶𝑃 𝐴

,𝛽1

(𝜆) = | Pr[𝛽1 = 𝛽′

1] − 1∕2|

and

𝐴𝑑𝑣𝐹 𝑆−𝐼𝑁𝐷−𝐶𝑃 𝐴

,𝛽2

(𝜆) = | Pr[𝛽2 = 𝛽′

2] − 1∕2|

are negligible in 𝜆.

(2)

(3)

Backward Secure against Many-Ciphertext IND-CPA.

Backward security guarantees that newly added DUs are
unable to access data encrypted before their admission. We
define security by a game 𝐵𝑆 −𝐼𝑁𝐷−𝐶𝑃 𝐴 involving a
challenger  and an adversary . The first three steps of this
game are identical to those defined in the 𝐼𝑁𝐷−𝐶𝑃 𝐴 game
(Definition 3) and are therefore omitted here for brevity. The
RFABEO-DI scheme achieves backward security against

many-ciphertext CPA when the probability that  wins the
subsequent game is negligible.

𝑇 𝑖𝑚𝑒 𝑠𝑙𝑜𝑡

𝑖𝑛𝑐𝑟𝑒𝑚𝑒𝑛𝑡𝑎𝑡𝑖𝑜𝑛: Once the query phase is
finished,  increments the time slot in the public key by per-
forming an access revocation (i.e., simulating the addition of
a new user post-revocation).

𝑄𝑢𝑒𝑟𝑦:  makes multiple secret key queries. For the 𝑖-
can satisfy the access
, where  ∗
𝑖
and returns
, to .  runs KeyGen to obtain 𝑠𝑘 ∗

th query,  provides  ∗
𝑖
structure 𝔸∗
𝑗
it to .

𝑖

𝐺𝑢𝑒𝑠𝑠:  outputs its guess 𝛽′.  wins the game if the

guess 𝛽′ = 𝛽.

Definition 5. A RABE scheme is backward secure

against many-ciphertext CPA if for all efficient ,

𝐴𝑑𝑣𝐵𝑆−𝐼𝑁𝐷−𝐶𝑃 𝐴



(𝜆) = | Pr[𝛽 = 𝛽′] − 1∕2|

(4)

is negligible in 𝜆.

Integrity. The data integrity of the RFABEO-DI scheme
is defined by a game involving  and . The scheme
guarantees data integrity if the probability that adversary 
wins the game is negligible.

𝑆𝑒𝑡𝑢𝑝: This step can only be queried once and it must be
the first query. The challenger  runs Setup to obtain system
public parameters and the master secret key. Then  returns
the system public parameters to .

𝑄𝑢𝑒𝑟𝑦 ∶  makes multiple secret key query requests. On
to ,  runs KeyGen to obtain

the 𝑖-th query,  provides 
𝑖
and return it to .
𝑠𝑘𝑖
𝐶ℎ𝑎𝑙𝑙𝑒𝑛𝑔𝑒 ∶  makes multiple ciphertext queries. For
and an access
. Then  sends them to .  runs Encrypt to
and sends it to .

the 𝑗-th query,  selects a message 𝑚𝑠𝑔𝑗
structure 𝔸∗
𝑗
obtain the ciphertext 𝐶𝑇 ∗
𝑗
𝑄𝑢𝑒𝑟𝑦 ∶ This phase is the same as the above.
𝑂𝑢𝑡𝑝𝑢𝑡 ∶  generates an attribute set  ′ and a revoked
ciphertext 𝐶𝑇 ′. If Decrypt𝑟𝑒(𝑠𝑘 ′ , 𝐶𝑇 , 𝐶𝑇 ′) outputs 𝑚𝑠𝑔,
where 𝑚𝑠𝑔 is neither 𝑚𝑠𝑔 nor ⊥, then  is considered to
win the integrity game.

5. The FABEO scheme with data integrity

We first present FABEO-DI, an ABE scheme that en-
sures data integrity built on the FABEO [16]. The detailed
algorithms as shown in Figure 2. Next, we provide the proof
of correctness for the FABEO-DI.

Correctness: We show that if the private key 𝑠𝑘 contains
the necessary attributes in (𝑀, 𝜋(𝑖)) of a valid ciphertext
𝐶𝑇 , our decryption algorithm always recovers the correct
message. Specifically, if  satisfies (𝑀, 𝜋(𝑖)), there are
constants {𝛾𝑖}𝑖∈[𝑛1]

𝑖∈[𝑛1] 𝛾𝑖𝑀𝑖 = (1, 0, ..., 0).

such that ∑

, it is essential to

For decryption, to obtain 𝑚𝑠𝑔 from 𝑐𝑡4

compute 𝑒(𝑔1, 𝑔2)𝛼𝑠1. We can calculate

𝑒(𝑠𝑘1, 𝑐𝑡1) = 𝑒(𝑔𝛼
= 𝑒(𝑔𝛼

∏

𝑗∈[𝜏]

𝑒(



1 ⋅ 𝐻(|
1 , 𝑔𝑠1
2 )𝑒(𝐻(|
∏

𝑖∈𝐼,𝜌(𝑖)=𝑗

| + 1)𝑟, 𝑔𝑠1
2 )
| + 1)𝑟, 𝑔𝑠1

2 ),

(𝑠𝑘2,𝜋(𝑖))𝛾𝑖 , 𝑐𝑡2,𝑗)

(5)

Yongjiao Li et al.: Preprint submitted to Elsevier

Page 6 of 16

Fast Revocable Attribute-Based Encryption with Data Integrity for Internet of Things

Setup(1𝜆). Let (𝑝, 𝐺1, 𝐺2, 𝐺𝑇 , 𝑒, 𝑔1, 𝑔2) be a prime order
bilinear group system. Pick 𝛼 ∈ ℤ𝑝, 𝜑, 𝜙 ∈ 𝐺1 and two
| + 1] → 𝐺1, 𝐻1 ∶ {0, 1}∗ → ℤ∗
hash functions 𝐻 ∶ [|
𝑝.
Compute the master public key 𝑚𝑝𝑘 = 𝑒(𝑔1, 𝑔2)𝛼, output the
public parameters as



𝑐𝑡3,𝑖 = 𝐻(|

| + 1)𝑀𝑖(𝑠1||𝐯)⊤ ⋅ 𝐻(𝜋(𝑖))𝐰[𝜌(𝑖)],


𝑐𝑡4 = 𝑒(𝑔1, 𝑔2)𝛼𝑠1 ⋅ 𝑚𝑠𝑔.
The message 𝑚𝑠𝑔 belongs to the plaintext space , and
𝜏 = max𝑖∈[𝑛1] 𝜌(𝑖) is the maximum number of times an
attribute is used in 𝑀. Next, pick 𝑚𝑠𝑔′ ∈  and compute

𝑝𝑝 = (𝑝, 𝐺1, 𝐺2, 𝐺𝑇 , 𝑒, 𝑔1, 𝑔2, 𝜑, 𝜙, 𝐻, 𝐻1, 𝑚𝑝𝑘).

𝑐𝑡5 = 𝑒(𝑔1, 𝑔2)𝛼𝑠1 ⋅𝑚𝑠𝑔′,

𝑐𝑠𝑢𝑚 = 𝜑𝐻1(𝑚𝑠𝑔)𝜙𝐻1(𝑚𝑠𝑔′).

Let 𝛼 be the master secret key.
KeyGen(𝑝𝑝, 𝑚𝑠𝑘,  ⊆  ). Pick 𝑟 ∈ ℤ𝑝 and compute
𝑠𝑘3 = 𝑔𝑟
2.

𝑠𝑘2,𝑢 = 𝐻(𝑢)𝑟,

𝑠𝑘1 = 𝑔𝛼

| + 1)𝑟,

1 ⋅ 𝐻(|



For each 𝑢 ∈ , output 𝑠𝑘 = (, 𝑠𝑘1, {𝑠𝑘2,𝑢}𝑢∈ , 𝑠𝑘3) for .
Encrypt(𝑝𝑝, (𝑀, 𝜋), 𝑚𝑠𝑔). Defines an access policy 𝔸 for the
shared information 𝑚𝑠𝑔 and encode it into a MSP (𝑀, 𝜋).
Here, 𝑀 is a 𝑛1×𝑛2 matrix and 𝑀𝑖 is the 𝑖-th row of 𝑀. 𝜋(𝑖)
maps each row to an attribute. Pick 𝑠1 ∈ ℤ𝑝, two vectors
𝐯 ∈ ℤ𝑛2−1

, 𝐰 ∈ ℤ𝜏

𝑝. Compute

𝑝

𝑐𝑡1 = 𝑔𝑠1
2 ,
for 𝑗 ∈ [𝜏], as well as

𝑐𝑡2,𝑗 = 𝑔𝐰[𝑗]

2

For 𝑖 ∈ [𝑛1] and 𝑗 ∈ [𝜏], output the ciphertext as 𝐶𝑇 =
((𝑀, 𝜋), 𝑐𝑡1, (𝑐𝑡2,𝑗)𝑗∈[𝜏], (𝑐𝑡3,𝑖)𝑖∈[𝑛1], 𝑐𝑡4, 𝑐𝑡5, 𝑐𝑠𝑢𝑚).
Decrypt𝑜𝑟(𝑠𝑘, 𝐶𝑇 ): First check if the private key’s at-
tribute set  matches the ciphertext’s access structure
𝔸 = (𝑀, 𝜋(𝑖)). If not, the algorithm aborts with error ⊥.
Otherwise, DU finds the set 𝐼 ⊂{1, 2, ..., 𝑛1}, 𝐼 ={𝑗 ∶ 𝜋(𝑗) ∈
}, and constants {𝛾𝑖}𝑖∈𝐼 that satisfy ∑
𝑖∈𝐼 𝛾𝑖𝑀𝑖 = (1,0,...,0).
Compute

𝑑 = 𝑒(𝑠𝑘1, 𝑐𝑡1) ⋅

𝑗∈[𝜏] 𝑒(∏
𝑒(∏
𝑐𝑠𝑢𝑚′ = 𝜑𝐻1(𝑚𝑠𝑔)𝜙𝐻1(𝑚𝑠𝑔′).
,
If 𝑐𝑠𝑢𝑚′ = 𝑐𝑠𝑢𝑚 holds, the data is verified as intact, and
output 𝑚𝑠𝑔; otherwise, output ⊥.

𝑖∈𝐼,𝜌(𝑖)=𝑗 (𝑠𝑘2,𝜋(𝑖))𝛾𝑖 ,𝑐𝑡2,𝑗 )
𝑖∈𝐼 (𝑐𝑡3,𝑖)𝛾𝑖 ,𝑠𝑘3)

, 𝑚𝑠𝑔′ = 𝑐𝑡5
𝑑

𝑚𝑠𝑔 = 𝑐𝑡4
𝑑

∏

,

Figure 2: Execution process of the FABEO-DI scheme

(𝐻(𝜋(𝑖))𝑟)𝛾𝑖 , 𝑔𝐰[𝑗]

2

)

(6)

∏

𝑖∈𝐼,𝜌(𝑖)=𝑗
∏

∏

=

𝑒(

𝑗∈[𝜏]

∏

= 𝑒(

∏

= 𝑒(

𝑗∈[𝜏]

𝑖∈𝐼

𝑖∈𝐼,𝜌(𝑖)=𝑗
𝐻(𝜋(𝑖))𝛾𝑖𝐰[𝜌(𝑖)], 𝑔𝑟
2),

(𝐻(𝜋(𝑖)))𝐰[𝑗]𝛾𝑖, 𝑔𝑟
2)

=𝑒(

=𝑒(

∏

𝑒(
∏

(𝑐𝑡3,𝑖)𝛾𝑖, 𝑠𝑘3)


𝑖∈𝐼
(𝐻(|


𝑖∈𝐼

∏

| + 1)𝑀𝑖(𝑠1||𝑣)⊤
|+1)𝛾𝑖𝑀𝑖(𝑠1||𝑣)⊤
, 𝑔𝑟
⏟⏞⏞⏞⏞⏞⏞⏞⏞⏞⏞⏞⏞⏞⏞⏞⏟⏞⏞⏞⏞⏞⏞⏞⏞⏞⏞⏞⏞⏞⏞⏞⏟


𝐻(|

𝑖∈𝐼

𝐻(|

|+1)𝑠1

⋅𝐻(𝜋(𝑖))𝐰[𝜌(𝑖)])𝛾𝑖, 𝑔𝑟
2)

(7)

∏

2)𝑒(

𝑖∈𝐼

𝐻(𝜋(𝑖))𝛾𝑖𝐰[𝜌(𝑖)], 𝑔𝑟
2)
⏟⏞⏞⏞⏞⏞⏞⏞⏞⏞⏞⏞⏞⏞⏞⏞⏞⏟⏞⏞⏞⏞⏞⏞⏞⏞⏞⏞⏞⏞⏞⏞⏞⏞⏟
(6)

.

By the definition of 𝜌, (6) and the second term of (7)
are the same. Therefore, computing (5) ⋅ (6)∕(7) gives 𝑑 =
𝑒(𝑔1,𝑔2)𝛼𝑠1, which allows us to recover 𝑚𝑠𝑔 = 𝑐𝑡4∕𝑑 and
similarly, 𝑚𝑠𝑔′ = 𝑐𝑡5∕𝑑.

6. The RFABEO-DI scheme

The RFABEO-DI scheme builds on the FABEO-DI
scheme. The Setup, KeyGen, Encrypt, and Decrypt𝑜𝑟
al-
gorithms remain the same, with the addition of three algo-
rithms for revocation: Delegate, Revoke and Decrypt𝑟𝑒

In RFABEO-DI, the revocation operation is executed by
the CS, while the DO determines which file to revoke and
specifies the new access structure for the file. When the DO
intends to revoke a user’s access to a file, they input a new
access structure ̃𝔸 into the Delegate algorithm to generate
a delegation 𝐷𝐺, which is then sent to the CS. The CS uses
𝐷𝐺 to perform the Revoke algorithm and update the original
ciphertext.

.

After executing the Setup, KeyGen, Encrypt, and Decrypt𝑜𝑟

algorithms, the Delegate, Revoke, and Decrypt𝑟𝑒

algorithms

are subsequently performed to achieve revocable attribute-
based encryption with data integrity. It is important to note
that during the encryption phase, the DO randomly selects
for attribute reuse, and also stores
and stores a vector 𝐰 ∈ ℤ𝜏
𝑝
the corresponding access structure 𝔸. This vector 𝐰 must
be consistently used in the delegation phase. Specifically, in
the delegation phase, the DO utilizes 𝐰 to generate the 𝑑𝑡,
which constitutes part of the delegation 𝐷𝐺. The detailed
procedure is as follows:

Delegate(𝑝𝑝, ̃𝔸): The DO defines a new access structure
matrix and ̃𝜋(𝑖) maps
̃𝑀 to an attribute. The subsequent calculation

̃𝔸 = ( ̃𝑀, ̃𝜋), where ̃𝑀 is a ̃𝑛1 × ̃𝑛2
each row 𝑖 of
is performed for the new attributes in ̃𝔸.
DO defines ̃𝜌(𝑖)=|𝑧| ̃𝜋(𝑧) = ̃𝜋(𝑖), 𝑧 ≤ 𝑖|

and ̃𝜏= max𝑖∈[ ̃𝑛1] ̃𝜌(𝑖).
̃𝜌(𝑖) denotes the occurrence index of the attribute ̃𝜋(𝑖) in the
access structure ̃𝔸, capturing how many times it has been
reused up to the 𝑖-th instance. ̃𝜏 represents the maximum
number of times any single attribute is reused. If ̃𝜏 ≤ 𝜏, then
𝐰′ = 𝐰; otherwise, DO randomly chooses ̃𝐰 ∈ ℤ ̃𝜏
, ̃𝜏 +𝜏 = 𝜏′
𝑝
and sets 𝐰′ = (𝐰|| ̃𝐰). Finally, DO computes

𝑑𝑡1 = (𝐻( ̃𝜋(𝑖)))𝐰′[𝜌′(𝑖)], where 𝜌′(𝑖) denotes the oc-
currence index of the attribute ̃𝜋(𝑖) in the access structure
𝔸′ = 𝔸 𝐴𝑁𝐷 ̃𝔸,
𝑑𝑡2,𝑗′ = 𝑔𝐰′[𝑗′]
𝑑𝑡3, ̃𝑗 = 𝑔 ̃𝐰[ ̃𝑗]

from 𝑑𝑡 when ̃𝜏 ≤ 𝜏).
DO sets 𝑑𝑡 = (𝑑𝑡1, 𝑑𝑡2,𝑗′ , 𝑑𝑡3, ̃𝑗) and outputs the delegation
𝐷𝐺 = (𝑑𝑡, ̃𝔸) to the CS.

, ̃𝑗 ∈ [𝜏+1, 𝜏′] (omit𝑑𝑡3, ̃𝑗

, 𝑗′ ∈ [𝜏′],

2

2

Revoke(𝑝𝑝, 𝐶𝑇 , 𝐷𝐺): The CS takes as input 𝐶𝑇 and 𝐷𝐺
and
matrix. The CS constructs a new access
( 𝑀 −𝑐𝑜𝑙1
̃𝑀

into the revoke algorithm. 𝑀 in 𝐶𝑇 is a matrix of 𝑛1×𝑛2
̃𝑀 in 𝐷𝐺 is a ̃𝑛1×̃𝑛2
structure 𝔸′=(𝑀 ′, 𝜋′), where 𝑀 ′=
𝜋′(𝑖)=𝜋(𝑖) for 𝑖≤𝑛1

, while 𝜋′(𝑖)= ̃𝜋(𝑖) for 𝑖>𝑛1

. The dimension

and

)

0

0

Yongjiao Li et al.: Preprint submitted to Elsevier

Page 7 of 16

Fast Revocable Attribute-Based Encryption with Data Integrity for Internet of Things

2

, 𝑛′

1 ×𝑛′

, with 𝑛′

of 𝑀 ′ is 𝑛′
is the
1 = 𝑛1 + ̃𝑛1
first column of 𝑀. Based on the new access structure 𝔸′ and
the delegation 𝐷𝐺, the CS updates the original ciphertext
𝐶𝑇 = ((𝑀, 𝜋), 𝑐𝑡1, (𝑐𝑡2,𝑗)𝑗∈[𝜏], (𝑐𝑡3,𝑖)𝑖∈[𝑛1], 𝑐𝑡4, 𝑐𝑡5, 𝑐𝑠𝑢𝑚)
as follows:

2 = 𝑛2 + ̃𝑛2

. −𝑐𝑜𝑙1

,
{ 𝜃𝑖, 𝑖 ∈ [1, 𝑛1]

𝑛′
1 = 𝑛1 + ̃𝑛1
𝜃′
𝑖 =
, 𝑖 ∈ [𝑛1 + 1, 𝑛′
1]
It is clear from the formula that

̃𝜃𝑖−𝑛1

.

The CS randomly selects 𝑠′

1 ← ℤ𝑝

, 𝐯′ ← ℤ

𝑛′
2
𝑝

−1

and

∑

computes

𝑖 ⋅𝑀 ′
𝜃′
]

𝑖 =

𝑖∈[1,𝑛′
1

,

𝑠′
1
𝑐𝑡1 = 𝑐𝑡1 ⋅ 𝑔
2
,
𝑐𝑡2,𝑗 = 𝑐𝑡2,𝑗 ⋅ 𝑑𝑡2,𝑗′ ⋅ 𝑑𝑡3, ̃𝑗
1||𝐯′)⊤
𝑖 (𝑠′
|+1)𝑀 ′
𝐻(𝜋′(𝑖))𝐰′[𝜌′(𝑖)], 𝑖 ∈ [𝑛1],

𝑐𝑡3,𝑖= 𝑐𝑡3,𝑖𝐻(|
1||𝐯′)⊤
𝑖 (𝑠′
|+1)𝑀 ′
𝐻(𝜋′(𝑖))𝐰′[𝜌′(𝑖)], 𝑖 ∈ [𝑛1+1, 𝑛′
1],

𝑐𝑡3,𝑖=𝑑𝑡1𝐻(|
𝑐𝑡4 = 𝑐𝑡4 ⋅ 𝑒(𝑔1, 𝑔2)𝛼𝑠′
1,
𝑐𝑡5 = 𝑐𝑡5 ⋅ 𝑒(𝑔1, 𝑔2)𝛼𝑠′
1.

The CS sets 𝑐𝑠𝑢𝑚 = 𝑐𝑠𝑢𝑚, where 𝑐𝑠𝑢𝑚 is obtained
from 𝐶𝑇 , and generates the revoked ciphertext 𝐶𝑇 ′ =
(𝔸′, 𝑐𝑡1, 𝑐𝑡2,𝑗, 𝑐𝑡3,𝑖, 𝑐𝑡4, 𝑐𝑡5, 𝑐𝑠𝑢𝑚).

Decrypt𝑟𝑒(𝑠𝑘′, 𝐶𝑇𝑐𝑠𝑢𝑚, 𝐶𝑇 ′): DU inputs the private key
𝑠𝑘′ for the attribute set  ′ =  ∪ ̃, along with the checksum
𝑐𝑠𝑢𝑚 in 𝐶𝑇 (i.e., 𝐶𝑇𝑐𝑠𝑢𝑚
) and the revoked ciphertext 𝐶𝑇 ′.
First, DU checks if 𝑐𝑠𝑢𝑚 = 𝑐𝑠𝑢𝑚, if not, it indicates data
tampering or corruption, and the process aborts with error ⊥.
Then, DU verifies whether  ′ satisfies the access structure
(𝑀 ′, 𝜋′(𝑖)); if it fails, the algorithm prints ⊥ and stops.
1], 𝐼 ′ = {𝑖 ∶ 𝜋′(𝑖) ∈  ′}
Otherwise, DU finds the set 𝐼 ′ ⊂ [𝑛′
𝑖 }𝑖∈𝐼 ′ such that ∑
and constants {𝛾 ′
𝑖 = (1, 0, ..., 0).
𝑖∈𝐼 ′ 𝛾 ′
.
Using this, DU calculates 𝑚𝑠𝑔 and 𝑚𝑠𝑔′ as in Decrypt𝑜𝑟
Lastly, DU verifies the integrity of the decrypted data by
checking if 𝑐𝑠𝑢𝑚 = 𝜑𝐻1(𝑚𝑠𝑔)𝜙𝐻1(𝑚𝑠𝑔′), outputting 𝑚𝑠𝑔 if
true or ⊥ if false.
Decrypt𝑟𝑒

involves three stages: 1) preverification, 2) de-
cryption, and 3) verification. The preverification step helps
reduce user costs if data integrity is already compromised.
If the CS alters 𝐶𝑇 ’s checksum 𝑐𝑠𝑢𝑚, causing it to differ
from 𝐶𝑇 ′’s checksum 𝑐𝑠𝑢𝑚, an error will be raised during
preverification. This would suggest that the CS has tampered
with the data, potentially leading the user to stop paying for
the service. Since any failure in preverification or verifica-
tion indicates a breach of integrity, it is unlikely that the CS
would modify 𝐶𝑇𝑐𝑠𝑢𝑚
to affect the user’s decryption. More-
over, DOs can sign each ciphertext checksum to prevent CS
tampering.

𝑖 𝑀 ′

Correctness: AlgorithmDecrypt𝑟𝑒

,
works likeDecrypt𝑜𝑟
except that it first compares the original ciphertext’s check-
sum 𝑐𝑠𝑢𝑚 (𝐶𝑇𝑐𝑠𝑢𝑚
) with the revoked ciphertext’s checksum
𝑐𝑠𝑢𝑚. As long as 𝐶𝑇 ′ is valid under the access structure
𝔸′, Decrypt𝑟𝑒
guarantees correctness. Next, we show the
correctness of 𝐶𝑇 ′ produced by Revoke using Lemma 1.

Lemma 1: If the above 𝑀 and ̃𝑀 are valid LSSS access

structures, then so is 𝑀 ′, and vice versa.

Proof: Since (𝑀, 𝜋) and ( ̃𝑀, ̃𝜋) are both valid, there ex-
whose ele-
𝑖∈[𝑛1] 𝜃𝑖𝑀𝑖
̃𝑀𝑖 = (1, 0, ..., 0). We can use
̃𝜃𝑖
𝑖∈[𝑛1]
as follows, where
𝑖 }𝑖∈[𝑛′
]

ist two sets of constants {𝜃𝑖}𝑖∈[𝑛1]
ments both belong to ℤ∗
𝑝
= (1, 0, ..., 0) and ∑
these sets to create {𝜃′

. These constants satisfy ∑

and { ̃𝜃𝑖}𝑖∈[ ̃𝑛1]

1

∑

𝜃𝑖 ⋅𝑀 ′

𝑖 +

∑

̃𝜃𝑖 ⋅𝑀 ′

𝑖+𝑛1

𝑖∈[1,𝑛1]

𝑛1
⏞⏞⏞⏞⏞
1, 0, ..., 0,

= (

𝑖∈[1, ̃𝑛1]
̃𝑛1
⏞⏞⏞⏞⏞⏞⏞
−1, 0, ..., 0)+(

= (1, 0, ..., 0) ∈ ℤ

𝑛′
1
𝑝 .

𝑛1
⏞⏞⏞
0, ..., 0 ,

̃𝑛1
⏞⏞⏞⏞⏞
1, 0, ..., 0)

(8)

constants {𝜃′

Therefore, (𝑀 ′, 𝜋′) is valid LSSS access structures.
Conversely, if (𝑀 ′, 𝜋′) is valid, there exists a set of
, such that ∑
𝑖 = (1, 0, ..., 0).
𝑖∈[1,𝑛′
1
and { ̃𝜃𝑖 = 𝜃𝑖+ ̃𝑛1

𝑖 𝑀 ′
𝜃′
]
}𝑖∈[ ̃𝑛1]

to construct

𝑖 }𝑖∈[𝑛1]

] ∈ ℤ∗
𝑝

𝑖 }𝑖∈[𝑛′

We can use {𝜃𝑖 = 𝜃′

1

∑

𝑖 ⋅𝑀 ′
𝜃′
𝑖∈[1,𝑛′
]
1

𝑖 = (1, 0, ..., 0)
𝑛1
⏞⏞⏞⏞⏞
1, 0, ..., 0,
∑
𝜃𝑖 ⋅𝑀 ′

= (

=
𝑖∈[1,𝑛1]
( ∑

=

𝑖∈[1,𝑛1]

𝑛1
⏞⏞⏞
0, ..., 0 ,

̃𝑛1
⏞⏞⏞⏞⏞
1, 0, ..., 0)

̃𝑛1
⏞⏞⏞⏞⏞⏞⏞
−1, 0, ..., 0)+(
̃𝜃𝑖 ⋅𝑀 ′

∑

𝑖 +
𝑖∈[1, ̃𝑛1]

𝑖+𝑛1

𝜃𝑖 ⋅𝑀𝑖,

∑

(

𝜃𝑖 ⋅

̃𝑛1
⏞⏞⏞⏞⏞⏞⏞⏞⏞⏞⏞⏞⏞⏞⏞
−𝑐𝑜𝑙1,𝑖, 0, ..., 0

))

𝑖∈[1,𝑛1]
𝑛1
⏞⏞⏞
(0, ..., 0)+

∑

̃𝜃𝑖 ⋅ ̃𝑀𝑖

)
.

𝑖∈[1, ̃𝑛1]

+

( ∑

̃𝜃𝑖 ⋅
𝑖∈[1, ̃𝑛1]

(9)
𝜃𝑖 ⋅𝑀𝑖

𝑖∈[1,𝑛1]

From equations (8) and (9), we observe that both ∑

= (1, 0, ..., 0) and ∑

̃𝜃𝑖 ⋅ ̃𝑀𝑖 = (1, 0, ..., 0). Therefore, the

𝑖∈[1, ̃𝑛1]
LSSS access structures 𝔸 and ̃𝔸 are valid.

Based on the above proof, following the same steps as in
, as

, we can derive 𝑚𝑠𝑔 and 𝑚𝑠𝑔′ from 𝑐𝑡4

and 𝑐𝑡5

Decrypt𝑜𝑟
detailed in the Appendix.

7. Security analysis

Following [25], we prove the confidentiality and secu-
rity of FABEO-DI by reducing it to the original FABEO
[16], establish the semantic security of RFABEO-DI, and
demonstrate its data integrity via a reduction to the discrete
logarithm problem.

Theorem 1: The FABEO-DI scheme is adaptive many-
ciphertext IND-CPA secure if Doreen’s original FABEO
scheme [16] is.

Proof. If an adversary  can break the adaptive security
of the FABEO-DI scheme, then a simulator  can be cre-
ated to compromise the adaptive security of the underlying
FABEO scheme [16] by interacting with the challenger .

(1) 𝑆𝑒𝑡𝑢𝑝: This step can only be queried once and must
be the first. The simulator  queries the challenger  for the
basic parameters (𝑝, 𝐺1, 𝐺2, 𝐺𝑇 , 𝑒, 𝑔1, 𝑔2, 𝐻, 𝑒(𝑔1, 𝑔2)𝛼). 
, a hash function 𝐻1∶ {0, 1}∗ →
randomly chooses 𝜑, 𝜙 ∈ 𝐺1

Yongjiao Li et al.: Preprint submitted to Elsevier

Page 8 of 16

Fast Revocable Attribute-Based Encryption with Data Integrity for Internet of Things

and sets 𝑚𝑝𝑘 = 𝑒(𝑔1, 𝑔2)𝛼. Then  incorporates these
ℤ∗
𝑝
elements into the basic parameters to construct the public
parameters 𝑝𝑝 = (𝑝, 𝐺1, 𝐺2, 𝐺𝑇 , 𝑒, 𝑔1, 𝑔2, 𝜑, 𝜙, 𝐻, 𝐻1, 𝑚𝑝𝑘)
and sends 𝑝𝑝 to .

(2) 𝑄𝑢𝑒𝑟𝑦: When  requests a private key for an attribute
set ,  queries  for the key and forwards the response. For
a delegation query to access structure ̃𝔸=( ̃𝑀, ̃𝜋).  defines
̃𝜌(𝑖) = |{𝑧| ̃𝜋(𝑧) = ̃𝜋(𝑖),𝑧 ≤ 𝑖} and ̃𝜏 = max𝑖∈[ ̃𝑛1] ̃𝜌(𝑖), which is
the maximum occurrences of an attribute in ̃𝑀.  randomly
and computes 𝑑𝑡1= (𝐻( ̃𝜋(𝑖)))𝐋′[𝜌′(𝑖)], 𝑑𝑡2,𝑗′ =
selects 𝐋′∈ℤ ̃𝜏
𝑝
𝑔𝐋′[𝑗′]
and
2
computes 𝑑𝑡3, ̃𝑗 = 𝑔𝐋′[ ̃𝑗]
2
𝑑𝑡 = (𝑑𝑡1, 𝑑𝑡2,𝑗′ , 𝑑𝑡3, ̃𝑗) and sends 𝑑𝑡 to .

for 𝑗′ ∈[ ̃𝜏].  randomly selects a 𝜏 ≤ ̃𝜏 from ℤ∗
𝑝

, ̃𝑗 ∈ [𝜏 + 1, ̃𝜏]. Finally,  sets

(3) 𝐶ℎ𝑎𝑙𝑙𝑒𝑛𝑔𝑒:  selects a messages 𝑚𝑠𝑔 and an access
structure 𝔸∗ = (𝑀 ∗, 𝜋∗) (randomly chosen, ensuring it does
not satisfy  and is different from ̃𝔸) and sends them to
.  sends 𝔸∗ to .  runs (𝑐𝑡𝔸∗ , 𝑑(0)
𝔸∗ ) ← Enc(𝑚𝑝𝑘, 𝔸∗),
and chooses a random key 𝑑(1)
. Then  picks a
𝔸∗ ← 𝐺𝑇
random challenge bit 𝛽 ∈ {0, 1} and sends the challenge
ciphertext (𝑐𝑡𝔸∗ , 𝑑(𝛽)
𝔸∗ ) encrypted with 𝔸∗ to , denoted as
(𝔸∗, 𝑐𝑡1, (𝑐𝑡2,𝑗)𝑗∈[𝜏], (𝑐𝑡3,𝑖)𝑖∈[𝑛1], 𝑑(𝛽)).  computes 𝑐𝑡4,𝛽 =
𝑑(𝛽)𝑚𝑠𝑔, then  selects 𝑚𝑠𝑔′∈, computes 𝑐𝑡5,𝛽=𝑑(𝛽)𝑚𝑠𝑔′,
. Finally,  sets challenge cipher-
and sets 𝑐𝑠𝑢𝑚=𝑄, 𝑄 ∈ 𝐺1
text 𝐶𝑇 ∗
𝛽 = (𝔸∗, 𝑐𝑡1, (𝑐𝑡2,𝑗)𝑗∈[𝜏], (𝑐𝑡3,𝑖)𝑖∈[𝑛1], 𝑐𝑡4,𝛽, 𝑐𝑡5,𝛽, 𝑐𝑠𝑢𝑚)
and sends it to .

(4) 𝑄𝑢𝑒𝑟𝑦: This phase is identical to the above. The
private key and the ciphertext queries can be repeated adap-
tively any polynomial number of times.

(5) 𝑂𝑢𝑡𝑝𝑢𝑡:  submits its guess 𝛽′ for 𝛽, and  follows

by making the same guess 𝛽′.

Analysis: If 𝛽′= 𝛽,  and  win the game. If  breaks
our modified scheme,  can break the FABEO scheme with
the same advantage. The simulation runs smoothly, except
in the challenge phase, where  returns a random value 𝑄
instead of the calculated checksum 𝑐𝑠𝑢𝑚=𝜑𝐻1(𝑚𝑠𝑔)𝜙𝐻1(𝑚𝑠𝑔′)
to . Since  does not know 𝑚𝑠𝑔 and 𝑚𝑠𝑔′, 𝑄 appears sta-
tistically identical to 𝑐𝑠𝑢𝑚, so  cannot distinguish between
them.

Theorem 2: If the FABEO-DI scheme is adaptive many-

ciphertext IND-CPA secure, so is RFABEO-DI.

Proof: As shown in Sections 5 and 6, the ciphertext
generated by Encrypt() in RFABEO-DI before revocation
is identical to that of FABEO-DI, ensuring the same secu-
rity level. This is called the original ciphertext. Moreover,
ciphertexts from Encrypt() and Revoke() are indistinguish-
able. In RFABEO-DI, the revoked ciphertext is created using
and ̃𝐰 are randomly
𝑠1 + 𝑠′
1
1
and 𝐰 are randomly selected in the original
chosen, and 𝑠1
(uniformly dis-
ciphertext. To the adversary, both 𝑠1 + 𝑠′
1
) and 𝐰′ (uniformly distributed over ℤ𝜏′
tributed over ℤ∗
)
𝑝
𝑝
appear indistinguishable and random. Thus, the revoked
, 𝐰′ and the ciphertext from direct
ciphertext with 𝑠1 + 𝑠′
1
encryption under (𝑀 ′, 𝜋′) with random values 𝑠′′
, 𝐰′′ are
1
indistinguishable. Therefore, RFABEO-DI retains adaptive

and 𝐰′ = (𝐰|| ̃𝐰), where 𝑠′

many-ciphertext IND-CPA security, equivalent to FABEO-
DI’s security.

Theorem 3: If the RFABEO-DI scheme achieves adap-
tive many-ciphertext IND-CPA security, then the RFABEO-
DI scheme is forward-secure against many-ciphertext IND-
CPA attacks.

2

and 

Proof. If an adversary  can break the forward se-
cure against many-ciphertext IND-CPA of the RFABEO-
DI scheme, then two simulators 
can be created
1
to compromise the adaptive many-ciphertext IND-CPA se-
curity of the RFABEO-DI scheme by interacting with the
challenger . Specifically, 
is designed to simulate ’s
1
view before revocation. It is allowed to query decryption
keys for original ciphertexts, thus capturing the scenario
where secret keys are exposed or leaked before revoca-
tion. Then  performs the revocation of the ciphertexts. 
and 
attempt to distinguish the underlying pre-revocation
1
message of a post-revocation ciphertext, thereby testing the
forward secrecy of the scheme. 
models the setting after
2
revocation. It interacts directly with the revoked environment
and aims to test the IND-CPA security of the ciphertexts gen-
erated after revocation. Together, 
simulate both
critical stages of the forward security game—pre-revocation
key exposure and post-revocation confidentiality—and any
advantage gained by  in this setting implies a contradiction
to the assumed IND-CPA security of the base RFABEO-DI
scheme.

and 

1

2

(1) 𝑆𝑒𝑡𝑢𝑝: This step can only be queried once and must
be the first. The simulator 
queries the challenger  for the
1
basic parameters (𝑝, 𝐺1, 𝐺2, 𝐺𝑇 , 𝑒, 𝑔1, 𝑔2, 𝐻, 𝑒(𝑔1, 𝑔2)𝛼). 
1
, a hash function 𝐻1∶ {0, 1}∗ →
randomly chooses 𝜑, 𝜙 ∈ 𝐺1
incorporates these
ℤ∗
𝑝
elements into the basic parameters to construct the public
parameters 𝑝𝑝 = (𝑝, 𝐺1, 𝐺2, 𝐺𝑇 , 𝑒, 𝑔1, 𝑔2, 𝜑, 𝜙, 𝐻, 𝐻1, 𝑚𝑝𝑘)
and sends 𝑝𝑝 to . Similarly, the simulator 
performs the
2
during the 𝑆𝑒𝑡𝑢𝑝 phase.
same operations as 
1

and sets 𝑚𝑝𝑘 = 𝑒(𝑔1, 𝑔2)𝛼. Then 

(2) 𝑄𝑢𝑒𝑟𝑦 (Pre-revocation): This phase is carried out

1

according to the following two steps.

1

1

1)  makes multiple secret key queries. For the 𝑖-th
. Then 
to , who
forwards 
𝑖
1
. Finally, 
and returns it to 

query,  provides 
to 
𝑖
1
runs KeyGen to obtain 𝑠𝑘𝑖
delivers 𝑠𝑘𝑖

to .

𝑖

1

to 

satisfies 𝔸∗
𝑗

, who forwards them to .  runs (𝑐𝑡𝔸∗, 𝑑(0)

2)  makes multiple ciphertext queries. For the 𝑗-th
and an access structure 𝔸∗
query,  selects a message 𝑚𝑠𝑔𝑗
𝑗
such that the attribute set 
. This implies that
obtained in the above
 can leverage the secret key 𝑠𝑘𝑖
. Then  sends 𝑚𝑠𝑔𝑗
Step 1) to decrypt the message 𝑚𝑠𝑔𝑗
and 𝔸∗
𝔸∗ ) ←
𝑗
Enc(𝑚𝑝𝑘, 𝔸∗), and chooses a random key 𝑑(1)
. Then
 picks a random challenge bit 𝛽1 ∈ {0, 1} and sends the
challenge ciphertext (𝑐𝑡𝔸∗ , 𝑑(𝛽1)
, de-
) encrypted with 𝔸∗ to 
1
𝔸∗
computes
noted as (𝔸∗, 𝑐𝑡1, (𝑐𝑡2,𝑗)𝑗∈[𝜏], (𝑐𝑡3,𝑖)𝑖∈[𝑛1], 𝑑(𝛽1)). 
selects 𝑚𝑠𝑔′∈, computes 𝑐𝑡5,𝛽1
𝑐𝑡4,𝛽1
=
. Finally, 
𝑑(𝛽1)𝑚𝑠𝑔′, and sets 𝑐𝑠𝑢𝑚=𝑄, 𝑄 ∈ 𝐺1
sets chal-
1
lenge ciphertext 𝐶𝑇 ∗
= (𝔸∗, 𝑐𝑡1, (𝑐𝑡2,𝑗)𝑗∈[𝜏], (𝑐𝑡3,𝑖)𝑖∈[𝑛1], 𝑐𝑡4,𝛽1
𝛽1
𝑐𝑡5,𝛽1

, 𝑐𝑠𝑢𝑚) and sends it to .

=𝑑(𝛽1)𝑚𝑠𝑔, then 
1

𝔸∗ ← 𝐺𝑇

1

,

Yongjiao Li et al.: Preprint submitted to Elsevier

Page 9 of 16

Fast Revocable Attribute-Based Encryption with Data Integrity for Internet of Things

(3) 𝑅𝑒𝑣𝑜𝑐𝑎𝑡𝑖𝑜𝑛:  revokes a ciphertext by appending
a new access structure ̃𝔸𝑗
.  runs 𝐷𝐺 ← Delegate(𝑝𝑝, ̃𝔸)
, 𝐷𝐺). The attribute set 
and 𝐶𝑇 ′
← Revoke(𝑝𝑝, 𝐶𝑇 ∗
𝑖
𝛽1
𝛽1
corresponding to the access policy 𝔸∗ from  no longer
satisfies the updated access structure 𝔸′ = 𝔸∗𝐴𝑁𝐷 ̃𝔸 of
.
𝐶𝑇 ′
𝛽1
(4) 𝑄𝑢𝑒𝑟𝑦 (Post revocation):  makes multiple cipher-
text queries. For the 𝑗-th query,  selects a message 𝑚𝑠𝑔∗
𝑗
such that the attribute set 
and an access structure 𝔸∗∗
𝑖
𝑗
and 𝔸∗∗
, who
does not satisfy 𝔸∗∗
.  sends 𝑚𝑠𝑔∗
𝑗
𝑗
𝑗
forwards them to .  runs (𝑐𝑡𝔸∗∗ , 𝑑(0)
𝔸∗∗ ) ← Enc(𝑚𝑝𝑘, 𝔸∗∗),
and chooses a random key 𝑑(1)
. Then  picks a
𝔸∗∗ ← 𝐺𝑇
random challenge bit 𝛽2 ∈ {0, 1} and sends the chal-
lenge ciphertext (𝑐𝑡𝔸∗∗ , 𝑑(𝛽2)
,
𝔸∗∗ ) encrypted with 𝔸∗∗ to 
2
denoted as (𝔸∗∗, 𝑐𝑡1, (𝑐𝑡2,𝑗)𝑗∈[𝜏], (𝑐𝑡3,𝑖)𝑖∈[𝑛1], 𝑑(𝛽2)). 
com-
putes 𝑐𝑡4,𝛽2
selects 𝑚𝑠𝑔∗∗ ∈ ,
= 𝑑(𝛽1)𝑚𝑠𝑔∗∗, and sets 𝑐𝑠𝑢𝑚 = 𝑄, 𝑄 ∈
computes 𝑐𝑡5,𝛽1
sets the challenge ciphertext 𝐶𝑇 ∗∗
. Finally, 
𝐺1
=
2
𝛽2
, 𝑐𝑠𝑢𝑚) and sends
(𝔸∗∗, 𝑐𝑡1, (𝑐𝑡2,𝑗)𝑗∈[𝜏], (𝑐𝑡3,𝑖)𝑖∈[𝑛1], 𝑐𝑡4,𝛽2
it to .

= 𝑑(𝛽2)𝑚𝑠𝑔∗, then 

, 𝑐𝑡5,𝛽2

to 

2

2

2

(5) 𝐶ℎ𝑎𝑙𝑙𝑒𝑛𝑔𝑒: Similarly in 𝑅𝑒𝑣𝑜𝑐𝑎𝑡𝑖𝑜𝑛,  runs 𝐷𝐺 ←
, 𝐷𝐺). Fi-
, who then forward

← Revoke(𝑝𝑝, 𝐶𝑇 ∗∗
𝛽2
to 

Delegate(𝑝𝑝, ̃𝔸) and 𝐶𝑇 ′
𝛽2
nally,  sends 𝐶𝑇 ′
and 𝐶𝑇 ′
1
𝛽2
𝛽1
them to .

to 

2

Analysis: If 𝛽′

for 𝛽1
and
follow by

(6) 𝐺𝑢𝑒𝑠𝑠:  submits its guesses 𝛽′
and 𝛽′
1
2
and 
, respectively. Then the simulators 
2
1
, respectively.

𝛽2
making the same guess 𝛽′
1
or 𝛽′
1 = 𝛽1

,  wins the game and
accordingly, either simulator 
wins the IND-CPA
game, or both win simultaneously. If  breaks the forward-
secure against many-ciphertext IND-CPA, 
can
break the RFABEO-DI scheme. From the above game, we
observe that:

and 𝛽′
2
2 = 𝛽2
1

or 
2

or 

2

1

𝑖

1

by  and 

such that the attribute set 

(1) The process of guessing 𝛽′
1

proceeds
smoothly in the simulation, except in Step 2) of the Query
and
(Pre-revocation) phase, where  selects a message 𝑚𝑠𝑔𝑗
an access structure 𝔸∗
satisfies
𝑗
. This implies that  can leverage the secret key 𝑠𝑘𝑖
𝔸∗
𝑗
obtained in Step 1) of the Query (Pre-revocation) to decrypt
. This step simulates the exposure of the decryption key
𝑚𝑠𝑔𝑗
before revocation. However, in the subsequent Revocation
phase,  revokes the ciphertext by appending a new access
structure ̃𝔸𝑗
. As a result, the updated access policy becomes
𝔸′ = 𝔸∗𝐴𝑁𝐷 ̃𝔸, and the revoked ciphertext is encrypted
under 𝔸′. The attribute set 
provided by  no longer
𝑖
satisfies the updated access structure 𝔸′, thus  cannot
decrypt the updated ciphertext to obtain valid 𝑚𝑠𝑔 or 𝑚𝑠𝑔′.
Moreover, based on the proof of Theorem 2, we conclude
that  cannot distinguish between 𝑚𝑠𝑔 and 𝑚𝑠𝑔′ in the
revoked ciphertext.

(2) The process where  and 

es-
sentially corresponds to the adaptive many-ciphertext IND-
CPA attack against the RFABEO-DI scheme. Thus, the ad-
, i.e., distinguishing between
vantage of correctly guessing 𝛽′
2
𝑚𝑠𝑔∗ and 𝑚𝑠𝑔∗∗, can be reduced to Theorem 2. According

attempt to guess 𝛽′
2

2

to Theorem 2, the RFABEO-DI scheme achieves adaptive
many-ciphertext IND-CPA security, meaning that no ad-
versary can distinguish between 𝑚𝑠𝑔 and 𝑚𝑠𝑔′. Therefore,
 cannot correctly distinguish 𝑚𝑠𝑔∗ and 𝑚𝑠𝑔∗∗, and the
probability of correctly guessing 𝛽′
2

Therefore, the RFABEO-DI scheme retains forward se-
curity against many-ciphertext IND-CPA attacks, as it satis-
fies adaptive many-ciphertext IND-CPA security.

is negligible.

Theorem 4: If the RFABEO-DI scheme achieves adap-
tive many-ciphertext IND-CPA security, then the RFABEO-
DI scheme is backward secure against many-ciphertext IND-
CPA attacks.

Proof. If an adversary  can break the backward se-
cure against many-ciphertext IND-CPA of the RFABEO-
DI scheme, then a simulator  can be created to compro-
mise the adaptive many-ciphertext IND-CPA security of the
RFABEO-DI scheme by interacting with the challenger .
The first three steps of the proof are identical to those defined
in the proof of Theorem 1 and are therefore omitted here for
brevity.

(4) 𝑇 𝑖𝑚𝑒 𝑠𝑙𝑜𝑡 𝑖𝑛𝑐𝑟𝑒𝑚𝑒𝑛𝑡𝑎𝑡𝑖𝑜𝑛: In this step,  performs a
. After
is transformed into
, associated with the updated access
to , who forwards it to . The

revocation operation on the challenge ciphertext 𝐶𝑇 ∗
𝛽
revocation, the original ciphertext 𝐶𝑇 ∗
𝛽
a new ciphertext 𝐶𝑇 ′
𝛽
structure 𝔸′.  sends 𝐶𝑇 ′
𝛽
is overwritten.
original ciphertext 𝐶𝑇 ∗
𝛽
(5) 𝑄𝑢𝑒𝑟𝑦:  makes multiple secret key queries. For the
can satisfy the access
, where  ∗
𝑖
, to .  forwards it to , who runs KeyGen to
to .
and returns it to . Finally,  sends 𝑠𝑘 ∗
(6) 𝑂𝑢𝑡𝑝𝑢𝑡:  submits its guess 𝛽′ for 𝛽, and  follows

𝑖-th query,  provides  ∗
𝑖
structure 𝔸∗
𝑗
obtain 𝑠𝑘 ∗

𝑖

𝑖

by making the same guess 𝛽′.

Analysis: If 𝛽′= 𝛽,  and  win the game. If  breaks
the backward-secure against many-ciphertext IND-CPA, 
can break the RFABEO-DI scheme with the same advantage.
The simulation proceeds smoothly, except during the query
phase in step (5), where  provides an attribute set  ∗
that
𝑖
satisfies the access structure 𝔸∗
to request the secret key
𝑗
from . This means that  can obtain the decryption key
for the original ciphertext 𝐶𝑇 ∗
. However, before this query
𝛽
takes place,  has already performed the revocation opera-
. The access structure of 𝐶𝑇 ′
tion and updated 𝐶𝑇 ∗
𝛽
𝛽
no longer
is 𝔸′
𝑗
satisfies 𝔸′
to
𝑗
obtain 𝑚𝑠𝑔 and 𝑚𝑠𝑔′, and thus  cannot distinguish between
them. Therefore, the RFABEO-DI scheme retains backward
security against many-ciphertext IND-CPA attacks, as it
satisfies adaptive many-ciphertext IND-CPA security.

to 𝐶𝑇 ′
𝛽
, and the decryption key corresponding to  ∗
𝑖

. Therefore,  cannot decrypt 𝐶𝑇 ′
𝛽

of 𝐶𝑇 ′
𝛽

Theorem 5: The revocable FABEO scheme (RFABEO-
DI) ensures data integrity unless the adversary breaks the
Discrete Logarithm Problem (DLP).

Proof. If an attacker  tries to break the integrity of
the RFABEO-DI scheme, it implies the existence of an
attacker  capable of solving the DLP. Given an instance
(𝑝, 𝐺, 𝐺𝑇 , 𝑒, 𝑔, 𝑔𝜁 ), ’s goal is to compute 𝜁 ∈ ℤ∗
𝑞

.

Yongjiao Li et al.: Preprint submitted to Elsevier

Page 10 of 16

Fast Revocable Attribute-Based Encryption with Data Integrity for Internet of Things

(1) 𝑆𝑒𝑡𝑢𝑝:  sets up a bilinear group system (𝑝, 𝐺, 𝐺𝑇 , 𝑒, 𝑔)

and selects 𝛼, 𝜇 ∈ ℤ∗
𝑞
𝑒(𝑔1, 𝑔2)𝛼, and picks a hash function 𝐻1∶ {0, 1}∗ → ℤ∗
𝑝
sends the public parameters 𝑝𝑝 = (𝜑, 𝜙, 𝐻1, 𝑚𝑝𝑘) to .

. It computes 𝜑 = 𝑔𝜁 , 𝜙 = 𝑔𝜇, 𝑚𝑝𝑘 =
, then

(2) 𝑄𝑢𝑒𝑟𝑦: If  requests a private key for the attribute
set , , who holds the master private key 𝑚𝑠𝑘 = 𝛼, can
generate 𝑠𝑘 and provide it to .

(3) 𝐶ℎ𝑎𝑙𝑙𝑒𝑛𝑔𝑒:  selects an access structure 𝔸=(𝑀, 𝜋)
and a message 𝑚𝑠𝑔, then sends them to . Acting as
the challenger,  runs Encrypt() to produce 𝐶𝑇 , which
includes 𝑐𝑠𝑢𝑚 = 𝜑𝐻1(𝑚𝑠𝑔)𝜙𝐻1(𝑚𝑠𝑔′), and sends 𝐶𝑇 =
((𝑀, 𝜋), 𝑐𝑡1, (𝑐𝑡2,𝑖)𝑖∈[𝑛1], (𝑐𝑡3,𝑗)𝑗∈[𝜏], 𝑐𝑡4, 𝑐𝑡5, 𝑐𝑠𝑢𝑚) to .

(4) 𝑄𝑢𝑒𝑟𝑦: This phase is the same as the above.  can
adaptively query an arbitrary polynomial number of times.
(5) 𝑂𝑢𝑡𝑝𝑢𝑡:  gives a revoked ciphertext 𝐶𝑇 ′ = (𝔸′, 𝑐𝑡1,
𝑐𝑡2,𝑗′ , 𝑐𝑡3,𝑖, 𝑐𝑡4, 𝑐𝑡5, 𝑐𝑠𝑢𝑚) under the revoked access structure
𝔸′ = (𝑀 ′, 𝜋′).

At this point,  chooses an attribute set  ′ that satisfies
the revoked structure 𝔸′, then uses the master private key
to generate the corresponding private key 𝑠𝑘 ′ . This key
decrypts 𝐶𝑇 ′ to reveal the messages. Let 𝑚𝑠𝑔 represent
the decrypted real message and 𝑚𝑠𝑔′ the decrypted random
message. If  can break data integrity, it implies that 𝑚𝑠𝑔 ∉
{𝑚𝑠𝑔, ⊥}, i.e., 𝑚𝑠𝑔 ≠ 𝑚𝑠𝑔, but 𝑐𝑠𝑢𝑚 = 𝑐𝑠𝑢𝑚. This lets 
compute 𝜁 and return it as the output for the DLP:

𝑐𝑠𝑢𝑚 = 𝑐𝑠𝑢𝑚 ⇔ 𝜑𝐻1(𝑚𝑠𝑔)𝜙𝐻1(𝑚𝑠𝑔′) = 𝜑𝐻1(𝑚𝑠𝑔)𝜙𝐻1(𝑚𝑠𝑔′)
⇔ 𝑔𝜁⋅𝐻1(𝑚𝑠𝑔)+𝜇⋅𝐻1(𝑚𝑠𝑔′) = 𝑔𝜁 ⋅𝐻1(𝑚𝑠𝑔)+𝜇⋅𝐻1(𝑚𝑠𝑔′)
⇔ 𝜁 ⋅(𝐻1(𝑚𝑠𝑔)−𝐻1(𝑚𝑠𝑔) = 𝜇⋅(𝐻1(𝑚𝑠𝑔′)−𝐻1(𝑚𝑠𝑔′))
⇔ 𝜁 = 𝜇⋅(𝐻1(𝑚𝑠𝑔′)−𝐻1(𝑚𝑠𝑔′))
.
𝐴𝑛𝑎𝑙𝑦𝑠𝑖𝑠: ’s simulation is flawless, and its advantage
in solving the DLP is equal to ’s advantage in winning the
game, ensuring data integrity.

𝐻1(𝑚𝑠𝑔)−𝐻1(𝑚𝑠𝑔)

8. Performance analysis

In this section, we implement the proposed scheme and
evaluate its performance in terms of computational com-
plexity and overhead. We implemented our scheme using
Python 3.10.12 within a Docker container based on Ubuntu
22.04.4 LTS, running on a MacBook Pro with an Apple
M2 processor and macOS 12.5. We use the Charm 0.50
framework and the Type-3 MNT224 curve for pairings,
which is well-known for its good balance between security
and efficiency.

A critical factor in evaluating the performance of cryp-
tographic protocols is the computational cost. Therefore, we
analyze the computational complexity of various algorithms
within our protocol and two other comparison protocols
[25, 26], as detailed in Table 2, and separately evaluate
. Since
operations in the asymmetric groups 𝐺1
elements in 𝐺2
and take
operations to
5-7 times longer to compute, we prioritized 𝐺1
reduce key and ciphertext sizes and speed up computation.
Additionally, we compare the ciphertext and key sizes of
our scheme with the RFAME-DI [25] and RABE-DI [26],
as shown in Table 3. In the Table 2 and Table 3, 𝑀𝑢𝑙
stands for multiplication, 𝐸𝑥𝑝 for exponentiation, 𝐻𝑎𝑠ℎ for

, and 𝐺𝑇
are 2-3 times larger than those in 𝐺1

, 𝐺2

and 𝑛2
and ̃𝑛2

hashing, and 𝑃 𝑎𝑖𝑟 for bilinear pairing operations. In terms
of parameters, 𝑚 is the number of attributes in the set ,
represent the rows and columns of the MSP
while 𝑛1
matrix. ̃𝑛1
are the number of rows and columns of the
MSP matrix after re-selection during the delegation process.
Combining the two MSP matrices results in a new matrix
columns. 𝜏
with 𝑛′
and ̂𝜏 represent the maximum number of multi-use, and 𝐼
is the number of attributes used in decryption (including
multiplicity). It’s important to note that 𝜏 ≤ 𝐼, and most
comparisons and experiments assume ̂𝜏 = 𝜏 = 1.

1 = 𝑛1 + ̃𝑛1

2 = 𝑛2 + ̃𝑛2

rows and 𝑛′

FAME [10] has a one-use restriction, so RFAME-DI
[25] also inherits this restriction. To remove it, we ran-
domly select ̂𝜏 ∈ ℤ∗
in Setup and make ̂𝜏 copies of each
𝑝
attribute, increasing the key size by a factor of ̂𝜏 but not
affect encryption or decryption times. Table 2 reflects this.
For applications needing fast decryption with a large 𝜏, we
apply a transformation to ensure decryption only requires
3 pairings. Thus, experiments and comparisons use ̂𝜏 =
𝜏 = 1. As shown in Table 2 and Table 3, when ̂𝜏 =
𝜏 = 1, RFABEO-DI outperforms RFAME-DI in computa-
tional complexity, key size, and ciphertext size. Moreover,
RFABEO-DI achieves the same key size as RABE-DI, but
significantly outperforms it in terms of computational com-
plexity and ciphertext size, particularly with respect to the
latter. To our knowledge, RFAME-DI is currently the most
efficient revocable attribute-based encryption scheme that
achieves adaptive IND-CPA security. Although RABE-DI
outperforms RFAME-DI in key generation, its performance
in other algorithmic components incurs higher computa-
tional costs. Moreover, RABE-DI only provides selective
IND-CPA security, and the number and types of attributes
are restricted. In contrast, both RFAME-DI and our scheme
achieve adaptive IND-CPA security, with no attribute limi-
tations.

... AND 𝐴𝑡𝑡𝑟𝑁

In our experiments, we only use AND gate-based access
structures (e.g., “𝐴𝑡𝑡𝑟1
") to
AND 𝐴𝑡𝑡𝑟2
ensure that the number of attributes for decryption matched
the access structure. This avoids discrepancies that can arise
with OR gates, where fewer attributes might be required.
Additionally, no attributes are reused, so 𝜏 = 1. To compare
performance, we replicate the RFAME-DI scheme [25] and
the RABE-DI scheme [26] under the same conditions and
analyze the computation times of three schemes, as shown
in Figures 3–7. Notably, since the original RABE-DI scheme
is designed over symmetric bilinear groups, we extend it to
the asymmetric bilinear group setting to ensure a fair and
consistent comparison with our scheme and RFAME-DI.
Each test is repeated 50 times, and the average times are
calculated for accuracy. We use 𝑁 ∈ {10, 20, ..., 100} to
represent the number of attributes in  and 𝔸, increasing by
increments of 10. While 𝔸′ grows from 20 to 200 in steps of
20 for Revoke and Decrypt𝑟𝑒

algorithms.

Figure 3 shows that the computation time during the
key generation phase is linear with the attribute set size.
Our scheme outperforms RFAME-DI [25] and RABE-DI

Yongjiao Li et al.: Preprint submitted to Elsevier

Page 11 of 16

Fast Revocable Attribute-Based Encryption with Data Integrity for Internet of Things

Table 2
Computational complexity of RFABEO-DI and RFAME-DI

Setup

KeyGen

Encrypt

Decrypt𝑜𝑟

Delegate

Revoke

Decrypt𝑟𝑒

𝐺1
𝐺2
𝐺𝑇

𝐺1

𝐺2

𝐺1

𝐺2
𝐺𝑇
𝐺1
𝐺𝑇
𝐺1
𝐺2

𝐺1

𝐺2
𝐺𝑇
𝐺1
𝐺𝑇

RFAME-DI [25]
3𝐸𝑥𝑝
2𝐸𝑥𝑝
2𝑃 𝑎𝑖𝑟
(6 ̂𝜏𝑚 + 9)𝑀𝑢𝑙 + (9 ̂𝜏𝑚 + 12)𝐸𝑥𝑝+
(6 ̂𝜏𝑚 + 6)𝐻𝑎𝑠ℎ
3𝐸𝑥𝑝
(12𝑛1𝑛2 + 6𝑛1 + 1)𝑀𝑢𝑙+
(12𝑛1 + 12𝑛1𝑛2 + 2)𝐸𝑥𝑝+
(12𝑛1 + 12𝑛2 + 2)𝐻𝑎𝑠ℎ
6𝐸𝑥𝑝
4𝐸𝑥𝑝 + 4𝑀𝑢𝑙
(12𝐼 − 5)𝑀𝑢𝑙 + 2𝐸𝑥𝑝 + 2𝐻𝑎𝑠ℎ
12𝑃 𝑎𝑖𝑟 + 12𝑀𝑢𝑙
(2 ̃𝑛1 − 1)𝑀𝑢𝑙 + 6 ̃𝑛1𝐸𝑥𝑝 + 6 ̃𝑛1𝐻𝑎𝑠ℎ
0
2 + 6𝑛′
1𝑛′
1 + 4)𝑀𝑢𝑙+
1𝑛′
1 + 12𝑛′
(12𝑛′
2)𝐸𝑥𝑝+
(12𝑛′
1 + 12𝑛′
2)𝐻𝑎𝑠ℎ
6𝐸𝑥𝑝 + 6𝑀𝑢𝑙
4𝐸𝑥𝑝 + 4𝑀𝑢𝑙
(12𝐼 − 5)𝑀𝑢𝑙 + 2𝐸𝑥𝑝 + 2𝐻𝑎𝑠ℎ
12𝑃 𝑎𝑖𝑟 + 12𝑀𝑢𝑙

(12𝑛′

RABE-DI [26]
2𝐸𝑥𝑝
0
1𝑃 𝑎𝑖𝑟

RFABEO-DI (ours)
0
0
1𝑃 𝑎𝑖𝑟

1𝑀𝑢𝑙 + (𝑚 + 1)𝐸𝑥𝑝

1𝑀𝑢𝑙 + (𝑚 + 2)𝐸𝑥𝑝 + (𝑚 + 1)𝐻𝑎𝑠ℎ

1𝐸𝑥𝑝

1𝐸𝑥𝑝

(2𝑛1 + 1)𝑀𝑢𝑙+
(4𝑛1 + 2)𝐸𝑥𝑝 + 2𝐻𝑎𝑠ℎ

(2𝑛1 + 2)𝐸𝑥𝑝
2𝐸𝑥𝑝 + 2𝑀𝑢𝑙
(2𝐼 + 1)𝑀𝑢𝑙 + 2𝐸𝑥𝑝 + 2𝐻𝑎𝑠ℎ
(2𝐼 + 4)𝑃 𝑎𝑖𝑟 + (2𝐼 + 6)𝑀𝑢𝑙
−
−

(𝑛1 + 1)𝑀𝑢𝑙 + (2𝑛1 + 2)𝐸𝑥𝑝+
(𝑛1 + 3)𝐻𝑎𝑠ℎ

(𝜏 + 1)𝐸𝑥𝑝
1𝐸𝑥𝑝 + 2𝑀𝑢𝑙
(2𝐼 − 1)𝑀𝑢𝑙 + 2𝐸𝑥𝑝 + 2𝐻𝑎𝑠ℎ
(𝜏 + 2)𝑃 𝑎𝑖𝑟 + (𝜏 + 3)𝑀𝑢𝑙
̃𝑛1𝐸𝑥𝑝 + ̃𝑛1𝐻𝑎𝑠ℎ
𝜏𝐻𝑎𝑠ℎ

(2𝑛′

1 + 2)𝑀𝑢𝑙 + 4𝑛′

1𝐸𝑥𝑝

(𝑛′

1 + 2)𝑀𝑢𝑙 + 2𝑛′

1𝐸𝑥𝑝 + (𝑛′

1 + 1)𝐻𝑎𝑠ℎ

(2𝑛′

1 + 2)𝑀𝑢𝑙 + (2𝑛′

1 + 2)𝐸𝑥𝑝

2𝐸𝑥𝑝 + 2𝑀𝑢𝑙
(2𝐼 + 1)𝑀𝑢𝑙 + 2𝐸𝑥𝑝 + 2𝐻𝑎𝑠ℎ
(2𝐼 + 4)𝑃 𝑎𝑖𝑟 + (2𝐼 + 6)𝑀𝑢𝑙

1𝐸𝑥𝑝 + 3𝑀𝑢𝑙
1𝐸𝑥𝑝 + 2𝑀𝑢𝑙
(2𝐼 − 1)𝑀𝑢𝑙 + 2𝐸𝑥𝑝 + 2𝐻𝑎𝑠ℎ
(𝜏 + 2)𝑃 𝑎𝑖𝑟 + (𝜏 + 3)𝑀𝑢𝑙

Table 3
Key and ciphertext sizes of RFABEO-DI and RFAME-DI

RFAME-DI [25]
RABE-DI [26]
RFABEO-DI (ours)

Key size
𝐺1
3 ̂𝜏𝑚 + 3
𝑚 + 1
𝑚 + 1

𝐺2
3
1
1

Ciphertext size

𝐺1
6𝑛1
2𝑛1 + 1
𝑛1

𝐺2
6
2𝑛1 + 2
𝜏 + 1

𝐺𝑇
2
2
2

[26], and its computation time increases more slowly as the
attribute set grows.

Figure 4 shows that encryption time increases linearly
with the size of the access policy. Our scheme outperforms
RFAME-DI [25] and RABE-DI [26] for the same policy, and
as the number of AND gates increases, the computation time
for our scheme grows more slowly.

As shown in Figure 5, our scheme outperforms both
RFAME-DI [25] and RABE-DI [26] for the same access
policy. The decryption time in RABE-DI [26] increases
linearly with the size of the access policy. As the number of
AND gates grows, the decryption time required by RABE-
DI [26] becomes significantly higher than that of RFAME-
DI [25] and our scheme. While both RFAME-DI [25] and
our scheme use a constant number of pairings for decryption,
leading to little change in decryption time as the number of
AND gates increases, our scheme requires fewer pairings,
resulting in faster decryption.

The revocation algorithm re-encrypts the ciphertext with
a new access policy while revoking the old one to update

authorization and prevent unauthorized access. This effec-
tively doubles the policy size (from 20 to 200), making
the computation time for revocation linearly related to the
policy size and twice that of the encryption phase. As shown
in Figure 6, our scheme outperforms RFAME-DI [25] and
RABE-DI [26] for the same access policy. Additionally, the
time complexity trends in the revocation phase are consistent
with those in the encryption phase, with our scheme growing
more slowly.

Similar to Decrypt𝑜𝑟(), the computation time required by
Decrypt𝑟𝑒() in RABE-DI [26] also increases linearly with the
size of the access policy, far exceeding that of RFAME-DI
[25] and our scheme. Decrypt𝑟𝑒() in RFAME-DI [25] and
our scheme require a constant number of pairings. Figure
7 shows that our scheme outperforms RFAME-DI [25] by
a large margin, with the decryption time staying almost
unchanged as the number of AND gates grows.

9. Conclusion

This paper proposes an efficient multi-challenge cipher-
text adaptive secure revocable attribute-based encryption
(RABE) scheme. The proposed scheme supports unbounded
attributes, unrestricted attribute and policy types, and allows
for the multiple use of attributes. It enables rapid decryption
and is multi-challenge ciphertext adaptive secure under stan-
dard assumptions. Compared to previous schemes, it offers
stronger expressiveness and better efficiency. This scheme
builds on the RFAME-DI scheme (IEEE IoT, 2023), which

Yongjiao Li et al.: Preprint submitted to Elsevier

Page 12 of 16

Fast Revocable Attribute-Based Encryption with Data Integrity for Internet of Things

strikes a balance between expressiveness, security, and ef-
ficiency. Our scheme enhances it for more expressive and
efficient RABE applications. We implemented both schemes
using the Charm 5.0 framework and the results demonstrate
that our scheme significantly improves key and ciphertext
sizes, as well as encryption and decryption speeds.

This work opens several interesting issues. First, the
scheme achieves revocation by updating the ciphertext’s
access policy, but this update could impact the access of
other users to the file. Second, while the use of multiple
attributes improves functionality and efficiency, it also in-
creases the risk of security threats such as attribute leakage
and guessable attacks. Therefore, our future work should
focus on implementing more fine-grained revocation, where
the data owner can revoke a specific user’s access to a single
file, and explore the trade-offs between utilizing multiple
attributes and maintaining security.

References
[1] Shuwei Xie, Leyou Zhang, Qing Wu, and Fatemeh Rezaeibagha.
Flexibly expressive and revocable multi-authority kp-abe scheme
from rlwe for internet of medical things. Journal of systems archi-
tecture, 152:103179, 2024.

[2] Conghao Ruan, Chunqiang Hu, Ruifeng Zhao, Zewei Liu, Hongyu
Huang, and Jiguo Yu. A policy-hiding attribute-based access control
scheme in decentralized trust management. IEEE Internet of Things
Journal, 10(20):17656–17665, 2023.

[3] Qing Wu, Guoqiang Meng, Leyou Zhang, and Yue Lei. An anony-
mous and large-universe data-sharing scheme with traceability for
medical cloud storage. Journal of Systems Architecture, 153:103210,
2024.

[4] Hu Xiong, Zheng Qu, Xin Huang, and Kuo-Hui Yeh. Revocable and
unbounded attribute-based encryption scheme with adaptive security
for integrating digital twins in internet of things. IEEE Journal on
Selected Areas in Communications, 2023.

[5] Alejandro Peñuelas-Angulo, Claudia Feregrino-Uribe, and Miguel
Morales-Sandoval. A revocable multi-authority attribute-based en-
cryption scheme for fog-enabled iot. Journal of Systems Architecture,
page 103265, 2024.

[6] Aljaafari Hamza and Basant Kumar. A review paper on des, aes, rsa
encryption standards. In 2020 9th International Conference System
Modeling and Advancement in Research Trends (SMART), pages 333–
338. IEEE, 2020.

[7] Jianqiang Li, Shulan Wang, Yuan Li, Haiyan Wang, Huiwen Wang,
Huihui Wang, Jianyong Chen, and Zhuhong You. An efficient
attribute-based encryption scheme with policy update and file update
in cloud computing.
IEEE Transactions on Industrial Informatics,
15(12):6500–6509, 2019.

[8] Marco Rasori, Michele La Manna, Pericle Perazzo, and Gianluca
Dini. A survey on attribute-based encryption schemes suitable for the
internet of things. IEEE Internet of Things Journal, 9(11):8269–8290,
2022.

[9] Marloes Venema and Greg Alpár. Glue: Generalizing unbounded
attribute-based encryption for flexible efficiency trade-offs. In Public-
Key Cryptography – PKC 2023, pages 652–682, 2023.

[10] Shashank Agrawal and Melissa Chase. Fame: Fast attribute-based
message encryption.
In Proceedings of the 2017 ACM SIGSAC
Conference on Computer and Communications Security, pages 665–
682, 2017.

[11] Hu Xiong, Hanxiao Wang, Weizhi Meng, and Kuo-Hui Yeh.
Attribute-based data sharing scheme with flexible search functionality
for cloud-assisted autonomous transportation system. IEEE Transac-
tions on Industrial Informatics, 19(11):10977–10986, 2023.

[12] Jingting Xue, Lingjie Shi, Wenzheng Zhang, Wenyi Li, Xiaojun
Zhang, and Yu Zhou. Poly-abe: A traceable and revocable fully hidden
policy cp-abe scheme for integrated demand response in multi-energy
systems. Journal of Systems Architecture, 143:102982, 2023.
[13] Aayush Jain, Huijia Lin, and Ji Luo. On the optimal succinctness and
efficiency of functional encryption and attribute-based encryption. In
Advances in Cryptology – EUROCRYPT 2023, pages 479–510, 2023.
[14] Xiaohong Zhang, Wenqi Du, and Ata Jahangir Moshayedi. A
traceable and revocable multi-authority attribute-based access control
scheme for mineral industry data secure storage in blockchain. The
Journal of Supercomputing, 79(13):14743–14779, 2023.

[15] Junichi Tomida, Yuto Kawahara, and Ryo Nishimaki. Fast, compact,
and expressive attribute-based encryption. Designs, Codes and
Cryptography, 89:2577–2626, 2021.

[16] Doreen Riepel and Hoeteck Wee. Fabeo: Fast attribute-based encryp-
tion with optimal security. In Proceedings of the 2022 ACM SIGSAC
Conference on Computer and Communications Security, pages 2491–
2504, 2022.

[17] Alexandra Boldyreva, Vipul Goyal, and Virendra Kumar.

Identity-
based encryption with efficient revocation. In Proceedings of the 15th
ACM conference on Computer and communications security, pages
417–426, 2008.

[18] Boxue Huang, Juntao Gao, and Xuelian Li. Efficient lattice-based
revocable attribute-based encryption against decryption key exposure
for cloud file sharing. Journal of Cloud Computing, 12(1):37, 2023.
[19] Dilxat Ghopur, Jianfeng Ma, Xindi Ma, Yinbin Miao, Jialu Hao, and
Tao Jiang. Puncturable ciphertext-policy attribute-based encryption
scheme for efficient and flexible user revocation.
Science China
Information Sciences, 66(7):172104, 2023.

[20] Kui Ma, Guoji Song, Yanwei Zhou, Ran Xu, and Bo Yang. An
efficient identity authentication protocol with revocation, tracking and
fine-grained access control for electronic medical system. Computer
Standards & Interfaces, 88:103784, 2024.

[21] Joseph K. Liu, Tsz Hon Yuen, Peng Zhang, and Kaitai Liang. Time-
based direct revocable ciphertext-policy attribute-based encryption
with short revocation list.
In Applied Cryptography and Network
Security, pages 516–534, 2018.

[22] Pratish Datta, Ratna Dutta, and Sourav Mukhopadhyay. Adaptively
secure unrestricted attribute-based encryption with subset difference
revocation in bilinear groups of prime order. In Progress in Cryptol-
ogy – AFRICACRYPT 2016, pages 325–345, 2016.

[23] Fucai Luo, Saif Al-Kuwari, Haiyan Wang, Fuqun Wang, and Kefei
Chen. Revocable attribute-based encryption from standard lattices.
Computer Standards & Interfaces, 84:103698, 2023.

[24] Hui Cui, Robert H. Deng, Yingjiu Li, and Baodong Qin. Server-
aided revocable attribute-based encryption. In Ioannis Askoxylakis,
Sotiris Ioannidis, Sokratis Katsikas, and Catherine Meadows, editors,
Computer Security – ESORICS 2016, pages 570–587, Cham, 2016.
Springer International Publishing.

[25] Shaobo Chen, Jiguo Li, Yicheng Zhang, and Jinguang Han. Efficient
revocable attribute-based encryption with verifiable data integrity.
IEEE Internet of Things Journal, 2023.

[26] Chunpeng Ge, Willy Susilo, Joonsang Baek, Zhe Liu, Jinyue Xia,
and Liming Fang. Revocable attribute-based encryption with data
integrity in clouds.
IEEE Transactions on Dependable and Secure
Computing, 19(5):2864–2872, 2022.

[27] Hao Wang, Zhihua Zheng, Lei Wu, and Ping Li. New directly
revocable attribute-based encryption scheme and its application in
cloud storage environment. Cluster Computing, 20:2385–2392, 2017.
[28] Dilxat Ghopur, Jianfeng Ma, Xindi Ma, Jialu Hao, Tao Jiang, and
Xiangyu Wang. Puncturable key-policy attribute-based encryption
scheme for efficient user revocation. IEEE Transactions on Services
Computing, 2023.

[29] Junzuo Lai, Robert H Deng, Chaowen Guan, and Jian Weng.
Attribute-based encryption with verifiable outsourced decryption.
IEEE Transactions on information forensics and security, 8(8):1343–
1354, 2013.

Yongjiao Li et al.: Preprint submitted to Elsevier

Page 13 of 16

Fast Revocable Attribute-Based Encryption with Data Integrity for Internet of Things

[30] Amit Sahai and Brent Waters. Fuzzy identity-based encryption. In
Advances in Cryptology – EUROCRYPT 2005, pages 457–473, 2005.
[31] Fucai Luo, Haiyan Wang, Xingfu Yan, and Jiahui Wu. Key-policy
attribute-based encryption with switchable attributes for fine-grained
access control of encrypted data. IEEE Transactions on Information
Forensics and Security, 2024.

[32] Brent Waters. Ciphertext-policy attribute-based encryption: An ex-
In Public Key

pressive, efficient, and provably secure realization.
Cryptography – PKC 2011, pages 53–70, 2011.

[33] Hongjian Yin, Yiming Zhao, Lei Zhang, Baojun Qiao, Wenbo Chen,
and Huaqing Wang. Attribute-based searchable encryption with
decentralized key management for healthcare data sharing. Journal
of Systems Architecture, 148:103081, 2024.

[34] Yinbin Miao, Feng Li, Xinghua Li, Jianting Ning, Hongwei Li, Kim-
Kwang Raymond Choo, and Robert H Deng. Verifiable outsourced
attribute-based encryption scheme for cloud-assisted mobile e-health
system. IEEE Transactions on Dependable and Secure Computing,
2023.

[35] Dalit Naor, Moni Naor, and Jeff Lotspiech. Revocation and trac-
ing schemes for stateless receivers.
In Advances in Cryptology
— CRYPTO 2001, pages 41–62, Berlin, Heidelberg, 2001. Springer
Berlin Heidelberg.

[36] Hui Cui and Xun Yi. Secure internet of things in cloud computing via
puncturable attribute-based encryption with user revocation.
IEEE
Internet of Things Journal, 2023.

[37] Fei Meng and Leixiao Cheng. Str-abks: Server-aided traceable and
revocable attribute-based encryption with keyword search.
IEEE
Internet of Things Journal, 2023.

[38] Gaurav Panwar, Roopa Vishwanathan, and Satyajayant Misra. Re-
trace: Revocable and traceable blockchain rewrites using attribute-
based cryptosystems.
In Proceedings of the 26th ACM Symposium
on Access Control Models and Technologies, pages 103–114, 2021.
[39] Pratish Datta, Ilan Komargodski, and Brent Waters. Decentralized
multi-authority abe for dnfs from lwe. In Advances in Cryptology –
EUROCRYPT 2021, pages 177–209, Cham, 2021. Springer Interna-
tional Publishing.

[40] Xiuhua Wang and Sherman S. M. Chow. Cross-domain access control
encryption: Arbitrary-policy, constant-size, efficient. In 2021 IEEE
Symposium on Security and Privacy (SP), pages 748–761, 2021.
[41] Rishab Goyal, Jiahui Liu, and Brent Waters. Adaptive security via
deletion in attribute-based encryption: Solutions from search assump-
tions in bilinear groups. In Advances in Cryptology – ASIACRYPT
2021, 2021.

[42] Allison Lewko and Brent Waters. Unbounded hibe and attribute-
based encryption. In Advances in Cryptology – EUROCRYPT 2011,
pages 547–567, 2011.

Figure 3: The computational consumption in KeyGen()

Figure 4: The computational consumption in Encrypt()

Figure 5: The computational consumption in Decrypt𝑜𝑟()

Yongjiao Li et al.: Preprint submitted to Elsevier

Page 14 of 16

020406080100050100150200250300350400Execution Time of KeyGen Algorithm/msNumber of Attributes RFAME-DI RABE-DI Ours0204060801000100200300400500600700800Execution Time of Encrypt Algorithm/msAccess Policy Size RFAME-DI RABE-DI Ours020406080100050100150200250300350400450Execution Time of Decrypt_or Algorithm/msAccess Policy Size RFAME-DI RABE-DI OursFast Revocable Attribute-Based Encryption with Data Integrity for Internet of Things

Figure 6: The computational consumption in Revoke()

Figure 7: The computational consumption in Decrypt𝑟𝑒()

Yongjiao Li et al.: Preprint submitted to Elsevier

Page 15 of 16

02040608010012014016018020022002004006008001000120014001600Execution Time of Revoke Algorithm/msAccess Policy Size RFAME-DI RABE-DI Ours0204060801001201401601802002200100200300400500600700800900Execution Time of Decryption_re Algorithm/msAccess Policy Size RFAME-DI RABE-DI OursFast Revocable Attribute-Based Encryption with Data Integrity for Internet of Things

Appendix

The correct decryption process (get 𝑚𝑠𝑔 from 𝑐𝑡4

and 𝑚𝑠𝑔′ from 𝑐𝑡5

) is

𝑒(𝑠𝑘1, 𝑐𝑡1) = 𝑒(𝑔𝛼

1 ⋅ 𝐻(|

| + 1)𝑟, 𝑔𝑠1

= 𝑒(𝑔1, 𝑔2)𝛼𝑠1𝑒(𝑔1, 𝑔2)𝛼𝑠′
𝑒(

2 ⋅ 𝑔
1𝑒(𝐻(|
𝑖 , 𝑐𝑡2,𝑗) =

(𝑠𝑘2,𝜋′(𝑖))𝛾 ′

∏



𝑠′
2 ) = 𝑒(𝑔𝛼
1

∏

1 , 𝑔𝑠1
2 )𝑒(𝐻(|
| + 1), 𝑔2)𝑟𝑠1𝑒(𝐻(|
𝑒(

∏

| + 1)𝑟, 𝑔𝑠1
2 )𝑒(𝑔𝛼
| + 1), 𝑔2)𝑟𝑠′

1,
(𝐻(𝜋′(𝑖))𝑟)𝛾 ′

𝑗′∈[𝜏′]

∏

𝑗′∈[𝜏′]

𝑖∈𝐼 ′,𝜌′(𝑖)=𝑗′

𝑖 , 𝑐𝑡2,𝑗 ⋅ 𝑑𝑡3,𝑗′ ⋅ 𝑑𝑡2,𝑗′ )

1 , 𝑔

𝑠′
1
2 )𝑒(𝐻(|



| + 1)𝑟, 𝑔

𝑠′
1
2 )

(10)

∏

𝑒(

𝑖∈𝐼 ′ (𝑐𝑡3,𝑖)𝛾 ′

𝑖 , 𝑠𝑘3) = 𝑒(

∏

(𝐻(𝜋′(𝑖))𝑟)𝛾 ′

𝑖 , 𝑔𝐰[𝑗]
2

⋅ 𝑔 ̃𝐰[ ̃𝑗]
2

⋅ 𝑔𝐰′[𝑗′]
2

)

(𝐻(𝜋′(𝑖))𝑟)𝛾 ′

𝑖 , 𝑔𝐰′[𝑗′]
2

⋅ 𝑔𝐰′[𝑗′]
2

)

(𝐻(𝜋′(𝑖))𝑟)𝛾 ′

𝑖 , 𝑔𝐰′[𝑗′]
2

)

(11)

(𝐻(𝜋′(𝑖))𝑟)𝛾 ′

𝑖 , 𝑔𝐰′[𝑗′]
2

)

(𝐻(𝜋′(𝑖)))𝛾′

𝑖 𝐰′[𝑗′], 𝑔𝑟
2)

(𝐻(𝜋′(𝑖)))𝛾′

𝑖 𝐰′[𝑗′], 𝑔𝑟
2)

𝑖∈𝐼 ′,𝜌′(𝑖)=𝑗′
∏

𝑖∈𝐼 ′,𝜌′(𝑖)=𝑗′
∏

𝑖∈𝐼 ′,𝜌′(𝑖)=𝑗′
∏

𝑒(

𝑒(

𝑒(

𝑖∈𝐼 ′,𝜌′(𝑖)=𝑗′
∏

𝑖∈𝐼 ′,𝜌′(𝑖)=𝑗′

∏

𝑖∈𝐼 ′,𝜌′(𝑖)=𝑗′
∏

=

=

=

∏

𝑗′∈[𝜏′]

∏

𝑗′∈[𝜏′]

∏

𝑗′∈[𝜏′]

⋅

∏

𝑗′∈[𝜏′]

𝑒(

∏

= 𝑒(

𝑗′∈[𝜏′]

⋅ 𝑒(

∏

𝑗′∈[𝜏′]

∏

= 𝑒(

𝑖∈𝐼 ′,𝜌′(𝑖)=𝑗′

𝑖∈𝐼 ′(𝐻(𝜋′(𝑖)))𝛾 ′
| + 1)𝑀 ′
𝑖 (𝑠′
1||𝑣′)⊤



∏

2) ⋅ 𝑒(

𝑖 𝐰′[𝜌′(𝑖)], 𝑔𝑟
1||𝑣′)⊤

⋅ 𝐻(𝜋′(𝑖))𝐰′[𝜌′(𝑖)])𝛾 ′

𝑖∈𝐼 ′ (𝐻(𝜋′(𝑖)))𝛾 ′
𝑖 , 𝑔𝑟
2)

𝑖 𝐰′[𝜌′(𝑖)], 𝑔𝑟
2),

⋅ 𝐻(𝜋′(𝑖))𝐰′[𝜌′(𝑖)])𝛾 ′
∏

𝑖

⋅ 𝐻(𝜋(𝑖))𝐰[𝜌(𝑖)])𝛾′
𝑖 ⋅

1||𝑣′)⊤

⋅ 𝐻(𝜋′(𝑖))𝐰′[𝜌′(𝑖)])𝛾 ′
𝑖 ⋅

𝑖∈(𝐼 ′−𝐼)
∏

(𝐻( ̃𝜋(𝑖))𝐰′[𝜌′(𝑖)])𝛾′

𝑖 , 𝑔𝑟
2)
| + 1)𝑀𝑖(𝑠1||𝑣)⊤



(𝐻(|

𝑖∈𝐼

)𝛾 ′

𝑖

(12)

= 𝑒(
∏

= 𝑒(
∏

⋅

⋅

∏

𝑖∈𝐼
∏

𝑖∈𝐼 ′ (𝑐𝑡3,𝑖 ⋅ 𝑑𝑡1 ⋅ 𝐻(|
𝑖 (𝑠′
| + 1)𝑀 ′

𝑖∈𝐼 ′ (𝐻(|
| + 1)𝑀𝑖(𝑠1||𝑣)⊤

(𝐻(|
𝑖 (𝑠′
| + 1)𝑀 ′

𝑖∈𝐼 ′ (𝐻(𝜋′(𝑖))𝐰′[𝜌′(𝑖)])𝛾 ′
𝑖 (𝑠′
𝑖 𝑀 ′
| + 1)
∑

𝑖∈𝐼 ′ (𝐻(|

𝑖∈𝐼′ 𝛾 ′



∑

𝑖∈𝐼 𝛾𝑖𝑀𝑖(𝑠1||𝑣)⊤

𝑖 , 𝑔𝑟
2)
1||𝑣′)⊤

= 𝑒(𝐻(|


⋅ 𝑒(𝐻(|

𝑖∈𝐼 ′ 𝐻(𝜋′(𝑖))𝛾′

𝑖 𝐰′[𝜌′(𝑖)], 𝑔𝑟
2)

𝑖∈𝐼 ′ 𝐻(𝜋′(𝑖))𝛾′

𝑖 𝐰′[𝜌′(𝑖)], 𝑔𝑟
2)

∏

, 𝑔𝑟

2) ⋅ 𝑒(
∏

, 𝑔𝑟

2) ⋅ 𝑒(
| + 1), 𝑔2)𝑠1𝑟


| + 1)
| + 1), 𝑔2)𝑠′

𝑖∈𝐼 ′ 𝐻(𝜋′(𝑖))𝛾 ′

1

= 𝑒(𝐻(|
∏
𝑖 𝐰′[𝜌′(𝑖)], 𝑔𝑟
2) ⋅ 𝑒(
⋅ 𝑒(
2)
⏟⏞⏞⏞⏞⏞⏞⏞⏞⏞⏞⏞⏞⏞⏞⏞⏞⏞⏞⏞⏞⏞⏞⏞⏞⏞⏞⏞⏞⏞⏞⏞⏞⏞⏞⏞⏞⏞⏞⏞⏞⏞⏞⏞⏞⏞⏞⏞⏞⏞⏟⏞⏞⏞⏞⏞⏞⏞⏞⏞⏞⏞⏞⏞⏞⏞⏞⏞⏞⏞⏞⏞⏞⏞⏞⏞⏞⏞⏞⏞⏞⏞⏞⏞⏞⏞⏞⏞⏞⏞⏞⏞⏞⏞⏞⏞⏞⏞⏞⏞⏟
(11)

𝑖∈𝐼 ′ 𝐻(𝜋′(𝑖))𝛾′

𝑟 ⋅ 𝑒(𝐻(|
𝑖 𝐰′[𝜌′(𝑖)], 𝑔𝑟

∏

.

Then computing (10) · (11) / (12) yields 𝑑 = 𝑒(𝑔1, 𝑔2)𝛼𝑠1𝑒(𝑔1, 𝑔2)𝛼𝑠′

𝑚𝑠𝑔 = 𝑐𝑡4∕𝑑 successfully. Similarly, we can obtain 𝑚𝑠𝑔′ = 𝑐𝑡5∕𝑑.

1 that we want. Hence, we can recover the message

Yongjiao Li et al.: Preprint submitted to Elsevier

Page 16 of 16
