# 网页元数据

将 JSON 文件通过 `--metadata` 传给 `render_report_bundle.py` 或 `render_report_web.py`。

## 基础字段

| 字段 | 说明 |
| --- | --- |
| `brand` | 左侧品牌名称，默认 `Alpha Research` |
| `eyebrow` | 页面标题上方的英文分类 |
| `subtitle` | 报告副标题；正文含 `cover-subtitle` 时优先使用正文值 |
| `company_name` | 研究对象名称 |
| `security_code` | 证券代码 |
| `market` | 市场或板块 |
| `industry` | 行业 |
| `rating` | 投资评级 |
| `rating_note` | 评级补充说明 |
| `target_price` | 目标价区间 |
| `current_price` | 当前价 |
| `quote_date` | 行情日期 |
| `disclosure_period` | 最新披露期 |
| `report_date` | 报告日期 |
| `disclaimer` | 页脚免责声明 |

## 可视化字段

`metrics` 用于覆盖默认指标卡片。最多展示 8 个：

```json
{
  "metrics": [
    {
      "label": "A 股收盘价",
      "value": "253.00 元",
      "badge": "近一年 +224.6%",
      "foot": "2026-05-29 收盘",
      "tone": "",
      "icon": "price"
    }
  ]
}
```

`tone` 可填 `red`，用于风险或高预期提示。`icon` 可填 `chart`、`calendar`、`price`、`star`、`valuation`。

`highlights` 用于展示进入正文前的阅读重点：

```json
{
  "highlights": [
    {
      "title": "产业位置稀缺",
      "detail": "AI 服务器互连价值量持续提升"
    }
  ]
}
```

`overview` 用于覆盖标题下方的概览表格。最多展示 6 项：

```json
{
  "overview": [
    {
      "label": "证券代码",
      "value": "688008.SH",
      "detail": "科创板 · 半导体"
    }
  ]
}
```

## 完整样例

```json
{
  "eyebrow": "SEMICONDUCTOR & AI INFRASTRUCTURE",
  "company_name": "澜起科技",
  "security_code": "688008.SH",
  "market": "科创板",
  "industry": "半导体",
  "rating": "中性",
  "rating_note": "高预期定价区",
  "target_price": "220-270 元",
  "current_price": "253.00 元",
  "quote_date": "2026-05-29",
  "disclosure_period": "2026Q1",
  "report_date": "2026-05-31"
}
```
