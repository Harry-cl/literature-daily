# 代码解释文档

这份文档讲的是：  
**每个文件是干什么的，为什么要这样拆，后续应该改哪里。**

---

## 一、总体架构

项目不是一个“大而全平台”，而是一个可维护的流水线：

```text
数据采集 → 统一结构 → 主题过滤 → 去重 → LLM 总结 → Markdown 输出 → 可选写入 Zotero
```

这样拆的原因是：

- 每一步都能单独调试；
- 后续更换数据源不会影响后面模块；
- 后续更换 LLM 不会影响采集模块；
- 后续换输出格式（HTML/邮件/飞书）也不用改前面逻辑。

---

## 二、各目录的职责

### 1. `config/`
放“经常会改、但不该写死在代码里”的内容。

#### `settings.yaml`
控制：
- 数据源是否启用；
- 各源回溯天数；
- 默认最大返回数；
- 输出设置；
- Zotero 是否启用。

#### `queries.yaml`
控制：
- PubMed 查询式
- bioRxiv 检索主题
- arXiv 查询式

这里体现的是“我要抓什么”。

#### `categories.yaml`
控制：
- 主题标签；
- 关键词；
- 优先级分数；
- 是否命中就保留；
- 植物加分；
- 排除词。

这里体现的是“抓回来以后，什么算重要”。

---

## 三、核心数据结构

### `src/common/models.py`

这里定义了 `Article` 数据类。

为什么一定要有它？

因为：
- PubMed 有 PMID；
- bioRxiv 有 DOI；
- arXiv 有 Atom entry；
- 三者字段完全不一样。

如果不先统一成一个对象，后面过滤、排序、输出都会非常乱。

`Article` 里最重要的字段有：

- `source`：来源
- `title`：标题
- `abstract`：摘要
- `authors`：作者
- `published_at`：日期
- `journal_or_server`：期刊或服务器
- `doi`
- `url`
- `categories`：命中的主题标签
- `matched_keywords`：命中的关键词
- `score`：优先级分数
- `summary_*`：LLM 总结结果

---

## 四、采集模块

### 1. `src/collectors/pubmed.py`

职责：
- 调用 PubMed E-utilities；
- 先 `esearch` 找 PMID；
- 再 `efetch` 拿详细信息；
- 解析标题、摘要、作者、单位、DOI、PMID。

为什么这样做？
因为 PubMed 官方推荐的常见模式就是：
- 先搜索
- 再批量取详情

而不是一个 PMID 一个 PMID 地单独打请求。

### 2. `src/collectors/biorxiv.py`

职责：
- 从 bioRxiv API 抓近几天的预印本详情；
- 把结果转成统一 `Article` 结构。

为什么这里不在 API 层面做复杂布尔筛选？
因为 bioRxiv 的 API 能力没有 PubMed 那么灵活。  
所以更稳的策略是：
- 先把近几天内容抓回来；
- 再在本地用统一规则过滤。

### 3. `src/collectors/arxiv.py`

职责：
- 调 arXiv API；
- 用 query 搜索；
- 解析 Atom feed；
- 抽取 title、summary、published、author、id 等字段。

为什么 arXiv 还要保留？
因为很多新方法特别是：
- 图学习
- Transformer
- Foundation model

往往会先出现在 arXiv。

---

## 五、过滤模块

### `src/processors/filtering.py`

这是项目的“主题大脑”。

它做了两件事：

#### 第一件：判定是否保留
逻辑不是“只要是植物就保留”，也不是“只要有 AI 就保留”。

而是：

- 命中 `graph_ml`、`deep_learning_core`、`bioinformatics_method` 等方法优先类  
  → 即便不是植物，也保留  
- 命中单细胞、GWAS、TWAS、调控网络等应用主题  
  → 更倾向要求植物/农学关键词加分  
- 没命中核心主题  
  → 丢弃

#### 第二件：计算排序分数
得分越高，越靠前。

你现在的设计重点是：
- GNN / Graph Transformer 得分最高
- 深度学习核心方法次之
- 单细胞 / GWAS / TWAS / 调控网络 / 多组学再往后
- 普通工具类最低

这个分数直接决定：
- 今日重点推荐排谁前面；
- 完整文献列表如何排序。

---

## 六、去重模块

### `src/processors/deduplicate.py`

去重分两层：

#### 第一层：精确去重
按：
- DOI
- 来源 + identifier
- 标题 key

#### 第二层：近似标题去重
用标题相似度去挡住这类重复：
- 同一文章来自不同源
- 版本号不同
- 标题标点略有差异

为什么一定要做？
因为：
- 预印本和正式发表版可能重复；
- PubMed / bioRxiv / arXiv 之间也可能有重合概念文章；
- 不去重会让日报质量很差。

---

## 七、LLM 总结模块

### `src/llm/deepseek_client.py`

这里的职责很单纯：

- 把标题、摘要、分类送给 DeepSeek；
- 要求它输出 JSON；
- 再写回 `Article`。

为什么要求 JSON？
因为 JSON 最稳：
- 好解析；
- 不容易因为格式飘逸导致崩；
- 后面也更容易转 HTML、邮件、数据库。

为什么 LLM 不负责主过滤？
因为：
- 成本高；
- 不稳定；
- 可解释性差；
- 很难复现。

所以这里让 LLM 做它擅长的事：
- 中文学术总结
- 提炼“为什么值得关注”

---

## 八、输出模块

### `src/renderers/markdown.py`

职责：
- 按统一模板生成日报 Markdown。

它默认输出：
1. 今日概览  
2. 今日重点推荐  
3. 完整文献列表  

为什么先用 Markdown？
因为 Markdown：
- 够轻；
- 易于 Git 管理；
- 易于发给别人；
- 后续转 HTML、Notion、邮件都方便。

---

## 九、Zotero 模块

### `src/delivery/zotero.py`

职责：
- 把 `Article` 转成 Zotero 可写对象；
- 调 Zotero Web API 写入文献库。

为什么把它单独拆出来？
因为 Zotero 不是核心流程。  
核心流程是“生成日报”。  
Zotero 是“可选分发能力”。

---

## 十、主入口

### `scripts/run_daily.py`

这是整个项目真正的主控文件。

执行顺序是：

1. 读取配置  
2. 抓 PubMed / bioRxiv / arXiv  
3. 合并  
4. 过滤  
5. 去重  
6. 可选调用 DeepSeek  
7. 输出 Markdown / JSON  
8. 可选写入 Zotero  

为什么把所有流程集中在这里？
因为交接时别人只需要知道：

> 跑这个文件，就能出日报。

---

## 十一、为什么这套结构适合继续扩展

后面你要加功能时，基本不会推翻架构：

### 加邮件推送
新增 `src/delivery/email.py`

### 加飞书/企业微信
新增 `src/delivery/feishu.py`

### 加 HTML 页面
新增 `src/renderers/html.py`

### 加每周总结
新增 `scripts/run_weekly.py`

### 加趋势统计
新增 `src/analytics/trends.py`

### 加数据库
把 `output/*.json` 改为入库即可

---

## 十二、你后续最应该改的地方

### 1. 最优先改：`config/queries.yaml`
因为它决定抓回来的文章池子够不够准。

### 2. 第二优先改：`config/categories.yaml`
因为它决定最终日报气质：
- 更偏植物？
- 更偏方法学？
- 更偏单细胞？
- 更偏 GNN？
都在这里改。

### 3. 第三优先改：`markdown.py`
如果你想给导师/组会看得更舒服，可以改这里的排版。

---

## 十三、我对这份 starter 的定位

这不是“已经打磨到商用 SaaS 的成品”。

它的定位是：

- 一份结构正确的正式项目骨架；
- 一份能快速跑起来的研究工具底座；
- 一份能继续扩写、能交接、能发给别人用的版本。

它比“单文件脚本”强得多，也比“一上来做复杂平台”稳得多。
