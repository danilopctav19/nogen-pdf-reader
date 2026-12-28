"""Uso: python diagnostico.py arquivo.pdf"""
import platform
import sys

try:
    import pymupdf as fitz
except ImportError:
    import fitz
try:
    from PySide2.QtGui import QGuiApplication, QPixmap
except ImportError:
    from PySide6.QtGui import QGuiApplication, QPixmap

app = QGuiApplication(sys.argv)
print(platform.platform(), platform.architecture()[0], sys.version)
print("PyMuPDF:", fitz.VersionBind)

doc = fitz.open(sys.argv[1])
pix = doc.load_page(0).get_pixmap()
dados = pix.samples
print("Tamanho:", pix.width, "x", pix.height)
print("MuPDF desenhou algo:", min(dados) != max(dados))
print("Avisos do MuPDF:", fitz.TOOLS.mupdf_warnings() or "nenhum")
pix.save("teste_mupdf.png")

qt = QPixmap()
print("Qt leu o PNG:", qt.loadFromData(pix.tobytes("png")))
print("Qt salvou:", qt.save("teste_qt.png"))
