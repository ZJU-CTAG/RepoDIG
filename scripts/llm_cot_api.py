import argparse
parser = argparse.ArgumentParser()
parser.add_argument('--model', type=str, default="gpt-4o-2024-08-06")
args = parser.parse_args()

model = args.model
# model = "gpt-4o-2024-08-06"
# model = "gpt-3.5-turbo-0125"
# model = "o1-2024-12-17"
# model = "o3-mini"

import os
from openai import OpenAI
def query(messages, n=5, seed=42, temperature=0.1):
        client = OpenAI(
                api_key="",     # TO FILL HERE
                base_url="",    # TO FILL HERE
            )
        completion = client.chat.completions.create(
                model=model,
                messages=messages,
                temperature=temperature,
                n=n,
                top_p=0.95 if not model.startswith('o') else 1.0,   # o1 and o3-mini do not support top_p
                seed=seed,
            )
        return completion.choices

import json, os
with open('samples.json', 'r') as f:
    data = json.load(f)
if not os.path.exists(f'LLM_results/COT_{model}.jsonl'):
    with open(f'LLM_results/COT_{model}.jsonl', 'w'):
        pass
exist_results = []
with open(f'LLM_results/COT_{model}.jsonl') as f:
    for line in f.readlines():
        exist_results.append(json.loads(line))
for repo in data:
    project_path = os.path.join(os.getcwd(), f"Source_Code/{repo}")
    root_path = os.path.join(os.getcwd(), "Source_Code")
    for namespace in data[repo]:
        file = data[repo][namespace]['completion_path']
        lines = data[repo][namespace]['signature_position'] + data[repo][namespace]['body_position']
        with open(os.path.join(root_path,file)) as f:
            code_snippet = '\n'.join(f.read().split('\n')[lines[0]-1:lines[-1]])
        for test in data[repo][namespace]['tests']:
            for idx in data[repo][namespace]['tests'][test]['samples']:
                exist = False
                for result in exist_results:
                    if 'repo' in result and result['repo'] == repo and result['namespace'] == namespace and result['test'] == test and result['idx'] == idx:
                        exist = True
                        break
                if exist:
                    continue

                test_data = data[repo][namespace]['tests'][test]
                sample = test_data['samples'][idx]
                test_content = sample['sample']
            
                prompt = f"""Replace the line containing `__FILL_ME__` with one or more lines of code that enable the test to pass.\n```\n{code_snippet}\n\n{test_content}\n```\nLet’s think step by step."""
                instruction = [{
                    "role": "user",
                    "content": prompt
                }]
                results = query(instruction, n=5)
                final_results = []
                answers = [result.message.content.strip() for result in results]
                for answer in answers:
                        instruction = [
                            {
                                "role": "user",
                                "content": prompt
                            },
                            {
                                "role": "assistant",
                                "content": answer
                            },
                            {
                                "role": "user",
                                "content": "Please output only the replacement code lines in a Python code block without any other word (you may provide multiple lines; do not provide the entire test)."
                            }
                        ]
                        results = query(instruction, n=1)
                        final_answer = results[0].message.content
                        final_results.append(
                            {
                                "instruction": instruction,
                                "final_answer": final_answer
                            }
                        )
                        print(final_answer)

                with open(f"LLM_results/COT_{model}.jsonl", 'a') as f:
                    f.write(json.dumps(
                        {
                            "repo": repo,
                            "namespace": namespace,
                            "test": test,
                            "llm_generation": final_results,
                            "idx": idx
                        }
                    )+'\n')