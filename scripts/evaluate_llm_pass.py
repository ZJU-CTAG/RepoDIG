import subprocess, psutil, re
def execution_tests(test, project_path):
    command = "source myenv/bin/activate && python -m pytest " + test + " --tb=short -q"
    process = subprocess.Popen(['bash', '-c', command], cwd=project_path, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    try:
        proc = psutil.Process(process.pid)
        stdout, stderr = process.communicate(timeout=20)
        print(stdout, stderr)
        combined_output = stdout + "\n" + stderr

        error_types = re.findall(r"([\w]+Error):", combined_output)
        unique_error_types = list(set(error_types))
        success = process.returncode == 0
        return success, unique_error_types
    except Exception as e:
        print("Exception:", e)
        if process.poll() is None:
            process.terminate()
            process.wait()
        return False, ["TimeoutError"]
    finally:
        if process.poll() is None:
            process.terminate()
            process.wait()

import json, os
for model in [
    'CodeLlama-34b-Instruct-hf',
    'deepseek-coder-33b-instruct',
    "gpt-3.5-turbo-0125",
    "gpt-4o-2024-08-06",
    "o3-mini",
    "o1-2024-12-17",
]:
        error_types = {}
        successes = [0,0,0,0,0]
        iterations = [0,0,0,0,0,0]
        results = []
        with open(f'LLM_results/unified_{model}.jsonl') as f:
            for line in f.readlines():
                results.append(json.loads(line))
        with open('samples.json') as f:
            data = json.load(f)
        for result in results:
            # break
            repo = result['repo']
            namespace = result['namespace']
            test = result['test']
            project_path = os.path.join(os.getcwd(), f"Source_Code/{repo}")
            generated_inputs = [e['final_answer'] for e in result['llm_generation']]

            test_data = data[repo][namespace]['tests'][test]
            test_file = test_data['test_path'][1:]
            start_line = test_data['start_line']
            end_line = test_data['end_line']

            sample = test_data['samples'][result['idx']]['sample']
            replace_line = test_data['samples'][result['idx']]['replace_line']

            test_path = os.path.join(os.path.join(os.getcwd()), test_file)
            for i in range(len(generated_inputs)):
                input_ = generated_inputs[i]
                try:
                    if '```' in input_:
                        input_ = input_.strip().split('```')[1]
                        input_ = input_.split('\n')[1:-1]
                    else:
                        input_ = input_.split('\n')
                except:
                    continue
                if not input_:
                    continue
                indent = len(sample.split('\n')[replace_line].rstrip()) - len(sample.split('\n')[replace_line].strip())
                least_indent = min([len(e.rstrip())-len(e.strip()) for e in input_])
                indents = [len(e.rstrip())-len(e.strip()) - least_indent + indent for e in input_]
                input_ = [' '*indent+e.strip() for e, indent in zip(input_, indents)]
                print('\n'.join(input_))
                new_test = sample.split('\n')[:replace_line] + input_ + sample.split('\n')[replace_line+1:]
                print('\n'.join(new_test))

                with open(test_path, 'r') as f:
                    original_file = f.read()
                with open(test_path, 'w') as f:
                    new_file = original_file.split('\n')[:start_line] + new_test + original_file.split('\n')[end_line:]
                    f.write('\n'.join(new_file))
                success, error_type = execution_tests(test, project_path)
                if success:
                    for k in range(i,5):
                        successes[k] += 1
                    iteration = (len(result['llm_generation'][i]['instruction']) - 3) // 2
                    if iteration < 0:
                        iteration = 0
                    for k in range(iteration,6):
                        iterations[k] += 1
                    with open(test_path, 'w') as f:
                        f.write(original_file)
                    break
                else:
                    for error in error_type:
                        if error in error_types:
                            error_types[error] += 1
                        else:
                            error_types[error] = 1
                    with open(test_path, 'w') as f:
                        f.write(original_file)

        with open(f'pass@k_{model}.txt', 'w') as f:
            f.write('\n'.join([str(s) for s in successes]))
        with open(f'iterations_{model}.txt', 'w') as f:
            f.write('\n'.join([str(s) for s in iterations]))
        with open(f'errors_{model}.json', 'w') as f:
            json.dump(error_types, f, indent=4)