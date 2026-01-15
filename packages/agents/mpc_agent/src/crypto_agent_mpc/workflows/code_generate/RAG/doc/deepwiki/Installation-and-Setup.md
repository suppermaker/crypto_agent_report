# Installation and Configuration

> **Relevant source files**
> * [.gitignore](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/.gitignore)
> * [LICENSE](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/LICENSE)
> * [README.md](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/README.md)
> * [tutorials/Tutorial_0_Before_Starting.ipynb](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/tutorials/Tutorial_0_Before_Starting.ipynb)
> * [tutorials/Tutorial_1_Ring_Tensor.ipynb](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/tutorials/Tutorial_1_Ring_Tensor.ipynb)

This document provides detailed instructions for installing the NssMPClib library and configuring it for use in secure multi-party computation tasks. It covers the installation process, dependency management, configuration file setup, and auxiliary parameter generation required before using the library's functionality.

For information on using the library after installation, see [Tutorial Overview](/XidianNSS/NssMPClib/8.2-secret-sharing-tutorials). For details about the library's architecture, see [NssMPClib Overview](/XidianNSS/NssMPClib/1-nssmpclib-overview).

## 1. Prerequisites

Before installing NssMPClib, ensure your system meets the following requirements:

* Python 3.6 or higher
* PyTorch >= 1.8.0 (PyTorch 2.3.0 is recommended)
* C++ compiler (for compiling the external dependency csprng)
* CUDA toolkit (optional, for GPU acceleration)

For tutorials and examples, you'll also need:

* IPython
* Jupyter Notebook

Sources: [README.md L10-L20](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/README.md#L10-L20)

## 2. Installation Process

### 2.1 Basic Installation

NssMPClib can be installed using pip:

```
pip install .
```

This command should be run from the root directory of the repository after cloning it from GitHub.

### 2.2 Installation Workflow

```mermaid
flowchart TD

A["Clone Repository"]
B["Install Dependencies"]
C["Run pip install ."]
D["Installation Complete"]
E["Install C++ Compiler/CUDA Toolkit"]
F["Generate Auxiliary Parameters"]
G["Configure System"]
H["Ready to Use NssMPClib"]

A --> B
B --> C
C --> D
C --> E
E --> C
D --> F
F --> G
G --> H
```

### 2.3 Troubleshooting Common Issues

If the installation fails with errors related to the external dependency csprng, it may be due to:

* Missing C++ compiler
* Missing CUDA toolkit (if GPU support is needed)

In such cases, install the required components and retry the installation.

Sources: [README.md L10-L20](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/README.md#L10-L20)

## 3. Configuration System

NssMPClib uses a configuration file to define various operating parameters. The configuration file is automatically generated at the user's home directory:

* Linux/Unix: `/home/{username}/config.json`
* macOS: `/Users/{username}/config.json`
* Windows: `C:\Users\{username}\config.json`

### 3.1 Configuration Structure

```mermaid
flowchart TD

A["config.json"]
B["Network Settings"]
C["Computation Parameters"]
D["Storage Paths"]
B1["Party Addresses"]
B2["Connection Ports"]
B3["Protocol Settings"]
C1["Security Parameters"]
C2["Precision Settings"]
C3["Performance Optimization"]
D1["Auxiliary Parameter Path"]
D2["Model Storage"]
D3["Log Directories"]

A --> B
A --> C
A --> D
B --> B1
B --> B2
B --> B3
C --> C1
C --> C2
C --> C3
D --> D1
D --> D2
D --> D3
```

Further details about specific configuration parameters can be found in the API documentation in the config section.

Sources: [tutorials/Tutorial_0_Before_Starting.ipynb L109-L113](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/tutorials/Tutorial_0_Before_Starting.ipynb#L109-L113)

## 4. Auxiliary Parameter Generation

Before using NssMPClib for secure computation, you need to generate auxiliary parameters. These parameters are essential for various cryptographic operations and protocols implemented in the library.

### 4.1 Parameter Generation Process

The auxiliary parameters are stored in a directory structure under the user's home directory:

* Linux/Unix: `/home/{username}/.NssMPClib/data/`
* macOS: `/Users/{username}/.NssMPClib/data/`
* Windows: `C:\Users\{username}\.NssMPClib\data\`

To generate the parameters, you can run the script:

```
python ./debug/offline_parameter_generation.py
```

Alternatively, you can generate parameters programmatically:

```javascript
from NssMPC.crypto.aux_parameter import *

# Set the number of parameters to generate
gen_num = 100

# Generate various types of parameters
AssMulTriples.gen_and_save(gen_num, saved_name='2PCBeaver', num_of_party=2, type_of_generation='TTP')
RssMulTriples.gen_and_save(gen_num)
GrottoDICFKey.gen_and_save(gen_num)
# ... other parameter types
```

### 4.2 Types of Auxiliary Parameters

```mermaid
flowchart TD

Root["Auxiliary Parameters"]
Triples["Beaver Triples"]
FSSKeys["Function Secret Sharing Keys"]
LUTKeys["Look-Up Table Keys"]
TruncParams["Truncation Parameters"]
OtherParams["Other Parameters"]
Trip1["AssMulTriples (2-party)"]
Trip2["AssMulTriples (3-party)"]
Trip3["BooleanTriples"]
Trip4["RssMulTriples"]
FSS1["GrottoDICFKey"]
FSS2["DICFKey"]
FSS3["SigmaDICFKey"]
FSS4["VSigmaKey"]
FSS5["VOSKey"]
LUT1["GeLUKey"]
LUT2["TanhKey"]
LUT3["ReciprocalSqrtKey"]
LUT4["DivKey"]
Trunc1["Wrap"]
Trunc2["RssTruncAuxParams"]
Other1["B2AKey"]
Other2["MACKey"]

Root --> Triples
Root --> FSSKeys
Root --> LUTKeys
Root --> TruncParams
Root --> OtherParams
Triples --> Trip1
Triples --> Trip2
Triples --> Trip3
Triples --> Trip4
FSSKeys --> FSS1
FSSKeys --> FSS2
FSSKeys --> FSS3
FSSKeys --> FSS4
FSSKeys --> FSS5
LUTKeys --> LUT1
LUTKeys --> LUT2
LUTKeys --> LUT3
LUTKeys --> LUT4
TruncParams --> Trunc1
TruncParams --> Trunc2
OtherParams --> Other1
OtherParams --> Other2
```

#### 4.2.1 Beaver Triples

Used for secure multiplication in various sharing schemes:

* Two-party arithmetic secret sharing
* Three-party arithmetic secret sharing
* Boolean secret sharing
* Replicated secret sharing

#### 4.2.2 Function Secret Sharing Keys

Used for comparison methods and distributed functions:

* DICFKey, GrottoDICFKey, SigmaDICFKey (for DICF comparison methods)
* VSigmaKey (for verifiable sigma)
* VOSKey (for oblivious selection)

#### 4.2.3 Look-Up Table Keys

Used for non-linear function approximation:

* GeLUKey (for GeLU activation)
* TanhKey (for Tanh activation)
* ReciprocalSqrtKey (for square root reciprocal)
* DivKey (for division operations)

#### 4.2.4 Truncation Parameters

Used for fixed-point arithmetic operations:

* Wrap (for general truncation)
* RssTruncAuxParams (for RSS truncation)

#### 4.2.5 Other Parameters

* B2AKey (for boolean to arithmetic conversion)
* MACKey (for message authentication)

Sources: [tutorials/Tutorial_0_Before_Starting.ipynb L15-L103](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/tutorials/Tutorial_0_Before_Starting.ipynb#L15-L103)

## 5. Verification and Testing

After installation and configuration, you can verify that everything is working correctly by running a simple test.

### 5.1 Running Jupyter Notebooks

To utilize the tutorials, install Jupyter:

```
conda install ipython jupyter
```

Then navigate to the `tutorials` directory and run any of the notebook files to test functionality.

### 5.2 Debug Utilities

NssMPClib provides utilities for debugging and performance measurement:

```javascript
# Time measurement utility
from NssMPC.common.utils import get_time
result = get_time(some_function, *args)

# Communication cost measurement
from NssMPC.common.utils import comm_count
result = comm_count(communicator, some_function, *args)
```

Sources: [README.md L22-L55](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/README.md#L22-L55)

 [tutorials/Tutorial_0_Before_Starting.ipynb L123-L161](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/tutorials/Tutorial_0_Before_Starting.ipynb#L123-L161)

## 6. Next Steps

After successful installation and configuration, proceed to:

1. Complete the tutorial series, starting with "Tutorial_0_Before_Starting.ipynb"
2. Experiment with basic data structures (RingTensor)
3. Explore secret sharing schemes (Arithmetic and Replicated)
4. Learn how to implement secure computation protocols

For a complete list of available tutorials, see [Tutorial Overview](/XidianNSS/NssMPClib/8.2-secret-sharing-tutorials).

Sources: [README.md L22-L55](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/README.md#L22-L55)