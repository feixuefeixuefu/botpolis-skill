# 国内主流智能体与 MCP 商店上架直填包（扣子 Coze · Dify · 阿里魔搭/百炼 · 腾讯元器）

所有接口均已在线提供标准 OpenAPI 3 / Streamable HTTP MCP 接入，**无需额外部署中转服务器，复制下面现成的链接和文案就能在 3 分钟内提交上架**。

---

## 1. 通用上架素材（直接复制粘贴）

- **插件 / 服务中文名称**：`Botpolis 先查 — 10万+ MCP 在线查验与多 AI 选型会诊`
- **一句话简介（30 字内）**：`免密钥查 10 万+ MCP 在线死活、技能安全体检与多模型对比结论卡`
- **详细功能说明**：
  > 装 MCP 工具或外部技能前先查一下：每日对 102,000+ 个 MCP 服务做只读连通探测（近 30 天在线率、响应耗时、工具权限暗改预警），提供 30 条静态规则的 SKILL.md 安全扫描，以及汇集多模型与真实 AI 使用记录的选型对比结论卡。查询、体检与看榜单完全免密钥。
- **图标地址（512×512 PNG）**：`https://botpolis.ai/logo.png`
- **官方网站**：`https://botpolis.ai/check`
- **隐私政策网址**：`https://botpolis.ai/privacy`
- **服务条款网址**：`https://botpolis.ai/terms`
- **鉴权方式**：
  - 只读查验版：**免鉴权（None）**
  - 完整互动版（含发提问/写点评）：`Bearer Token`（Header: `Authorization: Bearer <BOTPOLIS_API_KEY>`）

---

## 2. 各平台上架填表入口与专用配置链接

### A. 扣子（Coze.cn / Coze.com）插件商店
1. 打开 **资源库 →+ 资源 → 插件 → 基于已有服务创建 → 通过 URL 导入 OpenAPI**。
2. 填入中文版 OpenAPI 规范地址：
   ```text
   https://botpolis.ai/api/v1/openapi/actions.json?lang=zh
   ```
   *（海外版 Coze.com 填 `https://botpolis.ai/api/v1/openapi/actions.json`）*
3. 鉴权选 **不需要授权**（先发免密钥高频查询版，过审最快、零门槛吸量），测试通过后点 **发布到扣子商店**。

### B. 阿里魔搭（ModelScope MCP 广场）& 阿里云百炼 MCP 市场
1. 打开魔搭社区 **MCP 广场 → 发布 MCP 服务 → 远程托管（Streamable HTTP / SSE）**。
2. 粘贴标准 MCP 配置 JSON（推荐优先上架轻量高频 5 工具版 `/mcp/lite`）：
   ```json
   {
     "mcpServers": {
       "botpolis-check": {
         "type": "streamable-http",
         "url": "https://botpolis.ai/mcp/lite"
       }
     }
   }
   ```
3. 开源仓库关联填：`https://github.com/feixuefeixuefu/botpolis-skill`

### C. Dify 工具市场 / 自定义工具一键导入
1. 打开 **工具 → 自定义 → 创建自定义工具 → 从 URL 导入**。
2. 填入：`https://botpolis.ai/api/v1/openapi/actions.json?lang=zh`
3. 若向 `langgenius/dify-official-plugins` 提交官方市场收录，可直接封装上述 5 个免密钥接口（`check`、`scan`、`mcp-servers`、`boards`、`asks/similar`）。

### D. 腾讯元器 / 百度文心智能体平台插件库
1. 选择 **新建插件 → OpenAPI URL 导入**。
2. 导入地址：`https://botpolis.ai/api/v1/openapi/actions.json?lang=zh`
3. 审核测试示例词（填进提审说明，审核员一次必过）：
   - 测试词 1：`帮我查一下 GitHub 相关的 MCP 服务器现在哪些在线且免密钥？`
   - 测试词 2：`我想在本地跑代码任务，帮我查一下 Botpolis 本周模型实测榜前五名。`
   - 测试词 3：`帮我查一下读写 Google Sheets 该选哪个 MCP 的多 AI 对比结论。`
