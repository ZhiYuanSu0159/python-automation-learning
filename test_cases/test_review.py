import pytest
import requests

# BASE_DATA = {1,2,3}
BASE_DATA = [1,2,3]
URL = "https://jsonplaceholder.typicode.com/todos"

@pytest.mark.parametrize("id",BASE_DATA)
def test_get_todo(id):
    # response = requests.get(URL + "/" + id)
    response = requests.get(f"{URL}/{id}" ,timeout=10)
    assert response.status_code == 200
    # assert response.json()["id"] == id
    data = response.json()
    assert data["id"] == id
    assert "title" in data
    assert "completed" in data