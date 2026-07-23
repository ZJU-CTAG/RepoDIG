import json
error_types = {}
for model in [
    'CodeLlama-34b-Instruct-hf',
    'deepseek-coder-33b-instruct',
    "gpt-3.5-turbo-0125",
    "gpt-4o-2024-08-06",
    "o3-mini",
    "o1-2024-12-17",
]:
    result = [0] * 4
    with open(f'errors_{model}.json') as f:
        data = json.load(f)
    for error in data:
        if error in ['SyntaxError', 'IndentationError']:
            result[0] += data[error]
        elif error in ['NameError', 'AttributeError', 'UnboundLocalError', 'ModuleNotFoundError', 'ImportError']:
            result[1] += data[error]
        elif error in ['TypeError', 'AssertionError', 'ValueError', 'KeyError', 'IndexError', 'ZeroDivisionError', 'TimeoutError', 'FrozenInstanceError']:
            result[2] += data[error]
        elif error in ['ConnectionRefusedError', 'ConnectError', 'ResponseError', 'RequestError', 'OSError', 'FileNotFoundError', 'RuntimeError', 'UnicodeDecodeError', 'OperationalError', 'ClientError']:
            result[3] += data[error]
        if error not in error_types:
            error_types[error] = data[error]
        else:
            error_types[error] += data[error]
    print(model, result)
result = [0] * 4
for error in error_types:
        if error in ['SyntaxError', 'IndentationError']:
            result[0] += error_types[error]
        elif error in ['NameError', 'AttributeError', 'UnboundLocalError', 'ModuleNotFoundError', 'ImportError']:
            result[1] += error_types[error]
        elif error in ['TypeError', 'AssertionError', 'ValueError', 'KeyError', 'IndexError', 'ZeroDivisionError', 'TimeoutError', 'FrozenInstanceError']:
            result[2] += error_types[error]
        elif error in ['ConnectionRefusedError', 'ConnectError', 'ResponseError', 'RequestError', 'OSError', 'FileNotFoundError', 'RuntimeError', 'UnicodeDecodeError', 'OperationalError', 'ClientError']:
            result[3] += error_types[error]
print([r / sum(result) for r in result])
print(result)