# -*- coding: utf-8 -*-
"""
Gera o projeto "Meitheal v3" (PBIP, 8 páginas): navegação e filtros num trilho à esquerda, ícones de RH, fundo com textura.

- Usa o modelo semântico e os helpers de gerar_pbip.py (partes 0 a 2) e as medidas de medidas_v3.py.
- O fundo de cada página é um PNG 2560×1440 feito de HTML (design/fundos_v3); os visuais ficam transparentes por cima.
- O título da página é uma medida e muda com os filtros. Os títulos dos gráficos descrevem, não concluem.
Tem .Report e .SemanticModel próprios: não toca na v2. Rodar com o "Meitheal v3" fechado.
"""
import pathlib, subprocess, os, re, shutil

AQUI = pathlib.Path(__file__).resolve().parent
fonte = (AQUI / "gerar_pbip.py").read_text(encoding="utf-8")
cabeca = fonte.split("# --- 3. Páginas")[0]
cabeca = cabeca.replace('NOME = "Meitheal People Analytics"', 'NOME = "Meitheal v3"', 1)
cabeca = cabeca.replace('tabela_csv(F, "Uma linha', 'med += MED_V3\nZERO = ("Taxa de saída", "Taxa com 161–190 h", "Saídas lamentáveis", "Ativos em risco alto ou crítico", "Ativos em nível crítico")  # recorte sem casos mostra 0, não (Blank)\nmed = [(m[0], m[1], "IF ( NOT ISBLANK ( [Colaboradores] ), " + m[2] + " + 0 )", *m[3:]) if m[1] in ZERO else m for m in med]\ntabela_csv(F, "Uma linha', 1)

MED_V3 = (AQUI / "medidas_v3.py").read_text(encoding="utf-8")
cabeca = cabeca.replace("med = [\n", MED_V3 + "\nmed = [\n", 1)

# Todas as medidas numa tabela própria, "_Medidas", em pastas na ordem da narrativa
def _troca(a, b):
    global cabeca
    assert cabeca.count(a) == 1, (cabeca.count(a), a); cabeca = cabeca.replace(a, b)
_troca("def _medidas(L, tab, medidas):\n", """TODAS = []
PASTAS = {"0 Tamanho (sim)": "0 Tamanho", "Método": "7 Método", "Textos": "8 Textos e cores"}
def _medidas(L, tab, medidas):
    if tab != "_Medidas":
        TODAS.extend(("8 Textos e cores" if m[1].startswith("Cor ·") else PASTAS.get(m[0], m[0]), *m[1:]) for m in medidas); return
""")
_troca('(DEF / "model.tmdl").write_text(', """tabela_calc("_Medidas", "Todas as medidas do relatório, em pastas.", 'ROW ( "Medidas", "" )', [("Medidas", S, None)], TODAS, ocultas=("Medidas",))
TABELAS.insert(0, TABELAS.pop())
(DEF / "model.tmdl").write_text(""")
_troca('if t != "dMes"]', 'if t not in ("dMes", "_Medidas")]')
_troca('def medida(t, m): return {"Measure": {"Expression": {"SourceRef": {"Entity": t}}', 'def medida(t, m): return {"Measure": {"Expression": {"SourceRef": {"Entity": "_Medidas"}}')
_troca('"queryRef": f"{t}.{nome}" if tipo != "a"', '"queryRef": f"_Medidas.{nome}" if tipo == "m" else f"{t}.{nome}" if tipo != "a"')
_troca('"selector": {"metadata": f"{t}.{m}"}', '"selector": {"metadata": f"_Medidas.{m}"}')
exec(compile(cabeca, "gerar_pbip(cabeça)", "exec"))

def coluna_m(tabela, nome, expr, tipo=("text", "string", None)):
    """Acrescenta ao TMDL uma coluna calculada no Power Query (nomes curtos para legendas e eixos)."""
    f = DEF / "tables" / f"{tabela}.tmdl"; x = f.read_text(encoding="utf-8")
    ant = "Curto" if "    Curto = " in x else "Tipos"; novo = "Curto2" if ant == "Curto" else "Curto"
    fim = f"\n\t\t\t\tin\n\t\t\t\t    {ant}"; part = f"\tpartition {_q(tabela)} = m"
    assert x.count(fim) == 1 and x.count(part) == 1
    x = x.replace(fim, f",\n\t\t\t\t    {novo} = Table.AddColumn({ant}, \"{nome}\", each {expr}, type {tipo[0]})\n\t\t\t\tin\n\t\t\t\t    {novo}")
    L = []; _colunas(L, tabela, [(nome, tipo[1], tipo[2])], {}, (), lambda c: c)
    f.write_text(x.replace(part, "\n".join(L) + "\n" + part), encoding="utf-8")

coluna_m(F, "Perfil", 'if [#"Perfil de saída"] = null then null else Text.BeforeDelimiter([#"Perfil de saída"], " ")')
coluna_m(F, "Satisfação (faixa)", 'if [Satisfação] = null then null else List.Min({9, Number.RoundDown(Number.Round([Satisfação] * 100) / 10)}) / 10', ("number", N, "0.0"))
coluna_m("pyDescartadas", "Grupo", 'Text.BeforeDelimiter([Teste], " vs")')
coluna_m("pyCenarios", "Ação", 'Text.BeforeDelimiter(Text.BeforeDelimiter([Alavanca], " ("), " com ")')

# ------------------------------------------------------------------------------------------------
# Sistema visual v3
TRILHO = 216
ICONES = {  # ícones lineares próprios, viewBox 24
 "o_caso": '<path d="M3 11.5 12 4l9 7.5"/><path d="M5.5 10v10h13V10"/><path d="M10 20v-5h4v5"/>',
 "ato1_tamanho": '<circle cx="9" cy="8" r="3.2"/><path d="M3 20c0-3.3 2.7-6 6-6s6 2.7 6 6"/><circle cx="17" cy="9" r="2.5"/><path d="M16.5 14.2c2.6.5 4.5 2.8 4.5 5.8"/>',
 "ato2_quem_sai": '<circle cx="10" cy="8" r="3.5"/><path d="M3 20c0-3.9 3.1-7 7-7 1.7 0 3.2.6 4.4 1.6"/><path d="M16 17h6"/>',
 "ato3_por_que": '<path d="M7 3h10M7 21h10"/><path d="M8 3c0 4 4 6 4 9s-4 5-4 9M16 3c0 4-4 6-4 9s4 5 4 9"/>',
 "ato4_custo": '<ellipse cx="12" cy="6" rx="7" ry="3"/><path d="M5 6v6c0 1.7 3.1 3 7 3s7-1.3 7-3V6"/><path d="M5 12v6c0 1.7 3.1 3 7 3s7-1.3 7-3v-6"/>',
 "ato5_quem_agir": '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1.3"/>',
 "ato6_plano": '<path d="M3 19l6-6 4 4 8-9"/><path d="M15 8h6v6"/>',
 "metodo": '<path d="M5 4h11a3 3 0 0 1 3 3v13H8a3 3 0 0 1-3-3z"/><path d="M5 17a3 3 0 0 1 3-3h11"/>',
 "estrela": '<path d="M12 3.5l2.6 5.4 5.9.8-4.3 4.1 1 5.9-5.2-2.8-5.2 2.8 1-5.9L3.5 9.7l5.9-.8z"/>',
 "alerta": '<path d="M12 4l9 16H3z"/><path d="M12 10v4.5M12 17.3v.2"/>',
 "porta": '<path d="M13 4H5v16h8"/><path d="M10 12h11M17 8l4 4-4 4"/>',
 "balanca": '<path d="M12 4v16M6 20h12M4 8h16"/><path d="M7 8l-3 6a3 3 0 0 0 6 0zM17 8l-3 6a3 3 0 0 0 6 0z"/>',
 "relogio": '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
 "carteira": '<rect x="3" y="6" width="18" height="13" rx="2"/><path d="M3 10h18"/><circle cx="16.5" cy="14.5" r="1.2"/>',
}
NAV_Y0, NAV_H = 112, 40

def svg_icone(k, cor, tam=18):
    return f'<svg width="{tam}" height="{tam}" viewBox="0 0 24 24" fill="none" stroke="{cor}" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round">{ICONES[k]}</svg>'

LOGO_BRANCO = open(V2 / "design" / "logo_meitheal_icone.svg", encoding="utf-8").read().replace("#7C3AED", "#FFFFFF").replace("#5B21B6", "#A78BFA")

# Aviso do rodapé: diz o que é simulado em cada página (substitui o antigo "(sim)" repetido nos rótulos)
NOTAS = {"o_caso": "turnover, custos e datas são simulados · ver Método",
         "ato1_tamanho": "datas, contratações e tipo de saída são simulados · ver Método",
         "ato4_custo": "salários, custos e datas são simulados · ver Método",
         "ato6_plano": "investimento, economia e retorno são estimativas simuladas · ver Método",
         "metodo": "base pública e sintética, com uma camada simulada"}

def html_fundo(pagina_ativa, cartoes, kpis_icones, sobrancelha, tem_filtro=True):
    filtros = f'<div class="sec" style="top:{NAV_Y0 + len(PAGS)*NAV_H + 16}px">FILTROS</div>' if tem_filtro else ''
    nav = ""
    for i, (nome, rot) in enumerate(PAGS):
        y = NAV_Y0 + i * NAV_H
        ativo = nome == pagina_ativa
        nav += (f'<div class="nav{" ativo" if ativo else ""}" style="top:{y}px">'
                f'{svg_icone(nome, "#FFFFFF" if ativo else "#B9AEDB")}<span>{rot}</span>'
                f'{"<i></i>" if ativo else ""}</div>')
    cards = "".join(f'<div class="card" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px"></div>' for x, y, w, h in cartoes)
    ic = "".join(f'<div class="ic" style="left:{x}px;top:{y}px">{svg_icone(k, ROXO, 20)}</div>' for k, x, y in kpis_icones)
    return f'''<!DOCTYPE html><html><head><meta charset="utf-8"><style>
@import url('https://fonts.googleapis.com/css2?family=Poppins:wght@400;500;600;700&display=swap');
*{{margin:0;padding:0;box-sizing:border-box}} html,body{{width:1280px;height:720px;overflow:hidden;font-family:Poppins,sans-serif}}
.main{{position:absolute;left:{TRILHO}px;top:0;right:0;bottom:0;background:#F5F4FA;
 background-image:radial-gradient(circle,#D9D3EE 1px,transparent 1.2px);background-size:16px 16px;overflow:hidden}}
.main:before{{content:"";position:absolute;right:-180px;top:-220px;width:620px;height:620px;border-radius:50%;
 background:radial-gradient(circle,rgba(167,139,250,.22),rgba(167,139,250,0) 65%)}}
.aneis{{position:absolute;right:-120px;bottom:-160px;width:520px;height:520px;border-radius:50%;
 background:repeating-radial-gradient(circle,rgba(124,58,237,.07) 0 1px,transparent 1px 22px)}}
.trilho{{position:absolute;left:0;top:0;width:{TRILHO}px;height:720px;background:linear-gradient(180deg,#160B2E 0%,#241047 55%,#2E1563 100%)}}
.trilho:after{{content:"";position:absolute;inset:0;background-image:radial-gradient(circle,rgba(255,255,255,.06) 1px,transparent 1.2px);background-size:14px 14px}}
.logo{{position:absolute;left:20px;top:26px;display:flex;align-items:center;gap:10px;color:#fff}}
.logo b{{font-size:21px;font-weight:700;letter-spacing:-.3px;display:block;line-height:1}}
.logo small{{font-size:7.5px;letter-spacing:1.6px;color:#B9AEDB;display:block;margin-top:4px}}
.sec{{position:absolute;left:24px;font-size:9px;letter-spacing:1.8px;color:#8B7FB8;font-weight:600}}
.nav{{position:absolute;left:12px;width:{TRILHO-24}px;height:{NAV_H-6}px;border-radius:9px;display:flex;align-items:center;gap:12px;padding-left:12px;color:#C9C0E6;font-size:12.5px;z-index:2}}
.nav.ativo{{background:rgba(167,139,250,.20);color:#fff;font-weight:600}}
.nav.ativo i{{position:absolute;right:12px;width:7px;height:7px;border-radius:50%;background:#22D3EE}}
.ass{{position:absolute;left:24px;bottom:18px;font-size:9px;color:#8B7FB8;z-index:2;line-height:1.5}}
.card{{position:absolute;background:#fff;border-radius:14px;box-shadow:0 1px 2px rgba(15,15,26,.04),0 6px 18px rgba(91,33,182,.06);border:1px solid #ECE9F6}}
.ic{{position:absolute;width:40px;height:40px;border-radius:12px;background:#F1EBFE;display:flex;align-items:center;justify-content:center}}
.sob{{position:absolute;left:{TRILHO+24}px;top:22px;font-size:10px;letter-spacing:2px;color:{ROXO};font-weight:600}}
.nota{{position:absolute;right:24px;bottom:8px;font-size:8.5px;color:#8A8AA0}}
</style></head><body>
<div class="main"><div class="aneis"></div></div>
<div class="trilho"></div>
<div class="logo">{LOGO_BRANCO.replace('width="44" height="44"', 'width="36" height="36"')}<div><b>meitheal</b><small>PEOPLE ANALYTICS · IRELAND</small></div></div>
<div class="sec" style="top:{NAV_Y0-22}px">NAVEGAÇÃO</div>{nav}
{filtros}
<div class="ass">Lucas Delfino<br>Data Analytics &amp; BI</div>
<div class="sob">{sobrancelha}</div>
{cards}{ic}
<div class="nota">Meitheal é fictícia · {NOTAS.get(pagina_ativa, "dados de base pública e sintética")}</div>
</body></html>'''

EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
def render_png(html, nome):
    pasta = V2 / "design" / "fundos_v3"; pasta.mkdir(exist_ok=True)
    h = pasta / f"{nome}.html"; h.write_text(html, encoding="utf-8")
    png = pasta / f"{nome}.png"
    if png.exists(): png.unlink()
    subprocess.run([EDGE, "--headless=new", "--disable-gpu", f"--user-data-dir={os.environ['TEMP']}\\edgeshot", "--hide-scrollbars",
                    "--window-size=1280,720", "--force-device-scale-factor=2", "--virtual-time-budget=4000", f"--screenshot={png}", h.as_uri()],
                   check=True, timeout=90)
    return png

def fundo_pagina(pg, png):
    item = png.name
    shutil.copyfile(png, RP / "StaticResources" / "RegisteredResources" / item)
    rj = RP / "definition" / "report.json"
    import json as _j
    r = _j.loads(rj.read_text(encoding="utf-8"))
    r["resourcePackages"][1]["items"].append({"name": item, "path": item, "type": "Image"})
    rj.write_text(_j.dumps(r, ensure_ascii=False, indent=2), encoding="utf-8")
    pg.fundo_img = item

_gravar_antigo = Pagina.gravar
def _gravar(self):
    _gravar_antigo(self)
    if getattr(self, "fundo_img", None):
        pj = RP / "definition" / "pages" / self.nome / "page.json"
        import json as _j
        o = _j.loads(pj.read_text(encoding="utf-8"))
        o["objects"]["background"] = [{"properties": {"image": {"image": {
            "name": s(self.fundo_img),
            "url": {"expr": {"ResourcePackageItem": {"PackageName": "RegisteredResources", "PackageType": 1, "ItemName": self.fundo_img}}},
            "scaling": s("Fit")}}, "transparency": d(0)}}]
        pj.write_text(_j.dumps(o, ensure_ascii=False, indent=2), encoding="utf-8")
Pagina.gravar = _gravar

def transparente(v):
    """Tira fundo e borda do visual (o cartão está desenhado no PNG)."""
    vco = v["visual"].setdefault("visualContainerObjects", {})
    vco["background"] = [{"properties": {"show": b(False)}}]
    vco["border"] = [{"properties": {"show": b(False)}}]
    return v

def trilho(pg):
    for i, (nome, rot) in enumerate(PAGS):
        if nome != pg.nome:
            botao(pg, f"nav_{nome}", 12, NAV_Y0 + i * NAV_H, TRILHO - 24, NAV_H - 6, nome)
    yf = NAV_Y0 + len(PAGS) * NAV_H + 34
    for j, (c, ent) in enumerate(pg.filtros):
        cen = c == "Cenário"
        seletor(pg, f"f_{j}", 20, yf + j * 62, TRILHO - 40, 54, ent, c, c, sync=not cen, unico=cen, padrao="Base" if cen else None)
        o = pg.visuais[-1]["visual"]["objects"]
        o["header"] = [{"properties": {"show": b(True), "fontColor": cor("#C9C0E6"), "fontFamily": s(FONTE), "textSize": d(8)}}]
        o["items"] = [{"properties": {"fontColor": cor("#FFFFFF"), "fontFamily": s(FONTE), "textSize": d(9.5), "background": cor("#2E1A5C")}}]

def texto_dinamico(pg, nome, x, y, w, h, med_txt, tam, cor_txt, negrito=True):
    """Medida de texto alinhada à esquerda (o card clássico só centraliza): botão sem ação, com o texto vindo da medida."""
    pg.add(nome, x, y, w, h, {"visualType": "actionButton",
        "objects": {"icon": [{"properties": {"show": b(False)}}], "fill": [{"properties": {"show": b(False)}}], "outline": [{"properties": {"show": b(False)}}],
                    "text": [{"properties": {"show": b(True)}},
                             {"properties": {"text": {"expr": medida(F, med_txt)}, "fontColor": cor(cor_txt), "fontSize": d(tam), "fontFamily": s(FONTE), "bold": b(negrito),
                                             "horizontalAlignment": s("left"), "verticalAlignment": s("middle"), "leftMargin": d(0)}, "selector": {"id": "default"}}]},
        "visualContainerObjects": caixa(fundo=None, borda=False, pad={"top": 0, "bottom": 0, "left": 0, "right": 0}), "drillFilterOtherVisuals": True})

def kpi_v3(pg, nome, x, y, w, h, medida, rotulo, sub):
    pg.texto(nome + "_rot", x + 64, y + 10, w - 70, 22, [{"al": "center", "runs": [(rotulo, 8, SEC, False)]}])
    pg.add(nome, x + 58, y + 30, w - 66, 34, {"visualType": "card", "query": {"queryState": {"Values": {"projections": [proj(F, medida)]}}},
        "objects": {"labels": [{"properties": {"color": cor(ROXO_P), "fontSize": d(20), "fontFamily": s(FONTE), "labelDisplayUnits": d(1)}}],
                    "categoryLabels": [{"properties": {"show": b(False)}}]},
        "visualContainerObjects": caixa(fundo=None, borda=False, pad={"top": 0, "bottom": 0, "left": 0, "right": 0}), "drillFilterOtherVisuals": True})
    pg.texto(nome + "_sub", x + 64, y + 62, w - 70, 20, [{"al": "center", "runs": [(sub, 7, SEC, False)]}])

# ------------------------------------------------------------------------------------------------
# Peças das páginas
X0, W, G = TRILHO + 24, 1280 - TRILHO - 48, 12      # área útil 240 .. 1256
KY, KH, R2Y, R2H = 104, 84, 200, 262
R3Y = R2Y + R2H + G; R3H = 720 - R3Y - 28
LIL = "#B9A5F5"

def filtro_cat(ent, col, valores):
    return {"filters": [{"name": "filtro_fixo", "field": coluna(ent, col), "type": "Categorical",
        "filter": {"Version": 2, "From": [{"Name": "c", "Entity": ent, "Type": 0}], "Where": [{"Condition": {"In": {
            "Expressions": [{"Column": {"Expression": {"SourceRef": {"Source": "c"}}, "Property": col}}],
            "Values": [[{"Literal": {"Value": f"'{v}'"}}] for v in valores]}}}]}}]}

def sel_valor(ent, col, v):
    return {"data": [{"scopeId": {"Comparison": {"ComparisonKind": 0, "Left": coluna(ent, col), "Right": {"Literal": {"Value": f"'{v}'"}}}}}]}

class P3(Pagina):
    """Página v3: cartões desenhados no fundo, visuais transparentes por cima."""
    def __init__(self, nome, rotulo, sobrancelha, titulo_m, recorte_m="Recorte", filtros=(("Departamento", F), ("Faixa salarial", F))):
        super().__init__(nome, rotulo)
        self.sob, self.cartoes, self.icones, self.filtros = sobrancelha, [], [], filtros
        texto_dinamico(self, "titulo", X0, 36, W, 34, titulo_m, 15, ESC)
        texto_dinamico(self, "recorte", X0, 70, W, 22, recorte_m, 9, SEC, negrito=False)
    def kpis(self, itens):
        kw = (W - 3 * G) // 4
        for i, (m, rot, sub, ic) in enumerate(itens):
            x = X0 + i * (kw + G)
            self.cartoes.append((x, KY, kw, KH)); self.icones.append((ic, x + 14, KY + 22))
            kpi_v3(self, f"kpi{i}", x, KY, kw, KH, m, rot, sub)
    def linha_de(self, y, h, larguras):
        """Divide a linha nas proporções dadas e devolve as caixas internas dos visuais."""
        util, tot, x, cx = W - G * (len(larguras) - 1), sum(larguras), X0, []
        for i, l in enumerate(larguras):
            w = round(util * l / tot) if i < len(larguras) - 1 else X0 + W - x
            self.cartoes.append((x, y, w, h)); cx.append((x + 6, y + 4, w - 12, h - 8)); x += w + G
        return cx
    def fim(self):
        for v in self.visuais:
            if v["visual"]["visualType"] not in ("textbox", "actionButton", "slicer"): transparente(v)
        trilho(self)
        fundo_pagina(self, render_png(html_fundo(self.nome, self.cartoes, self.icones, self.sob, bool(self.filtros)), self.nome))
        self.gravar()

LEG = lambda pos, on=True: [{"properties": {"show": b(on), "position": s(pos), "showTitle": b(False), "labelColor": cor(SEC), "fontSize": d(8), "fontFamily": s(FONTE)}}]
CURINGA = {"data": [{"dataViewWildcard": {"matchingOption": 1}}]}

def bar(pg, nome, cx, tipo, cat, val, titulo, sub, cor_m=None, ordem=None, base=LIL):
    """Uma medida. val e cor_m: nome da medida em fColaboradores ou (tabela, medida)."""
    par = lambda m: m if isinstance(m, tuple) else (F, m)
    barras(pg, nome, *cx, tipo, cat, par(val), titulo, sub, cor_m=par(cor_m) if cor_m else None, ordem=ordem)
    o = pg.visuais[-1]["visual"]["objects"]; o["dataPoint"][0] = {"properties": {"fill": cor(base)}}
    if cat[1] in ("Departamento", "Grupo"):
        o["categoryAxis"][0]["properties"].update(fontSize=d(8)); o["labels"][0]["properties"]["fontSize"] = d(8)
        if tipo == COL:  # eixo de valor invisível: abre margem à esquerda para o primeiro nome não cortar
            o["valueAxis"][0]["properties"].update(show=b(True), labelColor=cor("#FFFFFF"))

def multi(pg, nome, cx, tipo, cat, vals, cores, titulo, sub, rot=True, escalar=False, sem_rot=()):
    """Várias medidas no mesmo gráfico. vals: (medida, rótulo). sem_rot: medidas sem rótulo de valor."""
    o = {"dataPoint": [{"properties": {"fill": cor(c)}, "selector": {"metadata": f"_Medidas.{m}"}} for (m, _), c in zip(vals, cores)],
         "valueAxis": [{"properties": {"show": b(not rot), "gridlineShow": b(not rot), "gridlineColor": cor("#EFEFF5"), **eixo()}}],
         "categoryAxis": [{"properties": {"axisType": s("Scalar" if escalar else "Categorical"), "maxMarginFactor": d(50), **eixo()}}],
         "legend": LEG("Top", len(vals) > 1), "labels": rotulos(rot) + [{"properties": {"showSeries": b(False)}, "selector": {"metadata": f"_Medidas.{m}"}} for m in sem_rot]}
    q = {"Y": {"projections": [proj(F, m, "m", r) for m, r in vals]}}
    if cat: q["Category"] = {"projections": [proj(cat[0], cat[1], "c", cat[2] if len(cat) > 2 else None)]}
    pg.add(nome, *cx, {"visualType": tipo, "query": {"queryState": q}, "objects": o, "visualContainerObjects": caixa(titulo, sub), "drillFilterOtherVisuals": True})

def serie(pg, nome, cx, tipo, cat, ser, val, cores, titulo, sub):
    """Barras empilhadas com uma coluna na legenda. cores: {valor: hex}."""
    pg.add(nome, *cx, {"visualType": tipo, "query": {"queryState": {
            "Category": {"projections": [proj(cat[0], cat[1], "c")]}, "Series": {"projections": [proj(ser[0], ser[1], "c")]},
            "Y": {"projections": [proj(F, val)]}}, "sortDefinition": {"sort": [{"field": medida(F, val), "direction": "Descending"}]}},
        "objects": {"dataPoint": [{"properties": {"fill": cor(c)}, "selector": sel_valor(ser[0], ser[1], v)} for v, c in cores.items()],
            "valueAxis": [{"properties": {"show": b(False), "gridlineShow": b(False), **eixo()}}],
            "totals": [{"properties": {"show": b(True), "color": cor(ESC), "fontSize": d(9), "fontFamily": s(FONTE)}}],
            "categoryAxis": [{"properties": {"axisType": s("Categorical"), "maxMarginFactor": d(40), **eixo(), "fontSize": d(8)}}],
            "legend": LEG("Top"), "labels": rotulos(False)},
        "visualContainerObjects": caixa(titulo, sub), "drillFilterOtherVisuals": True})

def rosca(pg, nome, cx, col, val, cores, titulo, sub):
    pg.add(nome, *cx, {"visualType": "donutChart", "query": {"queryState": {"Category": {"projections": [proj(F, col, "c", col.replace(" (sim)", ""))]}, "Y": {"projections": [proj(F, val)]}}},
        "objects": {"dataPoint": [{"properties": {"fill": cor(c)}, "selector": sel_valor(F, col, v)} for v, c in cores.items()],
            "slices": [{"properties": {"innerRadiusRatio": d(68)}}], "legend": LEG("Bottom"),
            "labels": [{"properties": {"show": b(True), "labelStyle": s("Percent of total"), "percentageLabelPrecision": d(0), "color": cor(ESC), "fontSize": d(9), "fontFamily": s(FONTE)}}]},
        "visualContainerObjects": caixa(titulo, sub), "drillFilterOtherVisuals": True})

def arvore(pg, nome, cx, cat, val, titulo, sub):
    """Mapa de árvore: cabe todas as áreas num cartão baixo. Tom mais escuro = área maior."""
    pg.add(nome, *cx, {"visualType": "treemap", "query": {"queryState": {"Group": {"projections": [proj(cat[0], cat[1], "c")]}, "Values": {"projections": [proj(F, val)]}}},
        "objects": {"dataPoint": [{"properties": {"fill": cor(ROXO)}}, {"properties": {"fill": cor_med(F, "Cor · Porte da área")}, "selector": CURINGA}],
            "legend": LEG("Top", False),
            "labels": [{"properties": {"show": b(True), "color": cor("#FFFFFF"), "fontSize": d(8), "fontFamily": s(FONTE), "labelDisplayUnits": d(1)}}],
            "categoryLabels": [{"properties": {"show": b(True), "color": cor("#FFFFFF"), "fontSize": d(8), "fontFamily": s(FONTE)}}]},
        "visualContainerObjects": caixa(titulo, sub), "drillFilterOtherVisuals": True})

def lin(pg, nome, cx, cat, val, titulo, sub):
    linha(pg, nome, *cx, cat, [(F, val)], titulo, sub, [ROXO])
    pg.visuais[-1]["visual"]["objects"]["labels"][0]["properties"].update(enableBackground=b(True), backgroundColor=cor("#FFFFFF"), backgroundTransparency=d(10), fontSize=d(8))

def dispersao(pg, cx):
    pg.add("disp", *cx, {"visualType": "scatterChart", "query": {"queryState": {
            "Category": {"projections": [proj(F, "ID", "c")]}, "Series": {"projections": [proj(F, "Situação", "c")]},
            "X": {"projections": [proj(F, "Satisfação média", rotulo="Satisfação")]}, "Y": {"projections": [proj(F, "Avaliação média", rotulo="Avaliação")]}}},
        "objects": {"dataPoint": [{"properties": {"fill": cor(c)}, "selector": sel_valor(F, "Situação", v)} for v, c in (("Saiu", ROXO), ("Ativo", "#DCD7EA"))],
            "valueAxis": [{"properties": {"show": b(True), "gridlineShow": b(False), "start": d(0.35), "end": d(1), **eixo()}}],
            "categoryAxis": [{"properties": {"show": b(True), "gridlineShow": b(False), "start": d(0), "end": d(1), **eixo()}}],
            "legend": LEG("Top", False), "bubbles": [{"properties": {"bubbleSize": d(-28)}}]},
        "visualContainerObjects": caixa("Satisfação × avaliação", "satisfação na horizontal · roxo: saiu"), "drillFilterOtherVisuals": True})
    pg.visuais[-1]["filterConfig"] = filtro_cat(F, "Origem", ["Base"])

def calor(pg, cx):
    pg.add("calor", *cx, {"visualType": "pivotTable", "query": {"queryState": {
            "Rows": {"projections": [proj(F, "Faixa de horas", "c", "Horas/mês")]}, "Columns": {"projections": [proj(F, "Projetos", "c")]},
            "Values": {"projections": [proj(F, "Taxa de saída (n ≥ 15)", rotulo="Saíram")]}},
            "sortDefinition": {"sort": [{"field": coluna(F, "Faixa de horas"), "direction": "Descending"}]}},
        "objects": {
            "values": [{"properties": {"backColor": cor_med(F, "Cor · Calor"), "fontColor": cor_med(F, "Cor · Calor texto"), "fontSize": d(8), "fontFamily": s(FONTE)},
                        "selector": {**CURINGA, "metadata": "_Medidas.Taxa de saída (n ≥ 15)"}},
                       {"properties": {"fontSize": d(8), "fontFamily": s(FONTE), "backColorPrimary": cor("#FFFFFF"), "backColorSecondary": cor("#FFFFFF")}}],
            "subTotals": [{"properties": {"rowSubtotals": b(False), "columnSubtotals": b(False)}}],
            "grid": [{"properties": {"gridVertical": b(True), "gridVerticalColor": cor("#FFFFFF"), "gridVerticalWeight": d(3), "gridHorizontal": b(True),
                                     "gridHorizontalColor": cor("#FFFFFF"), "gridHorizontalWeight": d(3), "rowPadding": d(0), "outlineColor": cor("#FFFFFF")}}],
            "columnHeaders": [{"properties": {"fontColor": cor(SEC), "fontFamily": s(FONTE), "fontSize": d(8), "alignment": s("Center"), "backColor": cor("#FFFFFF")}}],
            "rowHeaders": [{"properties": {"fontColor": cor(SEC), "fontFamily": s(FONTE), "fontSize": d(8), "backColor": cor("#FFFFFF")}}]},
        "visualContainerObjects": caixa("Horas por mês × projetos", "% que saiu · em branco: menos de 15 pessoas"), "drillFilterOtherVisuals": True})

PERFIS = {"Desengajado": ROXO, "Disputado": LIL, "Esgotado": "#3B1A78"}
TIPOS = {"Voluntária": ROXO, "Involuntária": CTX}
DESC = lambda m, t=F: (t, m, "Descending", True)
ASC = lambda c: (F, c, "Ascending", False)
COL, BAR = "clusteredColumnChart", "clusteredBarChart"
MES, DEP, FX, ANO = ("dMes", "Rótulo", "Mês"), (F, "Departamento"), (F, "Faixa salarial"), (F, "Anos de casa (grupo)", "Anos de casa")
CARGA, NIVEL, ALAV = (F, "Perfil de carga"), (F, "Nível de risco"), ("pyCenarios", "Ação")
paginas3 = []

# O caso ------------------------------------------------------------------------------------------
pg = P3("o_caso", "O caso", "O CASO · VISÃO GERAL", "Título · O caso")
pg.kpis([("Turnover 2025", "turnover 2025", "saídas ÷ quadro médio", "ato2_quem_sai"),
         ("% lamentáveis nas saídas", "alto desempenho", "parcela das saídas", "estrela"),
         ("Custo de reposição", "custo de reposição", "estimativa do ano", "ato4_custo"),
         ("Ativos em risco alto ou crítico", "ativos em risco", "nível alto ou crítico", "ato5_quem_agir")])
a, c, e = pg.linha_de(R2Y, R2H, [42, 28, 30])
multi(pg, "fluxo", a, COL, MES, [("Admissões", "Entradas"), ("Desligamentos", "Saídas")], [CTX, ROXO], "Entradas e saídas por mês", "2025 · número: saídas", sem_rot=("Admissões",))
rosca(pg, "perfil", c, "Perfil", "Saídas", PERFIS, "Perfil de quem saiu", "parcela das saídas")
lin(pg, "anos", e, ANO, "Taxa de saída (com zero)", "Saída por anos de casa", "% que saiu")
a, c, e = pg.linha_de(R3Y, R3H, [1, 1, 1])
bar(pg, "dep", a, COL, DEP, "Custo em R$ mi", "Custo por departamento", "R$ mi", ordem=DESC("Custo em R$ mi"))
bar(pg, "carga", c, BAR, CARGA, "Taxa de saída", "Saída por perfil de carga", "% que saiu", "Cor · Perfil de carga", DESC("Taxa de saída"), CTX)
bar(pg, "risco", e, BAR, NIVEL, "Ativos", "Ativos por nível de risco", "pessoas", "Cor · Nível de risco", ASC("Nível de risco"), CTX)
pg.sem_interacao.append("fluxo"); pg.fim(); paginas3.append(pg)

# Tamanho -----------------------------------------------------------------------------------------
pg = P3("ato1_tamanho", "Tamanho", "ATO 1 · TAMANHO DO PROBLEMA", "Título · Tamanho")
pg.kpis([("Headcount médio 2025", "quadro médio", "pessoas em 2025", "ato1_tamanho"),
         ("Turnover 2025", "turnover", "saídas ÷ quadro médio", "ato2_quem_sai"),
         ("Turnover voluntário", "voluntário", "por decisão da pessoa", "porta"),
         ("Saída no 1º ano", "saída no 1º ano", "contratados em 2024", "relogio")])
a, c = pg.linha_de(R2Y, R2H, [54, 46])
multi(pg, "fluxo", a, COL, MES, [("Admissões", "Entradas"), ("Desligamentos", "Saídas")], [CTX, ROXO], "Entradas e saídas por mês", "2025 · número: saídas", sem_rot=("Admissões",))
lin(pg, "hc", c, MES, "Headcount no fim do período", "Tamanho do quadro", "fim de cada mês · o eixo não começa em zero")
a, c, e = pg.linha_de(R3Y, R3H, [41, 23, 36])
bar(pg, "dep", a, COL, DEP, "Turnover por departamento", "Turnover por departamento", "2025 · roxo: acima da média do recorte", "Cor · Departamento", DESC("Turnover por departamento"), CTX)
rosca(pg, "tipo", c, "Tipo de saída (sim)", "Desligamentos", TIPOS, "Tipo de saída", "2025")
arvore(pg, "hcdep", e, DEP, "Headcount no fim do período", "Pessoas por departamento", "dezembro de 2025")
pg.sem_interacao += ["fluxo", "hc"]; pg.fim(); paginas3.append(pg)

# Quem sai ----------------------------------------------------------------------------------------
pg = P3("ato2_quem_sai", "Quem sai", "ATO 2 · QUEM SAI", "Título · Quem sai")
pg.kpis([("Saídas", "pessoas que saíram", "base sem duplicatas", "ato2_quem_sai"),
         ("Saídas lamentáveis", "saídas lamentáveis", "avaliação ≥ 0,75", "estrela"),
         ("% lamentáveis nas saídas", "alto desempenho", "parcela das saídas", "ato5_quem_agir"),
         ("Taxa da estrela insatisfeita", "estrelas insatisfeitas", "% que saiu", "balanca")])
a, c, e = pg.linha_de(R2Y, R2H, [38, 34, 28])
dispersao(pg, a)
multi(pg, "satisf", c, "areaChart", (F, "Satisfação"), [("Saídas", "Saíram")], [ROXO], "Saídas por nível de satisfação", "pessoas que saíram · satisfação de 0 a 1", rot=False, escalar=True)
rosca(pg, "perfil", e, "Perfil", "Saídas", PERFIS, "Perfil de quem saiu", "parcela das saídas")
a, c = pg.linha_de(R3Y, R3H, [56, 44])
tabela(pg, "retrato", *a, [(F, "Perfil de saída", "c", "Perfil"), (F, "Saídas", "m", "Saídas"), (F, "Satisfação média", "m", "Satisfação"), (F, "Avaliação média", "m", "Avaliação"),
       (F, "Projetos médios", "m", "Projetos"), (F, "Horas médias", "m", "Horas")], "Retrato de cada perfil", "médias de quem saiu", ordem=DESC("Saídas"))
pg.visuais[-1]["filterConfig"] = filtro_cat(F, "Situação", ["Saiu"])
bar(pg, "lamdep", c, COL, DEP, "Saídas lamentáveis", "Saídas lamentáveis por departamento", "pessoas", ordem=DESC("Saídas lamentáveis"))
pg.fim(); paginas3.append(pg)

# Por que sai -------------------------------------------------------------------------------------
pg = P3("ato3_por_que", "Por que sai", "ATO 3 · POR QUE AS PESSOAS SAEM", "Título · Por que sai")
pg.kpis([("% das saídas entre 3 e 6 anos", "saídas do 3º ao 6º ano", "parcela das saídas", "relogio"),
         ("% das saídas nos extremos", "extremos de carga", "parcela das saídas", "balanca"),
         ("Taxa com 161–190 h", "com 161–190 h/mês", "% que saiu", "ato3_por_que"),
         ("Salário baixo × alto", "salário baixo ÷ alto", "razão das taxas de saída", "carteira")])
a, c, e = pg.linha_de(R2Y, R2H, [39, 31, 30])
calor(pg, a)
bar(pg, "satx", c, COL, (F, "Satisfação (faixa)", "Satisfação"), "Taxa de saída (n ≥ 15)", "Saída por nível de satisfação", "% que saiu, de 0 a 1 · roxo: acima da média", "Cor · Satisfação", ASC("Satisfação (faixa)"), CTX)
lin(pg, "anos", e, ANO, "Taxa de saída (com zero)", "Saída por anos de casa", "% que saiu")
a, c, e = pg.linha_de(R3Y, R3H, [1, 1, 1])
bar(pg, "carga", a, BAR, CARGA, "Taxa de saída", "Perfil de carga", "% que saiu", "Cor · Perfil de carga", DESC("Taxa de saída"), CTX)
bar(pg, "proj", c, COL, (F, "Projetos"), "Taxa de saída por projetos", "Número de projetos", "% que saiu", "Cor · Projetos", ASC("Projetos"), CTX)
bar(pg, "sal", e, COL, FX, "Taxa de saída", "Faixa salarial", "% que saiu", "Cor · Faixa salarial", ASC("Faixa salarial"), CTX)
pg.fim(); paginas3.append(pg)

# Custo -------------------------------------------------------------------------------------------
pg = P3("ato4_custo", "Custo", "ATO 4 · QUANTO CUSTA", "Título · Custo")
pg.kpis([("Custo de reposição", "custo de reposição", "50% a 170% do salário", "ato4_custo"),
         ("Custo médio por saída", "custo por saída", "média por pessoa", "carteira"),
         ("% do custo em lamentáveis", "alto desempenho", "parcela do custo", "estrela"),
         ("Saídas", "pessoas que saíram", "base sem duplicatas", "ato2_quem_sai")])
a, c = pg.linha_de(R2Y, R2H, [62, 38])
serie(pg, "depperf", a, "columnChart", DEP, (F, "Perfil"), "Custo em R$ mi", PERFIS, "Custo por departamento e perfil", "R$ mi · número: total do departamento")
rosca(pg, "perf", c, "Perfil", "Custo de reposição", PERFIS, "Quem concentra o custo", "parcela do custo")
a, c, e = pg.linha_de(R3Y, R3H, [40, 28, 32])
bar(pg, "mes", a, COL, MES, "Custo no mês", "Custo por mês de saída", "R$ mi, 2025", base=ROXO)
bar(pg, "fx", c, COL, FX, "Custo médio por saída", "Custo por saída", "por faixa salarial", ordem=ASC("Faixa salarial"))
multi(pg, "cen", e, COL, None, [("Premissa · 50%", "50% do salário"), ("Custo em R$ mi", "Base"), ("Premissa · 100%", "100% do salário")], [CTX, ROXO, LIL],
      "Se a premissa mudar", "custo em R$ mi")
pg.sem_interacao.append("mes"); pg.fim(); paginas3.append(pg)

# Quem agir ---------------------------------------------------------------------------------------
pg = P3("ato5_quem_agir", "Quem agir", "ATO 5 · POR QUEM COMEÇAR", "Título · Quem agir", "Recorte · Quem agir")
pg.kpis([("Ativos", "ativos", "base sem duplicatas", "ato1_tamanho"),
         ("Ativos em risco alto ou crítico", "em risco", "nível alto ou crítico", "ato5_quem_agir"),
         ("Ativos em nível crítico", "nível crítico", "primeiras conversas", "alerta"),
         ("Score médio dos ativos", "score médio", "semelhança com quem saiu", "balanca")])
a, c = pg.linha_de(R2Y, R2H, [68, 32])
tabela(pg, "lista", *a, [(F, "ID", "c", "ID"), (F, "Departamento", "c", "Departamento"), (F, "Faixa salarial", "c", "Salário"), (F, "Anos de casa", "c", "Anos"),
       (F, "Satisfação", "c", "Satisf."), (F, "Avaliação", "c", "Avaliação"), (F, "Projetos", "c", "Projetos"), (F, "Horas mensais", "c", "Horas"),
       (F, "Nível de risco", "c", "Nível"), (F, "Score", "m", "Score")], "Com quem conversar primeiro", "ativos em nível alto ou crítico, do maior score ao menor", ordem=DESC("Score"))
pg.visuais[-1]["filterConfig"] = filtro_cat(F, "Nível de risco", ["Alto", "Crítico"])
bar(pg, "niveis", c, BAR, NIVEL, "Ativos", "Ativos por nível de risco", "pessoas", "Cor · Nível de risco", ASC("Nível de risco"), CTX)
a, c, e = pg.linha_de(R3Y, R3H, [1, 1, 1])
RISCO = "Ativos em risco alto ou crítico"
bar(pg, "rdep", a, COL, DEP, RISCO, "Onde estão", "ativos em risco por departamento", ordem=DESC(RISCO), base=ROXO)
bar(pg, "rano", c, COL, ANO, RISCO, "Há quanto tempo na casa", "ativos em risco por anos de casa", ordem=ASC("Anos de casa (grupo)"))
bar(pg, "rcarga", e, BAR, CARGA, RISCO, "Com que carga", "ativos em risco por perfil de carga", ordem=DESC(RISCO))
pg.fim(); paginas3.append(pg)

# Plano -------------------------------------------------------------------------------------------
pg = P3("ato6_plano", "Plano", "ATO 6 · O QUE FAZER", "Título · Plano", "Recorte · Plano", filtros=(("Cenário", "pyCenarios"),))
pg.kpis([("Melhor retorno", "melhor retorno", "por R$ 1 investido", "ato6_plano"),
         ("Melhor resultado líquido", "melhor resultado", "economia − investimento", "ato4_custo"),
         ("Alavancas que se pagam", "ações que se pagam", "de 3, retorno ≥ R$ 1", "balanca"),
         ("Pessoas na melhor alavanca", "pessoas alcançadas", "pela ação de maior retorno", "ato1_tamanho")])
RET, LIQ = ("pyCenarios", "Retorno por R$ 1 investido"), ("pyCenarios", "Resultado líquido")
a, c = pg.linha_de(R2Y, R2H, [1, 1])
bar(pg, "ret", a, BAR, ALAV, RET, "Retorno por R$ 1 investido", "cenário escolhido · roxo: a ação se paga", ("pyCenarios", "Cor · Retorno"), DESC(RET[1], RET[0]), CTX)
multi(pg, "inveco", c, BAR, ALAV, [("Investimento (sim)", "Investimento"), ("Economia (sim)", "Economia")], [CTX, ROXO], "Investimento × economia", "R$ mi no cenário escolhido")
a, c = pg.linha_de(R3Y, R3H, [1, 1])
bar(pg, "liq", a, BAR, ALAV, LIQ, "Resultado líquido", "R$ mi no cenário escolhido", ordem=DESC(LIQ[1], LIQ[0]))
multi(pg, "cens", c, COL, ALAV, [("Retorno · Conservador", "Conservador"), ("Retorno · Base", "Base"), ("Retorno · Otimista", "Otimista")], [CTX, ROXO, LIL],
      "Retorno nos três cenários", "por R$ 1 investido")
pg.fim(); paginas3.append(pg)

# Método ------------------------------------------------------------------------------------------
pg = P3("metodo", "Método", "MÉTODO · O QUE SUSTENTA OS NÚMEROS", "Título · Método", "Recorte · Método", filtros=())
pg.kpis([("Colaboradores", "pessoas na base", "sem duplicatas", "ato1_tamanho"),
         ("Linhas duplicadas", "duplicatas removidas", "de 14.999 linhas", "metodo"),
         ("AUC do modelo", "AUC do score", "alto: a base é sintética", "ato5_quem_agir"),
         ("Critérios de realismo", "critérios atendidos", "de 6, camada simulada", "balanca")])
a, c = pg.linha_de(R2Y, R2H, [56, 44])
bar(pg, "dif", a, COL, ("pyDescartadas", "Grupo"), "Diferença de taxa (p.p.)", "Diferença na taxa de saída por grupo", "p.p. contra os demais · roxo: IC 95% não cruza o zero", "Cor · Teste", (F, "Diferença de taxa (p.p.)", "Ascending", True), CTX)
linha(pg, "cal", *c, ("pyCalibracao", "Decil", "Decil"), [("pyCalibracao", "Previsto (decil)"), ("pyCalibracao", "Observado (decil)")], "Score previsto × saída observada", "por decil de score",
      [ROXO, LIL], legenda=True, eixo_valor=True, rotulos_on=False)
a, c = pg.linha_de(R3Y, R3H, [38, 62])
bar(pg, "auc", a, BAR, ("pyModelos", "Modelo"), "AUC", "Modelos comparados", "AUC em 25% da base, fora do treino", ordem=DESC("AUC"))
pg.texto("notas", c[0] + 10, c[1] + 8, c[2] - 20, c[3] - 10, [
    [("O que é real e o que é simulado", 12, ESC, True)],
    [("Base: ", 9, ROXO_P, True), ("pública e sintética. 92% das saídas caem em três grupos bem separados; por isso o modelo acerta quase tudo.", 9, ESC, False)],
    [("Simulado: ", 9, ROXO_P, True), ("salários, custos, datas, tipo de saída e 4.112 contratações de 2024–2025.", 9, ESC, False)],
    [("Score: ", 9, ROXO_P, True), ("mede semelhança com quem saiu. Orienta conversa; não prevê o próximo ano.", 9, ESC, False)],
    [("Limite: ", 9, ROXO_P, True), ("associação não é causa. O Plano traz estimativas, não resultados medidos.", 9, ESC, False)],
    [("Ações do Plano: ", 9, ROXO_P, True), ("sobrecarga = ≥ 250 h e ≥ 6 projetos; subutilizados = < 150 h e ≤ 2 projetos; carreira = alto desempenho com 3 a 6 anos de casa.", 9, ESC, False)]])
pg.fim(); paginas3.append(pg)

wjson(RP / "definition" / "pages" / "pages.json", {"$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/pagesMetadata/1.1.0/schema.json",
      "pageOrder": [p.nome for p in paginas3], "activePageName": "o_caso"})
for p in paginas3:
    print(p.nome, "· gráficos e tabelas:", sum(v["visual"]["visualType"] not in ("textbox", "actionButton", "slicer", "card") for v in p.visuais))
