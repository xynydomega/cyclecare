import httpx

API_BASE = "http://127.0.0.1:8000"


class ApiError(Exception):
    pass


class ApiClient:
    def __init__(self, token: str | None = None):
        self.token = token

    def set_token(self, token: str | None):
        self.token = token

    def _headers(self) -> dict:
        headers = {"Content-Type": "application/json"}
        if self.token:
            headers["Authorization"] = f"Bearer {self.token}"
        return headers

    def request(
        self,
        method: str,
        path: str,
        payload: dict | None = None,
    ) -> dict | list:
        try:
            response = httpx.request(
                method,
                f"{API_BASE}{path}",
                json=payload,
                headers=self._headers(),
                timeout=30.0,
            )
        except httpx.HTTPError:
            raise ApiError(
                "Could not reach the CycleCare backend. "
                "Start it with: uvicorn backend.main:app --port 8000"
            )

        if response.status_code == 204:
            return {}

        try:
            data = response.json()
        except ValueError:
            data = {}

        if response.status_code >= 400:
            detail = data.get("detail", "Request failed.")
            if isinstance(detail, list):
                detail = "; ".join(
                    str(item.get("msg", item)) if isinstance(item, dict) else str(item)
                    for item in detail
                )
            raise ApiError(str(detail))

        return data

    def get(self, path: str):
        return self.request("GET", path)

    def post(self, path: str, payload: dict | None = None):
        return self.request("POST", path, payload)

    def patch(self, path: str, payload: dict | None = None):
        return self.request("PATCH", path, payload)

    def delete(self, path: str):
        return self.request("DELETE", path)


api = ApiClient()
