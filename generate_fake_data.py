import pandas as pd
import random
import numpy as np

# Configuration
NUM_USERS = 50
NUM_GAMES = 30
NUM_PURCHASES = 200

game_names = [
    "Pandemic", "Catan", "Ticket to Ride", "Carcassonne", "Azul",
    "7 Wonders", "Splendor", "Dominion", "Terraforming Mars", "Wingspan",
    "Gloomhaven", "Spirit Island", "Brass Birmingham", "Root", "Scythe",
    "Ark Nova", "Everdell", "Cascadia", "Lost Ruins of Arnak", "Dune Imperium",
    "Marvel Champions", "Flamme Rouge", "Viticulture", "Puerto Rico", "Agricola",
    "Power Grid", "El Grande", "Tigris & Euphrates", "Ra", "Kingdomino"
]

categories = [
    "Stratégie", "Familial", "Expert", "Coopératif", "Party Game",
    "Deck Building", "Gestion", "Placement d'ouvriers", "Contrôle de territoire"
]

# 1. Générer les jeux (identique à l'original)
games_data = []
for i in range(NUM_GAMES):
    game = {
        "game_id": i + 1,
        "name": game_names[i],
        "category": random.choice(categories),
        "complexity": round(random.uniform(1.5, 4.5), 1),
        "duration_minutes": random.choice([30, 45, 60, 90, 120, 150, 180]),
        "min_players": random.choice([1, 2, 2, 2, 3]),
        "max_players": random.choice([4, 5, 6, 6, 8]),
        "year": random.randint(2010, 2024)
    }
    games_data.append(game)

df_games = pd.DataFrame(games_data)
df_games.to_csv("data/games.csv", index=False)
print(f"✅ {NUM_GAMES} jeux créés dans data/games.csv")

# 2. Générer les utilisateurs (identique à l'original)
users_data = []
first_names = ["Alice", "Bob", "Charlie", "Diana", "Emma", "Frank", "Grace", "Henry", "Iris", "Jack"]
last_names = ["Martin", "Bernard", "Dubois", "Thomas", "Robert", "Richard", "Petit", "Durand", "Leroy", "Moreau"]

for i in range(NUM_USERS):
    user = {
        "user_id": i + 1,
        "username": f"{random.choice(first_names)}{random.choice(last_names)}{i}",
        "registration_date": f"2023-{random.randint(1,12):02d}-{random.randint(1,28):02d}"
    }
    users_data.append(user)

df_users = pd.DataFrame(users_data)
df_users.to_csv("data/users.csv", index=False)
print(f"✅ {NUM_USERS} utilisateurs créés dans data/users.csv")

# 3. Générer les achats avec notes SUR 10 ✅
user_preferences = {}
for user_id in range(1, NUM_USERS + 1):
    preferred_categories = random.sample(categories, k=random.randint(1, 3))
    user_preferences[user_id] = preferred_categories

purchases_data = []
purchase_id = 1

for _ in range(NUM_PURCHASES):
    user_id = random.randint(1, NUM_USERS)
    game_id = random.randint(1, NUM_GAMES)
    
    already_purchased = any(
        p["user_id"] == user_id and p["game_id"] == game_id 
        for p in purchases_data
    )
    
    if already_purchased:
        continue
    
    game_category = df_games[df_games["game_id"] == game_id]["category"].values[0]
    
    # ✅ Notes sur 10 (était 2.0-5.0 sur 5)
    if game_category in user_preferences[user_id]:
        rating = round(random.uniform(7.0, 10.0), 1)  # jeu préféré → bonne note
    else:
        rating = round(random.uniform(3.0, 7.5), 1)   # jeu neutre → note moyenne
    
    purchase = {
        "purchase_id": purchase_id,
        "user_id": user_id,
        "game_id": game_id,
        "rating": rating,
        "purchase_date": f"2024-{random.randint(1,12):02d}-{random.randint(1,28):02d}"
    }
    purchases_data.append(purchase)
    purchase_id += 1

df_purchases = pd.DataFrame(purchases_data)
df_purchases.to_csv("data/purchases.csv", index=False)
print(f"✅ {len(purchases_data)} achats créés dans data/purchases.csv")

print("\n📊 Statistiques :")
print(f"- Nombre moyen d'achats par utilisateur : {len(purchases_data) / NUM_USERS:.1f}")
print(f"- Note moyenne : {df_purchases['rating'].mean():.2f} / 10")
print(f"- Note min : {df_purchases['rating'].min()} | max : {df_purchases['rating'].max()}")

print("\n✨ Données générées avec succès !")