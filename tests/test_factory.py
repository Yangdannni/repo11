import json
import pytest
from applications import create_app

@pytest.fixture()
def app():
    app = create_app()
    app.config.update({
        "TESTING": True
    })

    # other setup can go here
    yield app
    assert app.testing    
    
@pytest.fixture()
def client(app):
    return app.test_client()


@pytest.fixture()
def runner(app):
    return app.test_cli_runner()

from pathlib import Path

# get the resources folder in the tests folder
resources = Path(__file__).parent / "resources"
 
def test_request_example(client):
    response = client.get("/images",follow_redirects=True)
    assert response.status_code == 200
    data = json.loads(response.data)
    print(data)
    assert 'images注册成功' in data['msg']