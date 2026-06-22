# Using qtachyon with the D-Wave Ocean SDK

This guide describes how to import compiled `qtachyon` artifacts into the **D-Wave Ocean SDK** to run on physical QPUs.

## 1. Importing serialized BQMs

During the encoder phase, `qtachyon` writes `bqm.dimod`. This file can be read directly by Ocean:

```python
import dimod
from dwave.system import DWaveSampler, EmbeddingComposite

# 1. Load the compiled BQM
with open("qubo_build/bqm.dimod", "rb") as f:
    bqm = dimod.BinaryQuadraticModel.from_file(f)

# 2. Set up QPU sampler (requires environment credentials)
sampler = EmbeddingComposite(DWaveSampler())

# 3. Sample from the QPU
sampleset = sampler.sample(bqm, num_reads=1000)

# 4. Print results
print(sampleset.first)
```

## 2. Converting Sparse Matrices

Alternatively, you can load the upper-triangular Q-matrix directly from `Q.npz` using SciPy and convert it to a dictionary structure:

```python
import scipy.sparse as sp

# Load sparse matrix
Q_sparse = sp.load_npz("qubo_build/Q.npz")
Q_dict = Q_sparse.todok()

# Pass directly to dimod or dwave sampler
import dimod
bqm = dimod.BinaryQuadraticModel.from_qubo(Q_dict)
```
