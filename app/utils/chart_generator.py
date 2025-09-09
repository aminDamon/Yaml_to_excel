import matplotlib.pyplot as plt
import seaborn as sns
import os

def generate_chart(data, chart_config, output_dir="charts", index=0):
    """
    data: لیست دیکشنری داده‌ها (مثلاً همان sheet['data'])
    chart_config: دیکشنری تنظیمات نمودار (همان chart از YAML)
    output_dir: مسیر ذخیره تصاویر نمودار
    index: شماره نمودار (برای نام‌گذاری فایل)
    """
    os.makedirs(output_dir, exist_ok=True)
    chart_type = chart_config.get("type", "bar")
    title = chart_config.get("title", "")
    style = chart_config.get("style", {})
    plt.figure(figsize=(style.get("width", 8), style.get("height", 5)))
    font = style.get("font", "Vazirmatn")
    fontsize = style.get("fontsize", 12)
    plt.rcParams["font.family"] = font

    # داده‌ها را به DataFrame تبدیل می‌کنیم
    import pandas as pd
    df = pd.DataFrame(data)

    if chart_type == "bar":
        x = chart_config.get("x")
        y = chart_config.get("y")
        color = style.get("color", "#1976d2")
        ax = sns.barplot(data=df, x=x, y=y, color=color)
        if chart_config.get("show_values", False):
            for p in ax.patches:
                ax.annotate(f'{int(p.get_height())}', (p.get_x() + p.get_width() / 2., p.get_height()),
                            ha='center', va='bottom', fontsize=fontsize)
        plt.xlabel(chart_config.get("xlabel", x), fontsize=fontsize)
        plt.ylabel(chart_config.get("ylabel", y), fontsize=fontsize)
        plt.xticks(rotation=style.get("rotation", 0))
    elif chart_type == "pie":
        labels = df[chart_config.get("labels")].tolist()
        values = df[chart_config.get("values")].tolist()
        explode = style.get("explode", [0]*len(labels))
        colormap = style.get("colormap", None)
        shadow = style.get("shadow", False)
        autopct = chart_config.get("autopct", "%.1f%%")
        plt.pie(values, labels=labels, explode=explode, shadow=shadow, autopct=autopct,
                colors=plt.get_cmap(colormap).colors if colormap else None)
        if chart_config.get("legend", True):
            plt.legend()
    # انواع دیگر نمودار را هم می‌توان اضافه کرد (line, scatter, ...)
    # ...

    plt.title(title, fontsize=fontsize)
    if style.get("grid", False):
        plt.grid(True)
    plt.tight_layout()
    filename = f"{output_dir}/chart_{index}_{chart_type}.png"
    plt.savefig(filename, bbox_inches="tight", dpi=200)
    plt.close()
    return filename 