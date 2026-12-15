import tomllib
from pathlib import Path

import pytest
from packaging.requirements import InvalidRequirement, Requirement
from packaging.specifiers import Specifier, SpecifierSet
from packaging.utils import canonicalize_name
from packaging.version import Version

PYPROJECT_FILE = Path(__file__).resolve().parent.parent / "pyproject.toml"


def load_pyproject() -> dict:
    return tomllib.loads(PYPROJECT_FILE.read_text(encoding="utf-8"))


def load_dependencies() -> dict[str, Requirement]:
    raw_deps = load_pyproject().get("project", {}).get("dependencies", [])
    assert isinstance(raw_deps, list), f"[project].dependencies must be a list of strings, got {raw_deps!r}."
    dependencies: dict[str, Requirement] = {}
    for raw in raw_deps:
        assert isinstance(raw, str), f"Every dependency must be a string, got {raw!r}."
        try:
            requirement = Requirement(raw)
        except InvalidRequirement as exc:
            pytest.fail(f"{raw!r} is not a valid PEP 508 requirement.\n{exc}")
        assert requirement.url is None, f"{raw!r}: use a version constraint, not a URL."
        key = canonicalize_name(requirement.name)
        assert key not in dependencies, f"Package {requirement.name!r} is listed more than once."
        dependencies[key] = requirement
    return dependencies


def specifiers(package: str) -> SpecifierSet:
    deps = load_dependencies()
    name = canonicalize_name(package)
    assert name in deps, f"Package {package!r} is missing from [project].dependencies - add it with `uv add`."
    return deps[name].specifier


def single(package: str) -> Specifier:
    specs = list(specifiers(package))
    assert len(specs) == 1, (
        f"{package}: expected exactly one version constraint, got {len(specs)}: {specifiers(package) or '(none)'}"
    )
    return specs[0]


def _version(package: str) -> Version:
    return Version(single(package).version.removesuffix(".*"))


def test_file_is_valid_toml():
    assert PYPROJECT_FILE.is_file(), "pyproject.toml is missing from the repository root."
    load_pyproject()


def test_project_metadata_untouched():
    data = load_pyproject()
    assert data["project"]["requires-python"] == ">=3.12,<3.15", "Do not change requires-python in [project]."
    assert "dynamic" not in data["project"], "Do not add dynamic to [project] - uv reads [project].dependencies."
    assert "poetry" not in data.get("tool", {}), "This is a uv project - remove [tool.poetry]."
    assert data.get("tool", {}).get("uv", {}).get("package") is False, "Keep package = false in [tool.uv]."
    dev = [canonicalize_name(Requirement(r).name) for r in data.get("dependency-groups", {}).get("dev", [])]
    assert {"pytest", "packaging"} <= set(dev), "Keep pytest and packaging in [dependency-groups].dev."


def test_dev_tools_not_in_main_dependencies():
    deps = load_dependencies()
    for tool in ("pytest", "packaging"):
        assert tool not in deps, (
            f"{tool} is a development tool - it belongs to [dependency-groups].dev (`uv add --dev`), "
            f"not to [project].dependencies. Remove it with `uv remove {tool}`."
        )


def test_no_environment_markers():
    for name, requirement in load_dependencies().items():
        assert requirement.marker is None, f"{name}: do not use environment markers (';') in this exercise."


def test_01_requests_any_version():
    specs = specifiers("requests")
    assert len(specs) == 0, (
        f"requests: expected no version constraint at all (just \"requests\"), got {str(specs)!r}. "
        f"Hint: `uv add --raw requests`."
    )


def test_02_pydantic_exact_version():
    spec = single("pydantic")
    assert spec.operator == "==" and not spec.version.endswith(".*"), (
        f"pydantic: expected an exact version with ==, e.g. \"==2.12.5\", got {str(spec)!r}"
    )


@pytest.mark.parametrize(
    ("number", "package", "operator", "meaning"),
    [
        (3, "numpy", "!=", "any version except this one"),
        (4, "pandas", "<=", "this version or older"),
        (5, "rich", ">=", "this version or newer"),
        (6, "click", "<", "older than this version"),
        (7, "PyYAML", ">", "newer than this version"),
        (8, "Jinja2", "~=", "compatible release"),
        (9, "python-dateutil", "~=", "compatible release"),
    ],
)
def test_single_operator(number, package, operator, meaning):
    spec = single(package)
    assert spec.operator == operator, (
        f"#{number} {package}: expected operator {operator!r} ({meaning}), got {str(spec)!r}"
    )
    assert not spec.version.endswith(".*"), (
        f"#{number} {package}: do not use the '.*' wildcard here - it has its own task (#10)."
    )


def test_10_tabulate_wildcard():
    spec = single("tabulate")
    assert spec.operator == "==" and spec.version.endswith(".*"), (
        f"tabulate: expected the '==X.Y.*' wildcard, e.g. \"==0.9.*\", got {str(spec)!r}"
    )


def test_11_colorama_comma():
    specs = specifiers("colorama")
    assert len(specs) >= 2, (
        f"colorama: combine at least two constraints with a comma, e.g. \">=0.4,<1\", got {str(specs) or '(none)'}"
    )


def test_colorama_range_is_not_empty():
    specs = list(specifiers("colorama"))
    lowers = [Version(s.version) for s in specs if s.operator in (">", ">=")]
    uppers = [Version(s.version) for s in specs if s.operator in ("<", "<=")]
    if lowers and uppers:
        assert max(lowers) < min(uppers), f"colorama: the range {specifiers('colorama')} excludes every version."


def test_exactly_eleven_packages():
    deps = load_dependencies()
    assert len(deps) == 11, f"Expected 11 packages in [project].dependencies, got {len(deps)}: {sorted(deps)}"


def test_02_pydantic_is_v2_with_python_314_wheels():
    v = _version("pydantic")
    assert v.major == 2, f"pydantic: must be 2.x (the code uses model_dump()), got {v}."
    assert v >= Version("2.12"), f"pydantic: use 2.12 or newer (Python 3.14 wheels), got {v}."


def test_03_numpy_excluded_version_is_real_line():
    v = _version("numpy")
    assert v >= Version("1.26"), f"numpy: exclude a release from the 1.26.x or 2.x line, got {v}."


def test_04_pandas_allows_python_314_wheels():
    v = _version("pandas")
    assert v >= Version("2.3.3"), f"pandas: the upper bound must be 2.3.3 or newer (Python 3.14 wheels), got {v}."


def test_05_rich_lower_bound():
    v = _version("rich")
    assert Version("13") <= v < Version("15"), f"rich: aim for the 13.x line, got {v}."


def test_06_click_below_next_major():
    v = _version("click")
    assert Version("8.1") < v <= Version("9"), f"click: stay on 8.x, e.g. \"<9\", got {v}."


def test_07_pyyaml_6_line():
    v = _version("PyYAML")
    assert v.release[:2] == (6, 0), f"PyYAML: aim for the 6.0.x line, got {v}."


def test_08_jinja2_3_1_patch_releases_only():
    spec = single("Jinja2")
    v = Version(spec.version)
    assert len(v.release) == 3, f"Jinja2: write three version segments, e.g. \"~=3.1.0\", got {str(spec)!r}."
    assert v.release[:2] == (3, 1), f"Jinja2: aim for the 3.1 line, e.g. \"~=3.1.0\", got {str(spec)!r}."
    assert not spec.contains("3.2.0"), f"Jinja2: 3.2 must be excluded by {str(spec)!r}."


def test_09_python_dateutil_2_line():
    spec = single("python-dateutil")
    assert len(Version(spec.version).release) == 2, (
        f"python-dateutil: write two version segments, e.g. \"~=2.9\", got {str(spec)!r}."
    )
    specs = specifiers("python-dateutil")
    assert specs.contains("2.9.0.post0"), f"python-dateutil: 2.9.0.post0 must be allowed by {specs}."
    assert specs.contains("2.10"), f"python-dateutil: newer 2.x releases (e.g. 2.10) must be allowed by {specs}."
    assert not specs.contains("2.8.2"), f"python-dateutil: versions below 2.9 must be excluded by {specs}."
    assert not specs.contains("3.0"), f"python-dateutil: versions 3.0 and above must be excluded by {specs}."


def test_10_tabulate_0_9_line():
    assert single("tabulate").version == "0.9.*", "tabulate: aim for the 0.9 line, i.e. \"==0.9.*\"."


def test_11_colorama_bounds():
    specs = specifiers("colorama")
    assert specs.contains("0.4.6"), f"colorama: 0.4.6 (just_fix_windows_console()) must be allowed by {specs}."
    assert not specs.contains("0.4.5"), f"colorama: versions below 0.4.6 must be excluded by {specs}."
    assert not specs.contains("1.0"), f"colorama: versions 1.0 and above must be excluded by {specs}."
