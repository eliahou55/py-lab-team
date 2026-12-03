# py-lab-team — Le classement Vélib (avec la météo)

Outil en ligne de commande qui :

1. récupère **deux API au format JSON** : la disponibilité des stations **Vélib** (Open Data Paris)
   et la dernière observation **Météo-France** (station Paris-Montsouris) ;
2. **valide** chaque objet reçu avec **Pydantic** (les données corrompues sont rejetées) ;
3. transforme chaque JSON en **DataFrame Polars** avec deux classes, `VelibDataFrame` et `MeteoDataFrame`,
   puis les **nettoie** (coordonnées, booléens, taux de remplissage, °C, km/h…) ;
4. **fusionne** les deux tableaux (chaque station reçoit la météo de l'heure la plus proche) ;
5. enregistre le résultat en **Parquet** et affiche la **mission 1** : les 10 stations les plus vides
   (ou les plus pleines) dans un tableau **Rich**.

## Installation

```bash
uv sync
cp configs/.env.example configs/.env
```

Puis mettez votre clé Météo-France dans `configs/.env` (`METEO_API_KEY=...`).
La clé se génère sur [portail-api.meteofrance.fr](https://portail-api.meteofrance.fr) :
API « Données d'observation » v2 → Configurer l'API → API Key → Générer token.

## Utilisation

```bash
uv run velib top                 # les 10 stations les plus vides
uv run velib top --pleines       # les 10 stations les plus pleines
uv run velib top -n 20           # les 20 stations les plus vides
```

## Tests

```bash
uv run pytest
```

## Docker

```bash
docker build -t velib .
docker run --rm --env-file configs/.env -v "$(pwd)/data:/app/data" velib
```

## Organisation du code

| Fichier | Rôle | Auteur |
|---|---|---|
| `config.py`, `api.py`, `stockage.py` | configuration `.env`, appels httpx aux 2 API, sauvegarde JSON/Parquet | eliahou55 |
| `validation.py`, `schema_velib.py`, `schema_meteo.py`, `Dockerfile` | validation Pydantic, rejet des données corrompues, image Docker | alizaGO |
| `velib_df.py`, `meteo_df.py` | les 2 classes JSON → DataFrame Polars + nettoyage | sarah-ber |
| `fusion.py`, `top.py`, `cli.py` | fusion Vélib + météo, mission 1 `top`, commande Typer | pegPstb |

Les données produites vont dans `data/` : `raw/` (JSON bruts des API) et `clean/` (Parquet fusionné).
