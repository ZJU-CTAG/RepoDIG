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

from rank_bm25 import BM25Okapi

def bm25_query(query, corpus, top_k=3):
    bm25 = BM25Okapi([c['code'].split() for c in corpus])
    scores = bm25.get_scores(query.split())
    top_n = sorted(enumerate(scores), key=lambda x: x[1], reverse=True)[:top_k]
    return [corpus[i]['code'] for i, score in top_n]

import ast

def extract_signature_from_range(file_path: str, start_line: int, end_line: int):
    with open(file_path, "r", encoding="utf-8") as f:
        source = f.read()

    try:
        tree = ast.parse(source, filename=file_path)
        ast.increment_lineno(tree, n=0)  # Ensure end_lineno exists

        class TargetFunctionFinder(ast.NodeVisitor):
            def __init__(self):
                self.signature = None

            def visit_FunctionDef(self, node):
                if node.lineno == start_line and node.end_lineno == end_line:
                    self.signature = self._format_signature(node)
                self.generic_visit(node)

            def visit_AsyncFunctionDef(self, node):
                if node.lineno == start_line and node.end_lineno == end_line:
                    self.signature = self._format_signature(node)
                self.generic_visit(node)

            def _format_signature(self, node):
                args = [arg.arg for arg in node.args.args]
                defaults = ["=" + ast.unparse(d) for d in node.args.defaults]
                args_with_defaults = []
                num_plain = len(args) - len(defaults)
                for i, arg in enumerate(args):
                    if i >= num_plain:
                        args_with_defaults.append(arg + defaults[i - num_plain])
                    else:
                        args_with_defaults.append(arg)
                return f"{node.name}({', '.join(args_with_defaults)})"

        finder = TargetFunctionFinder()
        finder.visit(tree)
        return finder.signature

    except (SyntaxError, UnicodeDecodeError) as e:
        print(f"Failed to extract signature from {file_path} {start_line} {end_line}: {e}")
        return None


import json, os
with open('samples.json', 'r') as f:
    data = json.load(f)
if not os.path.exists(f'LLM_results/RAG_{model}.jsonl'):
    with open(f'LLM_results/RAG_{model}.jsonl', 'w'):
        pass
exist_results = []
with open(f'LLM_results/RAG_{model}.jsonl') as f:
    for line in f.readlines():
        exist_results.append(json.loads(line))
for repo in data:
    project_path = os.path.join(os.getcwd(), f"Source_Code/{repo}")
    root_path = os.path.join(os.getcwd(), "Source_Code")

    with open(os.path.join(root_path, f'{repo}.json')) as f:
        corpus = json.load(f)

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
                print(repo, namespace, test, idx)
                test_data = data[repo][namespace]['tests'][test]
                sample = test_data['samples'][idx]
                test_content = sample['sample']
                test_file = os.path.join(os.path.join(os.getcwd()), test_data['test_path'][1:])
                test_lines = (test_data['start_line'], test_data['end_line'])
                print(os.path.join(root_path,file), lines[0], lines[-1])
                target_function_sig = extract_signature_from_range(os.path.join(root_path,file), lines[0], lines[-1])
                filter_corpus = []
                for c in corpus:
                    if c['path'].startswith('test'):
                        if test_data['test_path'][len('/Source_Code/'):] != repo + '/' + (c['path'] + '/' if c['path'] != '' else '') + c['file']:
                            filter_corpus.append(c)
                        else:
                            if len(test.split('::')) > 2:
                                if '.'.join(test.split('::')[1:-1]) != c['class'] or test.split('::')[-1] != c['signature'].split('(')[0]:
                                    filter_corpus.append(c)
                            else:
                                if test.split('::')[-1] != c['signature'].split('(')[0]:
                                    filter_corpus.append(c)
                    else:
                        if file != repo + '/' + (c['path'] + '/' if c['path'] != '' else '') + c['file']:
                            filter_corpus.append(c)
                        elif target_function_sig != c['signature']:
                            filter_corpus.append(c)
                        else:
                            module = file[:-3].replace('/','.')
                            for i in range(len(module)):
                                if module[i:] == namespace[:len(module) - i]:
                                    overlap = module[i:]
                                    break
                            class_f = namespace[len(overlap)+1:]
                            if '.' in class_f:
                                if not c['class'] or c['class'] != '.'.join(class_f.split('.')[:-1]):
                                    filter_corpus.append(c)
                            else:
                                if c['class']:
                                    filter_corpus.append(c)


                print(target_function_sig)
                print(len(filter_corpus)-len(corpus))
                assert(len(filter_corpus) == len(corpus)-2)
                # continue
                context = bm25_query(test_content, filter_corpus)
                # 3-shot
                n = 3
                while n > 0:
                    try:
                        if n == 0:
                            prompt = f"""Replace the line containing `__FILL_ME__` with one or more lines of code that enable the test to pass.\n```\n{code_snippet}\n\n{test_content}\n```\nPlease output only the replacement code lines in a Python code block without any other word (you may provide multiple lines; do not provide the entire test)."""
                        else:
                            relevant_context = "[Relevant Context:\n\n" + '\n\n'.join(context[:n]) + "\n\n]"
                            prompt = f"""{relevant_context}\n\nReplace the line containing `__FILL_ME__` with one or more lines of code that enable the test to pass.\n```\n{code_snippet}\n\n{test_content}\n```\nPlease output only the replacement code lines in a Python code block without any other word (you may provide multiple lines; do not provide the entire test)."""
                        instruction = [{
                            "role": "user",
                            "content": prompt
                        }]
                        results = query(instruction, n=5)
                        answers = [result.message.content.strip() for result in results]
                        final_results = []
                        for answer in answers:
                                final_results.append(
                                    {
                                        "instruction": instruction,
                                        "final_answer": answer
                                    }
                                )
                                print(answer)
                        break
                    except Exception as e:
                        print(str(e))
                        n -= 1
                        continue

                

                with open(f"LLM_results/RAG_{model}.jsonl", 'a') as f:
                    f.write(json.dumps(
                        {
                            "repo": repo,
                            "namespace": namespace,
                            "test": test,
                            "llm_generation": final_results,
                            "idx": idx
                        }
                    )+'\n')