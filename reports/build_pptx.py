"""Génère reports/Rapport_Defi2_Togo.pptx · 10 diapositives, à la DA du dashboard.

Polices : Poppins (titres) / Inter (corps).  Couleurs : voir PALETTE ci-dessous.
Lancement :  python reports/build_pptx.py
"""

from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Emu, Inches, Pt

ROOT = Path(__file__).resolve().parents[1]
FIG = ROOT / "reports" / "figures"
OUT = ROOT / "reports" / "Rapport_Defi2_Togo.pptx"
ARMS = ROOT / "dashboard" / "assets" / "togo_armoiries.png"

VERT = RGBColor(0x00, 0x6A, 0x4E)
VERT_FONCE = RGBColor(0x04, 0x4E, 0x56)
TEAL = RGBColor(0x04, 0x75, 0x92)
GRIS = RGBColor(0x6B, 0x7C, 0x7A)
NOIR = RGBColor(0x22, 0x28, 0x2F)
BLANC = RGBColor(0xFF, 0xFF, 0xFF)
FOND = RGBColor(0xF5, 0xFA, 0xF9)
TITRE_FONT, CORPS_FONT = "Poppins", "Inter"

W, H = Inches(13.333), Inches(7.5)


def _set(run, *, size, bold=False, color=NOIR, font=CORPS_FONT):
    run.font.name = font
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = color


def _rect(slide, x, y, w, h, color):
    sh = slide.shapes.add_shape(1, x, y, w, h)  # 1 = rectangle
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


SILHOUETTE = ROOT / "reports" / "figures" / "_togo_silhouette.png"


def title_slide(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    _rect(s, 0, 0, W, H, VERT)
    _rect(s, 0, H - Inches(0.12), W, Inches(0.12), TEAL)
    if SILHOUETTE.exists():                    # silhouette du Togo en filigrane, à droite
        s.shapes.add_picture(str(SILHOUETTE), Inches(9.7), Inches(1.1), height=Inches(5.3))
    if ARMS.exists():
        s.shapes.add_picture(str(ARMS), Inches(0.9), Inches(1.5), height=Inches(3.4))
    tf = _text(s, Inches(4.7), Inches(2.0), Inches(7.8), Inches(3.5))
    p = tf.paragraphs[0]
    _set(p.add_run(), size=40, bold=True, color=BLANC, font=TITRE_FONT)
    p.runs[0].text = "Énergie, Climat & Forêts au Togo"
    p2 = tf.add_paragraph()
    _set(p2.add_run(), size=20, color=RGBColor(0xE4, 0xF6, 0xF2), font=CORPS_FONT)
    p2.runs[0].text = "Électrifier les villages sans sacrifier la forêt · diagnostic et recommandations stratégiques"
    p3 = tf.add_paragraph()
    p3.space_before = Pt(24)
    _set(p3.add_run(), size=14, color=RGBColor(0xCF, 0xEA, 0xE4), font=CORPS_FONT)
    p3.runs[0].text = "Data Challenge organisé par TogoAI Lab · Défi 2\nGaëtan Adjaï"


def content_slide(prs, num, title, bullets, image, source, accent):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    _rect(s, 0, 0, W, H, BLANC)
    _rect(s, 0, 0, Inches(0.22), H, accent)                       # filet vertical d'accent
    # numéro + titre
    tf = _text(s, Inches(0.6), Inches(0.4), Inches(12.2), Inches(1.1))
    r = tf.paragraphs[0].add_run()
    _set(r, size=13, bold=True, color=accent, font=CORPS_FONT)
    r.text = f"DIAPO {num}"
    p = tf.add_paragraph()
    _set(p.add_run(), size=27, bold=True, color=VERT_FONCE, font=TITRE_FONT)
    p.runs[0].text = title
    # puces
    body = _text(s, Inches(0.7), Inches(1.9), Inches(6.4), Inches(4.9))
    for i, b in enumerate(bullets):
        para = body.paragraphs[0] if i == 0 else body.add_paragraph()
        para.space_after = Pt(10)
        lead = b[0] if isinstance(b, tuple) else None
        txt = b[1] if isinstance(b, tuple) else b
        if lead:
            r1 = para.add_run(); _set(r1, size=14, bold=True, color=VERT_FONCE, font=CORPS_FONT); r1.text = lead + " "
        r2 = para.add_run(); _set(r2, size=13.5, color=NOIR, font=CORPS_FONT); r2.text = txt
    # image
    img = FIG / image
    if img.exists():
        s.shapes.add_picture(str(img), Inches(7.3), Inches(1.7), width=Inches(5.6))
    # source
    sf = _text(s, Inches(0.7), H - Inches(0.62), Inches(12), Inches(0.5))
    rs = sf.paragraphs[0].add_run()
    _set(rs, size=9.5, color=GRIS, font=CORPS_FONT)
    rs.text = "Source : " + source


def reco_slide(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    _rect(s, 0, 0, W, H, BLANC)
    _rect(s, 0, 0, Inches(0.22), H, TEAL)
    tf = _text(s, Inches(0.6), Inches(0.4), Inches(12.2), Inches(1.0))
    r = tf.paragraphs[0].add_run(); _set(r, size=13, bold=True, color=TEAL, font=CORPS_FONT); r.text = "DIAPO 10"
    p = tf.add_paragraph(); _set(p.add_run(), size=27, bold=True, color=VERT_FONCE, font=TITRE_FONT)
    p.runs[0].text = "Recommandations stratégiques"
    axes = [
        ("1 · Électrifier le rural par le décentralisé",
         "Kits solaires + mini-réseaux villageois (amplifier CIZO / AT2ER) ; le réseau national pour la densification urbaine.  Cible : accès rural 25 % → 60 %."),
        ("2 · Sortir le rural du bois de cuisson",
         "Filière GPL rurale (bouteilles consignées) + foyers améliorés à grande échelle ; co-bénéfice santé et climat.  Cible : cuisson propre rurale 0,9 % → 15 %."),
        ("3 · Protéger et étendre la forêt",
         "Reclasser / étendre (ceinture verte des Savanes), restaurer les reliquats de Maritime, filière bois-énergie durable.  Cible : perte nette forestière nulle."),
        ("4 · Verrouiller un mix électrique propre",
         "Prioriser le solaire là où la demande de froid monte (Nord) ; éviter le lock-in fossile.  Cible : part solaire en forte hausse."),
        ("5 · Fiabiliser données & pilotage",
         "Inventaire GES en CO₂e, cadastre forestier SIG, suivi climatique long, tableau de bord actualisé chaque année."),
    ]
    body = _text(s, Inches(0.7), Inches(1.7), Inches(12), Inches(5.4))
    for i, (t, d) in enumerate(axes):
        para = body.paragraphs[0] if i == 0 else body.add_paragraph()
        para.space_after = Pt(12)
        r1 = para.add_run(); _set(r1, size=15, bold=True, color=TEAL, font=TITRE_FONT); r1.text = t + "\n"
        r2 = para.add_run(); _set(r2, size=12.5, color=NOIR, font=CORPS_FONT); r2.text = d
    sf = _text(s, Inches(0.7), H - Inches(0.62), Inches(12), Inches(0.5))
    rs = sf.paragraphs[0].add_run(); _set(rs, size=9.5, color=GRIS, font=CORPS_FONT)
    rs.text = ("Dénominateur commun : le Nord rural. Détail : notebook 07 et page « Simulation 2030 » du dashboard.")


def build():
    prs = Presentation()
    prs.slide_width, prs.slide_height = W, H
    title_slide(prs)

    content_slide(
        prs, 2, "Le problème et la méthode",
        [("Contexte.", "~9 M d'habitants, 56 % ruraux. Réseau concentré sur Lomé et les axes ; villages dépendants du bois. Front sahélien au Nord."),
         ("6 volets.", "accès électricité · énergie des ménages · émissions GES · climat · aires protégées · synthèse."),
         ("Limites assumées.", "coupures = 2 points d'enquête ; températures = 7 ans ; inventaire GES = 1 année (2018)."),
         ("Livrable.", "un tableau de bord interactif (Streamlit) + ce rapport.")],
        "07_fracture_rurale.png", "6 sources (Banque Mondiale, relevés météo, inventaire GES 2018, cadastre MERF)", VERT),

    content_slide(
        prs, 3, "Accès à l'électricité : une fracture rurale",
        [("57 %", "d'accès national en 2022 · 96 % en ville, 25 % dans les villages."),
         ("L'écart se creuse.", "38 points en 1998, 72 points en 2022."),
         ("En effectifs.", "≈ 3,9 M de Togolais sans électricité, dont ≈ 3,7 M ruraux."),
         ("Rythme.", "villages +0,9 pt/an, villes +2,3 pts/an (2,5× plus vite).")],
        "02_acces_villes_villages.png", "Banque Mondiale (EG.ELC.ACCS.*), population BM", RGBColor(0xE3, 0x9A, 0x1F)),

    content_slide(
        prs, 4, "Fiabilité du réseau et objectif 2030",
        [("Fiabilité (2009 → 2016).", "coupures ~7 → ~5 / mois ; raccordement 89 → 66 j ; mais entreprises touchées 80 % → 94 %."),
         ("Trajectoire 2030.", "observé +1,8 pt/an ; requis pour 100 % : +5,4 pts/an."),
         ("Conclusion.", "sans rupture de méthode, l'accès universel 2030 n'est pas atteignable · l'effort doit porter sur le rural.")],
        "02_trajectoire_2030.png", "Banque Mondiale (IC.ELC.*), objectif national d'accès universel", RGBColor(0xE3, 0x9A, 0x1F)),

    content_slide(
        prs, 5, "Cuisson des ménages : 9 sur 10 au bois",
        [("2017.", "89 % des ménages cuisinent au bois de chauffe ou au charbon de bois. GPL 9 %, électricité 0,3 %."),
         ("Cuisson propre 2022.", "24 % en ville, 0,9 % dans les villages."),
         ("« Renouvelable » = biomasse.", "75 % de la conso finale d'énergie, c'est du bois de feu · un indicateur de dépendance, pas de transition.")],
        "03_menages_combustible.png", "Banque Mondiale (SG.COK.*, EG.CFT.ACCS.*, EG.FEC.RNEW.ZS)", RGBColor(0x8C, 0x62, 0x39)),

    content_slide(
        prs, 6, "L'impact : la forêt recule",
        [("−1 550 km²", "de forêt depuis 1990 (25 % → 22 % du territoire), soit ≈ 50 km²/an."),
         ("Équivalent.", "chaque année, le pays perd ~5 % de tout son réseau d'aires protégées."),
         ("Demande de bois-énergie.", "≈ 0,9 à 2,7 Mt/an (population rurale × 0,5-1,5 kg/j)."),
         ("Lien.", "établi qualitativement ; non chiffrable au km² près avec ces données.")],
        "03_recul_foret.png", "Banque Mondiale (AG.LND.FRST.K2)", RGBColor(0x8C, 0x62, 0x39)),

    content_slide(
        prs, 7, "Émissions : bien lire les chiffres",
        [("En masse brute.", "AFAT 88 %, Énergie 6 %, Industrie 6 %."),
         ("En CO₂-équivalent (GWP100).", "AFAT ~42 %, Industrie ~31 %, Énergie ~27 %."),
         ("Secteur électrique.", "~0,24 Mt CO₂/an · faible mais en hausse (centrales thermiques)."),
         ("Message.", "le « 6 % » sous-estime l'énergie ; publier l'inventaire en CO₂e.")],
        "04_secteurs_co2e.png", "Inventaire GES 2018 + facteurs GWP100 GIEC AR5", RGBColor(0x7A, 0x51, 0x95)),

    content_slide(
        prs, 8, "Climat : le Nord cumule les contraintes",
        [("Gradient Sud → Nord.", "T° max moyenne ~32 °C sur la côte, ~35 °C dans les Savanes ; pics ~40 °C en février-mars."),
         ("Amplitude jour/nuit.", "~7,5 °C sur la côte, 11-13 °C au Centre et au Nord."),
         ("Superposition.", "les zones les plus chaudes sont les moins électrifiées et les plus dépendantes du bois."),
         ("Opportunité.", "le Nord, le plus chaud, offre la meilleure ressource solaire.")],
        "05_gradient_sud_nord.png", "Relevés mensuels 10 villes (observationdata-yvlucze)", RGBColor(0xD6, 0x45, 0x45)),

    content_slide(
        prs, 9, "Aires protégées : un effort mal réparti",
        [("53 sites, ~915 km²", "= 7,5 % de la forêt nationale."),
         ("Répartition inégale.", "Plateaux 320 km² · Centrale 256 · Kara 247 · Savanes 92 (4 sites) · Maritime 1 km² (10 reliquats)."),
         ("Réseau figé.", "médiane de classement 1953 ; quasi aucune extension depuis l'indépendance."),
         ("Angles morts.", "le Nord face au Sahel, le péri-urbain de Maritime.")],
        "06_carte_aires_protegees.png", "Cadastre des forêts classées (MERF)", RGBColor(0x2E, 0x7D, 0x46)),

    reco_slide(prs)
    prs.save(str(OUT))
    print("écrit :", OUT, f"({len(prs.slides._sldIdLst)} diapos)")


if __name__ == "__main__":
    build()
