from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List
from recommendation import generate_recommendations, retrain_model, get_model_status
from models import UserData

app = FastAPI(
    title="API de recommandation de jeux",
    description="Système de recommandation basé sur KNN pour les jeux de société",
    version="1.0.0"
)

# Endpoint de base pour tester que l'API est en ligne
@app.get("/")
async def root():
    return {
        "message": "API de recommandation en ligne",
        "version": "1.0.0",
        "endpoints": {
            "recommendations": "/recommendations/",
            "model_status": "/model/status",
            "train": "/model/train",
            "docs": "/docs"
        }
    }

# Endpoint pour récupérer le statut du modèle
@app.get("/model/status")
async def model_status():
    """
    Retourne le statut du modèle de recommandation
    """
    try:
        status = get_model_status()
        return status
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Endpoint pour entraîner/réentraîner le modèle
@app.post("/model/train")
async def train_model():
    """
    Entraîne ou réentraîne le modèle de recommandation
    """
    try:
        success = retrain_model()
        if success:
            return {
                "message": "Modèle entraîné avec succès",
                "status": get_model_status()
            }
        else:
            raise HTTPException(
                status_code=500, 
                detail="Échec de l'entraînement du modèle"
            )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Endpoint pour envoyer les données d'utilisateur et récupérer des recommandations
@app.post("/recommendations/")
async def get_recommendations(data: UserData):
    """
    Génère des recommandations personnalisées pour un utilisateur
    
    - **user_id**: ID de l'utilisateur
    - **purchases**: Liste des achats avec notes (optionnel, utilisé pour enrichir le profil)
    """
    try:
        recommendations = generate_recommendations(data, n_recommendations=5)
        return {
            "user_id": data.user_id,
            "recommendations": recommendations
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Endpoint pour obtenir plus de recommandations
@app.post("/recommendations/{n}")
async def get_n_recommendations(n: int, data: UserData):
    """
    Génère N recommandations pour un utilisateur
    
    - **n**: Nombre de recommandations souhaitées (max 20)
    - **user_id**: ID de l'utilisateur
    """
    if n < 1 or n > 20:
        raise HTTPException(
            status_code=400, 
            detail="Le nombre de recommandations doit être entre 1 et 20"
        )
    
    try:
        recommendations = generate_recommendations(data, n_recommendations=n)
        return {
            "user_id": data.user_id,
            "count": len(recommendations),
            "recommendations": recommendations
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))