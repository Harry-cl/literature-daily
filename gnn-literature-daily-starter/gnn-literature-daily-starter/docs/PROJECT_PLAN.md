# 项目实施蓝图

## 一、项目定位

项目名称建议：**BioGraph Daily / 深度学习与生物信息学文献日报**

目标：每天自动追踪与以下主题相关的最新论文，并生成中文结构化日报：
- GNN / Graph Transformer / 图表示学习
- 深度学习 / Foundation Model / Multimodal
- 单细胞 / 空间组学
- GWAS / TWAS / 基因组预测
- 调控网络 / 多组学整合
- 植物 / 农学 × AI / 生信
- 人类 / 动物中的高价值方法学论文

## 二、最小可用版本

1. 三源采集：PubMed + bioRxiv + arXiv
2. 本地规则过滤
3. 近似去重
4. DeepSeek 中文总结
5. Markdown 日报输出
6. GitHub Actions 定时运行

## 三、第二阶段增强

1. 近 7 天热点趋势
2. 邮件 / 飞书推送
3. HTML 页面
4. Zotero 自动同步
5. 文章主题聚类
6. Top paper 人工审校白名单

## 四、第三阶段增强

1. 历史数据库
2. 仪表盘
3. 用户可选主题模板
4. 多语言版本
5. 每周 / 每月综述自动生成
