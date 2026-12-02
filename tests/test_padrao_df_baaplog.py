# -*- coding: utf-8 -*-
"""Painel da BaApLog no padrão do painel-gof-df (decisão do usuário, 02/12/2026): o que é só da BaApLog fica no config.
Dados FICTÍCIOS; nenhum nome de pessoa real."""
import base64
import io
import json

import gof_config as cfg
import gof_painel as gp
import gof_ponte_tg as pt
import pytest
import test_apresentacao as T
from test_ponte_tg import NE1, NE2, emissao


def test_brasoes_da_baaplog_com_icone_e_extras():
    br = json.loads(cfg.brasoes_caminho().read_text(encoding="utf-8"))
    for nome in cfg.ordem_rotulos() + ["Cia Cmdo", "HCmp", "_icone", "_apple"]:
        assert br[nome].startswith("data:image/png;base64,"), nome
    Image = pytest.importorskip("PIL.Image")
    tam = {k: Image.open(io.BytesIO(base64.b64decode(br[k].split(",", 1)[1]))).size for k in ("_icone", "_apple")}
    assert tam == {"_icone": (64, 64), "_apple": (180, 180)}
    # Cia Cmdo e HCmp acompanham a UG do Cmdo BaApLog, sem virar OMDS
    assert cfg.brasoes_extras() == {"Cmdo BaApLog": ["Cia Cmdo", "HCmp"]}
    assert "Cia Cmdo" not in cfg.ordem_rotulos() and "HCmp" not in cfg.ordem_rotulos()
    h = gp.render_html({"meta": {}})
    assert 'var EXTRAS={"Cmdo BaApLog":["Cia Cmdo", "HCmp"]};' in h
    assert "BR._icone" in h and "BR._apple" in h


@pytest.mark.dados_baaplog
def test_sem_comparacao_com_a_1a_rm():
    assert cfg.referencia_regional() is None
    regua = json.loads((cfg.RAIZ / "dados" / "encerramento" / "regua.json").read_text(encoding="utf-8"))
    assert "referencia_1rm" not in regua


def test_assinatura_e_ponte_do_config_na_fonte_da_liquidacao():
    assert cfg.nome_assinatura("execucao_por_ne") == "GOF-BaApLog-CONF-Emissao 5229 x execucao 6229 por NE 2026"
    assert cfg.nome_ponte() == "ponte do TG da BaApLog"
    assert "P-041" not in gp.fonte_liquidacao()


def _liq_sem_arquivo_de_favorecido():
    """Ponte da BaApLog de hoje: corta o favorecido; o arquivo <dia>_favorecido_por_ne.tsv não existe."""
    txt = emissao(["160238", "BASE", NE1, "02/01/2026", "1000,00", "0", "0", "600,00", "0", "400,00", "0"],
                  ["160238", "BASE", NE2, "02/10/2026", "500,00", "0", "0", "250,00", "0", "250,00", "0"])
    return pt.liquidacao(pt.agregar_emissao(txt), "2026-12-01", favorecidos={})  # carregar_favorecidos sem o arquivo


def test_listas_sem_arquivo_de_favorecido_saem_sem_favorecido():
    r = _liq_sem_arquivo_de_favorecido()
    assert [x["ne"] for x in r["por_ne"]] == [NE1, NE2]
    assert all(x["favorecido"] == "" and x["documento"] == "" for x in r["por_ne"])
    assert r["ressalva_favorecido"] == "2 de 2 NE a liquidar sem favorecido no arquivo da ponte"


def test_pagina_sem_favorecido_nao_quebra(tmp_path):
    sync = pytest.importorskip("playwright.sync_api")
    dados = T._pagina(n_liq=3, n_rp=2)
    for x in dados["liquidacao"]["por_ne"] + dados["rp_por_ano"]["por_ne"]:
        x.pop("favorecido", None)
        x.pop("documento", None)
        x.pop("objeto", None)
    p = tmp_path / "index.html"
    p.write_text(gp.render_html(dados), encoding="utf-8")
    try:
        with sync.sync_playwright() as pw:
            nav = pw.chromium.launch()
            try:
                pg = nav.new_page(viewport={"width": 390, "height": 844})
                erros = []
                pg.on("pageerror", lambda e: erros.append(str(e)))
                pg.goto(p.as_uri())
                pg.evaluate("document.querySelectorAll('details').forEach(d=>d.open=true)")
                b = pg.locator("#aliqne .neb").first
                b.click()
                det = pg.locator("#" + b.get_attribute("aria-controls")).inner_text()
                assert not erros
                # brasão no título de cada tabela de restos a pagar, também com chave ≠ rótulo (1oDSup, DCMun, BaApLog)
                assert pg.evaluate("document.querySelectorAll('#rpano h3.cb img.brm').length") == 6
                assert "objeto não disponível" in det and "Favorecido" in det and "—" in det
                sw, cw = pg.evaluate("[document.documentElement.scrollWidth, document.documentElement.clientWidth]")
                assert sw <= cw
            finally:
                nav.close()
    except sync.Error as e:
        pytest.skip("navegador indisponível: %s" % e)
