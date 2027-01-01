# Prépare l'environnement de test : connecte l'application à une base
# dédiée et fournit un client HTTP pour tester l'API.
import os

import pytest
from dotenv import load_dotenv
from fastapi.testclient import TestClient

# Charge .env, puis remplace la base normale par la base de test.
load_dotenv()
os.environ["DATABASE_URL"] = os.environ["TEST_DATABASE_URL"]


# Une fixture prépare une ressource nécessaire aux tests.
@pytest.fixture
def client():
    # Imports placés ici pour qu'ils s'exécutent après le changement de base.
    from app.database import Base, engine
    from app.main import app

    # Supprime les anciennes tables. L'application les recrée en démarrant.
    Base.metadata.drop_all(engine)
    with TestClient(app) as test_client:
        yield test_client