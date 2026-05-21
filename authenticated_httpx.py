import subprocess
from urllib.parse import urlparse
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import AuthorizedSession
import httpx

DEFAULT_TIMEOUT = 600.0

def create_authenticated_client(
        remote_service_url: str,
        timeout: float = DEFAULT_TIMEOUT
    ) -> httpx.AsyncClient:

    class _IdentityTokenAuth(httpx.Auth):
        def __init__(self, remote_service_url: str):
            parsed_url = urlparse(remote_service_url)
            self.root_url = f"{parsed_url.scheme}://{parsed_url.netloc}"
            self.session = None

        def auth_flow(self, request):
            id_token = None
            try:
                id_token = subprocess.check_output(
                    ["gcloud", "auth", "print-identity-token", "-q"]
                ).decode().strip()
            except subprocess.SubprocessError:
                print("ERROR: Unable to fetch identity token.")

            if id_token:
                request.headers["Authorization"] = f"Bearer {id_token}"
            yield request

    return httpx.AsyncClient(
        auth=_IdentityTokenAuth(remote_service_url),
        follow_redirects=True,
        timeout=timeout,
    )
