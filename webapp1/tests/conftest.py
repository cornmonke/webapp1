import os
import shutil
import sys
import tempfile

_tmp = tempfile.mkdtemp(prefix="webapp1-tests-")
os.environ["DATABASE_URL"] = "sqlite:///" + os.path.join(_tmp, "test.db").replace("\\", "/")
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pytest

import web2


@pytest.fixture(autouse=True)
def fresh_db():
    web2.app.config["TESTING"] = True
    with web2.app.app_context():
        web2.db.drop_all()
        web2.init_db()
    yield


@pytest.fixture
def client():
    return web2.app.test_client()


def pytest_sessionfinish(session, exitstatus):
    shutil.rmtree(_tmp, ignore_errors=True)
