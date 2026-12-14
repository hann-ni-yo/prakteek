from dataclasses import dataclass
from pathlib import Path

from prakteek import FrontmatterClient
from prakteek.prakteek_rule_executor import PrakteekRuleExecutionResult, run_prakteek_rule_executor
from prakteek.util.frontmatter_client import PrakteekRule
from prakteek.util.log import Log

log = Log(__name__)


@dataclass
class PrakteekCodeownersRuleExecutor:
    prakteek_rule: PrakteekRule

    def execute_rule(self) -> PrakteekRuleExecutionResult:
        log.info(f"Executing Prakteek rule {self.prakteek_rule}")
        return PrakteekRuleExecutionResult(success=True, message="nope")


if __name__ == "__main__":
    rule_path = str(Path(__file__).resolve().parent / ".prakteek/prakteek.md")
    prakteek_rule = FrontmatterClient().read_file(path=str(rule_path))
    run_prakteek_rule_executor(executor=PrakteekCodeownersRuleExecutor(prakteek_rule=prakteek_rule))
