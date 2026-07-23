print(','.join([
        'CrossHair', 
        'gpt-3.5-turbo-0125',
        'LLMSym',
    ]))
for strategy in [
    'crosshair',
    'gpt-3.5-turbo-0125_direct',
    "gpt-3.5-turbo-0125_LLMSym",
]:
    with open(f'results/success_{strategy}.txt') as f:
        results = len(f.readlines()) / 246 * 100
    print("{:.1f}".format(results), end=',')
print()