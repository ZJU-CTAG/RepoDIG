import subprocess, psutil
def execution_tests(test, project_path):
    command = "source myenv/bin/activate && python -m pytest " + test
    process = subprocess.Popen(['bash', '-c', command], cwd=project_path, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    try:
        proc = psutil.Process(process.pid)
        stdout, stderr = process.communicate(timeout=20)
        print(stdout, stderr)
        while True:
            return_code = process.poll()
            if return_code is not None:
                break
        
        
        if process.returncode != 0:
            return False
        return True
    except Exception as e:
        # print("Exception:", e)
        if process.poll() is None:
            process.terminate()
            process.wait()
        return False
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
    for strategy in [
        'direct',
        'COT',
        'RAG',
        'feedback',
        'feedback@5',
        "unified",
    ]:
        if not os.path.exists(f'LLM_results/{strategy}_{model}.jsonl'):
            continue
        print(model, strategy)
        total = 0
        success = 0
        results = []
        successes = []
        with open(f'LLM_results/{strategy}_{model}.jsonl') as f:
            for line in f.readlines():
                results.append(json.loads(line))
        with open('samples.json') as f:
            data = json.load(f)
        for result in results:
            repo = result['repo']
            namespace = result['namespace']
            test = result['test']
            idx = result['idx']
            project_path = os.path.join(os.getcwd(), f"Source_Code/{repo}")
            generated_inputs = [e['final_answer'] for e in result['llm_generation']]

            total += 1
            test_data = data[repo][namespace]['tests'][test]
            test_file = test_data['test_path'][1:]
            start_line = test_data['start_line']
            end_line = test_data['end_line']
            sample = test_data['samples'][result['idx']]['sample']
            replace_line = test_data['samples'][result['idx']]['replace_line']
            test_path = os.path.join(os.path.join(os.getcwd()), test_file)

            for input_ in generated_inputs:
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
                new_test = sample.split('\n')[:replace_line] + input_ + sample.split('\n')[replace_line+1:]

                with open(test_path, 'r') as f:
                    original_file = f.read()
                with open(test_path, 'w') as f:
                    new_file = original_file.split('\n')[:start_line] + new_test + original_file.split('\n')[end_line:]
                    f.write('\n'.join(new_file))
                if execution_tests(test, project_path):
                    success += 1
                    successes.append(f"{repo},{namespace},{test},{idx}")
                    with open(test_path, 'w') as f:
                        f.write(original_file)
                    break
                else:
                    with open(test_path, 'w') as f:
                        f.write(original_file)
        print(model, strategy, success, total, len(results))
        with open(f'success_{model}_{strategy}.txt', 'w') as f:
            f.write('\n'.join([str(s) for s in successes]))