import json, os, shutil, html
from datetime import date
D = json.load(open("apps.json", encoding="utf-8")); S = D["site"]; A = D["apps"]
OUT = "out"; U = S["url"]; E = html.escape
shutil.rmtree(OUT, ignore_errors=True); os.makedirs(OUT)
shutil.copy("style.css", f"{OUT}/style.css")
open(f"{OUT}/.nojekyll", "w").write("")

def head(title, desc, path, extra="", noindex=False):
    robots = '<meta name="robots" content="noindex">' if noindex else ""
    return f'''<!doctype html><html lang="pt-BR"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{E(title)}</title><meta name="description" content="{E(desc)}">{robots}
<link rel="canonical" href="{U}{path}"><link rel="stylesheet" href="/style.css">
<meta property="og:type" content="website"><meta property="og:locale" content="pt_BR">
<meta property="og:site_name" content="{S['name']}"><meta property="og:title" content="{E(title)}">
<meta property="og:description" content="{E(desc)}"><meta property="og:url" content="{U}{path}">
<meta name="twitter:card" content="summary">{extra}</head><body>
<header class="top"><div class="wrap"><a class="brand" href="/">{S['name']}</a><nav><a href="/#apps">Apps</a><a href="/#sobre">Sobre</a><a href="/#contato">Contato</a><a href="/privacidade.html">Privacidade</a></nav></div></header>'''

FOOT = f'''<footer><div class="wrap"><p><strong>{S['name']}</strong> · {S['company']}</p><p>CNPJ {S['cnpj']}</p><p>{S['address']}</p><p><a href="mailto:{S['email']}">{S['email']}</a> · <a href="/privacidade.html">Política de Privacidade</a></p><p>© {date.today().year} {S['name']}. Todos os direitos reservados.</p></div></footer></body></html>'''

def ico(a): return f'<div class="ico" style="background:{a["color"]}" aria-hidden="true">{E(a["name"][0])}</div>'

def buttons(a):
    b = []
    if a["status"] == "soon":
        b.append('<span class="btn off">Em breve</span>')
        if a.get("testUrl"): b.append(f'<a class="btn alt" href="{E(a["testUrl"])}" rel="noopener">Testar versão de teste</a>')
        return "".join(b)
    if a.get("play"): b.append(f'<a class="btn" href="{E(a["play"])}" rel="noopener">Baixar na Google Play</a>')
    if a.get("url"): b.append(f'<a class="btn{" alt" if a.get("play") else ""}" href="{E(a["url"])}" rel="noopener">Abrir no navegador</a>')
    return "".join(b)

def card(a):
    live = a["status"] != "soon"
    t = f'<a href="/apps/{a["slug"]}/">{E(a["name"])}</a>' if live else E(a["name"])
    badge = '' if live else '<span class="badge">Em breve</span>'
    return f'<article class="card">{ico(a)}<span class="tag">{E(a["category"])}</span><h2>{t}</h2>{badge}<p>{E(a["tagline"])}</p><div class="row" style="margin:0">{buttons(a)}</div></article>'

# home
ld = {"@context":"https://schema.org","@graph":[
 {"@type":"Organization","name":S["name"],"url":U,"email":S["email"]},
 {"@type":"WebSite","name":S["name"],"url":U,"inLanguage":"pt-BR"},
 {"@type":"ItemList","itemListElement":[{"@type":"ListItem","position":i+1,"url":f"{U}/apps/{a['slug']}/","name":a["name"]} for i,a in enumerate([x for x in A if x["status"]!="soon"])]}]}
live = [a for a in A if a["status"] != "soon"]; soon = [a for a in A if a["status"] == "soon"]
body = f'''<main><section class="hero"><div class="wrap"><h1>{E(S["tagline"])}</h1><p>{E(S["description"])}</p></div></section>
<section class="wrap" id="apps"><div class="grid">{"".join(card(a) for a in live+soon)}</div></section>
<section class="wrap" id="sobre"><h2>Sobre a empresa</h2><div class="grid" style="padding-top:0"><div class="card"><h3 style="margin:0">Simplicidade</h3><p>Interfaces limpas e rápidas, que funcionam bem em qualquer celular.</p></div><div class="card"><h3 style="margin:0">Privacidade</h3><p>Coletamos só o necessário e explicamos tudo na nossa <a href="/privacidade.html">Política de Privacidade</a>.</p></div><div class="card"><h3 style="margin:0">Evolução constante</h3><p>Ouvimos os usuários e melhoramos cada app com atualizações frequentes.</p></div></div></section>
<section class="wrap" id="contato" style="padding-bottom:56px"><h2>Contato</h2><div class="card"><p>Dúvidas, suporte ou parcerias? Escreva para <a href="mailto:{S['email']}">{S['email']}</a>.</p></div></section></main>'''
open(f"{OUT}/index.html","w",encoding="utf-8").write(
  head(f'{S["name"]} – Aplicativos e jogos para celular', S["description"], "/", f'<script type="application/ld+json">{json.dumps(ld,ensure_ascii=False)}</script>') + body + FOOT)

# app pages
urls = [("/",1.0)]
for a in live:
    p = f'/apps/{a["slug"]}/'; urls.append((p,0.8))
    others = [x for x in live if x is not a][:3]
    kw = ", ".join(a["keywords"])
    sa = {"@context":"https://schema.org","@type":"SoftwareApplication" if a["category"]!="Jogos" else "VideoGame","name":a["name"],"description":a["description"],
          "applicationCategory":"GameApplication" if a["category"]=="Jogos" else "LifestyleApplication","operatingSystem":"Android, Web",
          "url":f"{U}{p}","offers":{"@type":"Offer","price":"0","priceCurrency":"BRL"},"publisher":{"@type":"Organization","name":S["name"],"url":U}}
    if a.get("play"): sa["installUrl"]=a["play"]
    more = "".join(f'<li><a href="/apps/{o["slug"]}/">{E(o["name"])}</a> – {E(o["tagline"])}</li>' for o in others)
    page = f'''<main class="page"><div class="wrap"><div class="crumb"><a href="/">Início</a> › {E(a["name"])}</div>
{ico(a)}<h1>{E(a["name"])}: {E(a["tagline"].rstrip("."))}</h1><p class="lead">{E(a["description"])}</p>
<div class="row">{buttons(a)}</div>
<h3>Sobre o {E(a["name"])}</h3><p>{E(a["description"])} Disponível para celular e também no navegador, sem complicação.</p>
{f'<p class="tag">Palavras-chave: {E(kw)}</p>' if kw else ""}
<h3>Veja também</h3><ul>{more}</ul></div></main>'''
    os.makedirs(f"{OUT}/apps/{a['slug']}")
    open(f"{OUT}/apps/{a['slug']}/index.html","w",encoding="utf-8").write(
      head(f'{a["name"]} – {a["tagline"]} | {S["name"]}', a["description"][:158], p, f'<script type="application/ld+json">{json.dumps(sa,ensure_ascii=False)}</script>') + page + FOOT)

open(f"{OUT}/404.html","w",encoding="utf-8").write(head("Página não encontrada | "+S["name"],"Página não encontrada.","/404.html",noindex=True)+'<main class="page"><div class="wrap"><h1>Página não encontrada</h1><p><a href="/">Voltar ao início</a></p></div></main>'+FOOT)
open(f"{OUT}/sitemap.xml","w").write('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+"".join(f"<url><loc>{U}{p}</loc><lastmod>{date.today()}</lastmod><priority>{w}</priority></url>" for p,w in urls)+"</urlset>")
open(f"{OUT}/robots.txt","w").write(f"User-agent: *\nAllow: /\nSitemap: {U}/sitemap.xml\n")
print("ok", len(urls), "paginas")
