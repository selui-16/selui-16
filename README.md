# IPTV 直播清单（自用）

盒子导入地址，二选一：

- jsDelivr（推荐，国内直连可用）
  `https://cdn.jsdelivr.net/gh/selui-16/selui-16@main/docs/cn.m3u`
- GitHub 原始文件
  `https://raw.githubusercontent.com/selui-16/selui-16/main/docs/cn.m3u`

## 内容

`docs/cn.m3u` 当前 126 个频道：央视 28、卫视 39、港澳台 29、体育 7、电影 12、少儿 11。
已写入 `x-tvg-url="http://epg.51zmt.top:8000/e.xml"`，TiviMate / DIYP 导入后会自动拉节目单。

## KataBump 容器中转源

`docs/kb-live.txt` 是给 KataBump 免费容器订阅服务拉取用的可用列表（本机定时探测、剔除死链后的版本），由本机定时任务探测后自动提交推送。容器内 `app.py` 启动时及每 30 分钟从下列地址拉取，拉取失败回退容器内现有缓存：

- `https://raw.githubusercontent.com/selui-16/selui-16/main/docs/kb-live.txt`
- `https://cdn.jsdelivr.net/gh/selui-16/selui-16@main/docs/kb-live.txt`

## 每日自动更新

`.github/workflows/update-iptv.yml` 每天 05:30（北京时间）跑一次，也可在 Actions 页面手动 Run workflow：

1. 读现有 `docs/cn.m3u`，原有条目及其地址全部保留，不覆盖你在用的源；
2. 从 `vbskycn/iptv` 和 `iptv-org/iptv` 抓公开源，只补同名频道不存在的新条目；
3. 按 央视 / 卫视 / 港澳台 / 体育 / 电影 / 少儿 / 地方 重新排序后提交；
4. 没有新频道时不产生空提交。

**为什么不在 Actions 里删死链**：GitHub 的服务器不在大陆，央视和很多地方台从境外探测会被误判为死链，自动删除等于把能看的删掉。需要清理时在本机跑 `python3 update.py` 并人工确认。

## 手动维护

- 改地址：直接编辑 `docs/cn.m3u` 提交，播放器里填的地址不变；jsDelivr 有缓存，几分钟后生效。
- 换整份源：用 `txt2m3u.py` 把新的 txt 源转成 m3u，再覆盖 `docs/cn.m3u`。
- 本地验证：`python3 update.py -o /tmp/x.m3u`，先看输出再决定要不要覆盖。

## 注意

- 源来自公开分享的第三方代理服务器（集中在 45.192.97.170），**不是运营商官方源**，服务器换 IP 或关停时整份清单会失效。
- 部分条目依赖 302 跳转，老固件播放器可能不跟随，遇到黑屏先排查跳转。
- 仓库为公开仓库（jsDelivr 只能读公开库），清单内容对所有人可见。
- 仅限自用，不要再分发。
