import pytest
import requests

URL = "https://jsonplaceholder.typicode.com/photos"

BASE_DATA = [
    1,2,3
]

@pytest.mark.parametrize("id",BASE_DATA)
def test_get(id):
    response = requests.get(f"{URL}/{id}",timeout=10)
    assert response.status_code == 200
    data = response.json()
    print("data",data)
    assert data["id"] == id
    assert "albumId" in data
    assert "title" in data
    assert "url" in data
    assert "thumbnailUrl" in data

