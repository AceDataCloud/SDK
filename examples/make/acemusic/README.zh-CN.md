# Make 中的 ACE Music

在 Make Apps SDK 扩展打开 `makecomapp.json`，为本地清单绑定自己的 Make 测试应用，再在应用编辑器同步模块。源码不含正式环境地址、应用 ID 或密钥。

登录[应用列表](https://platform.acedata.cloud/console/applications)，打开**通用应用**。点击 **API KEY** 旁的复制按钮。

![点击图中标注 1 的按钮复制通用应用 API Key](https://raw.githubusercontent.com/AceDataCloud/NanoBananaDify/2522b2f57210597af2db866445319334a1677a23/_assets/tutorial/get-api-key-en.png)

在 Make 连接的 **AceDataCloud API token** 字段中粘贴原始 Key。确认它有 ACE Music 权限。连接检查只读取一页任务历史。

首次生成歌曲时选择 `acemusic-v1.1`，填写提示词并提交一次。将返回的 `task_id` 映射到 **Retrieve task (ACE Music)**，处理中继续查询同一个 ID，成功后使用 `audio_urls` 试听或下载。完整的歌曲组交付两首候选，部分失败仍返回已完成音轨。如果提交或查询返回 `submission_unknown`，停止轮询，保留任务 ID、Trace ID 和可用的错误信息并联系支持，不要重提。未收到响应时，先核对任务历史。

融合时填写自己拥有的两首或三首不同且兼容的平台音轨 ID，不要填任务 ID。v1.1 自定义生成、翻唱和融合可选填 **Style influence**，取值为 1–100 的整数，留空时由服务端使用默认值 80。它与翻唱和融合的 **Audio influence** 分开设置。

使用 **Import a reference asset** 导入参考图片，再通过原任务 ID 取回 `asset_id` 和 `asset_type` 并传给 **Generate from a reference asset**。可重复使用有效的图片 ID；过期后重新导入原图并使用新 ID。**Get a reference asset** 和 **List reference assets** 是免费读取。素材导入、歌曲生成和写词分别计价。

[歌曲生成指南](https://platform.acedata.cloud/documents/acemusic-audios-integration?lang=zh-cn) · [参考素材指南](https://platform.acedata.cloud/documents/acemusic-assets-integration?lang=zh-cn) · [当前价格](https://platform.acedata.cloud/services/acemusic?tab=pricing) · [密钥指南](https://platform.acedata.cloud/documents/platform-credential-create?lang=zh-cn)

如果应用密钥有 `/v1/models` 权限，可通过 **Make an API call** 运行 `GET /v1/models` 免费检查连接。私有场景测试和发布所需材料见[送审说明](PUBLICATION.md)。
