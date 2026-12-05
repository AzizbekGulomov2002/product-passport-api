from config.slack import notify_slack


class Slack500Middleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        if response.status_code >= 500:
            notify_slack(
                f"[DPP] HTTP {response.status_code} {request.method} {request.path}"
            )
        return response

    def process_exception(self, request, exception):
        notify_slack(f"[DPP] 500 {request.method} {request.path}: {exception}")
        return None
