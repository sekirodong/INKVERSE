# 企业微信配置参考

当前代码中保留了企业微信配置项和发送消息工具，但已注册的 Flask 路由中没有 `/wechat/callback` 回调接口。本文件仅记录当前代码可识别的配置项和注意事项，不再描述不存在的回调部署流程。

## 当前代码位置

- 配置变量：`app/config.py`
- 企业微信发送工具：`app/utils/wecom.py`
- 用户标识工具：`app/utils/user_identifier.py`

## 变量名差异

`app/config.py` 读取：

```env
WE_COM_CORP_ID=<wecom-corp-id>
WE_COM_CORP_SECRET=<wecom-secret>
WE_COM_AGENT_ID=<wecom-agent-id>
WECOM_CALLBACK_TOKEN=<wecom-callback-token>
WECOM_ENCODING_AES_KEY=<wecom-aes-key>
```

`app/utils/wecom.py` 当前读取：

```env
WECHAT_CORP_ID=<wechat-corp-id>
WECHAT_CORP_SECRET=<wechat-secret>
WECHAT_AGENT_ID=<wechat-agent-id>
```

如果要使用 `app/utils/wecom.py` 发送企业微信消息，需要设置 `WECHAT_CORP_ID`、`WECHAT_CORP_SECRET`、`WECHAT_AGENT_ID`，或先统一代码中的变量名。

## 企业微信后台需要的信息

| 信息 | 说明 |
|---|---|
| Corp ID | 企业微信管理后台“我的企业”中的企业 ID。 |
| Agent ID | 自建应用详情页中的 AgentId。 |
| Secret | 自建应用详情页中的 Secret。 |

## 发送消息能力

`app/utils/wecom.py` 提供文本消息发送工具，会：

1. 使用企业 ID 和 Secret 获取 access token。
2. 调用企业微信发送应用消息接口。
3. 向指定 `to_user` 或 `@all` 发送文本内容。

## 当前限制

- 当前 Flask app 没有注册企业微信消息回调路由。
- 文档中不要再配置 `/wechat/callback`，除非后续实际新增并注册该路由。
- 当前变量命名存在 `WE_COM_*` 与 `WECHAT_*` 两套命名，需要在代码层统一后再扩展部署说明。

## 建议验证

```bash
cd AstrBot
python -c "from app.config import Config; print(Config.WE_COM_CORP_ID, Config.WE_COM_AGENT_ID)"
```

如果后续要恢复企业微信回调能力，应先实现并注册回调蓝图，再补充公网 URL、Token、EncodingAESKey 和 Nginx 配置。