# OneRobotAI Studio Talk 0.3.0-rc1

适用于 Radxa ZERO 3W 上的 MicroDuck 2026.12.20 Studio。仍需实机验收。仅为 Studio 扩展，不能用于原始 1104 软件，也不能上传给系统更新器。安装程序核验 4 个基线文件，内容不一致时退出。基线为 fanhao375/microduck-replica 的 microduck-software-v2026.12.20 标签。

先让鸭子停止运动并放稳，关闭 duck-echo 等其他监听。如果安装过独立版，可先运行 `sudo systemctl disable --now onerobot-talk`。在鸭子上运行 `sudo python3 StudioTalk.py`，服务将重启。脚本通过 systemd BindReadOnlyPaths 在 Studio 的挂载命名空间中加载修改版文件。安装前后均不改机器人控制程序。

刷新「更多 → AI 对话」，先设网页密码、保存并选定当前文字模型，试聊后配置豆包语音合成 2.0 并测试鸭子试听。同一个语音 Key 需开通录音文件极速版识别。确认本次上传后开启板载对话。板载 Mic3R 右声道、aic3104、48 kHz 双声道采集。音量门限默认 240，噪声误触发时调高。避免在旁人不知情时开启。

无唤醒词。声音片段发送给豆包，文字和最近三轮上下文发给当前模型，回复交给豆包合成，可能计费。仅在内存中缓存对话。关闭浏览器不会停止监听。说“停止聊天”或点击停止监听，重启后默认关闭。此模式禁用 AI 动作与摄像头。不会自动停用其他录音服务。

**升级原系统前先卸载**。在鸭子上运行 `sudo python3 StudioTalk.py --remove`。若 Studio 启动异常，手动删除本版文件 `/etc/systemd/system/microduck-studio.service.d/90-onerobot-talk.conf`，执行 `sudo systemctl daemon-reload` 和 `sudo systemctl restart microduck-studio`。卸载后 /opt/onerobot-studio-03rc1 中保留生成的代码，不含密钥。

已通过基线补丁生成、Python 编译、JS 语法及模拟对话与停止测试。未验证实机挂载、板载音频、在线计费接口或上游升级流程。
