import pytest
import requests

BASE_URL = "https://jsonplaceholder.typicode.com/albums"


@pytest.fixture
def base_url():
    return BASE_URL

@pytest.mark.parametrize("album_id", [1, 2, 3])
def test_get_album_with_param(base_url, album_id):
    response = requests.get(f"{base_url}/{album_id}",timeout=10)
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == album_id
    assert "title" in data