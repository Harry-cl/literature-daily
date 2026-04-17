# GNN Literature Daily Starter

这是一个面向**可分发使用**的文献日报项目骨架，不是临时脚本。

它围绕你的真实需求设计：

- **深度学习是最高主线**
- **GNN / Graph Transformer 是重中之重**
- **植物/农学 × AI/生信** 必须覆盖
- **单细胞 / GWAS / TWAS / 调控网络 / 多组学** 必须覆盖
- **人类 / 动物中的方法学论文也要纳入**，只要它们属于高价值深度学习方法学

---

## 1. 这个版本和你师兄项目的区别

你师兄的项目更像“植物农学专项日报脚本”。

这个版本被重新设计成了：

1. **主题范围更宽**
   - 不再只盯植物；
   - 只要是高价值深度学习方法学，跨物种都保留；
   - 植物/农学文章依然额外加分。

2. **优先级更清楚**
   - 第一优先级：GNN / Graph Transformer / 图表示学习 / 知识图谱
   - 第二优先级：Transformer / Foundation Model / Multimodal / Self-supervised
   - 第三优先级：单细胞、空间组学、GWAS/TWAS、调控网络、多组学
   - 第四优先级：一般生信工具、数据库、pipeline

3. **结构更适合发给别人**
   - 查询配置独立
   - 类别规则独立
   - 代码分模块
   - 带执行教程
   - 带代码说明文档
   - 带 GitHub Actions 自动化

---

## 2. 项目结构

```text
gnn-literature-daily-starter/
├── .github/workflows/daily_report.yml
├── config/
│   ├── settings.yaml
│   ├── queries.yaml
│   └── categories.yaml
├── docs/
│   ├── EXECUTION_TUTORIAL.md
│   └── CODE_EXPLANATION.md
├── scripts/
│   └── run_daily.py
├── src/
│   ├── collectors/
│   │   ├── pubmed.py
│   │   ├── biorxiv.py
│   │   └── arxiv.py
│   ├── processors/
│   │   ├── filtering.py
│   │   └── deduplicate.py
│   ├── llm/
│   │   └── deepseek_client.py
│   ├── renderers/
│   │   └── markdown.py
│   ├── delivery/
│   │   └── zotero.py
│   └── common/
│       ├── models.py
│       └── utils.py
├── output/
├── .env.example
├── requirements.txt
└── README.md
```

---

## 3. 快速开始

### 3.1 安装依赖
```bash
pip install -r requirements.txt
```

### 3.2 配置环境变量
复制一份环境变量模板：

```bash
cp .env.example .env
```

至少要补这几个字段：

```env
DEEPSEEK_API_KEY=你的key
NCBI_EMAIL=你的邮箱
```

### 3.3 本地执行
```bash
python scripts/run_daily.py
```

如果你暂时不想调用 LLM：
```bash
python scripts/run_daily.py --skip-llm
```

### 3.4 输出位置
生成结果会写到：

- `output/literature-report-YYYY-MM-DD.md`
- `output/literature-report-YYYY-MM-DD.json`
- `output/latest.md`

---

## 4. 核心设计思想

### 4.1 为什么不用“纯 LLM 过滤”
因为那样：
- 成本更高；
- 结果漂移更大；
- 难以复现；
- 调试困难。

所以这里采用：
- **规则过滤决定进不进**
- **LLM 负责中文总结与推荐理由**

### 4.2 为什么深度学习论文可以跨物种保留
这是按你的核心需求改的：

> 重点不是“只看植物”，而是“重点关注深度学习，尤其 GNN / Graph Transformer 与生物问题的结合”。

所以只要是：
- GNN
- Graph Transformer
- Foundation model
- Transformer
- Multimodal
- 深度学习生信方法

即便研究对象是人类或动物，也保留。

### 4.3 为什么植物/农学还要加分
因为你和师兄的原始任务没有丢，只是升级了。
所以植物/农学不是唯一入口，但仍然是**优先加分维度**。

---

## 5. 后续建议

这个 starter 已经足够你开始用，但后面建议继续补三块：

1. **邮件或飞书推送**
2. **Notion / Zotero 双向同步**
3. **近 7 天 / 30 天热点趋势统计**

---

## 6. 文档入口

- 执行教程：`docs/EXECUTION_TUTORIAL.md`
- 代码解释文档：`docs/CODE_EXPLANATION.md`
