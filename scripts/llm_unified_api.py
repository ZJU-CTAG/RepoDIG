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

import subprocess, psutil
def execution_tests(test, project_path):
    command = "source myenv/bin/activate && python -m pytest " + test
    process = subprocess.Popen(['bash', '-c', command], cwd=project_path, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    try:
        proc = psutil.Process(process.pid)
        stdout, stderr = process.communicate(timeout=60)
        print(stdout, stderr)
        while True:
            return_code = process.poll()
            if return_code is not None:
                break
        
        if process.returncode != 0:
            return False, stdout + "\n" + stderr
        return True, ""
    except Exception as e:
        print("Exception:", e)
        if process.poll() is None:
            process.terminate()
            process.wait()
        return False, f"Exception: {str(e)}"
    finally:
        if process.poll() is None:
            process.terminate()
            process.wait()

def verify(generated_input, test_data, sample, test, project_path):
        test_file = test_data['test_path'][1:]
        start_line = test_data['start_line']
        end_line = test_data['end_line']
        replace_line = sample['replace_line']
        sample = sample['sample']
        test_path = os.path.join(os.path.join(os.getcwd()), test_file)
        try:
            if '```' in generated_input:
                input_ = generated_input.strip().split('```')[1]
                input_ = input_.split('\n')[1:-1]
            else:
                input_ = generated_input.split('\n')
        except:
            return False, "Cannot extract the generated input."
        if not input_:
            return False, "Cannot extract the generated input."
        indent = len(sample.split('\n')[replace_line].rstrip()) - len(sample.split('\n')[replace_line].strip())
        least_indent = min([len(e.rstrip())-len(e.strip()) for e in input_])
        indents = [len(e.rstrip())-len(e.strip()) - least_indent + indent for e in input_]
        # print(indent)
        input_ = [' '*indent+e.strip() for e, indent in zip(input_, indents)]
        print('\n'.join(input_))
        new_test = sample.split('\n')[:replace_line] + input_ + sample.split('\n')[replace_line+1:]
        print('\n'.join(new_test))

        with open(test_path, 'r') as f:
            original_file = f.read()
        with open(test_path, 'w') as f:
            new_file = original_file.split('\n')[:start_line] + new_test + original_file.split('\n')[end_line:]
            f.write('\n'.join(new_file))
        success, msg = execution_tests(test, project_path)
        with open(test_path, 'w') as f:
            f.write(original_file)
        return success, msg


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
exist_results = []
if not os.path.exists(f'LLM_results/unified_{model}.jsonl'):
    with open(f'LLM_results/unified_{model}.jsonl', 'w'):
        pass
with open(f'LLM_results/unified_{model}.jsonl') as f:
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
                test_data = data[repo][namespace]['tests'][test]
                sample = test_data['samples'][idx]
                test_content = sample['sample']
                test_file = os.path.join(os.path.join(os.getcwd()), test_data['test_path'][1:])
                test_lines = (test_data['start_line'], test_data['end_line'])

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
                relevant_context = "[Relevant Context:\n\n" + '\n\n'.join(context[:3]) + "\n\n]"
                prompt = f"""{relevant_context}\n\nReplace the line containing `__FILL_ME__` with one or more lines of code that enable the test to pass.\n```\n{code_snippet}\n\n{test_content}\n```\nLet’s think step by step."""
                results = query([{
                    "role": "user",
                    "content": prompt
                }], n=5)
                answers = [result.message.content.strip() for result in results]
                final_results = []
                Success = False
                for answer in answers:
                    if Success:
                        break
                    original_instruction = [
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
                    results = query(original_instruction, n=1)
                    answer = results[0].message.content
                    n = 5
                    while n > 0:
                        instruction = original_instruction.copy()
                        try:
                                    for i in range(n):
                                        verification, msg = verify(answer, test_data, sample, test, project_path)
                                        print(verification, msg)
                                        if verification:
                                            Success = True
                                            break
                                        else:
                                            instruction.append(
                                                {
                                                    "role": "assistant",
                                                    "content": answer
                                                })
                                            instruction.append(
                                                {
                                                    "role": "user",
                                                    "content": f"The generated input did not cause the test to pass. Below is the test execution output:\n\n{msg}\n\nNow regenerate only the replacement code lines in a Python code block without any other word (you may provide multiple lines; do not provide the entire test)."
                                                }
                                            )
                                            answer =  query(instruction, n=1)[0].message.content.strip()
                                    break
                        except Exception as e:
                                    print(str(e))
                                    n -= 1
                                    continue
                    final_results.append(
                                {
                                    "instruction": instruction,
                                    "final_answer": answer
                                }
                            )
                    print(answer)

                with open(f"LLM_results/unified_{model}.jsonl", 'a') as f:
                    f.write(json.dumps(
                        {
                            "repo": repo,
                            "namespace": namespace,
                            "test": test,
                            "llm_generation": final_results,
                            "idx": idx
                        }
                    )+'\n')