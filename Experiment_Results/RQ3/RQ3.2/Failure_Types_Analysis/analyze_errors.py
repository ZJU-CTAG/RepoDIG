import json

error_types = {}
model = "gpt-4o-2024-08-06"
for strategy in [
        'direct',
        'COT',
        'RAG',
        'feedback@5',
        'unified'
]:
    with open(f'errors_{model}_{strategy}.json') as f:
        data = json.load(f)
    result = [0] * 4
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
    print(strategy, result)
print(error_types)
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