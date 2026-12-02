"""Generate the Word and PDF versions of the Activity 1 technical report."""

from pathlib import Path
import csv

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Inches, Pt
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import (
    Image,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)


ROOT = Path(__file__).resolve().parents[1]
REPORT_DIR = ROOT / "reports"
FIGURES_DIR = ROOT / "figures"
COMMIT = "23bf323"
URL = "https://github.com/EbedMexico/minipde-reynoso"


def read_results():
    with (REPORT_DIR / "actividad1_results.csv").open(
        newline="", encoding="utf-8"
    ) as handle:
        return list(csv.DictReader(handle))


def make_word(results):
    document = Document()
    section = document.sections[0]
    section.top_margin = Inches(0.65)
    section.bottom_margin = Inches(0.65)

    styles = document.styles
    styles["Normal"].font.name = "Calibri"
    styles["Normal"].font.size = Pt(10)

    title = document.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = title.add_run("ACTIVIDAD 1\nDifusión estacionaria con conductividad variable")
    run.bold = True
    run.font.size = Pt(20)
    document.add_paragraph(
        "Métodos Numéricos en Ecuaciones Diferenciales\n"
        "Curso 2026-2027\n"
        "Modalidad: individual",
        style=None,
    ).alignment = WD_ALIGN_PARAGRAPH.CENTER
    document.add_paragraph("Nombre del estudiante: ______________________________")
    document.add_paragraph("Repositorio: " + URL)
    document.add_paragraph("Hash corto del commit utilizado: " + COMMIT)
    document.add_paragraph("Fecha de entrega: 6 de diciembre de 2026")
    document.add_page_break()

    document.add_heading("Índice", level=1)
    for item in (
        "1. Resumen",
        "2. Formulación del problema y supuestos",
        "3. Discretización y condiciones de contorno",
        "4. Implementación y método de resolución",
        "5. Verificación y diseño de experimentos",
        "6. Resultados y discusión",
        "7. Conclusiones, limitaciones y mejoras",
        "8. Declaración de uso de IA",
        "9. Referencias",
        "10. Anexos",
    ):
        document.add_paragraph(item)
    document.add_page_break()

    document.add_heading("1. Resumen", level=1)
    document.add_paragraph(
        "Se desarrolló un solver reproducible para la difusión estacionaria "
        "unidimensional con conductividad variable. El problema combina "
        "Dirichlet en el extremo izquierdo y una condición Robin en el derecho."
        " El operador conservativo se ensambló por balance de flujos usando "
        "media armónica en las interfaces. La resolución utiliza un sistema "
        "tridiagonal resuelto por Thomas y se contrastó con NumPy y SciPy."
        " Se definió una solución manufacturada suave y se derivó la fuente "
        "correspondiente. Las mallas de 21, 41, 81 y 161 nodos produjeron "
        "errores L∞ y L2 con órdenes observados cercanos a 2. Los residuos "
        "algebraicos quedaron en la escala de 10^-11 o inferior y el defecto "
        "de balance global disminuyó con el refinamiento. También se simuló "
        "un caso físico con conductividad y fuente variables."
    )

    document.add_heading("2. Formulación del problema y supuestos", level=1)
    document.add_paragraph(
        "Se considera una barra de longitud L=1 m con temperatura u(x) [K], "
        "conductividad k(x)>0 [W m^-1 K^-1] y fuente volumétrica q(x) [W m^-3]."
        " La ecuación es -(k u')'=q para 0<x<L. En x=0 se impone u(0)=u0,"
        " mientras que en x=L se impone -k(L)u'(L)=h[u(L)-u_infinity]."
    )
    document.add_paragraph(
        "Caso manufacturado: k(x)=1+0.5x+0.2 sen(πx), "
        "u(x)=1+0.1x+0.2 sen(πx), u0=1 K y h=4 W m^-2 K^-1."
        " A partir de u se calcula u_infinity y "
        "q=-(k'u'+ku''), que garantiza que u sea solución exacta."
    )
    document.add_paragraph(
        "Caso físico: k(x)=2+0.8 tanh[5(x-0.5)] W m^-1 K^-1,"
        "q(x)=120 exp[-40(x-0.65)^2] W m^-3, u(0)=350 K,"
        "h=18 W m^-2 K^-1 y u∞=300 K."
        " Se supone barra homogénea en sección, régimen estacionario,"
        " propiedades dependientes solo de x y ausencia de radiación."
    )

    document.add_heading("3. Discretización y condiciones de contorno", level=1)
    document.add_paragraph(
        "La malla uniforme contiene nodos x_i=i h, i=0,...,N-1."
        " Para una interfaz i+1/2 se usa la media armónica "
        "k_{i+1/2}=2k_i k_{i+1}/(k_i+k_{i+1}), que conserva el flujo"
        " ante discontinuidades suaves o localizadas."
    )
    document.add_paragraph(
        "En un nodo interior, el balance conservativo da"
        " -(k_+ (u_{i+1}-u_i)-k_- (u_i-u_{i-1})) h^-2=q_i."
        " Así aparecen los coeficientes -k_- h^-2, (k_-+k_+)h^-2 y"
        " -k_+ h^-2. Los parámetros son constantes."
    )
    document.add_paragraph(
        "En x=0 se sustituye la primera fila por u0=1."
        " En x=L se usa la condición Robin con derivada hacia atrás:"
        " k/h u_{N-2}-(k/h+h)u_{N-1}=-h u_infinity."
        " El sistema resultante es tridiagonal. La discretización interior"
        " tiene error formal O(h^2); el tratamiento Robin debe observarse"
        " en las mediciones globales."
    )

    document.add_heading("4. Implementación y método de resolución", level=1)
    document.add_paragraph(
        "El código separa malla, condiciones de contorno, operadores,"
        " ensamblaje del modelo y resolución. El ejemplo único genera todas"
        " las figuras y la tabla sin intervención manual."
        " Se valida el tamaño de malla, finitud y positividad de k."
    )
    document.add_paragraph(
        "El ensamblaje utiliza SciPy sparse diags y el solver predeterminado"
        " Thomas con comparación disponible frente a NumPy y spsolve."
        " El residuo se calcula como ||Au-b||∞."
    )

    document.add_heading("5. Verificación y diseño de experimentos", level=1)
    document.add_paragraph(
        "Los tests automatizados cubren: 1) estructura tridiagonal y media"
        " armónica; 2) Dirichlet y Robin; 3) solución de referencia y"
        " convergencia en cuatro mallas."
        " También se comprobó el residuo y la comparación entre Thomas,"
        " NumPy y SciPy."
    )
    document.add_paragraph(
        "Las normas son Linf=max|u-u_exact| y"
        " L2=sqrt(h Σ(u-u_exact)^2). El orden observado es"
        " p=log(E_h/E_{h/2})/log 2."
        " El balance global se obtuvo comparando los flujos en ambas"
        " fronteras con la integral trapezoidal de q."
    )

    document.add_heading("6. Resultados y discusión", level=1)
    table_rows = [
        [
            "N",
            "h",
            "Linf",
            "L2",
            "p Linf",
            "p L2",
            "Residuo",
            "Balance",
        ]
    ]
    for row in results:
        table_rows.append([
            row["N"],
            f'{float(row["h"]):.5f}',
            f'{float(row["Error Linf"]):.3e}',
            f'{float(row["Error L2"]):.3e}',
            "—" if row["p Linf"] == "nan" else f'{float(row["p Linf"]):.3f}',
            "—" if row["p L2"] == "nan" else f'{float(row["p L2"]):.3f}',
            f'{float(row["Residuo"]):.3e}',
            f'{float(row["Balance"]):.3e}',
        ])

    doc_table = document.add_table(rows=len(table_rows), cols=len(table_rows[0]))
    doc_table.style = "Table Grid"
    for r, row in enumerate(table_rows):
        for c, value in enumerate(row):
            doc_table.cell(r, c).text = value

    document.add_picture(
        str(FIGURES_DIR / "actividad1_solucion_manufacturada.png"),
        width=Inches(6.2),
    )
    document.add_paragraph("Figura 1. Solución exacta y numérica.")
    document.add_page_break()

    document.add_picture(
        str(FIGURES_DIR / "actividad1_convergencia.png"),
        width=Inches(6.2),
    )
    document.add_paragraph(
        "Figura 2. Errores frente a h en escala log-log."
    )
    document.add_picture(
        str(FIGURES_DIR / "actividad1_caso_fisico.png"),
        width=Inches(6.2),
    )
    document.add_paragraph("Figura 3. Perfil del caso físico.")
    document.add_paragraph(
        "Los errores se reducen aproximadamente por dos al duplicar N,"
        " y los órdenes L∞ y L2 se aproximan a 2. El residuo permanece"
        " próximo a 10^-11; el balance global disminuye al refinar."
        " El perfil físico conserva temperaturas mayores en la zona de"
        " menor conductividad, y la fuente concentrada genera el calentamiento"
        " localizado esperado."
    )

    document.add_heading("7. Conclusiones, limitaciones y mejoras", level=1)
    document.add_paragraph(
        "La implementación verifica el método conservativo y reproduce la"
        " solución manufacturada con orden observado cercano a 2."
        " El tratamiento mixto y la conductividad armónica son coherentes."
        " Como limitaciones, la malla es uniforme y el Robin usa derivada"
        " hacia atrás. En mejoras futuras podrían implementarse mallas"
        " no uniformes, control de fuente conservativo por volumen y una"
        " condición de Robin de mayor precisión."
    )

    document.add_heading("8. Declaración de uso de IA", level=1)
    document.add_paragraph(
        "Se utilizó Microsoft Copilot (Copilot CLI) para estructurar el"
        " repositorio, proponer el caso manufacturado, redactar módulos,"
        " tests y README, y generar el informe. Las ecuaciones, archivos,"
        " resultados y conclusiones fueron revisados mediante ejecución"
        " directa de pytest y del ejemplo reproducible."
        " Los tests de convergencia y los valores numéricos se verificaron"
        " a partir de la salida del programa."
        " No se aceptó ningún resultado sin comprobación."
    )

    document.add_heading("9. Referencias", level=1)
    document.add_paragraph(
        "Actividad 1. Difusión estacionaria con conductividad variable."
        " Métodos Numéricos en Ecuaciones Diferenciales, curso 2026-2027."
    )
    document.add_paragraph(
        "Repositorio MiniPDE: " + URL
    )

    document.add_heading("10. Anexos", level=1)
    document.add_paragraph(
        "Comandos reproducibles:\n"
        "python -m pip install -e \".[dev]\"\n"
        "python -m pytest -q\n"
        "python examples/activity1_diffusion.py"
    )

    output = REPORT_DIR / "actividad1.docx"
    document.save(output)
    return output


def make_pdf(results):
    styles = getSampleStyleSheet()
    output = REPORT_DIR / "actividad1.pdf"
    pdf = SimpleDocTemplate(
        str(output),
        pagesize=A4,
        rightMargin=1.7 * cm,
        leftMargin=1.7 * cm,
        topMargin=1.5 * cm,
        bottomMargin=1.5 * cm,
    )
    story = []
    story.append(Paragraph("ACTIVIDAD 1", styles["Title"]))
    story.append(Paragraph(
        "Difusión estacionaria con conductividad variable",
        styles["Heading1"],
    ))
    story.append(Spacer(1, 20))
    story.append(Paragraph("Nombre del estudiante: __________________", styles["Normal"]))
    story.append(Paragraph("Métodos Numéricos en Ecuaciones Diferenciales", styles["Normal"]))
    story.append(Paragraph("Curso 2026-2027", styles["Normal"]))
    story.append(Paragraph("Repositorio: " + URL, styles["Normal"]))
    story.append(Paragraph("Hash corto del commit utilizado: " + COMMIT, styles["Normal"]))
    story.append(PageBreak())

    story.append(Paragraph("Índice", styles["Heading1"]))
    for item in (
        "1. Resumen",
        "2. Formulación y supuestos",
        "3. Discretización",
        "4. Implementación",
        "5. Verificación",
        "6. Resultados",
        "7. Conclusiones",
        "8. Declaración de IA",
        "9. Referencias",
    ):
        story.append(Paragraph(item, styles["Normal"]))
    story.append(PageBreak())

    story.append(Paragraph("1. Resumen", styles["Heading1"]))
    story.append(Paragraph(
        "Se desarrolló un solver reproducible para la difusión estacionaria "
        "unidimensional con conductividad variable. Se ensambló el operador "
        "conservativo mediante media armónica y se resolvió un sistema "
        "tridiagonal con Dirichlet y Robin. Una solución manufacturada permitió "
        "estudiar errores y orden en cuatro mallas. Los órdenes observados "
        "resultaron cercanos a 2 y los residuos cercanos a 10^-11.",
        styles["Normal"],
    ))
    story.append(Paragraph("2. Formulación del problema y supuestos", styles["Heading1"]))
    story.append(Paragraph(
        "Dominio L=1 m. Ecuación -(k(x)u'(x))'=q(x). u(0)=u0 y "
        "-k(L)u'(L)=h(u(L)-u∞). El caso manufacturado usa "
        "u(x)=1+0.1x+0.2sen(πx), k(x)=1+0.5x+0.2sen(πx) y "
        "q=-(k'u'+ku''). El caso físico usa k(x)=2+0.8tanh[5(x-0.5)] "
        "y q(x)=120exp[-40(x-0.65)^2].",
        styles["Normal"],
    ))
    story.append(PageBreak())

    story.append(Paragraph("3. Discretización y fronteras", styles["Heading1"]))
    story.append(Paragraph(
        "Sobre x_i=i h se calculan k_{i+1/2}=2k_i k_{i+1}/(k_i+k_{i+1}). "
        "El nodo interior satisface "
        "-k_- h^-2 u_{i-1}+ (k_-+k_+)h^-2 u_i-k_+h^-2u_{i+1}=q_i.",
        styles["Normal"],
    ))
    story.append(Paragraph(
        "La fila izquierda impone u0. La derecha usa "
        "k/h u_{N-2}-(k/h+h)u_{N-1}=-h u∞.",
        styles["Normal"],
    ))
    story.append(Paragraph("4. Implementación y resolución", styles["Heading1"]))
    story.append(Paragraph(
        "Los módulos separan malla, BC, ensamblaje y resolución. "
        "Se incluyen validaciones de tamaño, finitud y positividad. "
        "El sistema se resuelve por Thomas, con contraste disponible "
        "mediante NumPy y SciPy.",
        styles["Normal"],
    ))
    story.append(PageBreak())

    story.append(Paragraph("5. Verificación", styles["Heading1"]))
    story.append(Paragraph(
        "Pruebas: ensamblaje tridiagonal, Dirichlet-Robin y caso de referencia."
        " Normas Linf y L2 discreta. Orden p=log(Eh/Eh/2)/log 2."
        " Residuo ||Au-b||∞ y defecto de balance global.",
        styles["Normal"],
    ))
    story.append(Paragraph("6. Resultados", styles["Heading1"]))

    table_data = [["N", "h", "Linf", "L2", "p Linf", "p L2", "Residuo", "Balance"]]
    for row in results:
        table_data.append([
            row["N"],
            f'{float(row["h"]):.5f}',
            f'{float(row["Error Linf"]):.3e}',
            f'{float(row["Error L2"]):.3e}',
            "—" if row["p Linf"] == "nan" else f'{float(row["p Linf"]):.3f}',
            "—" if row["p L2"] == "nan" else f'{float(row["p L2"]):.3f}',
            f'{float(row["Residuo"]):.3e}',
            f'{float(row["Balance"]):.3e}',
        ])
    table = Table(table_data, repeatRows=1)
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1f3b64")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 7),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
    ]))
    story.append(table)
    story.append(Spacer(1, 10))
    story.append(Image(
        str(FIGURES_DIR / "actividad1_convergencia.png"),
        width=16 * cm,
        height=10.5 * cm,
    ))
    story.append(Paragraph("Figura 1. Convergencia log-log.", styles["Normal"]))
    story.append(PageBreak())

    story.append(Image(
        str(FIGURES_DIR / "actividad1_solucion_manufacturada.png"),
        width=16 * cm,
        height=10.5 * cm,
    ))
    story.append(Paragraph("Figura 2. Solución exacta y numérica.", styles["Normal"]))
    story.append(Image(
        str(FIGURES_DIR / "actividad1_caso_fisico.png"),
        width=16 * cm,
        height=10.5 * cm,
    ))
    story.append(Paragraph("Figura 3. Caso físico.", styles["Normal"]))
    story.append(PageBreak())

    story.append(Paragraph("Discusión cuantitativa", styles["Heading1"]))
    story.append(Paragraph(
        "Al duplicar la resolución, el error Linf pasa de 4.02e-4 a "
        "6.22e-6 entre las mallas de 21 y 161 nodos. El orden Linf se mantiene "
        "aproximadamente entre 2.001 y 2.009; el L2 entre 2.004 y 2.020.",
        styles["Normal"],
    ))
    story.append(Paragraph(
        "La malla más fina no reduce el residuo en forma monótona, pues el residual absoluto "
        "aumenta en una escala próxima a 10^-11 debido a que el sistema usa "
        "coeficientes h^-2 y a errores de redondeo. Esto no invalida el "
        "ensamblaje: el residual relativo sigue siendo muy pequeño y el "
        "error exacto confirma el régimen asintótico.",
        styles["Normal"],
    ))
    story.append(Paragraph(
        "El defecto de balance disminuye desde 6.86e-4 hasta 9.32e-6."
        " Su reducción aproximadamente cuádruple al duplicar la resolución "
        "también respalda el segundo orden.",
        styles["Normal"],
    ))
    story.append(PageBreak())

    story.append(Paragraph("7. Conclusiones y limitaciones", styles["Heading1"]))
    story.append(Paragraph(
        "Los resultados confirman orden cercano a 2 en Linf y L2. "
        "El residuo no supera 1.9e-11 y el defecto de balance disminuye "
        "por un factor aproximado de cuatro al duplicar la resolución.",
        styles["Normal"],
    ))
    story.append(Paragraph(
        "Se utilizaron malla uniforme y derivada Robin hacia atrás. "
        "Como mejoras se propone volúmenes finitos más generales, "
        "mallas no uniformes y Robin de mayor precisión.",
        styles["Normal"],
    ))
    story.append(Paragraph("8. Declaración de uso de IA", styles["Heading1"]))
    story.append(Paragraph(
        "Se usó Microsoft Copilot/Copilot CLI para estructura, módulos,"
        " tests, ejemplo e informe. Las ecuaciones y decisiones fueron"
        " validadas con pytest y la ejecución del ejemplo reproducible.",
        styles["Normal"],
    ))
    story.append(Paragraph("9. Referencias", styles["Heading1"]))
    story.append(Paragraph(
        "Actividad 1. Difusión estacionaria con conductividad variable."
        " Métodos Numéricos en Ecuaciones Diferenciales, 2026-2027.",
        styles["Normal"],
    ))
    story.append(Paragraph("Repositorio: " + URL, styles["Normal"]))
    story.append(PageBreak())

    story.append(Paragraph("Anexo A. Comandos reproducibles", styles["Heading1"]))
    for command in (
        'python -m pip install -e ".[dev]"',
        "python -m pytest -q",
        "python examples/activity1_diffusion.py",
    ):
        story.append(Paragraph(command, styles["Code"]))

    pdf.build(story)
    return output


if __name__ == "__main__":
    results = read_results()
    word = make_word(results)
    pdf = make_pdf(results)
    print(word)
    print(pdf)
