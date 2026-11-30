import os
import time
import hashlib
import requests
from xml.etree import ElementTree as ET

APPID = os.getenv("WECHAT_MP_APPID")
APPSECRET = os.getenv("WECHAT_MP_APPSECRET")
TOKEN = os.getenv("WECHAT_MP_TOKEN")  # 用于验签
_AES_KEY = os.getenv("WECHAT_MP_AES_KEY")  # 如果启用加密，需要实现解密

_token_cache = {"access_token": None, "expires_at": 0}

def _sha1_signature(token, timestamp, nonce):
    arr = sorted([token, timestamp, nonce])
    s = "".join(arr)
    return hashlib.sha1(s.encode()).hexdigest()

def validate_signature(signature, timestamp, nonce):
    if not TOKEN:
        return False
    return signature == _sha1_signature(TOKEN, timestamp, nonce)

def get_access_token():
    now = int(time.time())
    if _token_cache["access_token"] and _token_cache["expires_at"] > now + 10:
        return _token_cache["access_token"]
    url = f"https://api.weixin.qq.com/cgi-bin/token?grant_type=client_credential&appid={APPID}&secret={APPSECRET}"
    r = requests.get(url, timeout=10)
    r.raise_for_status()
    j = r.json()
    if "access_token" not in j:
        raise RuntimeError(f"get_access_token failed: {j}")
    _token_cache["access_token"] = j["access_token"]
    _token_cache["expires_at"] = now + int(j.get("expires_in", 7200))
    return _token_cache["access_token"]

def send_custom_text(openid, text):
    """
    send custom service message to a user (OpenID required)
    """
    token = get_access_token()
    url = f"https://api.weixin.qq.com/cgi-bin/message/custom/send?access_token={token}"
    payload = {
        "touser": openid,
        "msgtype": "text",
        "text": {"content": text}
    }
    r = requests.post(url, json=payload, timeout=10)
    r.raise_for_status()
    j = r.json()
    if j.get("errcode") != 0:
        raise RuntimeError(f"send_custom_text failed: {j}")
    return j

def parse_mp_xml(raw_xml):
    """
    parse incoming mp xml and return (from_user, content)
    """
    try:
        root = ET.fromstring(raw_xml)
        from_user = None
        content = None
        for child in root:
            tag = child.tag.lower()
            if tag.endswith("fromusername"):
                from_user = child.text
            if tag.endswith("content"):
                content = child.text
        return from_user, content
    except Exception:
        return None, None

