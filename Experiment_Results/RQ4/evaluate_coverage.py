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
import json, os
with open('TODO.json', 'r') as f:
    data = json.load(f)
results = {}
lines_cover = 0
branches_cover = 0
lines_total = 0
branches_total = 0
for repo in data:
    print(repo)
    line_cover = 0
    branch_cover = 0
    line_total = 0
    branch_total = 0
    for test in data[repo]:
        file_coverup = test['file_coverup']
        file2cover = test['src_file']
        uncover_lines = test['lines2cover']
        if repo == 'blib2to3':
            functions = get_functions_with_lines(f"black/{file2cover}", uncover_lines)
        elif repo == 'dataclasses_json':
            functions = get_functions_with_lines(f"dataclasses-json/{file2cover}", uncover_lines)
        elif repo == 'py_backwards':
            functions = get_functions_with_lines(f"py-backwards/{file2cover}", uncover_lines)
        elif repo == 'pymonet':
            functions = get_functions_with_lines(f"pyMonet/{file2cover}", uncover_lines)
        elif repo == 'string_utils':
            functions = get_functions_with_lines(f"python-string-utils/{file2cover}", uncover_lines)
        else:
            functions = get_functions_with_lines(f"{repo}/{file2cover}", uncover_lines)
        with open(f'Coverage_Results/{repo}/{file_coverup.replace(".py",".json")}', 'r') as f:
            coverage = json.load(f)
        for line in coverage['files'][file2cover]['executed_lines']:
            for function in functions:
                if line >= function[2] and line <= function[3]:
                    line_cover += 1
                    break
        for line in coverage['files'][file2cover]['executed_lines'] + coverage['files'][file2cover]['missing_lines']:
            for function in functions:
                if line >= function[2] and line <= function[3]:
                    line_total += 1
                    break
        for branch in coverage['files'][file2cover]['executed_branches']:
            line = branch[0]
            for function in functions:
                if line >= function[2] and line <= function[3]:
                    branch_cover += 1
                    break
        for branch in coverage['files'][file2cover]['executed_branches'] + coverage['files'][file2cover]['missing_branches']:
            line = branch[0]
            for function in functions:
                if line >= function[2] and line <= function[3]:
                    branch_total += 1
                    break
    results[repo] = {
            "original_line_coverage": line_cover / line_total,
            "original_branch_coverage": branch_cover / branch_total if branch_total != 0 else 0,
            "original_line_branch_coverage": (line_cover + branch_cover) / (line_total + branch_total),
        }
    lines_cover += line_cover
    branches_cover += branch_cover
    lines_total += line_total
    branches_total += branch_total

results['total'] = {
    "original_line_coverage": lines_cover / lines_total,
    "original_branch_coverage": branches_cover / branches_total,
    "original_line_branch_coverage": (lines_cover + branches_cover) / (lines_total + branches_total),
}

lines_cover = 0
branches_cover = 0
lines_total = 0
branches_total = 0
for repo in data:
    print(repo)
    line_cover = 0
    branch_cover = 0
    line_total = 0
    branch_total = 0
    for test in data[repo]:
        file_coverup = test['file_coverup']
        file2cover = test['src_file']
        uncover_lines = test['lines2cover']
        if repo == 'blib2to3':
            functions = get_functions_with_lines(f"black/{file2cover}", uncover_lines)
        elif repo == 'dataclasses_json':
            functions = get_functions_with_lines(f"dataclasses-json/{file2cover}", uncover_lines)
        elif repo == 'py_backwards':
            functions = get_functions_with_lines(f"py-backwards/{file2cover}", uncover_lines)
        elif repo == 'pymonet':
            functions = get_functions_with_lines(f"pyMonet/{file2cover}", uncover_lines)
        elif repo == 'string_utils':
            functions = get_functions_with_lines(f"python-string-utils/{file2cover}", uncover_lines)
        else:
            functions = get_functions_with_lines(f"{repo}/{file2cover}", uncover_lines)
        if os.path.exists(f'Coverage_Results/{repo}/ours_{file_coverup.replace(".py",".json")}'):
            with open(f'Coverage_Results/{repo}/ours_{file_coverup.replace(".py",".json")}', 'r') as f:
                coverage = json.load(f)
        else:
            with open(f'Coverage_Results/{repo}/{file_coverup.replace(".py",".json")}', 'r') as f:
                coverage = json.load(f)
        for line in coverage['files'][file2cover]['executed_lines']:
            for function in functions:
                if line >= function[2] and line <= function[3]:
                    line_cover += 1
                    break
        for line in coverage['files'][file2cover]['executed_lines'] + coverage['files'][file2cover]['missing_lines']:
            for function in functions:
                if line >= function[2] and line <= function[3]:
                    line_total += 1
                    break
        for branch in coverage['files'][file2cover]['executed_branches']:
            line = branch[0]
            for function in functions:
                if line >= function[2] and line <= function[3]:
                    branch_cover += 1
                    break
        for branch in coverage['files'][file2cover]['executed_branches'] + coverage['files'][file2cover]['missing_branches']:
            line = branch[0]
            for function in functions:
                if line >= function[2] and line <= function[3]:
                    branch_total += 1
                    break
    results[repo]["improve_line_coverage"] = line_cover / line_total
    results[repo]["improve_branch_coverage"] = branch_cover / branch_total if branch_total != 0 else 0
    results[repo]["improve_line_branch_coverage"] = (line_cover + branch_cover) / (line_total + branch_total)
    lines_cover += line_cover
    branches_cover += branch_cover
    lines_total += line_total
    branches_total += branch_total

results['total']["improve_line_coverage"] = lines_cover / lines_total
results['total']["improve_branch_coverage"] = branches_cover / branches_total
results['total']["improve_line_branch_coverage"] = (lines_cover + branches_cover) / (lines_total + branches_total)

with open('coverage.json', 'w') as f:
    json.dump(results, f, indent=4)