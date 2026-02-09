from models import UserData
from ml_model import KNNRecommendationModel
import os

# Variable globale pour stocker le modèle
_model = None

def get_model():
    """
    Récupère le modèle KNN (le charge ou le crée si nécessaire)
    """
    global _model
    
    model_path = "model/knn_model.pkl"
    
    # Si le modèle est déjà chargé en mémoire
    if _model is not None and _model.is_trained:
        return _model
    
    # Essayer de charger un modèle existant
    if os.path.exists(model_path):
        print("📂 Chargement du modèle existant...")
        _model = KNNRecommendationModel.load_model(model_path)
        if _model is not None:
            return _model
    
    # Sinon, créer et entraîner un nouveau modèle
    print("🎓 Création et entraînement d'un nouveau modèle...")
    _model = KNNRecommendationModel(k=5)
    success = _model.train()
    
    if success:
        _model.save_model(model_path)
        return _model
    else:
        print("❌ Impossible de créer le modèle")
        return None

def generate_recommendations(user_data: UserData, n_recommendations: int = 5):
    """
    Génère des recommandations pour un utilisateur
    
    Args:
        user_data: Données de l'utilisateur (ID et historique d'achats)
        n_recommendations: Nombre de recommandations à générer
        
    Returns:
        Liste de jeux recommandés
    """
    # Récupérer le modèle
    model = get_model()
    
    if model is None:
        # Fallback : retourner une liste vide ou des jeux par défaut
        print("⚠️ Modèle non disponible, retour de recommandations par défaut")
        return [
            {"game_id": 101, "game_name": "Pandemic", "score": 0},
            {"game_id": 102, "game_name": "Catan", "score": 0},
            {"game_id": 103, "game_name": "Ticket to Ride", "score": 0}
        ]
    
    # Générer les recommandations via le modèle KNN
    try:
        recommendations = model.get_recommendations(
            user_id=user_data.user_id,
            n_recommendations=n_recommendations
        )
        
        print(f"✅ {len(recommendations)} recommandations générées pour l'utilisateur {user_data.user_id}")
        return recommendations
        
    except Exception as e:
        print(f"❌ Erreur lors de la génération de recommandations : {e}")
        return []

def retrain_model():
    """
    Réentraîne le modèle avec les données actuelles
    """
    global _model
    
    print("🔄 Réentraînement du modèle...")
    _model = KNNRecommendationModel(k=5)
    success = _model.train()
    
    if success:
        _model.save_model("model/knn_model.pkl")
        print("✅ Modèle réentraîné et sauvegardé")
        return True
    else:
        print("❌ Échec du réentraînement")
        return False

def get_model_status():
    """
    Retourne le statut du modèle
    """
    model = get_model()
    
    if model is None:
        return {
            "is_trained": False,
            "message": "Modèle non disponible"
        }
    
    return {
        "is_trained": model.is_trained,
        "k_neighbors": model.k,
        "num_users": len(model.user_item_matrix) if model.user_item_matrix is not None else 0,
        "num_games": len(model.user_item_matrix.columns) if model.user_item_matrix is not None else 0,
        "message": "Modèle prêt"
    }


# Pour tester ce module directement
if __name__ == "__main__":
    from models import UserPurchase
    
    # Simuler des données utilisateur
    test_user = UserData(
        user_id=1,
        purchases=[
            UserPurchase(game_id=1, rating=4.5),
            UserPurchase(game_id=3, rating=5.0),
        ]
    )
    
    print("🧪 Test de génération de recommandations...")
    recommendations = generate_recommendations(test_user, n_recommendations=5)
    
    print("\n🎮 Recommandations :")
    for i, rec in enumerate(recommendations, 1):
        print(f"{i}. {rec['game_name']} (ID: {rec['game_id']}, Score: {rec.get('score', 'N/A')})")
    
    print("\n📊 Statut du modèle :")
    status = get_model_status()
    for key, value in status.items():
        print(f"  {key}: {value}")