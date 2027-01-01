---
name: nanhui-blender
description: 在 Blender 加工江湾米制构件、近远模型和可复现的 FBX 样段时使用。
---

# 南洄建模导出

在《未至之日》仓库根目录读取下列相对路径。当前任务范围和用户最新反馈优先。

运行 D:/NanhuiArt/11_Tools/Blender-4.5.9/blender.exe --background --factory-startup --python-exit-code 1 --python Tools/nanhui/bay.py -- D:/NanhuiArt --render 复现样段。此命令重建命名输出，手修先另存。比较 07_Blender 源件、08_GameReady/Service.json 和 09_Preview/Service.png。
以米建模，先做开口深度与可用面，按物理尺寸铺 UV。地面、门、可动件从静态建筑切出。近远共用原点，转到斜背面查孔洞。P0 两件道具原始约三万面，缩减后仍要查链条与箱扣，不能只看数字。导入用 Tools/nanhui/import.ps1 在隔离工程验证轴、切线和 UV2。
