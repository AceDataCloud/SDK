# Make 中的 Seedream by Ace Data Cloud

[English](README.md)

这个独立 Make Apps Editor 项目可以生成一张 2K 图片，或按提示词编辑一张 HTTPS 参考图。支持 Seedream 5.0 Pro、5.0 Lite、4.5 和 4.0。

1. 按[私有 Make 应用配置](../README.md#set-up-a-private-testing-app)部署本目录的 `makecomapp.json`，填写目标团队的实际应用 ID、区域和版本。
2. 在 [Ace Data Cloud 控制台](https://platform.acedata.cloud/console/applications?utm_source=make&utm_medium=integration&utm_campaign=evergreen)取得有 `/v1/models`、`/seedream/images` 和 `/seedream/tasks` 权限的应用密钥。填写原始密钥，无需 `Bearer`。通过 **Make an API call** 运行免费的 `GET /v1/models` 验证连接。
3. 文生图使用 **Generate a Seedream image**，输入描述并选择模型。编辑使用 **Edit a Seedream image**，再添加一张 HTTPS 参考图。两个模块均向 `POST /seedream/images` 异步提交一次。
4. 将返回的 `task_id` 映射到 **Get a Seedream task**。处理中可以稍后查询同一个 ID，成功后使用 **Completed image URL**。请求状态不明时，先查原任务和用量记录再决定是否重试。

生成和编辑按 [Ace Data Cloud 现行价格](https://platform.acedata.cloud/models?utm_source=make&utm_medium=integration&utm_campaign=evergreen)计费，与 Make 操作额度分开。Make 安装入口和目录发布仍待确认。[公开接口](https://docs.acedata.cloud/openapi/seedream.json) · [送审材料](PUBLICATION.md)
