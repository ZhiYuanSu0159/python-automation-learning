import pytest
import requests

BASE_DATA = [
    1,
    2,
    3
]

url = "https://jsonplaceholder.typicode.com/comments"

@pytest.mark.parametrize("id", BASE_DATA)
def test_get(id):
    response = requests.get(f"{url}/{id}", timeout=10)
    data = response.json()
    assert response.status_code == 200
    assert data["id"] == id,f"期望 id={id}, 实际 id={data.get('id')}"
    assert "postId" in data, f"postID"
    assert "name" in data, f"name"
    assert "email" in data, f"email"
    assert "body" in data , f"body"