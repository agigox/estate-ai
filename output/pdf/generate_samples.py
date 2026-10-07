"""Create fictional French property documents for the guided RAG exercise.

Run with Python and reportlab installed. No model or real DVF data is used.
"""

from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_LEFT
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak


OUTPUT = Path(__file__).resolve().parent
PROPERTIES = [
    ("01-versailles-appartement.pdf", "V01", "Appartement à Versailles", [
        ("Localisation et surfaces", "Le bien V01 est un appartement fictif situé à Versailles (78000). Sa surface habitable est de 72 m². Il comprend 3 pièces principales, dont 2 chambres. Il se trouve au deuxième étage d'un immeuble équipé d'un ascenseur."),
        ("Prix demandé", "Le prix de vente demandé est de 320 000 euros, honoraires inclus. Il s'agit d'un prix d'annonce fictif, et non d'une estimation du simulateur ou d'un prix de vente constaté."),
        ("Équipements", "L'appartement dispose d'un balcon de 6 m² et d'une cave. Aucune place de stationnement n'est incluse. La cuisine est séparée du séjour."),
    ], [
        ("Charges et chauffage", "Les provisions pour charges de copropriété sont de 180 euros par mois. Elles comprennent l'entretien des parties communes, l'ascenseur et l'eau froide. Le chauffage est individuel électrique et n'est pas compris dans ces charges."),
        ("Énergie et disponibilité", "La classe énergétique DPE indiquée pour cet exemple est D. Le logement est libre de toute occupation et disponible à la vente immédiatement."),
        ("État du logement", "Les peintures intérieures ont été refaites en 2023. Les fenêtres sont à double vitrage. Aucun budget de rénovation n'est fourni dans ce dossier."),
    ]),
    ("02-sartrouville-maison.pdf", "S02", "Maison à Sartrouville", [
        ("Localisation et surfaces", "Le bien S02 est une maison fictive située à Sartrouville (78500). Sa surface habitable est de 110 m². Elle comprend 5 pièces principales, dont 3 chambres. La parcelle mesure 350 m²."),
        ("Prix demandé", "Le prix de vente demandé est de 465 000 euros, honoraires inclus. Ce montant est une donnée inventée pour l'exercice et ne constitue pas une estimation de marché."),
        ("Équipements", "La maison possède un jardin, une terrasse de 18 m² et un garage pour une voiture. Elle est organisée sur deux niveaux, sans ascenseur."),
    ], [
        ("Dépenses et chauffage", "La taxe foncière annuelle indiquée est de 1 650 euros. La maison n'est pas en copropriété : aucune charge de copropriété n'est prévue. Le chauffage est assuré par une chaudière individuelle au gaz."),
        ("Énergie et disponibilité", "La classe énergétique DPE de cet exemple est C. Le bien est occupé par son propriétaire. La libération des lieux est prévue trois mois après la signature de la promesse de vente."),
        ("État du logement", "La chaudière a été remplacée en 2021. La salle de bains a été rénovée en 2022. Les données de ce dossier ne valent pas diagnostic technique."),
    ]),
    ("03-poissy-studio.pdf", "P03", "Studio à Poissy", [
        ("Localisation et surfaces", "Le bien P03 est un studio fictif situé à Poissy (78300). Sa surface habitable est de 28 m². Il comprend une seule pièce principale et aucune chambre séparée. Il est situé au troisième étage, sans ascenseur."),
        ("Prix demandé", "Le prix de vente demandé est de 139 000 euros, honoraires inclus. Ce prix est fictif et n'est pas issu des transactions DVF."),
        ("Équipements", "Le studio comprend une kitchenette et une salle d'eau. Il ne dispose ni de balcon, ni de cave, ni de stationnement privatif."),
    ], [
        ("Charges et chauffage", "Les provisions pour charges de copropriété sont de 85 euros par mois. Elles comprennent l'eau froide et l'entretien des parties communes. Le chauffage individuel électrique est à la charge de l'occupant."),
        ("Énergie et occupation", "La classe énergétique DPE indiquée dans cet exemple est E. Le studio est vendu libre, sans locataire et sans bail en cours."),
        ("État du logement", "La kitchenette a été installée en 2020. Les fenêtres sont à double vitrage. Aucune étude de rentabilité locative n'accompagne ce dossier."),
    ]),
    ("04-saint-germain-appartement.pdf", "G04", "Appartement à Saint-Germain-en-Laye", [
        ("Localisation et surfaces", "Le bien G04 est un appartement fictif situé à Saint-Germain-en-Laye (78100). Sa surface habitable est de 92 m². Il comprend 4 pièces principales, dont 3 chambres. Il se trouve au premier étage avec ascenseur."),
        ("Prix demandé", "Le prix de vente demandé est de 510 000 euros, honoraires inclus. Il s'agit d'une valeur inventée pour la démonstration, sans validation commerciale."),
        ("Équipements", "L'appartement dispose d'une terrasse de 12 m² et d'une place de stationnement en sous-sol. Il ne possède pas de cave. La cuisine est ouverte sur le séjour."),
    ], [
        ("Charges et chauffage", "Les provisions pour charges de copropriété sont de 260 euros par mois. Elles comprennent le chauffage collectif, l'eau chaude, l'ascenseur et l'entretien des parties communes."),
        ("Énergie et disponibilité", "La classe énergétique DPE fictive est B. Le logement est libre de toute occupation. Sa disponibilité est prévue le 15 décembre 2026."),
        ("État du logement", "Les peintures ont été refaites en 2024. La salle d'eau comprend une douche. Aucun procès-verbal d'assemblée générale n'est joint au dossier."),
    ]),
]


def footer(canvas, doc):
    # Print the actual filename and physical page number for later citations.
    canvas.setFillColor(colors.HexColor("#526176"))
    canvas.setFont("Helvetica", 8)
    canvas.drawString(44, 34, Path(doc.filename).name)
    canvas.drawRightString(551, 34, f"Page {doc.page} / 2")


def main():
    # Each explicit page break preserves stable filename/page references.
    body = ParagraphStyle("Body", fontName="Helvetica", fontSize=11,
                          leading=17, textColor=colors.HexColor("#263448"), spaceAfter=18)
    heading = ParagraphStyle("Heading", parent=body, fontName="Helvetica-Bold",
                             fontSize=13, spaceBefore=12, spaceAfter=8)
    title = ParagraphStyle("Title", parent=body, fontName="Helvetica-Bold",
                           fontSize=24, leading=29, spaceAfter=20, alignment=TA_LEFT)
    label = ParagraphStyle("Label", parent=body, fontName="Helvetica-Bold",
                           fontSize=9, textColor=colors.HexColor("#1A57C2"))
    for filename, identifier, name, page_one, page_two in PROPERTIES:
        story = []
        for index, sections in enumerate((page_one, page_two)):
            if index:
                story.append(PageBreak())
            story.append(Paragraph("ESTATE AI / DONNÉES FICTIVES / EXERCICE RAG", label))
            story.append(Paragraph(name, title))
            story.append(Paragraph(f"Référence {identifier} | Dossier du 6 octobre 2026<br/>"
                                   + ("Présentation du bien" if index == 0 else "Charges et informations complémentaires"), body))
            for section, content in sections:
                story.extend([Paragraph(section, heading), Paragraph(content, body)])
            story.append(Spacer(1, 16))
            story.append(Paragraph("Document pédagogique : bien, montants et caractéristiques inventés. "
                                   "Aucune annonce réelle ni donnée personnelle. Les informations absentes "
                                   "ne doivent pas être déduites d'un autre bien.", label))
        SimpleDocTemplate(str(OUTPUT / filename), pagesize=(595.28, 841.89),
                          leftMargin=44, rightMargin=44, topMargin=45, bottomMargin=60,
                          title=name + " - Exemple fictif", author="Estate AI - Démonstration").build(
                              story, onFirstPage=footer, onLaterPages=footer)


if __name__ == "__main__":
    main()
