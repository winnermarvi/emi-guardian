import requests

BASE_URL = "http://127.0.0.1:8000"


def api_request(method, endpoint, token=None, data=None):
    url = f"{BASE_URL}{endpoint}"

    headers = {}
    if token:
        headers["Authorization"] = f"Bearer {token}"

    try:
        response = requests.request(
            method=method,
            url=url,
            headers=headers,
            json=data,
            timeout=10,
        )

        if response.status_code == 204:
            return None

        response.raise_for_status()

        return response.json()

    except requests.exceptions.HTTPError:
        try:
            error = response.json().get("detail", "Request failed")
        except ValueError:
            error = "Request failed"
        raise Exception(error)

    except requests.exceptions.ConnectionError:
        raise Exception("Cannot connect to the backend. Is FastAPI running?")

    except requests.exceptions.Timeout:
        raise Exception("The request timed out.")