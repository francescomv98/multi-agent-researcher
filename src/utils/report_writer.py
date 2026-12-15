import re
import unicodedata
from datetime import datetime
from pathlib import Path
from typing import Optional, Union
from src.paths import REPORTS_DIR

_CODE_FENCE = re.compile(r"^```(?:markdown|md)?[ \t]*\n(.*?)\n?```$", re.DOTALL | re.IGNORECASE)


def slugify(text: str, max_length: int = 50) -> str:
    # Turn accented letters into plain ones (città -> citta) instead of dropping them
    ascii_text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode("ascii")
    slug = re.sub(r"[^a-z0-9]+", "-", ascii_text.lower()).strip("-")
    return slug[:max_length].rstrip("-") or "report"


def report_path_for(
    topic: str,
    when: Optional[datetime] = None,
    reports_dir: Path = REPORTS_DIR
) -> Path:
    when = when or datetime.now()
    stem = f"{when:%Y%m%d_%H%M%S}_{slugify(topic)}"
    path = reports_dir / f"{stem}.md"
    counter = 2
    while path.exists():
        path = reports_dir / f"{stem}_{counter}.md"
        counter += 1
    return path


def strip_code_fence(text: str) -> str:
    """Remove a ```markdown fence the LLM sometimes wraps the whole report in."""
    text = text.strip()
    match = _CODE_FENCE.match(text)
    return match.group(1).strip() if match else text


class ReportWriter:

    def __init__(self, output_path: Union[str, Path]):
        self.output_path = Path(output_path)

    def save(self, content: str) -> Path:
        self.output_path.parent.mkdir(parents=True, exist_ok=True)
        self.output_path.write_text(content, encoding="utf-8")
        return self.output_path
