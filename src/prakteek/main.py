from pathlib import Path

from prakteek.frontmatter_reader import FrontMatterReader
from prakteek.prakteek_rule_executor import PrakteekRuleExecutor
from prakteek.prakteek_rule_finder import PrakteekRuleDiskFinder
from prakteek.util.log import Log

log = Log(__name__)


if __name__ == "__main__":
    prakteek_rule_finder = PrakteekRuleDiskFinder(frontmatter_reader=FrontMatterReader())
    prakteek_rule_executor = PrakteekRuleExecutor(prakteek_rule_finder=prakteek_rule_finder)
    practices_path = Path(__file__).resolve().parents[2] / "practices"
    results = prakteek_rule_executor.execute_prakteek_rules(location=str(practices_path))
    log.info(f"{results}")
