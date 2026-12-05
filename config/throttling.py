from rest_framework.throttling import AnonRateThrottle

from config.slack import notify_slack


class AnonAlertThrottle(AnonRateThrottle):
    scope = "anon"

    def allow_request(self, request, view):
        allowed = super().allow_request(request, view)
        if not allowed:
            notify_slack(
                f"[DPP] Anon throttle: {request.method} {request.path} ip={self.get_ident(request)}"
            )
        return allowed
