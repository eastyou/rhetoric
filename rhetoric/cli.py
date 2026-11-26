"""命令行入口：rhetoric list / show / quiz / sheet / cards / demo。"""

import argparse
import sys
from typing import List, Optional, Sequence

from . import __version__
from .core import answer_letter, make_questions, make_quiz
from .data import DATA, TYPES, normalize_type
from .render import render_cards, render_demo, render_sheet


def _ensure_utf8_console() -> None:
    """尽量把标准输出与标准错误切换成 UTF-8，失败则忽略。"""

    for stream in (sys.stdout, sys.stderr):
        reconfigure = getattr(stream, "reconfigure", None)
        if reconfigure is None:
            continue
        try:
            reconfigure(encoding="utf-8")
        except (ValueError, OSError):
            continue


def _build_parser() -> argparse.ArgumentParser:
    """构造参数解析器。"""

    parser = argparse.ArgumentParser(
        prog="rhetoric",
        description="小学语文修辞手法卡片与练习工具。",
    )
    parser.add_argument(
        "--version",
        action="version",
        version="rhetoric %s" % __version__,
    )
    subparsers = parser.add_subparsers(dest="command", metavar="子命令")

    subparsers.add_parser("list", help="列出八种修辞的中文名、英文键与一句话定义")

    show_parser = subparsers.add_parser("show", help="查看某种修辞的定义、判断要点与例句")
    show_parser.add_argument("--type", required=True, metavar="类型", help="中文名或英文键，大小写不敏感")

    quiz_parser = subparsers.add_parser("quiz", help="生成四选一选择题并给出答案")
    quiz_parser.add_argument("--count", type=int, default=10, metavar="数量", help="题目数量，1-30，默认 10")
    quiz_parser.add_argument("--seed", type=int, default=1, metavar="种子", help="随机种子，0-2147483647，默认 1")

    sheet_parser = subparsers.add_parser("sheet", help="生成 A4 练习纸")
    sheet_parser.add_argument("--count", type=int, default=8, metavar="数量", help="题目数量，1-30，默认 8")
    sheet_parser.add_argument("--seed", type=int, default=1, metavar="种子", help="随机种子，0-2147483647，默认 1")
    sheet_parser.add_argument("-o", "--output", required=True, metavar="文件", help="输出的 HTML 文件")
    sheet_parser.add_argument("--answers", action="store_true", help="追加参考答案页")

    cards_parser = subparsers.add_parser("cards", help="生成可打印卡片页")
    cards_parser.add_argument("-o", "--output", required=True, metavar="文件", help="输出的 HTML 文件")

    demo_parser = subparsers.add_parser("demo", help="生成八种修辞图卡与判断流程页")
    demo_parser.add_argument("-o", "--output", required=True, metavar="文件", help="输出的 HTML 文件")

    return parser


def _write_file(path: str, content: str) -> None:
    """写入 UTF-8 文本，失败时转成中文 ValueError。"""

    if not isinstance(path, str) or not path.strip():
        raise ValueError("输出文件路径不能为空。")
    try:
        with open(path, "w", encoding="utf-8") as handle:
            handle.write(content)
    except OSError as exc:
        raise ValueError("无法写入文件 %s：%s" % (path, exc))


def _run_list(args: argparse.Namespace) -> int:
    """输出八种修辞的清单。"""

    lines: List[str] = []
    for index, key in enumerate(TYPES, 1):
        info = DATA[key]
        lines.append("%d. %s（%s）：%s" % (index, info.name, key, info.definition))
    print("\n".join(lines))
    return 0


def _run_show(args: argparse.Namespace) -> int:
    """输出某种修辞的完整资料。"""

    key = normalize_type(args.type)
    info = DATA[key]
    lines: List[str] = [
        "修辞：%s（%s）" % (info.name, key),
        "定义：%s" % info.definition,
        "判断要点：",
    ]
    for index, point in enumerate(info.keypoints, 1):
        lines.append("  %d. %s" % (index, point))
    lines.append("例句（共 %d 条）：" % len(info.examples))
    for index, example in enumerate(info.examples, 1):
        lines.append("  %d. %s" % (index, example.text))
        lines.append("     解析：%s" % example.note)
    print("\n".join(lines))
    return 0


def _run_quiz(args: argparse.Namespace) -> int:
    """输出选择题与答案。"""

    items = make_quiz(args.count, args.seed)
    lines: List[str] = []
    for index, item in enumerate(items, 1):
        lines.append("第 %d 题：%s" % (index, item.sentence))
        for letter, option in zip("ABCD", item.options):
            lines.append("  %s. %s" % (letter, option))
        lines.append("答案：%s. %s" % (answer_letter(item), item.answer))
        lines.append("")
    print("\n".join(lines).rstrip("\n"))
    return 0


def _run_sheet(args: argparse.Namespace) -> int:
    """生成练习纸文件。"""

    questions = make_questions(args.count, args.seed)
    content = render_sheet(questions, args.answers)
    _write_file(args.output, content)
    print("已生成练习纸：%s（%d 题）" % (args.output, len(questions)))
    if args.answers:
        print("已附参考答案页。")
    return 0


def _run_cards(args: argparse.Namespace) -> int:
    """生成卡片页文件。"""

    content = render_cards()
    _write_file(args.output, content)
    print("已生成卡片页：%s（%d 张）" % (args.output, len(TYPES)))
    return 0


def _run_demo(args: argparse.Namespace) -> int:
    """生成演示页文件。"""

    content = render_demo()
    _write_file(args.output, content)
    print("已生成演示页：%s（%d 种修辞）" % (args.output, len(TYPES)))
    return 0


def _run(args: argparse.Namespace) -> int:
    """按子命令分发。"""

    if args.command == "list":
        return _run_list(args)
    if args.command == "show":
        return _run_show(args)
    if args.command == "quiz":
        return _run_quiz(args)
    if args.command == "sheet":
        return _run_sheet(args)
    if args.command == "cards":
        return _run_cards(args)
    if args.command == "demo":
        return _run_demo(args)
    raise ValueError("未知的子命令：%s。" % args.command)


def main(argv: Optional[Sequence[str]] = None) -> int:
    """命令行入口，成功返回 0，输入非法返回 2。"""

    _ensure_utf8_console()
    parser = _build_parser()
    args = parser.parse_args(argv)
    if args.command is None:
        parser.print_help(sys.stderr)
        return 2
    try:
        return _run(args)
    except (TypeError, ValueError) as exc:
        print("错误：%s" % exc, file=sys.stderr)
        return 2
