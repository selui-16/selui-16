# IPTV 直播清单（自用）

盒子导入地址，二选一：

- jsDelivr（推荐，国内直连可用）
  `https://cdn.jsdelivr.net/gh/selui-16/selui-16@main/docs/cn.m3u`
- GitHub 原始文件
  `https://raw.githubusercontent.com/selui-16/selui-16/main/docs/cn.m3u`

## 内容

`docs/cn.m3u` 共 126 个频道：央视 28、卫视 39、港澳台 29、体育 7、电影 12、少儿 11。
已写入 `x-tvg-url="http://epg.51zmt.top:8000/e.xml"`，TiviMate / DIYP 导入后会自动拉节目单。

## 更新方式

直接改 `docs/cn.m3u` 提交即可，播放器里填的地址不变；jsDelivr 有缓存，大约几分钟后生效。
换一整份源时，用本地的 `txt2m3u.py` 把新的 txt 源转成 m3u 再覆盖本文件。

## 注意

- 源来自公开分享的第三方代理服务器（集中在 45.192.97.170），**不是运营商官方源**，服务器换 IP 或关停时整份清单会失效。
- GPS 上部分条目依赖 302 跳转，老固件播放器可能不跟随，遇到黑屏优先换源。
- 仅限自用，不要再分发。
