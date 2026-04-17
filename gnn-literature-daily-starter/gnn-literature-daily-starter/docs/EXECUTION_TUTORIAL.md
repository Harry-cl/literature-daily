# 执行教程

这份教程是给**第一次接手这个项目的人**看的。  
目标不是解释所有技术细节，而是让别人照着也能跑起来。

---

## 一、项目用途

这个项目每天自动抓取：

- PubMed
- bioRxiv
- arXiv

中的新文献，然后按“深度学习优先、生物信息学相关、GNN/Graph Transformer 最高优先级”的规则做筛选，最后生成一份中文文献日报。

---

## 二、适用主题范围

本项目默认覆盖以下方向：

- 深度学习 × 生物信息学
- GNN / Graph Transformer × 生物问题
- 单细胞 / 空间组学 × 深度学习
- GWAS / TWAS / 基因组预测 × 深度学习
- 调控网络 / 多组学整合 × 深度学习
- 植物 / 农学 × AI / 生信
- 人类 / 动物中的高价值方法学论文

如果后续想改主题，优先改：
- `config/queries.yaml`
- `config/categories.yaml`

---

## 三、运行前准备

### 1. Python 版本
建议 Python 3.11。

### 2. 安装依赖
在项目根目录执行：

```bash
pip install -r requirements.txt
```

### 3. 配置环境变量
把模板复制成真实配置：

```bash
cp .env.example .env
```

然后至少填写：

```env
DEEPSEEK_API_KEY=你的 DeepSeek key
NCBI_EMAIL=你的邮箱
```

推荐同时填写：

```env
NCBI_TOOL=gnn-literature-daily
NCBI_API_KEY=你的 NCBI key
DEEPSEEK_BASE_URL=https://api.deepseek.com
DEEPSEEK_MODEL=deepseek-chat
REPORT_TITLE=深度学习与生物信息学文献日报
```

### 4. Zotero 可选配置
如果需要自动写入 Zotero，再补：

```env
ZOTERO_LIBRARY_TYPE=user
ZOTERO_LIBRARY_ID=你的库 ID
ZOTERO_API_KEY=你的写权限 key
```

---

## 四、本地运行

### 方案 A：完整运行
```bash
python scripts/run_daily.py
```

这会执行：

1. 抓文献  
2. 规则过滤  
3. 去重  
4. 调用 DeepSeek 生成中文总结  
5. 输出 Markdown 和 JSON 日报  

### 方案 B：先跳过 LLM 调试
```bash
python scripts/run_daily.py --skip-llm
```

适合在以下场景使用：
- 先调 query 是否合理；
- 先调筛选逻辑是否符合预期；
- API key 还没准备好；
- 想先减少调用成本。

### 方案 C：写入 Zotero
```bash
python scripts/run_daily.py --push-zotero
```

---

## 五、输出文件在哪里

运行结束后，默认生成：

- `output/literature-report-YYYY-MM-DD.md`
- `output/literature-report-YYYY-MM-DD.json`
- `output/latest.md`

推荐你主要看：
- `latest.md`：当天最终日报
- `YYYY-MM-DD.json`：结构化数据，便于二次分析

---

## 六、怎么改主题

### 情况 1：想扩大或缩小检索范围
改 `config/queries.yaml`

例如你想更强调：
- Graph foundation model
- Cell-cell interaction
- Protein language model

就往 query 里补这些词。

### 情况 2：想调整优先级
改 `config/categories.yaml`

你可以：
- 提高 `graph_ml` 的 priority
- 下调普通 `bioinformatics_method`
- 给新的类别新增 `keep_if_matched`

### 情况 3：想关闭某个数据源
改 `config/settings.yaml`

例如：
```yaml
sources:
  pubmed:
    enabled: true
  biorxiv:
    enabled: false
  arxiv:
    enabled: true
```

---

## 七、GitHub Actions 自动运行

项目已经附带 `.github/workflows/daily_report.yml`。

### 使用方法
1. 把项目推到 GitHub 仓库  
2. 打开仓库 Settings → Secrets and variables → Actions  
3. 添加这些 secrets：
   - `DEEPSEEK_API_KEY`
   - `DEEPSEEK_BASE_URL`
   - `DEEPSEEK_MODEL`
   - `NCBI_EMAIL`
   - `NCBI_API_KEY`
   - （可选）`ZOTERO_LIBRARY_TYPE`
   - （可选）`ZOTERO_LIBRARY_ID`
   - （可选）`ZOTERO_API_KEY`

4. 启用 Actions  
5. 可手动点 `workflow_dispatch` 先跑一次

---

## 八、推荐上线顺序

不要一步到位全开。建议按这个顺序：

### 第一步：本地 `--skip-llm`
先看抓取和筛选是否合理。

### 第二步：本地完整运行
确认摘要生成质量。

### 第三步：GitHub Actions
确认自动日报稳定生成。

### 第四步：接 Zotero / 飞书 / 邮件
确认输出能送到真正使用场景。

---

## 九、常见问题

### 1. 为什么文章太多或太杂？
先检查：
- `config/queries.yaml` 是否过宽；
- `config/categories.yaml` 是否把太泛的方法词也设成高优先级；
- 是否需要增加排除词。

### 2. 为什么植物文献占比太低？
因为当前设计是“深度学习优先，植物加分”，不是“植物限定”。  
如果你要更偏植物，可以：
- 增加植物 query；
- 提高 `plant_focus` 的 `priority_bonus`；
- 在 filter 里加入最小植物比例控制。

### 3. 为什么有些文章没摘要？
有些来源本身元数据不完整。  
这种情况下建议保留，但在总结时标记“摘要未充分说明”。

### 4. 为什么建议保留 JSON 输出？
因为以后你想做：
- 热点趋势统计
- 关键词频次
- 每周精选
- 主题聚类
- 可视化仪表盘

都离不开结构化原始数据。

---

## 十、交接给别人时要说明什么

如果你把项目发给别人，至少要告诉对方：

1. 这是一个**规则筛选 + LLM 总结**的项目，不是纯生成式搜索；
2. 主题优先级写在 `config/categories.yaml`；
3. 检索范围写在 `config/queries.yaml`；
4. 主入口是 `scripts/run_daily.py`；
5. 自动运行依赖 GitHub Secrets；
6. 最终看 `output/latest.md`。
