from abc import ABC, abstractmethod

from app.support.errors import DomainError
from app.support.types import CheckResult, checked, choice


class CardUsageRule(ABC):
    @abstractmethod
    def check(self, entity, context):
        raise NotImplementedError


class AllowedCardTypeRule(CardUsageRule):
    def __init__(self, values):
        self._values = frozenset(values)

        for value in self._values:
            choice(value, ("STANDARD", "VIRTUAL"), "INVALID_CONFIG")

    def check(self, entity, context):
        if entity.card_type not in self._values:
            return CheckResult(False, "CARD_TYPE_DENIED")

        return CheckResult(True)


class OnlineUsageRule(CardUsageRule):
    def __init__(self):
        self._channel = "ONLINE"

    def check(self, entity, context):
        if context.channel == self._channel and not entity.online_enabled:
            return CheckResult(False, "CARD_ONLINE_DISABLED")

        return CheckResult(True)


class ContactlessUsageRule(CardUsageRule):
    def check(self, entity, context):
        if context.contactless and not entity.contactless_enabled:
            return CheckResult(False, "CONTACTLESS_DISABLED")

        return CheckResult(True)


class UsageRuleGroup(CardUsageRule):
    def __init__(self, rules):
        self._rules = tuple(rules)

        for rule in self._rules:
            if not isinstance(rule, CardUsageRule):
                raise DomainError("INVALID_CONFIG")

    def check(self, entity, context):
        for rule in self._rules:
            result = checked(rule.check(entity, context))

            if not result.allowed:
                return result

        return CheckResult(True)


class ExpiryBufferRule(CardUsageRule):
    def __init__(self, minimum_days):
        if type(minimum_days) is not int or minimum_days < 0:
            raise DomainError("INVALID_CONFIG")

        self._minimum_days = minimum_days

    def check(self, entity, context):
        remaining_days = (entity.expiration_date - context.as_of).days

        if remaining_days < self._minimum_days:
            return CheckResult(False, "CARD_EXPIRING_SOON")

        return CheckResult(True)
