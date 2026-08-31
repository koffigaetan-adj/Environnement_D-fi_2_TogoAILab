"""Genere reports/Rapport_Defi2_Togo.pdf : rapport DETAILLE, DA du dashboard.

C'est le "rapport detaille" (le "rapport d'analyse" est la presentation .pptx).
Lancement :  python reports/build_pdf.py
"""

from datetime import date
from pathlib import Path

from reportlab.lib.colors import HexColor
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm, mm
from reportlab.platypus import (Image, KeepTogether, PageBreak, Paragraph,
                                SimpleDocTemplate, Spacer, Table, TableStyle)

ROOT = Path(__file__).resolve().parents[1]
FIG = ROOT / "reports" / "figures"
ARMS = ROOT / "dashboard" / "assets" / "togo_armoiries.png"
SIL = FIG / "_togo_silhouette.png"
OUT = ROOT / "reports" / "Rapport_Defi2_Togo.pdf"

VERT = HexColor("#006A4E")
VERT_FONCE = HexColor("#044E56")
TEAL = HexColor("#047592")
GRIS = HexColor("#6B7C7A")
NOIR = HexColor("#22282F")
FOND = HexColor("#F5FAF9")
A_ELEC, A_MEN, A_GES, A_CLIM, A_FOR = (HexColor(c) for c in
                                      ("#E39A1F", "#8C6239", "#7A5195", "#D64545", "#2E7D46"))

ss = getSampleStyleSheet()
H1 = ParagraphStyle("H1", parent=ss["Heading1"], fontName="Helvetica-Bold",
                    fontSize=17, textColor=VERT_FONCE, spaceBefore=4, spaceAfter=4)
H2 = ParagraphStyle("H2", parent=ss["Heading2"], fontName="Helvetica-Bold",
                    fontSize=11.5, textColor=VERT_FONCE, spaceBefore=10, spaceAfter=3)
BODY = ParagraphStyle("BODY", parent=ss["BodyText"], fontName="Helvetica",
                      fontSize=10, leading=14.5, textColor=NOIR, spaceAfter=5, alignment=TA_LEFT)
BULLET = ParagraphStyle("BULLET", parent=BODY, leftIndent=12, bulletIndent=2, spaceAfter=3)
SRC = ParagraphStyle("SRC", parent=BODY, fontSize=8, textColor=GRIS, spaceBefore=2, spaceAfter=14)
LEAD = ParagraphStyle("LEAD", parent=BODY, fontSize=9.5, textColor=HexColor("#33403F"),
                      backColor=HexColor("#FAFCFC"), leftIndent=10, spaceBefore=3, spaceAfter=10)
CAP = ParagraphStyle("CAP", parent=BODY, fontSize=8, textColor=GRIS, spaceBefore=1, spaceAfter=10)


def _footer(canvas, doc):
    canvas.saveState()
    canvas.setFont("Helvetica", 7.5)
    canvas.setFillColor(GRIS)
    canvas.drawString(2 * cm, 1.1 * cm, "Defi 2 - Togo AILab | Energie, Climat & Forets")
    canvas.drawRightString(A4[0] - 2 * cm, 1.1 * cm, str(doc.page))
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
        canvas.drawImage(str(SIL), A4[0] - 7.6 * cm, A4[1] - 15.5 * cm, width=6 * cm,
                         preserveAspectRatio=True, mask="auto")
    if ARMS.exists():
        canvas.drawImage(str(ARMS), 2 * cm, A4[1] - 9 * cm, height=6 * cm,
                         preserveAspectRatio=True, mask="auto")
    canvas.setFillColor(HexColor("#FFFFFF"))
    canvas.setFont("Helvetica-Bold", 26)
    canvas.drawString(2 * cm, A4[1] - 11.6 * cm, "Energie, Climat & Forets")
    canvas.drawString(2 * cm, A4[1] - 12.8 * cm, "au Togo")
    canvas.setFont("Helvetica", 13)
    canvas.setFillColor(HexColor("#D9F0EA"))
    canvas.drawString(2 * cm, A4[1] - 14.3 * cm, "Electrifier les villages sans sacrifier la foret")
    canvas.drawString(2 * cm, A4[1] - 15.1 * cm, "Rapport detaille - diagnostic et recommandations")
    canvas.setFillColor(HexColor("#FFFFFF"))
    canvas.setFont("Helvetica", 10.5)
    canvas.drawString(2 * cm, 3.2 * cm, "Data Challenge organise par TogoAI Lab - Defi 2")
    canvas.drawString(2 * cm, 2.5 * cm, "Gaetan Adjai - " + date.today().strftime("%m/%Y"))
    canvas.restoreState()


def rule(color):
    t = Table([[""]], colWidths=[16.8 * cm], rowHeights=[2])
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), color)]))
    return t


def h1(S, txt, color=VERT):
    S.append(Paragraph(txt, H1))
    S.append(rule(color))
    S.append(Spacer(1, 6))


def h2(S, txt):
    S.append(Paragraph(txt, H2))


def para(S, txt):
    S.append(Paragraph(txt, BODY))


def bullets(S, items):
    for c in items:
        t = f"<b>{c[0]}</b> {c[1]}" if isinstance(c, tuple) else c
        S.append(Paragraph(t, BULLET, bulletText="-"))


def figure(S, name, caption=None, ratio=0.60, w=15.5):
    p = FIG / name
    if not p.exists():
        return
    S.append(Spacer(1, 4))
    S.append(Image(str(p), width=w * cm, height=w * cm * ratio))
    if caption:
        S.append(Paragraph(caption, CAP))


def lead(S, txt):
    S.append(Paragraph(f"<b>Lecture.</b> {txt}", LEAD))


def src(S, txt):
    S.append(Paragraph("Source : " + txt, SRC))


def build():
    doc = SimpleDocTemplate(str(OUT), pagesize=A4, leftMargin=2 * cm, rightMargin=2 * cm,
                            topMargin=2 * cm, bottomMargin=2 * cm,
                            title="Rapport detaille - Defi 2 Togo AILab", author="Gaetan Adjai")
    S = [PageBreak()]

    # ---------- Resume executif ----------
    h1(S, "Resume executif")
    para(S, "Le Togo a pour ambition de garantir l'acces a l'electricite pour tous d'ici 2030, tout "
            "en developpant les energies propres et en protegeant son environnement. Les six jeux de "
            "donnees mobilises dressent un constat clair et convergent : les villes sont electrifiees, "
            "pas les campagnes ; la quasi-totalite des menages cuisine encore au bois ou au charbon ; "
            "et la foret nationale recule sans interruption depuis 1990.")
    para(S, "<b>Fil rouge : le deficit energetique togolais est rural et concentre au Nord, et il se "
            "paie sur la foret.</b> Les cinq analyses ci-apres le documentent chiffre par chiffre ; "
            "les recommandations en decoulent, avec une cible geographique unique.")
    kpi = [
        ["Acces electricite 2022", "57 % national - 96 % ville - 25 % village (ecart +72 pts)"],
        ["Personnes sans electricite", "~3,9 M, dont 96 % en milieu rural (~3,7 M)"],
        ["Menages au bois / charbon (2017)", "89 % - cuisson propre rurale : 0,9 %"],
        ["\"Renouvelable\" (conso finale)", "75 %, en realite de la biomasse-bois"],
        ["Foret perdue depuis 1990", "-1 550 km2 (~50 km2/an), 25 % -> 22 % du territoire"],
        ["Emissions : part de l'energie", "6 % en masse brute, ~27 % en CO2-equivalent"],
        ["Aires protegees", "53 sites, 915 km2 (7,5 % de la foret), reseau fige depuis ~1955"],
        ["Climat", "gradient +2 a 3 C vers le Nord, pics ~40 C en fevrier-mars"],
    ]
    t = Table(kpi, colWidths=[6 * cm, 10.8 * cm])
    t.setStyle(TableStyle([
        ("FONT", (0, 0), (-1, -1), "Helvetica", 9.2),
        ("FONT", (0, 0), (0, -1), "Helvetica-Bold", 9.2),
        ("TEXTCOLOR", (0, 0), (0, -1), VERT_FONCE),
        ("ROWBACKGROUNDS", (0, 0), (-1, -1), [FOND, HexColor("#FFFFFF")]),
        ("LINEBELOW", (0, 0), (-1, -1), 0.4, HexColor("#E1EDEA")),
        ("TOPPADDING", (0, 0), (-1, -1), 5), ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ("LEFTPADDING", (0, 0), (-1, -1), 8),
    ]))
    S += [Spacer(1, 6), t, PageBreak()]

    # ---------- Contexte ----------
    h1(S, "Contexte : le Togo et sa transition energetique")
    para(S, "Le Togo compte environ 9 millions d'habitants, dont un peu plus de la moitie en milieu "
            "rural. Le reseau electrique est historiquement concentre sur Lome et les grands axes ; "
            "le pays importe une part importante de son electricite et a mis en service ces dernieres "
            "annees une centrale a gaz (Kekeli, Lome) et une centrale solaire (Blitta).")
    para(S, "Plusieurs leviers publics existent deja : programme d'electrification decentralisee par "
            "kits solaires (CIZO), agence dediee a l'electrification rurale et aux energies "
            "renouvelables (AT2ER), plan d'actions pour les energies renouvelables, campagnes "
            "nationales de reboisement pilotees par le ministere de l'environnement (MERF). L'apport "
            "de ce diagnostic n'est donc pas de partir de zero, mais d'indiquer <b>ou concentrer "
            "l'effort</b> : le monde rural, en priorite au Nord.")

    # ---------- Methode ----------
    h1(S, "Methode & donnees")
    para(S, "Six jeux de donnees : indicateurs Banque Mondiale (acces, cuisson, renouvelables, GES, "
            "foret, population), releves de temperatures mensuelles de 10 villes (2013-2019), "
            "inventaire national des GES 2018 (par secteur et par gaz), serie de CO2 du secteur "
            "electrique (1970-2022), cadastre des 53 forets classees.")
    para(S, "Chaine de traitement reproductible : le notebook <b>01_nettoyage_export</b> est le seul "
            "producteur de <b>data/processed/</b> (12 fichiers tidy, en francais, snake_case). Le "
            "dashboard, ce rapport et la presentation ne lisent que ces fichiers. Le fichier brut "
            "d'indicateurs contenait environ 18 000 lignes strictement dupliquees, dedoublonnees a "
            "la lecture ; les superficies des forets ont ete recalculees par reprojection (UTM 31N).")
    h2(S, "Limites assumees")
    bullets(S, [
        "Fiabilite du reseau : 2 points d'enquete (2009, 2016), aucune tendance possible.",
        "Climat : serie de 7 ans, insuffisante pour un diagnostic climatique.",
        "Cuisson des menages : 2 enquetes seulement (2014, 2017).",
        "Emissions : inventaire 2018 unique, exprime en masses de gaz (recalcul CO2e effectue).",
        "Lien bois -> deforestation : etabli qualitativement, non chiffrable au km2 pres.",
    ])
    S.append(PageBreak())

    # ---------- 1 ----------
    h1(S, "1. Acces a l'electricite : une fracture rurale", A_ELEC)
    para(S, "En 2022, 57 % de la population a acces a l'electricite au niveau national. Cette moyenne "
            "masque un ecart profond entre villes (96 %) et villages (25 %) qui, loin de se reduire, "
            "s'est creuse depuis 1998.")
    bullets(S, [
        ("Deux trajectoires.", "les villes partent de 41 % en 1998 et arrivent a 96 % ; les villages de 3 % a 25 % seulement."),
        ("L'ecart se creuse.", "38 points de pourcentage en 1998, 72 points en 2022 : l'electrification a d'abord servi l'urbain."),
        ("En effectifs.", "~3,9 M de Togolais sans electricite, dont ~3,7 M ruraux (96 %) ; la demographie compense en partie les raccordements."),
        ("Rythme.", "villages +0,9 pt/an, villes +2,3 pts/an. Au rythme rural, l'acces universel villageois n'arriverait que vers 2100."),
        ("Fiabilite.", "entre 2009 et 2016 : coupures ~7 -> ~5 par mois, delai de raccordement 89 -> 66 jours, mais part d'entreprises touchees 80 % -> 94 %."),
        ("Objectif 2030.", "il faudrait +5,4 pts/an contre +1,8 pt/an observe sur la derniere decennie : une acceleration x3, portee sur le rural."),
    ])
    figure(S, "02_acces_villes_villages.png",
           "Acces a l'electricite, villes vs villages, 1998-2022 (Banque Mondiale).")
    figure(S, "02_trajectoire_2030.png",
           "Trajectoire nationale observee vs trajectoire requise pour l'acces universel en 2030.")
    lead(S, "les courbes divergent au lieu de converger ; l'objectif 2030 est hors d'atteinte sans "
            "changement de methode (solaire decentralise plutot qu'extension de lignes).")
    src(S, "Banque Mondiale (EG.ELC.ACCS.*, IC.ELC.*), population BM ; objectif national d'acces universel.")
    S.append(PageBreak())

    # ---------- 2 ----------
    h1(S, "2. Energie des menages : la dependance au bois", A_MEN)
    para(S, "La cuisson des menages repose presque entierement sur la biomasse ligneuse, et cette "
            "dependance n'a pas bouge entre les deux enquetes disponibles (2014 et 2017).")
    bullets(S, [
        ("Bois + charbon de bois.", "90 % des menages en 2014, 89 % en 2017 : un transfert a l'interieur du bois-energie, pas une sortie. GPL 9 %, electricite 0,3 %."),
        ("Cuisson propre rurale.", "0,3 % en 2000, 0,9 % en 2022 : 0,6 point gagne en 22 ans. Le rural a un meilleur acces a l'electricite (25 %) qu'a une cuisson propre."),
        ("\"Renouvelable\" = bois.", "75 % de la consommation finale d'energie est de la biomasse traditionnelle : un indicateur de dependance et de pression sur la foret."),
        ("Impact.", "la foret nationale perd ~50 km2/an depuis 1990 (25 % puis 22 % du territoire) ; la baisse est reguliere, sans inflexion."),
        ("Ordre de grandeur.", "le prelevement de bois-energie des menages ruraux se compte en 0,9 a 2,7 Mt/an (population rurale x 0,5-1,5 kg/j, fourchette FAO)."),
        ("Signature carbone.", "23 % du methane national provient du secteur energie : la combustion domestique inefficace (bois humide, foyers ouverts)."),
    ])
    figure(S, "03_menages_combustible.png",
           "Combustible de cuisson principal des menages, enquetes 2014 et 2017.")
    figure(S, "03_recul_foret.png",
           "Surface forestiere nationale, 1990-2021 : -1 550 km2, sans rebond.")
    lead(S, "les donnees ne permettent pas d'attribuer un pourcentage precis du recul forestier a "
            "la cuisson, mais 90 % de dependance, un recul ininterrompu et un \"renouvelable\" = bois "
            "etablissent le lien de maniere robuste.")
    src(S, "Banque Mondiale (SG.COK.*, EG.CFT.ACCS.*, EG.FEC.RNEW.ZS, AG.LND.FRST.K2) ; inventaire GES 2018.")
    S.append(PageBreak())

    # ---------- 3 ----------
    h1(S, "3. Emissions de GES : bien lire les chiffres", A_GES)
    para(S, "L'inventaire national 2018 exprime les emissions en masse brute de gaz, en additionnant "
            "des tonnes de CO2, de CH4 et de N2O comme si elles avaient le meme effet. Ce choix "
            "sous-estime fortement les secteurs riches en methane et protoxyde d'azote.")
    bullets(S, [
        ("En masse brute.", "AFAT (agriculture, forets, terres) 88 %, Energie 6 %, Industrie 6 %, Dechets ~0 %."),
        ("Quels gaz.", "l'AFAT est presque uniquement du CO2 (deforestation, feux, sols) ; l'energie et l'industrie ont une part de CH4 et N2O bien plus elevee."),
        ("En CO2-equivalent (GWP 100 ans : CO2 x1, CH4 x28, N2O x265).", "AFAT ~42 %, Industrie ~31 %, Energie ~27 %."),
        ("Le meme secteur.", "l'energie pese 6 % en masse brute mais ~27 % en impact climatique reel : un facteur 4,5 selon la methode de comptage."),
        ("Secteur electrique.", "~0,24 Mt CO2/an (pic 0,5 Mt en 2016) : negligeable en absolu mais oriente a la hausse avec les centrales thermiques."),
        ("Conclusion.", "presenter l'energie comme \"seulement 6 %\" est une erreur de lecture ; l'inventaire gagnerait a etre publie directement en CO2e."),
    ])
    figure(S, "04_secteurs_co2e.png", "Emissions 2018 par secteur, recalculees en CO2-equivalent.")
    figure(S, "04_energie_methode.png", "Poids du secteur energie : masse brute (6 %) vs CO2e (~27 %).")
    lead(S, "l'ordre des priorites climat reste : d'abord stopper la deforestation, mais l'energie "
            "n'est pas un enjeu mineur, surtout via le CH4/N2O de la combustion domestique.")
    src(S, "Inventaire GES national 2018 (observationdata-xorttne), Banque Mondiale EN.GHG.CO2.PI.*, facteurs GWP100 GIEC AR5.")
    S.append(PageBreak())

    # ---------- 4 ----------
    h1(S, "4. Climat : le Nord cumule les contraintes", A_CLIM)
    para(S, "Le gradient thermique Sud -> Nord est marque et se double d'une forte saisonnalite, "
            "avec un pic pre-mousson en fevrier-mars.")
    bullets(S, [
        ("Gradient.", "temperature maximale moyenne ~32 C sur la cote, ~35 C dans les Savanes ; exception : Kouma-Konda (~29 C), refroidie par l'altitude du plateau Danyi."),
        ("Pic pre-mousson.", "les maximales atteignent ~40 C a Mango et Dapaong, ~38 C a Kara, en fevrier-mars."),
        ("Amplitude jour/nuit.", "~7,5 C sur la cote (ocean regulateur), 11-13 C au Centre et au Nord : apres-midis brulants, nuits fraiches d'harmattan."),
        ("Evolution 2013-2019.", "maximales stables, leger rechauffement des minimales (+0,09 C/an) ; serie trop courte pour conclure."),
        ("Superposition.", "les villes les plus chaudes (Savanes, Kara) sont les moins electrifiees et les plus dependantes du bois."),
        ("Opportunite.", "le Nord, le plus chaud et le plus ensoleille, offre la meilleure ressource solaire : l'offre potentielle coincide avec le besoin."),
    ])
    figure(S, "05_gradient_sud_nord.png", "Temperature maximale moyenne par ville, du littoral aux Savanes.")
    figure(S, "05_heatmap_ville_mois.png", "Temperature maximale moyenne, ville x mois : la vague de fevrier-mars.")
    lead(S, "le climat amplifie le besoin energetique (froid, confort nocturne) precisement la ou "
            "l'acces manque - le Nord rural - et la ou le gisement solaire est le meilleur.")
    src(S, "Releves mensuels 10 villes (observationdata-yvlucze), moyennes 2013-2019.")
    S.append(PageBreak())

    # ---------- 5 ----------
    h1(S, "5. Aires protegees : un effort mal reparti", A_FOR)
    para(S, "Les 53 forets classees couvrent 915 km2, soit 7,5 % de la foret nationale. Le reseau "
            "est concentre dans la bande centrale humide et quasi absent la ou la pression est la "
            "plus forte.")
    bullets(S, [
        ("Repartition.", "Plateaux 320 km2 (20 sites), Centrale 256 (7), Kara 247 (12), Savanes 92 (4 sites), Maritime 1 km2 (10 reliquats peri-urbains)."),
        ("Anciennete.", "mediane de classement 1953 ; la grande majorite des sites dates l'ont ete avant l'independance, quasi aucune extension depuis."),
        ("Contexte national.", "les 915 km2 pesent peu face aux 12 000 km2 de foret du pays ; la perte nette annuelle (~50 km2) equivaut a 5 % de tout ce reseau, chaque annee."),
        ("Zones vulnerables.", "les Savanes (front sahelien) : chaudes et presque pas protegees ; le peri-urbain de Maritime : grignote par l'etalement."),
        ("Donnees.", "16/53 sites sans date exploitable ; superficies recalculees depuis les geometries (UTM 31N)."),
    ])
    figure(S, "pptx_carte_togo_forets.png",
           "Les 53 forets classees, cadrees sur le seul territoire togolais.", ratio=0.72)
    figure(S, "06_vulnerabilite_regions.png",
           "Chaleur regionale vs effort de protection : les Savanes sont chaudes et peu protegees.")
    lead(S, "l'effort de conservation est au centre du pays, la pression est aux extremites ; la "
            "priorite de reboisement est le Nord (ceinture verte des Savanes) et le peri-urbain de Maritime.")
    src(S, "Cadastre des forets classees (MERF), Banque Mondiale AG.LND.FRST.K2, releves meteo.")
    S.append(PageBreak())

    # ---------- Recommandations ----------
    h1(S, "Recommandations strategiques", TEAL)
    para(S, "Electricite, cuisson, chaleur et deforestation designent le meme territoire - les "
            "villages, surtout au Nord. Concentrer les moyens sur cette cible, c'est agir sur les "
            "quatre problemes a la fois, avec des co-benefices sante et climat.")
    axes = [
        ("Axe 1 - Electrifier le rural par le decentralise",
         "Kits solaires en paiement echelonne et mini-reseaux villageois solaires (usages productifs, "
         "ecoles, sante), en amplifiant les dispositifs existants (CIZO, AT2ER). Le reseau national "
         "est reserve a la densification urbaine, ou le cout par raccordement est faible.",
         "Acteurs : AT2ER, operateurs off-grid prives, bailleurs (Banque mondiale, BAD, UE), CEET pour l'urbain.",
         "Cible 2030 : acces rural 25 % -> 60 % ; ruraux non raccordes sous 2 M."),
        ("Axe 2 - Sortir le rural du bois de cuisson",
         "Filiere GPL rurale (petites bouteilles consignees, points de vente de proximite, subvention "
         "ciblee sur la premiere bouteille et le bruleur) et deploiement massif de foyers ameliores "
         "certifies via des artisans locaux formes. Filiere bois-energie durable pour la demande residuelle.",
         "Acteurs : ministere de l'energie, MERF, distributeurs GPL, ONG, cooperatives d'artisans, collectivites.",
         "Cible 2030 : cuisson propre rurale 0,9 % -> 15 % ; menages au bois/charbon < 70 %."),
        ("Axe 3 - Proteger et etendre la foret",
         "Reclasser et etendre le reseau d'aires protegees, avec une ceinture verte prioritaire dans "
         "les Savanes contre l'avancee du Sahel ; restaurer les reliquats peri-urbains de Maritime ; "
         "surveillance par teledetection et brigades. Coupler au reboisement les axes 1 et 2.",
         "Acteurs : MERF, collectivites, communautes locales (gestion participative), financements carbone.",
         "Cible 2030 : perte nette forestiere nulle, puis reconquete vers 25 % de couverture."),
        ("Axe 4 - Verrouiller un mix electrique propre",
         "Prioriser le solaire (utility-scale, dans la lignee de Blitta, et decentralise) la ou la "
         "demande de froid va croitre ; normes de bati bioclimatique ; anticiper la chaine du froid "
         "medicale et alimentaire dans les zones nouvellement electrifiees. Eviter le lock-in fossile.",
         "Acteurs : ministere de l'energie, CEET, producteurs independants, regulateur, bailleurs climat.",
         "Cible 2030 : part du solaire en forte hausse ; pas de nouvelle centrale thermique de base."),
        ("Axe 5 - Fiabiliser les donnees et le pilotage",
         "Publier l'inventaire GES en CO2-equivalent et le mettre a jour ; tenir un cadastre forestier "
         "par SIG avec suivi satellite annuel ; reconduire regulierement les enquetes menages ; "
         "perenniser un reseau de stations climatiques. Ce tableau de bord est actualise chaque annee.",
         "Acteurs : institut de la statistique, MERF, ministere de l'energie, partenaires techniques.",
         "Cible 2030 : tableau de bord actualise annuellement avec toutes les series cles."),
    ]
    for titre, desc, act, cible in axes:
        S.append(KeepTogether([
            Paragraph(titre, H2), Paragraph(desc, BODY),
            Paragraph(act, CAP), Paragraph("<b>" + cible + "</b>", BODY), Spacer(1, 4),
        ]))
    S.append(PageBreak())

    # ---------- Vision 2030 ----------
    h1(S, "Vision 2030 : simulation", TEAL)
    para(S, "Un modele illustratif (notebook 08, page \"Simulation 2030\" du dashboard) part des "
            "tendances observees et y ajoute un effort constant sur 2022-2030. Trois scenarios : au "
            "fil de l'eau, objectifs nationaux, rupture.")
    bullets(S, [
        ("Au fil de l'eau.", "les villages plafonneraient a ~32 % d'acces electrique et ~1 % de cuisson propre en 2030 : les deux cibles seraient manquees de loin."),
        ("Objectifs nationaux (effort soutenu).", "les cibles 60 % et 15 % deviennent atteignables et la foret se stabilise autour de 11 800 km2."),
        ("Co-benefice climat.", "eviter 60 a 70 % du recul forestier preserverait plusieurs centaines de km2 de foret, soit un stock de carbone du meme ordre de grandeur que plusieurs annees d'emissions du secteur electrique."),
        ("Point dur.", "la cuisson propre reste l'indicateur le plus difficile a bouger : il part de presque zero et exige une politique dediee, decouplee de l'electrification."),
    ])
    figure(S, "08_traj_elec_rural.png", "Acces electrique rural : trajectoires 2022-2030 selon l'effort.")
    figure(S, "08_traj_foret.png", "Surface forestiere : trajectoires jusqu'a 2030 selon la part de perte evitee.")
    src(S, "Projection propre a partir de data/processed/ (acces, foret_surface, demographie).")
    S.append(PageBreak())

    # ---------- Annexe ----------
    h1(S, "Annexe - Fichiers data/processed/")
    ann = [
        ["acces.csv", "acces electricite + cuisson propre, national/rural/urbain, 1998-2022"],
        ["renouvelables.csv", "part des renouvelables (% conso finale), 1990-2021"],
        ["menages_cuisson.csv", "combustible de cuisson principal (bois, charbon, GPL, elec), 2014 & 2017"],
        ["ges_energie.csv", "CO2/CH4/N2O du secteur electrique, 1970-2022 (Mt CO2e)"],
        ["ges_secteur_2018.csv", "emissions 2018 par secteur x gaz + part_pct"],
        ["coupures.csv", "KPI reseau (coupures/mois, entreprises touchees, CA perdu, delai)"],
        ["temperatures.csv", "temperatures mensuelles tidy + region + ordre_sud_nord"],
        ["temp_climatologie.csv", "moyenne ville x mois (saisonnalite)"],
        ["forets.csv", "attributs des 53 aires + superficie_km2 + annee_creation"],
        ["forets.geojson", "geometries EPSG:4326 (cle 'id' commune a forets.csv)"],
        ["foret_surface.csv", "surface forestiere nationale 1990-2021"],
        ["demographie.csv", "population totale / rurale, 1960-2023"],
    ]
    ta = Table(ann, colWidths=[4.6 * cm, 12.2 * cm])
    ta.setStyle(TableStyle([
        ("FONT", (0, 0), (-1, -1), "Helvetica", 8.6),
        ("FONT", (0, 0), (0, -1), "Helvetica-Bold", 8.6),
        ("TEXTCOLOR", (0, 0), (0, -1), VERT_FONCE),
        ("ROWBACKGROUNDS", (0, 0), (-1, -1), [FOND, HexColor("#FFFFFF")]),
        ("LINEBELOW", (0, 0), (-1, -1), 0.3, HexColor("#E1EDEA")),
        ("TOPPADDING", (0, 0), (-1, -1), 4), ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ("LEFTPADDING", (0, 0), (-1, -1), 8),
    ]))
    S += [Spacer(1, 4), ta, Spacer(1, 14)]
    h2(S, "Ressources")
    para(S, "Code source du projet : "
            "<link href=\"https://github.com/koffigaetan-adj/Environnement_D-fi_2_TogoAILab\">github.com/koffigaetan-adj/Environnement_D-fi_2_TogoAILab</link>")
    para(S, "Rapport d'analyse (presentation PPTX) : lien a completer.")
    para(S, "Tableau de bord interactif : streamlit run dashboard/Accueil.py")

    doc.build(S, onFirstPage=_cover, onLaterPages=_footer)
    print("ecrit :", OUT, "(" + str(OUT.stat().st_size // 1024) + " Ko)")


if __name__ == "__main__":
    build()
