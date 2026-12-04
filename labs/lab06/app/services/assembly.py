from app.services.card_service import CardService
from app.support.types import Repository
from app.domain.usage import (
    AllowedCardTypeRule,
    OnlineUsageRule,
    ContactlessUsageRule,
    UsageRuleGroup,
)


def build_service(repository=None, rules=None):
    if repository is None:
        repository = Repository("card_id")

    if rules is None:
        standard_rules = [
            AllowedCardTypeRule({"STANDARD"}),
            OnlineUsageRule(),
            ContactlessUsageRule(),
        ]
        rules = [UsageRuleGroup(standard_rules)]

    return CardService(repository, rules)
