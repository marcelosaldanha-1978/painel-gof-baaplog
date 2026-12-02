"""Informação complementar: o «Item Informação» é texto livre com CPF de pessoa física; o motor mascara ao ler
(espelho do painel-gof-df, PR #10; P-022 do PAINEL GOF DF). Dados SINTÉTICOS: nomes e CPF fictícios de exemplo."""
import gof_ponte_tg as pt

TSV = "\n".join([
    "PAINEL-CONF-NE Informacao Complementar (v1.0)\t\t\t\t\t\t\t\t\t",
    "Ano\tUG\t\tModalidade\t\tNE\tNE - Informação Complementar\tItem Informação\t23\tTotal",
    "2026\t160071\tX\t05\tPREGAO\t160071000012026NE000101\t12345678901234567 - UASG MINUTA: 160071\t"
    "PE 90001/2025 UASG 160071 DIARIA FULANO FICTICIO 52998224725\t100\t1234.56",
    "2026\t160071\tX\t08\tDISPENSA\t160071000012026NE000102\tSEM INFORMACAO\tAJUDA FICTICIO CPF 111.444.777-35\t0\t10",
])


def test_ler_info_mascara_cpf_e_preserva_chave_e_citacao():
    info = pt.ler_info(TSV)
    a, b = info["160071000012026NE000101"], info["160071000012026NE000102"]
    assert a["desc"] == "PE 90001/2025 UASG 160071 DIARIA FULANO FICTICIO ***.982.247-**"
    assert "***.444.777-**" in b["desc"]
    assert a["chave"] == "12345678901234567 - UASG MINUTA: 160071"
