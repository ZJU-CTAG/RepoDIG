import matplotlib
matplotlib.use('Agg')

from pyvenn import venn

model = 'gpt-4o-2024-08-06'
with open(f'results/success_{model}_COT.txt') as f:
    cot = [e.strip() for e in f.readlines()]
with open(f'results/success_{model}_RAG.txt') as f:
    rag = [e.strip() for e in f.readlines()]
with open(f'results/success_{model}_feedback@5.txt') as f:
    feedback = [e.strip() for e in f.readlines()]
with open(f'results/success_{model}_unified.txt') as f:
    unified = [e.strip() for e in f.readlines()]

labels = venn.get_labels(
    [
        cot,
        rag,
        feedback,
        unified
    ], fill=["number"]
)
fig, ax = venn.venn4(labels, names=['CoT', 'RAG', 'Feedback@5', 'Unified'], fontsize=28)
matplotlib.pyplot.savefig('venn_a.pdf')

matplotlib.pyplot.clf()

model = 'CodeLlama-34b-Instruct-hf'
with open(f'results/success_{model}_unified.txt') as f:
    CodeLlama = [e.strip() for e in f.readlines()]
model = 'deepseek-coder-33b-instruct'
with open(f'results/success_{model}_unified.txt') as f:
    DeepseekCoder = [e.strip() for e in f.readlines()]
model = "gpt-3.5-turbo-0125"
with open(f'results/success_{model}_unified.txt') as f:
    gpt_3_5 = [e.strip() for e in f.readlines()]
model = "gpt-4o-2024-08-06"
with open(f'results/success_{model}_unified.txt') as f:
    gpt_4o = [e.strip() for e in f.readlines()]
model = 'o3-mini'
with open(f'results/success_{model}_unified.txt') as f:
    o3 = [e.strip() for e in f.readlines()]
model = 'o1-2024-12-17'
with open(f'results/success_{model}_unified.txt') as f:
    o1 = [e.strip() for e in f.readlines()]

labels = venn.get_labels(
    [
        CodeLlama,
        DeepseekCoder,
        gpt_3_5,
        gpt_4o,
        o3,
        o1
    ], fill=["number"]
)
fig, ax = venn.venn6(labels, names=['CodeLlama', 'deepseek', 'GPT-3.5', 'GPT-4o', 'o3-mini', 'o1'], fontsize=28)
matplotlib.pyplot.savefig('venn_b.pdf')

matplotlib.pyplot.close()
