# rhetoric

[![CI](https://github.com/eastyou/rhetoric/actions/workflows/ci.yml/badge.svg)](https://github.com/eastyou/rhetoric/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.9%2B-brightgreen.svg)](pyproject.toml)

`rhetoric` 是一个面向小学语文教学的命令行小工具，内置八种常见修辞手法（比喻、拟人、排比、夸张、反问、设问、对偶、借代）的定义、判断要点与例句，可以查资料、出选择题、生成 A4 练习纸、打印卡片和课堂演示页。全部内容只依赖 Python 标准库，不需要联网。

判题只针对内置例句库，不做自由文本自动识别。也就是说，`quiz` 与练习纸的答案都来自本工具自带的例句；你把自己写的句子交给它，它不会判断用了什么修辞。

## 特性

1. 八种修辞各配定义、判断要点与至少 5 条例句，例句附简短解析。
2. `show` 支持中文名与英文键，大小写不敏感，写错时提示可选值。
3. `quiz` 生成四选一选择题，四个选项互不相同且必含正确答案，同一 seed 结果完全一致。
4. `sheet` 生成 A4 练习纸，判断题与仿写题混合，可用 `--answers` 追加答案页。
5. `cards` 生成八张可打印卡片，正面例句、背面修辞名与解析。
6. `demo` 生成八种修辞图卡与判断流程页，适合课堂投影或打印。
7. 零第三方依赖，兼容 Python 3.9 及以上；所有输出文本都经过 HTML 转义。

## 安装

```console
$ pip install .
```

也可以不安装，直接在仓库根目录运行：

```console
$ python3 -m rhetoric --help
```

## 使用

以下输出取自本机 Python 3.15；在 Python 3.9 上，帮助信息里的 `options:` 会显示为 `optional arguments:`，其余内容一致。

### 查看帮助

```console
$ python3 -m rhetoric --help
usage: rhetoric [-h] [--version] 子命令 ...

小学语文修辞手法卡片与练习工具。

positional arguments:
  子命令
    list      列出八种修辞的中文名、英文键与一句话定义
    show      查看某种修辞的定义、判断要点与例句
    quiz      生成四选一选择题并给出答案
    sheet     生成 A4 练习纸
    cards     生成可打印卡片页
    demo      生成八种修辞图卡与判断流程页

options:
  -h, --help  show this help message and exit
  --version   show program's version number and exit
```

### 列出八种修辞

```console
$ python3 -m rhetoric list
1. 比喻（metaphor）：比喻就是用跟甲事物有相似点的乙事物来说明甲事物，句子里常出现「像」「好像」「仿佛」「似的」「如同」「是」「成了」等词。
2. 拟人（personification）：拟人就是把物当作人来写，赋予物以人的动作、神态、语言或思想感情。
3. 排比（parallelism）：排比是把三个或三个以上结构相同或相似、语气一致的词组或句子排列在一起，用来增强语势、突出中心。
4. 夸张（hyperbole）：夸张是为了强调某种特点或感情，故意把事物说得特别大、特别多、特别快，或者特别小、特别少、特别慢。
5. 反问（rhetorical_question）：反问是用疑问的形式表达确定的意思，答案就在句子里，不需要别人回答。
6. 设问（self_question）：设问是自己先提出问题，再自己回答，用来引起注意、启发思考。
7. 对偶（antithesis）：对偶是把字数相等、结构相同、词性相对的两个短语或句子成对地排列起来。
8. 借代（metonymy）：借代是不直接说出要说的人或事物，而用与它密切相关的东西来代替。
```

### 查看某种修辞

中文名和英文键都可以，大小写不敏感：

```console
$ python3 -m rhetoric show --type 比喻
修辞：比喻（metaphor）
定义：比喻就是用跟甲事物有相似点的乙事物来说明甲事物，句子里常出现「像」「好像」「仿佛」「似的」「如同」「是」「成了」等词。
判断要点：
  1. 句中同时出现本体（被说明的事物）和喻体（用来打比方的事物），两者本质不同。
  2. 本体和喻体之间有明显的相似点，读者能看出为什么可以这样比。
  3. 常用「像」「好像」「仿佛」「似的」「如同」「是」「成了」等词连接。
  4. 同类事物之间的比较（如「弟弟像哥哥」）不是比喻。
例句（共 6 条）：
  1. 荷叶圆圆的，像一个个碧绿的大圆盘。
     解析：把荷叶比作大圆盘，形状相似，用「像」连接。
  2. 月亮像一只小船，静静地停在夜空里。
     解析：把弯月比作小船，抓住两头尖、中间弯的相似点。
  3. 他的脸红得像一个熟透的苹果。
     解析：用「熟透的苹果」写脸红，颜色相似。
  4. 春天是一位神奇的画家，把大地涂得五颜六色。
     解析：把春天比作画家，用「是」连接，属于暗喻。
  5. 细细的春雨像牛毛，像花针，像细丝。
     解析：连用三个喻体写春雨，同时带有排比的特点。
  6. 太阳像一个巨大的火球挂在头顶。
     解析：把太阳比作火球，写出又热又亮的特点。
```

### 生成选择题

```console
$ python3 -m rhetoric quiz --count 3 --seed 1
第 1 题：花儿在风中点头微笑。
  A. 排比
  B. 拟人
  C. 对偶
  D. 借代
答案：B. 拟人

第 2 题：两个黄鹂鸣翠柳，一行白鹭上青天。
  A. 拟人
  B. 反问
  C. 对偶
  D. 排比
答案：C. 对偶

第 3 题：细细的春雨像牛毛，像花针，像细丝。
  A. 反问
  B. 比喻
  C. 借代
  D. 排比
答案：B. 比喻
```

同样的 `--count` 与 `--seed`，输出逐字相同。例如把 `--seed` 换成 `2`，题目顺序与选项排列都会变化。

### 生成练习纸

```console
$ python3 -m rhetoric sheet --count 8 --seed 1 -o practice.html --answers
已生成练习纸：practice.html（8 题）
已附参考答案页。
```

`practice.html` 使用 `@page { size: A4; }`，浏览器打印时选择 A4 纸张即可。不加 `--answers` 时不生成答案页。

### 生成卡片与演示页

```console
$ python3 -m rhetoric cards -o cards.html
已生成卡片页：cards.html（8 张）
```

```console
$ python3 -m rhetoric demo -o demo.html
已生成演示页：demo.html（8 种修辞）
```

### 参数

| 子命令 | 参数 | 说明 |
| --- | --- | --- |
| `list` | 无 | 列出八种修辞的中文名、英文键与一句话定义 |
| `show` | `--type` | 必填；中文名或英文键，大小写不敏感，未知时报错并列出可选值 |
| `quiz` | `--count` | 题目数量，整数 1-30，默认 10 |
| `quiz` | `--seed` | 随机种子，整数 0-2147483647，默认 1 |
| `sheet` | `--count` | 题目数量，整数 1-30，默认 8 |
| `sheet` | `--seed` | 随机种子，整数 0-2147483647，默认 1 |
| `sheet` | `-o, --output` | 必填；输出的 HTML 文件路径 |
| `sheet` | `--answers` | 可选；追加参考答案页 |
| `cards` | `-o, --output` | 必填；输出的 HTML 文件路径 |
| `demo` | `-o, --output` | 必填；输出的 HTML 文件路径 |

### 退出码

| 退出码 | 含义 |
| --- | --- |
| `0` | 命令执行成功 |
| `2` | 输入非法（未知修辞类型、数量或种子越界、写入文件失败、参数书写错误） |

出错时统一向标准错误输出一行 `错误：具体原因`，不会污染标准输出。

## 作为库使用

```python
from rhetoric import (
    TYPES,
    get_definition,
    get_examples,
    make_questions,
    make_quiz,
    render_sheet,
)

print(TYPES[0])                       # metaphor
print(get_definition("比喻")[:12])     # 比喻就是用跟甲事物有相似
print(len(get_examples("metaphor")))  # 6

for item in make_quiz(2, seed=1):
    print(item.sentence)
    print(item.options, item.answer)

html_text = render_sheet(make_questions(4, seed=1), answers=True)
print(html_text.startswith("<!DOCTYPE html>"))  # True
```

`make_quiz(count, seed)` 返回 `QuizItem(sentence, answer, options)` 列表，`answer` 与 `options` 都是中文名；`make_questions(count, seed)` 返回 `Question(kind, prompt, answer, options)` 列表，`kind` 为 `judge` 或 `imitate`。所有随机取值都由 `seed` 决定。

## 开发与测试

测试共 115 个方法，全部使用 `unittest`，运行：

```console
$ python3 -m unittest discover -s tests -v
```

测试覆盖八种修辞的数据完整性、别名解析、未知类型提示、数量与种子边界、同一 seed 可复现、HTML 转义、生成文件可被 `html.parser` 解析，以及每个子命令的成功与失败路径。测试产生的 HTML 一律写入临时目录，不会留在仓库里。

## License

[MIT](LICENSE) © 2026 eastyou
