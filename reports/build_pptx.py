"""Genere reports/Rapport_Defi2_Togo.pptx - 10 diapositives detaillees, DA du dashboard.

C'est le "rapport d'analyse" (presentation) ; il doit se suffire a lui-meme.
Polices : Poppins (titres) / Inter (corps).
Lancement :  python reports/build_pptx.py
"""

from datetime import datetime
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import MSO_ANCHOR
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parents[1]
FIG = ROOT / "reports" / "figures"
OUT = ROOT / "reports" / "Rapport_Defi2_Togo.pptx"
ARMS = ROOT / "dashboard" / "assets" / "togo_armoiries.png"
SIL = FIG / "_togo_silhouette.png"

VERT = RGBColor(0x00, 0x6A, 0x4E)
VERT_FONCE = RGBColor(0x04, 0x4E, 0x56)
TEAL = RGBColor(0x04, 0x75, 0x92)
GRIS = RGBColor(0x5B, 0x6B, 0x6A)
NOIR = RGBColor(0x22, 0x28, 0x2F)
BLANC = RGBColor(0xFF, 0xFF, 0xFF)
FOND = RGBColor(0xF3, 0xF8, 0xF7)
GRIS_TXT = RGBColor(0x33, 0x40, 0x3F)
TITRE_FONT, CORPS_FONT = "Poppins", "Inter"

A_ELEC = RGBColor(0xE3, 0x9A, 0x1F)
A_MEN = RGBColor(0x8C, 0x62, 0x39)
A_GES = RGBColor(0x7A, 0x51, 0x95)
A_CLIM = RGBColor(0xD6, 0x45, 0x45)
A_FOR = RGBColor(0x2E, 0x7D, 0x46)

W, H = Inches(13.333), Inches(7.5)


def _set(run, *, size, bold=False, color=NOIR, font=CORPS_FONT, italic=False):
    run.font.name = font
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.italic = italic
    run.font.color.rgb = color


def _rect(slide, x, y, w, h, color):
    sh = slide.shapes.add_shape(1, x, y, w, h)
    sh.fill.solid()
    sh.fill.fore_color.rgb = color
    sh.line.fill.background()
    sh.shadow.inherit = False
    return sh


def _text(slide, x, y, w, h, *, anchor=MSO_ANCHOR.TOP):
    tb = slide.shapes.add_textbox(x, y, w, h)
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    return tf


def title_slide(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    _rect(s, 0, 0, W, H, VERT)
    _rect(s, 0, H - Inches(0.12), W, Inches(0.12), TEAL)
    if SIL.exists():
        s.shapes.add_picture(str(SIL), Inches(9.7), Inches(1.1), height=Inches(5.3))
    if ARMS.exists():
        s.shapes.add_picture(str(ARMS), Inches(0.9), Inches(1.4), height=Inches(3.3))
    tf = _text(s, Inches(0.95), Inches(4.9), Inches(9.5), Inches(2.4))
    p = tf.paragraphs[0]
    _set(p.add_run(), size=38, bold=True, color=BLANC, font=TITRE_FONT)
    p.runs[0].text = "Energie, Climat & Forets au Togo"
    p2 = tf.add_paragraph()
    _set(p2.add_run(), size=18, color=RGBColor(0xE4, 0xF6, 0xF2), font=CORPS_FONT)
    p2.runs[0].text = "Electrifier les villages sans sacrifier la foret - rapport d'analyse"
    p3 = tf.add_paragraph()
    p3.space_before = Pt(20)
    _set(p3.add_run(), size=13, color=RGBColor(0xCF, 0xEA, 0xE4), font=CORPS_FONT)
    p3.runs[0].text = ("Data Challenge organise par TogoAI Lab - Defi 2\n"
                       "Gaetan Adjai - " + datetime.now().strftime("%m/%Y"))


def content_slide(prs, num, title, accent, intro, bullets, figures, chiffres, retenir, source):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    _rect(s, 0, 0, W, H, BLANC)

    # bandeau de titre
    _rect(s, 0, 0, W, Inches(1.0), accent)
    tf = _text(s, Inches(0.6), Inches(0.08), Inches(12.1), Inches(0.9), anchor=MSO_ANCHOR.MIDDLE)
    r0 = tf.paragraphs[0].add_run()
    _set(r0, size=11, bold=True, color=BLANC, font=CORPS_FONT)
    r0.text = f"DIAPO {num}   "
    r1 = tf.paragraphs[0].add_run()
    _set(r1, size=23, bold=True, color=BLANC, font=TITRE_FONT)
    r1.text = title

    # colonne gauche : intro + puces
    bl = _text(s, Inches(0.6), Inches(1.25), Inches(7.0), Inches(4.15))
    pi = bl.paragraphs[0]
    _set(pi.add_run(), size=11.5, bold=True, color=VERT_FONCE, font=CORPS_FONT)
    pi.runs[0].text = intro
    pi.space_after = Pt(8)
    for lead, txt in bullets:
        p = bl.add_paragraph()
        p.space_after = Pt(5)
        r = p.add_run(); _set(r, size=10.5, bold=True, color=VERT_FONCE, font=CORPS_FONT); r.text = "- " + lead + " "
        r2 = p.add_run(); _set(r2, size=10.5, color=NOIR, font=CORPS_FONT); r2.text = txt

    # colonne droite : figure(s)
    y = Inches(1.3)
    for name, w_in in figures:
        p = FIG / name
        if p.exists():
            s.shapes.add_picture(str(p), Inches(7.85), y, width=Inches(w_in))
            y += Inches(w_in * 0.62 + 0.15)

    # bande "chiffres cles"
    _rect(s, 0, Inches(5.5), W, Inches(1.02), FOND)
    n = len(chiffres)
    cw = W / max(n, 1)
    for i, (big, lab) in enumerate(chiffres):
        ct = _text(s, cw * i + Inches(0.35), Inches(5.55), cw - Inches(0.5), Inches(0.95))
        pa = ct.paragraphs[0]
        rb = pa.add_run(); _set(rb, size=18, bold=True, color=accent, font=TITRE_FONT); rb.text = big + "  "
        pl = ct.add_paragraph()
        rl = pl.add_run(); _set(rl, size=9, color=GRIS_TXT, font=CORPS_FONT); rl.text = lab

    # bande "a retenir" + source
    _rect(s, 0, Inches(6.55), W, Inches(0.95), accent)
    rt = _text(s, Inches(0.6), Inches(6.6), Inches(12.1), Inches(0.55), anchor=MSO_ANCHOR.MIDDLE)
    ra = rt.paragraphs[0].add_run()
    _set(ra, size=12, bold=True, color=BLANC, font=CORPS_FONT)
    ra.text = "A retenir : " + retenir
    sf = _text(s, Inches(0.6), Inches(7.12), Inches(12.1), Inches(0.35))
    rs = sf.paragraphs[0].add_run()
    _set(rs, size=8, color=RGBColor(0xEA, 0xF6, 0xF2), font=CORPS_FONT)
    rs.text = "Source : " + source


def reco_slide(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    _rect(s, 0, 0, W, H, BLANC)
    _rect(s, 0, 0, W, Inches(1.0), TEAL)
    tf = _text(s, Inches(0.6), Inches(0.08), Inches(12.1), Inches(0.9), anchor=MSO_ANCHOR.MIDDLE)
    r0 = tf.paragraphs[0].add_run(); _set(r0, size=11, bold=True, color=BLANC, font=CORPS_FONT); r0.text = "DIAPO 10   "
    r1 = tf.paragraphs[0].add_run(); _set(r1, size=23, bold=True, color=BLANC, font=TITRE_FONT)
    r1.text = "Recommandations strategiques"
    axes = [
        ("1. Electrifier le rural par le decentralise",
         "Kits solaires en paiement echelonne et mini-reseaux villageois (usages productifs, ecoles, "
         "sante), en amplifiant CIZO / AT2ER. Le reseau national pour la seule densification urbaine.",
         "Acteurs : AT2ER, operateurs off-grid prives, bailleurs (BM, BAD, UE).   Cible 2030 : acces rural 25 % -> 60 %, ruraux non raccordes < 2 M."),
        ("2. Sortir le rural du bois de cuisson",
         "Filiere GPL rurale (bouteilles consignees, points de vente de proximite, subvention ciblee) "
         "et foyers ameliores certifies a grande echelle ; filiere bois-energie durable pour le residuel.",
         "Acteurs : ministere de l'energie, MERF, distributeurs GPL, cooperatives d'artisans.   Cible 2030 : cuisson propre rurale 0,9 % -> 15 %, menages au bois < 70 %."),
        ("3. Proteger et etendre la foret",
         "Reclasser et etendre les aires protegees (ceinture verte des Savanes contre le Sahel) ; "
         "restaurer les reliquats peri-urbains de Maritime ; surveillance par teledetection.",
         "Acteurs : MERF, collectivites, communautes locales, financements carbone.   Cible 2030 : perte nette forestiere nulle, puis retour vers 25 % de couverture."),
        ("4. Verrouiller un mix electrique propre",
         "Prioriser le solaire (utility-scale, dans la lignee de Blitta, et decentralise) la ou la "
         "demande de froid monte ; bati bioclimatique ; anticiper la chaine du froid.",
         "Acteurs : ministere de l'energie, CEET, producteurs independants, regulateur.   Cible 2030 : part du solaire en forte hausse, pas de nouvelle centrale thermique de base."),
        ("5. Fiabiliser les donnees et le pilotage",
         "Inventaire GES publie en CO2-equivalent ; cadastre forestier SIG + suivi satellite annuel ; "
         "enquetes menages reconduites regulierement ; reseau de stations climatiques perenne.",
         "Acteurs : institut de la statistique, MERF, ministere de l'energie.   Cible 2030 : tableau de bord actualise chaque annee."),
    ]
    body = _text(s, Inches(0.6), Inches(1.25), Inches(12.2), Inches(5.7))
    for i, (t, d, meta) in enumerate(axes):
        pt = body.paragraphs[0] if i == 0 else body.add_paragraph()
        pt.space_before = Pt(4 if i else 0)
        r1 = pt.add_run(); _set(r1, size=13.5, bold=True, color=TEAL, font=TITRE_FONT); r1.text = t + "\n"
        r2 = pt.add_run(); _set(r2, size=10.5, color=NOIR, font=CORPS_FONT); r2.text = d + "\n"
        r3 = pt.add_run(); _set(r3, size=9, italic=True, color=GRIS, font=CORPS_FONT); r3.text = meta
    _rect(s, 0, H - Inches(0.7), W, Inches(0.7), TEAL)
    rt = _text(s, Inches(0.6), H - Inches(0.66), Inches(12.1), Inches(0.55), anchor=MSO_ANCHOR.MIDDLE)
    ra = rt.paragraphs[0].add_run(); _set(ra, size=11.5, bold=True, color=BLANC, font=CORPS_FONT)
    ra.text = ("Denominateur commun : le Nord rural. Tester les cibles : page Simulation 2030 du dashboard.")


def build():
    prs = Presentation()
    prs.slide_width, prs.slide_height = W, H
    title_slide(prs)

    content_slide(
        prs, 2, "Le probleme et la methode", VERT,
        "Un pays a deux vitesses - villes branchees, campagnes a la traine - et une foret qui recule sous la pression du bois de cuisine.",
        [("Contexte pays.", "~9 M d'habitants, 56 % en milieu rural ; reseau concentre sur Lome et les axes ; le Nord expose a l'avancee du Sahel."),
         ("Leviers deja engages.", "kits solaires hors-reseau (CIZO), agence d'electrification rurale (AT2ER), centrale solaire de Blitta, centrale gaz Kekeli, campagnes de reboisement (MERF)."),
         ("6 volets d'analyse.", "acces electricite, energie des menages, emissions de GES, climat, aires protegees, puis synthese et simulation 2030."),
         ("Chaine reproductible.", "un notebook produit 12 fichiers propres ; le dashboard et les rapports ne lisent que ceux-la. ~18 000 lignes dupliquees retirees de la source."),
         ("Limites assumees.", "coupures = 2 points d'enquete (2009, 2016) ; temperatures = 7 ans ; inventaire GES = une seule annee (2018)."),
         ("Livrables.", "tableau de bord interactif (Streamlit), rapport d'analyse (cette presentation), rapport detaille (PDF).")],
        [("07_fracture_rurale.png", 5.0)],
        [("6", "jeux de donnees"), ("12", "fichiers produits"), ("2013-2022", "periodes couvertes"), ("10", "villes meteo")],
        "l'ecart ville / village est le meme sur les deux fronts - electricite (~72 pts) et cuisson propre (~23 pts).",
        "Banque Mondiale, releves meteo 10 villes, inventaire GES 2018, cadastre des forets classees (MERF)"),

    content_slide(
        prs, 3, "Acces a l'electricite : une fracture rurale", A_ELEC,
        "En 2022, 57 % d'acces national - mais 96 % en ville contre 25 % dans les villages, et l'ecart ne cesse de grandir.",
        [("Deux trajectoires.", "villes : 41 % en 1998 -> 96 % en 2022 (quasi acheve). Villages : 3 % -> 25 % seulement."),
         ("L'ecart se creuse.", "38 points de pourcentage en 1998, 72 points en 2022 : l'electrification a d'abord servi l'urbain."),
         ("En effectifs.", "~3,9 M de Togolais sans electricite, dont ~3,7 M en milieu rural (96 %)."),
         ("La demographie compense.", "la population rurale croit d'environ 65 000 personnes/an : une partie des raccordements est absorbee."),
         ("Rythme de progression.", "villages +0,9 pt/an, villes +2,3 pts/an. Au rythme rural, l'acces universel villageois n'arriverait que vers 2100."),
         ("Ce que ca implique.", "le probleme n'est pas 'national' mais rural, et il appelle un outil adapte a l'habitat disperse.")],
        [("02_acces_villes_villages.png", 5.0)],
        [("96 % / 25 %", "ville / village (2022)"), ("+72 pts", "d'ecart, x2 depuis 1998"),
         ("3,7 M", "ruraux sans electricite"), ("+0,9 pt/an", "progression rurale")],
        "les trois courbes divergent au lieu de converger ; le taux national (57 %) est une moyenne trompeuse.",
        "Banque Mondiale (EG.ELC.ACCS.*), population BM"),

    content_slide(
        prs, 4, "Fiabilite du reseau et objectif 2030", A_ELEC,
        "Meme la ou il existe, le reseau n'est pas fiable - et l'objectif d'acces universel 2030 suppose une acceleration x3.",
        [("Coupures.", "~7 -> ~5 par mois entre 2009 et 2016 ; valeur perdue par les entreprises 10,5 % -> 3,7 % du chiffre d'affaires."),
         ("Raccordement.", "delai reduit de 89 a 66 jours sur la meme periode."),
         ("Signal inverse.", "la part d'entreprises subissant des coupures passe de 80 % a 94 % : le service reste degrade."),
         ("Prudence.", "seulement 2 points de mesure : on lit des ordres de grandeur, pas une tendance."),
         ("Objectif 2030.", "rythme observe +1,8 pt/an sur la derniere decennie ; rythme requis pour 100 % en 2030 : +5,4 pts/an."),
         ("Conclusion.", "l'acceleration ne viendra pas de l'extension de lignes seule : trop lente, trop chere pour des villages disperses.")],
        [("02_trajectoire_2030.png", 5.0)],
        [("94 %", "des entreprises subissent des coupures (2016)"), ("66 j", "delai de raccordement (2019)"),
         ("+1,8 pt/an", "rythme observe"), ("+5,4 pts/an", "rythme requis pour 2030")],
        "sans rupture de methode (solaire decentralise plutot qu'extension de lignes), l'objectif 2030 est hors d'atteinte.",
        "Banque Mondiale (IC.ELC.*), objectif national d'acces universel"),

    content_slide(
        prs, 5, "Cuisson des menages : 9 sur 10 au bois", A_MEN,
        "La transition de la cuisson n'a pas commence hors des villes : le rural a plus acces a l'electricite qu'a une cuisson propre.",
        [("Combustible principal (2017).", "89 % des menages au bois de chauffe ou au charbon de bois ; GPL 9 %, electricite 0,3 %."),
         ("Stabilite.", "90 % en 2014, 89 % en 2017 ; le bois progresse meme (48 -> 52 %) et le charbon recule un peu : un simple transfert."),
         ("Cuisson propre rurale.", "0,3 % en 2000, 0,9 % en 2022 : 0,6 point gagne en 22 ans. Villes : ~24 %."),
         ("'Renouvelable' = biomasse.", "75 % de la consommation finale d'energie est du bois de feu : un indicateur de dependance, pas de transition."),
         ("Signature carbone.", "23 % du methane national vient du secteur energie - la combustion domestique inefficace (bois humide, foyers ouverts)."),
         ("Enjeu sante.", "la fumee de cuisine a l'interieur des logements est une cause majeure de maladies respiratoires.")],
        [("03_menages_combustible.png", 5.0)],
        [("89 %", "au bois / charbon (2017)"), ("0,9 %", "cuisson propre rurale"),
         ("9 %", "GPL"), ("75 %", "'renouvelable' = bois")],
        "en trois ans, la structure des combustibles n'a pas bouge : toute politique de cuisson propre part de tres loin.",
        "Banque Mondiale (SG.COK.*, EG.CFT.ACCS.*, EG.FEC.RNEW.ZS)"),

    content_slide(
        prs, 6, "L'impact : la foret recule", A_MEN,
        "Le Togo perd environ 50 km2 de foret par an - l'equivalent de 5 % de tout son reseau d'aires protegees, chaque annee.",
        [("Recul continu.", "13 617 km2 de foret en 1990, 12 063 km2 en 2021 : -1 550 km2 (-11 %), sans la moindre inflexion."),
         ("Couverture.", "la foret passe de 25 % a 22 % du territoire."),
         ("Mise en perspective.", "la perte annuelle (~50 km2) equivaut a 5 % des 915 km2 d'aires protegees, chaque annee."),
         ("Demande de bois-energie.", "population rurale ~4,9 M x 0,5-1,5 kg/j -> ~0,9 a 2,7 Mt de bois par an (fourchette FAO)."),
         ("Corroboration.", "CO2 de deforestation (LULUCF) ~0,85 Mt en 2020."),
         ("Prudence.", "les donnees ne permettent pas d'attribuer un pourcentage precis du recul a la cuisson.")],
        [("03_recul_foret.png", 5.0)],
        [("-1 550 km2", "de foret depuis 1990"), ("~50 km2/an", "perte nette"),
         ("25 % -> 22 %", "couverture du territoire"), ("0,9-2,7 Mt/an", "bois preleve (menages ruraux)")],
        "90 % de dependance + recul ininterrompu + 'renouvelable' = bois : le lien est etabli, sans etre chiffrable au km2 pres.",
        "Banque Mondiale (AG.LND.FRST.K2) ; calcul demande = population rurale BM"),

    content_slide(
        prs, 7, "Emissions : bien lire les chiffres", A_GES,
        "'6 % pour l'energie' est trompeur - en impact climatique reel, c'est plutot 27 %.",
        [("En masse brute (inventaire 2018).", "AFAT 88 %, Energie 6 %, Industrie 6 %, Dechets ~0 %."),
         ("Le biais.", "ce total additionne des tonnes de CO2, de CH4 et de N2O comme si elles avaient le meme effet."),
         ("Quels gaz.", "l'AFAT est surtout du CO2 (deforestation, feux) ; l'energie et l'industrie ont plus de CH4 et N2O."),
         ("En CO2-equivalent (GWP 100 ans : CO2 x1, CH4 x28, N2O x265).", "AFAT ~42 %, Industrie ~31 %, Energie ~27 %."),
         ("Le meme secteur.", "l'energie pese 6 % en masse mais ~27 % en impact reel - un facteur 4,5 selon la methode."),
         ("Secteur electrique.", "~0,24 Mt CO2/an (pic 0,5 Mt en 2016) : negligeable en absolu mais oriente a la hausse.")],
        [("04_secteurs_co2e.png", 5.0)],
        [("6 % -> 27 %", "part de l'energie : masse vs CO2e"), ("~42 %", "AFAT en CO2e"),
         ("x4,5", "ecart selon la methode"), ("0,24 Mt", "CO2/an du secteur electrique")],
        "la priorite climat n1 reste la deforestation, mais presenter l'energie comme 'seulement 6 %' est une erreur de lecture.",
        "Inventaire GES 2018 (observationdata-xorttne) ; facteurs GWP100 GIEC AR5"),

    content_slide(
        prs, 8, "Climat : le Nord cumule les contraintes", A_CLIM,
        "Il fait le plus chaud precisement la ou il y a le moins d'electricite - et la ou le gisement solaire est le meilleur.",
        [("Gradient Sud -> Nord.", "T max moyenne ~32 C sur la cote, ~35 C dans les Savanes ; exception Kouma-Konda (~29 C, altitude)."),
         ("Pic pre-mousson.", "les maximales atteignent ~40 C a Mango et Dapaong, ~38 C a Kara, en fevrier-mars."),
         ("Amplitude jour/nuit.", "~7,5 C sur la cote (ocean regulateur), 11-13 C au Centre et au Nord : apres-midis torrides, nuits fraiches d'harmattan."),
         ("Evolution 2013-2019.", "maximales stables, leger rechauffement des minimales (+0,09 C/an) ; serie trop courte pour conclure."),
         ("Superposition.", "les villes les plus chaudes (Savanes, Kara) sont les moins electrifiees et les plus dependantes du bois."),
         ("Besoins non couverts.", "ventilation, chaine du froid medicale et alimentaire, confort nocturne d'harmattan.")],
        [("05_gradient_sud_nord.png", 5.0)],
        [("~40 C", "pic fev-mars (Savanes)"), ("+3 C", "Nord vs cote"),
         ("13 C", "amplitude jour/nuit au Nord"), ("2013-2019", "profondeur de la serie")],
        "le climat amplifie le besoin d'energie (froid, confort) exactement la ou l'acces manque - le Nord rural.",
        "Releves mensuels 10 villes (observationdata-yvlucze), moyennes 2013-2019"),

    content_slide(
        prs, 9, "Aires protegees : un effort mal reparti", A_FOR,
        "La conservation est concentree au centre du pays ; la pression, elle, est aux extremites.",
        [("53 sites, ~915 km2.", "soit 7,5 % de la foret nationale."),
         ("Repartition inegale.", "Plateaux 320 km2 (20 sites), Centrale 256 (7), Kara 247 (12)."),
         ("Deux angles morts.", "Savanes : 92 km2 / 4 sites, front sahelien ; Maritime : 1 km2 / 10 reliquats peri-urbains."),
         ("Reseau fige.", "mediane de classement 1953 ; la majorite des sites dates l'ont ete avant l'independance, quasi aucune extension depuis."),
         ("Vs le national.", "la perte nette (~50 km2/an) equivaut a 5 % de tout ce reseau, chaque annee."),
         ("Donnees a fiabiliser.", "16/53 sites sans date exploitable ; superficies recalculees depuis les geometries (UTM 31N).")],
        [("pptx_carte_togo_forets.png", 4.3)],
        [("53 / 915 km2", "sites / superficie"), ("7,5 %", "de la foret nationale"),
         ("1953", "mediane de classement"), ("92 km2", "protege dans les Savanes")],
        "priorite de reboisement : le Nord (ceinture verte des Savanes) et le peri-urbain de Maritime.",
        "Cadastre des forets classees (MERF) ; superficies recalculees (UTM 31N)"),

    reco_slide(prs)

    try:
        prs.save(str(OUT))
        target = OUT
    except PermissionError:
        target = OUT.with_name("Rapport_Defi2_Togo (nouveau).pptx")
        prs.save(str(target))
        print("!! Rapport_Defi2_Togo.pptx est ouvert dans PowerPoint : ecrit dans", target.name)
    print("ecrit :", target, f"({len(prs.slides._sldIdLst)} diapos)")


if __name__ == "__main__":
    build()
