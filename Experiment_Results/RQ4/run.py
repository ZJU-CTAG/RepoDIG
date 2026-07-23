model = "gpt-4o-2024-05-13"

import os
from openai import OpenAI
def query(messages, seed=42):
        client = OpenAI(
                api_key="",     # TO FILL HERE
                base_url="",    # TO FILL HERE
            )
        completion = client.chat.completions.create(
                model=model,
                messages=messages,
                temperature=0,
                seed=seed,
            )
        return completion.choices[0].message.content.strip()

import ast

def get_functions_with_lines(file_path, target_lines):
    with open(file_path, "r", encoding="utf-8") as f:
        source = f.read()
    tree = ast.parse(source)
    lines = source.splitlines()
    results = []

    for node in tree.body:
        if isinstance(node, ast.FunctionDef):
            start = node.lineno
            end = getattr(node, "end_lineno", None) or start + len(node.body)
            if any(start <= line <= end for line in target_lines):
                results.append((node.name, "\n".join(lines[start - 1:end]), start, end))

        elif isinstance(node, ast.ClassDef):
            for item in node.body:
                if isinstance(item, ast.FunctionDef):
                    start = item.lineno
                    end = getattr(item, "end_lineno", None) or start + len(item.body)
                    if any(start <= line <= end for line in target_lines):
                        results.append((f"{node.name}.{item.name}", "\n".join(lines[start - 1:end]), start, end))

    return results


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

def verify(answer, repo, test):
        generated_input = answer
        try:
            if '```' in generated_input:
                input_ = generated_input.strip().split('```')[1]
                input_ = input_.split('\n')[1:-1]
            else:
                input_ = generated_input.split('\n')
        except:
            return False, "Cannot extract the generated test."
        if not input_:
            return False, "Cannot extract the generated test."
        
        print('\n'.join(input_))
        new_test = test.split('\n') + input_
        print('\n'.join(new_test))
        project_path = f"{repo}"

        if repo == 'ansible':
            test_path = "test/lib/ansible_test/_data"
        elif repo == 'apimd':
            test_path = "test"
        elif repo == 'docstring_parser':
            test_path = "docstring_parser/tests"
        elif repo == 'thonny':
            test_path = "thonny/test"
        elif repo == 'tornado':
            test_path = "tornado/test"
        else:
            test_path = "tests"
        test_file = f"{project_path}/{test_path}/test_coverup.py"
        with open(test_file, 'w') as f:
            new_file = new_test
            f.write('\n'.join(new_file))
        
        import ast
        from pathlib import Path

        def find_pytest_path_for_test(file_path: str, test_name: str = "test_to_cover_lines") -> str:
            with open(file_path, "r", encoding="utf-8") as f:
                source = f.read()
            
            tree = ast.parse(source)
            for node in ast.walk(tree):
                if isinstance(node, ast.FunctionDef) and node.name == test_name:
                    for parent in ast.iter_child_nodes(tree):
                        if isinstance(parent, ast.ClassDef) and node in parent.body:
                            rel_path = Path(file_path).as_posix()
                            return f"{rel_path}::{parent.name}::{test_name}"
                    rel_path = Path(file_path).as_posix()
                    return f"{rel_path}::{test_name}"
            
            raise ValueError(f"Test function '{test_name}' not found in {file_path}")

        try:
            test_name = find_pytest_path_for_test(test_file)
        except ValueError:
            return False, "Cannot find test named `test_to_cover_lines`.", new_test
        except Exception as e:
            return False, str(e), new_test
        test_name = test_name[len(repo)+1:]
        print(test_name)
        success, msg = execution_tests(test_name, project_path)
        return success, msg, new_test

def insert_return_at_line(file_path, target_line, start_line, end_line, return_stmt="return None"):
    with open(file_path, "r", encoding="utf-8") as f:
        lines = f.readlines()

    if not (start_line <= target_line <= end_line):
        raise ValueError("target_line must be within the function range.")

    target_idx = target_line - 1
    original_line = lines[target_idx]
    stripped_line = original_line.strip()

    if stripped_line.startswith("return") or stripped_line.startswith("raise"):
        indent = original_line[:len(original_line) - len(original_line.lstrip())]
        new_line = indent + return_stmt + "\n"
        lines[target_idx] = new_line
        return lines, lines[start_line-1:end_line]
    elif not stripped_line.endswith(":"):
        indent = original_line[:len(original_line) - len(original_line.lstrip())]
        new_line = indent + return_stmt + "\n"
        lines.insert(target_idx + 1, new_line)
        return lines, lines[start_line-1:end_line+1]
    else:
        original_line = lines[target_idx+1]
        indent = original_line[:len(original_line) - len(original_line.lstrip())]
        new_line = indent + return_stmt + "\n"
        lines.insert(target_idx + 1, new_line)
        return lines, lines[start_line-1:end_line+1]


import json, os
with open('TODO.json', 'r') as f:
    data = json.load(f)
num_success = 0
# num_lines = 0
for repo in data:
    # if repo != 'ansible':
    #     continue
    if not os.path.exists(f'LLM_log/{repo}.jsonl'):
        with open(f'LLM_log/{repo}.jsonl', 'w'):
            pass
    exist_results = []
    with open(f'LLM_log/{repo}.jsonl') as f:
        for line in f.readlines():
            exist_results.append(json.loads(line))
    for todo in data[repo]:
        src_file = todo['src_file']
        uncover_lines = todo['lines2cover']
        test = todo['exist_test']
        if repo == 'blib2to3':
            repo = 'black'
        elif repo == 'dataclasses_json':
            repo = 'dataclasses-json'
        elif repo == 'py_backwards':
            repo = 'py-backwards'
        elif repo == 'pymonet':
            repo = 'pyMonet'
        elif repo == 'string_utils':
            repo = 'python-string-utils'
        functions = get_functions_with_lines(f"{repo}/{src_file}", uncover_lines)
        print(repo, todo['file_coverup'])
        for function in functions:
            for line in uncover_lines:
                exist = False
                for result in exist_results:
                    if result['file_coverup'] == todo['file_coverup'] and result['line2cover'] == line:
                        exist = True
                        break
                if exist:
                    continue
                if line < function[2] or line > function[3]:
                    continue
                context = '\n'.join(test.split('\n')[4:])
                relevant_context = "[Existing Tests]\n```python\n" + context + "\n```"
                new_src_file, new_function = insert_return_at_line(f"{repo}/{src_file}", line, function[2], function[3], "return 'TO_COVER_HERE'")
                with open(f"{repo}/{src_file}", 'r') as f:
                    original_file_content = f.read()
                with open(f"{repo}/{src_file}", 'w') as f:
                    f.write(''.join(new_src_file))
                code_snippet = ''.join(new_function)
                # code_snippet = function[1]
                function_name = function[0]
                prompt = f"""{relevant_context}\n\n[Target Function Snippet]\n```python\n{code_snippet}\n```\n\n[Your Task]
Write a new unit test named `test_to_cover_lines` that triggers the return of 'TO_COVER_HERE' from the `{function_name}` method.
Let’s think step by step."""
                print(prompt)
                instruction = [
                    {
                        "role": "user",
                        "content": prompt
                    }]
                answer = query(instruction)
                instruction.append(
                    {
                        "role": "assistant",
                        "content": answer    
                    }
                )
                instruction.append(
                    {
                        "role": "user",
                        "content": "Please return only the new test function, with correct indentation so it can be directly appended to the [Existing Tests] block and allow the entire test file to execute without errors. \
Output the test in a Python code block, with no additional explanation or text."
                    }
                )
                answer = query(instruction)
                n = 5
                for i in range(n):
                    verification, msg, new_test = verify(answer, repo, test)
                    print(verification, msg)
                    if verification:
                        num_success += 1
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
                                "content": f"The generated test did not pass. Below is the test execution output:\n\n{msg}\n\nNow regenerate only the new test function, with correct indentation so it can be directly appended to the [Existing Tests] block and allow the entire test file to execute without errors. \
Output the test in a Python code block, with no additional explanation or text."
                            }
                        )
                        answer =  query(instruction)
                verification, msg, new_test = verify(answer, repo, test)

                with open(f"{repo}/{src_file}", 'w') as f:
                    f.write(original_file_content)

                with open(f"LLM_log/{repo}.jsonl", 'a') as f:
                    f.write(json.dumps(
                        {
                            "file_coverup": todo['file_coverup'],
                            "file2cover": src_file,
                            "line2cover": line,
                            "instruction": instruction,
                            "final_answer": new_test,
                            "verification": verification,
                            "msg": msg
                        }
                    )+'\n')
print(num_success)