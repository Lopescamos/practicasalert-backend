from __future__ import annotations

import httpx
import respx

from scraper.infrastructure.sources.bumeran.bumeran_source import BumeranSource
from scraper.infrastructure.sources.practicas_pe.practicas_pe_source import PracticasPeSource

PRACTICAS_HTML = """
<html><body>
  <article class="job"><a href="/oferta/1"><h2>Practicante de Datos</h2></a>
    <span class="company">Acme SAC</span><p>Python y SQL</p></article>
  <article class="job"><h2>Sin link</h2><span class="company">X</span></article>
  <div class="job-card"><a href="https://www.practicas.pe/oferta/2"><h3>Analista BI</h3></a>
    <span class="empresa">Beta</span></div>
</body></html>
"""

BUMERAN_HTML = """
<html><body>
  <div data-id-aviso="1"><a href="/empleos/practicante-python.html">
    <h2>Practicante Python</h2></a><h3>Gamma</h3></div>
</body></html>
"""


def _factory():
    return httpx.AsyncClient(timeout=5)


def test_practicas_pe_parser_is_tolerant() -> None:
    listings = PracticasPeSource("https://www.practicas.pe/t", _factory).parse(PRACTICAS_HTML)
    assert [(item.titulo, item.empresa) for item in listings] == [
        ("Practicante de Datos", "Acme SAC"),
        ("Analista BI", "Beta"),
    ]
    assert listings[0].url == "https://www.practicas.pe/oferta/1"
    assert listings[0].descripcion == "Python y SQL"


@respx.mock
async def test_bumeran_fetch_resolves_relative_urls() -> None:
    url = "https://www.bumeran.com.pe/empleos-practicantes.html"
    respx.get(url).mock(return_value=httpx.Response(200, text=BUMERAN_HTML))
    listings = await BumeranSource(url, _factory).fetch()
    assert listings[0].url == "https://www.bumeran.com.pe/empleos/practicante-python.html"
    assert listings[0].empresa == "Gamma"
