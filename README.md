# OneRobotAI · MicroDuck

开源双足机器人 · 强化学习 · 具身智能

基于 MicroDuck的开源机器人学习、实践与二次开发项目，持续跟进上游技术更新。

## 拼装与训练

| [Microduck 拼装工作室](https://github.com/OneRobotAI/Microduck_Assembly) | [Microduck 训练平台](https://github.com/OneRobotAI/Microduck_Training) |
| --- | --- |
| 在浏览器中拖动 3D 零件，练习整机拼装、舵机接线和螺丝安装。 | 体验免 GPU 演示，或连接本地 GPU 和远程服务器进行训练。 |
| [在线拼装](https://onerobotai.github.io/Microduck_Assembly/) · [拼装教程](https://github.com/OneRobotAI/Microduck_Assembly#readme) | [训练台使用说明](https://github.com/OneRobotAI/Microduck_Training/tree/main/software/training-studio#readme) · [Windows 准备步骤](https://github.com/OneRobotAI/Microduck_Training/blob/main/software/training-studio/docs/local-smoke.md) |

两个项目以 Git 子模块收录。首次下载全部源码时运行 `git clone --recurse-submodules https://github.com/OneRobotAI/Microduck.git`。已经克隆主仓库的用户可在更新后运行 `git submodule update --init --recursive`。

## MicroDuck FT R4.1 整机模型（URDF）

<img src="URDF/MicroDuck_FT_R4.1/preview.png" alt="MicroDuck FT R4.1 A 版散热上壳整机预览" width="360">

模型包含 15 个连杆和 14 个旋转关节，双腿各 5 个，头颈 4 个。可用于查看整机结构、检查关节运动和搭建仿真场景。

[下载完整模型 ZIP](https://github.com/OneRobotAI/Microduck/releases/download/urdf-ft-r4.1/MicroDuck_FT_R4.1_Vent_A_URDF.zip) · [查看模型与使用说明](URDF/MicroDuck_FT_R4.1/)

## 加入 OneRobotAI 机器人社区

欢迎广大机器人爱好者、高校师生及开发者一起交流学习。

| 微信技术交流群 | 淘宝店铺 | B站：OneRobot机器人 |
| :---: | :---: | :---: |
| <img src="https://raw.githubusercontent.com/OneRobotAI/Microduck/main/%E5%BE%AE%E4%BF%A1.JPEG" width="180" alt="微信群二维码"> | <img src="https://raw.githubusercontent.com/OneRobotAI/Microduck/main/%E6%B7%98%E5%AE%9D.PNG" width="180" alt="淘宝店铺二维码"> | <img src="https://raw.githubusercontent.com/OneRobotAI/Microduck/main/B%E7%AB%99.JPEG" width="180" alt="B站二维码"> |

微信交流群二维码有效期至 12 月 31 日前，请关注仓库中的最新二维码。

[B站：OneRobot机器人](https://space.bilibili.com/3690998465038537)

## 系统镜像

当前优先支持 Radxa ZERO 3W。

Radxa Cubie A7Z 和 Orange Pi Zero 3W 暂处于跟踪与测试阶段，暂不发布镜像。

[OneRobotAI 软件与镜像发布专区](https://github.com/OneRobotAI/Microduck/releases)

Radxa ZERO 3W 镜像已发布，请前往发布专区下载。

## 项目规划

- 软件控制、训练及系统部署
- 自有硬件、CAD、URDF 与仿真模型
- 多款外观设计及装配教程

## 开源项目致谢

本项目基于 Microduck相关开源项目，感谢原作者PollenRobotics及所有开源贡献者。
