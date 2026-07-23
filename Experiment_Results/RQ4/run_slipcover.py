import os, json
import subprocess as sp
with open('../TODO.json', 'r') as f:
    data = json.load(f)
# Update here
repo = 'tqdm'
src_path = 'tqdm/'
test_path = 'tests/'
test_file = test_path + "test_coverup.py"

if not os.path.exists(f"../Coverage_Results/{repo}"):
    os.mkdir(f"../Coverage_Results/{repo}")

for todo in data[repo]:
    file_coverup = todo['file_coverup']
    exist_test = todo['exist_test']
    with open(test_file, 'w') as f:
        f.write(exist_test)
    if os.path.exists(f"../Coverage_Results/{repo}/{file_coverup.replace('.py','.json')}"):
        continue
    print(file_coverup)
    try:
        result = sp.run(f"python -m slipcover --source {src_path} --branch --json --out ../Coverage_Results/{repo}/{file_coverup.replace('.py','.json')} -m pytest -qq --disable-warnings {test_file}".split(),
                    capture_output=True,
                    text=True,
                    check=True)

        print("[STDOUT]")
        print(result.stdout)

        print("\n[STDERR]")
        print(result.stderr)
    except:
        pass

# For ours
results = []
with open(f'../LLM_log/{repo}.jsonl', 'r') as f:
    for line in f.readlines():
        results.append(json.loads(line))
for todo in data[repo]:
    file_coverup = todo['file_coverup']
    exist_test = todo['exist_test']
    if os.path.exists(f"../Coverage_Results/{repo}/ours_{file_coverup.replace('.py','.json')}"):
        continue
    print(file_coverup)
    generated_tests = []
    for result in results:
        if result['file_coverup'] != file_coverup:
            continue
        if not result['verification']:
            continue
        new_test = result['final_answer'][len(exist_test.split('\n')):]
        generated_tests += new_test
    
    import re

    def rename_tests(lines):

        count = 1
        new_lines = []
        for line in lines:
            if re.match(r"^\s*def test_to_cover_lines\s*\(", line):
                line = re.sub(r"test_to_cover_lines", f"test_to_cover_lines_{count}", line)
                count += 1
            new_lines.append(line)

        return new_lines
    generated_tests = rename_tests(generated_tests)

    with open(test_file, 'w') as f:
        f.write('\n'.join(exist_test.split('\n')+generated_tests))
    try:
        result = sp.run(f"python -m slipcover --source {src_path} --branch --json --out ../Coverage_Results/{repo}/ours_{file_coverup.replace('.py','.json')} -m pytest -qq --disable-warnings {test_file}".split(),
                capture_output=True,
                text=True,
                check=True,
                timeout=60)
        print("[STDOUT]")
        print(result.stdout)

        print("\n[STDERR]")
        print(result.stderr)
    except:
        pass