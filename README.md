# Overall
It is the replication package for the ICSE submission `LLM-Based Directed Input Generation for Repositories`.
It contains the benchmark RepoDIGBench, the implementation of our proposed approach RepoDIG, and the experimental results, to support reproducibility.

# File Structure
## Benchmark
Instructions for constructing repository-level DIG benchmark, RepoDIGBench, from any repository-level code benchmark or a collection of raw repositories with function-test pairs (select a target function and collect all test cases that invoke it), taking EvoCodeBench as an example.

## scripts
Scripts to invoke LLMs with different strategies and evaluate their results.
Implementation of RepoDIG is `python llm_unified_api.py --model {LLM}`, gpt-4o-2024-08-06 as default LLM.

## Experimental_results
### RQ1
Results and scripts to reproduce the Table3 in RQ1.

### RQ2
Complete examples used in RQ2 to illustrate limitations of CrossHair/LLMSym.

### RQ3
Results and scripts to reproduce the Tables and Figures in RQ3.

### RQ4
Guidance for using RepoDIG to improve CoverUp on the CM (CodaMosa) dataset and corresponding artifacts.