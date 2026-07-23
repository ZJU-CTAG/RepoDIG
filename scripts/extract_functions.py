import os, json
import ast
from typing import List

class MethodExtractor(ast.NodeVisitor):
    def __init__(self, file_path: str):
        self.file_path = file_path
        self.methods = []
        self.class_stack = []

    def visit_ClassDef(self, node):
        self.class_stack.append(node.name)
        self.generic_visit(node)
        self.class_stack.pop()

    def visit_FunctionDef(self, node):
        self._add_method(node)
        self.generic_visit(node)

    def visit_AsyncFunctionDef(self, node):
        self._add_method(node)
        self.generic_visit(node)

    def _add_method(self, node):
        # Get function signature
        args = [arg.arg for arg in node.args.args]
        defaults = ["=" + ast.unparse(d) for d in node.args.defaults]
        args_with_defaults = []
        num_plain = len(args) - len(defaults)
        for i, arg in enumerate(args):
            if i >= num_plain:
                args_with_defaults.append(arg + defaults[i - num_plain])
            else:
                args_with_defaults.append(arg)
        signature = f"{node.name}({', '.join(args_with_defaults)})"

        # Extract method source code
        with open(self.file_path, "r", encoding="utf-8") as f:
            lines = f.readlines()
        method_code = "".join(lines[node.lineno - 1: node.end_lineno])

        self.methods.append({
            "path": '/'.join(self.file_path[len(repo_path)+1:].split('/')[:-1]),
            "file": os.path.basename(self.file_path),
            "class": ".".join(self.class_stack) if self.class_stack else None,
            "signature": signature,
            "code": method_code,
        })

def extract_methods_from_repo(repo_path: str) -> List[dict]:
    methods = []
    for root, _, files in os.walk(repo_path):
            if os.path.commonpath([os.path.join(repo_path, "myenv")]) in os.path.commonpath([root]):
                continue
            for file in files:
                if file.endswith(".py"):
                    if file == os.path.join(repo_path ,"run_crosshair.py"):
                        continue
                    full_path = os.path.join(root, file)
                    try:
                        with open(full_path, "r", encoding="utf-8") as f:
                            tree = ast.parse(f.read(), filename=full_path)
                            ast.increment_lineno(tree, n=0)  # Ensure `end_lineno` exists
                            extractor = MethodExtractor(full_path)
                            extractor.visit(tree)
                            methods.extend(extractor.methods)
                    except (SyntaxError, UnicodeDecodeError) as e:
                        print(f"Skipping {full_path}: {e}")
    return methods



for repo in os.listdir(os.getcwd()):
    repo_path = os.path.join(os.getcwd(),repo)
    if not os.path.isdir(repo_path):
        continue
    print(repo_path)
    methods = extract_methods_from_repo(repo_path)
    with open(f'{repo}.json', 'w') as f:
        json.dump(methods,f,indent=4)
    # break