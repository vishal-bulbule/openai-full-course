import time

RETRY, FAILOVER, STOP = "RETRY", "FAILOVER", "STOP"
BILLING_429 = {"insufficient_quota", "billing_hard_limit_reached",
               "project_spend_limit_exceeded", "organization_spend_limit_exceeded"}


def classify(err):
    # Not every error deserves another model. Decide before you fail over.
    status = getattr(err, "status_code", None)
    code = getattr(err, "code", None) or ""
    if status == 403 and code == "misalignment_policy_violation":
        return STOP      # stop this conversation, no retry, a human looks
    if status == 429:
        return STOP if code in BILLING_429 else RETRY   # billing needs a human; slow_down is transient
    if status in (400, 401, 403, 404):
        return STOP      # our request or our key is wrong: another model won't fix it
    return FAILOVER      # timeout, connection error, 5xx / server_is_overloaded


class CircuitBreaker:
    # closed = normal; open = skip this tier; half-open = let one probe through
    def __init__(self, name, fail_threshold=3, open_seconds=10):
        self.name, self.fail_threshold, self.open_seconds = name, fail_threshold, open_seconds
        self.state, self.fails, self.opened_at = "closed", 0, 0.0

    def allow(self):
        if self.state == "open" and time.monotonic() - self.opened_at >= self.open_seconds:
            self._set("half-open")
        return self.state != "open"

    def success(self):
        self.fails = 0
        if self.state != "closed":
            self._set("closed")

    def failure(self):
        self.fails += 1
        if self.state == "half-open" or self.fails >= self.fail_threshold:
            self.opened_at = time.monotonic()
            self._set("open")

    def _set(self, state):
        print(f"  [breaker] {self.name}: {self.state} -> {state}")
        self.state = state
