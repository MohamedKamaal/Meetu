import requests
from loguru import logger


def send_request(
    *,
    method,
    url,
    data=None,
    headers=None,
    params=None,
    json=None,
    timeout=300,
    namespace="resources",
):
    try:
        response = requests.request(
            method=method,
            url=url,
            data=data,
            headers=headers,
            params=params,
            json=json,
            timeout=timeout,
        )
        response.raise_for_status()
        logger.info(f"{namespace} is {response.json()}")
        return response.json()
    except requests.RequestException:
        raise
