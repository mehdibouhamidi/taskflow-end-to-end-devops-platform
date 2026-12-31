#objectif est de préparer un environnement de #test, de connecter l'application à une base #de données dédiée aux tests et de fournir un #client HTTP permettant de tester les #endpoints de l'API.

import os

import pytest
from dotenv import load_dotenv
from fastapi.testclient import TestClient

load_dotenv()
os.environ["DATABASE_URL"] = os.environ["TEST_DATABASE_URL"]


#Une fixture est une fonction qui prépare un environnement ou une ressource nécessaire à l'exécution des tests.
@pytest.fixture
def client():

#Pourquoi les imports sont-ils à l'intérieur de la fonction ?
#Cela permet de retarder leur exécution jusqu'au moment où la fixture est appelée.

    from app.database import Base, engine
    from app.main import app

    Base.metadata.drop_all(engine)
    with TestClient(app) as test_client:
        yield test_client


/*Charger le fichier .env
Récupération des variables d'environnement.
Sélectionner la base de test
DATABASE_URL pointe vers TEST_DATABASE_URL.
Importer l'application et le moteur SQLAlchemy
Récupération de Base, engine et app.
Supprimer les anciennes tables
drop_all(engine).
Créer le client de test
TestClient(app).
Exécuter les tests
Les tests utilisent le client fourni par yield.
Fermer le client
Le contexte with est terminé.*\