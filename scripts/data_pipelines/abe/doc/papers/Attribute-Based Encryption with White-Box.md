# Attribute-Based Encryption with White-Box

Large Universe Ciphertext-Policy 
Attribute-Based Encryption with White-Box 
Traceability 

Jian%ng	  Ning	  
Shanghai	  Jiao	  Tong	  University,	  Shanghai,	  China	  

Joint	  work	  with	  Zhenfu	  Cao,	  Xiaolei	  Dong,	  Lifei	  Wei,	  and	  Xiaodong	  Lin	  

Accepted	  by	  the	  19th	  European	  Symposium	  on	  Research	  in	  Computer	  Security	  
(ESORICS)	  2014	  

	  
	  
	  
Outline	  

q 	  IntroducFon	  
q 	  Related	  Work	  
q 	  MoFvaFon	  
q 	  Our	  Results	  
q 	  Our	  construcFon	  
q 	  Extensions	  
q 	  Future	  Work	  

2	  

Introduc%on:	  What	  is	  CP-­‐ABE?	  

Ø  CP-­‐ABE	  is	  a	  tool	  for	  implemenFng	  ﬁne-­‐grained	  access	  

control	  over	  encrypted	  data,	  and	  is	  conceptually	  closer	  to	  
tradiFonal	  access	  control	  methods	  such	  as	  Role-­‐Based	  
Access	  Control.	  

Ø  A	  user	  is	  described	  by	  a	  set	  of	  descripFve	  aTributes,	  and	  a	  

corresponding	  private	  key	  is	  issued	  by	  an	  authority	  	  
according	  to	  the	  aTributes	  the	  user	  possess.	  

Ø  During	  encrypFon,	  an	  encryptor	  associates	  an	  access	  policy	  

over	  aTributes	  with	  the	  ciphertext.	  	  	  

Ø  A	  user	  will	  only	  be	  able	  to	  decrypt	  a	  ciphertext	  if	  that	  user’s	  
aTributes	  pass	  through	  the	  ciphertext’s	  access	  structure.	  

3	  

Introduc%on:	  What	  is	  CP-­‐ABE?	  

𝑃𝐾	  	  

𝑃​𝐾↓𝑆𝐽𝑇𝑈 ,  𝑃​
𝐾↓𝑇𝐻𝑈 ,  …
𝑃​𝐾↓𝐶𝑆 ,	  𝑃​𝐾↓𝐸𝐸 ,	  
…	  
𝑃​𝐾↓𝐴.𝑃. ,  𝑃​
𝐾↓𝑃ℎ𝐷 ,  …
𝑃​𝐾↓𝑀 ,      𝑃​𝐾↓𝐹 ,	  …	  
……	  
…..	  

𝐶=𝐸𝑛𝑐(𝑃𝐾,𝒫,𝑀)	  

M	  

AND	  

SJTU	  

OR	  

A.P.	  

PhD	  

𝒫=𝑆𝐽𝑇𝑈  𝐴𝑁𝐷  (𝐴.𝑃.  𝑂𝑅  
𝑃ℎ𝐷)	  

𝐴	  	  

𝑀𝑆𝐾	  	  

Univ.:	  SJTU,	  THU,	  …	  
Dept.:	  CS,	  EE,	  …	  	  
Type:	  Assi.	  Prof.,	  PhD	  Stud.,	  …	  
Gender:	  Male,	  Female	  
……	  
……	  

𝑆​𝐾↓​𝑆↓𝐴  	  

​𝑆↓𝐴 	  saFsﬁes	  
𝒫	  

​𝑆↓𝐴 ={𝑆𝐽𝑇𝑈,  
𝑃ℎ𝐷}	  

Storage	  Server	  
(Untrusted)	  

​𝑆↓𝐵 	  does	  not	  saFsfy	  𝒫	  

​𝑆↓𝐵 ={𝑇𝐻𝑈,  
𝑃ℎ𝐷}	  

𝑆​𝐾↓​𝑆↓𝐵  	  

4	  

Introduc%on:	  What	  is	  CP-­‐ABE?	  
-­‐-­‐	  Collusion-­‐resistant	  
If	  none	  of	  the	  users	  can	  decrypt	  a	  ciphertext	  individually,	  
they	  sFll	  can’t	  even	  if	  they	  work	  together.	  

AND	  

SJTU	  

OR	  

A.P.	  

PhD	  

𝒫=𝑆𝐽𝑇𝑈  𝐴𝑁𝐷  (𝐴.𝑃.  𝑂𝑅  
𝑃ℎ𝐷)	  

𝑆​𝐾↓​𝑆↓𝐵  	  

​𝑆↓𝐵 ={𝑇𝐻𝑈,  
𝑃ℎ𝐷}	  

𝑆​𝐾↓​𝑆↓𝑇  	  

​𝑆↓𝑇 ={𝑆𝐽𝑇𝑈,  
𝑃𝑟𝑜𝑓.}	  

5	  

Introduc%on:	  What	  is	  CP-­‐ABE?	  
-­‐-­‐	  Deﬁni%on	  

•  𝑆𝑒𝑡𝑢𝑝(1𝜆,𝑈)⟶𝑝𝑝,𝑚𝑠𝑘.	  
•  𝐸𝑛𝑐𝑟𝑦𝑝𝑡(1𝜆,𝑝𝑝,  𝒫,𝑚)⟶𝑐𝑡.	  𝒫  	  is	  implicitly	  included	  in	  𝑐𝑡.	  .	  
•  𝐾𝑒𝑦𝐺𝑒𝑛(1𝜆,𝑝𝑝,𝑚𝑠𝑘,  𝑆)⟶𝑆​𝐾↓𝑆 .	  
•  𝐷𝑒𝑐𝑟𝑦𝑝𝑡(1𝜆,𝑝𝑝,𝑆​𝐾↓𝑆 ,𝑐𝑡)⟶𝑚  𝑜𝑟⊥.	  If	  and	  only	  if	  𝑆	  saFsﬁes	  𝒫,	  𝑚	  can	  be	  
	  can	  be	  
,	  𝑚	  can	  be	  
	  saFsﬁes	  𝒫,	  𝑚	  can	  be	  

recovered.	  	  

6	  

Introduc%on:	  Why	  needs	  T-­‐LU-­‐CP-­‐ABE?	  
-­‐-­‐	  A	  Mo%va%ng	  Story	  
ü  Consider	  a	  commercial	  applicaFon	  such	  as	  a	  pay-­‐TV	  system	  

with	  huge	  number	  of	  users	  
v  Each	  user	  is	  labeled	  lots	  of	  related	  aTributes	  (which	  are	  deﬁned	  as	  

the	  TV	  channels	  that	  the	  user	  have	  ordered).	  	  

v  Those	  who	  have	  paid	  for	  the	  TV	  channels	  could	  saFsfy	  the	  access	  

policy	  to	  decrypt	  the	  ciphertext	  and	  enjoy	  the	  ordered	  TV	  channels.	  

ü  There	  appears	  two	  problems	  as	  following	  	  

v  If	  someone	  buys	  the	  decrypFon	  key	  from	  the	  Internet	  at	  a	  lower	  

cost,	  she/he	  could	  get	  access	  to	  the	  TV	  channels.	  Then	  who	  is	  selling	  
the	  decrypFon	  key?	  

v  As	  the	  TV	  channels	  expand,	  an	  increasing	  number	  of	  new	  aTributes	  

need	  to	  be	  added.	  If	  the	  number	  of	  the	  aTributes	  exceeds	  the	  bound	  
set	  during	  the	  iniFal	  deployment	  of	  the	  pay-­‐TV	  system,	  then	  the	  
enFre	  system	  has	  to	  be	  re-­‐deployed	  and	  possibly	  all	  its	  data	  have	  to	  
be	  re-­‐encrypted.	  

7	  

Introduc%on:	  Why	  needs	  T-­‐LU-­‐CP-­‐ABE?	  
-­‐-­‐	  Analysis	  

ü  Due	  to	  the	  nature	  of	  CP-­‐ABE,	  it	  is	  diﬃcult	  to	  ﬁnd	  out	  the	  

original	  key	  owner	  from	  an	  exposed	  key	  since	  the	  decrypFon	  
key	  is	  shared	  by	  mulFple	  users	  who	  have	  the	  same	  aTributes	  
v  It	  is	  necessary	  for	  the	  pay-­‐TV	  system	  to	  trace	  the	  malicious	  users	  who	  
traceability is required ! 

intenFonally	  leak	  the	  parFal	  or	  modiﬁed	  decrypFon	  keys.	  	  

ü  In	  previous	  CP-­‐ABE	  construcFons,	  the	  aTributes	  are	  ﬁxed	  at	  
system	  setup	  and	  the	  number	  of	  the	  aTributes	  are	  bounded	  
v  If	  the	  bound	  is	  not	  speciﬁed	  large	  enough,	  the	  aTributes	  may	  exhaust.	  
v  If	  the	  bound	  is	  speciﬁed	  too	  large,	  it	  will	  increase	  the	  storage	  and	  
large	  universe is 
communicaFon	  burden	  of	  the	  enFre	  system	  due	  to	  the	  corresponding	  
required ! 
increase	  of	  the	  public	  parameters'	  size.	  
v  Thus,	  it	  is	  necessary	  for	  the	  pay-­‐TV	  system	  to	  support	  ﬂexible	  number	  

of	  aTributes.	  	  

8	  

Related	  Work:	  Exis%ng	  ABE	  Schemes	  

ü  Sahai	  et	  al.	  [SW05]:	  introduce	  ABE,	  but	  only	  for	  “threshold	  

policies”.	  

ü  Goyal	  et	  al.	  [GPSW06]:	  the	  CP-­‐ABE	  noFon.	  
ü  Bethencourt	  	  et	  al.	  [BSW07]	  :	  The	  ﬁrst	  CP-­‐ABE	  scheme.	  	  
ü  …	  …	  
ü  Many	  advances	  have	  been	  made	  for	  ABE	  as	  the	  following	  

direcFons:	  	  
v  New	  proof	  techniques	  to	  obtain	  fully	  secure	  [LW10,OT10,LOSTW10,LW12];	  
v  Decentralizing	  trust	  by	  sepng	  mulFple	  authoriFes	  [Chase07,	  CC09,	  	  LW11];	  
v  Outsourcing	  computaFon	  [PRV12,	  GHW11];	  
v  …	  …	  	  

9	  

	  
	  
Related	  Work:	  Exis%ng	  LU-­‐CP-­‐ABE	  and	  T-­‐CP-­‐ABE	  	  

ü  ExisFng	  LU-­‐CP-­‐ABE	  direcFons:	  	  

v  Lewko	  and	  Waters	  [LW10a]:	  	  the	  ﬁrst	  large	  universe	  KP-­‐ABE	  construcFon	  

built	  on	  composite	  order	  groups	  

v  Lewko	  [Lewko12]	  :	  	  the	  ﬁrst	  large	  universe	  KP-­‐ABE	  construcFon	  built	  on	  

prime	  order	  groups	  

v  Rouselakis	  and	  Waters	  [RW13]:	  the	  ﬁrst	  large	  universe	  CP-­‐ABE	  

construcFon	  built	  on	  prime	  order	  groups	  	  

ü  ExisFng	  T-­‐CP-­‐ABE	  direcFons:	  	  

v  Li	  et	  al.	  [LRK09]:	  the	  ﬁrst	  noFon	  of	  accountable	  CP-­‐ABE	  to	  prevent	  illegal	  

key	  sharing	  among	  colluding	  users	  

v  Li	  et	  al.	  [LHCCX11]:	  mulF-­‐authority	  ciphertext-­‐policy	  (AND	  gates	  with	  

wildcard)	  ABE	  scheme	  with	  accountability	  

v  Liu	  et	  al.	  [LCW13a]:	  	  white-­‐box	  traceability	  CP-­‐ABE	  	  
v  Liu	  et	  al.	  [LCW13b]:	  	  black-­‐box	  traceability	  CP-­‐ABE	  	  

10	  

Mo%va%on	  

To	  solve	  the	  obstacles	  of	  CP-­‐ABE	  implementaFon	  in	  the	  
commercial	  applicaFons	  such	  as	  pay-­‐TV	  systems	  and	  social	  
networks:	  

Ø  To	  trace	  the	  malicious	  users	  who	  intenFonally	  leak	  their	  

decrypFon	  keys,	  to	  prevent	  (	  such	  as	  the	  pay-­‐TV	  
company)	  suﬀering	  from	  severe	  ﬁnancial	  loss	  

Ø  To	  realize	  large	  universe	  construcFon,	  i.e.,	  to	  support	  
ﬂexible	  number	  of	  aTributes	  (for	  such	  as	  the	  pay-­‐TV	  
company)	  

Ø  To	  achieve	  the	  storage	  for	  traceability	  being	  at	  a	  constant	  

level	  in	  the	  ideal	  case	  

11	  

	  
Our	  Results	  

We	  constructed	  a	  large	  universe	  CP-­‐ABE	  system	  which	  is	  white-­‐
box	  traceable	  on	  prime	  order	  bilinear	  groups	  .	  

Ø  We	  achieve	  the	  property	  of	  white-­‐box	  traceability	  in	  CP-­‐

ABE	  

Ø  We	  obtain	  the	  property	  of	  large	  universe	  in	  white-­‐box	  
The first practical CP-ABE system that supports :  

traceable	  CP-­‐ABE	  

Ø  We	  do	  not	  need	  to	  maintain	  an	  idenFty	  table	  for	  tracing	  

as	  used	  in	  related	  work	  

                     white-box traceability 
                            large universe 
                  constant storage for tracing 

Ø  The	  stored	  data	  for	  traceability	  need	  not	  be	  updated	  

when	  new	  users	  are	  added	  or	  malicious	  users	  are	  ejected,	  
more	  pracFcal	  for	  applicaFons	  

12	  

	  
Our	  Results	  

LRK09	  

LHCCX11	  

LCW13	  

RW13	  

Ours	  

Large	  Universe	  

Traceability	  

Constant	  Storage	  for	  
Tracing	  

Suppor%ng	  Any	  
Monotone	  Access	  
Structures	  

Constructed	  on	  Prime	  
Order	  Groups	  

Standard	  Model	  

13 

The	  rest	  of	  this	  presentaFon…	  

1.  Our	  construcFon	  

2.  Extensions	  

3.  Future	  Work	  

14	  

	  
Our	  T-­‐LU-­‐CP-­‐ABE	  System	  :	  Abstract	  

Ø  𝑆𝑒𝑡𝑢𝑝(1𝜆)→𝑝𝑝,𝑚𝑠𝑘.

no attributes are fixed ! 

𝑝𝑝:𝐺𝐷,𝑔,𝑢,ℎ,𝑤,𝑣,  ​𝑔↑𝛼 ,𝑒​(𝑔,𝑔)↑𝛼 ;  𝑚𝑠𝑘:𝛼,𝑎,​​𝑘↓1  	  ,​​𝑘↓2  
v  ​​𝑘↓1  	  ,​​𝑘↓2    are  keys  for  probabilistic  encryption  scheme  (𝐸𝑛𝑐,𝐷𝑒𝑐).  Also,  

initializes  an  instance  of  Shamir's  threshold  scheme.

Ø  𝐾𝑒𝑦𝐺𝑒𝑛(1𝜆,𝑝𝑝,𝑚𝑠𝑘,𝑖𝑑,𝑆=(​𝐴↓1 ,​𝐴↓2 ,…,​𝐴↓𝑘 ))→​𝑠𝑘↓𝑖𝑑,𝑆 =(𝐾,​𝐾↑′ ,𝐿,  ​𝐿↑′ ,  ​​{𝐾↓𝜏,1 ,​

𝐾↓𝜏,2 }↓𝜏∈[𝑘] ).
“secret sharing” layer 
𝐾=​𝑔↑𝛼/(𝑎+𝑐) ​𝑤↑𝑟 ,  ​𝐾↑′ =𝑐,​{​𝐾↓𝜏,2 =​(​𝑢↑​𝐴↓𝜏  ℎ)↑​𝑟↓𝜏  ​𝑣↑−(𝑎+𝑐)𝑟   }↓𝜏∈[𝑘] 
v  𝑥=​𝐸𝑛𝑐↓​​𝑘↓1   (𝑖𝑑),  𝑦=𝑓(𝑥),𝑐=​𝐸𝑛𝑐↓​​𝑘↓2   (𝑥||𝑦).

“attribute” layer 
Ø  𝐸𝑛𝑐𝑟𝑦𝑝𝑡(1𝜆,𝑝𝑝,  𝑚,(𝑀,𝜌))→𝑐𝑡=((𝑀,𝜌),𝐶,​𝐶↓0 ,​​𝐶↓0↑ ↑′ ,​​{𝐶↓𝑖,1 ,​𝐶↓𝑖,2 }↓𝑖∈[𝑙] ).
Boneh-Boyen-style 
hash function 

𝐶=𝑚⋅​(𝑒​(𝑔,𝑔)↑  𝛼 )↑𝑠 ,  ​{​𝐶↓𝑖,1 =​(​𝑤↑​𝜆↓𝑖  𝑣)↑​𝑡↓𝑖  ,​𝐶↓𝑖,2 =​(​𝑢↑𝜌(𝑖) ℎ)↑​−𝑡↓𝑖  ,​𝐶↓𝑖,3 =​
𝑔↑​𝑡↓𝑖  }↓𝑖∈[𝑙] .
v  Exponents  ​𝑡↓1 ,  ​𝑡↓2 ,…,​𝑡↓𝑙 ∈​𝑍↓𝑝   are  chosen  randomly.  

“bind” two layers 

15	  

Our	  T-­‐LU-­‐CP-­‐ABE	  System	  :	  Abstract	  

Ø  𝐷𝑒𝑐𝑟𝑦𝑝𝑡(1𝜆,𝑝𝑝,​𝑠𝑘↓𝑖𝑑,𝑆 ,𝑐𝑡)→𝑚.

𝐶  /​𝑒(𝐾,​𝐶↓0↑​𝐾↑′  ​𝐶↓0↑′ )/∏𝑖∈𝐼↑▒​(𝑒(​𝐿↑​𝐾↑′  ​𝐿↑′ ,​𝐶↓𝑖,1 )  𝑒(​𝐾↓𝜏,1 ,​𝐶↓𝑖,2 )𝑒(​𝐾↓𝜏,2 ,​
𝐶↓𝑖,3 ))↑​𝑤↓𝑖    =𝑚.

v  Constants  {​𝑤↓𝑖 }  satisfy  ∑𝑖∈𝐼↑▒​𝑤↓𝑖 ​𝑀↓𝑖 =(1,0,…,0) .  

Ø  𝑇𝑟𝑎𝑐𝑒(𝑝𝑝,​𝐼𝑁𝑆↓(​𝑡 ,​𝑛 ) ,𝑚𝑠𝑘,𝑠𝑘)→𝑖𝑑  𝑜𝑟  ⊥.

v  Test  whether  s𝑘  is	  well-­‐formed.	  
v  (1)  extracts	  (​𝑥↑∗ ,​𝑦↑∗ )  from  𝑥||𝑦=​𝐷𝑒𝑐↓​​𝑘↓2   (​𝐾↑′ )  .

                (2)  if  (​𝑥↑∗ ,​𝑦↑∗ )∈{(​𝑥↓1 ,​𝑦↓1 ),…,(​𝑥↓​𝑡 −1 ,​𝑦↓​𝑡 −1 )}  ,  compute	  ​𝐷𝑒𝑐↓​​𝑘↓1   (​𝑥↑∗ )  
to  get  𝑖𝑑.  
                              Otherwise,	  go	  to	  (3).	  	  
                (3)  recover	  the	  secret	  ​𝑎↓0  ↑∗ of  ​𝐼𝑁𝑆↓(​𝑡 ,​𝑛 )   by	  interpolaFng	  with	  {(​𝑥↓1 ,​𝑦↓1 ),…,(​
𝑥↓​𝑡 −1 ,​𝑦↓​𝑡 −1 )}  

                              and  (​𝑥↑∗ =𝑥,​𝑦↑∗ =𝑦).	  If	  ​𝑎↓0  ↑∗ =𝑓(0),	  compute	  ​𝐷𝑒𝑐↓​​𝑘↓1   (​𝑥↑∗ )  to  get  𝑖𝑑.	  	  
	  	  	  	  	  	  	  	  	  	  	  	  	  	  Otherwise,	  the	  algorithm	  outputs	  ⊥.	  	  

fully white-box 
traceability ! 

16	  



Conclusion	  

We	  constructed	  a	  T-­‐LU-­‐CP-­‐ABE	  system,	  where	  

Ø  Could	  trace	  the	  malicious	  users	  leaking	  the	  parFal	  or	  modiﬁed	  

decrypFon	  keys	  to	  others	  for	  proﬁts.	  

Ø  The	  aTributes'	  size	  is	  unbounded	  and	  the	  public	  parameters'	  size	  does	  

not	  grow	  linearly	  with	  the	  number	  of	  aTributes.	  

Ø  OpFmize	  the	  system	  in	  tracing	  the	  malicious	  users	  to	  cut	  down	  the	  

storage	  cost	  for	  traceability	  and	  to	  make	  the	  system	  eﬃcient	  in	  the	  user	  
revocaFon.	  

17	  

Extensions	  

Ø  Transform	  from	  One-­‐Use	  T-­‐LU-­‐CP-­‐ABE	  to	  

MulF-­‐Use	  T-­‐LU-­‐CP-­‐ABE:	  
ü  Extend	  our	  new	  T-­‐LU-­‐CP-­‐ABE	  system	  to	  a	  mulF-­‐use	  
system	  using	  the	  encoding	  technique	  in	  [LOSTW10].	  

Ø  Revocable	  T-­‐LU-­‐CP-­‐ABE	  :	  

ü  Extend	  our	  new	  T-­‐LU-­‐CP-­‐ABE	  system	  to	  a	  revocable	  

system	  using	  ciphertext	  delegaFon	  and	  piecewise	  key	  
generaFon	  introduced	  	  in	  [SSW12].	  

18	  

Future	  Work	  

Ø  To	  obtain	  a	  large	  universe	  CP-­‐ABE	  system	  
which	  supporFng	  black-­‐box	  traceability:	  
u  the	  malicious	  users	  leak	  their	  decrypFon	  devices	  instead	  

of	  decrypFon	  keys.	  	  

u  the	  malicious	  users	  could	  hide	  the	  decrypFon	  algorithm	  

by	  tweaking	  it,	  as	  well	  as	  the	  decrypFon	  keys.	  

Ø  T-­‐LU-­‐CP-­‐ABE	  System	  with	  public	  auditors:	  
u  to	  judge	  whether	  a	  user	  is	  in	  fact	  innocent	  or	  not.	  
u  the	  suspected	  user	  does	  not	  trust	  the	  system	  and	  the	  
system	  needs	  to	  provide	  some	  evidence	  persuasive	  
enough	  to	  prove	  that	  the	  suspected	  user	  is	  guilty.	  

19	  

References	  

• 

• 

• 

• 

• 

• 

[SW05]	  Sahai,	  A.,	  Waters,	  B.:	  Fuzzy	  idenFty-­‐based	  encrypFon.	  
EUROCRYPT	  2005.	  	  
[GPSW06]	  Goyal,	  V.,	  Pandey,	  O.,	  Sahai,	  A.,	  Waters,	  B.:	  ATribute-­‐based	  
encrypFon	  for	  ﬁnegrained	  access	  control	  of	  encrypted	  data.	  ACM	  CCS	  
2006.	  
[BSW07]	  Bethencourt,	  J.,	  Sahai,	  A.,	  Waters,	  B.:	  Ciphertext-­‐policy	  
aTribute-­‐based	  encrypFon.	  IEEE	  Symposium	  on	  Security	  and	  Privacy,	  	  
2007	  
[LW10]:	  Allison	  Lewko	  and	  Brent	  Waters.	  New	  techniques	  for	  dual	  system	  
encrypFon	  and	  fully	  secure	  hibe	  with	  short	  ciphertexts.	  In	  Theory	  of	  
Cryptography,	  pages	  455-­‐479.	  Springer,	  2010.	  
[OT10]:	  Tatsuaki	  Okamoto	  and	  Katsuyuki	  Takashima.	  Fully	  secure	  
funcFonal	  encrypFon	  with	  general	  relaFons	  from	  the	  decisional	  linear	  
assumpFon.	  In	  Advances	  in	  Cryptology-­‐CRYPTO	  2010,	  pages	  191-­‐208.	  
Springer,	  2010.	  
[LOSTW10]:	  Allison	  Lewko,	  Tatsuaki	  Okamoto,	  Amit	  Sahai,	  Katsuyuki	  
Takashima,	  and	  Brent	  Waters.	  Fully	  secure	  funcFonal	  encrypFon:	  
ATribute-­‐based	  encrypFon	  and	  (hierarchical)	  inner	  product	  encrypFon.	  In	  
20	  
Advances	  in	  Cryptology-­‐EUROCRYPT	  2010,	  pages	  62-­‐91.	  Springer,	  2010.	  

Reference	  

• 

• 

• 

• 

• 

[LW12]:	  Allison	  Lewko	  and	  Brent	  Waters.	  New	  proof	  methods	  for	  
aTribute-­‐based	  encrypFon:	  Achieving	  full	  security	  through	  selecFve	  
techniques.	  In	  Advances	  in	  Cryptology-­‐CRYPTO	  2012,	  pages	  180-­‐198.	  
Springer,	  2012.	  
[Chase07]	  Melissa	  Chase.	  MulF-­‐authority	  aTribute	  based	  encrypFon.	  In	  
Theory	  of	  Cryptography,	  pages	  515-­‐534.	  Springer,	  2007.	  
[CC09]:	  Melissa	  Chase	  and	  Sherman	  SM	  Chow.	  Improving	  privacy	  and	  
security	  in	  mulF-­‐authority	  aTribute-­‐based	  encrypFon.	  In	  Proceedings	  of	  
the	  16th	  ACM	  conference	  on	  Computer	  and	  communicaFons	  security,	  
pages	  121-­‐130.	  ACM,	  2009.	  
[LW11]:	  Allison	  Lewko	  and	  Brent	  Waters.	  Decentralizing	  aTribute-­‐based	  
encrypFon.	  In	  Advances	  in	  Cryptology-­‐EUROCRYPT	  2011,	  pages	  568-­‐588.	  
Springer,	  2011.	  
[PRV12]:	  Bryan	  Parno,	  Mariana	  Raykova,	  and	  Vinod	  Vaikuntanathan.	  How	  
to	  delegate	  and	  verify	  in	  public:	  Veriﬁable	  computaFon	  from	  aTribute-­‐
based	  encrypFon.	  In	  Theory	  of	  Cryptography,	  pages	  422-­‐439.	  Springer,	  
2012.	  

21	  

Reference	  

• 

• 

• 

• 

• 

[GHW11]:	  MaThew	  Green,	  Susan	  Hohenberger,	  and	  Brent	  Waters.	  
Outsourcing	  the	  decrypFon	  of	  abe	  ciphertexts.	  In	  USENIX	  Security	  
Symposium,	  page	  3,	  2011.	  
[LW10a]:	  Allison	  Lewko	  and	  Brent	  Waters.	  Unbounded	  hibe	  and	  aTribute-­‐
based	  encrypFon.	  In	  Advances	  in	  Cryptology-­‐EUROCRYPT	  2011,	  pages	  
547-­‐567.	  Springer,	  2011.	  
[Lewko12]:	  Allison	  Lewko.	  Tools	  for	  simulaFng	  features	  of	  composite	  
order	  bilinear	  groups	  in	  the	  prime	  order	  sepng.	  In	  Advances	  in	  
Cryptology{EUROCRYPT	  2012,	  pages	  318-­‐335.	  Springer,	  2012.	  
[RW13]:	  Yannis	  Rouselakis	  and	  Brent	  Waters.	  PracFcal	  construcFons	  and	  
new	  proof	  methods	  for	  large	  universe	  aTribute-­‐based	  encrypFon.	  In	  
Proceedings	  of	  the	  2013	  ACM	  SIGSAC	  conference	  on	  Computer	  &	  
communicaFons	  security,	  pages	  463-­‐474.	  ACM,	  2013.	  
[LRK09]:	  Jin	  Li,	  Kui	  Ren,	  and	  Kwangjo	  Kim.	  A2be:	  Accountable	  aTribute-­‐
based	  encrypFon	  for	  abuse	  free	  access	  control.	  IACR	  Cryptology	  ePrint	  
Archive,	  2009:118,	  2009.	  

22	  

Reference	  

• 

• 

• 

• 

[LHCCX11]:	  Jin	  Li,	  Qiong	  Huang,	  Xiaofeng	  Chen,	  Sherman	  SM	  Chow,	  
Duncan	  S	  Wong,	  and	  Dongqing	  Xie.	  MulF-­‐authority	  ciphertext-­‐policy	  
aTribute-­‐based	  encrypFon	  with	  accountability.	  In	  Proceedings	  of	  the	  6th	  
ACM	  Symposium	  on	  InformaFon,	  Computer	  and	  CommunicaFons	  
Security,	  pages	  386-­‐390.	  ACM,	  2011.	  
[LCW13a]:	  Zhen	  Liu,	  Zhenfu	  Cao,	  and	  Duncan	  S.	  Wong.	  White-­‐box	  
traceable	  ciphertext-­‐policy	  aTribute-­‐based	  encrypFon	  supporFng	  any	  
monotone	  access	  structures.	  IEEE	  TransacFons	  on	  InformaFon	  Forensics	  
and	  Security,	  8(1):76-­‐88,	  2013.	  
[LCW13b]:	  Zhen	  Liu,	  Zhenfu	  Cao,	  and	  Duncan	  S	  Wong.	  Blackbox	  traceable	  
cp-­‐abe:	  how	  to	  catch	  people	  leaking	  their	  keys	  by	  selling	  decrypFon	  
devices	  on	  ebay.	  In	  Proceedings	  of	  the	  2013	  ACM	  SIGSAC	  conference	  on	  
Computer	  &	  communicaFons	  security,	  pages	  475-­‐486.	  ACM,	  2013.	  
[SSW12]:	  Amit	  Sahai,	  Hakan	  Seyalioglu,	  and	  Brent	  Waters.	  Dynamic	  
credenFals	  and	  ciphertext	  delegaFon	  for	  aTribute-­‐based	  encrypFon.	  In	  
Advances	  in	  Cryptology-­‐CRYPTO	  2012,	  pages	  199-­‐217.	  Springer,	  2012.	  

23	  

Thanks.	  

Q&A	  

24
