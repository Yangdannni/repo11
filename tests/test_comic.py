import json
import pytest
from applications import create_app

@pytest.fixture()
def app():
    app = create_app()
    with app.app_context():
        yield app
        # other setup can go here
        # assert app.testing    
        app.testing
    
@pytest.fixture()
def client(app):
    return app.test_client()


@pytest.fixture()
def runner(app):
    return app.test_cli_runner()

from pathlib import Path

# get the resources folder in the tests folder
resources = Path(__file__).parent / "static"
 
def test_get_favicon(client):
    response = client.get('/static/favicon.ico')
    assert response.status_code == 200
    

def test_get_index(client):
    response = client.get('/comics',follow_redirects=True)
    assert response.status_code == 200