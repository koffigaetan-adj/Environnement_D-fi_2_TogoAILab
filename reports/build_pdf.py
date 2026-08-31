"""Génère reports/Rapport_Defi2_Togo.pdf : rapport détaillé, DA du dashboard.

Lancement :  python reports/build_pdf.py
"""

from datetime import date
from pathlib import Path

from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm, mm
from reportlab.lib.colors import HexColor
from reportlab.platypus import (Image, PageBreak, Paragraph, SimpleDocTemplate,
                                Spacer, Table, TableStyle)

ROOT = Path(__file__).resolve().parents[1]
FIG = ROOT / "reports" / "figures"
ARMS = ROOT / "dashboard" / "assets" / "togo_armoiries.png"
SIL = FIG / "_togo_silhouette.png"
OUT = ROOT / "reports" / "Rapport_Defi2_Togo.pdf"

# --- DA (couleurs du dashboard) ----------------------------------------
VERT = HexColor("#006A4E")
VERT_FONCE = HexColor("#044E56")
TEAL = HexColor("#047592")
GRIS = HexColor("#6B7C7A")
NOIR = HexColor("#22282F")
FOND = HexColor("#F5FAF9")
ACCENTS = {
    "elec": HexColor("#E39A1F"), "menages": HexColor("#8C6239"),
    "ges": HexColor("#7A5195"), "climat": HexColor("#D64545"),
    "forets": HexColor("#2E7D46"), "reco": TEAL,
}

ss = getSampleStyleSheet()
H1 = ParagraphStyle("H1", parent=ss["Heading1"], fontName="Helvetica-Bold",
                    fontSize=17, textColor=VERT_FONCE, spaceBefore=6, spaceAfter=4)
H2 = ParagraphStyle("H2", parent=ss["Heading2"], fontName="Helvetica-Bold",
                    fontSize=12, textColor=VERT_FONCE, spaceBefore=10, spaceAfter=3)
BODY = ParagraphStyle("BODY", parent=ss["BodyText"], fontName="Helvetica",
                      fontSize=10, leading=14.5, textColor=NOIR, spaceAfter=5, alignment=TA_LEFT)
BULLET = ParagraphStyle("BULLET", parent=BODY, leftIndent=12, bulletIndent=2, spaceAfter=3)
SRC = ParagraphStyle("SRC", parent=BODY, fontSize=8, textColor=GRIS, spaceBefore=2, spaceAfter=12)
LEAD = ParagraphStyle("LEAD", parent=BODY, fontSize=9.5, textColor=HexColor("#33403F"),
                      backColor=HexColor("#FAFCFC"), borderColor=TEAL, borderWidth=0,
                      leftIndent=10, spaceBefore=2, spaceAfter=12)


def _footer(canvas, doc):
    canvas.saveState()
    canvas.setFont("Helvetica", 7.5)
    canvas.setFillColor(GRIS)
    canvas.drawString(2 * cm, 1.1 * cm, "Défi 2 · Togo AILab : Énergie, Climat & Forêts")
    canvas.drawRightString(A4[0] - 2 * cm, 1.1 * cm, f"{doc.page}")
    canvas.setStrokeColor(HexColor("#E1EDEA"))
    canvas.line(2 * cm, 1.35 * cm, A4[0] - 2 * cm, 1.35 * cm)
    canvas.restoreState()


def _cover(canvas, doc):
    canvas.saveState()
    canvas.setFillColor(VERT)
    canvas.rect(0, 0, A4[0], A4[1], fill=1, stroke=0)
    canvas.setFillColor(TEAL)
    canvas.rect(0, 0, A4[0], 6 * mm, fill=1, stroke=0)
    if SIL.exists():
        canvas.drawImage(str(SIL), A4[0] - 7.5 * cm, A4[1] - 15 * cm, width=6 * cm,
                         preserveAspectRatio=True, mask="auto")
    if ARMS.exists():
        canvas.drawImage(str(ARMS), 2 * cm, A4[1] - 9 * cm, height=6 * cm,
                         preserveAspectRatio=True, mask="auto")
    canvas.setFillColor(HexColor("#FFFFFF"))
    canvas.setFont("Helvetica-Bold", 26)
    canvas.drawString(2 * cm, A4[1] - 11.6 * cm, "Énergie, Climat & Forêts")
    canvas.drawString(2 * cm, A4[1] - 12.8 * cm, "au Togo")
    canvas.setFont("Helvetica", 13)
    canvas.setFillColor(HexColor("#D9F0EA"))
    canvas.drawString(2 * cm, A4[1] - 14.3 * cm, "Électrifier les villages sans sacrifier la forêt")
    canvas.drawString(2 * cm, A4[1] - 15.1 * cm, "Diagnostic et recommandations stratégiques")
    canvas.setFont("Helvetica", 10.5)
    canvas.drawString(2 * cm, 3.2 * cm, "Data Challenge organisé par TogoAI Lab · Défi 2")
    canvas.drawString(2 * cm, 2.5 * cm, f"Gaëtan Adjaï · {date.today():%m/%Y}")
    canvas.restoreState()


def rule(color):
    t = Table([[""]], colWidths=[16.8 * cm], rowHeights=[2])
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), color)]))
    return t


def section(story, titre, accent, contexte, constats, image, lecture, sources):
    story.append(Paragraph(titre, H1))
    story.append(rule(accent))
    story.append(Spacer(1, 6))
    story.append(Paragraph(contexte, BODY))
    for c in constats:
        story.append(Paragraph(f"<b>{c[0]}</b> {c[1]}" if isinstance(c, tuple) else c, BULLET, bulletText="•"))
    img = FIG / image
    if img.exists():
        story.append(Spacer(1, 4))
        story.append(Image(str(img), width=15.5 * cm, height=15.5 * cm * 0.6))
    story.append(Paragraph(f"<b>Lecture.</b> {lecture}", LEAD))
    story.append(Paragraph("Source : " + sources, SRC))
    story.append(PageBreak())


def build():
    doc = SimpleDocTemplate(str(OUT), pagesize=A4, leftMargin=2 * cm, rightMargin=2 * cm,
                            topMargin=2 * cm, bottomMargin=2 * cm,
                            title="Rapport Défi 2 Togo AILab", author="Gaëtan Adjaï")
    story = [PageBreak()]  # la couverture occupe la page 1 (dessinée par onFirstPage)

    # -- Résumé exécutif -------------------------------------------------
    story.append(Paragraph("Résumé exécutif", H1))
    story.append(rule(VERT))
    story.append(Spacer(1, 6))
    story.append(Paragraph(
        "Le Togo vise l'accès universel à l'électricité en 2030 tout en développant les énergies "
        "propres et en protégeant son environnement. Les données montrent un contraste net : "
        "les villes sont électrifiées, pas les campagnes ; la quasi-totalité des ménages cuisine "
        "encore au bois ou au charbon ; et la forêt recule sans interruption depuis 1990.", BODY))
    story.append(Paragraph("<b>Le fil rouge : le déficit énergétique togolais est rural et concentré "
                           "au Nord, et il se paie sur la forêt.</b>", BODY))
    kpi = [
        ["Accès électricité 2022", "57 % national · 96 % ville · 25 % village"],
        ["Personnes sans électricité", "~3,9 M, dont 96 % en milieu rural"],
        ["Ménages au bois / charbon (2017)", "89 % · cuisson propre rurale : 0,9 %"],
        ["Forêt perdue depuis 1990", "-1 550 km² (~50 km²/an) · 25 % puis 22 % du territoire"],
        ["Émissions : part de l'énergie", "6 % en masse brute, ~27 % en CO2-équivalent"],
        ["Aires protégées", "53 sites · 915 km² · réseau figé depuis ~1955"],
    ]
    t = Table(kpi, colWidths=[6 * cm, 10.8 * cm])
    t.setStyle(TableStyle([
        ("FONT", (0, 0), (-1, -1), "Helvetica", 9.5),
        ("FONT", (0, 0), (0, -1), "Helvetica-Bold", 9.5),
        ("TEXTCOLOR", (0, 0), (0, -1), VERT_FONCE),
        ("BACKGROUND", (0, 0), (-1, -1), FOND),
        ("ROWBACKGROUNDS", (0, 0), (-1, -1), [FOND, HexColor("#FFFFFF")]),
        ("LINEBELOW", (0, 0), (-1, -1), 0.4, HexColor("#E1EDEA")),
        ("TOPPADDING", (0, 0), (-1, -1), 5), ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ("LEFTPADDING", (0, 0), (-1, -1), 8),
    ]))
    story.append(Spacer(1, 6))
    story.append(t)
    story.append(PageBreak())

    # -- Méthode & données --------------------------------------------
    story.append(Paragraph("Méthode & données", H1))
    story.append(rule(VERT))
    story.append(Spacer(1, 6))
    story.append(Paragraph(
        "Six jeux de données sont mobilisés : indicateurs Banque Mondiale (accès, cuisson, "
        "renouvelables, GES, forêt, population), relevés de températures mensuelles de 10 villes "
        "(2013-2019), inventaire national des GES 2018, série de CO2 du secteur électrique "
        "(1970-2022) et cadastre des 53 forêts classées.", BODY))
    story.append(Paragraph(
        "La chaîne de traitement est reproductible : le notebook <b>01_nettoyage_export</b> est le "
        "seul producteur du dossier <b>data/processed/</b> (12 fichiers tidy). Le dashboard et ce "
        "rapport ne lisent que ces fichiers. Le fichier brut d'indicateurs contenait ~18 000 lignes "
        "strictement dupliquées, dédoublonnées à la lecture.", BODY))
    story.append(Paragraph("Limites assumées", H2))
    for lim in [
        "Fiabilité du réseau : 2 points d'enquête (2009, 2016) : aucune tendance.",
        "Climat : série de 7 ans, insuffisante pour un diagnostic climatique.",
        "Cuisson des ménages : 2 enquêtes seulement (2014, 2017).",
        "Émissions : inventaire 2018 unique, exprimé en masses de gaz.",
        "Lien bois puis déforestation : établi qualitativement, non chiffrable au km2 près.",
    ]:
        story.append(Paragraph(lim, BULLET, bulletText="•"))
    story.append(PageBreak())

    section(
        story, "1. Accès à l'électricité : une fracture rurale", ACCENTS["elec"],
        "En 2022, 57 % de la population a accès à l'électricité au niveau national. Cette moyenne "
        "masque un écart profond : 96 % en ville, 25 % dans les villages.",
        [("L'écart se creuse.", "38 points de pourcentage en 1998, 72 points en 2022 : l'électrification a d'abord servi les villes."),
         ("En effectifs.", "~3,9 M de Togolais sans électricité, dont ~3,7 M en milieu rural (96 %)."),
         ("Rythme.", "villages +0,9 pt/an, villes +2,3 pts/an. Au rythme rural, l'accès universel villageois n'arriverait que vers 2100."),
         ("Fiabilité.", "coupures ~7 puis ~5 par mois entre 2009 et 2016, mais 94 % des entreprises subissent encore des coupures."),
         ("Objectif 2030.", "il faudrait +5,4 pts/an contre +1,8 pt/an observé : une accélération x3, portée sur le rural.")],
        "02_acces_villes_villages.png",
        "les trois courbes divergent au lieu de converger : l'écart d'accès entre villes et villages "
        "n'a jamais cessé de grandir en 24 ans.",
        "Banque Mondiale (EG.ELC.ACCS.*, IC.ELC.*), population BM · objectif national d'accès universel")

    section(
        story, "2. Énergie des ménages : la dépendance au bois", ACCENTS["menages"],
        "La cuisson des ménages repose presque entièrement sur la biomasse ligneuse, et cette "
        "dépendance n'a pas bougé entre les deux enquêtes disponibles (2014 et 2017).",
        [("Bois + charbon de bois.", "90 % des ménages en 2014, 89 % en 2017. GPL 9 %, électricité 0,3 %."),
         ("Cuisson propre rurale.", "0,9 % en 2022 : le rural a un meilleur accès à l'électricité (25 %) qu'à une cuisson propre."),
         ("« Renouvelable » = bois.", "75 % de la consommation finale d'énergie est de la biomasse traditionnelle : un indicateur de dépendance, pas de transition."),
         ("Impact.", "la forêt nationale perd ~50 km2/an depuis 1990 (25 % puis 22 % du territoire)."),
         ("Ordre de grandeur.", "le prélèvement de bois-énergie des ménages ruraux se compte en 0,9 à 2,7 Mt/an.")],
        "03_menages_combustible.png",
        "entre 2014 et 2017, le bois progresse même (48 puis 52 %) et le charbon recule un peu : un "
        "transfert à l'intérieur du bois-énergie, pas une sortie.",
        "Banque Mondiale (SG.COK.*, EG.CFT.ACCS.*, EG.FEC.RNEW.ZS, AG.LND.FRST.K2)")

    section(
        story, "3. Émissions de GES : bien lire les chiffres", ACCENTS["ges"],
        "L'inventaire national 2018 exprime les émissions en masse brute de gaz, ce qui conduit à "
        "sous-estimer fortement les secteurs riches en méthane et protoxyde d'azote.",
        [("En masse brute.", "AFAT (agriculture, forêts, terres) 88 %, Énergie 6 %, Industrie 6 %, Déchets ~0 %."),
         ("En CO2-équivalent (GWP 100 ans, GIEC AR5).", "AFAT ~42 %, Industrie ~31 %, Énergie ~27 %."),
         ("Secteur électrique.", "~0,24 Mt CO2/an : faible mais en hausse avec les centrales thermiques."),
         ("Conclusion.", "présenter l'énergie comme « seulement 6 % » est une erreur de lecture ; l'inventaire gagnerait à être publié directement en CO2e.")],
        "04_secteurs_co2e.png",
        "une fois pondéré par le pouvoir réchauffant réel des gaz, l'énergie devient le troisième "
        "poste d'émissions du pays, loin d'être marginal.",
        "Inventaire GES 2018 (observationdata-xorttne) · Banque Mondiale EN.GHG.CO2.PI.* · facteurs GWP100 GIEC AR5")

    section(
        story, "4. Climat : le Nord cumule les contraintes", ACCENTS["climat"],
        "Le gradient thermique Sud puis Nord est marqué et se double d'une saisonnalité forte, avec "
        "un pic pré-mousson en février-mars.",
        [("Gradient.", "T° maximale moyenne ~32 °C sur la côte, ~35 °C dans les Savanes ; pics ~40 °C à Mango et Dapaong."),
         ("Amplitude jour/nuit.", "~7,5 °C sur la côte, 11-13 °C au Centre et au Nord (continentalité, harmattan)."),
         ("Superposition.", "les zones les plus chaudes sont les moins électrifiées et les plus dépendantes du bois."),
         ("Opportunité.", "le Nord, le plus chaud et le plus ensoleillé, offre la meilleure ressource solaire : l'offre potentielle coïncide avec le besoin (froid, chaîne du froid).")],
        "05_gradient_sud_nord.png",
        "la chaleur monte quasi continûment vers le Nord ; seule Kouma-Konda décroche, refroidie "
        "par l'altitude du plateau Danyi.",
        "Relevés mensuels 10 villes (observationdata-yvlucze), moyennes 2013-2019")

    section(
        story, "5. Aires protégées : un effort mal réparti", ACCENTS["forets"],
        "Les 53 forêts classées couvrent 915 km2, soit 7,5 % de la forêt nationale. Le réseau est "
        "concentré dans la bande centrale humide et quasi absent là où la pression est la plus forte.",
        [("Répartition.", "Plateaux 320 km2 · Centrale 256 · Kara 247 · Savanes 92 (4 sites) · Maritime 1 km2 (10 reliquats péri-urbains)."),
         ("Ancienneté.", "médiane de classement 1953 ; quasi aucune extension depuis l'indépendance."),
         ("Contexte.", "la perte nette forestière annuelle (~50 km2) équivaut à 5 % de tout ce réseau, chaque année."),
         ("Zones vulnérables.", "les Savanes (front sahélien) et le péri-urbain de la région Maritime.")],
        "pptx_carte_togo_forets.png",
        "cadrée sur le seul territoire togolais, la carte montre des grands sites au centre et un "
        "Nord clairsemé : là où la désertification menace le plus.",
        "Cadastre des forêts classées (MERF), superficies recalculées (UTM 31N)")

    # -- Recommandations ---------------------------------------------
    story.append(Paragraph("Recommandations stratégiques", H1))
    story.append(rule(TEAL))
    story.append(Spacer(1, 6))
    story.append(Paragraph(
        "Électricité, cuisson, chaleur et déforestation désignent le même territoire : les villages, "
        "surtout au Nord. Concentrer les moyens sur cette cible, c'est agir sur les quatre problèmes "
        "à la fois, avec des co-bénéfices santé et climat.", BODY))
    axes = [
        ("1. Électrifier le rural par le décentralisé",
         "Kits solaires en paiement échelonné et mini-réseaux villageois solaires, en amplifiant les "
         "dispositifs existants (CIZO, AT2ER). Le réseau national est réservé à la densification "
         "urbaine. Cible : accès rural 25 % puis 60 % ; ruraux non raccordés sous 2 M."),
        ("2. Sortir le rural du bois de cuisson",
         "Filière GPL rurale (bouteilles consignées, points de vente de proximité, subvention "
         "ciblée) et déploiement massif de foyers améliorés certifiés. Co-bénéfice santé (fumées) "
         "et climat (CH4, N2O). Cible : cuisson propre rurale 0,9 % puis 15 % ; ménages au bois < 70 %."),
        ("3. Protéger et étendre la forêt",
         "Reclasser et étendre le réseau d'aires protégées, avec une ceinture verte prioritaire dans "
         "les Savanes ; restaurer les reliquats péri-urbains de Maritime ; structurer une filière "
         "bois-énergie durable pour la demande résiduelle. Cible : perte nette forestière nulle."),
        ("4. Verrouiller un mix électrique propre",
         "Prioriser le solaire (utility-scale, dans la lignée de Blitta, et décentralisé) là où la "
         "demande de froid va croître ; normes de bâti bioclimatique ; anticiper la chaîne du froid. "
         "Cible : part solaire en forte hausse, pas de nouvelle centrale thermique de base."),
        ("5. Fiabiliser les données et le pilotage",
         "Publier l'inventaire GES en CO2-équivalent, tenir un cadastre forestier par SIG et suivi "
         "satellite, reconduire régulièrement les enquêtes ménages, pérenniser un réseau de stations "
         "climatiques. Ce tableau de bord est actualisé chaque année."),
    ]
    for t_, d_ in axes:
        story.append(Paragraph(t_, H2))
        story.append(Paragraph(d_, BODY))
    story.append(PageBreak())

    # -- Vision 2030 -----------------------------------------------
    story.append(Paragraph("Vision 2030 : simulation", H1))
    story.append(rule(TEAL))
    story.append(Spacer(1, 6))
    story.append(Paragraph(
        "Un modèle illustratif (page « Simulation 2030 » du dashboard, notebook 08) part des "
        "tendances observées et y ajoute un effort réglable. Au fil de l'eau, les villages "
        "plafonneraient à ~32 % d'accès électrique et ~1 % de cuisson propre en 2030 ; avec un "
        "effort soutenu (kits solaires, GPL rural, foyers améliorés), les cibles de 60 % et 15 % "
        "deviennent atteignables. Éviter 60 à 70 % du recul forestier préserverait plusieurs "
        "centaines de km2 de forêt, soit un stock de carbone du même ordre de grandeur que "
        "plusieurs années d'émissions du secteur électrique.", BODY))

    story.append(Paragraph("Ressources", H2))
    story.append(Paragraph("Code source du projet : "
                           '<link href="https://github.com/koffigaetan-adj">github.com/koffigaetan-adj</link>', BODY))
    story.append(Paragraph("Rapport d'analyse (présentation PPTX) : lien à compléter.", BODY))

    doc.build(story, onFirstPage=_cover, onLaterPages=_footer)
    print("écrit :", OUT, f"({OUT.stat().st_size // 1024} Ko)")


if __name__ == "__main__":
    build()
