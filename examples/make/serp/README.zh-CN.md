# Make 中的 Google SERP by Ace Data Cloud

[English](README.md)

这个独立 Make Apps Editor 项目每次执行返回一页 Google 网页、图片、新闻、地图、地点或视频结果。可以映射结果数组、相关搜索和接口返回的费用。

1. 按[私有 Make 应用配置](../README.md#set-up-a-private-testing-app)部署本目录的 `makecomapp.json`，填写目标团队的实际应用 ID、区域和版本。
2. 在 [Ace Data Cloud 控制台](https://platform.acedata.cloud/console/applications?utm_source=make&utm_medium=integration&utm_campaign=evergreen)取得有 `/v1/models` 和 `/serp/google` 权限的应用密钥。在 Make 连接密码栏填写原始密钥，无需 `Bearer`。通过 **Make an API call** 运行免费的 `GET /v1/models` 验证连接。
3. 添加 **Get Google search results**，输入关键词并选择结果类型。可选填国家或地区、语言、时间范围，或在图片搜索中选择图片大小。用 **Page number** 指定要获取的页码。
4. 将结果数组映射到下一步。例如选择 **Web**，再把 **Organic web results** 交给 Make Iterator 逐条处理标题、链接和摘要。成功查询也可能返回空数组。

每次执行发送一条 `POST /serp/google` 请求并按 [Ace Data Cloud 现行价格](https://platform.acedata.cloud/models?utm_source=make&utm_medium=integration&utm_campaign=evergreen)计费。Make 操作额度单独计算。请求状态不明时，先查调用记录再决定是否重试。Make 安装入口和目录发布仍待确认。

需要结果 `link` 中的目标网页地址时，开启 **Resolve Google redirect links**，默认值为 `false`。解析并行进行，每页最多等待 2 秒；超时或无法解析的条目保留原链接。这不会自动获取后续结果页。

[Google SERP 指南](https://platform.acedata.cloud/documents/serp-google?lang=zh-CN) · [详细密钥指南](https://platform.acedata.cloud/documents/platform-credential-create?lang=zh-CN) · [送审材料](PUBLICATION.md)
