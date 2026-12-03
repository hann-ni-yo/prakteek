from pathlib import Path

from prakteek.frontmatter_reader import FrontMatterReader
from prakteek.prakteek_rule_executor import PrakteekRuleExecutionResult

from ..main import PrakteekCodeownersRuleExecutor


def test_execute_rule_returns_successful_result() -> None:
    rule_path = Path(__file__).resolve().parents[1] / ".prakteek/prakteek.md"
    prakteek_rule = FrontMatterReader().read_file(path=str(rule_path))

    result = PrakteekCodeownersRuleExecutor(prakteek_rule=prakteek_rule).execute_rule()

    assert prakteek_rule.name == "com.nyo.prakteek.cicd.common.codeowners"
    assert prakteek_rule.description == "A repo should have codeowners defined"
    assert result == PrakteekRuleExecutionResult(success=True, message="nope")
