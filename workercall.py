import requests

def main(epNo_list):
    response = requests.post(
        "http://127.0.0.1:8001/process",
        json={"epnos": epNo_list},
        timeout=180
    )

    return response.json()