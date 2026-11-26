"""rhetoric 的单元测试：数据、出题、渲染与命令行。"""

import contextlib
import io
import os
import pathlib
import tempfile
import unittest
from html.parser import HTMLParser
from typing import List, Sequence, Tuple

from rhetoric import __version__
from rhetoric.cli import _ensure_utf8_console, main
from rhetoric.core import (
    MAX_COUNT,
    MAX_SEED,
    Question,
    QuizItem,
    answer_letter,
    make_questions,
    make_quiz,
    validate_count,
    validate_seed,
)
from rhetoric.data import (
    ALIASES,
    DATA,
    TYPES,
    Example,
    get_definition,
    get_examples,
    get_keypoints,
    get_name,
    normalize_type,
)
from rhetoric.render import render_cards, render_demo, render_sheet

VOID_TAGS = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}


class BalanceChecker(HTMLParser):
    """检查 HTML 标签是否成对闭合，并收集文本。"""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.stack: List[str] = []
        self.errors: List[str] = []
        self.text: List[str] = []
        self.tags: List[str] = []

    def handle_starttag(self, tag: str, attrs: Sequence[Tuple[str, str]]) -> None:
        self.tags.append(tag)
        if tag not in VOID_TAGS:
            self.stack.append(tag)

    def handle_startendtag(self, tag: str, attrs: Sequence[Tuple[str, str]]) -> None:
        self.tags.append(tag)

    def handle_endtag(self, tag: str) -> None:
        if tag in VOID_TAGS:
            return
        if self.stack and self.stack[-1] == tag:
            self.stack.pop()
        else:
            self.errors.append("意外的结束标签：%s，当前栈：%s" % (tag, ",".join(self.stack)))

    def handle_data(self, data: str) -> None:
        stripped = data.strip()
        if stripped:
            self.text.append(stripped)

    @property
    def joined_text(self) -> str:
        return "\n".join(self.text)


def parse_html(content: str) -> BalanceChecker:
    """解析 HTML，返回检查器；标签不配对会记入 errors。"""

    checker = BalanceChecker()
    checker.feed(content)
    checker.close()
    return checker


def run_cli(argv: Sequence[str]) -> Tuple[int, str, str]:
    """在捕获 stdout/stderr 的情况下调用 main。"""

    out = io.StringIO()
    err = io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = main(list(argv))
    return code, out.getvalue(), err.getvalue()


class TestData(unittest.TestCase):
    def test_version_is_0_1_0(self) -> None:
        self.assertEqual(__version__, "0.1.0")

    def test_types_fixed_order(self) -> None:
        self.assertEqual(
            TYPES,
            [
                "metaphor",
                "personification",
                "parallelism",
                "hyperbole",
                "rhetorical_question",
                "self_question",
                "antithesis",
                "metonymy",
            ],
        )

    def test_eight_types_present(self) -> None:
        self.assertEqual(len(TYPES), 8)
        self.assertEqual(len(DATA), 8)
        for key in TYPES:
            self.assertIn(key, DATA)

    def test_every_type_has_definition(self) -> None:
        for key in TYPES:
            info = DATA[key]
            self.assertEqual(info.key, key)
            self.assertTrue(info.name)
            self.assertTrue(info.definition.strip())

    def test_every_type_has_five_examples(self) -> None:
        for key in TYPES:
            self.assertGreaterEqual(len(DATA[key].examples), 5, key)

    def test_examples_have_text_and_note(self) -> None:
        for key in TYPES:
            for example in DATA[key].examples:
                self.assertIsInstance(example, Example)
                self.assertTrue(example.text.strip())
                self.assertTrue(example.note.strip())

    def test_example_text_unique_within_type(self) -> None:
        for key in TYPES:
            texts = [example.text for example in DATA[key].examples]
            self.assertEqual(len(texts), len(set(texts)), key)

    def test_keypoints_at_least_three(self) -> None:
        for key in TYPES:
            self.assertGreaterEqual(len(DATA[key].keypoints), 3, key)

    def test_aliases_cover_names_and_keys(self) -> None:
        for key in TYPES:
            self.assertEqual(ALIASES[key], key)
            self.assertEqual(ALIASES[DATA[key].name], key)

    def test_normalize_english_key(self) -> None:
        for key in TYPES:
            self.assertEqual(normalize_type(key), key)

    def test_normalize_uppercase(self) -> None:
        self.assertEqual(normalize_type("METAPHOR"), "metaphor")
        self.assertEqual(normalize_type("Self_Question"), "self_question")

    def test_normalize_chinese_name(self) -> None:
        self.assertEqual(normalize_type("比喻"), "metaphor")
        self.assertEqual(normalize_type("借代"), "metonymy")

    def test_normalize_strips_whitespace(self) -> None:
        self.assertEqual(normalize_type("  拟人  "), "personification")

    def test_normalize_empty_raises(self) -> None:
        with self.assertRaises(ValueError) as ctx:
            normalize_type("   ")
        self.assertIn("不能为空", str(ctx.exception))

    def test_normalize_unknown_lists_choices(self) -> None:
        with self.assertRaises(ValueError) as ctx:
            normalize_type("拟物")
        message = str(ctx.exception)
        self.assertIn("未知的修辞类型", message)
        self.assertIn("metaphor", message)
        self.assertIn("借代", message)

    def test_normalize_non_string_raises(self) -> None:
        with self.assertRaises(ValueError):
            normalize_type(None)  # type: ignore[arg-type]
        with self.assertRaises(ValueError):
            normalize_type(3)  # type: ignore[arg-type]

    def test_get_definition(self) -> None:
        self.assertEqual(get_definition("metaphor"), DATA["metaphor"].definition)
        self.assertEqual(get_definition("夸张"), DATA["hyperbole"].definition)

    def test_get_examples_returns_copy(self) -> None:
        first = get_examples("metaphor")
        second = get_examples("metaphor")
        self.assertEqual(first, second)
        self.assertIsNot(first, second)

    def test_get_keypoints_returns_copy(self) -> None:
        points = get_keypoints("排比")
        self.assertEqual(len(points), len(DATA["parallelism"].keypoints))
        points.append("测试")
        self.assertEqual(len(get_keypoints("排比")), len(DATA["parallelism"].keypoints))

    def test_get_name(self) -> None:
        self.assertEqual(get_name("metonymy"), "借代")
        self.assertEqual(get_name("设问"), "设问")

    def test_all_eight_names_are_unique(self) -> None:
        names = [DATA[key].name for key in TYPES]
        self.assertEqual(len(names), len(set(names)))


class TestQuiz(unittest.TestCase):
    def test_count_one(self) -> None:
        items = make_quiz(1, 1)
        self.assertEqual(len(items), 1)

    def test_count_thirty(self) -> None:
        self.assertEqual(len(make_quiz(30, 0)), 30)

    def test_count_zero_raises(self) -> None:
        with self.assertRaises(ValueError):
            make_quiz(0, 1)

    def test_count_negative_raises(self) -> None:
        with self.assertRaises(ValueError):
            make_quiz(-1, 1)

    def test_count_too_large_raises(self) -> None:
        with self.assertRaises(ValueError):
            make_quiz(MAX_COUNT + 1, 1)

    def test_count_bool_raises(self) -> None:
        with self.assertRaises(ValueError):
            make_quiz(True, 1)  # type: ignore[arg-type]

    def test_count_float_raises(self) -> None:
        with self.assertRaises(ValueError):
            make_quiz(3.0, 1)  # type: ignore[arg-type]

    def test_seed_zero_ok(self) -> None:
        self.assertEqual(len(make_quiz(2, 0)), 2)

    def test_seed_max_ok(self) -> None:
        self.assertEqual(len(make_quiz(2, MAX_SEED)), 2)

    def test_seed_negative_raises(self) -> None:
        with self.assertRaises(ValueError):
            make_quiz(2, -1)

    def test_seed_too_large_raises(self) -> None:
        with self.assertRaises(ValueError):
            make_quiz(2, MAX_SEED + 1)

    def test_seed_bool_raises(self) -> None:
        with self.assertRaises(ValueError):
            make_quiz(2, False)  # type: ignore[arg-type]

    def test_options_have_four_choices(self) -> None:
        for item in make_quiz(10, 3):
            self.assertEqual(len(item.options), 4)

    def test_options_are_distinct(self) -> None:
        for item in make_quiz(30, 4):
            self.assertEqual(len(item.options), len(set(item.options)))

    def test_options_contain_answer(self) -> None:
        for item in make_quiz(30, 5):
            self.assertIn(item.answer, item.options)

    def test_answer_is_known_name(self) -> None:
        names = {DATA[key].name for key in TYPES}
        for item in make_quiz(20, 6):
            self.assertIn(item.answer, names)

    def test_sentence_comes_from_corpus(self) -> None:
        corpus = {example.text for key in TYPES for example in DATA[key].examples}
        for item in make_quiz(20, 7):
            self.assertIn(item.sentence, corpus)

    def test_same_seed_reproducible(self) -> None:
        first = make_quiz(10, 42)
        second = make_quiz(10, 42)
        self.assertEqual(first, second)

    def test_different_seed_changes_order(self) -> None:
        first = make_quiz(10, 1)
        second = make_quiz(10, 2)
        self.assertNotEqual([item.sentence for item in first], [item.sentence for item in second])

    def test_answer_letter_matches_options(self) -> None:
        for item in make_quiz(15, 8):
            letter = answer_letter(item)
            self.assertIn(letter, "ABCD")
            self.assertEqual(item.options["ABCD".index(letter)], item.answer)

    def test_answer_letter_rejects_missing_answer(self) -> None:
        item = QuizItem(sentence="句子", answer="比喻", options=["拟人", "排比", "夸张", "对偶"])
        with self.assertRaises(ValueError):
            answer_letter(item)

    def test_validate_count_returns_value(self) -> None:
        self.assertEqual(validate_count(7), 7)

    def test_validate_seed_returns_value(self) -> None:
        self.assertEqual(validate_seed(9), 9)

    def test_validate_count_string_raises(self) -> None:
        with self.assertRaises(ValueError):
            validate_count("3")  # type: ignore[arg-type]


class TestQuestions(unittest.TestCase):
    def test_count_one_is_judge(self) -> None:
        questions = make_questions(1, 1)
        self.assertEqual(len(questions), 1)
        self.assertEqual(questions[0].kind, "judge")

    def test_count_two_has_both_kinds(self) -> None:
        kinds = {question.kind for question in make_questions(2, 1)}
        self.assertEqual(kinds, {"judge", "imitate"})

    def test_count_eight_kinds(self) -> None:
        questions = make_questions(8, 2)
        self.assertEqual(sum(1 for q in questions if q.kind == "judge"), 4)
        self.assertEqual(sum(1 for q in questions if q.kind == "imitate"), 4)

    def test_kind_values_are_known(self) -> None:
        for question in make_questions(10, 3):
            self.assertIn(question.kind, ("judge", "imitate"))

    def test_same_seed_reproducible(self) -> None:
        self.assertEqual(make_questions(9, 77), make_questions(9, 77))

    def test_judge_options_distinct_and_contain_answer(self) -> None:
        for question in make_questions(10, 4):
            if question.kind != "judge":
                continue
            self.assertEqual(len(question.options), 4)
            self.assertEqual(len(set(question.options)), 4)
            self.assertIn(question.answer, question.options)

    def test_imitate_has_no_options(self) -> None:
        for question in make_questions(10, 5):
            if question.kind == "imitate":
                self.assertEqual(question.options, [])

    def test_imitate_prompt_mentions_type_name(self) -> None:
        names = [DATA[key].name for key in TYPES]
        for question in make_questions(8, 6):
            if question.kind != "imitate":
                continue
            self.assertTrue(any(name in question.prompt for name in names))

    def test_imitate_answer_not_empty(self) -> None:
        for question in make_questions(10, 7):
            self.assertTrue(question.answer.strip())

    def test_count_zero_raises(self) -> None:
        with self.assertRaises(ValueError):
            make_questions(0, 1)

    def test_count_too_large_raises(self) -> None:
        with self.assertRaises(ValueError):
            make_questions(MAX_COUNT + 1, 1)

    def test_seed_negative_raises(self) -> None:
        with self.assertRaises(ValueError):
            make_questions(3, -5)

    def test_seed_too_large_raises(self) -> None:
        with self.assertRaises(ValueError):
            make_questions(3, MAX_SEED + 1)

    def test_question_is_dataclass(self) -> None:
        question = make_questions(1, 1)[0]
        self.assertIsInstance(question, Question)


class TestRender(unittest.TestCase):
    def test_sheet_is_parseable(self) -> None:
        checker = parse_html(render_sheet(make_questions(6, 1), False))
        self.assertEqual(checker.errors, [])
        self.assertEqual(checker.stack, [])
        self.assertIn("html", checker.tags)
        self.assertIn("body", checker.tags)

    def test_sheet_contains_both_kinds(self) -> None:
        content = render_sheet(make_questions(4, 2), False)
        self.assertIn("哪种修辞手法", content)
        self.assertIn("仿写题", content)

    def test_sheet_without_answers_has_no_answer_section(self) -> None:
        content = render_sheet(make_questions(4, 2), False)
        self.assertNotIn("参考答案", content)

    def test_sheet_with_answers_has_answer_section(self) -> None:
        content = render_sheet(make_questions(4, 2), True)
        self.assertIn("参考答案", content)
        self.assertIn("page-break-before", content)

    def test_sheet_answers_parseable(self) -> None:
        checker = parse_html(render_sheet(make_questions(5, 3), True))
        self.assertEqual(checker.errors, [])
        self.assertEqual(checker.stack, [])

    def test_sheet_escapes_user_text(self) -> None:
        question = Question(
            kind="judge",
            prompt='<script>alert("x")</script>',
            answer="比喻",
            options=["比喻", "拟人", "排比", "夸张"],
        )
        content = render_sheet([question], False)
        self.assertNotIn("<script>", content)
        self.assertIn("&lt;script&gt;", content)

    def test_sheet_empty_raises(self) -> None:
        with self.assertRaises(ValueError):
            render_sheet([], False)

    def test_sheet_rejects_string(self) -> None:
        with self.assertRaises(ValueError):
            render_sheet("不是题目", False)  # type: ignore[arg-type]

    def test_sheet_rejects_plain_object(self) -> None:
        with self.assertRaises(ValueError):
            render_sheet([object()], False)  # type: ignore[list-item]

    def test_sheet_rejects_unknown_kind(self) -> None:
        question = Question(kind="unknown", prompt="句子", answer="比喻", options=[])
        with self.assertRaises(ValueError):
            render_sheet([question], False)

    def test_sheet_contains_all_options(self) -> None:
        question = Question(kind="judge", prompt="句子", answer="比喻", options=["比喻", "拟人", "排比", "夸张"])
        content = render_sheet([question], False)
        for name in ["比喻", "拟人", "排比", "夸张"]:
            self.assertIn(name, content)

    def test_cards_parseable(self) -> None:
        checker = parse_html(render_cards())
        self.assertEqual(checker.errors, [])
        self.assertEqual(checker.stack, [])

    def test_cards_contains_eight_names(self) -> None:
        content = render_cards()
        for key in TYPES:
            self.assertIn(DATA[key].name, content)

    def test_cards_contains_notes(self) -> None:
        content = render_cards()
        for key in TYPES:
            self.assertIn(DATA[key].examples[0].note, content)

    def test_cards_has_front_and_back(self) -> None:
        content = render_cards()
        self.assertIn("正面", content)
        self.assertIn("背面", content)
        self.assertEqual(content.count('class="card"'), 8)

    def test_demo_parseable(self) -> None:
        checker = parse_html(render_demo())
        self.assertEqual(checker.errors, [])
        self.assertEqual(checker.stack, [])

    def test_demo_contains_definitions(self) -> None:
        content = render_demo()
        for key in TYPES:
            self.assertIn(DATA[key].definition, content)

    def test_demo_contains_flow(self) -> None:
        content = render_demo()
        self.assertIn("判断流程", content)
        self.assertIn("设问", content)

    def test_demo_contains_all_names(self) -> None:
        content = render_demo()
        for key in TYPES:
            self.assertIn(DATA[key].name, content)

    def test_renders_doctype_and_charset(self) -> None:
        for content in (render_cards(), render_demo(), render_sheet(make_questions(2, 1), True)):
            self.assertTrue(content.startswith("<!DOCTYPE html>"))
            self.assertIn('<meta charset="utf-8">', content)


class TestCli(unittest.TestCase):
    def setUp(self) -> None:
        self.tempdir = tempfile.TemporaryDirectory()
        self.addCleanup(self.tempdir.cleanup)

    def _path(self, name: str) -> str:
        return os.path.join(self.tempdir.name, name)

    def test_list_returns_zero(self) -> None:
        code, out, err = run_cli(["list"])
        self.assertEqual(code, 0)
        self.assertEqual(err, "")
        self.assertIn("比喻", out)
        self.assertIn("metonymy", out)

    def test_list_has_eight_lines(self) -> None:
        code, out, _ = run_cli(["list"])
        self.assertEqual(code, 0)
        self.assertEqual(len([line for line in out.splitlines() if line.strip()]), 8)

    def test_show_each_type_by_key(self) -> None:
        for key in TYPES:
            code, out, _ = run_cli(["show", "--type", key])
            self.assertEqual(code, 0, key)
            self.assertIn(DATA[key].name, out)
            for example in DATA[key].examples:
                self.assertIn(example.text, out)

    def test_show_chinese_name(self) -> None:
        code, out, _ = run_cli(["show", "--type", "借代"])
        self.assertEqual(code, 0)
        self.assertIn("metonymy", out)
        self.assertIn("判断要点", out)

    def test_show_uppercase_key(self) -> None:
        code, out, _ = run_cli(["show", "--type", "HYPERBOLE"])
        self.assertEqual(code, 0)
        self.assertIn("夸张", out)

    def test_show_unknown_returns_two(self) -> None:
        code, out, err = run_cli(["show", "--type", "拟物"])
        self.assertEqual(code, 2)
        self.assertEqual(out, "")
        self.assertIn("错误：", err)
        self.assertIn("未知", err)

    def test_show_empty_type_returns_two(self) -> None:
        code, _, err = run_cli(["show", "--type", "  "])
        self.assertEqual(code, 2)
        self.assertIn("错误：", err)

    def test_show_missing_type_exits(self) -> None:
        with self.assertRaises(SystemExit) as ctx:
            run_cli(["show"])
        self.assertEqual(ctx.exception.code, 2)

    def test_quiz_default_returns_zero(self) -> None:
        code, out, _ = run_cli(["quiz"])
        self.assertEqual(code, 0)
        self.assertIn("第 1 题", out)
        self.assertIn("答案：", out)

    def test_quiz_count_and_seed(self) -> None:
        code, out, _ = run_cli(["quiz", "--count", "3", "--seed", "1"])
        self.assertEqual(code, 0)
        self.assertEqual(out.count("答案："), 3)

    def test_quiz_reproducible_via_cli(self) -> None:
        _, first, _ = run_cli(["quiz", "--count", "5", "--seed", "12"])
        _, second, _ = run_cli(["quiz", "--count", "5", "--seed", "12"])
        self.assertEqual(first, second)

    def test_quiz_invalid_count_returns_two(self) -> None:
        code, _, err = run_cli(["quiz", "--count", "0"])
        self.assertEqual(code, 2)
        self.assertIn("错误：", err)

    def test_quiz_invalid_seed_returns_two(self) -> None:
        code, _, err = run_cli(["quiz", "--seed", "-1"])
        self.assertEqual(code, 2)
        self.assertIn("错误：", err)

    def test_quiz_non_numeric_count_exits(self) -> None:
        with self.assertRaises(SystemExit) as ctx:
            run_cli(["quiz", "--count", "abc"])
        self.assertEqual(ctx.exception.code, 2)

    def test_sheet_writes_file(self) -> None:
        path = self._path("sheet.html")
        code, out, _ = run_cli(["sheet", "--count", "4", "--seed", "1", "-o", path])
        self.assertEqual(code, 0)
        self.assertIn("已生成练习纸", out)
        content = pathlib.Path(path).read_text(encoding="utf-8")
        self.assertIn("修辞手法练习纸", content)
        self.assertNotIn("参考答案", content)

    def test_sheet_answers_written(self) -> None:
        path = self._path("sheet_answers.html")
        code, _, _ = run_cli(["sheet", "--count", "4", "--seed", "2", "-o", path, "--answers"])
        self.assertEqual(code, 0)
        content = pathlib.Path(path).read_text(encoding="utf-8")
        self.assertIn("参考答案", content)

    def test_sheet_reproducible_file(self) -> None:
        first = self._path("a.html")
        second = self._path("b.html")
        run_cli(["sheet", "--count", "5", "--seed", "9", "-o", first])
        run_cli(["sheet", "--count", "5", "--seed", "9", "-o", second])
        self.assertEqual(
            pathlib.Path(first).read_text(encoding="utf-8"),
            pathlib.Path(second).read_text(encoding="utf-8"),
        )

    def test_sheet_bad_output_dir_returns_two(self) -> None:
        path = os.path.join(self.tempdir.name, "missing_dir", "sheet.html")
        code, _, err = run_cli(["sheet", "-o", path])
        self.assertEqual(code, 2)
        self.assertIn("错误：", err)

    def test_sheet_count_out_of_range_returns_two(self) -> None:
        path = self._path("bad.html")
        code, _, err = run_cli(["sheet", "--count", "31", "-o", path])
        self.assertEqual(code, 2)
        self.assertIn("错误：", err)

    def test_sheet_missing_output_exits(self) -> None:
        with self.assertRaises(SystemExit) as ctx:
            run_cli(["sheet"])
        self.assertEqual(ctx.exception.code, 2)

    def test_cards_writes_file(self) -> None:
        path = self._path("cards.html")
        code, out, _ = run_cli(["cards", "-o", path])
        self.assertEqual(code, 0)
        self.assertIn("已生成卡片页", out)
        checker = parse_html(pathlib.Path(path).read_text(encoding="utf-8"))
        self.assertEqual(checker.errors, [])
        self.assertEqual(checker.stack, [])

    def test_demo_writes_file(self) -> None:
        path = self._path("demo.html")
        code, out, _ = run_cli(["demo", "-o", path])
        self.assertEqual(code, 0)
        self.assertIn("已生成演示页", out)
        content = pathlib.Path(path).read_text(encoding="utf-8")
        self.assertIn("判断流程", content)

    def test_no_command_returns_two(self) -> None:
        code, _, err = run_cli([])
        self.assertEqual(code, 2)
        self.assertIn("rhetoric", err)
        self.assertIn("list", err)

    def test_help_exits_zero(self) -> None:
        with self.assertRaises(SystemExit) as ctx:
            run_cli(["--help"])
        self.assertEqual(ctx.exception.code, 0)

    def test_version_exits_zero(self) -> None:
        with self.assertRaises(SystemExit) as ctx:
            run_cli(["--version"])
        self.assertEqual(ctx.exception.code, 0)

    def test_ensure_utf8_console_is_safe(self) -> None:
        out = io.StringIO()
        err = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            _ensure_utf8_console()
        self.assertEqual(out.getvalue(), "")


class TestProjectFiles(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.root = pathlib.Path(__file__).resolve().parents[1]

    def test_readme_exists(self) -> None:
        self.assertTrue((self.root / "README.md").is_file())

    def test_readme_badges(self) -> None:
        content = (self.root / "README.md").read_text(encoding="utf-8")
        self.assertIn("badge.svg", content)
        self.assertIn("license-MIT-blue", content)
        self.assertIn("python-3.9%2B", content)

    def test_readme_ending(self) -> None:
        lines = [
            line.strip()
            for line in (self.root / "README.md").read_text(encoding="utf-8").splitlines()
            if line.strip()
        ]
        self.assertEqual(lines[-1], "[MIT](LICENSE) © 2026 eastyou")

    def test_readme_states_scope_limit(self) -> None:
        content = (self.root / "README.md").read_text(encoding="utf-8")
        self.assertIn("判题只针对内置例句库，不做自由文本自动识别", content)

    def test_pyproject_requires_python(self) -> None:
        content = (self.root / "pyproject.toml").read_text(encoding="utf-8")
        self.assertIn('requires-python = ">=3.9"', content)
        self.assertIn('rhetoric = "rhetoric.cli:main"', content)

    def test_license_is_mit(self) -> None:
        content = (self.root / "LICENSE").read_text(encoding="utf-8")
        self.assertIn("MIT License", content)
        self.assertIn("Copyright (c) 2026 eastyou", content)

    def test_gitignore_exists(self) -> None:
        self.assertTrue((self.root / ".gitignore").is_file())

    def test_ci_workflow_exists(self) -> None:
        path = self.root / ".github" / "workflows" / "ci.yml"
        self.assertTrue(path.is_file())
        content = path.read_text(encoding="utf-8")
        self.assertIn("python -m unittest discover -s tests -v", content)

    def test_no_xml_etree_import(self) -> None:
        for path in (self.root / "rhetoric").glob("*.py"):
            content = path.read_text(encoding="utf-8")
            self.assertNotIn("xml.etree", content, path.name)

    def test_package_modules_exist(self) -> None:
        for name in ("__init__.py", "__main__.py", "cli.py", "core.py", "data.py", "render.py"):
            self.assertTrue((self.root / "rhetoric" / name).is_file(), name)


if __name__ == "__main__":
    unittest.main()
