"""Onafhankelijke toets van de rekenkern in rekenhulp_watersysteem_eenvoudig.html.
De kern draait in Node; Python rekent dezelfde gevallen na met een andere methode
(numerieke doorsneden, differentiaalvergelijking met scipy, handformules).
Nodig: Node.js en Python met numpy en scipy. Draaien: python toets/toets.py"""
import json, math, pathlib, random, re, subprocess
import numpy as np
from scipy.integrate import solve_ivp, quad
from scipy.optimize import brentq
G = 9.81
html = pathlib.Path(__file__).parent.parent.joinpath("rekenhulp_watersysteem_eenvoudig.html").read_text(encoding="utf-8")
kern = re.search(r'<script id="kern">(.*?)</script>', html, re.S).group(1)
def js(exprs):
    code = kern + "\nconst H=Hydro;console.log(JSON.stringify([" + ",\n".join(exprs) + "]))"
    r = subprocess.run(["node", "-"], input=code, text=True, capture_output=True, encoding="utf-8")
    assert r.returncode == 0, r.stderr[-2000:]
    return json.loads(r.stdout)
fouten = 0
def rapport(naam, afw, eis, eenheid=""):
    global fouten
    m = float(np.max(np.abs(afw))); ok = m <= eis; fouten += not ok
    print(f"{'OK  ' if ok else 'FOUT'} {naam}: grootste afwijking {m:.3g} {eenheid} (eis {eis:g}, {np.size(afw)} gevallen)")
rnd = random.Random(1)
# --- 1 doorsnede ronde duiker met slib: oppervlak en omtrek door integratie
ex, ref = [], []
for _ in range(60):
    D = rnd.uniform(.3, 2); s = rnd.choice([0, rnd.uniform(0, .4) * D]); y = rnd.uniform(.02, 1.0) * (D - s)
    w = lambda z: 2 * math.sqrt(max(z * (D - z), 0))
    A = quad(w, s, s + y)[0]
    hoek = lambda z: math.acos(max(-1, min(1, 1 - 2 * z / D)))
    ref.append([A, D * (hoek(s + y) - hoek(s)) + w(s)]); ex.append(f"H.rond({D},{s}).geo({y})")
r = js(ex); rapport("doorsnede rond met slib", [[a["A"] - b[0], a["P"] - b[1]] for a, b in zip(r, ref)], 1e-6, "m2 of m")
# --- 2 watergang: ODE dy/dx i.p.v. energiestappen
def trap(b, m, y): return (b + m*y)*y, b + 2*y*math.hypot(1, m), b + 2*m*y
ex, ref = [], []
while len(ex) < 60:
    Q = rnd.uniform(.02, 3); b = rnd.uniform(.5, 6); m = rnd.uniform(0, 3); L = rnd.uniform(50, 3000)
    h0 = rnd.uniform(.4, 2.5); ib = rnd.choice([0, rnd.uniform(-2e-4, 6e-4)]); ks = rnd.uniform(8, 45)
    def rhs(x, y):
        A, P, T = trap(b, m, y[0]); k = ks
        return [((Q/A)**2 / (k*k*(A/P)**(4/3)) - ib) / (1 - Q*Q*T/(G*A**3))]
    A, P, T = trap(b, m, h0)
    if Q*Q*T/(G*A**3) > .3: continue
    sol = solve_ivp(rhs, (0, L), [h0], rtol=1e-9, atol=1e-10)
    if not sol.success: continue
    ref.append(ib*L + sol.y[0, -1]); ex.append(f"H.watergang({{Q:{Q},b:{b},m:{m},L:{L},zbov:{ib*L},zben:0,peil:{h0},ks:y=>{ks}}}).zbov")
rapport("watergang, peil bovenstrooms", np.array(js(ex)) - ref, 5e-4, "m")
# --- 3 evenwichtsdiepte en grensdiepte
ex, ref = [], []
for _ in range(40):
    Q = rnd.uniform(.05, 5); b = rnd.uniform(.5, 5); m = rnd.uniform(0, 3); ib = rnd.uniform(5e-5, 2e-3); k = rnd.uniform(10, 40)
    def man(y): A, P, T = trap(b, m, y); return k*A*(A/P)**(2/3)*math.sqrt(ib) - Q
    def kr(y): A, P, T = trap(b, m, y); return Q*math.sqrt(T/A)/A - math.sqrt(G)
    ref += [brentq(man, 1e-6, 50), brentq(kr, 1e-4, 50)]
    ex += [f"H.evenwichtsdiepte({Q},H.trapezium({b},{m}),y=>{k},{ib})", f"H.grensdiepte({Q},H.trapezium({b},{m}))"]
rapport("evenwichts- en grensdiepte", np.array(js(ex)) - ref, 1e-6, "m")
# --- 4 volle duiker: SOBEK vgl. 6.63-6.67, rond, rechthoekig, met en zonder Aw
ex, ref = [], []
for i in range(60):
    k = rnd.uniform(40, 100); L = rnd.uniform(3, 80); xi = rnd.choice([.2, .5, .9]); Aw = rnd.choice([None, rnd.uniform(4, 15)])
    if i % 2: D = rnd.uniform(.3, 1.5); A = math.pi*D*D/4; R = D/4; d = f"H.rond({D})"; h = D
    else: b, h = rnd.uniform(.5, 2), rnd.uniform(.5, 1.5); A = b*h; R = A/(2*(b+h)); d = f"H.rechthoek({b},{h})"
    Q = A*rnd.uniform(.05, 1.5); C = k*R**(1/6)
    xs = xi + 2*G*L/(C*C*R) + (1 if Aw is None else (1-A/Aw)**2)
    ref.append((Q/A)**2/(2*G)*xs)
    ex.append(f"H.duiker({{Q:{Q},d:{d},L:{L},bokbov:0,bokben:0,peil:{h+1},ks:{k},xin:{xi},Aw:{'null' if Aw is None else Aw}}}).opstuwing")
rapport("volle duiker tegen SOBEK-formule", (np.array(js(ex)) - ref)*1000, 1e-3, "mm")
# --- 5 deels gevulde ronde duiker: ODE door de buis
ex, ref = [], []
def buis(D, y):
    th = 2*math.acos(1-2*y/D); return D*D/8*(th-math.sin(th)), D*th/2, D*math.sin(th/2)
while len(ex) < 60:
    D = rnd.uniform(.5, 1.5); y0 = rnd.uniform(.4, .85)*D; L = rnd.uniform(5, 50); k = rnd.choice([75, 90]); xi = .5
    A, P, T = buis(D, y0); Q = A*rnd.uniform(.05, .8); ib = rnd.choice([0, .001])
    if Q*Q*T/(G*A**3) > .5: continue
    def rhs(x, y):
        A, P, T = buis(D, min(y[0], D*.99999)); return [((Q/A)**2/(k*k*(A/P)**(4/3)) - ib)/(1-Q*Q*T/(G*A**3))]
    y1 = solve_ivp(rhs, (0, L), [y0], rtol=1e-10, atol=1e-11).y[0, -1]
    if y1 > .95*D: continue
    A1 = buis(D, y1)[0]; ref.append(ib*L + y1 + (1+xi)*(Q/A1)**2/(2*G) - y0)
    ex.append(f"H.duiker({{Q:{Q},d:H.rond({D}),L:{L},bokbov:{ib*L},bokben:0,peil:{y0},ks:{k},xin:{xi}}}).opstuwing")
rapport("deels gevulde duiker tegen ODE", (np.array(js(ex)) - ref)*1000, .05, "mm")
# --- 6 stuw: SOBEK vgl. 6.144-6.151 (m = ce*cw), Villemonte, terugrekenen
ex, ref = [], []
def sobek(m, B, h1, h2):
    return m*B*2/3*math.sqrt(2/3*G)*h1**1.5 if h1 > 1.5*h2 else m*B*math.sqrt(2*G*(h1-h2))*h2
for _ in range(120):
    m = rnd.uniform(.8, 1.4); B = rnd.uniform(.5, 6); h1 = rnd.uniform(.05, .8); z2 = h1*rnd.uniform(-1, .98)
    ex.append(f"H.stuwQ({{m:{m},B:{B},kruin:0,z1:{h1},z2:{z2},scherp:false}})"); ref.append(sobek(m, B, h1, z2))
    ex.append(f"H.stuwQ({{m:{m},B:{B},kruin:0,z1:{h1},z2:{z2},scherp:true}})")
    ref.append(m*B*math.sqrt(8/27*G)*h1**1.5*(1-(max(z2, 0)/h1)**1.5)**.385)
rapport("stuw tegen SOBEK-formule en Villemonte", np.array(js(ex)) - ref, 1e-9, "m3/s")
ex, ref = [], []
for _ in range(80):
    B = rnd.uniform(.5, 6); h1 = rnd.uniform(.05, .8); z2 = h1*rnd.uniform(-1, .95); sch = rnd.choice(["true", "false"])
    s = f"m:1.1,B:{B},kruin:0,z1:{h1},z2:{z2},scherp:{sch}"; q = f"H.stuwQ({{{s}}})"
    ex += [f"H.stuwPeil({{{s},Q:{q}}})", f"H.stuwBreedte({{{s},Q:{q}}})", f"H.stuwKruin({{{s},Q:{q}}})"]; ref += [h1, B, 0]
rapport("stuw terugrekenen peil/breedte/kruin", np.array(js(ex)) - ref, 1e-6, "m")
# Cultuurtechnisch Vademecum tabel 1.1.15 (blz. 826): Qh, breedte, overstorthoogte bij m = 1,1
cv = [(.4, 1.3, .30), (.4, .5, .57), (1, 3.25, .30), (1, 1.25, .57), (2, 6.5, .30), (2, 2.5, .57)]
a = js([f"H.stuwPeil({{m:1.1,B:{b},kruin:0,z2:-1,scherp:false,Q:{q}}})" for q, b, h in cv])
rapport("Vademecum: overstorthoogte tabel 1.1.15", [x-h for x, (q, b, h) in zip(a, cv)], .006, "m")
# --- 7 gepubliceerd voorbeeld: Chow (1959) vb. 10-1, b=20 ft, 1:2, S0=0,0016, n=0,025, Q=400 cfs: yn=3,36 ft
ft = .3048; a = js([f"H.evenwichtsdiepte({400*ft**3},H.trapezium({20*ft},2),y=>40,0.0016)"])[0]/ft
rapport("Chow: evenwichtsdiepte 3,36 ft", a-3.36, .01, "ft")
# Cultuurtechnisch Vademecum fig. 1.1.11 (blz. 785): b=1,50, 1:1,5, kM=33,8h^1/3; bij de halve afvoer h = 0,742 maal 1,00 m
a = js(["(()=>{const d=H.trapezium(1.5,1.5),k=y=>33.8*Math.cbrt(y),G=d.geo(1),S=1e-4,Q=33.8*G.A*(G.A/G.P)**(2/3)*Math.sqrt(S);return H.evenwichtsdiepte(Q/2,d,k,S)})()"])[0]
rapport("Vademecum: waterdiepte bij halve afvoer", a-.742, .004, "m")
# --- 8 overgangen: opstuwing moet doorlopen als peil langs de bovenkant stijgt, en positief blijven
for naam, d in [("rond", "H.rond(0.8)"), ("rechthoekig", "H.rechthoek(1.5,0.8)")]:
    ys = np.linspace(.3, 1.2, 181); r = np.array(js([f"H.duiker({{Q:0.3,d:{d},L:12,bokbov:0,bokben:0,peil:{y},ks:75,xin:.5}}).opstuwing" for y in ys]))
    print(f"     {naam}: opstuwing {r[0]*1000:.1f} mm bij peil 0,30 m, {r[-1]*1000:.1f} mm vol; grootste sprong {max(abs(np.diff(r)))*1000:.2f} mm, stijging {max(0,max(np.diff(r)))*1000:.2f} mm")
    fouten += not (r > 0).all()
print("ALLES GOED" if not fouten else f"{fouten} FOUT(EN)"); raise SystemExit(bool(fouten))
