# US 类目匹配工具

这个项目用于把各国家站点的三级类目，按 `nodeLabelPathLocale` 发送给火山知识库 API，匹配到 US 知识库中最相近的一条类目，并输出交付标准要求的 Excel 表：

| 站点 | 原站点 id_level1 | 原站点 id_level2 | 原站点 id_level3 | 美国站点 id_level1 | 美国站点 id_level2 | 美国站点 id_level3 |
| --- | --- | --- | --- | --- | --- | --- |

输入文件默认读取 `交付物2/三级类目/` 下的 `categories_XX仅三列_去重.xlsx`，自动跳过 `categories_US仅三列_去重.xlsx` 和 Excel 临时锁文件。

## 安装

```powershell
python -m pip install -e .
```

## 配置

复制 `.env.example`，在本机设置真实 API Key。不要把真实密钥提交到 GitHub。

```powershell
$env:VOLCENGINE_KB_API_KEY="你的 apikey"
$env:VOLCENGINE_KB_SERVICE_RESOURCE_ID="kb-service-a3d015ba986dfc30"
```

如果需要访问外网资源或 GitHub/Hugging Face，按本机约定显式打开 7890 代理：

```powershell
$env:http_proxy="http://127.0.0.1:7890"
$env:https_proxy="http://127.0.0.1:7890"
$env:all_proxy="socks5://127.0.0.1:7890"
```

## 运行

在项目根目录执行：

```powershell
python -m us_match_leimu.cli run `
  --input-dir "交付物2\三级类目" `
  --output "matched_us_categories.xlsx" `
  --cache ".cache\matches.json"
```

常用参数：

- `--limit 100`：只处理前 100 行，适合先小批量验证。
- `--dry-run`：不调用 API，只生成空 US 匹配列的输出表。
- `--include-us`：也处理 `categories_US仅三列_去重.xlsx`，默认不处理。

命令会输出：

```text
processed=... matched=... failed=... output=...
```

如果真实 API 返回中没有可抽取的 US ID，该行美国站点三列会为空，并计入 `failed`。

## 输出规则

- `站点`：从文件名 `categories_XX仅三列_去重.xlsx` 提取 `XX`。
- `原站点 id_level1/2/3`：拆分源文件 `id` 列，少于 3 级时后面留空。
- `美国站点 id_level1/2/3`：从火山知识库 API 返回中抽取 US `id` 后拆分。
- 缓存 key 为 `站点|原站点id|nodeLabelPathLocale`，重复运行会优先复用 `.cache/matches.json`。

## 测试

```powershell
python -m pytest -q
```
