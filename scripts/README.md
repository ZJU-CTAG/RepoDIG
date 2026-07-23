# Overall
These scripts are used to invoke LLMs for generating directed test inputs under different strategies.

Before running the scripts, please prepare the benchmark `RepoDIGBench` by following the setup instructions and scripts provided in the `../Benchmark` folder.
The benchmark repositories should be placed under the path: `./Source_Code/{repos}`.

- llm_{strategy}_api.py
Generate directed test inputs under the `strategy`, e.g., `llm_unified_api.py` for Unified.
Remember to set the api key of OPENAI, or rewrite the `query` function for your favoured LLMs.
Results will be stored in `LLM_results`.

- extract_functions.py
Extract methods and tests from repositories as corpus for RAG.

- evaluate_llm.py
Evaluate results of different LLMs under different strategies, assuming results in `LLM_results`.

- evaluate_llm_pass.py
Evaluate pass rate of different LLMs with Unified strategies under different setting of Overall Attempts & Dialog Iterations (Figure 6) as well as their error types, assuming results in `LLM_results`.

- evaluate_llm_fail.py
Collect error types of GPT-4o under different strategies (Figure4(b)), assuming results in `LLM_results`.