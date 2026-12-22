# AI usage · Team 5

**Topic 3 · Energy in Japan and the world**

## Q1 · Nishibayashi Kanta · Energy consumption

### Tool and tasks

I used Google Gemini to analyze the energy CSV, write code to generate and export the chart, translate presentation text and create slide illustrations.

### Prompts

- “Remove any data where the ISO code is missing.”
- “Organize the data appropriately to answer the Question.”
- “Exclude all years except those with no missing data.”

### A correction to my first prompt

The first prompt would have removed the entire `World` series because those rows have no ISO code in the energy CSV. The [cleaning script](Q1/clean_data.py) selects `World` from the rows with missing ISO codes. It then checks for missing values only in the seven columns needed for the chart.

### Verification

The [cleaning log](Q1/data/processed/cleaning_log_q1.csv) shows 126 annual records for `World`, with no duplicate years. Of these, 60 consecutive years had complete data, from 1965 through 2024. The [Q1 notebook](Q1/codebook.ipynb) also checks that the shares of fossil fuels, renewables and nuclear energy add up to 100% within 0.001 percentage points.

## Q2 · Xiang Xiaoxue · Energy transition

### Tool and tasks

I used ChatGPT 6.3 to plan the country comparison, identify missing values and prepare the cleaning log. It helped me write and understand Python code and organize it into modules and a notebook. I also used it to make scatter plots, bar charts, line charts and waterfall charts, troubleshoot Python and Git, and prepare my English presentation script.

### Prompts

- “好的我们一部分一部分来 我觉得可以选中国 第一步做什么”

  *Let's work step by step. I think we can choose China. What should I do first?*
- “我不只是希望分析中国的 还肯定有日本的”

  *I want to include Japan as well as China.*
- “我这一大串代码要上传吗 怎么弄”

  *Do I need to upload all this code? How should I do it?*

### AI errors and corrections

ChatGPT suggested including 2025 in the international comparison. We counted the available records by year. The number of rows with electricity demand data fell from 221 in 2024 to 106 in 2025. We chose 2015–2024 for the comparison.

ChatGPT also suggested installing packages directly with `pip`. The installation failed in the managed Python environment. After reading the error message, we used `uv` to create a separate Python 3.12 environment and install the packages there.

### Verification

I ran the [Q2 notebook](Q2/Q2_run.ipynb) in VS Code using the team's CSV. I checked missing values, duplicate rows, the cleaning log, country classifications and charts. Of the 196 countries and territories with data for both 2015 and 2024, 41 saw electricity demand rise and fossil fuel generation fall between those years.

For China, Japan, the United States and Brazil, I checked the changes in generation by source against total generation, then checked generation plus net imports against demand. All differences were within 0.05 TWh. These comparisons alone cannot establish why fossil fuel generation changed.

## Q3 · Lanxuan Yi · Environmental impact

### Tools and tasks

I used ChatGPT 6.3 Astra and Codex to review CSV headers, group the available indicators, check data coverage, create charts, prepare and combine slides, and draft documentation. I also used them to learn Git and GitHub. Codex helped resolve the Q2 merge conflicts, rerun both Q2 notebooks and compile these declarations.

### Prompts

- “看一下我们teamwork1的要求，我是做第3个问题”

  *Check the requirements in teamwork1. I'm working on Question 3.*
- “看一下最外层4个csv的表头，告诉我我们目前有哪些数据”

  *Read the headers of the four CSV files at the repository root and tell me what data we have.*
- “Git如何撤回刚才的提交”

  *How can I undo my most recent Git commit?*

### AI errors and corrections

When I left the data source unspecified, the assistant could introduce outside figures or suggest values I could not trace. The Q3 notebook identifies the local files and lists the sources of the supplementary GDP data.

The assistant concluded that I could not analyze CO₂ per unit of GDP for 2015–2024 because OWID's `co2_per_gdp` series ended in 2022. I found that CO₂ emissions were still available for 2023 and 2024. I used real GDP growth from supplementary sources to extend OWID's 2022 GDP baseline, then divided emissions by estimated GDP. The [Q3 notebook](Q3/Q3.ipynb) labels the 2023 and 2024 values as estimates.

### Verification

I chose the indicators and charts for the comparison. To check the formula, the notebook recalculates CO₂ per unit of GDP for China, Japan, the United States, Brazil and the world over 2015–2022. All 40 values match OWID's published figures to three decimal places. The notebook also checks that the original historical values remain unchanged.
