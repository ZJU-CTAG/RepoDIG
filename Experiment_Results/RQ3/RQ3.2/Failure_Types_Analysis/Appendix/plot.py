import matplotlib.pyplot as plt
import numpy as np
import matplotlib.font_manager as fm

# You can set font here
font_path = "/usr/share/fonts/opentype/urw-base35/NimbusRoman-Regular.otf"
font_prop = fm.FontProperties(fname=font_path, size=14, weight='bold')

llm_names = [
    'CodeLlama',
    'deepseek-coder',
    "gpt-3.5-turbo",
    "gpt-4o",
    "o3-mini",
    "o1"
]

llm_data = {
    "Syntax Issues": [265, 303, 86, 19, 36, 12],
    "Context Issues": [305, 113, 259, 69, 145, 16],
    "Semantic Issues": [95, 68, 154, 67,  39, 47],
    "Environment Issues": [8, 5, 37, 10, 2, 6],
}


import seaborn as sns

palette = sns.color_palette("muted", 4)
colors = {
    "Syntax Issues":  palette[0],
    "Context Issues":  palette[1],
    "Semantic Issues":  palette[2],
    "Environment Issues":  palette[3],
}

fig, ax = plt.subplots(figsize=(6, 4))
bar_width = 0.6

x = np.arange(len(llm_names))
bottom = np.zeros(len(llm_names))

for err_type, values in llm_data.items():
    ax.bar(x, values, bottom=bottom, color=colors[err_type], label=err_type,)
    bottom += np.array(values)

ax.set_xticks(x)
ax.tick_params(axis='y', rotation=45)
ax.set_xticklabels(llm_names, rotation=15, fontproperties=font_prop)
ax.set_title("Failure Types by LLM (Unified)", fontproperties=font_prop)
ax.set_ylabel("Number of Failures", fontproperties=font_prop)
ax.grid(axis='y', linestyle='--', alpha=0.4)

handles, labels = ax.get_legend_handles_labels()
font_prop = fm.FontProperties(fname=font_path) 
legend_font = fm.FontProperties(fname=font_path, size=12) 
ax.legend(
    handles[::-1],
    labels[::-1],
    markerfirst=False, 
    loc='upper right',
    frameon=False,
    prop=legend_font,
    ncol=1
)

plt.tight_layout(rect=[0, 0.05, 1, 1])
plt.savefig("failure_distribution.pdf", bbox_inches="tight")
plt.show()
