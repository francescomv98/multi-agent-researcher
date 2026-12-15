from datetime import datetime
from src.utils.report_writer import ReportWriter, report_path_for, slugify, strip_code_fence

WHEN = datetime(2026, 1, 2, 3, 4, 5)


def test_slugify():
    assert slugify("Renewable energy in Italy!") == "renewable-energy-in-italy"
    assert slugify("   ") == "report"
    assert len(slugify("a" * 200)) == 50


def test_slugify_keeps_accented_letters():
    assert slugify("Energia rinnovabile in città") == "energia-rinnovabile-in-citta"
    assert slugify("Perché l'IA è così veloce") == "perche-l-ia-e-cosi-veloce"


def test_report_path_is_unique_per_run(tmp_path):
    path = report_path_for("AI agents", WHEN, reports_dir=tmp_path)
    assert path.name == "20260102_030405_ai-agents.md"


def test_report_path_does_not_overwrite_existing_report(tmp_path):
    report_path_for("AI agents", WHEN, reports_dir=tmp_path).write_text("first")
    second = report_path_for("AI agents", WHEN, reports_dir=tmp_path)
    assert second.name == "20260102_030405_ai-agents_2.md"
    second.write_text("second")
    assert report_path_for("AI agents", WHEN, reports_dir=tmp_path).name == "20260102_030405_ai-agents_3.md"


def test_writer_creates_folders(tmp_path):
    target = tmp_path / "nested" / "report.md"
    ReportWriter(target).save("# Hello")
    assert target.read_text(encoding="utf-8") == "# Hello"


def test_strip_code_fence():
    assert strip_code_fence("```markdown\n# Title\n\nText\n```") == "# Title\n\nText"
    assert strip_code_fence("  ```md\n# Title\n```  \n") == "# Title"
    assert strip_code_fence("```\n# Title\n```") == "# Title"


def test_strip_code_fence_leaves_normal_reports_alone():
    report = "# Title\n\n```python\nprint('hi')\n```\n\nEnd"
    assert strip_code_fence(report) == report
    assert strip_code_fence("") == ""
