from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
import os

def generate_certificate(username, points, output_path="certificates/generated"):

    if not os.path.exists(output_path):
        os.makedirs(output_path)

    file_path = os.path.join(output_path, f"{username}_certificate.pdf")

    c = canvas.Canvas(file_path, pagesize=letter)

    # Title
    c.setFont("Helvetica-Bold", 24)
    c.drawCentredString(300, 700, "Certificate of Achievement")

    # Subtitle
    c.setFont("Helvetica", 16)
    c.drawCentredString(300, 650, "This is to certify that")

    # Username
    c.setFont("Helvetica-Bold", 20)
    c.drawCentredString(300, 600, username)

    # Description
    c.setFont("Helvetica", 14)
    c.drawCentredString(
        300, 550,
        "has actively contributed to Smart Waste Management"
    )

    # Points
    c.setFont("Helvetica-Bold", 14)
    c.drawCentredString(300, 520, f"Total Points Earned: {points}")

    # Footer
    c.setFont("Helvetica-Oblique", 12)
    c.drawCentredString(300, 480, "Thank you for keeping the environment clean!")

    c.save()

    return file_path