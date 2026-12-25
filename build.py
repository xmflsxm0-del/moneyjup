#!/usr/bin/env python3
"""머니줍 사이트 생성기: 데이터(JSON) 하나에서 첫 화면, 구별 페이지, 안내 페이지를 만든다."""
import json, re, html, shutil, pathlib, sys
from collections import Counter

HERE = pathlib.Path(__file__).resolve().parent
SRC = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / 'data' / 'food-waste-subsidy-seoul-2026.json'
OUT = pathlib.Path(sys.argv[2]) if len(sys.argv) > 2 else HERE / 'docs'  # GitHub Pages가 읽는 폴더
CONTACT = ''  # 문의 이메일을 넣으면 소개 페이지와 하단에 표시된다.
PUBLIC = False  # 완성 전에는 False. 모든 페이지에 '검색에 노출하지 않음' 표시가 들어간다. 정식으로 열 때 True로 바꾼다.
KEEP = {'fonts'}  # docs 안에서 생성기가 지우지 않는 폴더 (글꼴 파일)

SLUG = {'종로구':'jongno','중구':'jung','용산구':'yongsan','성동구':'seongdong','광진구':'gwangjin','동대문구':'dongdaemun',
 '중랑구':'jungnang','성북구':'seongbuk','강북구':'gangbuk','도봉구':'dobong','노원구':'nowon','은평구':'eunpyeong',
 '서대문구':'seodaemun','마포구':'mapo','양천구':'yangcheon','강서구':'gangseo','구로구':'guro','금천구':'geumcheon',
 '영등포구':'yeongdeungpo','동작구':'dongjak','관악구':'gwanak','서초구':'seocho','강남구':'gangnam','송파구':'songpa','강동구':'gangdong'}
# 확인 수준: (기호, 짧은 이름, 설명, 출처 종류, 색 구분)
LEVEL = {
 'official': ('●', '공식', '구청 공식 페이지로 확인', '구청 공식 페이지', 'ok'),
 'news': ('◐', '보도', '구청 발표를 인용한 보도로 확인', '언론 보도', 'ok'),
 'partial': ('△', '일부', '일부 항목만 확인', '언론 보도', 'warn'),
 'secondary': ('△', '대조 필요', '공식 공고와 대조 필요', '참고 자료', 'warn'),
 'none': ('–', '없음', '정보 없음', '', 'mute'),
 'off': ('×', '미시행', '2026년 미시행', '언론 보도', 'off'),
}
e = html.escape
def won(n): return f'{int(n):,}원'
def manwon(n): return f'{n // 10000:,}만 원' if n % 10000 == 0 else won(n)
def dates(s): return re.sub(r'(\d{4})-(\d{2})-(\d{2})', lambda m: f'{m[1]}. {int(m[2])}. {int(m[3])}.', str(s))
def long_date(s):
    m = re.search(r'(\d{4})-(\d{2})-(\d{2})', s); return f'{m[1]}년 {int(m[2])}월 {int(m[3])}일' if m else s
def level(d): return LEVEL['off'] if '미시행' in (d.get('status') or '') else LEVEL[d['verified']]
def mark(L): return f'<span class="lv lv-{L[4]}" aria-hidden="true">{L[0]}</span>'
def host(u): return re.sub(r'^(www|m|mobile)\.', '', re.sub(r'^https?://([^/]+).*$', r'\1', u))

data = json.loads(SRC.read_text(encoding='utf-8'))
YEAR, STAMP = data['year'], long_date(data['collected_at'])
LIST = sorted(data['districts'], key=lambda d: d['name'])
assert len(LIST) == 25 and all(d['name'] in SLUG for d in LIST)

FAVICON = ("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E%3Ccircle cx='32' cy='32' r='30' fill='%232b5cff'/%3E"
           "%3Ctext x='32' y='45' font-size='36' font-weight='800' text-anchor='middle' fill='%23fff' font-family='sans-serif'%3E%E2%82%A9%3C/text%3E%3C/svg%3E")

def page(title, desc, hero, body, root='', current='', noindex=False):
    nav = [('index.html', '보조금 찾기', 'home'), ('index.html#method', '확인 방법', ''), ('index.html#faq', '자주 묻는 질문', ''), ('about.html', '소개', 'about')]
    links = ''.join(f'<a href="{root}{h}"' + (' aria-current="page"' if k and k == current else '') + f'>{t}</a>' for h, t, k in nav)
    contact = f'<p>틀린 내용 제보와 문의: {e(CONTACT)}</p>\n' if CONTACT else ''
    robots = '\n<meta name="robots" content="noindex">' if noindex or not PUBLIC else ''
    return f'''<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">{robots}
<meta name="theme-color" content="#ffffff">
<link rel="icon" href="{FAVICON}">
<link rel="stylesheet" href="{root}fonts/pretendard.css">
<link rel="stylesheet" href="{root}style.css">
</head>
<body>
<p class="strip"><span class="wrap">개인이 운영하는 참고 사이트입니다. 구청이나 서울시가 운영하는 곳이 아닙니다.</span></p>
<header class="wrap bar">
<a class="brand" href="{root}index.html"><span class="coin" aria-hidden="true">₩</span><strong>머니줍</strong></a>
<nav class="nav" aria-label="주 메뉴">{links}</nav>
</header>
<div class="hero"><div class="wrap">
{hero}
</div></div>
<main class="wrap">
{body}
</main>
<footer>
<div class="wrap">
<p class="footbrand">머니줍</p>
<p>지자체 보조금을 구청 공고로 확인해 정리합니다. 개인이 정리한 참고 자료이며, 조건은 바뀔 수 있으니 신청 전에 구청 공고문을 확인하세요.</p>
<p>자료 확인일 {STAMP}</p>
{contact}<p class="footlinks"><a href="{root}about.html">소개</a><a href="{root}privacy.html">개인정보처리방침</a></p>
</div>
</footer>
</body>
</html>
'''

def grid(root, current=''):
    cells = ''
    for d in LIST:
        L = level(d); name = d['name']
        cur = ' aria-current="page"' if name == current else ''
        cells += f'<li><a href="{root}seoul/{SLUG[name]}.html"{cur} aria-label="{e(name)}, {L[2]}">{e(name)}{mark(L)}</a></li>'
    return f'<ul class="gugrid">{cells}</ul>'

LEGEND = ('<ul class="legend">'
          f'<li>{mark(LEVEL["official"])} 구청 공식 페이지로 확인</li>'
          f'<li>{mark(LEVEL["news"])} 구청 발표를 인용한 보도로 확인</li>'
          f'<li>{mark(LEVEL["partial"])} 일부만 확인했거나 공식 공고와 대조 필요</li>'
          f'<li>{mark(LEVEL["none"])} 정보 없음</li>'
          f'<li>{mark(LEVEL["off"])} 올해 미시행</li></ul>')
METHOD = '''<ul>
<li>구청 누리집의 고시공고와 보도자료를 먼저 확인했습니다.</li>
<li>공식 페이지를 찾지 못한 구는 구청 발표를 인용한 언론 보도로 확인하고, 그렇게 표시했습니다.</li>
<li>개인 블로그나 정리 글에만 나온 내용은 확인된 것으로 치지 않았습니다. 그런 구는 '공식 대조 필요'로 남겼습니다.</li>
<li>전년도 자료를 올해 조건으로 옮겨 적지 않았습니다.</li>
<li>구마다 출처를 달았습니다. 신청하기 전에 구청 공고문을 직접 확인하세요.</li>
</ul>'''

# ---------- 첫 화면 ----------
S = data.get('summary', {}); n = lambda k: len(S.get(k, []))
NA = '<span class="na">미확인</span>'
rows = ''
for d in LIST:
    L = level(d); off = L is LEVEL['off']
    rate = '-' if off else (f'{d["rate_percent"]}%' if d.get('rate_percent') is not None else NA)
    cap = '-' if off else (won(d['cap_won']) if d.get('cap_won') is not None else NA)
    rows += (f'<tr><td><a href="seoul/{SLUG[d["name"]]}.html">{e(d["name"])}</a></td><td class="num">{rate}</td><td class="num cap">{cap}</td>'
             f'<td class="period">{e(dates(d["apply_period"])) if d.get("apply_period") else "-"}</td><td class="mark">{mark(L)} {L[1]}</td></tr>')
common = Counter((d['rate_percent'], d['cap_won']) for d in LIST if d.get('rate_percent') is not None and d.get('cap_won') is not None).most_common(1)
usual = f' 가장 흔한 조건은 구매 금액의 {common[0][0][0]}%, 최대 {manwon(common[0][0][1])}입니다.' if common else ''
index_hero = f'''<h1>서울 음식물처리기 보조금, <span>우리 구는 얼마일까요?</span></h1>
<p class="lead">사는 구를 고르면 {YEAR}년 기준 지원 금액과 신청 조건을 보여 드립니다.{usual}</p>
<div class="picker">
<h2>사는 구를 고르세요</h2>
{grid('')}
{LEGEND}
</div>'''
index = f'''<h2>자치구별 현황</h2>
<p class="count">가정용 음식물처리기(소형감량기) 구매 보조금은 자치구가 따로 운영해서 금액과 신청 기간, 뽑는 방식이 구마다 다릅니다. 25개 자치구 가운데 조건까지 확인한 곳은 <b>{n('조건까지 확인')}곳</b>, 일부만 확인한 곳은 <b>{n('일부만 확인')}곳</b>, 올해 시행하지 않은 곳은 <b>{n('2026년 미시행')}곳</b>입니다. 나머지 {n('공식 대조 필요') + n('정보 없음')}곳은 공식 공고를 확인하고 있습니다.</p>
<div class="tablewrap">
<table class="ledger">
<thead><tr><th scope="col">자치구</th><th scope="col" class="num">지원율</th><th scope="col" class="num">최대 금액</th><th scope="col" class="period">신청 기간</th><th scope="col">확인</th></tr></thead>
<tbody>{rows}</tbody>
</table>
</div>
<p class="asof">자료 확인일 {STAMP}</p>

<section class="text">
<h2 id="method">이 자료를 확인한 방법</h2>
{METHOD}

<h2>먼저 알아 둘 것</h2>
<ul>
<li><strong>전국 공통 제도가 아닙니다.</strong> 자치구가 자체 예산으로 운영합니다. 같은 서울에서도 하는 구와 하지 않는 구가 있습니다.</li>
<li><strong>신청 기간이 짧습니다.</strong> {YEAR}년에는 닷새만 접수한 구도 있었습니다. 공고는 주로 3월에 나왔습니다.</li>
<li><strong>구매 시점 조건이 있습니다.</strong> 확인한 구 대부분이 그해 1월 1일 이후에 산 제품만 인정했습니다.</li>
<li><strong>인증 제품만 됩니다.</strong> 품질인증(K마크, Q마크, 환경표지, 단체표준 등)과 KC 안전인증을 함께 요구하는 곳이 많습니다. 싱크대에 달아 하수구로 흘려보내는 주방용 오물분쇄기와 중고품은 대상이 아닙니다.</li>
<li><strong>뽑는 방식이 다릅니다.</strong> 선착순인 구와 추첨인 구가 있고, 4인 이상 가구를 먼저 뽑는 구도 있습니다.</li>
</ul>

<h2>신청 순서</h2>
<ol class="steps">
<li>사는 구에서 올해 사업을 하는지, 공고가 났는지 확인합니다.</li>
<li>공고문에서 인정하는 인증과 구매 시점 조건을 확인합니다.</li>
<li>조건에 맞는 제품을 고르고, 구매 영수증과 제품 고유번호를 챙겨 둡니다.</li>
<li>신청 기간 안에 신청서와 서류를 냅니다.</li>
<li>선정되면 구매 증빙을 내고 보조금을 받습니다.</li>
</ol>

<h2 id="faq">자주 묻는 질문</h2>
<details><summary>먼저 사고 나중에 신청해도 되나요?</summary><p>구마다 다릅니다. 그해 1월 1일 이후 구매품이면 인정하는 구가 많지만, 선정되지 않으면 보조금을 받지 못합니다. 추첨이나 선착순에서 떨어질 수 있다는 점을 감안하고 사야 합니다.</p></details>
<details><summary>지원금은 어떻게 계산하나요?</summary><p>제품 가격에 지원율을 곱한 금액과 최대 금액 중 작은 쪽입니다. 지원율 30%, 최대 21만 원인 구에서 70만 원짜리를 사면 21만 원이고, 100만 원짜리를 사도 21만 원입니다.</p></details>
<details><summary>받은 뒤에 팔거나 버려도 되나요?</summary><p>일정 기간 안에 처분하면 보조금을 돌려줘야 하는 구가 있습니다. 2년 안에 폐기하거나 중고로 팔면 환수한다고 밝힌 구가 있었습니다.</p></details>
<details><summary>우리 구가 '정보 없음'으로 나옵니다.</summary><p>아직 공식 공고를 확인하지 못했다는 뜻이고, 사업이 없다는 뜻은 아닙니다. 구청 누리집 고시공고에서 '소형감량기'로 검색해 보세요.</p></details>
</section>'''

# ---------- 구별 페이지 ----------
def fact(k, v, id_=''): return f'<tr><th scope="row">{k}</th><td{f" id={id_}" if id_ else ""}>{e(dates(v))}</td></tr>' if v else ''
def district(d):
    L = level(d); name = d['name']; rate, cap = d.get('rate_percent'), d.get('cap_won'); v = d.get('vulnerable')
    has_calc = rate is not None and cap is not None
    hero = (f'<p class="crumb"><a href="../index.html">머니줍</a> › 서울특별시 › {e(name)}</p>\n'
            f'<h1>{YEAR}년 {e(name)} 음식물처리기 구매 보조금</h1>\n<p class="levelline">{mark(L)} {L[2]}</p>\n')
    if has_calc:
        price = 700000; est = min(price * rate // 100, cap)
        vattr = f' data-vrate="{v["rate_percent"]}" data-vcap="{v["cap_won"]}"' if v else ''
        hero += (f'<div id="calc" class="calc" data-rate="{rate}" data-cap="{cap}"{vattr}>\n<label for="price">사려는 제품 가격 (원)</label>'
                 f'<input id="price" type="number" inputmode="numeric" min="0" step="10000" value="{price}"><p class="help">가격을 바꾸면 금액을 다시 계산합니다.</p>\n')
        if v:
            hero += (f'<fieldset class="tier"><legend>대상 구분</legend><label><input type="radio" name="tier" value="g" checked> 일반 가구</label>'
                     f'<label><input type="radio" name="tier" value="v"> {e(v["target"])}</label></fieldset>\n')
        hero += (f'<div class="sum"><div class="get"><span>받을 수 있는 금액</span><b id="get">{won(est)}</b></div>'
                 f'<div class="pay"><span>내가 내는 금액</span><b id="pay">{won(price - est)}</b></div></div>\n</div>')
    rows = ''
    if rate is not None: rows += fact('지원율', f'구매 금액의 {rate}%', 'f-rate')
    if cap is not None: rows += fact('최대 금액', won(cap), 'f-cap')
    rows += (fact('신청 기간', d.get('apply_period')) + fact('공고일', d.get('announce_date')) + fact('지원 규모', d.get('quota')) +
             fact('선정 방식', d.get('selection')) + fact('신청 방법', d.get('apply_method')) +
             fact('구매 시점', f'{d["purchase_after"]} 이후 구매한 제품' if d.get('purchase_after') else '') +
             fact('조건', d.get('conditions')) + fact('진행 상태', d.get('status')) + fact('참고', d.get('note')))
    b = '<h2>신청 조건</h2>\n'
    if rows: b += f'<table class="facts"><tbody>{rows}</tbody></table>\n'
    if d.get('conflict'): b += f'<p class="remark">※ {e(d["conflict"])}</p>\n'
    if d['verified'] in ('secondary', 'partial'): b += '<p class="remark">※ 이 구는 공식 공고로 확인하지 못한 항목이 있습니다. 신청 전에 구청 공고를 직접 확인하세요.</p>\n'
    if d['verified'] == 'none': b += "<p class=\"remark\">※ 아직 공고를 확인하지 못했습니다. 사업이 없다는 뜻은 아닙니다. 구청 누리집 고시공고에서 '소형감량기'로 검색해 보세요.</p>\n"
    if d.get('source_url'):
        b += f'<p class="src">출처: <a href="{e(d["source_url"])}" target="_blank" rel="noopener">{L[3] or "출처"} ({e(host(d["source_url"]))})</a>, {STAMP} 확인</p>\n'
    b += f'<h2>서울의 다른 자치구</h2>\n{grid("../", name)}\n{LEGEND}\n'
    if has_calc: b += '<script src="../calc.js"></script>\n'
    if has_calc:
        title = f'{YEAR}년 {name} 음식물처리기 보조금: 지원율 {rate}%, 최대 {won(cap)} | 머니줍'
        desc = f'{YEAR}년 {name} 가정용 음식물처리기(소형감량기) 구매 보조금은 구매 금액의 {rate}%, 최대 {won(cap)}입니다. 신청 기간, 선정 방식, 조건과 출처를 정리했습니다.'
    else:
        title = f'{YEAR}년 {name} 음식물처리기 보조금 확인 현황 | 머니줍'
        desc = f'{YEAR}년 {name} 가정용 음식물처리기(소형감량기) 구매 보조금의 확인 현황입니다. {L[2]}.'
    return page(title, desc, hero, b, root='../', noindex=d['verified'] == 'none')

about = f'''<section class="text">
<h2>무엇을 하나요</h2>
<p>자치구마다 흩어져 있는 보조금 공고를 한곳에 모으고, 지원율과 최대 금액, 신청 기간, 선정 방식을 같은 형식으로 정리합니다. 지금은 서울 25개 자치구의 가정용 음식물처리기 구매 보조금을 다룹니다.</p>
<h2>어떻게 확인하나요</h2>
{METHOD}
<h2>틀린 내용이 있다면</h2>
<p>{("아래 주소로 알려 주세요. 확인한 뒤 고치겠습니다. " + e(CONTACT)) if CONTACT else "문의처는 준비하고 있습니다."}</p>
<h2>광고와 제휴 링크</h2>
<p>지금은 광고와 제휴 링크가 없습니다. 생기면 해당 페이지 맨 위에 그 사실을 표시합니다.</p>
</section>'''
about_hero = '''<h1>머니줍 소개</h1>
<p class="lead">머니줍은 지자체 보조금 정보를 구청 공고와 대조해 정리하는 사이트입니다. 개인이 운영하며, 구청이나 서울시를 비롯한 어떤 공공기관과도 관계가 없습니다.</p>'''

privacy = '''<section class="text">
<h2>수집하는 개인정보</h2>
<p>머니줍은 회원 가입이나 입력 양식이 없고, 개인정보를 수집하지 않습니다. 계산을 위해 넣는 제품 가격은 사용하는 기기 안에서만 계산하며 어디로도 전송하지 않습니다.</p>
<h2>접속 기록</h2>
<p>사이트를 올려 둔 호스팅 서비스가 접속 주소(IP)와 접속 시각 같은 기록을 남길 수 있습니다. 머니줍은 이 기록으로 개인을 식별하지 않습니다.</p>
<h2>쿠키</h2>
<p>지금은 쿠키를 쓰지 않습니다. 광고나 방문 통계를 도입하면 이 문서를 먼저 고쳐서 알립니다.</p>
<h2>바깥 사이트로 나가는 링크</h2>
<p>출처 링크를 누르면 구청이나 언론사 사이트로 이동합니다. 그 사이트의 개인정보 처리는 해당 사이트의 방침을 따릅니다.</p>
</section>'''

# 색: 흰 바탕에 파랑 하나(브랜드·금액·링크). 확인 수준만 초록(확인), 주황(대조 필요), 회색(정보 없음), 빨강(미시행)으로 구분한다.
CSS = ''':root{color-scheme:light;--ink:#1b2230;--sub:#5c6675;--mute:#98a1ad;--line:#e6e9ee;--surface:#f5f7fa;--brand:#2b5cff;--brand-deep:#1f47d6;--brand-soft:#edf2ff;--ok:#0b8f5a;--warn:#d9660b;--off:#e03a3a}
*{box-sizing:border-box}
html{-webkit-text-size-adjust:100%;scroll-behavior:smooth}
@media (prefers-reduced-motion:reduce){html{scroll-behavior:auto}}
body{margin:0;background:#fff;color:var(--ink);font:16px/1.7 "Pretendard Variable",Pretendard,-apple-system,BlinkMacSystemFont,"Apple SD Gothic Neo","Malgun Gothic","Noto Sans KR",sans-serif;word-break:keep-all;-webkit-font-smoothing:antialiased}
.wrap{display:block;max-width:920px;margin-left:auto;margin-right:auto;padding-left:20px;padding-right:20px}
a{color:var(--brand-deep);text-underline-offset:3px}
:focus-visible{outline:3px solid var(--brand);outline-offset:2px;border-radius:4px}
.strip{margin:0;background:var(--surface);color:var(--sub);font-size:.8rem;line-height:1.5;padding:7px 0}
.bar{display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:4px 20px;padding-top:14px;padding-bottom:14px}
.brand{display:flex;align-items:center;gap:9px;color:var(--ink);text-decoration:none}
.coin{display:inline-grid;place-items:center;width:30px;height:30px;border-radius:50%;background:var(--brand);color:#fff;font-weight:800;font-size:1rem;line-height:1}
.brand strong{font-size:1.35rem;font-weight:800;letter-spacing:-.03em}
.nav{display:flex;flex-wrap:wrap;gap:2px 22px;font-size:.95rem;font-weight:600}
.nav a{color:var(--sub);text-decoration:none;padding:4px 0}
.nav a:hover,.nav a[aria-current=page]{color:var(--ink)}
.nav a[aria-current=page]{box-shadow:inset 0 -2px 0 var(--brand)}
.hero{background:var(--brand-soft);padding:44px 0 48px}
.crumb{font-size:.86rem;color:var(--sub);margin:0 0 10px}
.crumb a{color:var(--sub)}
h1{font-size:2.15rem;line-height:1.28;font-weight:800;letter-spacing:-.03em;margin:0}
h1 span{display:block}
.lead{margin:14px 0 0;max-width:36em;color:var(--sub);font-size:1.05rem}
.levelline{margin:12px 0 0;font-weight:600}
.picker,.calc{background:#fff;border-radius:20px;padding:22px;margin-top:28px}
.picker h2{font-size:1.05rem;letter-spacing:-.01em;margin:0 0 14px}
.lv{font-weight:700}
.lv-ok{color:var(--ok)}
.lv-warn{color:var(--warn)}
.lv-mute{color:var(--mute)}
.lv-off{color:var(--off)}
.gugrid{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;margin:0;padding:0;list-style:none}
@media (min-width:640px){.gugrid{grid-template-columns:repeat(5,1fr)}}
.gugrid a{display:flex;justify-content:space-between;align-items:center;gap:4px;min-width:0;padding:11px 13px;border-radius:12px;background:var(--surface);color:var(--ink);text-decoration:none;font-weight:600;white-space:nowrap;transition:background-color .15s}
.gugrid a:hover{background:var(--brand-soft)}
.gugrid a[aria-current=page]{background:var(--brand);color:#fff}
.gugrid a[aria-current=page] .lv{color:#fff}
.legend{display:flex;flex-wrap:wrap;gap:2px 16px;list-style:none;margin:14px 0 0;padding:0;font-size:.84rem;color:var(--sub)}
main.wrap{padding-top:4px}
h2{font-size:1.35rem;font-weight:800;letter-spacing:-.02em;margin:56px 0 14px}
main > h2:first-child{margin-top:40px}
.count{margin:0 0 18px;color:var(--sub);max-width:42em}
.count b{color:var(--ink)}
.asof{font-size:.84rem;color:var(--mute);margin:10px 0 0}
.calc > label{display:block;font-weight:700;font-size:.92rem;margin-bottom:8px}
input[type=number]{width:100%;max-width:340px;font:inherit;font-weight:700;font-size:1.15rem;font-variant-numeric:tabular-nums;color:inherit;background:var(--surface);border:1.5px solid transparent;border-radius:12px;padding:12px 14px;min-height:50px}
input[type=number]:focus{border-color:var(--brand);background:#fff}
input[type=radio]{accent-color:var(--brand);width:1.05em;height:1.05em;margin:0}
.help{font-size:.84rem;color:var(--sub);margin:8px 0 0}
.tier{border:0;padding:0;margin:18px 0 0;display:flex;flex-wrap:wrap;gap:6px 20px}
.tier legend{font-weight:700;font-size:.92rem;padding:0;margin-bottom:4px}
.tier label{display:flex;gap:7px;align-items:center}
.sum{display:flex;flex-wrap:wrap;align-items:flex-end;gap:14px 44px;margin-top:22px;padding-top:20px;border-top:1px solid var(--line)}
.sum span{display:block;font-size:.88rem;color:var(--sub)}
.sum b{display:block;font-variant-numeric:tabular-nums;letter-spacing:-.02em;line-height:1.25;white-space:nowrap}
.sum .get b{font-size:clamp(2rem,9vw,2.6rem);font-weight:800;color:var(--brand)}
.sum .pay b{font-size:1.35rem;font-weight:700;padding-bottom:4px}
table{border-collapse:collapse;width:100%}
.facts th,.facts td{text-align:left;vertical-align:top;padding:13px 0;border-bottom:1px solid var(--line);font-size:.98rem}
.facts th{width:7.5em;font-weight:600;color:var(--sub);padding-right:12px;white-space:nowrap}
.remark{background:#fff5e9;color:#7a3e06;border-radius:14px;padding:13px 16px;font-size:.93rem;margin:16px 0 0;max-width:46em}
.src{font-size:.9rem;color:var(--sub);margin:16px 0 0}
.tablewrap{border:1px solid var(--line);border-radius:16px;overflow:hidden}
.ledger{font-size:.95rem}
.ledger th,.ledger td{padding:12px 14px;border-bottom:1px solid var(--line);text-align:left;vertical-align:top}
.ledger thead th{background:var(--surface);color:var(--sub);font-weight:600;font-size:.84rem;white-space:nowrap}
.ledger td:first-child a{color:var(--ink);font-weight:700;text-decoration:none}
.ledger td:first-child a:hover{color:var(--brand-deep);text-decoration:underline}
.ledger .num{text-align:right;font-variant-numeric:tabular-nums;white-space:nowrap}
.ledger .cap{font-weight:700}
.ledger .na{color:var(--mute);font-weight:400}
.ledger .mark{white-space:nowrap}
.ledger tbody tr:last-child td{border-bottom:0}
.ledger tbody tr:hover td{background:var(--surface)}
.ledger .period{display:none}
@media (min-width:640px){.ledger .period{display:table-cell}}
.text p,.text li{max-width:42em}
.text ul{padding-left:1.2em;margin:0}
.text li{margin:8px 0}
.text ul li::marker{color:var(--brand)}
.steps{list-style:none;padding:0;margin:0;counter-reset:step}
.steps li{counter-increment:step;position:relative;padding-left:44px;margin:14px 0;min-height:30px}
.steps li::before{content:counter(step);position:absolute;left:0;top:-1px;display:grid;place-items:center;width:30px;height:30px;border-radius:50%;background:var(--brand-soft);color:var(--brand-deep);font-weight:800;font-size:.92rem}
details{background:var(--surface);border-radius:14px;margin:8px 0;padding:0 18px;max-width:46em}
summary{display:flex;justify-content:space-between;gap:12px;font-weight:700;cursor:pointer;padding:15px 0;list-style:none}
summary::-webkit-details-marker{display:none}
summary::after{content:"+";color:var(--brand);font-weight:700;font-size:1.25rem;line-height:1.35}
details[open] summary::after{content:"\\2212"}
details p{margin:0;padding:0 0 16px;color:var(--sub)}
footer{margin-top:72px;background:var(--surface);padding:28px 0 40px;font-size:.86rem;color:var(--sub)}
footer p{margin:4px 0;max-width:46em}
footer a{color:var(--sub)}
.footbrand{font-weight:800;font-size:1rem;color:var(--ink)}
.footlinks{display:flex;gap:18px;padding-top:8px}
@media (max-width:639px){
h1{font-size:1.6rem}
.hero{padding:30px 0 34px}
.lead{font-size:1rem}
.picker,.calc{padding:16px;border-radius:18px;margin-top:22px}
.gugrid{gap:6px}
.gugrid a{padding:10px;font-size:.94rem}
h2{font-size:1.22rem;margin-top:48px}
.ledger th,.ledger td{padding:11px 10px}
}
'''

JS = '''(function(){
  var box = document.getElementById('calc'), p = document.getElementById('price');
  if(!box || !p) return;
  function won(n){return Number(n).toLocaleString('ko-KR') + '원'}
  function terms(){
    var r = document.querySelector('input[name=tier]:checked');
    return r && r.value === 'v' ? {rate:+box.dataset.vrate, cap:+box.dataset.vcap} : {rate:+box.dataset.rate, cap:+box.dataset.cap};
  }
  function run(){
    var t = terms(), price = Number(p.value), est = price > 0 ? Math.min(Math.floor(price * t.rate / 100), t.cap) : 0;
    document.getElementById('get').textContent = won(est);
    document.getElementById('pay').textContent = won(Math.max(price - est, 0));
    var a = document.getElementById('f-rate'), b = document.getElementById('f-cap');
    if(a) a.textContent = '구매 금액의 ' + t.rate + '%';
    if(b) b.textContent = won(t.cap);
  }
  p.addEventListener('input', run);
  document.addEventListener('change', function(ev){ if(ev.target.name === 'tier') run(); });
  run();
})();
'''

OUT.mkdir(parents=True, exist_ok=True)
for p in OUT.iterdir():  # 글꼴 폴더만 남기고 이전 결과물을 지운다
    if p.name in KEEP: continue
    shutil.rmtree(p) if p.is_dir() else p.unlink()
(OUT / 'seoul').mkdir()
(OUT / '.nojekyll').write_text('', encoding='utf-8')  # 파일을 가공 없이 그대로 게시하게 한다
(OUT / 'style.css').write_text(CSS, encoding='utf-8')
(OUT / 'calc.js').write_text(JS, encoding='utf-8')
(OUT / 'index.html').write_text(page(f'{YEAR}년 서울 자치구별 음식물처리기 구매 보조금 조회 | 머니줍',
    '서울 25개 자치구의 가정용 음식물처리기(소형감량기) 구매 보조금을 자치구별로 정리했습니다. 지원율, 최대 금액, 신청 기간을 구청 공고와 대조해 확인 수준과 출처를 함께 표시합니다.',
    index_hero, index, current='home'), encoding='utf-8')
(OUT / 'about.html').write_text(page('머니줍 소개', '머니줍은 지자체 보조금 정보를 구청 공고와 대조해 정리하는 개인 운영 사이트입니다.', about_hero, about, current='about'), encoding='utf-8')
(OUT / 'privacy.html').write_text(page('개인정보처리방침 | 머니줍', '머니줍의 개인정보처리방침입니다.', '<h1>개인정보처리방침</h1>', privacy), encoding='utf-8')
for d in LIST: (OUT / 'seoul' / f'{SLUG[d["name"]]}.html').write_text(district(d), encoding='utf-8')
if not (OUT / 'fonts' / 'pretendard.css').exists(): print('주의: docs/fonts/pretendard.css가 없습니다. 기기 기본 글꼴로 표시됩니다.')
print('pages:', len(list(OUT.rglob('*.html'))))
