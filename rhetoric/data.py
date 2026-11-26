"""内置修辞数据：八种修辞的定义、判断要点与例句。

本模块不依赖任何第三方库，所有内容均面向小学语文教学场景。
"""

from dataclasses import dataclass
from typing import Dict, List


@dataclass(frozen=True)
class Example:
    """一条内置例句。

    text: 例句原文。
    note: 简短解析。
    """

    text: str
    note: str


@dataclass(frozen=True)
class RhetoricType:
    """一种修辞手法的完整资料。"""

    key: str
    name: str
    definition: str
    keypoints: List[str]
    examples: List[Example]


# 固定顺序：列表、卡片、演示页都按这个顺序输出，保证结果可复现。
TYPES: List[str] = [
    "metaphor",
    "personification",
    "parallelism",
    "hyperbole",
    "rhetorical_question",
    "self_question",
    "antithesis",
    "metonymy",
]


ALIASES: Dict[str, str] = {
    "metaphor": "metaphor",
    "比喻": "metaphor",
    "personification": "personification",
    "拟人": "personification",
    "parallelism": "parallelism",
    "排比": "parallelism",
    "hyperbole": "hyperbole",
    "夸张": "hyperbole",
    "rhetorical_question": "rhetorical_question",
    "反问": "rhetorical_question",
    "self_question": "self_question",
    "设问": "self_question",
    "antithesis": "antithesis",
    "对偶": "antithesis",
    "metonymy": "metonymy",
    "借代": "metonymy",
}


DATA: Dict[str, RhetoricType] = {
    "metaphor": RhetoricType(
        key="metaphor",
        name="比喻",
        definition=(
            "比喻就是用跟甲事物有相似点的乙事物来说明甲事物，"
            "句子里常出现「像」「好像」「仿佛」「似的」「如同」「是」「成了」等词。"
        ),
        keypoints=[
            "句中同时出现本体（被说明的事物）和喻体（用来打比方的事物），两者本质不同。",
            "本体和喻体之间有明显的相似点，读者能看出为什么可以这样比。",
            "常用「像」「好像」「仿佛」「似的」「如同」「是」「成了」等词连接。",
            "同类事物之间的比较（如「弟弟像哥哥」）不是比喻。",
        ],
        examples=[
            Example("荷叶圆圆的，像一个个碧绿的大圆盘。", "把荷叶比作大圆盘，形状相似，用「像」连接。"),
            Example("月亮像一只小船，静静地停在夜空里。", "把弯月比作小船，抓住两头尖、中间弯的相似点。"),
            Example("他的脸红得像一个熟透的苹果。", "用「熟透的苹果」写脸红，颜色相似。"),
            Example("春天是一位神奇的画家，把大地涂得五颜六色。", "把春天比作画家，用「是」连接，属于暗喻。"),
            Example("细细的春雨像牛毛，像花针，像细丝。", "连用三个喻体写春雨，同时带有排比的特点。"),
            Example("太阳像一个巨大的火球挂在头顶。", "把太阳比作火球，写出又热又亮的特点。"),
        ],
    ),
    "personification": RhetoricType(
        key="personification",
        name="拟人",
        definition="拟人就是把物当作人来写，赋予物以人的动作、神态、语言或思想感情。",
        keypoints=[
            "句子的描写对象是物，包括动物、植物和无生命的事物。",
            "句中使用了只有人才有的动作或神态，如「笑」「唱」「说」「思考」「招手」。",
            "句中不出现「像人一样」这类明喻标志，否则就变成比喻。",
        ],
        examples=[
            Example("小鸟在枝头唱着欢快的歌。", "「唱」是人的行为，把它赋予了小鸟。"),
            Example("春风轻轻地抚摸着大地。", "「抚摸」是人的动作，写出春风的柔和。"),
            Example("花儿在风中点头微笑。", "「点头」「微笑」是人的神态。"),
            Example("小溪一路唱着歌，奔向远方。", "把小溪写得像人一样会唱歌、会奔跑。"),
            Example("太阳公公慢慢地爬上山坡。", "称太阳为「公公」，并让它「爬」，是拟人。"),
            Example("大树伸出长长的臂膀，为行人遮阴。", "把树枝写成人的「臂膀」，写出伸展开的样子。"),
        ],
    ),
    "parallelism": RhetoricType(
        key="parallelism",
        name="排比",
        definition=(
            "排比是把三个或三个以上结构相同或相似、语气一致的词组或句子排列在一起，"
            "用来增强语势、突出中心。"
        ),
        keypoints=[
            "至少要有三项，两项并列不算排比。",
            "各项结构相同或相似，字数可以不完全相同。",
            "各项语气一致，常共同说明同一个中心意思。",
        ],
        examples=[
            Example(
                "春天像刚落地的娃娃，从头到脚都是新的；春天像小姑娘，花枝招展的；"
                "春天像健壮的青年，有铁一般的胳膊和腰脚。",
                "三个结构相同的分句排列，兼有比喻的特点。",
            ),
            Example(
                "桂林的山真奇啊，一座座拔地而起；桂林的山真秀啊，像翠绿的屏障；"
                "桂林的山真险啊，危峰兀立。",
                "三个分句都用「桂林的山真……啊」开头，结构一致。",
            ),
            Example("读书使人充实，讨论使人机智，笔记使人准确。", "三个短句结构相同，都是「××使人××」。"),
            Example(
                "我爱大兴安岭的每一棵树，我爱大兴安岭的每一朵花，我爱大兴安岭的每一株草。",
                "三句重复「我爱大兴安岭的每一……」，语气连贯。",
            ),
            Example("山朗润起来了，水涨起来了，太阳的脸红起来了。", "三个分句都写春天到来的变化，句式相近。"),
            Example(
                "有人说，幸福是母亲手里的一碗热汤；有人说，幸福是朋友肩上的一个拥抱；"
                "有人说，幸福是老师笔下的一句鼓励。",
                "三个「有人说」句式相同，共同说明什么是幸福。",
            ),
        ],
    ),
    "hyperbole": RhetoricType(
        key="hyperbole",
        name="夸张",
        definition="夸张是为了强调某种特点或感情，故意把事物说得特别大、特别多、特别快，或者特别小、特别少、特别慢。",
        keypoints=[
            "把事物故意扩大或缩小，明显不符合实际情况。",
            "读者一看就知道是在强调，不会当成真实的数据。",
            "夸张要抓住特点，不能随便乱说，也不能用来骗人。",
        ],
        examples=[
            Example("白发三千丈，缘愁似个长。", "用「三千丈」极言愁思之长，现实中不可能。"),
            Example("飞流直下三千尺，疑是银河落九天。", "「三千尺」「落九天」把瀑布写得极高极长。"),
            Example("他饿得能吞下一头牛。", "用「吞下一头牛」极言饥饿程度。"),
            Example("教室里安静得连一根针掉在地上都能听见。", "用针落地的声音反衬安静，属于缩小式夸张。"),
            Example("这片稻田大得望不到边，走一天也走不完。", "「走一天也走不完」极言稻田之大。"),
            Example("他的嗓门大得像打雷，隔三条街都能听见。", "用「打雷」「三条街」夸大声音，兼有比喻。"),
        ],
    ),
    "rhetorical_question": RhetoricType(
        key="rhetorical_question",
        name="反问",
        definition="反问是用疑问的形式表达确定的意思，答案就在句子里，不需要别人回答。",
        keypoints=[
            "句子用问号结尾，但作者心里已经有确定的答案。",
            "肯定的反问实际表达否定，否定的反问实际表达肯定。",
            "把反问句改成陈述句，意思基本不变，只是语气变弱。",
        ],
        examples=[
            Example("难道我们不应该珍惜时间吗？", "用反问表达「我们应该珍惜时间」，答案包含在句中。"),
            Example("这样美丽的景色，怎能不让人流连忘返？", "「怎能不」是反问，意思是「一定让人流连忘返」。"),
            Example("海边的沙滩上，难道没有留下我们的脚印吗？", "否定的反问表达肯定的意思。"),
            Example("谁能否认母爱的伟大呢？", "意思是「谁都不能否认」，答案确定。"),
            Example("面对困难，我们有什么理由退缩？", "意思是「我们没有理由退缩」。"),
            Example("你不觉得这朵花开得格外精神吗？", "借问句表达「这朵花开得格外精神」。"),
        ],
    ),
    "self_question": RhetoricType(
        key="self_question",
        name="设问",
        definition="设问是自己先提出问题，再自己回答，用来引起注意、启发思考。",
        keypoints=[
            "先提问，后回答，答案紧跟在问句后面出现。",
            "提问是为了引起读者注意，不是真的请别人回答。",
            "与反问的区别：反问不回答，设问一定有回答。",
        ],
        examples=[
            Example("什么是幸福？幸福就是一家人围坐在一起吃顿饭。", "先提问，紧接着自己回答。"),
            Example("谁是最可爱的人？我们的战士是最可爱的人。", "自问自答，用设问引起注意。"),
            Example("蜜蜂靠什么辨认方向？靠的是灵敏的嗅觉和特殊的舞蹈。", "问句提出疑问，下一句给出答案。"),
            Example("春天在哪里？春天在小朋友的眼睛里。", "自问自答，答案在后一句。"),
            Example("什么叫坚持？坚持就是跌倒之后还能站起来。", "用设问引出「坚持」的含义。"),
            Example("我们为什么要读书？为了看见更大的世界。", "先问后答，答案简短明确。"),
        ],
    ),
    "antithesis": RhetoricType(
        key="antithesis",
        name="对偶",
        definition="对偶是把字数相等、结构相同、词性相对的两个短语或句子成对地排列起来。",
        keypoints=[
            "上下两句字数相等或基本相等。",
            "上下句结构相同，对应位置的词词性相对。",
            "常见于古诗、对联和标语，读起来整齐有节奏。",
        ],
        examples=[
            Example("两个黄鹂鸣翠柳，一行白鹭上青天。", "上下句字数相等，「两个」对「一行」，「黄鹂」对「白鹭」。"),
            Example("海内存知己，天涯若比邻。", "上下句结构相同，意思相连相对。"),
            Example("春种一粒粟，秋收万颗子。", "「春种」对「秋收」，「一粒粟」对「万颗子」。"),
            Example(
                "墙上芦苇，头重脚轻根底浅；山间竹笋，嘴尖皮厚腹中空。",
                "上下联结构相同、词性相对，兼有讽刺意味。",
            ),
            Example(
                "风声雨声读书声，声声入耳；家事国事天下事，事事关心。",
                "上下联句式整齐，「声」对「事」。",
            ),
            Example("白日依山尽，黄河入海流。", "上下句字数相同、结构相同，是工整的对偶。"),
        ],
    ),
    "metonymy": RhetoricType(
        key="metonymy",
        name="借代",
        definition="借代是不直接说出要说的人或事物，而用与它密切相关的东西来代替。",
        keypoints=[
            "用来代替的东西和本体关系密切，如以部分代整体、以特征代人、以器物代事情。",
            "句中一般只出现借体，本体不直接写出来。",
            "借代只换名称，不比较相似点；比喻一定有两个不同事物的相似。",
        ],
        examples=[
            Example("红领巾在校门口迎接新生。", "用「红领巾」代指戴红领巾的少先队员，以标志代人。"),
            Example("一群白大褂快步走进病房。", "用「白大褂」代指医生，以衣着代人。"),
            Example("两岸青山相对出，孤帆一片日边来。", "用「帆」代指船，以部分代整体。"),
            Example("他从小爱读鲁迅。", "用「鲁迅」代指鲁迅的作品，以作者代作品。"),
            Example("厨房里锅碗瓢盆叮当作响。", "用炊具代指做饭这件事。"),
            Example("门前停着一辆「红旗」，十分气派。", "用牌号「红旗」代指汽车。"),
        ],
    ),
}


def _type_choices_text() -> str:
    """生成错误提示里的可选值列表。"""

    parts: List[str] = []
    for key in TYPES:
        parts.append("%s（%s）" % (DATA[key].name, key))
    return "、".join(parts)


def normalize_type(name: str) -> str:
    """把中文名或英文键统一成固定的英文键。

    大小写不敏感，忽略首尾空白。无法识别时抛出中文 ValueError。
    """

    if not isinstance(name, str):
        raise ValueError("修辞类型必须是字符串，收到 %s。" % type(name).__name__)
    text = name.strip()
    if not text:
        raise ValueError("修辞类型不能为空。可选值：%s。" % _type_choices_text())
    key = ALIASES.get(text.lower())
    if key is None:
        raise ValueError("未知的修辞类型：%s。可选值：%s。" % (name, _type_choices_text()))
    return key


def get_definition(name: str) -> str:
    """返回某种修辞的定义。"""

    key = normalize_type(name)
    return DATA[key].definition


def get_keypoints(name: str) -> List[str]:
    """返回某种修辞的判断要点。"""

    key = normalize_type(name)
    return list(DATA[key].keypoints)


def get_examples(name: str) -> List[Example]:
    """返回某种修辞的全部内置例句。"""

    key = normalize_type(name)
    return list(DATA[key].examples)


def get_name(name: str) -> str:
    """返回某种修辞的中文名。"""

    return DATA[normalize_type(name)].name
