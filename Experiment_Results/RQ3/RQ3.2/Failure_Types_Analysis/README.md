## File Structure
### errors_gpt-4o-2024-08-06_{strategy}.json
    Error types and their numbers for `GPT-4o under different strategies`.
### plot.py
    Plot the Figure4(b) in the paper, i.e., the error type distribution of GPT-4o under different strategies.
### failure_distribution.pdf  
    Figure4(b)
### analyze_errors.py, Run this script will output:
    ### Number of [Syntax Issues, Context Issues, Semantic Issues, Environment Issues] for GPT-4o under different strategies
    direct [150, 495, 253, 5]
    COT [35, 373, 246, 11]
    RAG [145, 538, 169, 20]
    feedback@5 [71, 256, 165, 18]
    unified [19, 69, 67, 10]
    ### Total number of each error type for GPT-4o under aforementioned strategies, i.e., direct, COT, RAG, feedback@5, unified
    {
        'NameError': 1142, 
        'TypeError': 394, 
        'SyntaxError': 374, 
        'AttributeError': 107, 
        'AssertionError': 408, 
        'RuntimeError': 14, 
        'KeyError': 17, 
        'IndentationError': 46, 
        'UnboundLocalError': 478, 
        'ValueError': 50, 
        'TimeoutError': 12, 
        'IndexError': 19, 
        'OperationalError': 4, 
        'FileNotFoundError': 13, 
        'ConnectError': 1, 
        'ConnectionRefusedError': 1, 
        'ResponseError': 20, 
        'ModuleNotFoundError': 4, 
        'JSONDecodeError': 1, 
        'OSError': 11
    }
    ### (Table 5 in the paper) Total number and proportion of each issue category for GPT-4o under aforementioned strategies, i.e., direct, COT, RAG, feedback@5, unified
    [420, 1731, 900, 64]
    [0.1348314606741573, 0.5556982343499197, 0.28892455858747995, 0.020545746388443017]
### Appendix
    The same analysis but for `Different LLMs under Unified strategy`

## Error types in each Category:
- Syntax Issues:
    ['SyntaxError', 'IndentationError']
- Context Issues:
    ['NameError', 'AttributeError', 'UnboundLocalError', 'ModuleNotFoundError', 'ImportError']
- Semantic Issues:
    ['TypeError', 'AssertionError', 'ValueError', 'KeyError', 'IndexError', 'ZeroDivisionError', 'TimeoutError', 'FrozenInstanceError']
- Environment Issues:
    ['ConnectionRefusedError', 'ConnectError', 'ResponseError', 'RequestError', 'OSError', 'FileNotFoundError', 'RuntimeError', 'UnicodeDecodeError', 'OperationalError', 'ClientError']