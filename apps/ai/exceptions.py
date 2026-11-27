"""Errors shared by the AI client and services (no HTTP framework here)."""


class AIError(Exception):
    def __init__(self, code: str, message_fa: str, *, status: int = 502):
        super().__init__(message_fa)
        self.code = code
        self.message_fa = message_fa
        self.status = status


class AIUnavailable(AIError):
    def __init__(self, message_fa="اتصال هوش مصنوعی در تنظیمات کامل نشده است."):
        super().__init__("ai_unavailable", message_fa, status=503)


class AIQuotaExceeded(AIError):
    def __init__(self, message_fa="سهمیهٔ امروز هوش مصنوعی تمام شد؛ فردا دوباره تلاش کن."):
        super().__init__("ai_quota_exceeded", message_fa, status=429)
