"""Mission 1 : le classement des stations les plus vides ou les plus pleines."""

import polars as pl
from rich.table import Table


def classement(df: pl.DataFrame, nombre: int = 10, pleines: bool = False) -> pl.DataFrame:
    """Les `nombre` stations en service les plus vides (ou les plus pleines si pleines=True)."""
    return (
        df.filter(pl.col("en_fonctionnement"))
        .sort(["taux_remplissage", "velos_disponibles"], descending=pleines)
        .head(nombre)
    )


def resume_meteo(df: pl.DataFrame) -> str:
    """Une phrase qui décrit la météo présente dans le tableau fusionné."""
    meteo = df.row(0, named=True)
    heure = meteo["heure_meteo"].astimezone().strftime("%d/%m à %Hh%M")
    return (
        f"Météo le {heure} : {meteo['temperature_c']} °C, humidité {meteo['humidite_pct']} %, "
        f"vent {meteo['vent_kmh']} km/h, pluie {meteo['pluie_mm']} mm"
    )


def construire_tableau(df: pl.DataFrame, titre: str, legende: str) -> Table:
    """Le tableau Rich affiché dans le terminal."""
    tableau = Table(title=titre, caption=legende)
    tableau.add_column("#", justify="right")
    tableau.add_column("Station")
    tableau.add_column("Commune")
    tableau.add_column("Vélos méca.", justify="right")
    tableau.add_column("Vélos élec.", justify="right")
    tableau.add_column("Places libres", justify="right")
    tableau.add_column("Remplissage", justify="right")

    for rang, station in enumerate(df.iter_rows(named=True), start=1):
        couleur = "red" if station["velos_disponibles"] == 0 else "green"
        tableau.add_row(
            str(rang),
            station["nom"],
            station["commune"] or "",
            str(station["velos_mecaniques"]),
            str(station["velos_electriques"]),
            str(station["places_libres"]),
            f"[{couleur}]{station['taux_remplissage']:.0%}[/{couleur}]",
        )
    return tableau
