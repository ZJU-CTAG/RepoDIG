print(','.join([
        'LLMs', 
        'Direct',
        'CoT',
        'RAG',
        'Feedback',
        'Feedback@5',
        "Unified",
    ]))
for model in [
    'CodeLlama-34b-Instruct-hf',
    'deepseek-coder-33b-instruct',
    "gpt-3.5-turbo-0125",
    "gpt-4o-2024-08-06",
    "o3-mini",
    "o1-2024-12-17",
]:
    print(model, end=',')
    for strategy in [
        'direct',
        'COT',
        'RAG',
        'feedback',
        'feedback@5',
        "unified",
    ]:
        with open(f'results/success_{model}_{strategy}.txt') as f:
            results = len(f.readlines()) / 246 * 100
        print("{:.1f}".format(results), end=',')
    print()