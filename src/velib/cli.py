"""Interface en ligne de commande (Typer) : la commande `velib top`."""

from typing import Annotated

import httpx
import typer
from pydantic import ValidationError
from rich.console import Console

from velib.api import recuperer_meteo, recuperer_velib
from velib.config import charger_settings
from velib.fusion import fusionner
from velib.meteo_df import MeteoDataFrame
from velib.stockage import sauvegarder_json, sauvegarder_parquet
from velib.top import classement, construire_tableau, resume_meteo
from velib.velib_df import VelibDataFrame

app = typer.Typer(help="Outil Vélib : stations et météo à Paris.", no_args_is_help=True)
console = Console()


@app.callback()
def principal() -> None:
    """Outil Vélib : stations et météo à Paris."""


@app.command("top")
def commande_top(
    nombre: Annotated[int, typer.Option("--nombre", "-n", min=1, help="Nombre de stations à afficher.")] = 10,
    pleines: Annotated[bool, typer.Option("--pleines", help="Afficher les plus pleines au lieu des plus vides.")] = False,
) -> None:
    """Affiche les stations Vélib les plus vides (ou les plus pleines) avec la météo du moment."""
    try:
        settings = charger_settings()
    except ValidationError:
        console.print("[red]Configuration incomplète : copiez configs/.env.example en configs/.env et remplissez-le.[/red]")
        raise typer.Exit(code=1)

    # 1. Récupération des deux API en JSON
    try:
        json_velib = recuperer_velib(settings)
        json_meteo = recuperer_meteo(settings)
    except (httpx.HTTPError, ValueError) as erreur:
        console.print(f"[red]Échec de la récupération des données : {erreur}[/red]")
        raise typer.Exit(code=1)
    sauvegarder_json(json_velib, settings.data_dir, "velib")
    sauvegarder_json(json_meteo, settings.data_dir, "meteo")

    # 2. Validation + nettoyage (une classe par API)
    velib = VelibDataFrame(json_velib)
    meteo = MeteoDataFrame(json_meteo)
    console.print(
        f"Vélib : [green]{len(velib.stations)} stations valides[/green], [yellow]{len(velib.rejets)} rejetées[/yellow] | "
        f"Météo : [green]{len(meteo.observations)} observation(s) valide(s)[/green], "
        f"[yellow]{len(meteo.rejets)} rejetée(s)[/yellow]"
    )
    if not velib.stations or not meteo.observations:
        console.print("[red]Pas assez de données valides pour continuer.[/red]")
        raise typer.Exit(code=1)

    # 3. Fusion et sauvegarde Parquet
    df = fusionner(velib.nettoyer(), meteo.nettoyer())
    chemin = sauvegarder_parquet(df, settings.data_dir, "velib_meteo")
    console.print(f"Données fusionnées enregistrées dans {chemin}")

    # 4. Mission 1 : le classement
    titre = f"Les {nombre} stations les plus {'pleines' if pleines else 'vides'}"
    console.print(construire_tableau(classement(df, nombre, pleines), titre, resume_meteo(df)))
