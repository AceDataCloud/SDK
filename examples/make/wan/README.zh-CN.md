# Make 中的 Wan by Ace Data Cloud

[English](README.md)

这个独立 Make Apps Editor 项目支持 Wan 2.6 文生视频和首帧图生视频。生成模块异步返回任务 ID，可查询同一个 ID 获取视频。

1. 按[私有 Make 应用配置](../README.md#set-up-a-private-testing-app)部署本目录的 `makecomapp.json`，填写目标团队的实际应用 ID、区域和版本。
2. 在 [Ace Data Cloud 控制台](https://platform.acedata.cloud/console/applications?utm_source=make&utm_medium=integration&utm_campaign=evergreen)取得有 `/v1/models`、`/wan/videos` 和 `/wan/tasks` 权限的应用密钥。填写原始密钥，无需 `Bearer`。通过 **Make an API call** 运行免费的 `GET /v1/models` 验证连接。
3. 文生视频使用 **Generate a Wan video from text**，填写描述和时长，模块使用 `wan2.6-t2v`。首帧图生视频使用 **Generate a Wan video from an image**，添加 HTTPS 首帧并选择 `wan2.6-i2v` 或 `wan2.6-i2v-flash`。每次执行向 `POST /wan/videos` 异步提交一次。
4. 将返回的 `task_id` 映射到 **Get a Wan task**。处理中可以稍后查询同一个 ID，成功后使用 **Completed video URL**。请求状态不明时，先查原任务和用量记录再决定是否重试。

生成按 [Ace Data Cloud 现行价格](https://platform.acedata.cloud/services/wan?tab=pricing)计费，与 Make 操作额度分开。Make 安装入口和目录发布仍待确认。

上述原生模块仍使用 Wan 2.6。若要使用 Wan 2.7 或 `wan2.6-r2v-flash`，通过 **Make an API call** 向 `POST /wan/videos` 提交一次，再用原任务 ID 调用 `POST /wan/tasks`。成功后从任务记录的 `response.data.video_url` 获取视频地址。

[Wan 视频指南](https://platform.acedata.cloud/documents/wan-videos?lang=zh-cn) · [密钥指南](https://platform.acedata.cloud/documents/platform-credential-create?lang=zh-cn) · [送审材料](PUBLICATION.md)
