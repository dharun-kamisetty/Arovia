import pytest

@pytest.fixture(autouse=True)
def mock_db(monkeypatch):
    def mock_init_db():
        pass
    def mock_close_db():
        pass
    monkeypatch.setattr("app.database.init_db", mock_init_db)
    monkeypatch.setattr("app.database.close_db", mock_close_db)
