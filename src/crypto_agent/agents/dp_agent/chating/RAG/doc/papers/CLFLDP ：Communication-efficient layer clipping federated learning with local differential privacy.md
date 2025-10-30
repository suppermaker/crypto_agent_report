# CLFLDP: Communication-efficient layer clipping federated learning with local differential privacy

![](images/78001b96b7b0c0eea14367a35cf54baa461c6ec02dc5b453017af6aae4048805.jpg)

Shuhong Chen*, Jiawei Yang, Guojun Wang, Zijia Wang, Haojie Yin, Yinglin Feng

School of Computer Science and Cyber Engineering, Guangzhou University, Guangzhou, 510006, China

# ARTICLE INFO

Keywords:

Federated learning

Privacy preserving

Differential privacy

Gradient compression

Privacy budget allocation

# ABSTRACT

Privacy preserving is a severe challenge in machine learning and artificial intelligence. Recently, many works have been devoted to solving this problem by proposing various federated learning frameworks and introducing local differential privacy. However, applying local differential privacy to federated learning has lower utility after perturbing the parameters. Therefore, to improve the accuracy and communication efficiency of the model while having strict privacy preserving, we propose CLFLDP, a communication-efficient layer clipping federated learning model with differential privacy preserving. First, a novel adaptive privacy budget allocation scheme is proposed to allocate the privacy budget based on the communication rounds and client relevance which can reduce the loss of privacy budget and the size of model noise. Second, a layer-based top k parameter selection method and aggregation scheme are proposed. The communication cost of the system is reduced by uploading layers with higher client-side relevance and excluding layers with lower relevance. Therefore, the proposed framework can achieve better balance between privacy preserving, communication efficiency and model accuracy of federated learning. Theoretical analysis and experiments on various commonly used image datasets demonstrate the superiority of our framework over the state-of-the-art federated learning frameworks.

# 1. Introduction

With the rapid development of big data and machine learning technology, artificial intelligence has been widely and efficiently applied in the fields of smart cities [1], smart homes [2], smart healthcare [3], and driverless [4]. However, these applications involve data security and user privacy issues. Therefore, studying how to access AI services while protecting users' privacy is the first challenge in AI. How to reasonably solve the problem of data silos while complying with strict privacy preserving laws is the second challenge for the development of the AI field.

To break the constraints of data silos on developing AI technologies, Google released the Federal Learning Framework [5] in 2017. However, in recent years, related work has shown that relevant privacy features can still be obtained by analyzing the parameters uploaded in federated learning [6,7]. Examples include attribute inference attacks [8] and model inversion attacks [9] as well as generative adversarial network attacks (GAN) [10]. With the application of data analysis and mining technologies, data privacy preserving techniques have started to receive attention from researchers. Advanced privacy-preserving techniques and reliable security analysis can provide guarantees for federated learning K-anonymity [11], secure multi-party computation [12], homomorphic encryption [13], and differential privacy [14]. However, K-anonymity is not resistant to background knowledge attacks and does

not provide sufficient privacy security. Secure multi-party computation and homomorphic encryption encrypt the uploaded parameters. However, these types of encryption algorithms are very dependent on the computational performance of the computer. Differential privacy is a new type of privacy preserving technique. Its privacy computation cost is small and it is resistant to background knowledge attacks. To address the privacy leakage problem of federated learning, many studies applied local differential privacy [15-18] to federated learning. By adding noise to the parameters and preventing external adversaries from stealing user information, local differential privacy protects model training well. Therefore, this paper is designed to apply local differential privacy in federated learning, i.e., injecting local noise to the model parameters or gradients uploaded by local clients.

However, the traditional local differential privacy performs parameter perturbation on large scale local models, which results in excessive total noise and causes poor model accuracy and expensive communication costs. Meanwhile, the existing federated learning framework for differential privacy faces challenges in balancing privacy and utility. Therefore, this paper proposes CLFLDP, a communication-efficient layer clipping federated learning model with differential privacy preserving. First, to reduce the loss of privacy budget and the amount of model noise, we propose a new adaptive privacy budget allocation

scheme which allocates privacy budget from both global training and users' perspectives. Second, to reduce the overall communication overhead and noise, we propose a layer clipping method and corresponding layer-based top k parameter selection and aggregation scheme. The proposed model CLFLDP not only reduces the loss of communication cost, noise size, and total privacy budget of the model, but also provides better model accuracy under certain privacy preserving strength. Experimental evaluation on the commonly used image datasets MNIST, CIFAR-10, and Fashion-MNIST demonstrate that our proposed method not only achieves superior model accuracy, but also provides strong privacy guarantees. The main contributions of this paper are as follows.

(1) We propose CLFLDP, a communication-efficient layer clipping federated learning model with differential privacy preserving that effectively balances privacy preserving, communication efficiency and model accuracy of federated learning.

(2) To reduce the loss of privacy budget and the amount of model noise, we propose a new adaptive privacy budget allocation scheme that allocates privacy budget based on communication rounds and client-side relevance. Therefore, the privacy budget allocation method proposed in this paper can allocate privacy budget from both global training and users' perspectives, which is much more reasonable and effective compared to existing methods.

(3) A novel gradient relevance-based layer clipping method is proposed to reduce the communication overhead. Moreover, to further reduce noise, decrease privacy budget consumption and solve the sparsity problem of global model caused by layer clipping methods, we propose a layer based top k parameter selection algorithm and a model aggregation method based on historical information.

(4) We evaluate different state-of-the-art frameworks on the commonly used datasets MNIST, CIFAR-10, and Fashion-MNIST. Theoretical analysis and experiments show that our framework can provide good performance while protecting user data privacy which achieves a better balance between privacy preserving, communication efficiency and model accuracy.

# 2. Related work

This section systematically elaborates on the current status of communication research and privacy preserving research in federated learning, and provides a detailed introduction to representative solutions for privacy preserving technology and communication optimization in federated learning. Google first introduced the concept of federated learning based on Shokri's work with the aim of building a high-quality distributed learning framework. Considering the realistic distributed scenario, McMahan et al. [5] proposed the Federated Average (FedAvg) algorithm based on FedAvg. Li [19] proposed FedProx to solve the heterogeneity problem of federated learning, which is more stable and has good convergence guarantee than FedAvg. To solve the "client-side bias" problem of Federated Average (FedAvg), Karimireddy [20] et al. proposed the SCAFFOLD algorithm. This algorithm not only improves the convergence speed of training by correcting local updates, but also reduces the communication cost. Ananda [21] et al. proposed PQ to address the communication cost of distributed learning. Alistarh [22] proposed QSGD to trade-off communication bandwidth and convergence time by adjusting the number of bits sent per iteration. Liu [23] proposed a two-stage framework FedSel that privately selects the top k dimension based on the contribution of the gradient parameter in each iteration.

Wang [24] et al. proposed an orthogonal scheme CMFL, which identifies irrelevant updates from clients and excludes irrelevant updates to reduce the number of clients and thus the communication overhead. Lian et al. [25] proposed a federated learning system COFEL, which can conduct fine-grained selection based on layer parameter to reduce communication time, and enhance privacy preserving by applying a local differential privacy preserving mechanism to the selected parameters. Li et al. [26] proposed EPPFL. The scheme mitigates

the negative impact of unreliable users by excluding irrelevant model parameter components and using weighted aggregation, and ensures the model is updated with high-quality data. Huang et al. [27] proposed a new differential private federated learning framework (DP-FL) for imbalanced data, which can consider different users of imbalanced data and set different privacy budgets.

In recent years, the application of federated learning in various fields has gradually become a hot topic. Yang et al. [28] introduced the concept and application of federated learning systematically. Federated learning has also been relevant in healthcare, where in [29], multiple hospitals jointly trained stroke prediction models by federated learning while protecting the private data of each hospital's patients. And the final federated prediction models performed  $10\%$  to  $20\%$  better compared to the single hospital-trained models. In [30], the authors use federated learning for fault detection on flights.

To prevent privacy data from being stolen by adversaries during federated learning training, there are many security models or privacy preserving techniques that can provide reliable privacy guarantees. For example, secure multi-party computation [12] (SMC), homomorphic encryption [13], and differential privacy [14]. Using secure multi-party computation protocols, interconnection and cooperation among data-owning parties can be fully realized on the one hand, and privacy of sensitive data can be guaranteed on the other hand. Bonawitz et al. [31] proposed a secure multi-party aggregation scheme where participants encrypt their local updates, and the server then aggregates them based on the encrypted parameters sent by the participants. The research [32] proposes a scheme for homomorphic encryption to protect mutual information. Secure multi-party computation and homomorphic encryption both can guarantee data integrity and implement strong privacy preserving and security guarantees. However, it will result in complex deployment, and a significant increase in computation and communication overhead.

Differential privacy [33] can prevent information leakage by adding artificial noise. It can resist background knowledge attacks and can adjust the degree of privacy preserving according to the privacy preserving needs. Abadi et al. [34] proposed the DP-SGD algorithm which limits the sensitivity of the samples by setting a gradient cropping threshold and adds noise to the gradients to prevent external attackers from stealing the model parameters. F. Dong et al. [35] proposed PADP-FedMeta, which mitigates the negative effect of Non-IID upon model accuracy by introducing federated meta learning, and significantly improves the convergence speed with an adaptive privacy parameter. W. Liu et al. [36] proposed an adaptive gradient clip scheme and an improved composition method to reduce the effects of noise and clip. Wei et al. [37] proposed the NbAFL scheme by adjusting the variance so that the global data satisfies the global DP for a certain level of Gaussian noise perturbation. Stevens et al. [38] proposed a new federated learning protocol that leverages a novel differential private, malicious secure aggregation protocol based on techniques from Learning With Errors. Wei et al. [39] proposed a gradient leakage resilient approach to securing distributed SGD in federated learning, with differential privacy controlled noise as the tool. The work in [40] proposes an alternative approach to prevent differential attacks using differential privacy (DP) and secure multiparty computation (SMC). The work in [41] combines differential privacy and homomorphic encryption for enhanced protection, but this combination introduces a lot of computational overhead. Paper GFL-ALDPA proposes a privacy budget allocation method that considers privacy budget allocation for each round of global training and selects the maximum k-dimension gradients to upload, which can reduce the communication overhead and secure privacy to some extent. However it is still coarse-grained, and the overall performance is still not very good.

In summary, in large-scale federated learning scenarios, privacy preserving schemes based on secure multi-party computation and homomorphic encryption heavily rely on the computational performance of computers. In contrast, differential privacy is easier to implement

![](images/d10ecbac43b485241b21c72ba14207009a0d412bc0bcda2ac994450cd637ab54.jpg)  
Fig. 1. A Federated Learning Framework with Local Differential Privacy Perturbation.

and deploy, providing a flexible level of privacy preserving that balances model privacy and accuracy by controlling noise levels. Therefore, introducing differential privacy technology into federated learning is becoming increasingly popular. In addition, federated learning is mainly applied to large-scale users and datasets, inevitably resulting in significant communication overhead issues. As a result, all these problems led to significant research in trying to seek a balance between privacy preserving, communication efficiency and model accuracy of federated learning.

# 3. Preliminary

# 3.1. Generalized system

Federated Learning is a distributed machine learning framework that helps different users perform federated modeling without sharing data. As shown in Fig. 1, the general federated learning framework is divided into four main steps: (1) The global server first initializes a global model  $w^{t}$  in the current round  $t$ , and then distributes the global model  $w^{t}$  to the clients for training. Each client  $k$  downloads the global model; (2) Each client  $k$  uses their local private data for local training to get the local model  $w_{k}^{t}$  for their respective clients; (3) Each client  $k$  uploads the trained local model  $w_{k}^{t}$  to the server; (4) Finally the server aggregates these models together using the federated averaging algorithm and then sends the new global model  $w^{t + 1}$  to the client for the next training round. Although the convergence performance of federated averaging is better, the communication cost problem is significant.

In short, Federated Learning does a good job of securing the client's private data by uploading local model parameters instead of local data. However, in recent years, a large number of studies have shown that by analyzing the model parameters or gradients uploaded by the client, attackers are able to restore the original user data. If the gradient parameters uploaded by client sides are not protected, the user's private data can be compromised.

# 3.2. Threat model and privacy requirements

In this paper, we assume that the server is honest and curious, while the user's private data is kept on the local side. The server performs

the operation of aggregating client models normally. We also assume that the attacker is allowed to store and process the model parameters transmitted by individual users separately, but must not interfere with the federated learning algorithm. Attackers are not allowed to modify the model structure, nor are they allowed to send malicious global parameters that do not represent what is actually learned in the global model. We assume that clients upload local models normally, i.e., they are not allowed to upload malicious parameters to the server that corrupt the performance of the global model.

An attacker can intercept the model uploaded by the client through the communication channel, and then analyze the model parameters uploaded by each user using relevant attacks to finally restore the original privacy data of the user. Therefore, if the user does not design relevant privacy preserving techniques for the uploaded model parameters, a powerful attacker will use the user's privacy data to perform some illegal acts.

Considering the privacy preserving requirements of the framework design, a more common practice is to encrypt or scramble the gradient parameters uploaded on the user side to protect the gradient parameters from being exploited by attackers. Considering the communication overhead problem in federated learning, it would cause expensive time overhead if encryption is used to protect the gradient parameters. Therefore, the framework in this paper applies differential privacy techniques to federated learning to provide privacy guarantees for the client's model.

# 3.3. Design goals

# 3.3.1. Correlation techniques

Differential privacy is a standard privacy model for statistical analysis with provable privacy guarantees. It is also a method for adding artificial noise to prevent information leakage. A privacy preserving algorithm satisfies differential privacy if the output of the algorithm is insensitive to small changes in the input. Differential privacy is shown in Definition 1.

Definition 1. Given any adjacent datasets  $D$  and  $D^{\prime}$  with at most one record different from each other. For an arbitrary privacy preserving algorithm  $\mathcal{M}$  whose value domain is range  $(\mathcal{M})$ ,  $\mathcal{M}$  satisfies  $\epsilon$ -differential

privacy if the output result  $S(S \in \text{range}(\mathcal{M}))$  of the algorithm  $\mathcal{M}$  on any of the adjacent datasets  $D$  and  $D'$  satisfies the inequality in Eq. (1).

$$
P r [ \mathcal {M} (D) \in S ] \leq e ^ {\varepsilon} \cdot P r [ \mathcal {M} \left(D ^ {\prime}\right) \in S ] \tag {1}
$$

where  $Pr[\cdot]$  is the probability of the event occurring and the parameter  $\epsilon (>0)$  is the privacy budget. Privacy budget is a measure of privacy preserving strength, where a smaller privacy budget implies higher privacy preserving strength and lower data utility. Conversely, a larger privacy budget implies lower privacy preserving strength and higher data utility.

Local differential privacy is another form of differential privacy. It is a robust privacy preserving model following centralized differential privacy techniques. Local differential privacy shifts the privacy processing of data to each client, enabling the client to handle and protect personal sensitive information individually, i.e., for more thorough privacy preserving. In a local differential privacy system, instead of uploading the original data value, users use an algorithm  $\mathcal{M}$  to perturb their data  $v$  and finally upload that perturbed value  $\mathcal{M}(v)$  to the collector. The mechanism is defined as follows.

Definition 2. Local differential privacy. For any pair of inputs  $v$  and  $v'$  in the local data set  $D$ , any output  $Y$  perturbed by  $\mathcal{M}$ . The random mechanism  $\mathcal{M}$  satisfies  $\epsilon$ -LDP.

$$
P r [ \mathcal {M} (v) = Y ] \leq e ^ {\epsilon} \cdot P r [ \mathcal {M} \left(v ^ {\prime}\right) = Y ] \tag {2}
$$

As seen in Definition 2, the local differential privacy technique ensures that the algorithm  $\mathcal{M}$  satisfies  $\epsilon$ -local differential privacy by controlling the similarity of the output results of any two records. Since in federated learning, each client expects to be able to control their own data and not hand it over to a third party. Considering the applicability of the scenario, this paper applies local differential privacy to federated learning to protect the sensitive privacy of clients.

# 3.3.2. Design challenges

Since the model parameters  $w_{k}^{t}$  are high-dimensional, their dimensionality in neural networks is often in the tens of thousands or even millions. However, the size of the overall model noise is proportional to the dimensionality of the model parameters.

In addition to that, it will cause excessive privacy budget consumption problem if noise is added to each parameter. Therefore, how to minimize privacy budget consumption while maintaining model accuracy is currently the biggest challenge faced by differential privacy protection based on federated learning frameworks. Most of the current approaches are based on uniform and fixed privacy parameter settings. And the models often perform poorly due to the accumulation of large privacy losses in iterations. The above analysis shows that it is important to ensure that the model can maintain good communication efficiency and model accuracy while protecting user privacy as much as possible.

# 4. Mechanism design

To address the above challenges, this paper considers both communication, model accuracy and privacy preservation issues. We propose CLFLDP, a communication-efficient layer clipping federated learning model with differential privacy preserving. A federated learning system that includes both parameter selection and privacy preserving mechanisms. A novel adaptive privacy budget allocation scheme is proposed. Different privacy budgets are adaptively assigned for different rounds according to the nature of the neural network training process. At the same time, different privacy budgets are allocated for clients with different model relevance based on the differences in model relevance of clients. Unlike the traditional fixed privacy budget allocation, the scheme in this paper can reasonably allocate the privacy budget according to the nature of the training algorithm and the relevance differences of the clients.

Second, in order to reduce the overall model noise size, privacy budget cost and communication cost, we also proposes a layer-based top k parameter selection scheme and an aggregation scheme for parameter selection scheme. First, the highly relevant layers are screened by the model relevance metric, and the irrelevant layers are excluded. Then the Tok-K gradient compression scheme is proposed for compressing highly relevant layers. Next, the top k gradients with the largest value of the gradient size in that layer are perturbed by the local differential privacy mechanism to improve the privacy of the model. Finally, the compressed and perturbed gradients are uploaded to the server. Intuitively, this communication compression scheme reduces the number of parameters uploaded by the client to the server. It not only reduces the communication overhead, noise size, and privacy budget consumption of the model, but also provides good model accuracy with a certain privacy preserving strength.

# 4.1. Framework of CLFLDP

In CLFLDP, there is a global server and m clients involved in training. As shown in Fig. 2, the framework in this paper is divided into the following steps: (1) First, the server initializes a global model  $w^t$  at the current round  $t$ . The privacy budget  $\epsilon_k^t$  is assigned to each client according to the adaptive privacy budget allocation scheme proposed in this paper based on relevance. The server distributes the binary  $(w^t, \epsilon_k^t)$  to all clients; (2) Each client downloads the global model  $w^t$  distributed by the server, and then uses the model for local data training. After training, each client  $k$  gets local model  $w_k^t$  and the corresponding gradient  $g_{k,j}^{t}$ ; (3) Each client selects the layer  $j$  with high model relevance for uploading, using a layer-based parameter selection scheme. Then each of them uploading its own gradient  $g_{k,j}^{t}$  to the server to obtain the highly relevant model  $g_{k,j}^{t}$ . Ensure that the performance of the layer uploaded from the clients for the global model is beneficial; (4) Subsequently, the client uses the top  $k$  gradient compression scheme on the filtered layer  $j$  to further reduce the communication volume. The  $K$  dimensions of the layer with the largest gradient values are selected to obtain the compressed model  $\tilde{g}_{k,j}^{t}$ ; (5) Then noise perturbation is added to the model  $\tilde{g}_{k,j}^{t}$  using a local differential privacy preserving mechanism to prevent adversaries from accessing the original model and stealing the user's private data. The perturbed model  $\tilde{g}_{k,j}^{t}$  is obtained. Finally, the perturbed gradient  $\bar{g}_{k,j}^{t}$  is uploaded to the server for aggregation. (6) The server uses the weighted model aggregation scheme proposed in this paper to aggregate all the models  $\bar{g}_{k,j}^{t}$  uploaded by the clients to obtain a new global model  $w^{t+1}$ . In the next communication round  $t+1$ , it is again distributed to the clients for training. The above steps are iterated cyclically for  $T$  rounds.

Unlike traditional federated learning framework based on local differential privacy, the proposed CLFLDP in this paper is a framework can ensure appropriate privacy preserving strength while ensuring communication efficiency and model accuracy. First, it adds noise to the uploaded gradients through a privacy preserving mechanism to prevent adversaries from corrupting the model and stealing the client's original data. In order to reduce the number of parameters for communication between the client and the server, a compression scheme based on layer-based top k gradient selection is proposed in this paper. In the process of federated learning training, we also proposes an adaptive privacy budget allocation scheme, which improves the accuracy of the model to some extent compared with the traditional allocation scheme.

# 4.2. Algorithms design

Here we first describe the general procedure of the CLFLDP algorithm and then elaborate each step of the algorithm.

The CLFLDP algorithm consists of two main components, GlobalUpdate and LocalUpdate, where the main role of the program GlobalUpdate is to filter client training, assign privacy budget  $\epsilon_k^t$  to the client, aggregate model parameters  $\tilde{g}_k^t$  uploaded by the client, etc. The main

![](images/5bf23068f1d84f1031e9bed68e666af19b86bd012157d7d20aed2f5091001010.jpg)  
Fig. 2. Overall Framework of CLFLDP.

role of the program LocalUpdate is to perform local training for the client, select the local model layer  $j$  with high relevance to the global model, filter the dimensions with high gradient values, add noise to the compressed model using the local differential privacy preserving mechanism (LDP), etc.

Algorithm 1 shows the detailed steps of CLFLDP for training a global model satisfying differential privacy. Lines 2-6 describe the initialization of the server and the process of filtering clients. The server starts by randomly initializing the global model  $w^t$ . Let  $T$  be the total number of training rounds,  $N$  be the total number of local clients and  $\epsilon$  be the total privacy budget. Then in the  $r$ th round of communication, the server will randomly select  $m \leq N$  clients to form the user set  $\mathbb{S}^r$ , and the clients within the user set by updating their weights in order to perform local optimization. In lines 7-11, for each client  $k$  participating in the training,  $R_k^t(g, \bar{g})$  is obtained by calculating the relevance of local model through the function RelevanceCal. After the server obtains the relevance  $R_k^t(g, \bar{g})$  uploaded by all clients, it first allocates a privacy budget  $\epsilon^t$  for the current round  $t$  according to the privacy budget allocation policy. Then it calculates the non-relevance  $1 - R_k^t(g, \bar{g})$  for each user based on its relevance  $R_k^t(g, \bar{g})$ . More privacy budget needs to be allocated to customers with high relevance to improve the accuracy of the model. After calculating the non-relevance  $1 - R_k^t(g, \bar{g})$  for each client, a different privacy budget  $\epsilon_k^t$  is adaptively assigned to each client using the relevance privacy budget assignment scheme proposed in this paper. After calculating the privacy budget  $\epsilon_k^t$  assigned to each client, each client calls the program LocalUpdate to train, compress, and add noise to its local dataset  $D_k$  according to the global model  $w^t$  issued by the server. The specific steps are shown in lines 12-14 of the algorithm.

# Algorithm 1 Gradient Relevance-Based Layer Clipping Federated Learning with Different Privacy Preserving

Input: Learning rate  $\alpha$ , local batch size  $b$ , compression rate  $p$ , privacy budget  $\epsilon$ , perturbation parameters  $c, r$ , relevance threshold  $Q$ , Weighted aggregation parameters  $\beta$ .

1: GlobalUpdate:  
2: Initialize  $t = 1$  and the global model  $w^{t}$ .  
3: for each round  $t = 1,2,\ldots T$  do  
4:  $m\gets max(C\cdot N,1)$  
5:  $\mathbb{S}^{\prime}\gets$  (random set of  $m$  clients)  
6:  $\epsilon^t = \epsilon * \frac{t}{\sum_{t=1}^{T} t}$  // Privacy budget for round  $t$

7: for each client  $k \in \mathbb{S}^{\prime}$  in parallel do

8:  $R_{k}^{t}(g,\bar{g}),g_{k}^{t}\gets \text{RelevanceCal} (w^{t})$

9:  $\epsilon_k^t\gets \epsilon^t*\frac{1 - R_k^t(g,\bar{g})}{\sum_{k = 1}^m(1 - R_k^t(g,\bar{g}))}$  //Allocate privacy budgets based on client irrelevance

10:  $\bar{g}_k^t\gets$  LocalUpdate  $(g_k^t,g^\prime ,\epsilon_k^t)$

11: end for

12:  $\bar{w}^{t + 1}\gets w^t -\alpha \sum_{k = 1}^m\bar{g}_k^t$

13:  $w^{t + 1}\gets (1 - \beta)\bar{w}^{t + 1} + \hat{\beta} w^t$  //Server performs weighted aggregation

14: end for

15: return  $w$  //Return the final global model

16: //

17: LocalUpdate  $(g_k^t, g^t, \epsilon_k^t)$ :

18:  $\bar{g}_k^t\gets RelevantLayers(g_k^t,g^t,e_k^t)$

19: return  $\bar{g}_k^i$  to the server

20: //

21: function RelevanceCal(w')

22:  $B \gets$  (split  $D_{k}$  into batches of size  $b$ )

23: for each local epoch  $i = 1,2,\ldots E$  do

24: for each batch  $b \in B$  do

25:  $w\gets w - \alpha \nabla f_{k}(w;b)$

26: end for

27: end for

28:  $w_{k}^{t}\gets w,g_{k}^{t}\gets w_{k}^{t}$  //local gradients

29: After local training, calculate the relevance  $R_{k}^{t}(g,\bar{g})$  by following equation (12)

30: return  $R_{k}^{t}(g,\bar{g})$ ,  $g_{k}^{t}$  to the server

Local update operation performed by the clients are elaborated in line 21-30. For each client  $k$ , local training is performed after obtaining the global model  $w^{t}$  and the privacy budget  $\epsilon_{k}^{t}$  issued by the server. The local model  $w_{k}^{t}$  and the corresponding gradient  $g_{k}^{t}$  are obtained. Then, the trained gradient parameters  $g_{k}^{t}$  are compressed by using the layer-based top k gradient selection scheme proposed in this paper, and then differential privacy noise is added to the compressed model. The final compressed and private gradient parameters  $\bar{g}_{k}^{t}$  are obtained and uploaded to the server for aggregation. The above steps are implemented by calling Algorithm 2.

The steps of Algorithm 2 are elaborated below. In lines 1-2, for each layer  $j$  of the local model  $w_{k}^{t}$  of client  $k$ , its relevance  $R_{k,j}^{t}(g_{k,j}^{t}, g_{j}^{t})$

![](images/e489c7a54d3d777ca4c7bbdb52facf9c6ed65e601c2c5c8be87158851c35bd53.jpg)  
Fig. 3. Privacy Preserving Federated Learning Based on Gradient Relevance-Based Layer Clipping Method.

Algorithm 2 Relevance-Based Layer Selection and Local Update  
Input: Local gradient  $g_{k}^{t}$  for client  $k$ , global gradient  $g^{t}$ , privacy budget  $\epsilon_{k}^{t}$  allocated to client  $k$ .  
1: for each layer  $j$  in model  $w_{k}^{t}$  in parallel do  
2: Calculate the relevance  $R_{k,j}^{t}(g_{k,j}^{t}, g_{j}^{t})$  by following equation 7  
3: if  $R_{k,j}^{t}(g_{k,j}^{t}, g_{j}^{t}) > Q$  then  
4: Layer  $j$  is selected for global aggregation  
5:  $g_{k,j}^{t} \gets \text{sort}(g_{k,j}^{t})$  //Sort the gradient values in descending order  
6:  $\tilde{g}_{k,j}^{t} \gets \text{TopK}(g_{k,j}^{t})$  //Select the top  $k$  with the largest gradient value  
7:  $\bar{g}_{k,j}^{t} = \mathcal{M}(\tilde{g}_{k,j}^{t}, \epsilon_{k}^{t})$  //Add noise to updated gradients  
8: else  
9:  $\bar{g}_{k,j}^{t} \gets 0$  //Layer  $j$  parameters are not uploaded.  
10: end if  
11: end for  
12: return  $\bar{g}_{k}^{t}$  //Returns the compressed and perturbed parameters

with each layer  $j$  of the corresponding global model  $w^{t}$  is calculated by Eq. (7). If this relevance is greater than the given threshold  $Q$ , lines 3-7 of the algorithm are executed, otherwise line 9 is executed. Specifically, if this relevance is greater than the given threshold  $Q$ , it means that the relevance of this layer  $j$  satisfies the condition. Firstly, the gradient parameters  $g_{k,j}^{t}$  of this layer are sorted according to the gradient value size in descending order to get  $g_{k,j}^{\prime t}$  (line 5). Then the sorted gradients  $g_{k,j}^{\prime t}$  are filtered and the top k dimensions with the largest gradient values are selected to obtain  $\tilde{g}_{k,j}^{t}$  (line 6). Finally, noise is added to the compressed gradient  $\tilde{g}_{k,j}^{t}$  using the local differential privacy mechanism to obtain the private local model  $\bar{g}_{k,j}^{t}$  (line 7). If this relevance is less than the set threshold, the layer parameters are not uploaded (line 9). Finally, the private model  $\bar{g}_{k,j}^{t}$  of client  $k$  is uploaded to the server for aggregation (line 12).

The server aggregates the private model  $\bar{g}_{k,j}^{t}$  uploaded by all clients after getting them (lines 12-14 of Algorithm 1). Unlike the traditional federated average aggregation method, this paper proposes a weighted average aggregation scheme. This method is designed to solve the problem of global model sparsification due to the over-setting of the

relevance threshold  $Q$ , which eventually damages the global model accuracy. The specific steps are shown by lines 3-10 of Algorithm 2. The scheme takes into account not only the aggregation results of the client but also the parameters of the global model in the previous round during aggregation. The server aggregates the private models of all clients  $\tilde{g}_{k,j}^{t}$  after the current round  $t$ . The above steps are repeated until the convergence condition is satisfied.

The CLFLDP proposed in this paper is designed in terms of privacy preserving, communication efficiency, and model accuracy. First, a reasonable privacy budget is assigned to each client through a set adaptive privacy budget allocation scheme. Secondly, considering the communication cost problem of federated learning, this paper proposes a layer-based top k gradient selection scheme. Using the designed model relevance calculation formula, the layers with less differences from the global model, and parameters with larger gradient values are selected to reduce the communication of the model. Then, noise is added to the uploaded models using the local differential privacy mechanism (LDP) to protect the original models. Finally, the weighted average aggregation scheme proposed in this paper is used to aggregate the private models uploaded by clients to obtain the trained global models.

# 4.3. Layer-based top  $k$  parameter selection

In order to reduce the overall amount of noise in the model, the consumption of privacy budget and the communication cost, this paper proposes a compression scheme based on top  $\mathrm{k}$  parameter selection for layers. Each client selects some of the layers with high relevance and the gradient parameters of the most important  $K$  dimensions in that layer for uploading.  $K$  determines the compression rate, and a smaller  $K$  indicates that the lower the compression rate of the model, the lower the communication cost, and vice versa.

# 4.3.1. Overview of the scheme

As shown in Fig. 3, the scheme in this paper includes two types of entities, the server and the clients. The server distributes the global model and aggregates the local models. Each client compresses their own trained local models using the layer-based top k gradient selection scheme proposed in this paper. Then, the local differential privacy algorithm proposed in this paper is used to add noise to the compression

models, and finally all these models that have already been added with noise are uploaded to the server for aggregation.

Specifically, the neural network structures of the global and local models are identical. Each model contains parameters of different layers, such as convolutional layer, BN layer, fully connected layer, etc. The layer-based top k gradient selection scheme is divided into the following steps: (1) The client downloads the server's global model and trains it using its own local private data to obtain the local model. (2) The client calculates its relevance with the global model for each layer  $j$  of its local model using the relevance formula (5). (3) If the relevance of layer  $j$  of the local model is greater than the set threshold  $Q$ , the layer is selected, otherwise the layer is excluded. (4) Top k compression is performed on the selected layer  $j$  using Eq. (8). The  $K$  dimensions with the largest gradient values in this layer are selected and local differential privacy noise is added to them. The final upload is made to the server for aggregation.

# 4.3.2. Layer-based parameter selection

In federated learning, the global model is obtained by aggregating a large number of local models from the client. Since the local models are trained using client-specific training data on the device, there is usually a difference between global and local models. Intuitively, given a parameter in an update, its positive or negative sign determines the direction in which the model should improve along the dimensions of that parameter. In federated learning, the server expects the client to upload parameters that are beneficial to the global model in order to improve the accuracy and convergence speed of the model. Therefore, by comparing the symbols of the parameters in the global and local models, we can measure the degree of alignment of the two updates. Therefore, the ideal solution is to compare the differences between the local and global models by a relevance metric, and then upload the models with high relevance to the server for aggregation. For the model with less relevance will not be uploaded.

Since a training update is essentially a gradient vector of model parameters, in this paper, we consider the symbol consistency between global and local models as a measure of correlation. We calculate how many parameters have the same sign in both updates first, and then normalize the results based on the total number of parameters. This gives us the percentage of parameters with the same sign in both updates, which can be used to measure the relevance of a local update. Specifically, let  $g = \{g_1, g_2, \dots, g_c\}$  be the local model with C model parameters. Let  $\bar{g} = \{\bar{g}_1, \bar{g}_2, \dots, \bar{g}_c\}$  be the global model with C model parameters. We measure the relevance of the local model with the global model as

$$
D (g, \bar {g}) = \frac {1}{C} \sum_ {c = 1} ^ {C} S \left(s g n \left(g _ {c}\right), s g n \left(\bar {g} _ {c}\right)\right) \tag {3}
$$

where  $S(sgn(g_c), sgn(\bar{g}_c))$  is 1 if  $g_c$  and  $\bar{g}_c$  have the same sign, and 0 otherwise.

However, this approach still has problem. That is, the client either uploads the whole model or discards the whole model. In fact, different layers of neural network models have different characteristics and differ in relevance and training performance. Therefore, in this paper, we evaluate relevance in a layer-based perspective.

For a particular layer of a neural network, the symbols of all parameters in that layer also determine the overall optimization direction of the model in that layer. Uploading network layer parameters that are beneficial to the global model will improve the accuracy and convergence speed of the global model. While uploading some irrelevant network layer parameters to the server will degrade the performance of the global model. In the practical training process, most of the parameters will still be involved in the training. So even if some irrelevant parameters are excluded, the model can still maintain convergence.

Similarly, we obtain the percentage of parameters with the same sign in two updates by calculating how many parameters have the

same sign in a given layer of both updates. Specifically, the relevance between the local model and the global model in a given layer is measured as

$$
D \left(g _ {j}, \bar {g} _ {j}\right) = \frac {1}{C _ {j}} \sum_ {c = 1} ^ {C _ {j}} S \left(s g n \left(g _ {j, c}\right), s g n \left(\bar {g} _ {j, c}\right)\right)
$$

$$
S \left(s g n \left(g _ {j, c}\right), s g n \left(\bar {g} _ {j, c}\right)\right) = \left\{ \begin{array}{l l} 1, & \text {i f} g _ {j, c} \text {a n d} \bar {g} _ {j, c} \text {a r e} \\ & \text {o f t h e s a m e s i g n} \\ 0, & \text {o t h e r w i s e} \end{array} \right. \tag {4}
$$

where  $g_{j}$  and  $\bar{g}_{j}$  refer to the  $j$ th layer of the local and global models,  $g_{(j,c)}$  denotes the  $c$ th element of the layer, and  $C_{j}$  denotes the number of elements in layer  $j$ .

In a neural network, the sign and value of the gradient jointly determine the direction of gradient optimization. Different clients generate different gradients due to their different local data. For gradients of the same dimension, there are also differences in their sign and value. Therefore, there are differences between the gradients of different clients, resulting in differences between the local and global models of the clients as well. The above shows that it is not comprehensive to measure the relevance of the local model to the global model only by comparing the sign of the gradients. The value of the gradient is also an important indicator of model relevance. Unlike previous studies that considered only the sign of the gradient to measure relevance, this paper considers both the sign and value of the gradient to measure model relevance. This scheme can assess the relevance of the model from a more comprehensive perspective.

First, this paper proposes a computational scheme to measure model relevance based on gradient values. Specifically, the relevance between the global and local models in a given layer is measured according to the gradient value as

$$
V \left(g _ {j}, \bar {g} _ {j}\right) = \frac {1}{C _ {j}} \sum_ {c = 1} ^ {C _ {j}} d \left(\operatorname {v a l} \left(g _ {j, c}\right), \operatorname {v a l} \left(\bar {g} _ {j, c}\right)\right) \tag {5}
$$

$$
d (v a l (g _ {j, c}), v a l (\bar {g} _ {j, c})) = \left\{ \begin{array}{l l} 1, & i f d i s (g _ {j, c}, g _ {j, c}) <   d t \\ 0, & o t h e r w i s e \end{array} \right.
$$

where  $dt$  is denoted as the set distance threshold and  $\text{dis}(g_{j,c}, \bar{g}_{j,c})$  is denoted as the distance between the measured local gradient value  $g_{j,c}$  and the global gradient value  $\bar{g}_{j,c}$ , denoted as the square of the distance function.

$$
d i s \left(g _ {j, c}, \bar {g} _ {j, c}\right) = \left(g _ {j, c}, \bar {g} _ {j, c}\right) ^ {2} \tag {6}
$$

With Eqs. (4) and (5), the relevance between the local and global models in a given layer can be measured based on the gradient sign and gradient value, respectively. In order to evaluate the relevance between models with a more comprehensive view, this paper is designed to combine these two schemes.

In this paper, both the sign and value of the gradient are considered to measure the relevance between the models. Specifically, the relevance between the local and global models in a given layer is measured according to the gradient sign and the gradient value as

$$
R \left(g _ {j}, \bar {g} _ {j}\right) = \beta * D \left(g _ {j}, \bar {g} _ {j}\right) + \gamma * V \left(g _ {j}, \bar {g} _ {j}\right) \tag {7}
$$

where  $R(g_{j},\bar{g}_{j})$  is the total relevance of the model in layer  $j$ ,  $D(g_{j},\bar{g}_{j})$  is the relevance calculated based on the gradient sign, and  $V(g_{j},\bar{g}_{j})$  is the relevance calculated based on the gradient value.  $\beta$  and  $\gamma$  are adjustable parameters, with higher  $\beta$  representing a higher proportion of the relevance based on the gradient sign and higher  $\gamma$  representing a higher proportion of the relevance based on the gradient value, and vice versa.

For a specific layer  $j$  for each client, the relevance  $R(g_{j},\bar{g}_{j})$  between the local and global models in the specific layer is measured by Eq. (7). If the relevance of the layer is greater than a preset threshold  $Q$ , the parameters of the layer are uploaded to the server-side aggregation, otherwise the parameters of the layer are not uploaded. In this way,

![](images/e2c7a6591cb8b6814eed2284d314f3126d594cce2689ee4102258c1d16cd86e6.jpg)  
Fig. 4. Gradient Relevance-Based Layer Clipping Method.

the accuracy and convergence speed of the model are increased to a certain extent, while the communication overhead is reduced. Fig. 4 shows a schematic diagram for the layer clipping method based on gradient correlation.

To avoid transmitting irrelevant local updates, in each iteration, each client should compare their local model with the global model to determine if their updates are relevant. However, a challenge in this regard is that global model is not known in advance until all local models are aggregated in the current iteration. To address this issue, [50] uses the global model from the previous iteration to estimate the global model in the current iteration. Specifically, given two consecutive global models  $w_{t}$  and  $w_{t + 1}$ , updated in rounds  $t$  and  $t + 1$ , respectively, their normalized differences are measured as

$$
\triangle w _ {t} = \frac {\left\| w _ {t + 1} - w _ {t} \right\|}{\left\| w _ {t} \right\|} \tag {8}
$$

where  $\parallel \cdot \parallel$  is the Euclidean parametrization of the given vector. Intuitively, the larger the normalized difference is, the larger the divergence between two sequential updates. According to the experimental verification of [34], the global model actually converges stably and smoothly. The difference between two consecutive global models is small. Therefore, we can use the global model of the previous iteration as the current global model when comparing the relevance between the local model and the global model.

Compared with the model-based approach, i.e., Eq. (3), the layer-based approach, i.e., Eq. (7), to check the relevance has many advantages. First, we can check relevance in a more fine-grained manner. Second, since the selection of parameters is layer-based, each client does not need to transmit the entire model, while the training time and communication cost can be reduced. Third, since clients only need to perturb gradients on selected layers, this can reduce the amount of noise and computational cost per client.

# 4.3.3. Gradient relevance-based layer clipping

After the layer-based parameter selection is performed in the local model, layers with higher relevance will be selected, while layers with lower relevance will be excluded. Although this scheme reduces the number of uploaded parameters to some extent, if the set threshold  $V$  is too small, it will result in all layers of the client being selected. That will

cause the problem of excessive communication cost. Therefore, we combine layer-based parameter selection with top k gradient compression. This combined scheme can achieve dual compression, which reduces the number of parameters and communication costs to a larger extent.

In a neural network, a larger gradient of the model parameters means that the current parameters are far from their local optimum and can accommodate more noise. The parameters with smaller gradients, on the other hand, need to be measured more accurately because they are close to their local optima, and adding slight perturbations to them can greatly affect the accuracy of the model. Therefore, a reasonable solution is to select the dimension with the larger absolute value of gradient among the model parameters for uploading. Therefore, we choose to upload the dimensions of the top K gradients with the maximum absolute value to reduce the total noise of the model.

Each client calculates the gradient  $g_{k}^{t}$  of the local model after obtaining the trained local model  $w_{k}^{t}$  by local iterations. Then calculates its relevance  $R(g_{j},\bar{g}_{j})$  with each layer  $j$  of the global model  $w_{t}$  according to Eq. (7). For a particular layer  $j$ , if its relevance  $R(g_{j},\bar{g}_{j})$  is greater than the set threshold  $Q$ , the layer is selected. Then layer  $j$  of the local model  $w_{k,j}^{t}$  is compressed at the current global round  $t$ . Assuming that the model parameters of this layer have  $C_j$  dimensions, i.e.,  $w_{k,j}^{t} = \{w_{k,j}^{t,1},w_{k,j}^{t,2}\dots ,w_{k,j}^{t,d}\}^{C_j}$ , the corresponding gradient is  $g_{k,j}^{t} = \{g_{k,j}^{t,1},g_{k,j}^{t,2}\dots ,g_{k,j}^{t,d}\}^{C_j}$ . The compression scheme in this paper is a top k based model compression scheme, i.e., the top k dimensions with the largest absolute value of the gradient in the  $C_j$  dimension of the model parameters are selected for uploading  $(K < C_j)$ . For the local model gradient  $g_{k,j}^{t}$  at the  $j$ th level, the gradients are ranked according to their absolute value magnitude in each dimension, i.e.

$$
g _ {k, j} ^ {\prime , t} \leftarrow \operatorname {s o r t} \left(g _ {k, j} ^ {t}\right) \tag {9}
$$

The sorting algorithm is sorted in descending order,  $g_{k,j}^{,t}$  represents the gradient after sorting, and the size of the gradient decreases according to the dimensions. After sorting, the first  $K$  dimensions are selected from the sorted  $C_j$  dimensional gradient parameters  $g_{k,j}^{,t}$  as the compressed model.

$$
\tilde {g} _ {k, j} ^ {t} \leftarrow T o p K \left(g _ {k, j} ^ {', t}\right) \tag {10}
$$

Where TopK denotes the gradient compression scheme, and only the gradient of the first  $K$  dimensions with the largest absolute value

is selected.  $\tilde{g}_{k,j}^{t}$  denotes the gradient after compression. Specifically,  $\tilde{g}_{k,j}^{t} = \{g_{k,j}^{t,1}, g_{k,j}^{t,2}, \dots, g_{k,j}^{t,K}\}^{K}$ , the compressed model  $\tilde{g}_{k,j}^{t}$  is reduced from  $C_j$  dimensions to  $K$  dimensions. Top k compression is performed using the same steps above for each layer of all clients participating in the training to obtain the compressed gradient  $\tilde{g}_{k}^{t}$ .  $\tilde{g}_{k}^{t}$  contains all layers  $j$  selected by the client and the top k gradient parameters with the largest gradient in layer  $j$ . That is, the final parameters uploaded by the client to the server are the top  $K$  parameters with the largest gradient in the selected layer.

Since the number of parameters in the neural network is in millions, the compression scheme used is extremely meaningful. On the one hand, we use a layer-based parameter selection scheme based on the relevance measure, selecting the network layers that contribute significantly to the training accuracy of the global model. After ensuring that the local model converges in the same direction as the global model, the selected layers are then compressed within the layers.  $K$  specific gradients with high importance are filtered based on the magnitude of the intra-layer gradients. The filtered gradients are finally uploaded to the server for aggregation.

For model accuracy, using compression methods can reduce model noise and improve model accuracy. For the communication cost of the model, using the compression method can improve the communication efficiency. If the model parameters are uploaded for each dimension, it will cause the problem of communication bottleneck, which eventually leads to a decrease in the communication efficiency of the model. Besides, after compressing the gradient, the waste of privacy budget is reduced because the dimensionality of injecting noise into the gradient parameters is reduced.

# 4.4. Adaptive privacy budget allocation scheme

In order to rationally allocate the limited privacy budget and train models with privacy guarantees a novel adaptive privacy budget allocation scheme is proposed. Different privacy budgets are allocated adaptively for different rounds according to the nature of the neural network. At the same time, different privacy budgets are allocated for clients with different relevance based on the relevance differences of the clients.

# 4.4.1. Privacy budget allocation scheme based on communication rounds

Unlike the traditional fixed privacy parameter settings, the approach in this paper is able to assign different privacy budgets to different communication rounds depending on the nature of the training algorithm. Intuitively, at the beginning of training, the model is relatively unstable and not yet approaching convergence. At this point, the gradient size of the model parameters will be relatively large, and as the number of iterations rises, the gradient will become smaller and smaller and eventually converge to zero. Therefore, at the beginning of optimization, the expectation of the gradient is large, and the gradient at this time can accommodate more noise; however, as the training continues to iterate, the current parameters are close to the optimal value, the gradient begins to decrease. Injecting smaller noise into the gradient at this time can also greatly damage the accuracy of the model, so the gradient parameters at this time need to be closer to the original values in order to be able to continue optimizing the model. The traditional fixed privacy budget allocation scheme assigns the same privacy budget to each iteration, which may lead to a waste of privacy budget. The adaptive privacy budget allocation scheme maximizes and makes reasonable use of the available privacy cost. Therefore, the following privacy budget allocation scheme is used in this paper to allocate different privacy budgets to different communication rounds.

$$
\epsilon^ {t} = \epsilon * \frac {t}{\sum_ {t = 1} ^ {T} t} \tag {11}
$$

where  $\epsilon$  is the total privacy budget for training,  $\epsilon^t$  is the privacy budget assigned to round  $t$ , and  $T$  is the total number of communication

rounds. Intuitively, in the early stage of optimization, the expectation of the gradient is larger, and the gradient can accommodate more noise at this time, so the privacy budget allocated in the current round can be reduced appropriately; while in the later stage of optimization, with continuous training, the gradient value becomes smaller and the trained model tends to be stable. Therefore, more privacy budget should be allocated at this stage to ensure the stability of the model. The adaptive privacy budget allocation scheme based on communication rounds can reasonably allocate the limited privacy budget to the gradients in different rounds. Compared with the traditional fixed allocation scheme, the method in this paper can reduce the overall noise amount of the model and improve the overall model accuracy to a greater extent with the same privacy preserving strength.

# 4.4.2. Privacy budget allocation scheme based on model relevance

According to previous work, the gradients of different clients are updated in different directions due to different local datasets. Therefore there is a weight difference between the local model and the global model. And this difference increases with the iterations of federated learning. Intuitively, the local model with larger differences from the global model will have a negative impact on the global model learning accuracy. In contrast, a local model with smaller differences from the global model not only improves the accuracy of the global model, but also increases the convergence speed. Specifically, this variability can be measured by the correlation measure of Eq. (7) in Section 4.3.2.

Considering the  $N$  clients involved in the federated learning training, each client has a different local model relevance. The client models with high relevance contribute better to the accuracy of the global model, while the client models with low relevance contribute less to the accuracy of the global model. Therefore, for clients with different relevances, the noise added by each client is different if the same degree of privacy preserving is maintained. This means that the adverse effect of the low-relevance client model will be greater than that of the high-relevance client model. Therefore, the ideal solution is to assign a larger privacy budget to the low-relevance client models involved in training to reduce the noise level, and a smaller privacy budget to the high-relevance client models. The formula to measure the relevance of each local model with the global model is

$$
R _ {k} (g, \bar {g}) = \beta * D _ {k} (g, \bar {g}) + \gamma * V _ {k} (g, \bar {g}) \tag {12}
$$

where  $D_{k}(g,\bar{g})$  and  $V_{k}(g,\bar{g})$  are the relevances calculated based on the gradient sign and gradient value, respectively, and  $R_{k}(g,\bar{g})$  represents the total relevance. The main difference between this formula and Eq. (7) is that this relevance calculation includes all layers, i.e., the whole model. According to the relevance metric scheme, the formula for assigning privacy budgets to local clients  $k$  with different relevance is

$$
\begin{array}{l} \alpha_ {k} ^ {t} = \frac {1 - R _ {k} ^ {t} (g , \bar {g})}{\sum_ {k = 1} ^ {m} \left(1 - R _ {k} ^ {t} (g , \bar {g})\right)} \tag {13} \\ \epsilon_ {k} ^ {t} = \epsilon^ {t} * \alpha_ {k} ^ {t} \\ \end{array}
$$

where  $1 - R_k^t(g, \bar{g})$  denotes the irrelevance of each client  $k$  at the current round  $t$ .  $\alpha_k^t$  denotes the weight of privacy budget allocated to each client  $k$  at the current round  $t$ . The higher the relevance of the clients, the higher the weight of the allocated privacy budget, and vice versa.  $\epsilon^t$  is denoted as the total privacy budget allocated for the current round.  $\epsilon_k^t$  is denoted as the privacy budget allocated to each client  $k$  at the current round  $t$ .

The relevance-based privacy budget allocation scheme adaptively allocates privacy budgets to clients based on their relevance differences. Compared with the traditional allocation scheme, this allocation scheme can adaptively inject unequal amounts of noise based on the difference between the local model and the global model. The impact of uniform noise on model accuracy is reduced, thus improving the accuracy of the model.

# 4.4.3. Privacy preserving mechanism based on local differential privacy

In the differential privacy-based federated learning framework, strict privacy guarantees can be achieved by adding differential privacy noise to the gradient parameters uploaded by the client. However, due to the high dimensionality of the parameters in the deep learning model and the multiple query iterations of federated learning, the privacy budget can be explosive. Therefore, we use a local differential privacy mechanism to perturb the model parameters. Compared with the traditional noise addition scheme, this perturbation mechanism can both provide good model accuracy and reduce the privacy budget consumption to some extent.

First, given a model with gradient parameters  $G$ , the perturbation algorithm randomizes each dimension of  $G$  and returns a perturbed gradient parameter  $G^{*}$ . Assume that  $M$  is the perturbation mechanism and for each dimension  $g \in G$ , assume that  $g \in [c - r, c + r]$ . Where  $c$  is the center of the range of  $g$  and  $r$  is the radius of that range. ( $c$  and  $r$  are set parameters, and the way they are set depends on how the gradient parameter  $g$  is clipped.) Therefore, in this paper,  $g$  is perturbed using the following LDP mechanism.

$$
G ^ {*} = M (G) = \left\{ \begin{array}{l l} c + r \cdot \frac {e ^ {\varepsilon} + 1}{e ^ {\varepsilon} - 1}, & w. p. \frac {(g - c) \left(e ^ {\varepsilon} - 1\right) + r \left(e ^ {\varepsilon} + 1\right)}{2 r \left(e ^ {\varepsilon} + 1\right)} \\ c - r \cdot \frac {e ^ {\varepsilon} + 1}{e ^ {\varepsilon} - 1}, & w. p. \frac {- (g - c) \left(e ^ {\varepsilon} - 1\right) + r \left(e ^ {\varepsilon} + 1\right)}{2 r \left(e ^ {\varepsilon} + 1\right)} \end{array} \right. \tag {14}
$$

where  $G^{*}$  is the noise weight after perturbation by the LDP mechanism and contains  $d$  dimensions. After compressing the gradient parameters of the model, the compressed gradient parameters  $\tilde{g}_k^t$  are perturbed using the perturbation mechanism of Eq. (15).

$$
\overline {{g}} _ {k, j} ^ {t} = M \left(\widetilde {g} _ {k, j} ^ {t}\right) \tag {15}
$$

where  $\overline{g}_{k,j}^{t}$  is the perturbed gradient after compression. Eventually each client uploads its perturbed gradient parameters  $\overline{g}_{k,j}^{t}$  to the server for aggregation.

# 4.4.4. Weighted aggregation based on historical information

A series of problems can also arise if the relevance threshold is set too large. Specifically, if it is set too large, it will lead to most users' overall models are cropped, and the server aggregation of incomplete local models may lead to global model sparsity, which eventually damages the global model's accuracy. Based on the above problems, we design a model aggregation method based on historical information, which takes into account not only the aggregation results of the client but also the historical parameter information of the global model in the previous round during aggregation. Considering the above issues, the server used the following approach for aggregation.

$$
\begin{array}{l} \bar {w} ^ {t + 1} = w ^ {t} - \alpha \sum_ {k = 1} ^ {m} \bar {g} _ {k} ^ {t} \tag {16} \\ w ^ {t + 1} = (1 - \beta) \bar {w} ^ {t + 1} + \beta w ^ {t} \\ \end{array}
$$

where  $w^{t}$  is the global model for the current round  $t$ ,  $\overline{w}^{t+1}$  is the updated global model after aggregating the client's gradients for the next round  $t+1$ ,  $\sum_{k=1}^{m} \overline{g}_{k}^{t}$  is the mean value of all client gradient parameters, and  $\alpha$  is the learning rate of the updated algorithm. Considering the global model of the traditional aggregation scheme, the new global model  $\overline{w}^{t+1}$  is sent down to the client for a new round of training after obtaining the aggregation results from the client.

However, the layer-based top  $\mathbf{k}$  gradient compression scheme in this paper may lead to global model sparsification if the threshold  $Q$  is set too large, which eventually damages the accuracy of the global model. Therefore, we use a weighted model aggregation scheme. As shown in Eq. (16). This scheme takes into account not only the aggregation results of the client but also the parameters of the global model in the previous round during aggregation. Specifically,  $w^{t + 1}$  is the final global model to be updated. It is a weighted combination of  $\overline{w}^{t + 1}$  and

$w^{t}$ . The respective weight of this combination is determined by the parameter  $\beta$ . The smaller  $\beta$  means that the aggregation result of the final global model  $w^{t + 1}$  is more dominated by the aggregation result of the current round model, and the global model prefers the current aggregation result. The larger  $\beta$  means that the previous round global model  $w^{t}$  dominates the aggregation result of the global model  $w^{t + 1}$ , and the global model prefers the aggregation result of the previous round. In this way, we can control the degree of bias of the global model by setting the size of  $\beta$  ( $0 < \beta < 1$ ).

# 4.5. Privacy and utility analysis

In this section, we analyze the privacy guarantees and utility costs of the approach in this paper.

Local Differential Privacy: This paper demonstrates that the proposed random noise mechanism  $M$  satisfies the requirements of LDP.

Theorem 1. Given any number  $w \in [c - r, c + r]$ . The proposed mechanism  $M$  satisfies  $\varepsilon$ -LDP in Eq. (14).

$\varepsilon, r$  affect the privacy level of the random mechanism  $M$ . Assuming that for each weight  $w \in W$  in one iteration, the true average weight is  $\dot{w} = \frac{1}{N} \sum_{k} w_{k}$ , the LDP mechanism proposed in Eq. (14) generates unbiased  $\overline{M}(w) = \frac{1}{N} \sum_{k} M(w_{k})$  in the calculation of the average weight.

Lemma 1. The zero bias in estimating the average weight, i.e.,  $E[\overline{M(w)}] = \ddot{w}$

Lemma 2. Let  $M$  be the proposed data perturbation mechanism. Given any number  $w$ , the variance of the mechanism is  $Var[(M(w))] = r^2\left(\frac{e^{\varepsilon} + 1}{e^{\varepsilon} - 1}\right)^2$

Then, for the variance of the estimated mean weight  $\overline{M(w)}$ , there are the following upper and lower bounds.

Lemma 3. Let  $\overline{M(w)}$  be the estimated average weight, and the upper and lower bounds of the estimated average weight are  $\frac{r^2(e^\varepsilon + 1)^2}{N(e^\varepsilon - 1)^2} - \frac{r^2}{N} \leq Var[\overline{M(w)}] \leq \frac{r^2(e^\varepsilon + 1)^2}{N(e^\varepsilon - 1)^2}$ .

From Lemma 3, it can be seen that with a large enough number of clients (a large  $N$ ), a large range of perturbed data (a large  $r$ ) and a small privacy cost (a small  $\varepsilon$ ) can be used to achieve low variance in the estimated average weights. Based on the above lemma, we derive the following theorem, which shows the accuracy guarantee of aggregating the average weights of all clients at the server side.

Theorem 2. For any weight  $w \in W$ , with probability at least  $1 - \beta$ ,  $|\overline{M(w)} - \ddot{w}| < O\left(\frac{r\sqrt{-\log\beta}}{\varepsilon\sqrt{N}}\right)$ .

# 5. Experiments

# 5.1. Experimental settings

In this section, we conduct experiments to verify the effectiveness and efficiency of the proposed scheme. In this paper, we evaluate the proposed CLFLDP scheme by using convolutional neural networks (CNN) and image benchmark datasets MNIST, CIFAR-10, and FashionMNIST. The standard MNIST dataset for handwritten digit recognition consists of 70,000 grayscale images of handwritten digits, including 60,000 training images and 10,000 test images, each with a size of  $28 \times 28$  and labeled with the digits 0 to 9.

The FMNIST (Fashion-MNIST) dataset is a clothing image dataset provided by Zalando, Germany, containing a dataset of 60,000 samples and a test set of 10,000 samples. Each sample is a  $28 \times 28$  grayscale image. The Fashion-MNIST dataset contains images of 10 categories: t-shirt, trouser, pullover, dress, coat, sandal, shirt, sneaker, bag, and ankle boot. The CIFAR-10 dataset is an image dataset for identifying

Table 1 Summary of main notation.  

<table><tr><td>B</td><td>Local training batch size</td></tr><tr><td>E</td><td>Local epochs</td></tr><tr><td>p</td><td>Compression rate</td></tr><tr><td>K</td><td>Number of parameters after compression</td></tr><tr><td>T</td><td>Communication rounds</td></tr><tr><td>m</td><td>Number of clients participating in training</td></tr><tr><td>ε</td><td>Privacy budget</td></tr><tr><td>C</td><td>Proportion of clients participating in training</td></tr><tr><td>N</td><td>Total number of clients</td></tr><tr><td>α</td><td>Learning rate</td></tr><tr><td>c,r</td><td>Perturbation parameters</td></tr><tr><td>Q</td><td>Relevance threshold</td></tr><tr><td>β</td><td>Weighted aggregation parameters</td></tr></table>

universal objects, compiled by Hinton's students Alex Krizhevsky and llya Sutskever. In total, there are 50,000 training samples and 10,000 test samples, including 10 categories of RGB color images. These ten categories include: airplanes, cars, birds, cats, deer, dogs, frogs, horses, boats, and trucks.

The neural network architecture of the MNIST dataset mainly consists of two convolutional layers and two fully connected layers because of the good feature extraction ability of CNN. The first convolutional layer contains 10 convolutional kernels, each with a size of 5 and a step size of 1. The CIFAR-10 dataset contains two convolutional layers and three fully connected layers. Fashion-MNIST contains two convolutional layers and one fully connected layer. In the fully connected layer, dropout is used to prevent overfitting. In each layer of the network, we use a differential privacy preserving mechanism to inject noise in the gradient to protect the client's private information. In the feedforward neural network, we use a ReLU unit and 10 classes of softmax activation functions. For the optimizer of the network, the learning rate is set to 0.01. The notation of the main parameters is outlined in Table 1.

To demonstrate the effectiveness of the algorithms proposed in this paper, we evaluate them in terms of privacy cost, accuracy, and communication cost. In our experiments, we compare the performance of the CLFLDP framework with state-of-the-art methods on three real datasets: MNIST, CIFAR-10 and Fashion-MNIST. We evaluate the performance in two aspects. Considering privacy preserving and model accuracy factors, we experimentally compare with the state-of-the-art methods FedAvg [5], SCAFFOLD [20], FedProx [19], DP-FL [27], LDPFL [17], GFL-ALDPA [18] and NbAFL [37]. Considering the communication efficiency factor, we make comparison with the state-of-the-art methods FedAvg [5], PQ [21], QSGD [22], Fedsel [23], CMFL [24], GFL-ALDPA [18] and COFEL [25].

In this paper, we use classification accuracy, communication cost, and privacy preservation strength as criteria for model evaluation. Without losing generality, we use Facebook's PyTorch to build the CNN architecture. The Python version used is 3.8.8. In addition, this paper uses a single GPU for experiments, i.e., NVIDIA GeForce RTX 2060, 16 GB, with 2176 CUDA cores for hardware acceleration.

# 5.2. Performance analysis and comparison

In this subsection, the experimental performance of this paper is shown. In this paper, the learning rate  $\alpha$  is set to 0.01, the number of communication rounds  $T$  is set to 100, the batch size  $b$  of clients is set to 10, the number of local iterations  $E$  is set to 10, and the perturbation parameter  $(c, r)$  is set to (0, 0.075). Table 2 describes the settings of the fixed parameters for conducting the experimental evaluation in this paper.

In addition to this, we obtained other settings of uncertainty parameters by conducting additional experiments. When we conducted the experiments, we found that CLFLDP performed well on the three datasets when the relevance threshold  $Q = 0.7$ , the compression rate

Table 2 Experimental parameter setup.  

<table><tr><td>Dataset</td><td>B</td><td>E</td><td>T</td><td>m</td><td>β</td><td>(c,r)</td></tr><tr><td>MNIST</td><td>10</td><td>10</td><td>10</td><td>100</td><td>0.01</td><td>(0,0.075)</td></tr></table>

$p = 0.5$ , and the weighted aggregation parameter  $\beta = 0.3$ . Therefore, in this paper, the relevance threshold  $Q$ , the compression rate  $p$ , and the weighted aggregation parameter  $\beta$  are set as described above in the default case.

Considering the randomness of the perturbation process, 10 test experiments are conducted independently in this paper, and their average values are taken as the experimental results of this paper. To evaluate the performance of different methods, different metrics are used in this paper to evaluate the experimental results, including the accuracy of the model, the privacy budget cost, and the communication overhead. In conclusion, a good and practical solution is that the trained models have high accuracy, a small privacy budget cost, and fewer communication rounds.

# 5.2.1. Performance evaluation on protection levels

To analyze the performance of the method proposed in this paper, we compared it with seven advanced methods FedAvg, SCAFFOLD, FedProx, DP-FL, LDP-FL, NbAFL, GFL-ALDPA and CLFLDP. Fig. 5 shows the variation in accuracy of each algorithm on MNIST, CIFAR-10, and Fashion-MNIST datasets. Table 3 shows the specific accuracy data of each algorithm under the same experimental settings (communication rounds  $T = 100$ , number of trained users  $m = 100$ ). Among them, FedAvg is the baseline algorithm with neither privacy-preserving nor communication compression. SCAFFOLD and FedProx are optimizations of FedAvg, aiming to improve the accuracy and convergence speed of the model. For these three algorithms (i.e., non-differential private settings (Non-DP)), the parameters set in the experiments of this paper are consistent with the benchmark settings in the original paper. DP-FL, LDP-FL, and NbAFL are algorithms with a differential privacy (DP) protection mechanism, and the parameters set in the experiments of this paper are basically consistent with the original paper. On the MNIST and Fashion-MNIST datasets, the privacy budgets of GFL-ALDPA are set to 2, and the privacy budgets of DP-FL, LDP-FL are set to 4, while the privacy budget of NbAFL is set to 6, because of the larger variance of its privacy preserving mechanism, while on the CIFAR-10 dataset, the privacy loss is larger due to the more complex neural network architecture. Therefore, the privacy budgets of GFL-ALDPA are set to 3, the privacy budgets of DP-FL and LDP-FL are set to 5.5, and the privacy budget of NbAFL is set to 6. The proposed method CLFLDP in this paper has a high level of privacy preservation and model accuracy due to its ability to have a low privacy budget setting. Therefore, the privacy budget is set to 2 on the MNIST and Fashion-MNIST datasets, and 3 on the CIFAR-10 dataset.

# (1) The impact of communication rounds on accuracy

As shown in Fig. 5(a), on the MNIST dataset, we tested the accuracy of the models by comparing seven advanced algorithms with the number of trained clients  $m$  set to 100. In the non-differential private setting (Non-DP), FedAvg, SCAFFOLD, and FedProx all achieve more than  $95\%$  classification accuracy. Among them, the performance of SCAFFOLD is more outstanding. While converging faster than other algorithms, its accuracy even reaches  $97.59\%$  (pink line). In contrast, DP-FL, LDP-FL, and NbAFL need to sacrifice a little model performance to achieve different privacy-preserving levels compared to Non-DP. Among them, DP-FL and NbAFL have similar performance. Compared to the other two algorithms, LDP-FL (blue line) and GFL-ALDPA(brown line) have faster convergence and better model accuracy, reaching  $94.36\%$  and  $94.11\%$ . As a comparison, the CLFLDP proposed in this paper has two main advantages over differential private setup (DP) and non-differential private setup (Non-DP). First, compared to the algorithms

![](images/a88e4a8fc6f7eb3f6b00d2a94db25ddac943b684160e265ba6b57506a013ef07.jpg)  
(a)

![](images/edb2970b3a7b3b04ed02404fc7f6983374bc15532a7f8161431aa6767de2d9ab.jpg)  
Fig. 5. Accuracy of each algorithm on MNIST (a), CIFAR-10 (b), and Fashion-MNIST (c) datasets. (For interpretation of the references to color in this figure legend, the reader is referred to the web version of this article.)  
(b)

![](images/5697514671e1d6ab772eb1fc5241bf07f85a7b31208968a4411d565ba6c8f714.jpg)  
(c)

Table 3 Test accuracy achieved for various scenarios.  

<table><tr><td>Dataset</td><td>FedAvg</td><td>SCAFFOLD</td><td>FedProx</td><td>DP-FL</td><td>LDP-FL</td><td>NbAFL</td><td>GFL-ALDPA</td><td>CLFLDP</td></tr><tr><td>MNIST</td><td>0.9653 ± 0.31</td><td>0.9759 ± 0.12</td><td>0.9507 ± 0.46</td><td>0.9377 ± 0.28</td><td>0.9436 ± 0.49</td><td>0.9256 ± 0.56</td><td>0.9411 ± 0.29</td><td>0.9602 ± 0.33</td></tr><tr><td>CIFAR10</td><td>0.7253 ± 0.14</td><td>0.7435 ± 0.09</td><td>0.7032 ± 0.54</td><td>0.6737 ± 0.36</td><td>0.6556 ± 0.22</td><td>0.6456 ± 0.43</td><td>0.6631 ± 0.26</td><td>0.6925 ± 0.19</td></tr><tr><td>FMNIST</td><td>0.8631 ± 0.11</td><td>0.8734 ± 0.34</td><td>0.8422 ± 0.36</td><td>0.8124 ± 0.29</td><td>0.8279 ± 0.56</td><td>0.8045 ± 0.43</td><td>0.8210 ± 0.21</td><td>0.8548 ± 0.27</td></tr></table>

DP-FL, LDP-FL, NbAFL and GFL-ALDPA with differential private setting (DP), CLFLDP is within a reasonable gap, although the convergence speed is slightly inferior. CLFLDP still achieves  $96.02\%$  accuracy even with a low privacy budget  $(\epsilon = 2)$  and high privacy preserving level. It is higher than the best DP algorithm LDP-FL  $(\epsilon = 4)$  by about 1.7 percentage points. Second, compared to the algorithms FedAvg, SCAFFOLD, and FedProx with non-differential private settings (Non-DP), the accuracy of CLFLDP is also higher than that of FedProx, although the accuracy of CLFLDP decreases. This demonstrates that CLFLDP may achieve more satisfying performance. The accuracy is closer to non-differential private setting (Non-DP) than other DP algorithms while keeping the same or even higher privacy preserving level. As shown in Fig. 5(b), the overall accuracy decreases compared to MNIST because of the more diverse features and the more complex neural network architecture of the CIFAR-10 dataset. In the non-differential private setting (Non-DP), the FedAvg, SCAFFOLD, and FedProx algorithms all perform well with a classification accuracy of over  $70\%$ . The convergence speed and model accuracy of SCAFFOLD are better than the other two algorithms. Even on complex datasets and neural network structures, SCAFFOLD can improve the convergence speed and model accuracy of client training by correcting the client-side bias problem. It achieves an accuracy of  $74.35\%$ . And in the differential private setup (DP), DP-FL (see red line) has an advantage over LDP-FL, NbAFL and GFL-ALDPA in its ability to handle complex datasets. To improve the performance of the model, DP-FL allocates adaptive rather than fixed privacy budgets to the clients. The waste of the privacy budget is reduced and the accuracy of the model is improved. Its accuracy reaches  $67.37\%$ . CLFLDP allocates the privacy budget by reducing the upload of model parameters and using model relevance. Even at high privacy preserving level  $(\epsilon = 2)$ , the model achieves  $69.25\%$  accuracy, which is only 1 percentage point less than FedProx. In addition, CLFLDP converges faster than all three algorithms of the differential privacy setting (DP). And with the same level of privacy preserving, the accuracy of CLFLDP is at least 2 percentage points higher than theirs.

We observe that the classification accuracy of SCAFFOLD reached  $87.34\%$  on the Fashion-MNIST dataset in Fig. 5(c). It is 1.1 percentage and 3.2 percentage higher than FedAvg and FedProx, respectively. Due to the noise added to the model, the accuracy of DP-FL, LDP-FL, NbAFL and GFL-ALDPA decreased compared to the non-differential privacy setting (Non-DP), reaching  $81.24\%$ ,  $82.79\%$ ,  $80.45\%$  and  $82.10\%$ , respectively. CLFLDP performed consistently on the more complex Fashion-MNIST dataset, and its convergence speed and model accuracy were higher than that of DP and lower than that of Non-DP.

Table 3 details the accuracy data of the seven algorithms and CLFLDP on MNIST, CIFAR-10, and Fashion-MNIST datasets. From this experimental data, it can be concluded that CLFLDP performs better than other DP methods in terms of model accuracy and faster convergence under the same level of privacy preserving. In addition, the model accuracy performance of CLFLDP is more stable under a low privacy budget, and even comparable to Non-DP methods. Therefore, CLFLDP performs well in terms of both privacy-preserving level and model accuracy, which can protect customer privacy and also provide good model utility.

# (2)The impact of privacy budget on accuracy

We explore various privacy budgets  $\epsilon$  (from 0.5 to 8) to demonstrate the impact of five DP algorithms on the accuracy when training on three datasets MNIST, CIFAR-10, and Fashion-MNIST respectively. We set the number of users  $m$  for training to 100 and the number of communication rounds  $T$  to 100. In Figs. 6(a) and 6(c), for the MNIST and Fashion-MNIST datasets, CLFLDP is already close to reaching convergence at  $\epsilon = 2$ , as the error caused by noise mechanisms is already relatively small at this point. DP-FL, LDP-FL, NbAFL and GFL-ALDPA reach convergence at  $\epsilon = 4$ ,  $\epsilon = 4$ ,  $\epsilon = 6$  and  $\epsilon = 4$ , respectively. This means that CLFLDP converges faster than other DP algorithms at a low privacy cost. Besides, CLFLDP has higher model accuracy than other DP algorithms with the same level of privacy preserving. On the MNIST dataset with a privacy budget  $\epsilon = 2$ , the classification accuracy of CLFLDP reaches  $95.79\%$ , which is 17 percentage points higher than that of NbAFL. On the Fashion-MNIST dataset with a privacy budget  $\epsilon = 3$ , the accuracy of CLFLDP reached  $85.32\%$ , which is 12 percentage points higher than that of NbAFL. As shown in Fig. 6(b), the advantage of CLFLDP is more obvious on a complex dataset like CIFAR-10. The convergence speed is considerably faster than other DP algorithms. Convergence is nearly reached at  $\epsilon = 3$ . Its classification accuracy can reach up to  $69.37\%$ .

CLFLDP further reduces the number of uploaded parameters by filtering the layer, and the parameters within the layer, thus reducing the amount of noise in the model and ensuring a good performance of the model. At the same time, CLFLDP assigns a privacy budget according to the model relevance of the client to reduce the difference between the local model and the global model, ensuring good accuracy and convergence speed of the model. Table 4 lists the accuracy data corresponding to different privacy budgets for the five appealed algorithms under the three datasets of MNIST, CIFAR-10, and Fashion-MNIST.

The above experiments demonstrate that the convergence and accuracy of the model of CLFLDP are close to the non-differential private

![](images/f8a8015240839465841c1ecf54723978f8fe1d537cce38d67fb81592fe3f7717.jpg)  
(a)

![](images/a3f6e792909d89af34aa7d1c0b376d9e1446a72f0a9b1430db80fee3be67ee8f.jpg)  
(b)

![](images/292cbdfaefc7b8fd9dc933bd5881f43906a305296eb07afa3c682079ff38a123.jpg)  
(c)

![](images/a44af9641d018f853b4926542b19c96f15604632b143a7f93025f4d08ae6b688.jpg)  
Fig. 6. Effect of  $\epsilon$  on the accuracy of MNIST (a), CIFAR-10 (b), and Fashion-MNIST (c) datasets.

![](images/aa93d396da8e73ebb98b0c736057b0a45e9138e376095e0c0d957f5c00a77cc5.jpg)  
(b)

![](images/5c5715a380a5b49f93a70d16d4f7309ccf221e3bee68dca95473024d22bb6a6f.jpg)  
(a)  
Fig. 7. Communication cost of communication optimization methods on MNIST (a), CIFAR-10 (b), and Fashion-MNIST (c) (increasing the number of users).  
(c)

Table 4 The impact of different privacy budgets on the accuracy of various comparison frameworks and our solution.  

<table><tr><td rowspan="2">Dataset</td><td colspan="3">DP-FL</td><td colspan="3">LDP-FL</td><td colspan="3">NbAFL</td><td colspan="3">GFL-ALDPA</td><td colspan="3">CLFLDP</td></tr><tr><td>ε = 2</td><td>ε = 4</td><td>ε = 6</td><td>ε = 2</td><td>ε = 4</td><td>ε = 6</td><td>ε = 4</td><td>ε = 6</td><td>ε = 8</td><td>ε = 2</td><td>ε = 4</td><td>ε = 6</td><td>ε = 1</td><td>ε = 2</td><td>ε = 3</td></tr><tr><td>MNIST</td><td>0.8617</td><td>0.9389</td><td>0.9363</td><td>0.8710</td><td>0.9317</td><td>0.9491</td><td>0.8910</td><td>0.9221</td><td>0.9315</td><td>0.8611</td><td>0.9360</td><td>0.9454</td><td>0.7762</td><td>0.9579</td><td>0.9551</td></tr><tr><td>CIFAR10</td><td>0.4519</td><td>0.6312</td><td>0.6718</td><td>0.4221</td><td>0.6356</td><td>0.6637</td><td>0.6178</td><td>0.6515</td><td>0.6513</td><td>0.4326</td><td>0.6324</td><td>0.6627</td><td>0.4131</td><td>0.6127</td><td>0.6937</td></tr><tr><td>FMNIST</td><td>0.7911</td><td>0.8181</td><td>0.8208</td><td>0.7931</td><td>0.8311</td><td>0.8314</td><td>0.7829</td><td>0.8106</td><td>0.8129</td><td>0.7915</td><td>0.8195</td><td>0.8260</td><td>0.6826</td><td>0.8532</td><td>0.8527</td></tr></table>

setting (Non-DP) and stronger than the other DP methods compared in this paper, even under low privacy budget and high privacy preserving strength. In addition, the accuracy of the model fluctuates less and is more robust under different privacy strengths in CLFLDP. This is mainly due to two aspects: First, the layer-based top k gradient selection compression scheme proposed in this paper greatly reduces the communication of the model and thus the noise. The model accuracy is better guaranteed. Second, we customize a personalized privacy budget for each user to make better use of the limited privacy budget, and allocate privacy budget from both global training and users perspectives, which is much more reasonable and effective. Therefore, the adaptive privacy budget allocation scheme proposed in this paper effectively improves the convergence speed and model performance by making more reasonable use of the limited privacy budget and reducing the discrepancy between the non-relevant clients and the global model.

# 5.2.2. Performance evaluation on communication cost

# (1) The impact of the number of clients on total communication costs

To analyze the communication efficiency of CLFLDP, several communication optimization algorithms are compared in this paper. Fig. 7 shows the communication cost of six communication optimization methods FedAvg, Fedsel, CMFL, COFEL, GFL-ALDPA and CLFLDP. The horizontal coordinate is the number of clients  $m$  involved in the training and the vertical coordinate is the communication cost in bytes. The communication rounds of training  $T$  are fixed at 100. On the MNIST and Fashion-MNIST datasets, the privacy budget of COFEL is set to 4, while GFL-ALDPA and CLFLDP are set to 2. On the CIFAR-10 dataset, the privacy budget of COFEL is set to 6, while GFL-ALDPA and CLFLDP are set to 3.

![](images/b2fe28ebc6ae4356a3a8c0512155fe6d7b87ef4ea3381cbfc1795e5552a9ed27.jpg)  
(a)

![](images/f1cdbb239b11b06cdea24708b9a3d26006bd5751add3bfa98992d59fbf15c7ca.jpg)  
(b)

![](images/437ce261c4948b599e8962b095360d81aa56169b90b61c5a90f8f8b39197dac6.jpg)  
(c)  
Fig. 8. Communication cost of communication optimization methods on MNIST (a), CIFAR-10 (b), and Fashion-MNIST (c) (increasing compression rate).

In FedAvg, there is no communication optimization, which is considered as the benchmark algorithm in this paper. FedSel and GFL-ALDPA screen parameters with large gradients for communication optimization. CMFL is based on relevance and screens non-relevant clients at a coarse granularity to achieve communication optimization. COFEL is an improved framework based on CMFL, which reduces communication at a fine granularity and improves communication efficiency by screening non-relevant layers. It is a more comprehensive communication optimization algorithm than CMFL. In this experiment, the experimental parameters of the five methods compared above are basically the same as the benchmark settings in the original paper. In particular, the compression rate  $p$  of Fedsel and GFL-ALDPA is set to 0.5, and the relevance threshold of CMFL and COFEL is uniformly set to 0.7 in this experiment. For better comparison, the compression rate  $p$  and relevance threshold  $Q$  of CLFLDP proposed in this paper are also set to 0.5 and 0.7, respectively.

We also observe that the communication cost of each algorithm increases linearly as the number of clients  $m$  involved in training increases in Fig. 7. For Fedsel and GFL-ALDPA, their communication cost is always half of FedAvg due to their compression rate of 0.5. CMFL is coarse-grained to filter clients for training, so its communication efficiency is better than that of the general communication compression method. COFEL is an improved fine-grained communication optimization method based on CMFL, and its communication cost is slightly less than that of CMFL. For example, as shown in Fig. 7(a), the communication cost of COFEL is  $2.94 \times 10^{6}$  bytes less than CMFL at  $m = 100$  on the MNIST dataset. CLFLDP is equivalent to the combination of Fedsel and COFEL, where the layers with high relevance are filtered first, and then top  $k$  compression is performed. Therefore, its communication efficiency is higher compared to the other five methods. At  $m = 100$ , its communication cost is only  $2.905 \times 10^{8}$ . The communication efficiency is improved by 3.01 times compared to FedAvg and 0.34 times compared to CMFL. The communication cost is much larger on the CIFAR-10 dataset. The communication cost of FedAvg even reaches  $2.474 \times 10^{9}$  at  $m = 100$ , while CLFLDP has good robustness even in more complex network architectures. The communication cost is  $9.542 \times 10^{8}$ , and the communication efficiency is improved by 2.59 times compared to FedAvg(see Fig. 7(b)). The communication cost of CLFLDP is  $4.441 \times 10^{8}$

for  $m = 100$  on the Fashion-MNIST dataset. Compared to COFEL, the communication efficiency is improved by a factor of 0.24. (see Fig. 7(c))

# (2)The impact of compression rate on total communication costs

In addition, the larger the size of the training set, the more advantageous CLFLDP is. Because CLFLDP is essentially "proportional" compression, it is not affected by the size of the training set. The convergence is stable and robust. Fig. 8 shows the communication cost of six communication optimization methods FedAvg, PQ, QSGD, Fedsel, GFL-ALDPA and CLFLDP on MNIST (a), CIFAR-10 (b), and FashionMNIST (c). The horizontal coordinate is the compression rate  $p$  and the vertical coordinate is the communication cost in bytes. The number of training communication rounds  $T$  and the number of clients  $m$  are fixed to 100. Specifically, the relevance threshold  $Q$  and the privacy budget of CLFLDP are set to 0.7 and 2 on the MNIST and Fashion-MNIST datasets, respectively. On the CIFAR-10 dataset, they are set to 0.7 and 3. PQ and QSGD are classical communication optimization algorithms based on FedAvg improvements. For better comparison, the parameter settings of this experiment are kept consistent with the original text.

In Fig. 8, FedAvg has no change in communication cost as the compression rate increases. This is because FedAvg has no communication optimization and the compression rate does not affect the communication cost. The other communication optimization algorithms have a linear increase in communication cost as the compression rate increases. This is because the higher the compression rate, the higher the number of uploaded parameters, and vice versa. In particular, the communication cost of each communication optimization algorithm is the same when the compression rate is 1, i.e., when there is no communication optimization. And CLFLDP still improves the communication efficiency. This is because CLFLDP uses a dual compression mechanism to first filter the layer with high model relevance, and then filter the parameters with high gradient values within that layer. Even when the compression rate is 1, CLFLDP can reduce the communication cost by excluding non-relevant layers.

The communication cost of CLFLDP is  $3.072 \times 10^{8}$  bytes on the MNIST dataset when  $p = 0.4$ . It is  $3.211 \times 10^{8}$  bytes less than QSGD(see Fig. 8(a)). CLFLDP behaves more consistently on the CIFAR10 dataset, and the communication efficiency is improved by 1.31 times compared to PQ when  $p = 0.2$  (see Fig. 8(b)). The communication efficiency of CLFLDP decreases compared to the MNIST dataset. When  $p = 0.5$ ,

Table 5 Effect of the communication optimization on MNIST dataset.  

<table><tr><td>Algorithm</td><td>Accuracy</td><td>Communication cost (Bytes)</td><td>ε</td></tr><tr><td>FedAvg</td><td>0.9636</td><td>8.736 × 108</td><td>Non-DP</td></tr><tr><td>PQ(p = 0.5)</td><td>0.9503</td><td>6.914 × 108(1.26×)</td><td>Non-DP</td></tr><tr><td>QSGD(p = 0.5)</td><td>0.9547</td><td>6.283 × 108(1.39×)</td><td>Non-DP</td></tr><tr><td>Fedsel(p = 0.5)</td><td>0.9518</td><td>4.368 × 108(2.0×)</td><td>Non-DP</td></tr><tr><td>CMFL(Q = 0.7)</td><td>0.9589</td><td>3.358 × 108(2.66×)</td><td>Non-DP</td></tr><tr><td>COFEL(Q = 0.7)</td><td>0.9518</td><td>3.241 × 108(2.72×)</td><td>ε = 4</td></tr><tr><td>GFL-ALDPA(p = 0.5)</td><td>0.9518</td><td>4.368 × 108(2.0×)</td><td>ε = 2</td></tr><tr><td>CLFLDP(p = 0.5, Q = 0.7)</td><td>0.9634</td><td>2.905 × 108(3.01×)</td><td>ε = 4</td></tr><tr><td>CLFLDP(p = 0.5, Q = 0.7)</td><td>0.9625</td><td>2.905 × 108(3.01×)</td><td>ε = 2</td></tr></table>

Table 6 Effect of the communication optimization on CIFAR-10 dataset.  

<table><tr><td>Algorithm</td><td>Accuracy</td><td>Communication cost (Bytes)</td><td>ε</td></tr><tr><td>FedAvg</td><td>0.7208</td><td>2.474 × 109</td><td>Non-DP</td></tr><tr><td>PQ(p = 0.5)</td><td>0.7041</td><td>1.928 × 109(1.28×)</td><td>Non-DP</td></tr><tr><td>QSGD(p = 0.5)</td><td>0.7106</td><td>1.668 × 109(1.48×)</td><td>Non-DP</td></tr><tr><td>Fedsel(p = 0.5)</td><td>0.7085</td><td>1.237 × 109(2.0×)</td><td>Non-DP</td></tr><tr><td>CMFL(Q = 0.7)</td><td>0.7153</td><td>1.145 × 109(2.16×)</td><td>Non-DP</td></tr><tr><td>COFEL(Q = 0.7)</td><td>0.7106</td><td>1.048 × 109(2.36×)</td><td>ε = 6</td></tr><tr><td>GFL-ALDPA(p = 0.5)</td><td>0.9518</td><td>0.8492 × 108(2.0×)</td><td>ε = 3</td></tr><tr><td>CLFLDP(p = 0.5, Q = 0.7)</td><td>0.7149</td><td>9.542 × 108(2.59×)</td><td>ε = 6</td></tr><tr><td>CLFLDP(p = 0.5, Q = 0.7)</td><td>0.7127</td><td>9.542 × 108(2.59×)</td><td>ε = 3</td></tr></table>

Table 7 Effect of the communication optimization on FMNIST dataset.  

<table><tr><td>Algorithm</td><td>Accuracy</td><td>Communication cost (Bytes)</td><td>ε</td></tr><tr><td>FedAvg</td><td>0.8649</td><td>1.157 × 109</td><td>Non-DP</td></tr><tr><td>PQ(p = 0.5)</td><td>0.8459</td><td>8.696 × 108(1.33×)</td><td>Non-DP</td></tr><tr><td>QSGD(p = 0.5)</td><td>0.8528</td><td>7.247 × 108(1.59×)</td><td>Non-DP</td></tr><tr><td>Fedsel(p = 0.5)</td><td>0.8492</td><td>5.785 × 108(2.0×)</td><td>Non-DP</td></tr><tr><td>CMFL(Q = 0.7)</td><td>0.8678</td><td>5.536 × 108(2.09×)</td><td>Non-DP</td></tr><tr><td>COFEL(Q = 0.7)</td><td>0.8511</td><td>4.878 × 108(2.37×)</td><td>ε = 4</td></tr><tr><td>GFL-ALDPA(p = 0.5)</td><td>0.7085</td><td>1.237 × 109(2.0×)</td><td>ε = 2</td></tr><tr><td>CLFLDP(p = 0.5, Q = 0.7)</td><td>0.8635</td><td>4.441 × 108(2.61×)</td><td>ε = 4</td></tr><tr><td>CLFLDP(p = 0.5, Q = 0.7)</td><td>0.8603</td><td>4.441 × 108(2.61×)</td><td>ε = 2</td></tr></table>

the communication efficiency is improved by 0.61 times compared to FedSel and GFL-ALDPA(see Fig. 8(c)). The above experiments show that the communication efficiency of CLFLDP is higher than the general communication optimization algorithm.

# (3)The impact of communication optimization on different datasets

Tables 5, 6, and 7 show the specific data of the communication cost of the above communication optimization algorithms on MNIST, CIFAR-10, and Fashion-MNIST when  $m = 100$ ,  $T = 100$ , respectively. The number of clients  $m$  and communication rounds  $T$  are set to 100, and the relevance threshold  $Q$  is set to 0.7. In this paper, we measure the performance of the algorithms in terms of privacy preserving, model accuracy, and communication cost.

Specifically, the accuracy and communication cost of CLFLDP on the MNIST dataset with  $\epsilon = 4$  are presented in Table 5. It can be clearly seen that the accuracy of CLFLDP reaches  $96.25\%$ . It is second only to FedAvg and outperforms other communication optimization algorithms. It even outperforms Non-DP. Compared to PQ and QSGD, the communication efficiency is substantially improved by 1.75 and 1.62 times, respectively. As a comparison, the model accuracy and communication efficiency of CLFLDP outperform COFEL at the same level of privacy preserving  $(\epsilon = 4)$ . The accuracy is improved by about 1.2 percentage points and the communication efficiency is improved by 0.29 times. In addition, even when privacy preserving strength is enhanced  $(\epsilon = 4)$ . CLFLDP can have good robustness and high stability of model accuracy of  $96.34\%$ .

By contrast, the communication efficiency of CLFLDP decreases on the CIFAR-10 dataset, but it still has high performance. Since CMFL does not have differential privacy settings, its accuracy is about 0.4 percentage points higher than COFEL. While COFEL is a fine-grained

communication optimization algorithm improved based on CMFL, its communication efficiency is slightly higher than CMFL by about 0.2 times. CLFLDP outperforms other communication optimization algorithms in terms of communication efficiency and model accuracy for  $\epsilon = 6$  and  $\epsilon = 4$  (see Table 6).

CMFL is more prominent on the Fashion-MNIST dataset. Its accuracy reaches the highest at  $86.78\%$ , which is higher than FedAvg. CMFL essentially screens clients for training and is more capable of handling moderately large datasets than other algorithms. CLFLDP, on the other hand, has slightly lower accuracy than CMFL, but has slightly higher communication efficiency than CMFL. In summary, CLFLDP obtains a good communication efficiency model by sacrificing the corresponding model performance under the same privacy preserving strength (see Table 7).

# 5.2.3. Performance evaluation summary

The above experimental results demonstrate that the CLFLDP proposed in this paper has two main advantages.

In terms of privacy preserving and model accuracy. Compared with the differential private setting (DP) algorithm, CLFLDP provides higher model accuracy and convergence speed with the same privacy preserving strength. Compared with non-differential private setting (Non-DP), CLFLDP achieves good privacy preserving by sacrificing only a little accuracy. In terms of communication efficiency. At the same level of privacy preserving, combining the two factors of communication efficiency and precision, CLFLDP performs better than other communication optimization algorithms.

In summary, our experimental results demonstrate that the proposed framework can achieve good privacy preserving while ensuring relatively high model accuracy and communication efficiency. Therefore, owing to trade-off between privacy preserving, communication efficiency and model accuracy, CLFLDP outperforms existing state-of-the-art federated learning frameworks.

# 6. Conclusion

In this paper, we propose adaptive communication efficient and differential private federated learning CLFLDP to address the balance between privacy preservation, communication efficiency and model accuracy in federated learning. Our key idea is to filter the layers with high model relevance as well as the parameters with large gradient values for uploading. We design a novel relevance calculation formula that aims to better filter the layers with high relevance. In addition, using top k gradient compression further enhances the communication efficiency, improving the convergence speed. Another key idea is that an adaptive privacy budget allocation scheme is proposed. First, a privacy budget allocation scheme based on the number of communication rounds is proposed considering with training iterations. Then, the relevance of the clients is calculated based on the relevance formula proposed in this paper. The privacy budget is allocated based on the non-relevance of the customers to reduce the overall noise of the model and improve the accuracy of the model. In addition, this paper applies local differential privacy to federated learning to protect customers' private data. We propose a weighted average aggregation scheme to solve the global sparsification problem when the relevance threshold is too large. Our theoretical analysis demonstrates the effectiveness and practicality of our proposed scheme. We further make comparisons with other existing state-of-the-art federated learning frameworks. Experiments on real datasets MNIST, CIFAR-10, and Fashion-MNIST demonstrate that our framework achieves good balance between privacy preserving, communication efficiency and model accuracy.

However, there are still many issues in the area of differential privacy preserving in federated learning need to be addressed urgently. More in-depth research can be conducted in the following aspects in the future.

Enhancing privacy preserving through Efficient Cryptographic Solutions. Uploading parameters in plain text by users in federated learning may lead to a potential risk of privacy leakage. Therefore, it is necessary to propose effective encryption schemes to protect the gradient information uploaded by users. Research in lightweight cryptography has led to the development of ciphers designed to attain high security levels, low power consumption, and low hardware complexity similar to the Advanced Encryption Standard (AES) for constrained devices [42,43]. The post-quantum cryptography algorithm, as proposed by [44-46], is characterized by a compact key length and has proven suitable for scenarios involving low-end devices with limited bandwidth and memory resources. Future endeavors may explore the integration of these lightweight cryptographic algorithms, tailored for constrained hardware devices, along with contemporary models.

Improvement of model framework. As future work, we can introduce advanced algorithms [47] for data preprocessing to deal with the typical problems of heterogeneous data distribution and imbalanced data. In addition, explore new computing architecture optimization [48,49] may be beneficial for reducing the risk of overfitting, accelerating model training, and enabling the model to better adapt to various complex data patterns.

# CRediT authorship contribution statement

Shuhong Chen: Conceptualization, Formal analysis, Funding acquisition, Investigation, Methodology, Project administration, Resources, Supervision, Writing - original draft, Writing - review & editing. Jiawei Yang: Data curation, Software, Visualization, Writing - original draft. Guojun Wang: Funding acquisition, Resources, Writing - review & editing. Zijia Wang: Writing - review & editing. Haojie Yin: Visualization, Writing - review & editing. Yinglin Feng: Software, Writing - review & editing.

# Declaration of competing interest

The authors declare that they have no known competing financial interests or personal relationships that could have appeared to influence the work reported in this paper.

# Data availability

Data will be made available on request.

# Acknowledgments

This work was supported by the Guangdong Provincial Natural Science Foundation, China under Grant No. 2022A1515011386, 2022A1515011825. The National Scholarship Fund of China under Grant No. 202308440307, the Major Program of National Natural Science Foundation of China under Grant No.62394334, the National Key Research and Development Program of China under Grant No. 2020YFB1005804, the National Natural Science Foundation of China under Grant No. 62372121, 62106055.

# References

[1] Gunasekaran Manogaran, Joel J.P.C. Rodrigues, Sergei A. Kozlov, Karthikbala Manokaran, Conditional support-vector-machine-based shared adaptive computing model for smart city traffic management, IEEE Trans. Comput. Soc. Syst. 9 (1) (2021) 174-183.  
[2] Sangyoon Lee, Dae-Hyun Choi, Federated reinforcement learning for energy management of multiple smart homes with distributed energy resources, IEEE Trans. Ind. Inform. 18 (1) (2020) 488-497.  
[3] Jiachun Li, Yan Meng, Lichuan Ma, Suguo Du, Haojin Zhu, Qingqi Pei, Xuemin Shen, A federated learning based privacy-preserving smart healthcare system, IEEE Trans. Ind. Inform. 18 (3) (2021).

[4] Praveen Kumar Muthusamy, Matthew Garratt, Hemanshu Pota, Rajkumar Muthusamy, Real-time adaptive intelligent control system for quadcopter unmanned aerial vehicles with payload uncertainties, IEEE Trans. Ind. Electron. 69 (2) (2021) 1641-1653.  
[5] Brendan McMahan, Eider Moore, Daniel Ramage, Seth Hampson, Blaise Aguera y Arcas, Communication-efficient learning of deep networks from decentralized data, in: Artificial Intelligence and Statistics, PMLR, 2017, pp. 1273-1282.  
[6] Reza Shokri, Vitaly Shmatikov, Privacy-preserving deep learning, in: Proceedings of the 22nd ACM SIGSAC Conference on Computer and Communications Security, 2015, pp. 1310-1321.  
[7] Zhibo Wang, Mengkai Song, Zhifei Zhang, Yang Song, Qian Wang, Hairong Qi, Beyond inferring class representatives: User-level privacy leakage from federated learning, in: IEEE INFOCOM 2019-IEEE Conference on Computer Communications, IEEE, 2019, pp. 2512-2520.  
[8] Luca Melis, Congzheng Song, Emiliano De Cristofaro, Vitaly Shmatikov, Exploiting unintended feature leakage in collaborative learning, in: 2019 IEEE Symposium on Security and Privacy, SP, IEEE, 2019, pp. 691-706.  
[9] Matt Fredrikson, Somesh Jha, Thomas Ristenpart, Model inversion attacks that exploit confidence information and basic countermeasures, in: Proceedings of the 22nd ACM SIGSAC Conference on Computer and Communications Security, 2015, pp. 1322-1333.  
[10] Ian Goodfellow, Jean Pouget-Abadie, Mehdi Mirza, Bing Xu, David Warde-Farley, Sherjil Ozair, Aaron Courville, Yoshua Bengio, Generative adversarial nets, Adv. Neural Inf. Process. Syst. 27 (2014).  
[11] Latanya Sweeney, K-anonymity: A model for protecting privacy, Int. J. Uncertain. Fuzziness and Knowl. Based Syst. 10 (05) (2002) 557-570.  
[12] Payman Mohassel, Yupeng Zhang, Securem!: A system for scalable privacy-preserving machine learning, in: 2017 IEEE Symposium on Security and Privacy, SP, IEEE, 2017, pp. 19-38.  
[13] Jiawei Yuan, Shucheng Yu, Privacy preserving back-propagation neural network learning made practical with cloud computing, IEEE Trans. Parallel Distrib. Syst. 25 (1) (2013) 212-221.  
[14] Cynthia Dwork, Differential privacy, in: International Colloquium on Automata, Languages, and Programming, Springer, 2006, pp. 1-12.  
[15] Bolin Ding, Janardhan Kulkarni, Sergey Yekhanin, Collecting telemetry data privately, Adv. Neural Inf. Process. Syst. 30 (2017).  
[16] Ülfar Erlingsson, Vasyl Pihur, Aleksandra Korolova, Rappor: Randomized aggregatable privacy-preserving ordinal response, in: Proceedings of the 2014 ACM SIGSAC Conference on Computer and Communications Security, 2014, pp. 1054-1067.  
[17] Lichao Sun, Jianwei Qian, Xun Chen, LDP-FL: Practical private aggregation in federated learning with local differential privacy, 2020, arXiv preprint arXiv: 2007.15789.  
[18] Jiawei Yang, Shuhong Chen, Guojun Wang, Zijia Wang, Zhiyong Jie, Muhammad Arif, GFL-ALDPA: a gradient compression federated learning framework based on adaptive local differential privacy budget allocation, Multimedia Tools Appl. (2023) 1-20.  
[19] Tian Li, Anit Kumar Sahu, Manzil Zaheer, Maziar Sanjabi, Ameet Talwalkar, Virginia Smith, Federated optimization in heterogeneous networks, Proc. Mach. Learn. Syst. 2 (2020) 429-450.  
[20] Sai Praneeth Karimireddy, Satyen Kale, Mehryar Mohri, Sashank Reddi, Sebastian Stich, Ananda Theertha Suresh, Scaffold: Stochastic controlled averaging for federated learning, in: International Conference on Machine Learning, PMLR, 2020, pp. 5132-5143.  
[21] Distributed mean estimation with limited communication, author=suresh, ananda theertha and felix, x. yu and kumar, sanjiv and mcmahan, h. brendan, in: International Conference on Machine Learning, PMLR, 2017, pp. 3329-3337.  
[22] Dan Alistarh, Demjan Grubic, Jerry Li, Ryota Tomioka, Milan Vojnovic, QSGD: Communication-efficient SGD via gradient quantization and encoding, Adv. Neural Inf. Process. Syst. 30 (2017).  
[23] Ruixuan Liu, Yang Cao, Masatoshi Yoshikawa, Hong Chen, Fedsel: Federated sgd under local differential privacy with top-k dimension selection, in: Database Systems for Advanced Applications: 25th International Conference, DASFAA 2020, Jeju, South Korea, September 24-27, 2020, Proceedings, Part I 25, Springer, 2020, pp. 485-501.  
[24] WANG Luping, WANG Wei, LI. Bo, CMFL: Mitigating communication overhead for federated learning, in: 2019 IEEE 39th International Conference on Distributed Computing Systems, ICDCS, IEEE, 2019, pp. 954-964.  
[25] Zhuotao Lian, Weizheng Wang, Chunhua Su, COFEL: Communication-efficient and optimized federated learning with local differential privacy, in: ICC 2021-IEEE International Conference on Communications, IEEE, 2021, pp. 1-6.  
[26] Yiran Li, Hongwei Li, Guowen Xu, Xiaoming Huang, Rongxing Lu, Efficient privacy-preserving federated learning with unreliable users, IEEE Internet Things J. 9 (13) (2021) 11590-11603.  
[27] Xixi Huang, Ye Ding, Zoe L Jiang, Shuhan Qi, Xuan Wang, Qing Liao, DP-FL: a novel differentially private federated learning framework for the unbalanced data, World Wide Web 23 (2020) 2529-2545.  
[28] Qiang Yang, Yang Liu, Tianjian Chen, Yongxin Tong, Federated machine learning: Concept and applications, ACM Trans. Intell. Syst. Technol. 10 (2) (2019) 1-19.

[29] Ce Ju, Ruihui Zhao, Jichao Sun, Xiguang Wei, Bo Zhao, Yang Liu, Hongshan Li, Tianjian Chen, Xinwei Zhang, Dashan Gao, et al., Privacy-preserving technology to help millions of people: Federated prediction model for stroke prevention, 2020, arXiv preprint arXiv:2006.10517.  
[30] Nicolas Aussel, Sophie Chabridon, Yohan Petetin, Combining federated and active learning for communication-efficient distributed failure prediction in aeronautics, 2020, arXiv preprint arXiv:2001.07504.  
[31] Keith Bonawitz, Vladimir Ivanov, Ben Kreuter, Antonio Marcedone, H. Brendan McMahan, Sarvar Patel, Daniel Ramage, Aaron Segal, Karn Seth, Practical secure aggregation for privacy-preserving machine learning, in: Proceedings of the 2017 ACM SIGSAC Conference on Computer and Communications Security, 2017, pp. 1175-1191.  
[32] Privacy-preserving deep learning: Revisited and enhanced, author=phong, le trieu and aono, yoshinori and hayashi, takuya and wang, lihua and moriai, shiho, in: Applications and Techniques in Information Security: 8th International Conference, ATIS 2017, Auckland, New Zealand, July 6-7, 2017, Proceedings, Springer, 2017, pp. 100-110.  
[33] Cynthia Dwork, Aaron Roth, et al., The algorithmic foundations of differential privacy, Found. Trends® Theor. Comput. Sci. 9 (3-4) (2014) 211-407.  
[34] Martin Abadi, Andy Chu, Ian Goodfellow, H. Brendan McMahan, Ilya Mironov, Kunal Talwar, Li Zhang, Deep learning with differential privacy, in: Proceedings of the 2016 ACM SIGSAC Conference on Computer and Communications Security, 2016, pp. 308-318.  
[35] Fang Dong, Xinghua Ge, Qinya Li, Jinghui Zhang, Dian Shen, Siqi Liu, Xiao Liu, Gang Li, Fan Wu, Junzhou Luo, PADP-FedMeta: A personalized and adaptive differentially private federated meta learning mechanism for aIoT, J. Syst. Archit. 134 (2023) 102754.  
[36] Wenyan Liu, Junhong Cheng, Xiaoling Wang, Xingjian Lu, Jianwei Yin, Hybrid differential privacy based federated learning for internet of things, J. Syst. Archit. 124 (2022) 102418.  
[37] Kang Wei, Jun Li, Ming Ding, Chuan Ma, Howard H. Yang, Farhad Farokhi, Shi Jin, Tony Q.S. Quek, H. Vincent Poor, Federated learning with differential privacy: Algorithms and performance analysis, IEEE Trans. Inf. Forensics Secur. 15 (2020) 3454-3469.  
[38] Timothy Stevens, Christian Skalka, Christelle Vincent, John Ring, Samuel Clark, Joseph Near, Efficient differentially private secure aggregation for federated learning via hardness of learning with errors, in: 31st USENIX Security Symposium (USENIX Security 22), 2022, pp. 1379-1395.  
[39] Wenqi Wei, Ling Liu, Jingya Zhou, Ka-Ho Chow, Yanzhao Wu, Securing distributed SGD against gradient leakage threats, IEEE Trans. Parallel Distrib. Syst. (2023).  
[40] Stacey Truex, Nathalie Baracaldo, Ali Anwar, Thomas Steinke, Heiko Ludwig, Rui Zhang, Yi Zhou, A hybrid approach to privacy-preserving federated learning, in: Proceedings of the 12th ACM Workshop on Artificial Intelligence and Security, 2019, pp. 1-11.  
[41] Meng Hao, Hongwei Li, Guowen Xu, Sen Liu, Haomiao Yang, Towards efficient and privacy-preserving federated deep learning, in: ICC 2019-2019 IEEE International Conference on Communications, ICC, IEEE, 2019, pp. 1-6.  
[42] Jasmin Kaur, Ausmita Sarker, Mehran Mozaffari Kermani, Reza Azarderakhsh, Hardware constructions for error detection in lightweight welch-gong (WG)-oriented streamcipher WAGE benchmarked on FPGA, IEEE Trans. Emerg. Top. Comput. 10 (2) (2021) 1208-1215.  
[43] Jasmin Kaur, Mehran Mozaffari Kermani, Reza Azarderakhsh, Hardware constructions for lightweight cryptographic block cipher QARMA with error detection mechanisms, IEEE Trans. Emerg. Top. Comput. 10 (1) (2020) 514-519.  
[44] Mila Anastasova, Reza Azarderakhsh, Mehran Mozaffari Kermani, Lubjana Beshaj, Time-efficient finite field microarchitecture design for Curve448 and Ed448 on cortex-M4, in: International Conference on Information Security and Cryptology, Springer, 2022, pp. 292-314.  
[45] Mila Anastasova, Reza Azarderakhsh, Mehran Mozaffari Kermani, Time-optimal design of finite field arithmetic for SIKE on cortex-M4, in: International Conference on Information Security Applications, Springer, 2022, pp. 265-276.  
[46] Mojtaba Bisheh-Niasar, Reza Azarderakhsh, Mehran Mozaffari-Kermani, Cryptographic accelerators for digital signature based on ed25519, IEEE Trans. Very Large Scale Integr. (VLSI) Syst. 29 (7) (2021) 1297-1305.  
[47] Marcin Wozniak, Michal Wieczorek, Jakub Silka, Bilstm deep neural network model for imbalanced medical data of IoT systems, Future Gener. Comput. Syst. 141 (2023) 489-499.  
[48] Marcin Wozniak, Michal Wieszorek, Jakub Silka, Deep neural network with transfer learning in remote object detection from drone, in: Proceedings of the 5th International ACM Mobicom Workshop on Drone Assisted Wireless Communications for 5G and beyond, 2022, pp. 121-126.  
[49] Marcin Wozniak, Jakub Silka, Michal Wieczorek, Deep neural network correlation learning mechanism for CT brain tumor detection, Neural Comput. Appl. (2021) 1-16.

![](images/61a7cfd3e69d74199e8148442c079a45711efe1ad82d22c57387611f1f64bf94.jpg)

Shuhong Chen is currently an Associate Professor of School of Computer Science and Cyber Engineering, Guangzhou University, China. She received her Ph.D. degree in Computer Science from Central South University, China. She was a visiting scholar at the University of Florida, USA. Dr.Shuhong Chen has published more than 50 Journal and Conference papers. Her research is supported by National Natural Science Foundation of China, Guangdong Provincial Natural Science Foundation of China. She has served as Publicity Chairs for UbiSec 2021 General Chair for UubiSafe from 2017 through 2019, Workshop/Special Session Chair for UIC2019, Organizing Chair for SpaCCS 2017, IEEE ISPA 2017, and IUCC 2017. Her research interests include network security, privacy preserving, artificial intelligence and complex networks.

![](images/07c28d057568d1be1728425a46e55f7986e0056306bfc03bec9d18414aec539c.jpg)

Jiawei Yang received his master's degree from Guangzhou University in 2023. His research interests include federated learning, privacy-preserving and differential privacy. He has published 1 paper in academic journals, 2 patents in state patent office.

![](images/21acb98f4903dfed345130c5e4cfdb5fa880216d57f4df8d3450ee6305b3f1d8.jpg)

Guojun Wang received B.Sc. degree in Geophysics, M.Sc. degree in Computer Science, and Ph.D. degree in Computer Science, at Central South University, China. He is a Pearl River Scholarship Distinguished Professor of Higher Education in Guangdong Province, a Doctoral Supervisor of School of Computer Science and Cyber Engineering, Guangzhou University, China, and the Director of Institute of Computer Networks at Guangzhou University. He has been listed in Chinese Most Cited Researchers (Computer Science/Cyberspace Security) by Elsevier in the past 9 consecutive years (2014-2022). His h-index is 66 (as of the date November 8, 2023). His research interests include artificial intelligence, big data, cloud computing, Internet of things, blockchain, risk evaluation, trustworthy/dependable computing, network security, privacy preserving, recommendation systems, smart cities, and medical information systems. He has published more than 400 technical papers and books/chapters in the above areas, including top international journals and top international conferences.

![](images/e51b263ebc7a8292644fff9fdc967a74e5009aa03066c1d51760d4625dbbf017.jpg)

Zi-Jia Wang (S'15-M'20) received the Bachelor's degree in automation and the Ph. D degree in computer science in 2015 and 2020, respectively, from Sun Yat-Sen University, Guangzhou, China. He is currently an associate professor with the School of Computer Science and Cyber Engineering, Guangzhou University, Guangzhou, China. His current research interests include evolutionary computation algorithms like differential evolution, particle swarm optimization, and their applications in design and optimization such as cloud computing resources scheduling.

![](images/b4226e24cd9b6afe68f3693a9c2b2d74fcaf7a98de12b89d387c8e9bd80b6d0e.jpg)

Haojie Yin is currently a postgraduate student of School of Computer Science and Cyber Engineering, Guangzhou University, China. Major in Computer Science and Network Engineering. He received his bachelor degree in Network Engineering from Nanyang Institute of Technology. His primary research interests include network security and blockchain technologies.

![](images/16fc2269fd4d539b08b15f3eb38702b04a314c6e82b522e0174c44cb20a2052a.jpg)

Yinglin Feng is currently a undergraduate student of School of Computer Science and Cyber Engineering, Guangzhou University, China. Major in computer science and technology. Her research interests include federated learning, privacy preserving, and network security.