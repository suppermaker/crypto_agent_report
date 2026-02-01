# 基于OLH的效用优化本地差分隐私机制*

贺星宇1，朱友文1,2,3，张跃1

1. 南京航空航天大学 计算机科学与技术学院, 南京 211106  
2. 桂林电子科技大学 广西密码学与信息安全重点实验室, 桂林 541004  
3. 广西师范大学广西多源信息挖掘与安全重点实验室, 桂林 541004

通信作者：朱友文，E-mail:zhuyw@nuaa.edu.cn

摘要：效用优化本地差分隐私模型能够在保证隐私的前提下提高估计结果准确度。但现有的效用优化本地差分隐私协议存在着数据效用低或通信代价大的问题。本文针对现有效用优化本地差分隐私协议难以兼顾低通信代价和高数据效用的不足，基于OLH（optimized local hashing）协议提出了符合效用优化本地差分隐私模型的uOLH（utility-optimized OLH）协议。该协议在原始数据定义域很大时，同时具有低通信代价和高数据效用的特点，兼顾uRR（utility-optimized randomized response）和uRAP（utility-optimized randomized aggregatable privacy-preserving ordinal response）二者优势。本文进一步考虑了用户的个性化隐私保护需求，构造了优化加权组合机制DWC（data weighted combination），在此基础上提出了个性化效用优化本地差分隐私协议uOLH-DWC。允许用户自由选择隐私级别，并能够提升估计结果的准确度，可输出多个隐私级别下的频率估计结果。在真实和模拟数据集上的实验结果表明，uOLH协议可以同时具有低通信代价与高数据效用，且uOLH-DWC协议可令用户自由选择隐私预算，并提升了各个隐私级别下估计结果的准确度。

关键词：本地差分隐私；效用优化；通信代价；个性化

中图分类号：TP309.7 文献标识码：A DOI: 10.13868/j.cnki.jcr.000551

中文引用格式：贺星宇，朱友文，张跃．基于OLH的效用优化本地差分隐私机制[J].密码学报，2022，9(5):820-833. [DOI: 10.13868/j.cnki.jcr.000551]

英文引用格式: HEXY, ZHU Y W, ZHANG Y. Utility-optimized local differential privacy mechanisms based on OLH[J]. Journal of Cryptologic Research, 2022, 9(5): 820-833. [DOI: 10.13868/j.cnki.jcr.000551]

# Utility-optimized Local Differential Privacy Mechanisms Based on OLH

HE Xing-Yu $^{1}$ , ZHU You-Wen $^{1,2,3}$ , ZHANG Yue $^{1}$

3. Guangxi Key Lab of Multi-source Information Mining and Security, Guangxi Normal University, Guilin 541004, China

Corresponding author: ZHU You-Wen, E-mail: zhuyw@nuaa.edu.cn

Abstract: ULDP (utility-optimized local differential privacy) model can improve the accuracy of estimation results on the premise of ensuring privacy. However, the existing ULDP protocols suffer from low data utility or high communication cost. To overcome the disadvantages of uRR (utility-optimized randomized response) and uRAP (utility-optimized randomized aggregatable privacy-preserving ordinal response), based on the OLH (optimized local hashing) protocol, this paper proposes a uOLH (utility-optimized OLH) protocol in ULDP model. When the original data has a large domain, the uOLH protocol has a low communication cost similar to uRR and high data utility similar to uRAP. This paper further considers privacy protection of users' data, and constructs an optimized weighted combination mechanism DWC (data weighted combination). Based on the DWC mechanism, a personalized ULDP protocol uOLH-DWC is designed which allows users to freely choose their privacy budget. The uOLH-DWC can generate frequency estimation results with the smallest error and output frequency estimation results of multiple privacy levels to satisfy data users with different levels of credibility. Experimental results on real and simulated data sets show that the proposed uOLH achieves both low communication cost and high data utility. The proposed uOLH-DWC allows users to freely choose their privacy budget and improves the data utility of the estimated results at each privacy level.

Key words: local differential privacy; utility-optimized; communication cost; personalized

# 1 引言

近年来，随着信息技术和机器学习的普及应用，人们的各种信息（如行为、喜好等）被各个公司、组织或团体收集，相关研究人员不断探寻数据的深层规律和内在价值。数据可以帮助我们对当前世界产生更加清晰的认识，做出更加合理的决策，对商业公司、研究机构和政府部门是极为重要的资源。然而，这些信息中包含大量用户有意或无意泄漏的个人隐私，这些隐私很容易随着数据的收集、发布、使用而泄漏。这些隐私泄漏风险不仅损害用户的利益，也会降低用户共享数据的意图，因此应用于数据收集过程中的隐私保护技术已成为学术界亟待解决的问题。

当前，隐私保护技术包括安全多方计算[1]、同态加密[2]、数据匿名[3]和差分隐私机制[4,5]等.差分隐私(differential privacy, DP)能够对隐私保护效果和执行效率取得较好的平衡，已逐渐成为学术界研究的热点方向.本地差分隐私(local differential privacy, LDP)[6]是差分隐私的重要分支，它去除了传统差分隐私中对可信第三方的需求，增强了模型的实用性．目前，LDP模型在工业界得到了广泛应用[7,8]，比如谷歌、苹果、华为、阿里等公司已将本地差分隐私技术应用于Chrome、iOS、华为终端云和DataTrust等产品.GRR（generalized randomized response)[9]和SUE（symmetric unary encoding)[10]是目前常用的两种本地差分隐私协议，但当原始数据定义域很大时它们都有一些不足：GRR协议的数据效用将急剧下降而SUE协议的通信代价将急剧上升．在这种情况下，OLH（optimized local hashing)[10]协议在拥有较高估计结果数据效用时拥有很低的通信代价，是原始数据取值范围很大时的最优协议之一.

本地差分隐私模型中，所有数据都以相同方式进行扰动，很容易造成一部分数据保护力度不足，或是另一部分数据受到过度保护，从而降低数据效用。因此Murakami等人提出了效用优化本地差分隐私(utility-optimized local differential privacy, ULDP)模型[11]，这是本地差分隐私模型的一个变型，根据原始数据的敏感程度采用不同的扰动策略，可以在保证敏感数据隐私安全的情况下提升数据效用。但现有的ULDP协议仅仅基于GRR和SUE这两个协议提出了uRR（utility-optimized randomized response）协议和uRAP（utility-optimized randomized aggregatable privacy-preserving ordinal response）协议。与GRR和SUE相似，当原始数据定义域很大时uRR的数据效用很低；uRAP的效用较高，但通信代价

很大.

针对原始数据定义域很大时现有的ULDP协议无法兼顾通信代价和数据效用这一不足，本文基于OLH协议提出了符合ULDP模型的uOLH（utility-optimized OLH）协议，该协议在原始数据定义域很大时可以同时具有低通信代价以及高数据效用。这是本文的第一项工作。

之后，对用户的个性化隐私保护需求进行考虑。对于不同的用户，即使他们拥有相同的原始数据，他们对隐私保护力度也会具有不同的需求。例如在统计疾病情况时，一名即将比赛的运动员显然更不想让别人得知自己得过骨折。

但目前关于个性化差分隐私的工作都有着各自的使用限制。现有的部分个性化差分隐私协议应用在位置隐私保护模型中[12,13]，难以迁移至频率估计协议。Gedik等人设计的具有  $k$  -匿名性的个性化协议[14]和马苏杭等人设计的应用于高维数据发布的个性化协议[15]均依赖于中心服务器实现个性化隐私，因此用户无法自由选择隐私级别。Wang等人提出的基于布隆过滤器的协议[16]和Chen提出的私有空间数据聚合协议[17]只能输出单一结果，难以服务于不同可信度的数据使用者。Nie等人提出一种用户可自由选择隐私预算的模型[18]，但该模型只包含一元编码协议，面对原始数据定义域很大的数据时通信开销难以承受。

针对用户的个性化隐私保护需求，本文基于uOLH协议提出了一种用户可以自由选择隐私级别，控制自己的隐私保护力度，并可为多种可信度的数据使用者服务的协议uOLH-DWC（utility-optimized OLH with data weighted combination）。该协议中的DWC机制可对不同隐私级别估计值进行优化组合，最小化估计频率误差。这是本文的第二项工作。

本文的主要贡献如下：

(1) 本文基于OLH协议提出了符合ULDP模型的uOLH协议，证明了uOLH协议满足ULDP模型，并计算了频率估计结果的理论方差。该协议在原始数据定义域很大时可同时具有低通信代价和高数据效用。  
(2) 本文考虑了用户的个性化隐私保护需求，设计了不同隐私级别估计值的优化组合机制 DWC. 将其与 uOLH 协议相结合，提出了 uOLH-DWC 协议. 该协议在保证用户可以自由选择隐私预算的前提下可将多个隐私级别的估计结果加权组合，最小化估计结果误差，可输出多个隐私级别的频率估计结果.  
(3) 本文在真实数据集与合成数据集上分别进行了实验，从实验角度验证了当原始数据定义域很大时，uOLH 协议拥有与 uRR 协议相似的低通信代价和与 uRAP 协议相似的高数据效用；uOLH-DWC 协议在不同隐私级别下均可以提高频率估计的数据效用.

本文结构如下：第2节介绍一些基础概念并给出uOLH协议的模型定义；第3节给出uOLH协议的具体内容，对该协议的性质进行了理论证明；第4节中考虑了用户不同的个性化隐私需求，基于uOLH协议提出了uOLH-DWS协议；第5节中在真实数据集和模拟数据集上进行了实验，验证了上述方案的有效性；第6节为总结和展望.

# 2 基础概念与模型定义

# 2.1 符号描述

本文中的符号描述可见表1.

# 2.2 预备知识

# 2.2.1 本地差分隐私

在本地差分隐私模型中，用户在本地对自己的原始数据进行扰动，并将扰动数据上传至服务器。服务器对扰动数据进行统计分析，估计出所有原始数据的频率分布结果。在上述过程中原始数据不会脱离用户的控制范围，仅存在于用户本地，因此避免了原始数据流经信道和服务器时所产生的隐私风险。本地差分隐私的形式化定义如下：

Table 1 Notations  
表 1 符号描述  

<table><tr><td>符号</td><td>说明</td><td>符号</td><td>说明</td></tr><tr><td>ε</td><td>隐私预算</td><td>n</td><td>用户数量</td></tr><tr><td>XS</td><td>敏感数据集合</td><td>d</td><td>原始数据集合维度</td></tr><tr><td>XN</td><td>非敏感数据集合</td><td>h</td><td>隐私级别数量</td></tr><tr><td>YP</td><td>保护数据集合</td><td>c(i)</td><td>真实频率</td></tr><tr><td>YI</td><td>可逆数据集合</td><td>ˆ(c(i))</td><td>估计频率</td></tr><tr><td>H</td><td>哈希函数集合</td><td>ˆ(c(i))</td><td>DWC机制的频率估计结果</td></tr></table>

定义1（ $\epsilon$ -LDP[6]）给定  $\epsilon > 0$ 。对于输入域为  $X$ 、输出域为  $Y$  的数据扰动算法  $f: X \to Y$ ，该数据扰动算法  $f$  满足  $\epsilon$ -LDP 定义当且仅当对于任意输入  $x_1, x_2 \in X$  得到任意输出  $y \in Y$  的概率满足式(1)：

$$
\Pr [ f (x _ {1}) = y ] \leq e ^ {\epsilon} \Pr [ f (x _ {2}) = y ] \tag {1}
$$

可以看出，本地差分隐私对任意两个不同输入值的输出结果相似性进行了约束，这一限制使得具有任意背景知识的攻击者都很难从输出结果推断出原始数据，极大地保护了用户的隐私安全。定义中的  $\epsilon$  被称作隐私预算，这个值具体地表明了隐私保护力度大小。随着隐私预算的增长，隐私保护力度增强，但从扰动数据估计出的频率分布效用会降低。在实际使用中要兼顾隐私保护力度和数据效用，选择适当的隐私预算。

# 2.2.2 效用优化本地差分隐私

在本地差分隐私模型中，所有的数据都是以相同的方式进行扰动的，这忽视了数据之间的敏感性差异。例如在调查学生考试作弊情况时，“曾作弊”这一回答比“未曾作弊”更为敏感；在调查用户所患疾病时，“艾滋”、“癌症”这些回答比“感冒”更为敏感。如果对这些数据都以相同的方式进行保护，很容易使得对敏感数据的保护力度过低，产生额外隐私风险；或对非敏感数据过度保护，降低最终估计结果数据效用。

为解决上述问题，ULDP这一模型被提出.在ULDP模型中，数据的处理流程与LDP一致，但在数据扰动过程中有差异．原始数据集合被划分为敏感数据  $X_{S}$  和非敏感数据  $X_{N}$  两部分，扰动结果集合被划分为保护数据  $Y_{P}$  和可逆数据  $Y_{I}$  两部分.ULDP的形式化定义如下：

定义2  $((X_S,Y_P,\epsilon)$  -ULDP[11]）给定  $X_{S}\in X$  ，  $Y_{P}\in Y$  ，  $\epsilon >0$  .对于输入域为  $X$  ，输出域为  $Y$  的数据扰动算法  $f:X\to Y$  ，该数据扰动算法  $f$  满足  $(X_S,Y_P,\epsilon)$  -ULDP定义当且仅当满足以下两条性质：

(1) 对于任意  $y \in Y_I$ ，有且仅有一个  $x \in X_N$  满足式 (2):

$$
\Pr [ f (x) = y ] > 0 \tag {2}
$$

且对于任意  $x^{\prime}\neq x$  ，均满足式(3)：

$$
\Pr [ f \left(x ^ {\prime}\right) = y ] = 0 \tag {3}
$$

(2) 对于任意  $x_{1}, x_{2} \in X$ , 任意  $y \in Y_{P}$ , 均满足式 (4):

$$
\Pr [ f (x _ {1}) = y ] \leq e ^ {\epsilon} \Pr [ f (x _ {2}) = y ] \tag {4}
$$

# 2.3 模型定义

该协议系统模型可见图1，协议中参与方有三方：用户、服务器和数据使用者。有  $n$  个用户，每人持有一个原始数据。原始数据集合记为  $X$ ，该集合维度大小为  $d$ ，原始数据集合被划分为敏感数据集合  $X_{S}$  和非敏感数据集合  $X_{N}$  两部分，二者不相交，即  $d = |X_{S}| + |X_{N}|$ 。每个用户根据自身情况和行为特征，选择一个隐私级别，根据对应的隐私预算在本地将自己的原始数据编码并扰动，将扰动结果发送至服务器。服

务器对所有用户的扰动数据聚合并进行统计分析，估计出所有原始数据的频率分布结果。之后，服务器将这些频率估计结果发送至对应的数据使用者。

在第4节中，本文对此模型进行扩展，使其可满足用户的个性化隐私保护需求，允许用户在发布的隐私级别中任意挑选，自行决定隐私保护力度.

![](images/618c5a45502c26abf82984b548eac2c6877015421ef994b2cafd90d2a0b3386a.jpg)  
图1系统模型  
Figure 1 System model

# 2.4 敌手模型

本文在“半诚实模型”（又称诚实且好奇模型、被动攻击者模型）下进行协议的构造。该模型假定所有参与者都会遵守协议约束，按照协议步骤执行，但参与者会根据自身获取的信息尽可能地推断隐私数据。用户会将自己的真实数据编码扰动并提交，不会上传伪造的数据；收集者（服务器）会严格遵循协议步骤对数据进行处理，但会尝试从获取的扰动数据中推断用户的隐私信息；数据使用者不会将获得的估计结果分发给其他角色，不会与服务器共谋。我们对攻击者的背景知识不做限制，可以认为攻击者掌握了关于数据的任意范围背景知识。

# 2.5 效用评估

本文将采用均方误差 (mean square error, MSE) 对协议和实验的效用进行评估. 均方误差的形式化定义如式(5):

$$
\operatorname {M S E} (\hat {c}) = E \left[ \sum_ {i = 1} ^ {d} (c (i) - \hat {c} (i)) ^ {2} \right] \tag {5}
$$

其中  $c(i)$  代表真实频率，  $\hat{c} (i)$  代表估计频率

在进行理论分析时，上文中的  $\mathrm{MSE}(\hat{c})$  很难得到一个确切值，因此通常如式(6)所示使用  $\operatorname{Var}(\hat{c}(i))$  计算均方误差.

$$
\operatorname {M S E} (\hat {c}) = \sum_ {i = 1} ^ {d} \operatorname {V a r} (\hat {c} (i)) \tag {6}
$$

# 3 基于OLH的效用优化本地差分隐私机制

# 3.1 方案内容

使用本地哈希机制的 LDP 协议目前主要有两种：BLH (binary local hashing) 和 OLH (optimized local hashing)，它们之间的区别在于哈希函数的值域大小。BLH 中哈希结果只会为 0 或 1，这虽然极大降低了通信代价，但将原始数据哈希至 1 个比特这一步骤一方面产生了大量哈希碰撞，另一方面造成了很多信息损失，使得最终统计结果的数据效用严重降低。针对这一点，有研究者提出了 OLH 协议，在该协议中扩大了哈希函数的输出范围，使其可输出  $g$  个值，并证明了当  $g = e^{\epsilon} + 1$  时，该协议可以取得数据效用最优的估计结果。在本小节中我们基于 OLH 协议，提出一种符合 ULDP 模型的 uOLH 协议。

设置一个哈希函数集合  $\mathbb{H}$ , 该集合里的所有哈希函数定义域均为  $d$ . 当输入值为敏感数据时被散列至  $g$  个值; 当输入值为非敏感数据时, 哈希函数直接输出原始值, 即不对输入值做任何操作, 直接保留非敏感数据. 函数集合  $\mathbb{H}$  中的函数数量以  $|\mathbb{H}|$  表示.

不失一般性, 假定非敏感数据不会为  $\{1,2,\dots ,g\}$  中的任意一个数, 即  $X_{N}\cap \{1,2,\dots ,g\} = \emptyset$  敏感数据的哈希结果记为  $y_{p} = \{1,2,\dots ,g\}$ , 非敏感数据的哈希结果记为  $y_{i} = X_{N}$ . 此协议中保护数据集合

$Y_{P}$  为  $\{< H, y > |H \in \mathbb{H}, y \in y_{p}\}$ , 可逆数据集合  $Y_{I}$  为  $\{< H, y > |H \in \mathbb{H}, y \in y_{i}\}$ . 若用户在扰动步骤生成的结果  $b'$  分别属于  $y_{p}$  或  $y_{i}$ , 则代表他们向服务器发送的扰动数据  $< H, b' >$  分别属于保护数据集合  $Y_{P}$  或可逆数据集合  $Y_{I}$ .

uOLH 方案共分为 3 个步骤: 编码、扰动、聚合. 各步骤的详细内容如下:

# 步骤一 编码

假定有  $n$  个用户，用户手中的原始数据记为  $x$  ，为了减少后续的通信代价，采用哈希函数对其进行编码.用户从  $\mathbb{H}$  中随机选择一个函数  $H$  对  $x$  进行哈希操作，得到编码结果  $b$  ，即  $b = H(x)$  .根据上述对哈希函数的设置，可以看出当  $x$  为敏感数据时，它将被编码为  $\{1,2,\dots ,g\}$  中的一个数据；当  $x$  为非敏感数据时，它的编码结果为它本身.

# 步骤二 扰动

用户将自己的原始数据编码后，在本地利用随机扰动机制对其进行扰动，扰动结果记为  $b'$ 。根据用户原始数据的敏感度差异，需要选用不同的扰动方式对其进行处理。

如果用户的原始数据  $x$  为敏感数据，扰动方式如式(7)：

$$
\Pr \left[ b ^ {\prime} = i \right] = \left\{ \begin{array}{l l} \frac {e ^ {\epsilon}}{e ^ {\epsilon} + g - 1} = \frac {1}{2}, & i = b \\ \frac {1}{e ^ {\epsilon} + g - 1} = \frac {1}{2 e ^ {\epsilon}}, & i \in y _ {p} \backslash \{b \} \\ 0, & \text {其 他} \end{array} \right. \tag {7}
$$

如果用户的原始数据  $x$  为非敏感数据，扰动方式如式(8)：

$$
\Pr \left[ b ^ {\prime} = i \right] = \left\{ \begin{array}{l l} \frac {1}{e ^ {\epsilon} + g - 1} = \frac {1}{2 e ^ {\epsilon}}, & i \in y _ {p} \\ \frac {e ^ {\epsilon} - 1}{e ^ {\epsilon} + g - 1} = \frac {e ^ {\epsilon} - 1}{2 e ^ {\epsilon}}, & i = b \\ 0, & \text {其 他} \end{array} \right. \tag {8}
$$

可以看出, 当  $x$  为敏感数据时, 它的编码结果有  $\frac{1}{2}$  的概率保持本身, 有  $\frac{1}{2e^{\epsilon}}$  的概率发生偏转. 当  $x$  为非敏感数据时, 它的编码结果有  $\frac{e^{\epsilon} - 1}{2e^{\epsilon}}$  的概率保持本身, 有  $\frac{1}{2e^{\epsilon}}$  的概率映射到某一个保护数据中. 完成扰动后, 用户需要将所选的哈希函数和扰动数据发送给服务器, 即  $< H, b' >$ .

为表述清晰, 将上文出现的  $\frac{e^{\epsilon}}{e^{\epsilon} + g - 1}$  记为  $p$ ,  $\frac{1}{e^{\epsilon} + g - 1}$  记为  $q$ ,  $\frac{e^{\epsilon} - 1}{e^{\epsilon} + g - 1}$  记为  $z$ .

# 步骤三 聚合

在这一阶段服务器收集并聚合用户发送的扰动数据，聚合后的集合记为  $G$  ，根据用户数量可知  $G$  中共有  $n$  条数据．之后对扰动数据进行统计分析，估计出每个原始数据的频率．首先要介绍两个在频率估计时的辅助函数．第一个辅助函数是  $\mathbb{B}(x,y)$  函数，它的第一个参数是原始数据  $x$  ，第二个参数是扰动数据  $y$  （该扰动数据的格式是  $\langle H,b^{\prime} > \rangle$  ．它的作用是判断某个扰动数据是否和某个原始数据之间存在关联．函数具体内容可见式(9)：

$$
\mathbb {B} (x, y) = \left\{ \begin{array}{l l} 0, & H (x) \neq b ^ {\prime} \\ 1, & H (x) = b ^ {\prime} \end{array} \right. \tag {9}
$$

第二个辅助函数是  $\mathbb{B}_{Y_I}(y)$  函数，它的参数是扰动数据  $y$ 。它的作用是判断某个扰动数据是否是可逆数据。函数具体内容可见式(10)：

$$
\mathbb {B} _ {Y _ {I}} (y) = \left\{ \begin{array}{l l} 1, & y \in Y _ {I} \\ 0, & y \notin Y _ {I} \end{array} \right. \tag {10}
$$

如果原始数据  $x$  是敏感数据，根据式(11)对其进行频率估计：

$$
\hat {c} (x) = \frac {\sum_ {y \in G} \mathbb {B} (x , y) - \frac {n}{g} + \left(\frac {1}{g} - q\right) \frac {\sum_ {y \in G} \mathbb {B} _ {Y _ {I}} (y)}{z}}{n \left(p - \frac {1}{g}\right)} = \frac {\sum_ {y \in G} \mathbb {B} (x , y) - \frac {n}{e ^ {\epsilon} + 1} + \frac {\sum_ {y \in G} \mathbb {B} _ {Y _ {I}} (y)}{e ^ {\epsilon} + 1}}{\frac {n \left(e ^ {\epsilon} - 1\right)}{2 \left(e ^ {\epsilon} + 1\right)}} \tag {11}
$$

如果原始数据  $x$  是非敏感数据，根据式(12)对其进行频率估计：

$$
\hat {c} (x) = \frac {\sum_ {y \in G} \mathbb {B} (x , y)}{n z} = \frac {2 e ^ {\epsilon}}{n \left(e ^ {\epsilon} - 1\right)} \sum_ {y \in G} \mathbb {B} (x, y) \tag {12}
$$

# 3.2 理论分析

本小节将给出uOLH的一些相关性质，并进行理论证明．本文在定理和证明过程中将保留  $g$  ，使得这些性质便于推广.

定理1 uOLH的扰动过程符合ULDP模型

证明：对于任意  $y = < H, b' > \in Y_I$ ，从扰动过程可知有且仅有一个原始数据  $x = b'$  可以编码扰动至该可逆数据，概率为  $\frac{1}{\text{田}} \frac{2e^{\epsilon}}{e^{\epsilon} - 1}$ ，因此满足ULDP定义中式(2)、式(3)所规定的第一条性质.

对于任意  $x_{1}, x_{2} \in X_{S}$ , 若要输出相同结果, 该结果只能属于保护数据  $Y_{P}$ , 最终输出相同结果的概率满足式 (13):

$$
\frac {\Pr \left[ f \left(x _ {1}\right) = y \right]}{\Pr \left[ f \left(x _ {2}\right) = y \right]} \leq \frac {\frac {1}{\left| \mathbb {H} \right|} \frac {e ^ {\epsilon}}{e ^ {\epsilon} + g - 1}}{\frac {1}{\left| \mathbb {H} \right|} \frac {1}{e ^ {\epsilon} + g - 1}} = e ^ {\epsilon} \tag {13}
$$

对于任意  $x_{1}\in X_{S},x_{2}\in X_{N}$  ，若要输出相同结果  $e^{\epsilon}$  ，该结果只能属于保护数据  $Y_{P}$  ，最终输出相同结果的概率满足式(14):

$$
\frac {\Pr \left[ f \left(x _ {1}\right) = y \right]}{\Pr \left[ f \left(x _ {2}\right) = y \right]} \leq \frac {\frac {1}{| \mathbb {H} |} \frac {e ^ {\epsilon}}{e ^ {\epsilon} + g - 1}}{\frac {1}{| \mathbb {H} |} \frac {1}{e ^ {\epsilon} + g - 1}} = e ^ {\epsilon} \tag {14}
$$

对于任意  $x_{1}, x_{2} \in X_{N}$ , 若要输出相同结果, 该结果只能属于保护数据  $Y_{P}$ , 最终输出相同结果的概率满足式 (15):

$$
\frac {\Pr [ f (x _ {1}) = y ]}{\Pr [ f (x _ {2}) = y ]} \leq \frac {\frac {1}{e ^ {\epsilon} + g - 1}}{\frac {1}{e ^ {\epsilon} + g - 1}} = 1 \tag {15}
$$

因此满足ULDP定义中式(4)所规定的第二条性质

综上所述，uOLH的扰动过程符合ULDP模型，uOLH为ULDP协议.

定理2 uOLH协议的通信代价为  $O(\log |\mathbb{H}| + \log (g + |X_N|))$

证明：在uOLH协议中用户向服务器发送的扰动数据为  $< H, b' >$  ，该数据分为两部分．第一部分 $H$  是用户选用的哈希函数，可以通过事先约定的方法将每一个哈希函数映射至1到  $|\mathbb{H}|$  中的一个数，这一部分的通信代价为  $O(\log |\mathbb{H}|)$  .第二部分  $b^{\prime}$  是用户经过编码扰动后得到的扰动数据，这部分的通信代价为 $O(\log (g + |X_N|))$  .综上，整体的通信代价为  $(\log |\mathbb{H}| + \log (g + |X_N|))$  □

由uRR协议和uRAP协议的定义可知，它们的通信代价分别是  $O(\log (|X_S| + |X_N|))$  和  $O(|X_S| + |X_N|)$ 。可以看出当原始数据定义域很大时，uOLH和uRR的通信代价接近，而uRAP的通信代价显著大于其余两个协议。在5.2.1节中会对各协议的通信代价进行实验对比。

定理3 uOLH频率估计得到的结果为无偏估计

证明：对于原始数据  $x$  ，它的真实频率记为  $c(x)$  .非敏感数据的真实频率总和记为  $c(X_N)$

若  $x$  为敏感数据，由扰动过程可知：

$$
E \left[ \sum_ {y \in G} \mathbb {B} (x, y) \right] = n c (x) p + n c \left(X _ {N}\right) q + n \left(1 - c (x) - c \left(X _ {N}\right)\right) \frac {1}{g} \tag {16}
$$

$$
E \left[ \sum_ {y \in G} \mathbb {B} _ {Y _ {I}} (y) \right] = n c \left(X _ {N}\right) z \tag {17}
$$

结合式(16)、式(17)，可知它的频率估计步骤满足式(18)：

$$
E [ \hat {c} (x) ] = \frac {E [ \sum_ {y \in G} \mathbb {B} (x , y) ] - \frac {n}{g} + \frac {\frac {1}{g} - q}{z} E [ \sum_ {y \in G} \mathbb {B} Y _ {I} (y) ]}{n \left(p - \frac {1}{g}\right)} = c (x) \tag {18}
$$

若  $x$  为非敏感数据，由扰动过程可知：

$$
E \left[ \sum_ {y \in G} \mathbb {B} (x, y) \right] = n c (x) z \tag {19}
$$

结合式(19)，可知它的频率估计步骤满足式(20)：

$$
E [ \hat {c} (x) ] = \frac {1}{n z} E \left[ \sum_ {y \in G} \mathbb {B} (x, y) \right] = c (x) \tag {20}
$$

综上所述，对于任意原始数据  $x$  ，  $\operatorname {E}[\hat{c} (x)] = c(x)$

定理4在uOLH协议中，估计频率  $\hat{c} (x)$  的方差如式(21）所示：

$$
\operatorname {V a r} [ \hat {c} (x) ] = \left\{ \begin{array}{l l} \frac {(p - \frac {1}{g}) (1 - p - \frac {1}{g})}{n (p - \frac {1}{g}) ^ {2}} c (x) + \frac {(q - \frac {1}{g}) (1 - q - \frac {1}{g})}{n (p - \frac {1}{g}) ^ {2}} c \left(X _ {N}\right) + \frac {\frac {1}{g} (1 - \frac {1}{g})}{n (p - \frac {1}{g}) ^ {2}}, & x \in X _ {S} \\ \frac {1 - z}{n z} c \left(X _ {N}\right), & x \in X _ {N} \end{array} \right. \tag {21}
$$

证明：若原始数据  $x$  为敏感数据，则  $\hat{c} (x)$  的方差计算过程如式(22)所示.

$$
\begin{array}{l} \operatorname {V a r} [ \hat {c} (x) ] = \frac {n c (x) p (1 - p) + n (1 - c (x) - c \left(X _ {N}\right)) \frac {1}{g} \left(1 - \frac {1}{g}\right) + n c \left(X _ {N}\right) q (1 - q)}{n ^ {2} \left(p - \frac {1}{g}\right) ^ {2}} \tag {22} \\ = \frac {(p - \frac {1}{g}) (1 - p - \frac {1}{g})}{n (p - \frac {1}{g}) ^ {2}} c (x) + \frac {(q - \frac {1}{g}) (1 - q - \frac {1}{g})}{n (p - \frac {1}{g}) ^ {2}} c (X _ {N}) + \frac {\frac {1}{g} (1 - \frac {1}{g})}{n (p - \frac {1}{g}) ^ {2}} c (X _ {N}). \\ \end{array}
$$

若原始数据  $x$  为非敏感数据，则  $\hat{e} (x)$  的方差计算过程如式(23）所示：

$$
\operatorname {V a r} [ \hat {c} (x) ] = \frac {\operatorname {V a r} [ \sum_ {y \in G} \mathbb {B} (x , y) ]}{n ^ {2} z ^ {2}} = \frac {n c (x) z (1 - z)}{n ^ {2} z ^ {2}} = \frac {1 - z}{n z} c (x) \tag {23}
$$

![](images/c15ccec5da7cbf1b69bb653ecef8ba2906b97cc3aedb95bbd4af439e0a271dd8.jpg)

# 4 个性化的uOLH协议

本节将考虑协议的个性化问题. 基于 uOLH, 我们提出了允许用户自由选择隐私预算的 uOLH-DWC 协议, 并对估计结果进行优化. 下面是进行了个性化扩展的模型定义.

# 4.1 模型定义

服务器在事前将原始数据集合  $X$  划分为敏感数据集合  $X_{S}$  和非敏感数据集合  $X_{N}$  两部分；设置  $h$  个隐私级别，每个隐私级别对应一个隐私预算.

有  $h$  个隐私级别, 每个隐私级别对应着一个隐私预算, 例如隐私级别  $t$  对应着隐私预算  $\epsilon^t$ . 随着隐私级别增加, 隐私预算也会变大. 对于任意两个隐私级别  $i, j (i < j)$ ,  $\epsilon^i$  必定小于  $\epsilon^j$ . 原始数据的划分和隐私级别的设置对所有用户公开. 隐私级别示意图可见图2.

![](images/b1146c16e0baefc455b9a56d502755e1a3a5764125713f36b42525548cf1d4fa.jpg)  
图2隐私级别  
Figure 2 Privacy level

有  $n$  个用户, 每人持有一个原始数据. 用户自由选择一个隐私级别, 根据对应的隐私预算将自己的原始数据编码并扰动, 之后将扰动数据  $< H, b' >$  和自己选择的隐私级别一起发送给服务器.

数据使用者根据自身可信程度，也被分配一个隐私级别。这是为了对数据使用者的访问范围作出限制，若其隐私级别为  $t$ ，则只能获取到隐私级别1到  $t$  的扰动数据生成的频率估计结果。

服务器按照隐私级别将所有的用户扰动数据聚合，同一隐私级别下的数据聚合至一个集合中。之后在每个集合下独立地进行频率估计，得到  $h$  个频率估计结果。服务器通过数据加权组合机制 (DWC) 将这些频率结果加权组合，为每个隐私级别生成一个频率估计结果，并将这些频率估计结果发送至对应的数据使用者。

# 4.2 DWC机制

不同隐私级别下的数据隐私预算不同，因此很难一起进行频率估计，只能在每个隐私级别下单独进行频率估计。从隐私预算的设置可以看出，随着隐私级别的扩大，该级别对应的频率估计结果会更加精确，这也与数据使用者隐私级别的设计思路相吻合，隐私级别越高的数据使用者可以获取更精确的估计结果。对于一个隐私级别为  $t$  的数据使用者，他可以获得  $t$  个频率估计结果，为了取得更高的数据效用他必然会选择隐私级别  $t$  对应的频率估计结果。

但在这种情况一个隐私级别  $t$  的数据使用者只使用了隐私级别  $t$  下的扰动数据，前  $t - 1$  个隐私级别中的数据没有被利用，这浪费了很大一部分数据，也会降低数据使用者得到的数据效用.

因此本文提出数据加权组合（data weighted combination, DWC）机制，利用隐私级别为1至  $t - 1$  的扰动数据提高最终的数据效用.

为了尽可能多地利用这些数据, 我们将这  $t$  个频率分布结果进行加权组合, 得到最终的频率分布结果.

$$
\widetilde {c} _ {t} (x) = \sum_ {i = 1} ^ {t} \omega_ {i} \hat {c} _ {i} (x) \tag {24}
$$

式(24)中  $\omega_{i}$  为权重，DWC的目标是找到合适的权重，使得  $\widetilde{c}_t(x)$  的MSE最小.

引理1加权组合得到的最终频率分布结果  $\widetilde{c}_t(x)$  是真实频率  $c(x)$  的无偏估计.

证明：已知每个隐私级别下得到的频率估计结果  $\hat{c}_i(x)$  都是真实频率  $c(x)$  的无偏估计，即 $E[\hat{c}_i(x)] = c(x)$  因此  $\widetilde{c}_t(x)$  满足式(25):

$$
E \left[ \tilde {c} _ {t} (x) \right] = \sum_ {i = 1} ^ {t} \omega_ {i} E \left[ \hat {c} _ {i} (x) \right] = c (x) \tag {25}
$$

![](images/7e8ce814bc9ea5ae4c80b4ff02e87e59f00dc139efc28413ceecef2303b82600.jpg)

引理2加权组合得到的最终频率分布结果  $\widetilde{c}_t(x)$  的MSE为  $\sum_{j = 1}^{t}\omega_{j}^{2}V_{j}$  ，其中  $V_{j} = \frac{(p_{j} - \frac{1}{g_{j}})(1 - p_{j} - \frac{1}{g_{j}})}{n_{j}(p_{j} - \frac{1}{g_{j}})^{2}}$ $c(X_S) + |X_S|\frac{(q_j - \frac{1}{g_j})(1 - q_j - \frac{1}{g_j})}{n_j(p_j - \frac{1}{g_j})^2} c(X_N) + |X_S|\frac{\frac{1}{g_j}(1 - \frac{1}{g_j})}{n_j(p_j - \frac{1}{g_j})^2} +\frac{1 - z_j}{n_jz_j} c(X_N).$  其中，  $c(X_S)$  表示敏感数据的频率总和，  $c(X_N)$  表示非敏感数据的频率总和.

证明：已知  $\widetilde{c}_t(x)$  是真实频率  $c(x)$  的无偏估计，则  $\mathrm{MSE}[\widetilde{c}_t(x)] = \sum_{i=1}^{d} \mathrm{Var}(\widetilde{c}_t(i))$ 。之后将上文求出的方差，即式(21)带入即可得到最终结果。最终计算过程见式(26)。

$$
\begin{array}{l} \operatorname {M S E} \left(\widetilde {c} _ {t}\right) = \sum_ {i \in X _ {S}} \sum_ {j = 1} ^ {t} \omega_ {j} ^ {2} \operatorname {V a r} \left(\hat {c} _ {j} (i)\right) + \sum_ {i \in X _ {N}} \sum_ {j = 1} ^ {t} \omega_ {j} ^ {2} \operatorname {V a r} \left(\hat {c} _ {j} (i)\right) \\ = \sum_ {j = 1} ^ {t} \omega_ {j} ^ {2} \left( \right.\frac {\left(p _ {j} - \frac {1}{g _ {j}}\right)\left(1 - p _ {j} - \frac {1}{g _ {j}}\right)}{n _ {j} \left(p _ {j} - \frac {1}{g _ {j}}\right) ^ {2}} c \left(X _ {S}\right) + \left| X _ {S} \right| \frac {\left(q _ {j} - \frac {1}{g _ {j}}\right)\left(1 - q _ {j} - \frac {1}{g _ {j}}\right)}{n _ {j} \left(p _ {j} - \frac {1}{g _ {j}}\right) ^ {2}} c \left(X _ {N}\right) \tag {26} \\ + \left| X _ {S} \right| \frac {\frac {1}{g _ {j}} \left(1 - \frac {1}{g _ {j}}\right)}{n _ {j} \left(p _ {j} - \frac {1}{g _ {j}}\right) ^ {2}} + \frac {1 - z _ {j}}{n _ {j} z _ {j}} c \left(X _ {N}\right)) \\ \end{array}
$$

![](images/736e2177d45c04dd86013e683e84e66f0dbf9ab00074560c8fcdb3e52eb9983c.jpg)

现在所要解决的问题, 就是如何选择权重, 使得最终的 MSE 最小, 这是一个在约束条件下求最值的问题, 问题形式化定义如式 (27) 所示:

$$
\left\{ \begin{array}{l} \min  \sum_ {i = 1} ^ {t} \omega_ {i} ^ {2} V _ {i} \\ \text {s . t .} \sum_ {i = 1} ^ {t} \omega_ {i} = 1 \end{array} \right. \tag {27}
$$

定理5当  $\omega_{i} = \frac{\frac{1}{V_{i}}}{\sum_{i = 1}^{t}\frac{1}{V_{i}}}(i = 1,2,\dots ,t)$  时，可令最终MSE最小.

证明：本文采用拉格朗日乘数法来解决这一问题，首先构造拉格朗日函数  $\mathcal{L}$

$$
\mathcal {L} \left(\omega_ {1}, \omega_ {2}, \dots , \omega_ {t}, C\right) = \sum_ {i = 1} ^ {t} \omega_ {i} ^ {2} V _ {i} + C \left(1 - \sum_ {i = 1} ^ {t} \omega_ {i} = 1\right) \tag {28}
$$

之后对函数的每个变量求偏导，使其等于0，可以得到式(29)：

$$
\omega_ {i} = \frac {C}{2 V _ {i}} (i = 1, 2, \dots , t) \tag {29}
$$

由约束条件可知  $\sum_{i=1}^{t} \omega_{i} = 1$ ，因此：

$$
C = \frac {1}{\sum_ {i = 1} ^ {t} \frac {1}{2 V _ {i}}} \tag {30}
$$

$$
\omega_ {i} = \frac {\frac {1}{V _ {i}}}{\sum_ {i = 1} ^ {t} \frac {1}{V _ {i}}} (i = 1, 2, \dots , t) \tag {31}
$$

由此得到了使  $\mathrm{MSE}(\widetilde{c}_t)$  最小的权重．易证  $V_{i}$  为一正数，因此对于任意  $i$ $(i = 1,2,\dots ,t)$  均满足 $0 <   \omega_{i} <   1$  ，满足权重要求.通过权重的构造过程可以得知，若将前  $t$  个频率估计结果加权组合，所得频率估计结果的数据效用必定不小于前  $t$  个频率估计结果中的任何一个.在DWC机制中计算  $V_{i}$  时需要使用 $c(X_S)$  与  $c(X_N)$  ，这两个参数分别是全体敏感数据的频率总和与全体非敏感数据的频率总和，我们可使用估计值对其进行近似替代.

# 4.3 uOLH-DWC协议

在找到了最佳权重后，DWC机制就构建完成．将其与uOLH协议结合，即为符合个性化拓展模型的的uOLH-DWC协议.

uOLH-DWC协议也分为三个步骤：编码、扰动和聚合。步骤一编码和步骤二聚合的内容与3.1节中uOLH协议的步骤一致，只是用户需要在步骤一前先选择一个隐私级别，拿到对应的隐私预算。用户在执行步骤二后，除了所选的哈希函数和扰动数据  $< H, b' >$  外，还需要把选择的隐私级别发送给服务器。

在步骤三中，服务器先按照隐私级别将数据分类存储，按照3.1节中uOLH的步骤三，在每个隐私级别下得到一个频率估计结果．之后按照上述的DWC机制对前  $t$ $(t = 1,2,\dots ,h)$  个隐私级别的频率估计结果进行加权组合，得到对应隐私级别  $t$  的最终频率估计结果，即  $\widetilde{c}_t(x) = \sum_{i = 1}^t\omega_i\hat{c}_i(x)$  .在每一个隐私级别下都得到了最终的频率估计结果后，将这些频率估计结果发送给对应的数据使用者.

可以注意到，与uOLH协议相比，uOLH-DWC协议中会向服务器发送隐私级别这一信息，即uOLH-DWC协议的通信代价为  $O(\log h + \log |\mathbb{H}| + \log (g + |X_N|))$  .隐私级别的数量通常不会太大，因此对通信代价不会造成太大影响.本文对现有ULDP协议的通信代价进行了总结，具体内容可见表2.

Table 2 Communication cost of existing ULDP protocol  
表 2 现有 ULDP 协议通信代价  

<table><tr><td>协议</td><td>通信代价 (bit/每用户)</td></tr><tr><td>uRR</td><td>O(log (|XS| + |XN|))</td></tr><tr><td>uRAP</td><td>O(|XS| + |XN|)</td></tr><tr><td>uOLH</td><td>O(log |H| + log (g + |XN|))</td></tr><tr><td>uOLH-DWC</td><td>O(log h + log |H| + log (g + |XN|))</td></tr></table>

# 5 实验

# 5.1 实验设置

本文在两个数据集上进行了实验。第一个数据集为“药物数据集”[19]，这是一个真实数据集，包含了用户的药物购买情况，共有215063条数据，原始数据集合大小为3672。第二个数据集为“模拟数据集”，这是按照正态分布生成的人工数据集，共有95482条数据，原始数据集合大小为1000。在实验中本文令原始数据中  $50\%$  的数据为敏感数据，uOLH中哈希函数数量为512个。

在实验环节, 为避免随机性影响实验结果, 本文中每一项实验重复进行 20 次, 并取平均值作为结果.

# 5.2 实验结果

# 5.2.1 通信代价实验评估

该节实验总结了uRR、uRAP、uOLH和uOLH-DWC在实验中的通信代价(计算uOLH通信代价时隐私预算视为2)，具体数值见表3.

Table 3 Communication cost comparison of different protocols  
表 3 不同协议的通信代价对比  

<table><tr><td>协议</td><td>药物数据集 (bit/每用户)</td><td>模拟数据集 (bit/每用户)</td></tr><tr><td>uRR</td><td>12</td><td>10</td></tr><tr><td>uRAP</td><td>3672</td><td>1000</td></tr><tr><td>uOLH</td><td>20</td><td>18</td></tr><tr><td>uOLH-DWC</td><td>24</td><td>22</td></tr></table>

可以看出，uRAP的通信代价显著大于其他协议，在药物数据集中是其他协议的153到306倍，在模拟数据集中是其他协议的45到100倍。而uRR与uOLH的通信代价接近，远远小于uRAP.uOLHDWC因为要额外传输用户的隐私级别，因此通信代价比uOLH稍高，但仍然远小于uRAP，与uRR通信代价相差不大。这从实验角度证明了uOLH和uOLH-DWC具有低通信量的优势。

# 5.2.2 uOLH数据效用实验评估

该节实验对比了uRR、uRAP、uOLH在不同隐私预算下的性能表现，结果见图3.其中图3(a）为药物数据集的结果，图3(b)为模拟数据集的结果.

![](images/2bcdd13455fae2714ec9e59200d960d776752f42b6f9ae670ab768802008ec14.jpg)  
(a)

![](images/d648a794429810e7239f2cc16173025530f77ba37603e16e1a1bd69a23c770ce.jpg)  
(b)  
Figure 3 MSE comparison of different ULDP protocols  
图3不同ULDP协议的MSE对比

首先可以看出，随着隐私预算的扩大，三个协议的误差都在缩小，这与预期相符．uRR的数据效用很差，要明显低于另外两个协议，这是因为实验使用的两个数据集原始数据定义域都很大，uRR已不能适应这种情况．而uOLH协议有着和uRAP协议接近的性能，在隐私预算较高时甚至优于uRAP协议．结合上一节实验可知，原始数据定义域很大时uRAP的通信代价是uOLH的45到183倍，因此uOLH协议在通信代价方面和数据效用方面都要优于现有的ULDP协议.

# 5.2.3 uOLH-DWC数据效用实验评估

该节实验测试了uOLH-DWC协议对于估计结果的优化效果，结果见图4.其中图4(a)为药物数据集的结果，图4(b)为模拟数据集的结果．本文共设置了10个隐私级别，隐私级别1的隐私预算为0.2，隐私级别10的隐私预算为2，相邻隐私级别隐私预算间隔0.2.图4中“uOLH”标签表示只进行隐私级别的划分，不采用数据加权组合对估计值进行优化的结果，“uOLH-DWC”标签表示uOLH-DWC协议的结果.

可以看出，对于隐私级别1的数据使用者，是否使用uOLH-DWC协议对结果没有任何影响，这是因为隐私级别1的数据使用者无法获取其他级别的估计结果，因此无法进行加权组合。从实验结果可以看

![](images/62aa6a7d081dec9c8c5b1aef98485a1dd59216ed82b2e6a736737c2eed569ebc.jpg)  
(a)  
Figure 4 MSE comparison of whether to use the DWS mechanism  
图4是否使用DWS机制的MSE对比

![](images/03fe274af6f056611b391b7b67cda9df9725627b7ab976b0f11be6ebba2b8674.jpg)  
(b)

出, 其他的隐私级别在使用 uOLH-DWC 协议后都缩减了估计结果的误差, 提高了数据效用. 这是因为经过加权组合后, 数据使用者相当于从其他的隐私级别获取到了更多的信息, 因此减少了估计误差.

# 6 总结与展望

本文针对现有ULDP协议在原始数据定义域很大时，无法兼顾通信代价和数据效用的不足，提出了一种符合ULDP模型的uOLH协议，从理论和实验的结果表明，与现有协议相比该协议可在原始数据定义域很大时同时取得低通信代价与高数据效用.

进一步，本文考虑了用户的个性化隐私需求，提出了uOLH-DWC协议，该协议允许用户自由选择隐私预算，并产生多个隐私级别的频率估计结果以服务于不同可信度的数据使用者。从理论和实验的结果表明，我们所提出的uOLH-DWC协议可最小化输出结果误差，提高数据效用。

我们未来的研究目标是如何在个性化模型下进一步提高数据效用.

# 参考文献

[1] YAO A C. Protocols for secure computations[C]. In: Proceedings of 23rd Annual Symposium on Foundations of Computer Science (SFCS 1982). IEEE, 1982: 160-164. [DOI: 10.1109/SFCS.1982.38]  
[2] GENTRY C. Fully homomorphic encryption using ideal lattices[C]. In: Proceedings of the Forty-first Annual ACM Symposium on Theory of Computing. ACM, 2009: 169-178. [DOI: 10.1145/1536414.1536440]  
[3] SWEENEY L. K-anonymity: A model for protecting privacy[J]. International Journal of Uncertainty, Fuzziness and Knowledge-Based Systems, 2002, 10(5): 557-570. [DOI: 10.1142/S0218488502001648]  
[4] DWORK C, MCSHERRY F, NiSSIM K, et al. Calibrating noise to sensitivity in private data analysis[C]. In: Theory of Cryptography—TCC 2006. Springer Berlin Heidelberg, 2006: 265–284. [DOI: 10.1007/11681878_14]  
[5] DWORK C, ROTH A. The algorithmic foundations of differential privacy[J]. Foundations and Trends in Theoretical Computer Science, 2014, 9(3-4): 211-407. [DOI: 10.1561/0400000042]  
[6] DUCHI J C, JORDAN M I, WAINWRIGHT M J. Local privacy and statistical minimax rates[C]. In: Proceedings of 2013 IEEE 54th Annual Symposium on Foundations of Computer Science. IEEE, 2013: 429-438. [DOI: 10.1109/FOCS.2013.53]  
[7] DING B L, KULKARNI J, YEKHANIN S. Collecting telemetry data privately[C]. In: Proceedings of the 31st International Conference on Neural Information Processing Systems. NIPS, 2017: 3574-3583. [DOI: 10.48550/arXiv.1712.01524]  
[8] ERLINGSSON U, PIHUR V, KOROLOVA A. RAPPOR: Randomized aggregatable privacy-preserving ordinal response[C]. In: Proceedings of the 2014 ACM SIGSAC Conference on Computer and Communications Security. ACM, 2014: 1054-1067. [DOI: 10.1145/2660267.2660348]  
[9] MANGAT N S. An improved randomized response strategy[J]. Journal of the Royal Statistical Society: Series B (Methodological), 1994, 56(1): 93-95. [DOI: 10.1111/j.2517-6161.1994.tb01962.x]  
[10] WANG T H, BLOCKI J, LI N H, et al. Locally differentially private protocols for frequency estimation[C]. In:

Proceedings of 26th USENIX Security Symposium (USENIX Security 17). USENIX, 2017: 729-745.  
[11] MURAKAMI T, KAWAMOTO Y. Utility-optimized local differential privacy mechanisms for distribution estimation[C]. In: Proceedings of 28th USENIX Security Symposium (USENIX Security 19). USENIX, 2019: 1877–1894.  
[12] LIU X Y, XIA G P, XIA X F, et al. Personalized privacy protection for spatio-temporal data[J]. Journal of Computer Applications, 2021, 41(3): 643-650. [DOI: 10.11772/j.issn.1001-9081.2020091463] 刘向宇，夏国平，夏秀峰，等.个性化时空数据隐私保护[J].计算机应用，2021，41(3): 643-650. [DOI: 10.11772/j.issn.1001-9081.2020091463]  
[13] TIAN F, WU Z Q, LU L F, et al. A sample based personalized differential privacy mechanism for trajectory data publication[J]. Chinese Journal of Computers, 2021, 44(4): 709-723. [DOI: 10.1189/SP.J.1016.2021.00709] 田丰，吴振强，鲁来凤，等.面向轨迹数据发布的个性化差分隐私保护机制[J].计算机学报，2021，44(4): 709-723. [DOI: 10.1189/SP.J.1016.2021.00709]  
[14] GEDIK B, LIU L. Location privacy in mobile systems: A personalized anonymization model[C]. In: Proceedings of 25th IEEE International Conference on Distributed Computing Systems (ICDCS'05). IEEE, 2005: 620-629. [DOI: 10.1109/ICDCS.2005.48]  
[15] MA S H, LONG S G, LIU H, et al. Personalized differential privacy algorithm for high-dimensional data publishing[J]. Computer Systems Applications, 2021, 30(4): 131-138. [DOI: 10.15888/j.cnki.csa.007870] 马苏杭，龙士工，刘海，等.面向高维数据发布的个性化差分隐私算法[J].计算机系统应用，2021，30(4): 131-138. [DOI: 10.15888/j.cnki.csa.007870]  
[16] WANG S W, HUANG L S, TIAN M M, et al. Personalized privacy-preserving data aggregation for histogram estimation[C]. In: Proceedings of 2015 IEEE Global Communications Conference (GLOBECOM). IEEE, 2015: 1-6. [DOI: 10.1109/GLOCOM.2015.7417364]  
[17] CHEN R, LI H R, QIN A K, et al. Private spatial data aggregation in the local setting[C]. In: Proceedings of 2016 IEEE 32nd International Conference on Data Engineering (ICDE). IEEE, 2016: 289-300. [DOI: 10.1109/ICDE.2016.7498248]  
[18] NIE Y W, YANG W, HUANG L S, et al. A utility-optimized framework for personalized private histogram estimation[J]. IEEE Transactions on Knowledge and Data Engineering, 2018, 31(4): 655–669. [DOI: 10.1109/TKDE.2018.2841360]  
[19] GRÄBER F, KALLUMADI S, MALBERG H, et al. Aspect-based sentiment analysis of drug reviews applying cross-domain and cross-data learning[C]. In: Proceedings of the 2018 International Conference on Digital Health. ACM, 2018: 121-125. [DOI: 10.1145/3194658.3194677]

作者信息

![](images/df6354b9a4bbfbcd0eeae3e12d498965fbb27f2e69424e907ef4dfa47ca6cf48.jpg)

贺星宇 (1997-), 四川新都人, 博士研究生. 主要研究领域为隐私保护技术和个性化差分隐私协议.

hexingyu@nuaa.edu.cn

![](images/f0f5fe48c8f468f6f6b2653c47dfbf229cc228e62f8bc27c3e45813218fd3120.jpg)

朱友文（1986-），安徽阜南人，教授．主要研究领域为安全多方计算和隐私保护技术.

zhuyw@nuaa.edu.cn

![](images/4ada62a6e9ecd08a31e1aa4168ab82f649fb93f720d8158c59302e9d3977c172.jpg)

张跃(1994-），吉林松原人，博士研究生．主要研究领域为隐私保护和差分隐私保护算法.

zhangyue3478@nuaa.edu.cn