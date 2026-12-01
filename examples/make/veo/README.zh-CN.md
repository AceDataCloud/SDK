# Make 中的 Veo by Ace Data Cloud

[English](README.md)

这个独立 Make Apps Editor 项目支持文生视频和首帧或首尾帧生视频。生成模块异步返回任务 ID，**Get a Veo task** 用同一个 ID 查询终态并输出已完成的视频链接和视频 ID。

1. 按[私有 Make 应用配置](../README.md#set-up-a-private-testing-app)在目标团队部署本目录的 `makecomapp.json`，使用实际的 Veo app ID、区域和版本。
2. 在 [Ace Data Cloud 控制台](https://platform.acedata.cloud/console/applications?utm_source=make&utm_medium=integration&utm_campaign=evergreen)取得有 `/v1/models`、`/veo/videos` 和 `/veo/tasks` 权限的应用密钥。在 Make 连接密码栏填写原始密钥，无需 `Bearer`。通过 **Make an API call** 运行免费的 `GET /v1/models` 验证连接。
3. 生成时选择模型和画幅并填写提示词。图生视频需要按顺序填写首帧 HTTPS 图片链接和可选的尾帧链接。原生模块使用服务默认分辨率。
4. 把返回的 `task_id` 映射到 **Get a Veo task**。处理中可稍后查询同一个 ID，成功后使用 **Completed video URL**。请求超时或任务失败时，先查原任务或请求历史再决定是否重试。

视频生成按 [Ace Data Cloud 现行价格](https://platform.acedata.cloud/models?utm_source=make&utm_medium=integration&utm_campaign=evergreen)计费，与 Make 操作额度分开。Make 安装入口和目录发布仍待确认。[公开接口](https://docs.acedata.cloud/openapi/veo.json) · [送审材料](PUBLICATION.md)
