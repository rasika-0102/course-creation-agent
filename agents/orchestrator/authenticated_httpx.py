import subprocess
from urllib.parse import urlparse
import httpx
import google.auth.transport.requests
import google.oauth2.id_token

try:
    from google.adk.agents.remote_a2a_agent import DEFAULT_TIMEOUT
except ImportError:
    DEFAULT_TIMEOUT = 600.0

def create_authenticated_client(remote_service_url, timeout=DEFAULT_TIMEOUT):
    class _IdentityTokenAuth(httpx.Auth):
        def __init__(self, url):
            parsed = urlparse(url)
            self.audience = f"{parsed.scheme}://{parsed.netloc}"

        def auth_flow(self, request):
            id_token = None
            try:
                auth_req = google.auth.transport.requests.Request()
                id_token = google.oauth2.id_token.fetch_id_token(auth_req, self.audience)
            except Exception:
                try:
                    id_token = subprocess.check_output(
                        ["gcloud", "auth", "print-identity-token", "-q"]
                    ).decode().strip()
                except Exception:
                    pass
            if id_token:
                request.headers["Authorization"] = f"Bearer {id_token}"
            yield request

    return httpx.AsyncClient(
        auth=_IdentityTokenAuth(remote_service_url),
        follow_redirects=True,
        timeout=timeout,
    )