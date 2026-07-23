import os, json
num = 0
lines_num = 0
todo = {}
for repo in os.listdir("cm.gpt4o-v2/"):
    for file in os.listdir(f'cm.gpt4o-v2/{repo}/coverup-tests'):
        with open(f'cm.gpt4o-v2/{repo}/coverup-tests/{file}') as f:
            content = f.read()
        src_file = content.split('\n')[0].split(':')[1].strip()
        lines = content.split('\n')[0].split(':')[2].split('-')
        asked = content.split('\n')[1]
        asked = asked[asked.find(':')+1:]
        asked = json.loads(asked)
        gained = content.split('\n')[2]
        gained = gained[gained.find(':')+1:]
        gained = json.loads(gained)
        uncover_lines = sorted(list(set(asked['lines']).difference(set(gained['lines']))))
        uncover_branches = []
        for branch in asked['branches']:
            if branch not in gained['branches']:
                uncover_branches.append(branch)
        if len(uncover_lines) != 0:
            num += 1
            lines_num += len(uncover_lines)
            if repo not in todo:
                todo[repo] = [{
                    "file_coverup": file,
                    "src_file": src_file,
                    "lines2cover": uncover_lines,
                    "exist_test": content
                }]
            else:
                todo[repo].append({
                    "file_coverup": file,
                    "src_file": src_file,
                    "lines2cover": uncover_lines,
                    "exist_test": content
                })
with open('TODO.json', 'w') as f:
    json.dump(todo, f, indent=4)