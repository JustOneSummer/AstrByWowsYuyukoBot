"""data_user 私有服务接入（wws auth / wws 授权）。

本文件属于私有扩展，整个 data_user 目录已加入 .gitignore，不会提交到仓库。
接口与 yuyuko 同源（复用 hikari_config.yuyuko_url 与 yuyuko 客户端）。
"""

import json

from hikari_core.core.config import hikari_config
from hikari_core.core.http_client import get_client_yuyuko_auth
from hikari_core.core.http_error_handler import handle_yuyuko_errors
from hikari_core.core.model import Hikari_Model


@handle_yuyuko_errors()
async def get_user_wows_auth(hikari: Hikari_Model) -> Hikari_Model:
    """查询当前平台用户在 data_user 服务的授权信息（wws 授权 / wws auth）。

    始终以**发送者本人**的平台身份查询（platformId/platformType 取自
    UserInfo_Model），无法查询他人。
    """
    url = f'{hikari_config.yuyuko_url}/data/user/wows'
    params = {
        # 'platformType': hikari.UserInfo.Platform,
        # 'platformId': hikari.UserInfo.PlatformId,
    }
    client_yuyuko = await get_client_yuyuko_auth(hikari.UserInfo)
    resp = await client_yuyuko.get(url, params=params, timeout=20)
    result = json.loads(resp.content)

    if result.get('code') == 200 and result.get('message') == 'success':
        if result.get('data'):
            return hikari.success(result['data'])
        return hikari.failed('该用户似乎还未在 data_user 服务授权')
    else:
        return hikari.failed(f"{result.get('message', '请求失败')}")
