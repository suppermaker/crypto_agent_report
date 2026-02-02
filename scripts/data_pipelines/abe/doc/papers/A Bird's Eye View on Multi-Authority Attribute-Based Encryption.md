# A Bird's Eye View on Multi-Authority Attribute-Based Encryption

A Bird’s Eye View on Multi-Authority Attribute-Based Encryption

Greg Alpár1,2

Leon Botros2

Antonio de la Piedra3 Marloes Venema4

1Open University of the Netherlands, Heerlen, the Netherlands

2Radboud University, Nijmegen, the Netherlands

3Kudelski Security Research Team, Cheseaux-sur-Lausanne, Switzerland

4University of Wuppertal, Wuppertal, Germany

27 September 2023
NIST Workshop on Multi-party Threshold Schemes (MPTS) 2023

Marloes Venema

A Bird’s Eye View on MA-ABE

NIST-MPTS 2023

1 / 19

Most ABE schemes employ a single authority

Multi-authority variants exist

These have different levels of security, flexibility and availability

Motivation

Attribute-based encryption (ABE) is a versatile primitive that has been considered
extensively to securely manage access to data

Various use cases, e.g., cloud-based settings

Marloes Venema

A Bird’s Eye View on MA-ABE

NIST-MPTS 2023

2 / 19

Motivation

Attribute-based encryption (ABE) is a versatile primitive that has been considered
extensively to securely manage access to data

Various use cases, e.g., cloud-based settings

Most ABE schemes employ a single authority

Multi-authority variants exist

These have different levels of security, flexibility and availability

Marloes Venema

A Bird’s Eye View on MA-ABE

NIST-MPTS 2023

2 / 19

High-level overview

1

Introduction to ABE

2 Multi-authority ABE

3 Discussion

4 Conclusion

Marloes Venema

A Bird’s Eye View on MA-ABE

NIST-MPTS 2023

3 / 19

High-level overview

1

Introduction to ABE

2 Multi-authority ABE

3 Discussion

4 Conclusion

Marloes Venema

A Bird’s Eye View on MA-ABE

NIST-MPTS 2023

4 / 19

Secret keys Bob:

doctor

Johns Hopkins Hospital

Master

public key MPK

Policy: “doctor” ∨ “nurse”

Ciphertext-policy attribute-based encryption (CP-ABE)

Setup:

Master key pair:
MPK,MSK

Bob

Cloud

BP

KGA

Alice

Marloes Venema

A Bird’s Eye View on MA-ABE

NIST-MPTS 2023

5 / 19

Secret keys Bob:

doctor

Johns Hopkins Hospital

Master

public key MPK

Policy: “doctor” ∨ “nurse”

Ciphertext-policy attribute-based encryption (CP-ABE)

Key generation:

doctor
Johns Hopkins Hospital

Master key pair:
MPK,MSK

Bob

Cloud

BP

KGA

Alice

Marloes Venema

A Bird’s Eye View on MA-ABE

NIST-MPTS 2023

5 / 19

Master

public key MPK

Policy: “doctor” ∨ “nurse”

Ciphertext-policy attribute-based encryption (CP-ABE)

Key generation:

Secret keys Bob:

doctor
Johns Hopkins Hospital

Master key pair:
MPK,MSK

Bob

Cloud

BP

KGA

Alice

Marloes Venema

A Bird’s Eye View on MA-ABE

NIST-MPTS 2023

5 / 19

Policy: “doctor” ∨ “nurse”

Ciphertext-policy attribute-based encryption (CP-ABE)

Encryption:

Secret keys Bob:

doctor
Johns Hopkins Hospital

Master key pair:
MPK,MSK

Bob

Cloud

BP

KGA

Master
public key MPK

Alice

Marloes Venema

A Bird’s Eye View on MA-ABE

NIST-MPTS 2023

5 / 19

Master

public key MPK

Ciphertext-policy attribute-based encryption (CP-ABE)

Encryption:

Secret keys Bob:

doctor
Johns Hopkins Hospital

Master key pair:
MPK,MSK

BP

KGA

Bob

Cloud

CT=EncMPK(A,M)

Alice

Policy: “doctor” ∨ “nurse”

Marloes Venema

A Bird’s Eye View on MA-ABE

NIST-MPTS 2023

5 / 19

Master

public key MPK

Ciphertext-policy attribute-based encryption (CP-ABE)

Secret keys Bob:

doctor
Johns Hopkins Hospital

Master key pair:
MPK,MSK

Bob

Cloud

CT

BP

KGA

Alice

Marloes Venema

A Bird’s Eye View on MA-ABE

NIST-MPTS 2023

5 / 19

Policy: “doctor” ∨ “nurse”

Master

public key MPK

Ciphertext-policy attribute-based encryption (CP-ABE)

Decryption:

Secret keys Bob:

doctor
Johns Hopkins Hospital

Master key pair:
MPK,MSK

Bob

Bob can decrypt

Cloud

CT

BP

KGA

Alice

Policy: “doctor” ∨ “nurse”

Marloes Venema

A Bird’s Eye View on MA-ABE

NIST-MPTS 2023

5 / 19

The European Telecommunications Standards Institute (ETSI) considers several use cases

for ABE, e.g., Cloud, IoT

Portunus

[LVV+23]

More recently, Cloudflare has presented an updated version of their Geo Key Manager:

Enforcing access control with CP-ABE

By its functionality, ABE implements access control

Popular in settings in which data has to be stored on untrusted platforms

Marloes Venema

A Bird’s Eye View on MA-ABE

NIST-MPTS 2023

6 / 19

Enforcing access control with CP-ABE

By its functionality, ABE implements access control

Popular in settings in which data has to be stored on untrusted platforms

The European Telecommunications Standards Institute (ETSI) considers several use cases
for ABE, e.g., Cloud, IoT

More recently, Cloudflare has presented an updated version of their Geo Key Manager:
Portunus

[LVV+23]

Marloes Venema

A Bird’s Eye View on MA-ABE

NIST-MPTS 2023

6 / 19

High-level overview

1

Introduction to ABE

2 Multi-authority ABE

3 Discussion

4 Conclusion

Marloes Venema

A Bird’s Eye View on MA-ABE

NIST-MPTS 2023

7 / 19

In multi-authority ABE, the role of the authority is shared among multiple authorities

Depending on the scheme, this may improve ABE in terms of

▶ confidentiality

▶ availability

▶ independence (i.e., different authorities may manage different sets of attributes)

Multi-authority ABE

Most ABE schemes employ a single authority to generate keys

This authority is a single point of failure in terms of confidentiality and availability

Marloes Venema

A Bird’s Eye View on MA-ABE

NIST-MPTS 2023

8 / 19

Multi-authority ABE

Most ABE schemes employ a single authority to generate keys

This authority is a single point of failure in terms of confidentiality and availability

In multi-authority ABE, the role of the authority is shared among multiple authorities
Depending on the scheme, this may improve ABE in terms of

▶ confidentiality
▶ availability
▶ independence (i.e., different authorities may manage different sets of attributes)

Marloes Venema

A Bird’s Eye View on MA-ABE

NIST-MPTS 2023

8 / 19

Assume that the user’s attribute set is the same at each authority

Even with this restriction, achieving security may not be trivial [Cha07, CC09, LW11]

It is static; not flexible to authorities joining or leaving

First attempt: “simply” thresholdizing the master keys

Master key pair:
MPK,MSK

BP

BP

BP

KGA 1

KGA 2

KGA 3

Marloes Venema

A Bird’s Eye View on MA-ABE

NIST-MPTS 2023

9 / 19

First attempt: “simply” thresholdizing the master keys

Master key pair:
MPK,MSK

BP

BP

BP

KGA 1

KGA 2

KGA 3

Assume that the user’s attribute set is the same at each authority

Even with this restriction, achieving security may not be trivial [Cha07, CC09, LW11]

It is static; not flexible to authorities joining or leaving

Marloes Venema

A Bird’s Eye View on MA-ABE

NIST-MPTS 2023

9 / 19

Less dependent: authorities can manage different sets of attributes

More dynamic and resilient: authorities can join or leave the system

▶ without impacting all ciphertexts

▶ no need to reissue all keys

More flexible support for various access structures

Encrypting user can choose which authorities to trust

Decentralized ABE is very useful for settings with multiple trust domains. For instance, add

insurance companies and research institutes to the medical setting.

Decentralized ABE

Many efforts around decentralized ABE [LW11, OT13, RW15, DKW21, Ven23, AG23]

Marloes Venema

A Bird’s Eye View on MA-ABE

NIST-MPTS 2023

10 / 19

Decentralized ABE is very useful for settings with multiple trust domains. For instance, add

insurance companies and research institutes to the medical setting.

Decentralized ABE

Many efforts around decentralized ABE [LW11, OT13, RW15, DKW21, Ven23, AG23]

Less dependent: authorities can manage different sets of attributes
More dynamic and resilient: authorities can join or leave the system

▶ without impacting all ciphertexts
▶ no need to reissue all keys

More flexible support for various access structures

Encrypting user can choose which authorities to trust

Marloes Venema

A Bird’s Eye View on MA-ABE

NIST-MPTS 2023

10 / 19

Decentralized ABE

Many efforts around decentralized ABE [LW11, OT13, RW15, DKW21, Ven23, AG23]

Less dependent: authorities can manage different sets of attributes
More dynamic and resilient: authorities can join or leave the system

▶ without impacting all ciphertexts
▶ no need to reissue all keys

More flexible support for various access structures

Encrypting user can choose which authorities to trust

Decentralized ABE is very useful for settings with multiple trust domains. For instance, add
insurance companies and research institutes to the medical setting.

Marloes Venema

A Bird’s Eye View on MA-ABE

NIST-MPTS 2023

10 / 19

Example of decentralized ABE

Master key pair:
MPK2,MSK2

Master key pair:
MPK1,MSK1

Master key pair:
MPK3,MSK3

BP

BP

BP

KGA
hospital

KGA
insurance
company

KGA
research
institute

Policy: (“doctor” ∧ “Mayo Clinic”) ∨ (“Risk analyst” ∧ “Researcher”)

Cloud

CT

Marloes Venema

A Bird’s Eye View on MA-ABE

NIST-MPTS 2023

11 / 19

Yet, decentralized ABE seems to imply thresholdized ABE

▶ fix the thresholdization upon setup

▶ master keys of the authorities are of similar forms

Question: could thresholdized ABE, which seems strictly weaker, have any advantages?

Decentralized versus thresholdized ABE

Decentralized ABE can be considered structurally different from thresholdized ABE

Thresholdization is applied in the ciphertext by the encrypting user

e.g., decrypting user may need keys from two out of the five following authorities

Marloes Venema

A Bird’s Eye View on MA-ABE

NIST-MPTS 2023

12 / 19

Decentralized versus thresholdized ABE

Decentralized ABE can be considered structurally different from thresholdized ABE

Thresholdization is applied in the ciphertext by the encrypting user

e.g., decrypting user may need keys from two out of the five following authorities
Yet, decentralized ABE seems to imply thresholdized ABE

▶ fix the thresholdization upon setup
▶ master keys of the authorities are of similar forms

Question: could thresholdized ABE, which seems strictly weaker, have any advantages?

Marloes Venema

A Bird’s Eye View on MA-ABE

NIST-MPTS 2023

12 / 19

Answer: difficult to say

▶ Difficult to compare: few thresholdized schemes exist that are not broken [VA21]

▶ In most cases, thresholdizing seems to incur some non-trivial overhead

▶ For decentralized ABE, mostly the encryption efficiency is impacted

▶ But recent advances are catching up: [AG23]

Efficiency of multi-authority ABE

Compared to single-authority ABE, multi-authority ABE is less efficient

(Disclaimer: the remarks on this slide are mostly applicable to pairing-based and not
lattice-based schemes)

Question: may we be able to devise thresholdized ABE that is more efficient than
decentralized ABE?

Marloes Venema

A Bird’s Eye View on MA-ABE

NIST-MPTS 2023

13 / 19

Efficiency of multi-authority ABE

Compared to single-authority ABE, multi-authority ABE is less efficient

(Disclaimer: the remarks on this slide are mostly applicable to pairing-based and not
lattice-based schemes)

Question: may we be able to devise thresholdized ABE that is more efficient than
decentralized ABE?
Answer: difficult to say

▶ Difficult to compare: few thresholdized schemes exist that are not broken [VA21]
▶ In most cases, thresholdizing seems to incur some non-trivial overhead
▶ For decentralized ABE, mostly the encryption efficiency is impacted
▶ But recent advances are catching up: [AG23]

Marloes Venema

A Bird’s Eye View on MA-ABE

NIST-MPTS 2023

13 / 19

High-level overview

1

Introduction to ABE

2 Multi-authority ABE

3 Discussion

4 Conclusion

Marloes Venema

A Bird’s Eye View on MA-ABE

NIST-MPTS 2023

14 / 19

Discussion

More research is needed

to see how far we can take decentralized ABE

to devise (constructions and security models for) thresholdized ABE

compare the efficiency of suitable candidates in both categories

The call for MPTS can help to boost interest in these different types of multi-authority ABE.

Marloes Venema

A Bird’s Eye View on MA-ABE

NIST-MPTS 2023

15 / 19

High-level overview

1

Introduction to ABE

2 Multi-authority ABE

3 Discussion

4 Conclusion

Marloes Venema

A Bird’s Eye View on MA-ABE

NIST-MPTS 2023

16 / 19

In this talk, we considered two flavors: thresholdized and decentralized ABE

Decentralized ABE seems to outperform thresholdized ABE in flexibility and availability

Thresholdized ABE may be more efficient

Much room for more research

Conclusion

ABE is a useful primitive to enforce access control cryptographically

Most schemes employ a single authority

Multi-authority variants exist that share key generation duties among multiple authorities

Marloes Venema

A Bird’s Eye View on MA-ABE

NIST-MPTS 2023

17 / 19

Conclusion

ABE is a useful primitive to enforce access control cryptographically

Most schemes employ a single authority

Multi-authority variants exist that share key generation duties among multiple authorities

In this talk, we considered two flavors: thresholdized and decentralized ABE

Decentralized ABE seems to outperform thresholdized ABE in flexibility and availability

Thresholdized ABE may be more efficient

Much room for more research

Marloes Venema

A Bird’s Eye View on MA-ABE

NIST-MPTS 2023

17 / 19

References I

[AG23]

[CC09]

M. Ambrona and R. Gay.
Multi-authority ABE for non-monotonic access structures.
In A. Boldyreva and V. Kolesnikov, editors, PKC, volume 13941 of LNCS, pages 306–335. Springer, 2023.

M. Chase and S. S. M. Chow.
Improving privacy and security in multi-authority attribute-based encryption.
In E. Al-Shaer, S. Jha, and A. D. Keromytis, editors, CCS, pages 121–130. ACM, 2009.

[Cha07] M. Chase.

Multi-authority attribute-based encryption.
In S. P. Vadhan, editor, TCC, volume 4392 of LNCS, pages 515–534. Springer, 2007.

[DKW21] P. Datta, I. Komargodski, and B. Waters.

Decentralized multi-authority abe for nc1 from computational-bdh.
Cryptology ePrint Archive, Report 2021/1325, 2021.

[LVV+23] W. Ladd, T. Verma, M. Venema, A. Faz-Hérnandez, B. McMillion, A. Wildani, and N. Sullivan.

[LW11]

[OT13]

Portunus: Re-imagining access control in distributed systems.
In USENIX ATC, pages 35–52, 2023.

A. Lewko and B. Waters.
Decentralizing attribute-based encryption.
In EUROCRYPT, pages 568–588. Springer, 2011.

T. Okamoto and K. Takashima.
Decentralized attribute-based signatures.
In K. Kurosawa and G. Hanaoka, editors, PKC, volume 7778 of LNCS, pages 125–142. Springer, 2013.

Marloes Venema

A Bird’s Eye View on MA-ABE

NIST-MPTS 2023

18 / 19

References II

[RW15]

[VA21]

Y. Rouselakis and B. Waters.
Efficient statically-secure large-universe multi-authority attribute-based encryption.
In R. Böhme and T. Okamoto, editors, FC, volume 8975 of LNCS, pages 315–332. Springer, 2015.

M. Venema and G. Alpár.
A bunch of broken schemes: A simple yet powerful linear approach to analyzing security of attribute-based encryption.
In K. G. Paterson, editor, CT-RSA, volume 12704 of LNCS, pages 100–125. Springer, 2021.

[Ven23] M. Venema.

A practical compiler for attribute-based encryption: New decentralized constructions and more.
In M. Rosulek, editor, CT-RSA, volume 13871 of LNCS, pages 132–159. Springer, 2023.

Marloes Venema

A Bird’s Eye View on MA-ABE

NIST-MPTS 2023

19 / 19
