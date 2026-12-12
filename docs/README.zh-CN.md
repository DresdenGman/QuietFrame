# QuietFrame 中文指南

> 本页是仓库中唯一的中文文档，用一页讲清楚项目是什么、怎么试、怎么做。其余全部文档、界面与数据均为英文，完整内容请看 [English README](../README.md)。

**QuietFrame** 是一个开源研究原型：一副造价低于 35 美元的 AI 导航眼镜，加一个全天记忆 App（Lifelog）。整个项目只守一条规则——**没把握就沉默，或者明说“不确定”，绝不猜测。**

⚠️ 这是研究原型，**不是医疗器械，也不是经过认证的导航辅助**。它不能代替白杖、导盲犬、定向行走训练、你自己的判断或交通规则。

## 一、两种延伸

| | 导航眼镜（感知） | Lifelog（记忆） |
|---|---|---|
| 回答的问题 | 眼前现在有什么？ | 我这一天发生了什么？ |
| 诚实机制 | **0.70 置信度门槛**：低于门槛只输出“不确定”，从不变成指令 | **证据规则**：回答必须引用带时间戳的记录；证据弱就标注“不确定”；没有记录就直说 |
| 当前状态 | 本仓库可运行的引导演示；早期硬件原型已制作、捐赠并被使用 | 演示网站与 App 运行在**虚构示例数据**上；接口与存储契约已冻结 |

0.70 是系统内部的**决策阈值**，不是“答对概率”。

## 二、真实情况（诚实状态）

- **已经做到：** 早期硬件原型捐赠 20 台，64 人实际用过，在 3 个社区开展过制作教学；85 份匿名反馈（使用者平均有用度 3.47/5）连同原始数据一起公开。
- **最需要改进：** 48% 的使用者认为提示不准或漏报，36% 认为续航不够，28% 认为声音或说明不清楚。64 位使用者中只有 9 位仍在使用——我们如实公开，不做美化。
- **还没做到：** v0.4 外壳尚未实际打印装配验证；尚无街道实测；Lifelog 的真实采集管线尚未接入。

## 三、五分钟跑起来（无需任何硬件）

需要 Python 3.10 及以上：

```bash
git clone https://github.com/DresdenGman/QuietFrame.git
cd QuietFrame
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
python -m pip install -r requirements.txt
cp .env.example .env
python main.py
```

然后在浏览器打开 <http://127.0.0.1:8081/>：点四个示例场景（或按键盘 1–4），看引导引擎如何回答；最后一个“低置信度”场景展示了项目的核心——不确定时只说明不确定。界面与提示文字为英文。

可选：摄像头/图片路径 `python -m pip install -e '.[vision]'`，然后 `python -m quietframe.live --synthetic`；运行测试 `python -m pip install -r requirements-dev.txt && python -m pytest`。

## 四、自己做一副

- **零件清单与价格：** 美国参考构建逐项计价 US$32.29，见 [BOM_PRICING.md](BOM_PRICING.md)；在中国制作的早期原型每台低于 20 美元。
- **外壳模型：** [design/v0.4](../design/v0.4/README.md)（Blender 源文件、STL、几何检查）。
- **电子与接线：** [ELECTRONICS.md](ELECTRONICS.md)。
- **完整建造指南（外部镜像）：** [OER Commons](https://oercommons.org/courses/low-cost-ai-navigation-glasses-bilingual-build-guide-for-assistive-makers) · [Instructables](https://www.instructables.com/Low-Cost-AI-Navigation-Glasses-Build-an-Open-Sourc/) · [Thingiverse](https://www.thingiverse.com/thing:7414404)

## 五、Lifelog 全天记忆

- **在线演示站：** <https://dresdengman.github.io/QuietFrame/>（全部为虚构示例数据）
- **App 下载（Windows / macOS / Linux / Android）：** [lifelog-v0.1.1](https://github.com/DresdenGman/QuietFrame/releases/tag/lifelog-v0.1.1)
- **隐私默认值：** 默认本地优先；确认知情同意前不录音；不开定位；人脸只用于打码，不做人脸识别；转写成功后删除原始音频；默认保留 14 天。

## 六、参与与许可

欢迎提交 Issue 与 PR（请用英文），优先方向与问卷结论一致：提示准确度、续航、音频清晰度。代码采用 Apache-2.0 许可证，见 [LICENSE](../LICENSE)。
