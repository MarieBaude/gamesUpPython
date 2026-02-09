import pandas as pd
import numpy as np
from sklearn.metrics.pairwise import cosine_similarity
from data_loader import load_all_data
import pickle
import os

class KNNRecommendationModel:
    """
    Modèle de recommandation basé sur KNN (K-Nearest Neighbors)
    Approche: User-based collaborative filtering
    """
    
    def __init__(self, k=5):
        """
        Args:
            k: Nombre de voisins à considérer (par défaut 5)
        """
        self.k = k
        self.user_item_matrix = None  # Matrice utilisateurs x jeux
        self.games_df = None
        self.users_df = None
        self.purchases_df = None
        self.similarity_matrix = None  # Matrice de similarité entre utilisateurs
        self.is_trained = False
        
    def train(self):
        """
        Entraîne le modèle KNN sur les données disponibles
        """
        print("🎓 Début de l'entraînement du modèle KNN...")
        
        try:
            # 1. Charger les données
            data = load_all_data()
            self.games_df = data['games']
            self.users_df = data['users']
            self.purchases_df = data['purchases']
            
            if self.purchases_df.empty:
                print("❌ Pas de données d'achat disponibles")
                return False
            
            # 2. Créer la matrice utilisateur-jeu (user-item matrix)
            # Lignes = utilisateurs, Colonnes = jeux, Valeurs = notes
            self.user_item_matrix = self.purchases_df.pivot_table(
                index='user_id',
                columns='game_id',
                values='rating',
                fill_value=0  # Si un utilisateur n'a pas noté un jeu, on met 0
            )
            
            print(f"📊 Matrice créée : {self.user_item_matrix.shape[0]} utilisateurs x {self.user_item_matrix.shape[1]} jeux")
            
            # 3. Calculer la similarité entre utilisateurs (cosine similarity)
            # Plus deux utilisateurs ont noté les mêmes jeux de manière similaire, plus ils sont "proches"
            self.similarity_matrix = cosine_similarity(self.user_item_matrix)
            
            # Convertir en DataFrame pour faciliter l'accès
            self.similarity_matrix = pd.DataFrame(
                self.similarity_matrix,
                index=self.user_item_matrix.index,
                columns=self.user_item_matrix.index
            )
            
            self.is_trained = True
            print("✅ Modèle entraîné avec succès !")
            return True
            
        except Exception as e:
            print(f"❌ Erreur lors de l'entraînement : {e}")
            import traceback
            traceback.print_exc()
            return False
    
    def get_recommendations(self, user_id, n_recommendations=5):
        """
        Génère des recommandations pour un utilisateur
        
        Args:
            user_id: ID de l'utilisateur
            n_recommendations: Nombre de jeux à recommander
            
        Returns:
            Liste de dictionnaires contenant game_id, game_name et score
        """
        if not self.is_trained:
            print("❌ Le modèle n'est pas entraîné. Appelez train() d'abord.")
            return []
        
        # Vérifier que l'utilisateur existe
        if user_id not in self.user_item_matrix.index:
            print(f"⚠️ Utilisateur {user_id} inconnu")
            return self._get_popular_games(n_recommendations)
        
        # 1. Trouver les K utilisateurs les plus similaires
        user_similarities = self.similarity_matrix[user_id].sort_values(ascending=False)
        
        # Exclure l'utilisateur lui-même et prendre les K plus proches
        similar_users = user_similarities.iloc[1:self.k+1]
        
        # 2. Trouver les jeux que ces utilisateurs ont aimés (note >= 3.5)
        # mais que notre utilisateur n'a pas encore achetés
        user_games = set(self.purchases_df[self.purchases_df['user_id'] == user_id]['game_id'])
        
        recommendations_scores = {}
        
        for similar_user_id, similarity_score in similar_users.items():
            # Récupérer les jeux que cet utilisateur similaire a bien notés
            similar_user_games = self.purchases_df[
                (self.purchases_df['user_id'] == similar_user_id) & 
                (self.purchases_df['rating'] >= 3.5)
            ]
            
            for _, row in similar_user_games.iterrows():
                game_id = row['game_id']
                rating = row['rating']
                
                # Si l'utilisateur n'a pas déjà ce jeu
                if game_id not in user_games:
                    # Score = similarité × note
                    score = similarity_score * rating
                    
                    if game_id in recommendations_scores:
                        recommendations_scores[game_id] += score
                    else:
                        recommendations_scores[game_id] = score
        
        # 3. Trier par score et prendre les top N
        sorted_recommendations = sorted(
            recommendations_scores.items(), 
            key=lambda x: x[1], 
            reverse=True
        )[:n_recommendations]
        
        # 4. Formater la réponse avec les noms des jeux
        recommendations = []
        for game_id, score in sorted_recommendations:
            game_info = self.games_df[self.games_df['game_id'] == game_id]
            if not game_info.empty:
                recommendations.append({
                    "game_id": int(game_id),
                    "game_name": game_info.iloc[0]['name'],
                    "score": round(float(score), 2)
                })
        
        # Si on n'a pas assez de recommandations, compléter avec des jeux populaires
        if len(recommendations) < n_recommendations:
            popular = self._get_popular_games(n_recommendations - len(recommendations))
            recommendations.extend(popular)
        
        return recommendations
    
    def _get_popular_games(self, n=5):
        """
        Retourne les jeux les plus populaires (fallback)
        """
        popular_games = self.purchases_df.groupby('game_id').agg({
            'rating': 'mean',
            'purchase_id': 'count'
        }).rename(columns={'purchase_id': 'count'})
        
        # Trier par note moyenne puis par nombre d'achats
        popular_games = popular_games.sort_values(
            by=['rating', 'count'], 
            ascending=False
        ).head(n)
        
        recommendations = []
        for game_id in popular_games.index:
            game_info = self.games_df[self.games_df['game_id'] == game_id]
            if not game_info.empty:
                recommendations.append({
                    "game_id": int(game_id),
                    "game_name": game_info.iloc[0]['name'],
                    "score": round(float(popular_games.loc[game_id, 'rating']), 2)
                })
        
        return recommendations
    
    def save_model(self, filepath="model/knn_model.pkl"):
        """Sauvegarde le modèle entraîné"""
        if not self.is_trained:
            print("❌ Impossible de sauvegarder : le modèle n'est pas entraîné")
            return False
        
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        
        with open(filepath, 'wb') as f:
            pickle.dump(self, f)
        
        print(f"💾 Modèle sauvegardé dans {filepath}")
        return True
    
    @staticmethod
    def load_model(filepath="model/knn_model.pkl"):
        """Charge un modèle sauvegardé"""
        if not os.path.exists(filepath):
            print(f"❌ Fichier {filepath} introuvable")
            return None
        
        with open(filepath, 'rb') as f:
            model = pickle.load(f)
        
        print(f"✅ Modèle chargé depuis {filepath}")
        return model


# Pour tester ce module directement
if __name__ == "__main__":
    # Créer et entraîner le modèle
    model = KNNRecommendationModel(k=5)
    model.train()
    
    # Tester une recommandation pour l'utilisateur 1
    print("\n🎮 Recommandations pour l'utilisateur 1 :")
    recommendations = model.get_recommendations(user_id=1, n_recommendations=5)
    
    for i, rec in enumerate(recommendations, 1):
        print(f"{i}. {rec['game_name']} (score: {rec['score']})")
    
    # Sauvegarder le modèle
    model.save_model()