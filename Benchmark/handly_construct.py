import subprocess, psutil, ast
def execution_tests(test, project_path):
    command = "source myenv/bin/activate && python -m pytest " + test
    process = subprocess.Popen(['bash', '-c', command], cwd=project_path, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    try:
        proc = psutil.Process(process.pid)
        stdout, stderr = process.communicate(timeout=400)
        print(stdout, stderr)
        while True:
            return_code = process.poll()
            if return_code is not None:
                break
        
        
        if process.returncode != 0:
            return False
        return True
    except Exception as e:
        print("Exception:", e)
        if process.poll() is None:
            process.terminate()
            process.wait()
        return False
    finally:
        if process.poll() is None:
            process.terminate()
            process.wait()

def extract_test_code_from_identifier(repoPath, identifier):
    parts = identifier.split("::")
    if len(parts) == 3:
        file_path, class_name, func_name = parts
    elif len(parts) == 2:
        file_path, func_name = parts
        class_name = None
    else:
        raise ValueError(f"Invalid pytest identifier: {identifier}")
    file_path = os.path.join(repoPath, file_path)
    with open(file_path, "r", encoding="utf-8") as f:
        source = f.read()

    tree = ast.parse(source)
    lines = source.splitlines()

    target_node = None

    for node in tree.body:
        if isinstance(node, ast.FunctionDef) and class_name is None and node.name == func_name:
            target_node = node
            break
        if isinstance(node, ast.ClassDef) and node.name == class_name:
            for item in node.body:
                if isinstance(item, ast.FunctionDef) and item.name == func_name:
                    target_node = item
                    break
            break

    if not target_node:
        return None

    start = min(
        [d.lineno for d in getattr(target_node, "decorator_list", [])] + [target_node.lineno]
    ) - 1
    end = getattr(target_node, 'end_lineno', None)

    return "\n".join(lines[start:end]), (start, end), file_path

import os, json
dataset = []
# Here is the EvoCodeBench dataset
with open('data.jsonl') as f:
    for line in f.readlines():
        dataset.append(json.loads(line))
test_nums = 0
with open('Done.txt') as f:
    dones = [e.strip() for e in f.readlines()]
for data in dataset:
    repo = data['completion_path'].split('/')[0]
    project_path = os.path.join(os.getcwd(),f"Source_Code/{repo}")
    with open(os.path.join(project_path, "FAIL_TEST.txt"), 'r') as f:
        fail_tests = [e.strip() for e in f.readlines()]
    # continue
    tests = data['tests']
    namespace = data['namespace']
    for test in tests:
        test_nums += 1
        if namespace+"#"+test in fail_tests:
            continue
        if namespace+"#"+test in dones:
            continue
        with open('Failure.txt', 'r') as f:
            failures = [e.strip().split('%')[0] for e in f.readlines()]
        if repo+','+namespace+','+test in failures:
            continue
        with open('samples.json', 'r') as f:
            samples = json.load(f)
        try:
            test_code, test_lines, test_path = extract_test_code_from_identifier(project_path, test)
        except TypeError:
            print(repo, namespace, test, "Cannot extract the test.")
            continue
        print(repo)
        print(namespace, data['type'])
        print(test)
        start, end = test_lines
        with open('test.py', 'w') as f:
            f.write(test_code)
        with open('sample.py', 'w') as f:
            f.write(test_code)
        with open('ground_truth.py', 'w') as f:
            f.write(test_code)
        success = input("Done?")
        while success != 'ok' and success != 'never':
            with open('samples.json', 'r') as f:
                samples = json.load(f)
            with open('sample.py', 'r') as f:
                sample = f.read()
            with open('ground_truth.py', 'r') as f:
                gt = f.read()
            replace_line = int(gt.split('\n')[0]) - 1
            new_test = sample.split('\n')[:replace_line] + gt.split('\n')[1:] + sample.split('\n')[replace_line+1:]
            with open(test_path, 'r') as f:
                test_file_content = f.read()
            with open(test_path, 'w') as f:
                f.write('\n'.join(test_file_content.split('\n')[:start]+new_test+test_file_content.split('\n')[end:]))
            print(execution_tests(test, project_path))
            with open(test_path, 'w') as f:
                f.write(test_file_content)
            is_add = input("Add?")
            if is_add == 'yes':
                if repo not in samples:
                    samples[repo] = {
                            namespace: {
                                "type": data['type'],
                                "completion_path": data['completion_path'],
                                "signature_position": data['signature_position'],
                                "body_position": data['body_position'],
                                "dependency": data['dependency'],
                                "requirement": data['requirement'],
                                "tests": {
                                    test: {
                                        "test_path": test_path[len(os.getcwd()):],
                                        "start_line": start,
                                        "end_line": end,
                                        "samples":
                                        {
                                            "1":{
                                                "sample": sample,
                                                "replace_line": replace_line,
                                                "ground_truth": '\n'.join(gt.split('\n')[1:])
                                            }
                                        } 
                                    }
                                }
                            }
                    }
                elif namespace not in samples[repo]:
                    samples[repo][namespace] = {
                                "type": data['type'],
                                "completion_path": data['completion_path'],
                                "signature_position": data['signature_position'],
                                "body_position": data['body_position'],
                                "dependency": data['dependency'],
                                "requirement": data['requirement'],
                                "tests": {
                                    test: {
                                        "test_path": test_path[len(os.getcwd()):],
                                        "start_line": start,
                                        "end_line": end,
                                        "samples":
                                        {
                                            "1":{
                                                "sample": sample,
                                                "replace_line": replace_line,
                                                "ground_truth": '\n'.join(gt.split('\n')[1:])
                                            }
                                        } 
                                    }
                                }
                    }
                elif test not in samples[repo][namespace]['tests']:
                    samples[repo][namespace]['tests'][test] = {
                                "test_path": test_path[len(os.getcwd()):],
                                "start_line": start,
                                "end_line": end,
                                "samples":
                                        {
                                            "1":{
                                                "sample": sample,
                                                "replace_line": replace_line,
                                                "ground_truth": '\n'.join(gt.split('\n')[1:])
                                            }
                                        } 
                    }
                else:
                    length = len(samples[repo][namespace]['tests'][test]['samples'])
                    samples[repo][namespace]['tests'][test]['samples'][f"{length+1}"] = {
                                                "sample": sample,
                                                "replace_line": replace_line,
                                                "ground_truth": '\n'.join(gt.split('\n')[1:])
                                            }
                with open('samples.json', 'w') as f:
                    json.dump(samples, f, indent=4)
            success = input("Done?")
        if success == 'never':
            with open('Failure.txt', 'a') as f:
                reason = input("Reason:")
                f.write(repo+','+namespace+','+test+'%'+reason+'\n')
                continue
        else:
            with open('Done.txt', 'a') as f:
                f.write(namespace+"#"+test+'\n')
                continue