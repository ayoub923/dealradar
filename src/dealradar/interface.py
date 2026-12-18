"""Interface web de dealradar, faite avec Streamlit.

Cette page ne calcule rien : elle affiche le résultat de
:func:`dealradar.analyse.analyser`, comme la commande ``dealradar analyse``.

Pour l'ouvrir :

.. code-block:: bash

   dealradar interface
"""

from datetime import date

import altair as alt
import pandas as pd
import streamlit as st

from dealradar.analyse import Analyse, analyser, euros
from dealradar.donnees import charger_annonces
from dealradar.frais import TARIFS_REGIONS

BLEU = "#2a78d6"
ORANGE = "#eb6834"

# Couleur du bandeau et emoji de chaque verdict. Un commentaire et pas une
# docstring : Streamlit afficherait le texte sur la page.
VERDICTS = {
    "EXCELLENTE AFFAIRE": (st.success, "🤩"),
    "BONNE AFFAIRE": (st.success, "👍"),
    "PRIX CORRECT": (st.info, "👌"),
    "TROP CHER": (st.error, "💸"),
    "OFFRE SUSPECTE": (st.warning, "🕵️"),
}


def formulaire(annonces: pd.DataFrame) -> dict:
    """Affiche le formulaire dans la barre de gauche.

    Args:
        annonces: Annonces d'exemple, pour proposer les voitures connues.

    Returns:
        Les informations saisies, prêtes pour ``analyser``.
    """
    with st.sidebar:
        st.header("L'annonce")
        marques = sorted(annonces["marque"].unique())
        marque = st.selectbox("Marque", marques, index=marques.index("Peugeot"))

        # Les choix suivants dépendent de la voiture choisie juste au-dessus.
        de_la_marque = annonces[annonces["marque"] == marque]
        modele = st.selectbox("Modèle", sorted(de_la_marque["modele"].unique()))
        du_modele = de_la_marque[de_la_marque["modele"] == modele]
        carburants = sorted(du_modele["carburant"].unique(), reverse=True)
        carburant = st.selectbox("Carburant", carburants)

        annee = st.number_input("Année", 2000, date.today().year, 2019)
        km = st.number_input("Kilométrage", 0, 500_000, 80_000, step=5_000)
        prix = st.number_input("Prix demandé (€)", 500, 200_000, 9_500, step=500)

        st.header("L'acheteur")
        region = st.selectbox("Région", sorted(TARIFS_REGIONS), index=2)
        cv = st.number_input("Chevaux fiscaux (case P.6)", 1, 50, 5)

    return {
        "marque": marque,
        "modele": modele,
        "annee": annee,
        "km": km,
        "carburant": carburant,
        "prix": prix,
        "region": region,
        "cv": cv,
    }


def graphique_marche(annonces: pd.DataFrame, choix: dict) -> alt.LayerChart:
    """Place la voiture parmi les annonces du même modèle.

    Args:
        annonces: Annonces d'exemple.
        choix: Informations saisies dans le formulaire.

    Returns:
        Un nuage de points : prix selon le kilométrage.
    """
    memes = annonces[
        (annonces["marque"] == choix["marque"])
        & (annonces["modele"] == choix["modele"])
        & (annonces["carburant"] == choix["carburant"])
    ]
    points = memes[["km", "prix", "annee"]].assign(type="Annonces simulées")
    voiture = pd.DataFrame([{c: choix[c] for c in ("km", "prix", "annee")}])
    voiture["type"] = "Votre annonce"

    couleurs = alt.Scale(domain=["Annonces simulées", "Votre annonce"], range=[BLEU, ORANGE])
    # Altair écrit 20,000 : on remplace la virgule par un espace.
    axe = alt.Axis(labelExpr="replace(datum.label, ',', ' ')")
    base = alt.Chart().encode(
        x=alt.X("km:Q", title="Kilométrage", axis=axe),
        y=alt.Y("prix:Q", title="Prix (€)", axis=axe),
        color=alt.Color("type:N", scale=couleurs, legend=alt.Legend(title=None, orient="top")),
        tooltip=[
            alt.Tooltip("type:N", title="Type"),
            alt.Tooltip("annee:Q", title="Année"),
            alt.Tooltip("km:Q", title="Km"),
            alt.Tooltip("prix:Q", title="Prix (€)"),
        ],
    )
    return alt.layer(
        base.mark_circle(size=60, opacity=0.45).properties(data=points),
        base.mark_point(size=260, filled=True, shape="diamond", opacity=1).properties(data=voiture),
    ).properties(height=360)


def afficher(resultat: Analyse, annonces: pd.DataFrame, choix: dict) -> None:
    """Affiche le verdict, les chiffres clés et les détails.

    Args:
        resultat: Résultat de l'analyse.
        annonces: Annonces d'exemple, pour le graphique.
        choix: Informations saisies dans le formulaire.
    """
    st.subheader(resultat.voiture)

    bandeau, emoji = VERDICTS[resultat.affaire.verdict]
    ecart = abs(resultat.affaire.ecart)
    sens = "moins" if resultat.affaire.ecart < 0 else "plus"
    ecart_texte = f"{ecart:.1f}".replace(".", ",")
    bandeau(
        f"**{resultat.affaire.verdict}** : {ecart_texte} % {sens} cher que le juste prix",
        icon=emoji,
    )

    prix, demande, critair, total = st.columns(4)
    prix.metric("Juste prix estimé", euros(resultat.juste_prix))
    demande.metric("Prix demandé", euros(resultat.prix_demande))
    critair.metric("Crit'Air", "Non classé" if resultat.vignette is None else resultat.vignette)
    total.metric("Coût réel sur 5 ans", euros(resultat.cout.total))

    marche, cout, defauts = st.tabs(["Prix du marché", "Coût sur 5 ans", "À vérifier"])

    with marche:
        st.altair_chart(graphique_marche(annonces, choix), width="stretch")

    with cout:
        detail = {
            "Achat": resultat.cout.achat,
            "Carte grise": resultat.cout.carte_grise,
            "Carburant ou électricité": resultat.cout.energie,
            "Entretien": resultat.cout.entretien,
            "Revente estimée": -resultat.cout.revente,
            "Total": resultat.cout.total,
        }
        st.table(
            pd.DataFrame({"Montant": [euros(m) for m in detail.values()]}, index=list(detail))
        )
        st.caption("L'assurance et les réparations imprévues ne sont pas comptées.")

    with defauts:
        if not resultat.defauts:
            st.write("Aucun défaut dans notre base. Faites quand même contrôler la voiture.")
        for defaut in resultat.defauts:
            titre = defaut.titre[0].upper() + defaut.titre[1:]
            st.markdown(f"**{titre}** (environ {euros(defaut.cout)})")
            st.write(defaut.conseil)
            st.markdown(f"[Voir la source]({defaut.source})")


def main() -> None:
    """Construit la page."""
    st.set_page_config(page_title="dealradar", page_icon="🚗", layout="wide")
    st.title("🚗 dealradar")
    st.write("Cette voiture d'occasion est-elle une bonne affaire ?")

    annonces = charger_annonces()
    choix = formulaire(annonces)
    try:
        resultat = analyser(**choix)
    except ValueError as erreur:
        st.error(str(erreur))
        return

    afficher(resultat, annonces, choix)
    st.caption(
        "Les prix sont estimés à partir d'annonces simulées : ce sont des ordres de "
        "grandeur, qui ne remplacent pas un contrôle du véhicule."
    )


if __name__ == "__main__":
    main()