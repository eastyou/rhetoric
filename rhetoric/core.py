"""出题逻辑：选择题（quiz）与练习纸题目（sheet）。

所有随机过程都由 seed 决定，同一 seed 的输出完全一致。
"""

import random
from dataclasses import dataclass
from typing import List, Tuple

from .data import DATA, TYPES, Example, normalize_type

MAX_COUNT = 30
MAX_SEED = 2 ** 31 - 1
LETTERS = "ABCD"


@dataclass(frozen=True)
class QuizItem:
    """一道四选一题目。

    sentence: 例句原文。
    answer: 正确答案，取修辞的中文名。
    options: 四个互不相同的选项，均取修辞中文名。
    """

    sentence: str
    answer: str
    options: List[str]


@dataclass(frozen=True)
class Question:
    """练习纸上的一道题。

    kind: "judge"（判断修辞类型）或 "imitate"（按示例仿写）。
    prompt: 题面文字。
    answer: 参考答案。
    options: 判断题的四个选项；仿写题为空列表。
    """

    kind: str
    prompt: str
    answer: str
    options: List[str]


def _check_int(value: object, label: str) -> int:
    """校验整数输入：bool 不算整数。"""

    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError("%s必须是整数，收到 %s。" % (label, type(value).__name__))
    return value


def validate_count(count: int) -> int:
    """校验题目数量，范围 1..30。"""

    number = _check_int(count, "题目数量")
    if number < 1 or number > MAX_COUNT:
        raise ValueError("题目数量必须在 1 到 %d 之间，收到 %d。" % (MAX_COUNT, number))
    return number


def validate_seed(seed: int) -> int:
    """校验随机种子，范围 0..2**31-1。"""

    number = _check_int(seed, "随机种子")
    if number < 0 or number > MAX_SEED:
        raise ValueError("随机种子必须在 0 到 %d 之间，收到 %d。" % (MAX_SEED, number))
    return number


def _corpus() -> List[Tuple[str, Example]]:
    """按 TYPES 固定顺序展开全部例句。"""

    items: List[Tuple[str, Example]] = []
    for key in TYPES:
        for example in DATA[key].examples:
            items.append((key, example))
    return items


def _options_for(key: str, rng: random.Random) -> List[str]:
    """生成四个互不相同的选项，其中包含正确答案。"""

    others = [DATA[other].name for other in TYPES if other != key]
    rng.shuffle(others)
    options = others[:3]
    options.append(DATA[key].name)
    rng.shuffle(options)
    return options


def _pick(pool: List[Tuple[str, Example]], count: int, rng: random.Random) -> List[Tuple[str, Example]]:
    """从例句池中抽取 count 条，池子不够时允许重复。"""

    if count <= 0:
        return []
    if count <= len(pool):
        return rng.sample(pool, count)
    return [rng.choice(pool) for _ in range(count)]


def make_quiz(count: int, seed: int) -> List[QuizItem]:
    """生成 count 道四选一题目，同 seed 结果一致。"""

    total = validate_count(count)
    rng = random.Random(validate_seed(seed))
    picked = _pick(_corpus(), total, rng)
    items: List[QuizItem] = []
    for key, example in picked:
        options = _options_for(key, rng)
        items.append(QuizItem(sentence=example.text, answer=DATA[key].name, options=options))
    return items


def make_questions(count: int, seed: int) -> List[Question]:
    """生成练习纸题目，判断题与仿写题混合。

    数量为偶数时两类题各占一半；为奇数时判断题多一道。
    """

    total = validate_count(count)
    rng = random.Random(validate_seed(seed))
    corpus = _corpus()
    rng.shuffle(corpus)

    judge_total = (total + 1) // 2
    imitate_total = total // 2

    items: List[Question] = []
    for index in range(judge_total):
        key, example = corpus[index % len(corpus)]
        items.append(
            Question(
                kind="judge",
                prompt=example.text,
                answer=DATA[key].name,
                options=_options_for(key, rng),
            )
        )

    for index in range(imitate_total):
        key = TYPES[index % len(TYPES)]
        examples = DATA[key].examples
        sample = examples[0]
        reference = examples[1] if len(examples) > 1 else examples[0]
        prompt = "请仿照下面的%s写一句：%s" % (DATA[key].name, sample.text)
        answer = "%s（%s）" % (reference.text, reference.note)
        items.append(Question(kind="imitate", prompt=prompt, answer=answer, options=[]))

    rng.shuffle(items)
    return items


def answer_letter(item: QuizItem) -> str:
    """返回正确答案在选项中的字母编号。"""

    for index, option in enumerate(item.options):
        if option == item.answer:
            return LETTERS[index]
    raise ValueError("答案 %s 不在选项列表中。" % item.answer)


def answer_of_type(name: str) -> str:
    """把中文名或英文键统一成中文名，供展示使用。"""

    return DATA[normalize_type(name)].name
