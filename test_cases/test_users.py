import pytest
import requests

GetData = [
    1,
    2,
    3
]
@pytest.mark.parametrize("id", GetData)
def  test_get(id):
    # GetRequest

    url = f"https://jsonplaceholder.typicode.com/users/{id}"
    print("请求URL:", url)
    response = requests.get(url)

    data = response.json()
    assert response.status_code == 200
    assert data("id") == id ,f"ID不匹配"
    assert "name" in data
    assert "email" in data
    assert "username" in data

