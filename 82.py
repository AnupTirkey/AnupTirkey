print("hell0 world")

import math

print("sin30",math.cos(30))
print("log30=",math.log(30))

import matplotlib.pyplot as plt
import numpy as np

x = np.array([20,30,40])
y = np.array(["nov","dec","jan"])

plt.plot(x,y)
plt.show()

for i in range(1,5000):
    print(i)

#calculus
import sympy as sp

x = sp.symbols('x')

f = 4*x**4 + 3*x**2

diff = sp.diff(f,x)
print("diff=",diff)  

int = sp.integrate(f,x)
print("int =",int)


f = sp.exp(2*x) + 4*x**5

int = sp.integrate(f,x)
print("integrate2 =",int)

#geometry


from sympy import geometry

# Create points
A = geometry.Point(0, 0)
B = geometry.Point(3, 4)

# Distance between points
print("Distance:", A.distance(B))

# Create circle
C = geometry.Circle(A, 5)

print("Circle Area:", C.area)
print("Circle Circumference:", C.circumference)

# Create triangle
T = geometry.Triangle(
    geometry.Point(0, 0),
    geometry.Point(6, 0),
    geometry.Point(0, 4)
)

print("Triangle Area:", T.area)

#triangle area

t1 = geometry.Triangle(
    geometry.Point(0,0),
    geometry.Point(2,5),
    geometry.Point(3,5))

print("triangle area",t1.area)

#area of cuboid

def cuboid_volume(l,w,h):
    return l*w*h

def cuboid_surface_area(l,w,h):
    return 2*(l*w + w*h + h*l)

def cuboid_lateral_area(l,w,h):
    return 2*h*(l+w)

print("cuboid Volume:", cuboid_volume(10, 5, 4))
print("cuboid Surface Area:", cuboid_surface_area(10, 5, 4))
print("cuboid Lateral Area:", cuboid_lateral_area(10, 5, 4))


#algebra

def algebra(x,y,z):
    return 4*x + 5*y + 6*z

print("algebra =",algebra(5,2,6))

#greeting

def greeting(hello):

    return "anup"

print("greetings to ",greeting("hello"))

#second loop

for j in range(1,7000):
    print(j)


 #automatic pdf generator
 
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
)
from datetime import datetime
from pathlib import Path


# STEP 1: CREATE PDF GENERATOR FUNCTION
def generate_pdf(company_name, project_name, prepared_by, items):

    # Create output folder automatically
    output_folder = Path("generated_pdfs")
    output_folder.mkdir(exist_ok=True)

    # Generate unique PDF filename
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")

    filename = output_folder / f"project_report_{timestamp}.pdf"

    # STEP 2: CREATE A4 PDF DOCUMENT
    pdf = SimpleDocTemplate(
        str(filename),
        pagesize=A4,
        rightMargin=40,
        leftMargin=40,
        topMargin=40,
        bottomMargin=40,
    )

    content = []
    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "CustomTitle",
        parent=styles["Title"],
        fontSize=18,
        textColor=colors.darkblue,
        alignment=TA_CENTER,
        spaceAfter=20,
    )

    # STEP 3: ADD REPORT TITLE
    content.append(
        Paragraph("AUTOMATIC PROJECT REPORT", title_style)
    )

    content.append(Spacer(1, 15))

    # STEP 4: ADD COMPANY INFORMATION
    content.append(
        Paragraph(f"<b>Company:</b> {company_name}", styles["Normal"])
    )

    content.append(Spacer(1, 10))

    content.append(
        Paragraph(f"<b>Project:</b> {project_name}", styles["Normal"])
    )

    content.append(Spacer(1, 10))

    content.append(
        Paragraph(f"<b>Prepared By:</b> {prepared_by}", styles["Normal"])
    )

    content.append(Spacer(1, 10))

    current_date = datetime.now().strftime("%d-%m-%Y")

    content.append(
        Paragraph(f"<b>Date:</b> {current_date}", styles["Normal"])
    )

    content.append(Spacer(1, 25))

    # STEP 5: CREATE COST ESTIMATION TABLE
    table_data = [
        ["Sl No.", "Description", "Qty", "Unit Price (Rs.)", "Amount (Rs.)"]
    ]

    total_cost = 0

    for index, item in enumerate(items, start=1):

        description, quantity, unit_price = item

        amount = quantity * unit_price
        total_cost += amount

        table_data.append([
            str(index),
            description,
            str(quantity),
            f"{unit_price:,.2f}",
            f"{amount:,.2f}",
        ])

    table_data.append([
        "",
        "GRAND TOTAL",
        "",
        "",
        f"{total_cost:,.2f}",
    ])

    # STEP 6: FORMAT TABLE
    table = Table(
        table_data,
        colWidths=[45, 180, 45, 105, 105],
        repeatRows=1,
    )

    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.darkblue),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),

        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("ALIGN", (1, 1), (1, -1), "LEFT"),

        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTNAME", (1, -1), (1, -1), "Helvetica-Bold"),
        ("FONTNAME", (-1, -1), (-1, -1), "Helvetica-Bold"),

        ("BACKGROUND", (0, -1), (-1, -1), colors.lightgrey),

        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),

        ("BOTTOMPADDING", (0, 0), (-1, 0), 12),
        ("TOPPADDING", (0, 0), (-1, 0), 12),
    ]))

    content.append(table)
    content.append(Spacer(1, 30))

    # STEP 7: ADD SUMMARY
    content.append(
        Paragraph(
            f"<b>Total Estimated Cost: Rs. {total_cost:,.2f}</b>",
            styles["Heading2"]
        )
    )

    content.append(Spacer(1, 30))

    content.append(
        Paragraph(
            "This report has been generated automatically using Python.",
            styles["Normal"]
        )
    )

    # STEP 8: ADD PAGE NUMBER
    def add_page_number(canvas, doc):
        canvas.saveState()

        page_number = canvas.getPageNumber()

        canvas.setFont("Helvetica", 9)

        canvas.drawRightString(
            A4[0] - 40,
            25,
            f"Page {page_number}"
        )

        canvas.restoreState()

    # STEP 9: GENERATE PDF
    pdf.build(
        content,
        onFirstPage=add_page_number,
        onLaterPages=add_page_number,
    )

    print("\nPDF GENERATED SUCCESSFULLY!")
    print("File location:", filename.resolve())
    print(f"Total Estimated Cost: Rs. {total_cost:,.2f}")


# STEP 10: MAIN PROGRAMME
if __name__ == "__main__":

    print("=" * 50)
    print("       AUTOMATIC PDF GENERATOR")
    print("=" * 50)

    company_name = input("Enter company name: ").strip()
    project_name = input("Enter project name: ").strip()
    prepared_by = input("Enter prepared by: ").strip()

    # Engineering equipment data
    items = [
        ("Gearbox Installation", 2, 15000.00),
        ("Neoprene Gasket", 10, 350.00),
        ("Handheld Gas Detector", 2, 25000.00),
        ("Labour Charges", 5, 1200.00),
    ]

    generate_pdf(
        company_name,
        project_name,
        prepared_by,
        items,
    )
   