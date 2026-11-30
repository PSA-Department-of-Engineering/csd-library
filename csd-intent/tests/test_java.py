"""Java reader tests: @Intent markers on test methods, read from fixture sources.

The fixture project under ``fixtures/java-project`` is a complete intent project
(its own ``intent.yaml`` and Java test sources). It is read as text and never
compiled.
"""

from __future__ import annotations

import time
from pathlib import Path

import pytest
from pytest_intent import intent

from csd_intent.audit import ViolationKind, audit
from csd_intent.java_markers import collect_java_markers
from csd_intent.walker import collect_attestations

FIXTURE = Path(__file__).parent / "fixtures" / "java-project"
CART_TEST = "src/test/java/shop/cart/CartTest.java"
CART_IT = "src/test/java/shop/cart/CartRepositoryIT.java"

_CLAIM = """
{cid}:
  version: 1.0.0
  status: active
  statement: "The thing under test MUST behave as claimed."
  test:
    scope: unit
    component: Thing
    type: behavior
  criticality: medium
"""


def _java_test(cid: str, method: str = "holds") -> str:
    return (
        "import csd.intent.Intent;\n"
        "import org.junit.jupiter.api.Test;\n\n"
        "class ThingTest {\n"
        "    @Test\n"
        f'    @Intent("{cid}")\n'
        f"    void {method}() {{}}\n"
        "}\n"
    )


def _write(path: Path, body: str) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(body, encoding="utf-8")
    return path


@intent("INT-CSD-014")
def test_java_fixture_project_audits_clean() -> None:
    report = audit(FIXTURE)
    assert report.ok, report.format()
    assert report.claim_count == 4
    assert report.attested_claims == {"INT-CART-001", "INT-CART-002", "INT-CART-003", "INT-CART-004"}


@intent("INT-CSD-014")
def test_java_marker_forms_are_read_with_their_method() -> None:
    out = collect_attestations([FIXTURE])
    assert out == {
        # one id; and one of two ids on a test inside a @Nested class
        "INT-CART-001": [f"{CART_TEST}::totalIsTheSumOfItsLines", f"{CART_TEST}::emptiedCartTotalsZero"],
        # value = {...} on a parameterized, public test
        "INT-CART-002": [f"{CART_TEST}::quantityBelowOneIsRefused"],
        "INT-CART-003": [f"{CART_TEST}::emptiedCartTotalsZero"],
        # a fully qualified annotation name, beside @RepeatedTest, in an *IT file
        "INT-CART-004": [f"{CART_IT}::storedCartReadsBackWithItsLines"],
    }


@intent("INT-CSD-014")
def test_java_markers_outside_a_test_method_are_not_read() -> None:
    """Javadoc, a line comment, a string, a text block, a method with no test annotation,
    a non-test file, an anonymous class."""
    out = collect_attestations([FIXTURE])
    decoys = {f"INT-CART-90{n}" for n in range(7)}
    assert decoys.isdisjoint(out)


@intent("INT-CSD-014")
@pytest.mark.parametrize(
    "name",
    ["ThingTest", "ThingTests", "TestThing", "ThingTestCase", "ThingIT", "ITThing", "ThingITCase"],
)
def test_java_test_file_names_are_read(tmp_path: Path, name: str) -> None:
    _write(tmp_path / f"{name}.java", _java_test("INT-001"))
    assert collect_attestations([tmp_path]) == {"INT-001": [f"{name}.java::holds"]}


@intent("INT-CSD-014")
@pytest.mark.parametrize("name", ["Thing", "ThingFixture", "thing_test", "Item", "Contest"])
def test_java_files_with_no_test_name_are_not_read(tmp_path: Path, name: str) -> None:
    _write(tmp_path / f"{name}.java", _java_test("INT-001"))
    assert collect_attestations([tmp_path]) == {}


@intent("INT-CSD-014")
def test_java_files_under_the_maven_output_directory_are_not_read(tmp_path: Path) -> None:
    _write(tmp_path / "pom.xml", "<project/>\n")
    _write(tmp_path / "src" / "test" / "java" / "ThingTest.java", _java_test("INT-001"))
    _write(tmp_path / "target" / "generated-test-sources" / "ThingTest.java", _java_test("INT-STALE"))
    _write(tmp_path / "cart" / "pom.xml", "<project/>\n")
    _write(tmp_path / "cart" / "target" / "test-classes" / "CartTest.java", _java_test("INT-STALE-TOO"))
    assert collect_attestations([tmp_path]) == {"INT-001": ["src/test/java/ThingTest.java::holds"]}


@intent("INT-CSD-014")
def test_java_package_named_target_is_read(tmp_path: Path) -> None:
    _write(tmp_path / "pom.xml", "<project/>\n")
    _write(tmp_path / "src" / "test" / "java" / "shop" / "target" / "TargetingTest.java", _java_test("INT-001"))
    assert collect_attestations([tmp_path]) == {"INT-001": ["src/test/java/shop/target/TargetingTest.java::holds"]}


def test_python_and_js_files_under_a_target_directory_are_still_read(tmp_path: Path) -> None:
    _write(tmp_path / "pom.xml", "<project/>\n")
    _write(
        tmp_path / "target" / "test_a.py",
        "from pytest_intent import intent\n@intent('INT-PY')\ndef test_p(): pass\n",
    )
    _write(tmp_path / "target" / "b.test.ts", "intent('INT-TS', 'holds', () => {});\n")
    assert collect_attestations([tmp_path]) == {
        "INT-PY": ["target/test_a.py::test_p"],
        "INT-TS": ["target/b.test.ts::holds"],
    }


@intent("INT-CSD-014")
def test_java_python_and_js_attest_one_project_in_one_pass(tmp_path: Path) -> None:
    _write(
        tmp_path / "intent.yaml",
        _CLAIM.format(cid="INT-001") + _CLAIM.format(cid="INT-002") + _CLAIM.format(cid="INT-003"),
    )
    _write(tmp_path / "service" / "src" / "test" / "java" / "ThingTest.java", _java_test("INT-001"))
    _write(
        tmp_path / "tests" / "test_thing.py",
        "from pytest_intent import intent\n@intent('INT-002')\ndef test_thing(): pass\n",
    )
    _write(tmp_path / "web" / "thing.test.ts", "intent('INT-003', 'holds', () => {});\n")
    report = audit(tmp_path)
    assert report.ok, report.format()
    assert report.attested_claims == {"INT-001", "INT-002", "INT-003"}


@intent("INT-CSD-002", "INT-CSD-003")
def test_java_orphan_and_unattested_are_reported_as_for_any_runtime(tmp_path: Path) -> None:
    _write(tmp_path / "intent.yaml", _CLAIM.format(cid="INT-001") + _CLAIM.format(cid="INT-002"))
    _write(
        tmp_path / "src" / "test" / "java" / "ThingTest.java",
        "class ThingTest {\n"
        '    @Test @Intent("INT-001") void holds() {}\n'
        '    @Test @Intent("INT-099") void namesAnUnknownClaim() {}\n'
        "}\n",
    )
    report = audit(tmp_path)
    assert report.attested_claims == {"INT-001"}
    assert {(v.kind, v.claim_id) for v in report.violations} == {
        (ViolationKind.ORPHAN, "INT-099"),
        (ViolationKind.UNATTESTED, "INT-002"),
    }
    assert report.orphan_refs == {"INT-099": ["src/test/java/ThingTest.java::namesAnUnknownClaim"]}


@intent("INT-CSD-010")
def test_java_marker_on_an_llm_claim_is_mismarked(tmp_path: Path) -> None:
    _write(tmp_path / "intent.yaml", _CLAIM.format(cid="INT-001").replace("scope: unit", "scope: llm"))
    _write(tmp_path / "ThingTest.java", _java_test("INT-001"))
    report = audit(tmp_path)
    assert (ViolationKind.MISMARKED, "INT-001") in {(v.kind, v.claim_id) for v in report.violations}
    assert "INT-001" not in report.attested_claims


@intent("INT-CSD-014")
@pytest.mark.parametrize(
    "marker",
    [
        '@Intent("INT-cart-1")',  # lower case is no claim id
        '@Intent("REQ-001")',
        '@Intent("INT-" + "001")',  # a concatenation is not resolved
        "@Intent(Claims.CART_TOTAL)",  # nor is a constant
        "@Intent",
        "@Intent()",
        '@Intents("INT-001")',  # another annotation
        '@IntentTest("INT-001")',
    ],
)
def test_java_markers_that_name_no_literal_claim_id_are_not_read(marker: str) -> None:
    assert collect_java_markers(f"class T {{ @Test {marker} void holds() {{}} }}") == []


@intent("INT-CSD-014")
@pytest.mark.parametrize(
    "test_annotation",
    ["@Test", "@ParameterizedTest", "@RepeatedTest(2)", "@TestFactory", "@TestTemplate", "@org.junit.Test"],
)
def test_java_marker_counts_beside_each_test_annotation(test_annotation: str) -> None:
    source = f'class T {{ {test_annotation} @Intent("INT-001") void holds() {{}} }}'
    assert collect_java_markers(source) == [("INT-001", "holds")]


@intent("INT-CSD-014")
@pytest.mark.parametrize(
    "other_annotation",
    ["", "@BeforeEach", "@Disabled", "@DisplayName(\"a @Test in a name\")", "@FastTest"],
)
def test_java_marker_without_a_test_annotation_is_not_read(other_annotation: str) -> None:
    source = f'class T {{ {other_annotation} @Intent("INT-001") void holds() {{}} }}'
    assert collect_java_markers(source) == []


@intent("INT-CSD-014")
@pytest.mark.parametrize(
    ("header", "method"),
    [
        ('@Test @Intent("INT-001") void plain()', "plain"),
        ('@Intent("INT-001") @Test public final void modifiersAfter()', "modifiersAfter"),
        ('public @Test @Intent("INT-001") void modifierFirst()', "modifierFirst"),
        ('@Test @Intent("INT-001") <T extends Comparable<T>> List<T> generic(T first)', "generic"),
        ('@Test @Intent("INT-001") @Nullable String annotatedReturnType()', "annotatedReturnType"),
        ('@Test @Intent("INT-001") @Size(max = 3) String[] annotatedWithArguments()', "annotatedWithArguments"),
        ('@Test @Intent("INT-001") void withParameters(@TempDir Path dir, TestInfo info)', "withParameters"),
        ('@Test\n    // why this matters\n    @Intent("INT-001")\n    /* and more */ void commentsBetween()', "commentsBetween"),
        ('@Test @Intent(\n        value = "INT-001"\n    )\n    void acrossLines()', "acrossLines"),
        ('@Test @Timeout(value = 5, unit = TimeUnit.SECONDS) @Intent("INT-001") void nestedArguments()', "nestedArguments"),
        ("@Test @DisplayName(\"total (with \\\"quotes\\\")\") @Intent(\"INT-001\") void escapedQuotes()", "escapedQuotes"),
        ('@Test @Intent("INT-001") void étéEnFrançais()', "étéEnFrançais"),
    ],
)
def test_java_method_name_is_read_through_any_header(header: str, method: str) -> None:
    source = f"class T {{\n    {header} throws Exception {{}}\n}}\n"
    assert collect_java_markers(source) == [("INT-001", method)]


@intent("INT-CSD-014")
@pytest.mark.parametrize(
    "source",
    [
        "",
        # a method outside any type
        '@Test @Intent("INT-001") void holds() {}',
        # a field and a class carry no test
        'class T { @Test @Intent("INT-001") String field = name(); }',
        '@Test @Intent("INT-001") class T { void holds() {} }',
        # the annotation's own declaration
        "@Target(ElementType.METHOD) public @interface Intent { String[] value(); }",
        # a comment left open hides the rest of the file
        'class T { /* open\n @Test @Intent("INT-001") void holds() {} }',
        # so does a text block left open, whatever its last character
        'class T { String s = """\n @Test @Intent("INT-001") void holds() {} }',
        'class T { String s = """\n @Test @Intent("INT-001") void holds() {} }\\',
    ],
)
def test_java_sources_with_no_marked_test_method_yield_nothing(source: str) -> None:
    assert collect_java_markers(source) == []


@intent("INT-CSD-014")
@pytest.mark.parametrize(
    ("source", "expected"),
    [
        # a @Nested class runs; a static nested or plain inner class does not
        (
            'class T { static class N { @Test @Intent("INT-001") void a() {} }'
            ' @Nested class M { @Test @Intent("INT-002") void b() {} }'
            ' class I { @Test @Intent("INT-003") void c() {} } }',
            [("INT-002", "b")],
        ),
        (
            'class T { @Nested @DisplayName("x") public final class M {'
            ' @Nested class Deeper { @Test @Intent("INT-001") void a() {} } } }',
            [("INT-001", "a")],
        ),
        ('class T { class I { @Nested class M { @Test @Intent("INT-001") void a() {} } } }', []),
        ('interface Contract { @Test @Intent("INT-001") default void holds() {} }', [("INT-001", "holds")]),
        # an anonymous class, in a method or in a field, and a local class are never collected
        ('class T { void f() { new Object() { @Test @Intent("INT-001") void inner() {} }; } }', []),
        (
            'class T { Runnable r = new Runnable() { @Test @Intent("INT-001") public void run() {} };'
            ' @Test @Intent("INT-002") void outer() {} }',
            [("INT-002", "outer")],
        ),
        ('class T { void f() { class L { @Test @Intent("INT-001") void inner() {} } } }', []),
        ('enum E { A { @Test @Intent("INT-001") void x() {} }; @Test @Intent("INT-002") void y() {} }', [("INT-002", "y")]),
        # a class literal and a lambda block leave the type body as it was
        (
            'class T { Class<?> c = String.class; @Test @Intent("INT-001") void a() { run(() -> { f(); }); }'
            ' @Test @Intent("INT-002") void b() {} }',
            [("INT-001", "a"), ("INT-002", "b")],
        ),
        # `record` as a name opens no type body
        ('class T { void f(boolean record) { if (record) { } } @Test @Intent("INT-001") void holds() {} }', [("INT-001", "holds")]),
        (
            'class T { Object record; Object o = record instanceof String ? null'
            ' : new Object() { @Test @Intent("INT-001") void inner() {} }; }',
            [],
        ),
    ],
)
def test_java_marker_counts_only_on_a_method_of_a_type_body(source: str, expected: list[tuple[str, str]]) -> None:
    assert collect_java_markers(source) == expected


def test_java_unterminated_literals_end_at_their_line() -> None:
    source = 'class T {\n    String s = "open;\n    @Test @Intent("INT-001") void holds() {}\n}\n'
    assert collect_java_markers(source) == [("INT-001", "holds")]
    assert collect_java_markers('class T { @Test @Intent("INT-001\n) void holds() {} }') == []


@pytest.mark.parametrize(
    "source",
    [
        "class T {\n" + '"\\' * 100_000 + "\n}",
        "class T {\n" + "'\\" * 100_000 + "\n}",
        'class T { String s = """\n' + '\\"""\n' * 50_000 + "\\",
    ],
    ids=["string", "char", "text-block"],
)
def test_java_tokenizing_is_linear_on_hostile_input(source: str) -> None:
    """Unclosed literals are read once; a quadratic scan of 200 KB takes minutes."""
    start = time.perf_counter()
    collect_java_markers(source)
    assert time.perf_counter() - start < 5


@intent("INT-CSD-014")
def test_java_quote_in_a_character_literal_opens_no_string() -> None:
    source = (
        "class T {\n"
        "    char quote = '\"';\n"
        '    @Test @Intent("INT-001") void holds() {}\n'
        "    char escaped = '\\'';\n"
        '    @Test @Intent("INT-002") void alsoHolds() {}\n'
        "}\n"
    )
    assert collect_java_markers(source) == [("INT-001", "holds"), ("INT-002", "alsoHolds")]


@intent("INT-CSD-014")
def test_java_markers_in_one_file_keep_their_own_methods() -> None:
    source = (
        "class T {\n"
        '    @Test @Intent("INT-001") void first() { helper(1); }\n'
        "    @BeforeEach void setUp() {}\n"
        '    @Test @Intent({"INT-002", "INT-003"}) void second() {}\n'
        "    @Test void unmarked() {}\n"
        "}\n"
    )
    assert collect_java_markers(source) == [
        ("INT-001", "first"),
        ("INT-002", "second"),
        ("INT-003", "second"),
    ]


def test_java_file_that_is_not_utf8_is_skipped(tmp_path: Path) -> None:
    (tmp_path / "ThingTest.java").write_bytes(b'class ThingTest { @Test @Intent("INT-001") void caf\xe9() {} }')
    assert collect_attestations([tmp_path]) == {}
