# AI Usage — Q2: Energy Transition

**Member:** Xiang Xiaoxue
**Team:** 5
**AI Tool:** ChatGPT 6.3

## 1. Tasks Assisted by AI

* Developing the research methodology.
* Writing and explaining Python code.
* Identifying missing values and preparing the cleaning log.
* Comparing electricity demand and fossil fuel generation across countries.
* Creating scatter plots, bar charts, line charts, and waterfall charts.
* Troubleshooting Python environments and Git operations.
* Organizing the analysis into Python modules and a Jupyter Notebook.
* Preparing the English presentation script.

## 2. Example Prompts

Actual prompts used during the project:

* "好的我们一部分一部分来 我觉得可以选中国 第一步做什么"

  (Let's work step by step. I think we can choose China. What should I do first?)

* "我不只是希望分析中国的 还肯定有日本的"

  (I want to analyze not only China but also Japan.)

* "我这一大串代码要上传吗 怎么弄"

  (Do I need to upload all this code? How should I do it?)

## 3. AI Errors and Corrections

AI initially suggested installing Python packages directly using pip. However, this failed because the Python installation was externally managed by uv.

After checking the error message, we created a separate Python 3.12 virtual environment and installed the required packages using uv.

AI also initially suggested including 2025 in the analysis. After inspecting the actual dataset, we found that 2025 had substantially lower data coverage. Therefore, we selected 2015–2024 for the main international comparison.

## 4. Human Verification

I ran the Python code in VS Code using the team's original dataset and inspected the outputs.

I checked the missing values, duplicate records, cleaning log, country classifications, and visualization results.

The analysis identified 196 comparable countries and territories, of which 41 met both research conditions.

I also checked the electricity generation and demand balances for China, Japan, the United States, and Brazil. The balance differences were approximately zero.

## 5. Limitations

AI was used as a learning and coding assistant. The analysis is descriptive and does not establish causal relationships between renewable energy growth and fossil fuel reduction.
