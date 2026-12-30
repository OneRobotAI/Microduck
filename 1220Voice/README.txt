OneRobotAI MicroDuck 1220Voice · 首次公开测试
适用 Radxa ZERO 3W + 2026.12.20 软件。原始 1104 需先升到 1220。安装器核验四个源文件，差异版本会拒绝安装。
本包不含镜像，不通过 Studio 的签名更新入口导入。实机和付费 API 尚待验证。

1. 鸭子放稳、停止运动，关掉其他麦克风监听。已装独立版的用户先执行 sudo systemctl disable --now onerobot-talk。旧 StudioTalk RC1 用户先用原脚本 --remove。
2. Windows 电脑解压，双击 Install.cmd，输入鸭子局域网 IPv4，选择 I 安装或 R 卸载。需 OpenSSH 和 radxa 账号，核对主机指纹，按提示输入密码。程序会重启 Studio。
3. 其他系统或自定义账号可把 MicroDuck_1220Voice.py 传到鸭子，在脚本所在目录运行 sudo python3 MicroDuck_1220Voice.py。卸载时加 --remove。
4. 强制刷新 Studio，设置网页密码。更多 → AI 对话，保存并选择当前文字模型，测试试聊。在鸭子语音回复选择豆包语音合成 2.0，保存有合成与录音文件极速识别权限的同一个语音 Key，测试鸭子试听。
5. 在板载麦克风对话确认上传并开启。板载右声道，默认门限 240。说完停顿一秒。频繁误触发可停止后调高门限。关闭网页仍持续监听，重启默认关闭。说“停止聊天”或点停止监听。无唤醒词，附近语音片段上传豆包，识别文本及最近三轮对话交给当前模型，回复由豆包合成，可能计费。请确保在场者同意。免手持模式不调用运动和摄像头。
6. 安装使用 systemd 只读挂载，保留原版文件。后续系统升级前务必先卸载。若启动异常可在鸭子上执行 sudo python3 ~/MicroDuck_1220Voice.py --remove。卸载后 /opt/onerobot-1220voice 内保留生成的源码，不含密钥。
基线 fanhao375/microduck-replica，microduck-software-v2026.12.20。OneRobotAI 扩展只随附安装器及增量修改。
