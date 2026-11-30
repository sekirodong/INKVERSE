import os
import time
import requests

# 环境变量：WECHAT_CORP_ID, WECHAT_CORP_SECRET, WECHAT_AGENT_ID
_CORP_ID = os.getenv("WECHAT_CORP_ID")
_CORP_SECRET = os.getenv("WECHAT_CORP_SECRET")
_AGENT_ID = int(os.getenv("WECHAT_AGENT_ID") or 0)

_token_cache = {"access_token": None, "expires_at": 0}

def get_access_token():
    """
    简单缓存 access_token（不过期后重新取）。生产中建议用 redis 缓存并处理错误重试。
    """
    now = int(time.time())
    if _token_cache["access_token"] and _token_cache["expires_at"] > now + 10:
        return _token_cache["access_token"]

    url = f"https://qyapi.weixin.qq.com/cgi-bin/gettoken?corpid={_CORP_ID}&corpsecret={_CORP_SECRET}"
    r = requests.get(url, timeout=10)
    r.raise_for_status()
    j = r.json()
    if j.get("errcode") != 0:
        raise RuntimeError(f"gettoken failed: {j}")
    token = j["access_token"]
    expires_in = j.get("expires_in", 7200)
    _token_cache["access_token"] = token
    _token_cache["expires_at"] = now + int(expires_in)
    return token

def send_text(to_user, text):
    """
    发送文本消息给企业微信用户（to_user 可以是 userid 或 @all）
    """
    token = get_access_token()
    url = f"https://qyapi.weixin.qq.com/cgi-bin/message/send?access_token={token}"
    payload = {
        "touser": to_user,
        "msgtype": "text",
        "agentid": _AGENT_ID,
        "text": {"content": text},
        "safe": 0
    }
    r = requests.post(url, json=payload, timeout=10)
    r.raise_for_status()
    j = r.json()
    if j.get("errcode") != 0:
        raise RuntimeError(f"send_text failed: {j}")
    return j

