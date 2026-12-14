import json
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Protocol

from prakteek.prakteek_rule_finder import PrakteekRuleFinder
from prakteek.util.frontmatter_client import PrakteekRule
from prakteek.util.log import Log

log = Log(__name__)


@dataclass
class PrakteekRuleExecutionResult:
    success: bool
    message: str | None


@dataclass(frozen=True, kw_only=True)
class PrakteekRuleExecutionResultParser:
    @staticmethod
    def to_json(result: PrakteekRuleExecutionResult) -> str:
        return json.dumps({"success": result.success, "message": result.message})

    @staticmethod
    def from_json(value: str) -> PrakteekRuleExecutionResult:
        return PrakteekRuleExecutionResult(**json.loads(value))


class PrakteekRuleExecutionStrategy(Protocol):
    prakteek_rule: PrakteekRule

    def execute_rule(self) -> PrakteekRuleExecutionResult: ...


@dataclass(kw_only=True)
class PrakteekRuleDiskExecutor:
    prakteek_rule: PrakteekRule
    rule_path: Path
    working_directory: Path = field(init=False)
    python_executable: Path = field(init=False)

    def __post_init__(self) -> None:
        self.working_directory = self.rule_path.parent
        self.python_executable = self.working_directory / ".venv/bin/python"

    def execute_rule(self) -> PrakteekRuleExecutionResult:
        try:
            process = subprocess.run(
                [str(self.python_executable), str(self.rule_path)],
                cwd=self.working_directory,
                capture_output=True,
                check=False,
                text=True,
            )
        except OSError as error:
            message = str(error)
            log.error(message)
            return PrakteekRuleExecutionResult(success=False, message=message)

        if process.stderr:
            sys.stderr.write(process.stderr)
            sys.stderr.flush()

        if process.returncode != 0:
            if process.stdout:
                sys.stdout.write(process.stdout)
                sys.stdout.flush()
            message = process.stderr.strip() or f"Executor for {self.prakteek_rule.name} exited with status {process.returncode}"
            log.error(message)
            return PrakteekRuleExecutionResult(success=False, message=message)

        stdout_lines = process.stdout.splitlines(keepends=True)
        result_line_index = next((index for index in range(len(stdout_lines) - 1, -1, -1) if stdout_lines[index].strip()), None)
        if result_line_index is None:
            message = f"Executor for {self.prakteek_rule.name} returned invalid JSON"
            log.error(message)
            return PrakteekRuleExecutionResult(success=False, message=message)

        try:
            result = PrakteekRuleExecutionResultParser.from_json(value=stdout_lines[result_line_index].strip())
        except TypeError, ValueError:
            if process.stdout:
                sys.stdout.write(process.stdout)
                sys.stdout.flush()
            message = f"Executor for {self.prakteek_rule.name} returned invalid JSON"
            log.error(message)
            return PrakteekRuleExecutionResult(success=False, message=message)

        stdout_lines.pop(result_line_index)
        rule_stdout = "".join(stdout_lines)
        if rule_stdout:
            sys.stdout.write(rule_stdout)
            sys.stdout.flush()
        return result


@dataclass(frozen=True, kw_only=True)
class PrakteekRuleExecutor:
    prakteek_rule_finder: PrakteekRuleFinder

    def execute_prakteek_rules(self, location: str) -> list[PrakteekRuleExecutionResult]:
        rules = self.prakteek_rule_finder.find_prakteek_rules(location=location)
        return [self.execute_prakteek_rule(rule=rule) for rule in rules]

    def execute_prakteek_rule(self, rule: PrakteekRule) -> PrakteekRuleExecutionResult:
        executor = self._get_executor(rule=rule)
        if executor is None:
            message = f"No executor found for Prakteek rule {rule.name}"
            log.warning(message)
            return PrakteekRuleExecutionResult(success=False, message=message)

        try:
            return executor.execute_rule()
        except OSError as error:
            message = str(error)
            log.error(message)
            return PrakteekRuleExecutionResult(success=False, message=message)

    @staticmethod
    def _get_executor(rule: PrakteekRule) -> PrakteekRuleExecutionStrategy | None:
        metadata = rule.metadata.metadata
        rule_path = metadata.get("rule_path")
        if metadata.get("rule_type") != "disk" or not rule_path:
            return None

        executor_path = Path(rule_path).parents[1] / "main.py"
        if not executor_path.is_file():
            return None

        return PrakteekRuleDiskExecutor(prakteek_rule=rule, rule_path=executor_path)


def run_prakteek_rule_executor(executor: PrakteekRuleExecutionStrategy) -> None:
    result = executor.execute_rule()
    print(PrakteekRuleExecutionResultParser.to_json(result=result))
