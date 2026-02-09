import pandas as pd
import os

DATA_DIR = "data"

def load_games():
    """Charge la liste des jeux"""
    file_path = os.path.join(DATA_DIR, "games.csv")
    try:
        df = pd.read_csv(file_path)
        print(f"✅ {len(df)} jeux chargés")
        return df
    except FileNotFoundError:
        print(f"❌ Fichier {file_path} introuvable")
        return pd.DataFrame()
    except Exception as e:
        print(f"❌ Erreur lors du chargement des jeux : {e}")
        return pd.DataFrame()

def load_users():
    """Charge la liste des utilisateurs"""
    file_path = os.path.join(DATA_DIR, "users.csv")
    try:
        df = pd.read_csv(file_path)
        print(f"✅ {len(df)} utilisateurs chargés")
        return df
    except FileNotFoundError:
        print(f"❌ Fichier {file_path} introuvable")
        return pd.DataFrame()
    except Exception as e:
        print(f"❌ Erreur lors du chargement des utilisateurs : {e}")
        return pd.DataFrame()

def load_purchases():
    """Charge l'historique des achats avec notes"""
    file_path = os.path.join(DATA_DIR, "purchases.csv")
    try:
        df = pd.read_csv(file_path)
        print(f"✅ {len(df)} achats chargés")
        return df
    except FileNotFoundError:
        print(f"❌ Fichier {file_path} introuvable")
        return pd.DataFrame()
    except Exception as e:
        print(f"❌ Erreur lors du chargement des achats : {e}")
        return pd.DataFrame()

def load_all_data():
    """Charge toutes les données nécessaires pour le modèle"""
    print("📦 Chargement des données...")
    games = load_games()
    users = load_users()
    purchases = load_purchases()
    
    return {
        "games": games,
        "users": users,
        "purchases": purchases
    }

def get_user_purchase_history(user_id, purchases_df):
    """Retourne l'historique d'achats d'un utilisateur spécifique"""
    user_purchases = purchases_df[purchases_df["user_id"] == user_id]
    return user_purchases

# Pour tester ce module directement
if __name__ == "__main__":
    data = load_all_data()
    print("\n📊 Résumé des données chargées :")
    print(f"- Jeux : {len(data['games'])}")
    print(f"- Utilisateurs : {len(data['users'])}")
    print(f"- Achats : {len(data['purchases'])}")