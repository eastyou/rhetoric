"""HTML 渲染：A4 练习纸、可打印卡片与演示图卡。

全部使用字符串拼接 + html.escape，不依赖任何 XML 解析库。
"""

import html
from typing import List, Sequence

from .core import Question
from .data import DATA, TYPES

PAGE_STYLE = """@page { size: A4; margin: 14mm; }
* { box-sizing: border-box; }
body {
  margin: 0;
  padding: 14mm;
  background: #ffffff;
  color: #1f2328;
  font-family: "Songti SC", "SimSun", "Noto Serif CJK SC", serif;
  font-size: 12pt;
  line-height: 1.6;
}
h1 { font-size: 22pt; letter-spacing: 3pt; margin: 0 0 6pt; }
h2 {
  font-size: 14pt;
  margin: 16pt 0 8pt;
  padding-left: 6pt;
  border-left: 4pt solid #2f6f4e;
}
.sheet-head {
  text-align: center;
  padding-bottom: 8pt;
  margin-bottom: 12pt;
  border-bottom: 1.5pt solid #2f6f4e;
}
.meta { font-size: 11pt; color: #444444; margin: 4pt 0; }
.hint { font-size: 10pt; color: #666666; margin: 2pt 0; }
ol.questions { list-style: none; margin: 0; padding: 0; }
li.q { margin: 0 0 13pt; page-break-inside: avoid; }
.q-text { font-size: 12pt; margin: 0 0 4pt; }
.q-no { font-weight: bold; margin-right: 4pt; }
.sample { font-size: 11pt; color: #333333; margin: 2pt 0 6pt; padding-left: 18pt; }
.options { font-size: 11pt; margin: 2pt 0 0; padding-left: 18pt; }
.option { display: inline-block; margin-right: 16pt; }
.blank { height: 20pt; border-bottom: 1pt solid #999999; margin: 6pt 18pt 0; }
.answers { page-break-before: always; }
.answers li { margin-bottom: 4pt; font-size: 11pt; line-height: 1.8; }
.cards { display: grid; grid-template-columns: 1fr 1fr; gap: 10pt; }
.card {
  border: 1pt solid #2f6f4e;
  border-radius: 6pt;
  padding: 10pt;
  min-height: 62mm;
  page-break-inside: avoid;
}
.tag { font-size: 9pt; letter-spacing: 2pt; color: #888888; margin: 0 0 4pt; }
.sentence { font-size: 13pt; margin: 0; line-height: 1.6; }
.card-back {
  margin-top: 10pt;
  padding-top: 6pt;
  border-top: 1pt dashed #bbbbbb;
}
.card-name { font-size: 14pt; font-weight: bold; color: #2f6f4e; margin: 0 0 4pt; }
.card-note { font-size: 10pt; color: #444444; margin: 0; }
.types { display: grid; grid-template-columns: 1fr 1fr; gap: 10pt; }
.type-card {
  border: 1pt solid #c8d6cd;
  border-radius: 6pt;
  padding: 9pt;
  page-break-inside: avoid;
}
.type-head { margin: 0 0 4pt; font-size: 13pt; font-weight: bold; color: #2f6f4e; }
.type-key { font-size: 9pt; color: #888888; font-weight: normal; margin-left: 6pt; }
.type-def { font-size: 10.5pt; margin: 0 0 6pt; color: #333333; }
.type-points { margin: 0; padding-left: 16pt; font-size: 10pt; color: #444444; }
.type-example { font-size: 10pt; color: #2f6f4e; margin: 6pt 0 0; }
.flow { padding-left: 18pt; font-size: 11pt; }
.flow li { margin-bottom: 5pt; }
.note-line { font-size: 10pt; color: #666666; }"""


def _escape(value: str) -> str:
    """转义用户可见文本，避免破坏 HTML 结构。"""

    return html.escape(value, quote=True)


def _html_start(title: str, extra_style: str = "") -> List[str]:
    """生成 HTML 头部片段。"""

    style = PAGE_STYLE
    if extra_style:
        style = style + "\n" + extra_style
    return [
        "<!DOCTYPE html>",
        '<html lang="zh-CN">',
        "<head>",
        '<meta charset="utf-8">',
        '<meta name="viewport" content="width=device-width, initial-scale=1">',
        "<title>%s</title>" % _escape(title),
        "<style>",
        style,
        "</style>",
        "</head>",
        "<body>",
    ]


def _html_end(parts: List[str]) -> str:
    """补齐 HTML 尾部并拼接。"""

    parts.append("</body>")
    parts.append("</html>")
    return "\n".join(parts) + "\n"


def render_sheet(questions: Sequence[Question], answers: bool = False) -> str:
    """渲染 A4 练习纸；answers 为 True 时追加参考答案页。"""

    if isinstance(questions, (str, bytes)):
        raise ValueError("题目列表必须是 Question 序列，不能是字符串。")
    items: List[Question] = list(questions)
    if not items:
        raise ValueError("题目列表不能为空。")
    for index, item in enumerate(items, 1):
        if not isinstance(item, Question):
            raise ValueError("第 %d 道题不是 Question 对象。" % index)

    parts = _html_start("修辞手法练习纸")
    parts.append('<header class="sheet-head">')
    parts.append("<h1>修辞手法练习纸</h1>")
    parts.append('<p class="meta">姓名：____________　班级：____________　日期：____________</p>')
    parts.append('<p class="hint">判断题在括号内填写选项字母；仿写题写在横线上。</p>')
    parts.append("</header>")
    parts.append('<ol class="questions">')

    for index, item in enumerate(items, 1):
        parts.append('<li class="q">')
        if item.kind == "judge":
            text = "%s这句话用了哪种修辞手法？（　　）" % item.prompt
            parts.append('<p class="q-text"><span class="q-no">%d.</span>%s</p>' % (index, _escape(text)))
            parts.append('<p class="options">')
            for letter, option in zip("ABCD", item.options):
                parts.append(
                    '<span class="option">%s. %s</span>' % (_escape(letter), _escape(option))
                )
            parts.append("</p>")
        elif item.kind == "imitate":
            parts.append('<p class="q-text"><span class="q-no">%d.</span>仿写题</p>' % index)
            parts.append('<p class="sample">%s</p>' % _escape(item.prompt))
            parts.append('<div class="blank"></div>')
            parts.append('<div class="blank"></div>')
        else:
            raise ValueError("第 %d 道题的题型无法识别：%s。" % (index, item.kind))
        parts.append("</li>")

    parts.append("</ol>")

    if answers:
        parts.append('<section class="answers">')
        parts.append("<h2>参考答案</h2>")
        parts.append("<ol>")
        for index, item in enumerate(items, 1):
            parts.append(
                '<li class="answer-item">第 %d 题：%s</li>' % (index, _escape(item.answer))
            )
        parts.append("</ol>")
        parts.append('<p class="note-line">说明：答案只对应本套练习纸的内置例句，仿写题的答案仅供参考。</p>')
        parts.append("</section>")

    return _html_end(parts)


def render_cards() -> str:
    """渲染八张可打印卡片：正面例句，背面修辞名与解析。"""

    parts = _html_start("修辞手法卡片")
    parts.append('<header class="sheet-head">')
    parts.append("<h1>修辞手法卡片</h1>")
    parts.append('<p class="hint">沿边线剪下，对折后正面是例句，背面是修辞名与解析。</p>')
    parts.append("</header>")
    parts.append('<section class="cards">')

    for key in TYPES:
        info = DATA[key]
        example = info.examples[0]
        parts.append('<article class="card">')
        parts.append('<div class="card-front">')
        parts.append('<p class="tag">正面·例句</p>')
        parts.append('<p class="sentence">%s</p>' % _escape(example.text))
        parts.append("</div>")
        parts.append('<div class="card-back">')
        parts.append('<p class="tag">背面·解析</p>')
        parts.append(
            '<p class="card-name">%s<span class="type-key">%s</span></p>'
            % (_escape(info.name), _escape(key))
        )
        parts.append('<p class="card-note">%s</p>' % _escape(example.note))
        parts.append("</div>")
        parts.append("</article>")

    parts.append("</section>")
    return _html_end(parts)


def render_demo() -> str:
    """渲染演示页：八种修辞图卡与判断流程。"""

    parts = _html_start("修辞手法图卡与判断流程")
    parts.append('<header class="sheet-head">')
    parts.append("<h1>修辞手法图卡与判断流程</h1>")
    parts.append('<p class="hint">先认定义，再看要点，最后按流程一步步判断。</p>')
    parts.append("</header>")

    parts.append("<h2>八种修辞图卡</h2>")
    parts.append('<section class="types">')
    for key in TYPES:
        info = DATA[key]
        parts.append('<article class="type-card">')
        parts.append(
            '<p class="type-head">%s<span class="type-key">%s</span></p>'
            % (_escape(info.name), _escape(key))
        )
        parts.append('<p class="type-def">%s</p>' % _escape(info.definition))
        parts.append('<ul class="type-points">')
        for point in info.keypoints:
            parts.append("<li>%s</li>" % _escape(point))
        parts.append("</ul>")
        parts.append('<p class="type-example">例：%s</p>' % _escape(info.examples[0].text))
        parts.append("</article>")
    parts.append("</section>")

    parts.append("<h2>判断流程</h2>")
    parts.append('<ol class="flow">')
    steps: List[str] = [
        "先看句子有没有把甲事物说成乙事物，并出现「像」「好像」「仿佛」「是」「成了」等词：有，则判为比喻。",
        "再看描写对象是不是物，句中是否用了人的动作或神态：是，则判为拟人。",
        "数一数有没有三个以上结构相同、语气一致的句子：有，则判为排比。",
        "看是否故意把事物说得特别大、特别多或特别小：是，则判为夸张。",
        "看是否先提出一个问题、紧接着自己回答：是，则判为设问。",
        "看是否只有问句、答案已包含在句中：是，则判为反问。",
        "看是否有字数相等、结构相对的两个句子成对出现：是，则判为对偶。",
        "最后看是否用关系密切的事物代替本体，如以「红领巾」代少先队员：是，则判为借代。",
    ]
    for step in steps:
        parts.append("<li>%s</li>" % _escape(step))
    parts.append("</ol>")
    parts.append(
        '<p class="note-line">提示：同一句话可能同时使用多种修辞，判断时要抓住最突出的一种。</p>'
    )
    return _html_end(parts)
