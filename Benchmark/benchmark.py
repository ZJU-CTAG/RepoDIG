import subprocess, psutil, ast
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
import json,os
with open('samples.json', 'r') as f:
    data = json.load(f)
num_repo = 0
num_namespace = 0
num_test = 0
total = 0
for repo in data:
    num_repo += 1
    for namespace in data[repo]:
        num_namespace += 1
        for test in data[repo][namespace]['tests']:
            num_test += 1
            done = namespace+"#"+test
            with open('Done.txt', 'r') as f:
                dones = [e.strip() for e in f.readlines()]
            if done in dones:
                continue
            test_data = data[repo][namespace]['tests'][test]
            test_file = test_data['test_path'][1:]
            start_line = test_data['start_line']
            end_line = test_data['end_line']
            for idx in test_data['samples']:
                total += 1
                replace_line = test_data['samples'][idx]['replace_line']
                sample = test_data['samples'][idx]['sample']
                gt = test_data['samples'][idx]['ground_truth']
                new_test = sample.split('\n')[:replace_line] + gt.split('\n') + sample.split('\n')[replace_line+1:]
                test_path = os.path.join(os.path.join(os.getcwd()), test_file)
                print(test)
                print(test_path, start_line, end_line)
                if not execution_tests(test, os.path.join(os.getcwd(),f'Source_Code/{repo}')):
                    input()
                with open(test_path, 'r') as f:
                    test_file_content = f.read()
                try:
                    with open(test_path, 'w') as f:
                        f.write('\n'.join(test_file_content.split('\n')[:start_line]+new_test+test_file_content.split('\n')[end_line:]))
                    
                    if not execution_tests(test, os.path.join(os.getcwd(),f'Source_Code/{repo}')):
                        with open(test_path, 'w') as f:
                            f.write(test_file_content)
                        print(repo, namespace, test, idx)
                    else:
                        with open('Done.txt', 'a') as f:
                            f.write(done+'\n')
                finally:
                    with open(test_path, 'w') as f:
                        f.write(test_file_content)
            
print(num_repo, num_namespace, num_test, total)