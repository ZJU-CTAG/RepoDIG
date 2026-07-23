import matplotlib.pyplot as plt
import matplotlib.font_manager as fm

font_path = "/usr/share/fonts/opentype/urw-base35/NimbusRoman-Regular.otf"
font_prop = fm.FontProperties(fname=font_path, size=14, weight='bold')

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10, 4))

# Plot for attempts
x = [1, 2, 3, 4, 5]
y = []
for model in [
    'CodeLlama-34b-Instruct-hf',
    'deepseek-coder-33b-instruct',
    "gpt-3.5-turbo-0125",
    "gpt-4o-2024-08-06",
    "o3-mini",
    "o1-2024-12-17",
]:
    with open(f'results/pass@k_{model}.txt') as f:
        y.append([int(e.strip()) / 246 for e in f.readlines()])

for y_, model in zip(y,
[
    'CodeLlama',
    'DeepseekCoder',
    "GPT-3.5",
    "GPT-4o",
    "o3-mini",
    "o1",
]
):
    ax1.plot(x, y_, label=model, marker='o')  # 带标记点
ax1.set_xticks(x)
ax1.set_ylim(0, 1)
ax1.set_title("(a)", fontsize=16, weight='bold', fontproperties=font_prop)
ax1.set_xlabel('# attempt', fontsize=14, weight='bold', fontproperties=font_prop)
ax1.set_ylabel('Pass Rate', fontsize=14, weight='bold', fontproperties=font_prop)
ax1.grid(True)

x = [0, 1, 2, 3, 4, 5]
y = []
for model in [
    'CodeLlama-34b-Instruct-hf',
    'deepseek-coder-33b-instruct',
    "gpt-3.5-turbo-0125",
    "gpt-4o-2024-08-06",
    "o3-mini",
    "o1-2024-12-17",
]:
    with open(f'results/iterations_{model}.txt') as f:
        y.append([int(e.strip()) / 246 for e in f.readlines()])

for y_, model in zip(y,
[
    'CodeLlama',
    'DeepseekCoder',
    "GPT-3.5",
    "GPT-4o",
    "o3-mini",
    "o1",
]):
    plt.plot(x, y_, marker='o')  # 带标记点
ax2.set_xticks(x)
ax2.set_ylim(0, 1)
ax2.set_title("(b)", fontsize=16, weight='bold', fontproperties=font_prop)
ax2.set_xlabel('# iteration', fontsize=14, weight='bold', fontproperties=font_prop)
ax2.grid(True)

handles, labels = ax1.get_legend_handles_labels()
font_prop = fm.FontProperties(fname=font_path) 
legend_font = fm.FontProperties(fname=font_path, size=12) 
fig.legend(handles, labels, loc='lower center', ncol=6, frameon=False, bbox_to_anchor=(0.5, -0.05), prop=legend_font)

plt.tight_layout(rect=[0, 0.05, 1, 1])
plt.savefig('table.pdf', bbox_inches='tight')

plt.close()