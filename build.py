"""Gera o site da WP Representa Apps a partir do apps.json.

Uso: python3 build.py   (escreve index.html, apps/<app>/index.html, sitemap.xml, robots.txt e 404.html na raiz)
"""
import json, os, shutil, html
from datetime import date

D = json.load(open("apps.json", encoding="utf-8"))
S, A, G = D["site"], D["apps"], {g["id"]: g for g in D["groups"]}
U = S["url"]
E = html.escape
HOJE = date.today().isoformat()
POR_SLUG = {a["slug"]: a for a in A}
VERSAO = HOJE.replace("-", "")

SHARE_DESC = "Apps e jogos para o celular: fut de quadra, society, basquete, vôlei de areia e de quadra, beach tennis, gestão de arena, festas e eventos, pets, finanças da família, condomínio e jogos. Baixe na Google Play ou use no navegador."


def ld(obj):
    return f'<script type="application/ld+json">{json.dumps(obj, ensure_ascii=False)}</script>'


def head(title, desc, path, image, image_alt, extra="", noindex=False, img_w=1200, img_h=630):
    # Rede social nao aceita SVG como previa: og/twitter apontam para o .jpg
    # (a capa .svg do site embute o mesmo JPG; quando o binario subir, a previa funciona).
    if image.endswith('.svg'):
        image = image[:-4] + '.jpg'
    robots = '<meta name="robots" content="noindex">' if noindex else '<meta name="robots" content="index,follow,max-image-preview:large">'
    return f'''<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{E(title)}</title>
<meta name="description" content="{E(desc)}">
{robots}
<link rel="canonical" href="{U}{path}">
<meta name="theme-color" content="#F3F5F9">
<meta name="google-site-verification" content="3QZAj3a8KIga-3xISkt9A2uTwnG4x-6yoonYllILxy0">
<link rel="icon" href="/assets/favicon.svg?v=3" type="image/svg+xml">
<link rel="icon" href="/assets/icon-96.png?v=3" sizes="96x96" type="image/png">
<link rel="icon" href="/favicon.ico?v=3" sizes="48x48">
<link rel="manifest" href="/manifest.webmanifest?v=4">
<link rel="apple-touch-icon" href="/assets/apple-touch-icon.png?v=3">
<link rel="preload" href="/assets/fonts/bricolage.woff" as="font" type="font/woff" crossorigin>
<link rel="stylesheet" href="/style.css?v={VERSAO}b">
<meta property="og:type" content="website">
<meta property="og:locale" content="pt_BR">
<meta property="og:site_name" content="{E(S['name'])}">
<meta property="og:title" content="{E(title)}">
<meta property="og:description" content="{E(desc)}">
<meta property="og:url" content="{U}{path}">
<meta property="og:image" content="{U}{image}">
<meta property="og:image:secure_url" content="{U}{image}">
<meta property="og:image:type" content="image/jpeg">
<meta property="og:image:width" content="{img_w}">
<meta property="og:image:height" content="{img_h}">
<meta property="og:image:alt" content="{E(image_alt)}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{E(title)}">
<meta name="twitter:description" content="{E(desc)}">
<meta name="twitter:image" content="{U}{image}">
{extra}
</head>
<body>
<a class="pular" href="#conteudo">Pular para o conteúdo</a>
<header class="topo"><div class="miolo">
<a class="marca" href="/"><img src="/assets/favicon.svg" alt="" width="32" height="32">{E(S['name'])}</a>
<nav class="menu" aria-label="Principal"><a href="/#apps">Apps</a><a href="/#empresa">Empresa</a><a href="/#contato">Contato</a></nav>
</div></header>
<main id="conteudo">
'''


def foot():
    return f'''</main>
<footer class="base"><div class="miolo">
<div><strong>{E(S['name'])}</strong><p>{E(S['company'])}</p><p>CNPJ {E(S['cnpj'])}</p></div>
<div><p>{E(S['address'])}</p><p><a href="mailto:{S['email']}">{S['email']}</a></p><p><a href="/privacidade.html">Política de Privacidade</a></p><p>© {date.today().year} {E(S['name'])}. Todos os direitos reservados.</p></div>
</div></footer>
<script>if('serviceWorker' in navigator)navigator.serviceWorker.register('/sw.js');</script>
</body>
</html>
'''


def destino(a):
    """Para onde o botão leva: Play Store, endereço do app ou versão de teste."""
    return a.get("play") or a.get("url") or a.get("testUrl")


PLAY_SVG = ('<svg class="play-tri" viewBox="0 0 24 26" width="22" height="24" aria-hidden="true">'
            '<path d="M2 1.5 14.2 13 2 24.5c-.6-.3-1-.9-1-1.7V3.2c0-.8.4-1.4 1-1.7Z" fill="#34D399"/>'
            '<path d="M18.3 9.1 14.2 13 2 1.5c.5-.3 1.2-.3 1.8 0l14.5 7.6Z" fill="#60A5FA"/>'
            '<path d="M18.3 16.9 3.8 24.5c-.6.3-1.3.3-1.8 0L14.2 13l4.1 3.9Z" fill="#F87171"/>'
            '<path d="m18.3 9.1 3.8 2c1.4.7 1.4 1.1 0 1.8l-3.8 2.1-4.1-2 4.1-3.9Z" fill="#FBBF24"/></svg>')


def botao_play(a):
    return (f'<a class="botao-play" href="{E(a["play"])}" rel="noopener" aria-label="Baixar o {E(a["name"])} na Google Play">'
            f'{PLAY_SVG}<span><small>Baixar na</small>Google Play</span></a>')


def botao(a):
    """App na loja: botão da Google Play e, ao lado, o link para usar no navegador."""
    if a.get("play"):
        web = f'<a class="link-web" href="{E(a["url"])}" rel="noopener">Usar no navegador</a>' if a.get("url") else ""
        return botao_play(a) + web
    return f'<a class="botao" href="{E(destino(a))}" rel="noopener"><img src="{a["icon"]}" alt="" width="24" height="24">{E(a["name"])}</a>'


def iphone_instale(a):
    """Orientação destacada para iPhone, logo abaixo do botão da Google Play."""
    if not (a.get("play") and a.get("url")):
        return ""
    return (f'<p class="iphone-instale">Para iPhones, instale através do endereço: '
            f'<a href="{E(a["url"])}" rel="noopener">{E(a["url"])}</a></p>')


def aviso_play(a):
    """Aviso visível de que o app já está publicado na Google Play."""
    return '<span class="aviso-play"><i aria-hidden="true"></i>Já na Google Play</span>' if a.get("play") else ""


def selos(a):
    s = []
    if a["status"] == "soon":
        s.append('<span class="selo">Versão de teste</span>')
    return "".join(s)


def pagina_app(a):
    return a["status"] != "soon"


def link_app(a):
    return f'/apps/{a["slug"]}/' if pagina_app(a) else f'/#{a["slug"]}'


def grade(apps, eager=True):
    itens = []
    for i, a in enumerate(apps):
        load = "" if eager else ' loading="lazy"'
        itens.append(f'<li style="--i:{i}"><a href="{link_app(a)}"><img src="{a["icon"]}" alt="" width="64" height="64"{load}><span>{E(a["name"])}</span></a></li>')
    return f'<ul class="grade">{"".join(itens)}</ul>'


def lista_rapida(apps):
    linhas = []
    for a in apps:
        if pagina_app(a):
            href = f'/apps/{a["slug"]}/'
            extra = '<span class="lr-tag lr-play">Google Play</span>' if a.get("play") else ''
        else:
            href, extra = destino(a), '<span class="lr-tag">Em breve</span>'
        linhas.append(f'<li><a href="{E(href)}"><img src="{a["icon"]}" alt="" width="44" height="44" loading="lazy">'
                      f'<span class="lr-txt"><b>{E(a["name"])}</b><small>{E(a["tagline"])}</small></span>{extra}</a></li>')
    pilha = "".join(f'<img src="{a["icon"]}" alt="" width="28" height="28">' for a in apps[:4])
    return f'''<details class="lista-rapida"><summary><span class="lr-pilha" aria-hidden="true">{pilha}</span>
<span class="lr-tit">Todos os apps <em>{len(apps)}</em></span><span class="lr-seta" aria-hidden="true"></span></summary>
<ul>{"".join(linhas)}</ul></details>'''


# ---------- página inicial ----------
ordem = [POR_SLUG[s] for s in D["home_order"]]

fichas_html = []
for gid, g in G.items():
    apps = [a for a in ordem if a["group"] == gid]
    if not apps:
        continue
    fs = []
    for a in apps:
        titulo = f'<a href="{link_app(a)}">{E(a["name"])}</a>' if pagina_app(a) else E(a["name"])
        capa = (f'<div class="capa"><img src="{a["capa"]}" alt="{E(a["name"])}: {E(a["tagline"])}" width="1200" height="630" loading="lazy"></div>'
                if a.get("capa") else f'<div class="capa capa-vazia"><img src="{a["icon"]}" alt="" width="120" height="120" loading="lazy"></div>')
        fs.append(f'''<article class="ficha{' na-loja' if a.get('play') else ''}" id="{a["slug"]}" style="--tint:{g["tint"]}">
<div class="info">{aviso_play(a)}<img class="icone" src="{a["icon"]}" alt="Ícone do {E(a["name"])}" width="72" height="72" loading="lazy">
<h3>{titulo}</h3><p class="frase">{E(a["tagline"])}</p><p class="desc">{E(a["description"])}</p>
<div class="rodape">{botao(a)}{selos(a)}</div>{iphone_instale(a)}</div>{capa}</article>''')
    fichas_html.append(f'''<section class="grupo" aria-labelledby="g-{gid}"><div class="miolo">
<div class="cabeca"><h2 id="g-{gid}">{E(g["name"])}</h2><p>{E(g["intro"])}</p></div>
<div class="fichas">{"".join(fs)}</div></div></section>''')

lista = [a for a in ordem if pagina_app(a)]
na_loja = [a for a in ordem if a.get("play")]
faixa_play = ""
if na_loja:
    itens = "".join(f'<li><a href="{E(a["play"])}" rel="noopener"><img src="{a["icon"]}" alt="" width="56" height="56" loading="lazy">'
                    f'<span>{E(a["name"])}</span></a></li>' for a in na_loja)
    faixa_play = f'''<section class="faixa-play" aria-labelledby="t-play"><div class="miolo"><div class="fp-caixa">
<div class="fp-txt">{PLAY_SVG}<div><h2 id="t-play">Já na Google Play</h2><p>{len(na_loja)} apps publicados na loja oficial. Toque e instale no seu Android.</p></div></div>
<ul class="fp-lista">{itens}</ul></div></div></section>'''
home_ld = ld({"@context": "https://schema.org", "@graph": [
    {"@type": "Organization", "@id": f"{U}/#empresa", "name": S["name"], "legalName": S["company"], "url": U + "/",
     "logo": f"{U}/assets/icon-512.png", "email": S["email"], "taxID": S["cnpj"],
     "address": {"@type": "PostalAddress", "streetAddress": "Av. Itapeva, 636, sala 01, 16º andar", "addressLocality": "São Paulo",
                 "addressRegion": "SP", "postalCode": "01332-000", "addressCountry": "BR"}},
    {"@type": "WebSite", "@id": f"{U}/#site", "name": S["name"], "url": U + "/", "inLanguage": "pt-BR", "publisher": {"@id": f"{U}/#empresa"}},
    {"@type": "ItemList", "name": "Apps da WP Representa Apps",
     "itemListElement": [{"@type": "ListItem", "position": i + 1, "url": f"{U}/apps/{a['slug']}/", "name": a["name"]} for i, a in enumerate(lista)]},
]})

home = head(f'{S["name"]}: aplicativos e jogos para celular', SHARE_DESC, "/", "/assets/compartilhar.jpg?v=4",
            "Ícones dos apps da WP Representa Apps", home_ld) + f'''
<div class="miolo lr-miolo">{lista_rapida(ordem)}</div>
<section class="abertura"><div class="miolo">
<div>
<h1>{E(S["tagline"])}</h1>
<p class="sub">{E(S["description"])}</p>
<div class="acoes"><a class="botao" href="#apps">Ver os apps</a><span class="nota">{len(A)} apps, do fut de quadra às finanças</span></div>
</div>
<div class="celular" aria-label="Todos os apps"><div class="tela"><span class="hora" aria-hidden="true">9:41</span>{grade(ordem[4:])}<div class="doca">{grade(ordem[:4])}</div></div></div>
</div></section>
{faixa_play}
<div id="apps">{"".join(fichas_html)}</div>
<section class="empresa" id="empresa"><div class="miolo">
<h2>Sobre a empresa</h2>
<ul class="principios">
<li><h3>Simplicidade</h3><p>Interfaces limpas e rápidas, que funcionam bem em qualquer celular.</p></li>
<li><h3>Privacidade</h3><p>Coletamos só o necessário e explicamos tudo na nossa <a href="/privacidade.html">Política de Privacidade</a>.</p></li>
<li><h3>Evolução constante</h3><p>Ouvimos os usuários e melhoramos cada app com atualizações frequentes.</p></li>
</ul></div></section>
<section class="contato" id="contato"><div class="miolo">
<h2>Contato</h2><p>Dúvidas, suporte ou parcerias? Escreva para</p>
<a class="email" href="mailto:{S["email"]}">{S["email"]}</a>
</div></section>
''' + foot()
open("index.html", "w", encoding="utf-8").write(home)

# ---------- páginas dos apps ----------
shutil.rmtree("apps", ignore_errors=True)
urls = [("/", "1.0")]
for a in lista:
    p = f'/apps/{a["slug"]}/'
    urls.append((p, "0.8"))
    g = G[a["group"]]
    jogo = a["group"] == "jogos"
    app_ld = {"@context": "https://schema.org", "@type": "SoftwareApplication",
              "name": a["name"], "description": a["seo_desc"], "url": f"{U}{p}",
              "image": f'{U}{a["capa"]}', "applicationCategory": "GameApplication" if jogo else "LifestyleApplication",
              "operatingSystem": "Android, navegador", "inLanguage": "pt-BR", "publisher": {"@type": "Organization", "name": S["name"], "url": U + "/"}}
    if a.get("play"):
        app_ld["installUrl"] = a["play"]
    if a.get("gratis"):
        app_ld["offers"] = {"@type": "Offer", "price": "0", "priceCurrency": "BRL"}
    trilha = ld({"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Início", "item": U + "/"},
        {"@type": "ListItem", "position": 2, "name": a["name"], "item": f"{U}{p}"}]})
    outros = [o for o in ordem if o is not a]
    titulo = a["seo_title"]
    desc = a["seo_desc"]
    pg = head(titulo, desc, p, a["capa"], f'{a["name"]}: {a["tagline"]}', ld(app_ld) + "\n" + trilha) + f'''
<section class="app-topo" style="background:linear-gradient(180deg,{g["tint"]} 0,{g["tint"]} 62%,var(--nevoa) 100%)"><div class="miolo">
<p class="trilha"><a href="/">Início</a> / <a href="/#g-{a["group"]}">{E(g["name"])}</a> / {E(a["name"])}</p>
<div class="app-cab"><div>
{aviso_play(a)}<img class="icone" src="{a["icon"]}" alt="Ícone do {E(a["name"])}" width="104" height="104">
<h1>{E(a["name"])}</h1>
<p class="frase">{E(a["tagline"])}</p>
<p class="desc">{E(a["description"])}</p>
<div class="acoes">{botao(a)}{selos(a)}</div>{iphone_instale(a)}
</div>
<div class="app-capa"><img src="{a["capa"]}" alt="{E(a["name"])}: {E(a["tagline"])}" width="1200" height="630"></div>
</div></div></section>
<section class="outros"><div class="miolo"><h2>Outros apps</h2>{grade(outros, eager=False)}</div></section>
''' + foot()
    os.makedirs(f'apps/{a["slug"]}')
    open(f'apps/{a["slug"]}/index.html', "w", encoding="utf-8").write(pg)

open("404.html", "w", encoding="utf-8").write(
    head(f'Página não encontrada | {S["name"]}', "Página não encontrada.", "/404.html", "/assets/compartilhar.jpg?v=4", S["name"], noindex=True)
    + '<section class="texto-legal miolo"><h1>Página não encontrada</h1><p>O endereço pode ter mudado. <a href="/">Veja todos os apps</a>.</p></section>' + foot())

sm = "".join(f"<url><loc>{U}{p}</loc><lastmod>{HOJE}</lastmod><priority>{w}</priority></url>" for p, w in urls)
sm += f"<url><loc>{U}/privacidade.html</loc><priority>0.3</priority></url>"
open("sitemap.xml", "w").write(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{sm}</urlset>\n')
open("robots.txt", "w").write(f"User-agent: *\nAllow: /\nDisallow: /social/\n\nSitemap: {U}/sitemap.xml\n")
print("ok:", len(urls), "páginas no sitemap")
