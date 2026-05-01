from __future__ import annotations

import json
from pathlib import Path
from uuid import uuid4

from app.models import Rule, RuleCreate, RuleUpdate


DATA_DIR = Path(__file__).resolve().parent / "data"
RULES_FILE = DATA_DIR / "rules.json"
SEED_FILE = DATA_DIR / "seed_rules.json"


class RuleRepository:
    def __init__(self, data_file: Path = RULES_FILE, seed_file: Path = SEED_FILE) -> None:
        self.data_file = data_file
        self.seed_file = seed_file
        self.data_file.parent.mkdir(parents=True, exist_ok=True)
        if not self.data_file.exists():
            seed_payload = self.seed_file.read_text(encoding="utf-8")
            self.data_file.write_text(seed_payload, encoding="utf-8")

    def list_rules(self) -> list[Rule]:
        payload = json.loads(self.data_file.read_text(encoding="utf-8"))
        rules = [Rule.model_validate(item) for item in payload]
        return sorted(rules, key=lambda item: (-item.priority, item.name.lower()))

    def get_rule(self, rule_id: str) -> Rule | None:
        for rule in self.list_rules():
            if rule.id == rule_id:
                return rule
        return None

    def create_rule(self, payload: RuleCreate) -> Rule:
        rules = self.list_rules()
        rule = Rule(id=str(uuid4()), **payload.model_dump())
        rules.append(rule)
        self._save_rules(rules)
        return rule

    def update_rule(self, rule_id: str, payload: RuleUpdate) -> Rule | None:
        rules = self.list_rules()
        for index, current_rule in enumerate(rules):
            if current_rule.id == rule_id:
                updated_rule = Rule(id=rule_id, **payload.model_dump())
                rules[index] = updated_rule
                self._save_rules(rules)
                return updated_rule
        return None

    def delete_rule(self, rule_id: str) -> bool:
        rules = self.list_rules()
        remaining_rules = [rule for rule in rules if rule.id != rule_id]
        if len(remaining_rules) == len(rules):
            return False
        self._save_rules(remaining_rules)
        return True

    def _save_rules(self, rules: list[Rule]) -> None:
        serialized = [rule.model_dump(mode="json") for rule in rules]
        self.data_file.write_text(
            json.dumps(serialized, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
