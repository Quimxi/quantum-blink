import pygame
import sys
import math
import os
import unicodedata
import numpy as np
from scipy.constants import physical_constants
import matplotlib.colors as mcolors
import scipy.special as sp
import seaborn as sns
import random
import json
import datetime

def _strip_acc(text):
    """Elimina accents diacrítics per compatibilitat amb fonts ASCII (Press Start 2P)."""
    return ''.join(c for c in unicodedata.normalize('NFD', str(text))
                   if unicodedata.category(c) != 'Mn')

class _FontW:
    """Wrapper que elimina accents automàticament en totes les crides render/size."""
    __slots__ = ('_f',)
    def __init__(self, font): self._f = font
    def render(self, text, antialias, color, bg=None):
        s = _strip_acc(text)
        return self._f.render(s, antialias, color, bg) if bg else self._f.render(s, antialias, color)
    def size(self, text):         return self._f.size(_strip_acc(text))
    def get_height(self):         return self._f.get_height()
    def get_linesize(self):       return self._f.get_linesize()
    def __getattr__(self, name):  return getattr(self._f, name)

# --------------------------------------
# Inicialització de Pygame (abans de constants per evitar errors)
# --------------------------------------
pygame.init()
pygame.mixer.init()

# --------------------------------------
# Constants globals
# --------------------------------------
musica = {
    "menu": "sons/menu.mp3",
    "jugant": "sons/jugant.mp3",
}

# Constants de la finestra i joc
AMPLADA = 1000  # amplada de la finestra en pixels
ALTURA = 800  # altura de la finestra en pixels
FPS = 120  # fotogrames per segon (cap màxim; la velocitat real ve del delta-time)
FPS_SCALE = 1.0  # actualitzat automàticament cada frame segons el temps real
BLANC = (255, 255, 255)
NEGRE = (0, 0, 0)
GRIS_BLAU = (50, 50, 100)

# --- Paleta neó Quantum Blink ---
NEO_VERD    = (0, 255, 150)    # Principal: menú, títols, victòries
NEO_CYAN    = (0, 210, 255)    # Secundari: HUD, info
NEO_LILA    = (180, 80, 255)   # Accent: estat quàntic, Zeeman+
NEO_MAGENTA = (255, 50, 200)   # Zeeman-, perills menors
NEO_PERILL  = (255, 55, 75)    # Derrota, ionització, errors
NEO_WARN    = (255, 200, 30)   # Advertències, ratxa, groc
NEO_BLANC   = (220, 230, 255)  # Text principal (lleugerament blau)
NEO_GRIS    = (100, 110, 150)  # Text secundari
NEO_FONS    = (3, 3, 12)       # Fons de pantalla
NEO_PANEL   = (10, 10, 28)     # Fons de panells
NEO_BORDE   = (35, 35, 90)     # Vores de panells inactius
RATXA_WINS = 0  # comptador de victòries consecutives
MODE_DIFICULTAT = 0  # 0: N Fàcil, 1: L Mitjà, 2: M Difícil

# Constants per a l'animacio de l'atom
ESCALA_ATOM = 1.0  # escala inicial de la visualitzacio de l'atom
ESCALA_OBJECTIU = 1.05  # escala maxima durant l'animacio
VELOCITAT_ESCALA = 0.075  # velocitat de la transicio d'escala
EN_TRANSICIO = False  # indica si hi ha una animacio de transicio activa
TEMPS_TRANSCORREGUT = 0  # temps acumulat per a animacions

# Constants per a l'atom d'hidrogen
RESOLUCIO_GRAELLA = 300  # resolucio de la graella per calcular densitats
MAX_N = 5  # maxim nombre quantic principal (n=1 a 5)
FACTOR_A0 = 0.4  # factor d'escala per al radi de bohr

# Constants per a l'ull (simula observacio quantica)
MAX_FRAMES_ULL = 5  # nombre de frames de l'animacio de l'ull
ALFA_ULL_TANCAT = 40  # transparencia quan l'ull esta tancat
ALFA_ULL_OBERT = 180  # transparencia quan l'ull esta obert

# Constants per a l'automatització de l'ull
INTERVAL_CICLE_ULL = 15  # temps total del cicle (10 segons obert + 5 segons tancat)
DURADA_ULL_OBERT = 10  # temps que l'ull roman obert (segons)
DURADA_ULL_TANCAT = 5  # temps que l'ull roman tancat (segons)

# Constants per a l'electro
ACCELERACIO = 1  # increment de velocitat per tecla
FRICCIO = 0.9  # factor de friccio per inercia
RADI_ELECTRO = 2  # radi de l'electro en pixels
COLOR_ELECTRO = (100, 255, 255)  # color cian amb glow
VELOCITAT_MAXIMA = 20  # velocitat maxima en pixels/segon
ANGLE = 0  # angle inicial de l'electro
delta_ANGLE = 0
ANGLE_prev = 0
mode_zeeman_positiu = False
mode_zeeman_negatiu = False

# Constants per a fotons
INTERVAL_FOTONS = 1.0  # interval entre generacio de fotons (segons)

ajuda_pagina = 0  # pagina actual de l'ajuda

# Estats del joc
MENU = "menu"
JUGANT = "jugant"
AJUDA = "ajuda"
PAUSA = "pausa"
FINAL_JOC = "final_joc"
RANQUING = "ranquing"
VICTORIA = "victoria"
CONFIGURACIO = "configuracio"
CREDITS = "credits"

# --------------------------------------
# Sistema de traducció
# --------------------------------------
_TRADUCCIONS = {
    # Botons principals
    "Iniciar":          {"ca": "Iniciar",       "en": "Start",          "es": "Iniciar"},
    "Ajuda":            {"ca": "Ajuda",          "en": "Help",           "es": "Ayuda"},
    "Ranquing":         {"ca": "Ranquing",       "en": "Rankings",       "es": "Ranking"},
    "Configuracio":     {"ca": "Configuracio",   "en": "Settings",       "es": "Ajustes"},
    "Credits":          {"ca": "Credits",        "en": "Credits",        "es": "Creditos"},
    "< Enrere":         {"ca": "< Enrere",       "en": "< Back",         "es": "< Volver"},
    "Menu":             {"ca": "Menu",           "en": "Menu",           "es": "Menu"},
    "Endavant >":       {"ca": "Endavant >",     "en": "Next >",         "es": "Siguiente >"},
    "continuar":        {"ca": "Continuar",      "en": "Continue",       "es": "Continuar"},
    "menu":             {"ca": "menu",           "en": "menu",           "es": "menu"},
    "Seguent nivell":   {"ca": "Seguent nivell", "en": "Next level",     "es": "Nivel siguiente"},
    # Títols d'estat
    "PAUSA":            {"ca": "PAUSA",          "en": "PAUSE",          "es": "PAUSA"},
    "has perdut":       {"ca": "has perdut",     "en": "game over",      "es": "has perdido"},
    "Has guanyat!":     {"ca": "Has guanyat!",   "en": "You Win!",       "es": "Has ganado!"},
    "Ranquing_titol":   {"ca": "Ranquing",       "en": "Rankings",       "es": "Ranking"},
    # Settings
    "Settings_titol":   {"ca": "Configuracio",   "en": "Settings",       "es": "Ajustes"},
    "Pantalla completa":{"ca": "Pantalla completa","en":"Full screen",    "es": "Pantalla completa"},
    "Volum musica":     {"ca": "Volum musica",   "en": "Music volume",   "es": "Volumen musica"},
    "Volum efectes":    {"ca": "Volum efectes",  "en": "SFX volume",     "es": "Volumen efectos"},
    "Slow Mode (50%)":  {"ca": "Slow Mode (50%)","en":"Slow Mode (50%)", "es": "Modo lento (50%)"},
    "Idioma:":          {"ca": "Idioma:",        "en": "Language:",      "es": "Idioma:"},
    "F11_info":         {"ca": "F11 - pantalla completa", "en": "F11 - fullscreen", "es": "F11 - pantalla completa"},
    # HUD
    "Punts:":           {"ca": "Punts:",         "en": "Score:",         "es": "Puntos:"},
    "Ratxa":            {"ca": "Ratxa",          "en": "Streak",         "es": "Racha"},
    "Mode:":            {"ca": "Mode:",          "en": "Mode:",          "es": "Modo:"},
    # Noms de dificultat
    "FACIL":            {"ca": "FACIL",          "en": "EASY",           "es": "FACIL"},
    "MITJA":            {"ca": "MITJA",          "en": "MEDIUM",         "es": "MEDIO"},
    "DIFICIL":          {"ca": "DIFICIL",        "en": "HARD",           "es": "DIFICIL"},
    # Text peu de menú
    "Dificultat:":      {"ca": "Dificultat:",    "en": "Difficulty:",    "es": "Dificultad:"},
    "Ratxa:":           {"ca": "Ratxa:",         "en": "Streak:",        "es": "Racha:"},
    "Nom del jugador:": {"ca": "Nom del jugador:","en":"Player name:",   "es": "Nombre jugador:"},
    "Proper nivell:":   {"ca": "Proper nivell:", "en": "Next level:",    "es": "Proximo nivel:"},
    # Achievements
    "ach_primera_ionitzacio":{"ca":"Ionitzacio Esquivada","en":"Ionization Dodged","es":"Ionizacion Esquivada"},
    "ach_zeeman_master":     {"ca":"Zeeman Master",       "en":"Zeeman Master",    "es":"Zeeman Master"},
    "ach_speed_runner":      {"ca":"Speed Runner",        "en":"Speed Runner",     "es":"Speed Runner"},
    "ach_ratxa_10":          {"ca":"Ratxa x10",           "en":"Streak x10",       "es":"Racha x10"},
    "ach_espectroscopista":  {"ca":"Espectroscopista",    "en":"Spectroscopist",   "es":"Espectroscopista"},
    "ach_pacifista":         {"ca":"Pacifista",           "en":"Pacifist",         "es":"Pacifista"},
    # Ranquing sense dades
    "No hi ha puntuacions":  {"ca":"No hi ha puntuacions","en":"No scores yet",   "es":"Sin puntuaciones"},
    # Ajuda — títols de pàgina
    "help_t0": {"ca":"Benvingut a Quantum Blink","en":"Welcome to Quantum Blink","es":"Bienvenido a Quantum Blink"},
    "help_t1": {"ca":"Controls",                 "en":"Controls",                "es":"Controles"},
    "help_t2": {"ca":"Fotons i Energia",          "en":"Photons & Energy",        "es":"Fotones y Energia"},
    "help_t3": {"ca":"Nombres Quantics",          "en":"Quantum Numbers",         "es":"Numeros Cuanticos"},
    "help_t4": {"ca":"Modes de Dificultat",       "en":"Difficulty Modes",        "es":"Modos de Dificultad"},
    "help_t5": {"ca":"Efecte Zeeman",             "en":"Zeeman Effect",           "es":"Efecto Zeeman"},
    "help_t6": {"ca":"Puntuacio i Ranquing",      "en":"Score & Rankings",        "es":"Puntuacion y Ranking"},
    # Missatge victoria
    "has reproduit": {"ca":"Has reproduit correctament {}!","en":"Correctly reproduced {}!","es":"Has reproducido correctamente {}!"},
    "Ratxa:_v":      {"ca":"Ratxa:",              "en":"Streak:",                 "es":"Racha:"},
    "Proper nivell:_v":{"ca":"Proper nivell:",    "en":"Next level:",             "es":"Proximo nivel:"},
}

def t(clau):
    """Retorna la cadena traduïda a l'idioma actual (CONFIG['idioma'])."""
    idioma = CONFIG.get("idioma", "ca") if "CONFIG" in globals() else "ca"
    entrada = _TRADUCCIONS.get(clau)
    if entrada is None:
        return clau  # Fallback: retorna la clau literal
    return entrada.get(idioma, entrada.get("ca", clau))

# --------------------------------------
# Funcions auxiliars
# --------------------------------------
def carregar_ranking():
    """Carrega el ranking des de fitxer JSON."""
    fitxer = "ranking.json"
    if os.path.exists(fitxer):
        with open(fitxer, 'r') as f:
            dades = json.load(f)
        # Ordenar per punts de forma descendent i agafar les 5 millors
        llista_ordenada = sorted(dades, key=lambda x: x['punts'], reverse=True)[:5]
        return llista_ordenada
    return [{"nom": t("No hi ha puntuacions") if "CONFIG" in globals() else "No scores", "punts": 0, "data": ""}]

def carregar_noms():
    """Carrega noms únics del ranking."""
    noms = []
    if os.path.exists("ranking.json"):
        with open("ranking.json", "r") as f:
            try:
                dades = json.load(f)
                noms = list({entrada["nom"] for entrada in dades})
            except:
                noms = []
    return noms

def guardar_ranking(nom, punts):
    """Guarda una nova entrada al ranking i manté les 50 millors."""
    try:
        with open("ranking.json", "r") as f:
            ranking = json.load(f)
    except:
        ranking = []
    ranking.append({
        "nom": nom,
        "punts": punts,
        "data": datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
    })
    ranking = sorted(ranking, key=lambda x: x['punts'], reverse=True)[:50]
    with open("ranking.json", "w") as f:
        json.dump(ranking, f, indent=4)
    
    return list({entrada["nom"] for entrada in ranking})

def carregar_achievements():
    """Carrega achievements des de achievements.json."""
    tots = {"primera_ionitzacio": False, "zeeman_master": False, "speed_runner": False,
            "ratxa_10": False, "espectroscopista": False, "pacifista": False}
    if os.path.exists("achievements.json"):
        try:
            with open("achievements.json", "r") as f:
                guardat = json.load(f)
            tots.update(guardat)
        except:
            pass
    return tots

def guardar_achievements_fitxer(ach):
    """Guarda achievements a achievements.json."""
    with open("achievements.json", "w") as f:
        json.dump(ach, f, indent=2)

def carregar_config():
    """Carrega la configuració des de config.json (crea valors per defecte si no existeix)."""
    defecte = {"fullscreen": False, "volum_musica": 0.3, "volum_efectes": 1.0,
                "idioma": "ca", "daltonisme": False, "slow_mode": False}
    if os.path.exists("config.json"):
        try:
            with open("config.json", "r") as f:
                cfg = json.load(f)
            for k, v in defecte.items():
                cfg.setdefault(k, v)
            return cfg
        except:
            pass
    return defecte

def guardar_config(cfg):
    """Guarda la configuració a config.json."""
    with open("config.json", "w") as f:
        json.dump(cfg, f, indent=2)

def ratoliVirtual(pos):
    """Converteix coordenades físiques del ratolí a coordenades virtuals (1000×800).
    Usa escalat directe (sense letterbox) perquè SURF_JOC omple tota la finestra."""
    _rw, _rh = PANTALLA.get_size()
    return (pos[0] * AMPLADA / _rw, pos[1] * ALTURA / _rh)

def canviar_musica(nom, fade_ms=2000, volum=0.3):
    """Canvia la música amb fade in/out."""
    pygame.mixer.music.fadeout(fade_ms)
    pygame.mixer.music.load(musica[nom])
    pygame.mixer.music.set_volume(volum)
    pygame.mixer.music.play(-1, fade_ms=fade_ms)

def generar_transicio_objectiu():
    """Genera una transició aleatòria i el seu color per a l'espectre a reproduir."""
    global TRANSICIO_OBJECTIU 
    n_inicial = random.choice([n for n in range(2, MAX_N + 1) if n != N_SELECCIONAT]) if N_SELECCIONAT != 1 else random.choice(list(range(2, MAX_N + 1)))
    n_final = random.choice(list(range(1, n_inicial)))  
    l_inicial = 0
    l_final = 0
    m_inicial = 0  
    m_final = 0
    if MODE_DIFICULTAT !=0 :

        while abs(l_final - l_inicial) != 1:
            l_inicial = random.choice(list(range(0,n_inicial)))
            l_final = random.choice(list(range(0,n_final)))
        
        if MODE_DIFICULTAT==2:
            print("Generant m")
            m_inicial = random.choice(list(range(-l_inicial, l_inicial + 1))) 
            print(f"l_inicial: {l_inicial} m_inicial: {m_inicial} ")
            if l_final > l_inicial:
                m_final = random.choice(list(range(-l_final, l_final + 1))) 
            else:
                m_final = m_inicial -1 if m_inicial > 0 else m_inicial +1
            print(f"l_final: {l_final} m_final: {m_final}")

    TRANSICIO_OBJECTIU = (n_inicial, n_final,l_inicial,l_final,m_inicial,m_final)

def energia_foton_adaptada(n_actual):
    """Genera una energia de fotó adaptada al nivell actual, amb varietat i risc."""
    energia_actual = nivell_energia(n_actual)
    energia_ionitzacio = abs(energia_actual)
    energies_candidates = []
    tria = random.random()

    if tria < 0.75:  # 75% → fotó absorbible
        for n_target in range(n_actual + 1, MAX_N + 1):
            delta_e = abs(nivell_energia(n_target) - energia_actual)
            energies_candidates.append(delta_e - random.uniform(0.0, 0.2))
    elif tria < 0.90:  # 15% → fotó ionitzant (perill)
        energies_candidates.append(random.uniform(energia_ionitzacio, energia_ionitzacio * 1.2))

    if not energies_candidates:  # 10% restant → random
        energies_candidates.append(random.uniform(2.0, energia_ionitzacio * 1.1))

    energia_final = random.choice(energies_candidates)

    return max(0.1, energia_final)

def detectar_colisio(pos_electro, radi_electro, pos_foto, radi_foto):
    """Comprova si hi ha col·lisió entre l'electró i un fotó."""
    dx = pos_electro[0] - pos_foto[0]
    dy = pos_electro[1] - pos_foto[1]
    distancia = math.sqrt(dx ** 2 + dy ** 2)
    return distancia <= (radi_electro + radi_foto) * 3

def nivell_energia(n):
    """Calcula l'energia de l'estat quàntic n en eV."""
    return -13.6 / (n ** 2)

def ev_a_color(ev):
    """Converteix energia en eV a color visual atractiu (rang ampliat per joc).

    Física real: Balmer H2 visible (1.9-3.4 eV). Però per diversitat visual
    escalem tot el rang del joc (0.3-14 eV) a l'espectre complet.
    """
    if ev <= 0:
        return NEO_GRIS
    # Rang de joc aproximat: 0.3 eV (Brackett) a 13.6 eV (ionització)
    # Mapem a rang visual complet per maxima varietat
    t = max(0.0, min(1.0, (ev - 0.3) / 13.3))  # 0=vermell/IR, 1=UV/violeta
    if t < 0.12:   return (200, 0, 0)           # IR → vermell fosc
    elif t < 0.22: return (255, 40, 20)          # vermell (Hα 1.89 eV)
    elif t < 0.32: return (255, 140, 0)          # taronja
    elif t < 0.42: return (255, 220, 0)          # groc (Na 2.1 eV)
    elif t < 0.52: return (80, 255, 80)          # verd
    elif t < 0.62: return (0, 220, 255)          # cian (Hβ 2.55 eV)
    elif t < 0.72: return (30, 80, 255)          # blau (Hγ 2.86 eV)
    elif t < 0.85: return (140, 0, 255)          # violeta (Lyman 10+ eV)
    else:          return (255, 0, 200)          # UV → magenta brillant

def comprobar_interaccio_foto(energia_foto, n_actual, velocitat_electro, velocitat_foto, tolerancia_ev=0.2):
    """Determina l'efecte d'un fotó (absorció, ionització o rebot) amb efecte Doppler."""
    global punts_actuals
    energia_actual = nivell_energia(n_actual)
    velocitat_electro_norma = np.linalg.norm(velocitat_electro)
    energia_cinetica = 0.025 * velocitat_electro_norma
    velocitat_relativa = velocitat_foto - velocitat_electro
    direccio_foto = velocitat_foto / np.linalg.norm(velocitat_foto)
    desplacament_doppler = np.dot(velocitat_relativa, direccio_foto)
    energia_efectiva = energia_foto + (energia_cinetica if desplacament_doppler > 0 else -energia_cinetica)
    energia_efectiva = max(0, energia_efectiva)

    for target_n in range(n_actual + 1, MAX_N + 1):
        delta_e = nivell_energia(target_n) - energia_actual
        if abs(energia_efectiva - delta_e) <= tolerancia_ev:
            so_canvi.play()
            punts_actuals += 30
            puntuacions_flotants.append(PuntuacioFlotant("+30"))
            return ("absorcio", target_n, energia_efectiva)

    if energia_efectiva >= abs(energia_actual):
        return ("ionitzacio", None, energia_efectiva)

    so_rebot.play()
    punts_actuals += 10
    puntuacions_flotants.append(PuntuacioFlotant("+10"))
    return ("rebot", None, energia_efectiva)

def obtenir_color(valor):
    """Converteix un valor de densitat en un color RGB usant la paleta mako."""
    rgba = CMAP_MAKO(valor)
    rgb = tuple(int(255 * c) for c in rgba[:3])
    return rgb

def obtenir_color_alpha(valor):
    """Converteix un valor de densitat en un color RGBA usant la paleta mako."""
    rgba = CMAP_MAKO(valor)
    rgba_int = tuple(int(255 * c) for c in rgba)
    return rgba_int

def funcio_radial(n, l, r, a0):
    """Calcula la part radial de la funció d'ona."""
    laguerre = sp.genlaguerre(n - l - 1, 2 * l + 1)
    p = 2 * r / (n * a0)
    constant_factor = np.sqrt(
        ((2 / n * a0) ** 3 * sp.factorial(n - l - 1)) /
        (2 * n * sp.factorial(n + l))
    )
    return constant_factor * np.exp(-p / 2) * (p ** l) * laguerre(p)

def funcio_angular(m, l, theta, phi):
    """Calcula la part angular de la funció d'ona."""
    legendre = sp.lpmv(m, l, np.cos(theta))
    constant_factor = ((-1) ** m) * np.sqrt(
        ((2 * l + 1) * sp.factorial(l - np.abs(m))) /
        (4 * np.pi * sp.factorial(l + np.abs(m)))
    )
    return constant_factor * legendre * np.real(np.exp(1.j * m * phi))

def calcular_funcio_ona(n, l, m, factor_escala_a0):
    """Calcula la funció d'ona per a l'estat (n, l, m)."""
    a0 = factor_escala_a0 * physical_constants['Bohr radius'][0] * 1e+12
    x = y = np.linspace(-ALTURA*2, ALTURA*2, RESOLUCIO_GRAELLA)
    x, y = np.meshgrid(x, y)
    eps = np.finfo(float).eps
    psi = funcio_radial(n, l, np.sqrt((x ** 2 + y ** 2)), a0) * funcio_angular(m, l, np.arctan(x / (y + eps)), 0)
    return psi

def calcular_densitat_probabilitat(n, l, m, factor_escala_a0):
    """Calcula la densitat de probabilitat (|psi|^2) per a l'estat (n, l, m)."""
    if not isinstance(n, int) or n < 1:
        raise ValueError('n ha de ser un enter >= 1')
    if not isinstance(l, int) or not (0 <= l < n):
        raise ValueError('l ha de ser un enter amb 0 <= l < n')
    if not isinstance(m, int) or not (-l <= m <= l):
        raise ValueError('m ha de ser un enter amb -l <= m <= l')
    psi = calcular_funcio_ona(n, l, m, factor_escala_a0)
    densitat_probabilitat = np.abs(psi) ** 2
    return densitat_probabilitat

# --------------------------------------
def render_contorn(font, text, color, contorn=(0, 0, 0)):
    """Renderitza text amb contorn de 1px per llegibilitat sense fons opac."""
    base = font.render(text, True, color)
    w, h = base.get_width() + 2, base.get_height() + 2
    surf = pygame.Surface((w, h), pygame.SRCALPHA)
    ombra = font.render(text, True, contorn)
    for ox, oy in ((-1,-1),(1,-1),(-1,1),(1,1),(0,-1),(0,1),(-1,0),(1,0)):
        surf.blit(ombra, (ox + 1, oy + 1))
    surf.blit(base, (1, 1))
    return surf

# Classes del joc
# --------------------------------------
class Foton:
    """Representa un fotó amb posició, velocitat, energia i rastre visual."""
    def __init__(self):
        self.radi = 3
        self.rastre = []
        vores = ["superior", "inferior", "esquerra", "dreta"]
        vora = np.random.choice(vores)
        if vora == "superior":
            x = np.random.uniform(0, AMPLADA)
            y = -50
        elif vora == "inferior":
            x = np.random.uniform(0, AMPLADA)
            y = ALTURA + 50
        elif vora == "esquerra":
            x = -50
            y = np.random.uniform(0, ALTURA)
        else:
            x = AMPLADA + 50
            y = np.random.uniform(0, ALTURA)
        self.posicio = np.array([x, y], dtype=float)

        objectiu_electro = np.array(POSICIO_ELECTRO)
        direccio = objectiu_electro - self.posicio
        direccio = direccio / np.linalg.norm(direccio)
        angle = np.arctan2(direccio[1], direccio[0])
        desviacio = np.random.uniform(-np.pi / 24, np.pi / 24)
        angle += desviacio
        direccio = np.array([np.cos(angle), np.sin(angle)])
        energia_obj = energia_foton_adaptada(N_SELECCIONAT)
        self.energia = energia_obj
        self.velocitat = direccio * (3.2 + math.sqrt(energia_obj) * 0.85)
        # Color espectral real basat en λ(nm) = hc/E
        self.color = ev_a_color(energia_obj)

    def actualitzar(self):
        self.posicio += self.velocitat * FPS_SCALE
        self.rastre.append(self.posicio.copy())
        if len(self.rastre) > 10:
            self.rastre.pop(0)

    def dibuixar(self, superficie):
        for i, pos in enumerate(self.rastre[:-1]):
            alfa = int(255 * (i / len(self.rastre)))
            resplendor = pygame.Surface((self.radi * 4, self.radi * 4), pygame.SRCALPHA)
            pygame.draw.circle(resplendor, (*self.color, alfa), (self.radi * 2, self.radi * 2), self.radi * 2)
            superficie.blit(resplendor, (pos[0] - self.radi * 2, pos[1] - self.radi * 2))
        pygame.draw.circle(superficie, self.color, self.posicio.astype(int), self.radi)
        # Anell pulsant verd si l'energia coincideix amb una transició absorbible (±0.25 eV)
        _es_absorbible = False
        for _n_t in range(N_SELECCIONAT + 1, MAX_N + 1):
            _delta = abs(nivell_energia(_n_t) - nivell_energia(N_SELECCIONAT))
            if abs(self.energia - _delta) < 0.25:
                _es_absorbible = True
                break
        if _es_absorbible:
            _t = pygame.time.get_ticks() / 400.0
            _r = self.radi + 5 + int(2 * math.sin(_t))
            _ring = pygame.Surface((_r * 2 + 2, _r * 2 + 2), pygame.SRCALPHA)
            pygame.draw.circle(_ring, (*NEO_VERD, 180), (_r + 1, _r + 1), _r, 2)
            superficie.blit(_ring, (int(self.posicio[0]) - _r - 1, int(self.posicio[1]) - _r - 1))
        ev_surf = render_contorn(FONT, f"{self.energia:.1f}eV", NEO_BLANC)
        tx = int(self.posicio[0]) - ev_surf.get_width() // 2
        ty = int(self.posicio[1]) - self.radi - ev_surf.get_height() - 2
        superficie.blit(ev_surf, (tx, ty))

class PuntuacioFlotant:
    """Representa una puntuació flotant que apareix a pantalla."""
    def __init__(self, text):
        self.x = POSICIO_ELECTRO[0] // 2 
        self.y = POSICIO_ELECTRO[1] // 2 
        self.text = text
        self.vida = 60  # frames de vida
        self.color = (0, 255, 180)

    def update(self):
        self.y -= 0.5 * FPS_SCALE
        self.vida -= FPS_SCALE

    def draw(self, pantalla):
        surface = FONT.render(self.text, True, self.color)
        pantalla.blit(surface, (self.x, self.y))

# --------------------------------------
# Funcions de dibuix
# --------------------------------------
def dibuixar_salt_objectiu(pantalla, transicio_objectiu, font, color=(0, 255, 180)):
    """Dibuixa el salt quàntic objectiu (ex: 'H α: n=3 -> n=2') amb estil neó."""
    if not transicio_objectiu:
        return
    
    n_inicial, n_final,l_inicial,l_final,m_inicial,m_final = transicio_objectiu
    noms = {
        1: {2: "Ly α", 3: "Ly β", 4: "Ly γ", 5: "Ly δ"},
        2: {3: "H α", 4: "H β", 5: "H γ"},
        3: {4: "Pa α", 5: "Pa β"},
        4: {5: "Br α"}
    }
    nom = noms.get(n_final, {}).get(n_inicial, "Desconegut")
    if MODE_DIFICULTAT==0:
        text = f"{nom}: ({n_inicial}) -> ({n_final})"
    if MODE_DIFICULTAT==1:
        text = f"{nom}: ({n_inicial},{l_inicial}) -> ({n_final},{l_final})"
    if MODE_DIFICULTAT==2:
        text = f"{nom}: ({n_inicial},{l_inicial},{m_inicial}) -> ({n_final},{l_final},{m_final})"
    
    # Posició a la part inferior esquerra
    x_base = AMPLADA//2 - font.size(text)[0] // 2
    y_base = ALTURA - 150
    superficie_text = font.render(text, True, color)
    rect_text = superficie_text.get_rect(topleft=(x_base, y_base))
    
    # Efecte neó
    for i in range(3, 0, -1):
        alfa = int(30 * i)
        superficie_neo = pygame.Surface((rect_text.width + i * 10, rect_text.height + i * 10), pygame.SRCALPHA)
        pygame.draw.rect(superficie_neo, (*color, alfa), superficie_neo.get_rect(), border_radius=5)
        pantalla.blit(superficie_neo, (rect_text.x - i * 5, rect_text.y - i * 5))
    
    pantalla.blit(superficie_text, rect_text)

def dibuixar_contador_punts():
    """Badge de punts al top-left amb estil neó coherent."""
    _star = FONT_PETIT.render("\u2605", True, NEO_WARN)
    _num  = FONT.render(str(punts_actuals), True, NEO_VERD)
    _pad  = 8
    _bw   = _star.get_width() + 6 + _num.get_width() + _pad * 2
    _bh   = max(_star.get_height(), _num.get_height()) + _pad * 2
    _bx, _by = 20, 10
    # Fons + vora
    _bg = pygame.Surface((_bw, _bh), pygame.SRCALPHA)
    _bg.fill((*NEO_PANEL, 210))
    SURF_JOC.blit(_bg, (_bx, _by))
    pygame.draw.rect(SURF_JOC, NEO_VERD, pygame.Rect(_bx, _by, _bw, _bh), 1, border_radius=6)
    # Petit glow
    for _gi in range(2, 0, -1):
        _gs = pygame.Surface((_bw + _gi * 6, _bh + _gi * 6), pygame.SRCALPHA)
        pygame.draw.rect(_gs, (*NEO_VERD, 18 * _gi), _gs.get_rect(), 1, border_radius=8)
        SURF_JOC.blit(_gs, (_bx - _gi * 3, _by - _gi * 3))
    # Icona + número
    SURF_JOC.blit(_star, (_bx + _pad, _by + _bh // 2 - _star.get_height() // 2))
    SURF_JOC.blit(_num,  (_bx + _pad + _star.get_width() + 6, _by + _bh // 2 - _num.get_height() // 2))

def dibuixar_boto(text, centre, color=None, amplada=220):
    """Botó neon professional amb glow multicapa i detecció hover."""
    if color is None:
        color = NEO_CYAN
    rect = pygame.Rect(0, 0, amplada, 52)
    rect.center = centre

    pos_ratoli = ratoliVirtual(pygame.mouse.get_pos())
    hover = rect.collidepoint(pos_ratoli)
    pols = 0.5 + 0.5 * math.sin(TEMPS_TRANSCORREGUT * 3)

    # Glow multicapa
    glow_factor = 2.2 if hover else 1.0
    for i in range(4, 0, -1):
        g = pygame.Surface((rect.width + i * 12, rect.height + i * 12), pygame.SRCALPHA)
        a = int((18 + 12 * pols) * glow_factor / i)
        pygame.draw.rect(g, (*color, min(255, a)), g.get_rect(), border_radius=12)
        SURF_JOC.blit(g, (rect.x - i * 6, rect.y - i * 6))

    # Fons fosc semi-transparent
    fons = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)
    fons.fill((*NEO_PANEL, 215))
    SURF_JOC.blit(fons, rect.topleft)

    # Vora neon (més brillant en hover)
    vora_color = tuple(min(255, int(c * (1.5 if hover else 1.0))) for c in color)
    pygame.draw.rect(SURF_JOC, vora_color, rect, 2, border_radius=10)

    # Text (en hover: color de la vora; normalment: NEO_BLANC)
    text_color = color if hover else NEO_BLANC
    etiqueta = FONT.render(text, True, text_color)
    rect_etiqueta = etiqueta.get_rect(center=centre)
    SURF_JOC.blit(etiqueta, rect_etiqueta)
    return rect

def dibuixar_text_neo(text, font, posicio, color=(0, 255, 255), radi_resplendor=5):
    """Dibuixa text amb efecte neó (resplendor)."""
    superficie_text = font.render(text, True, color)
    for radi in range(radi_resplendor, 0, -1):
        color_resplendor = (
            min(255, int(color[0] * 0.2)),
            min(255, int(color[1] * 0.2)),
            min(255, int(color[2] * 0.2))
        )
        difuminat = font.render(text, True, color_resplendor)
        difuminat.set_alpha(50)
        offset = radi
        SURF_JOC.blit(difuminat, (posicio[0] - offset, posicio[1] - offset))
        SURF_JOC.blit(difuminat, (posicio[0] + offset, posicio[1] - offset))
        SURF_JOC.blit(difuminat, (posicio[0] - offset, posicio[1] + offset))
        SURF_JOC.blit(difuminat, (posicio[0] + offset, posicio[1] + offset))
    SURF_JOC.blit(superficie_text, posicio)

def dibuixar_rect_neo(rect, color, radi_resplendor=4):
    """Dibuixa un rectangle amb efecte neó (resplendor)."""
    for i in range(radi_resplendor, 0, -1):
        superficie_resplendor = pygame.Surface((rect.width + i * 2, rect.height + i * 2), pygame.SRCALPHA)
        color_resplendor = (color[0], color[1], color[2], 20)
        pygame.draw.rect(superficie_resplendor, color_resplendor, superficie_resplendor.get_rect(), border_radius=10)
        SURF_JOC.blit(superficie_resplendor, (rect.x - i, rect.y - i))
    pygame.draw.rect(SURF_JOC, color, rect, 2, border_radius=10)

def dibuixar_text_neo_ajustat(text, font, posicio_centre, color=(0, 255, 255), radi_resplendor=5, amplada_maxima=900):
    """Dibuixa text amb efecte neó, ajustant-lo en múltiples línies si és massa llarg."""
    paraules = text.split(' ')
    linies = []
    linia_actual = []
    for paraula in paraules:
        linia_prova = ' '.join(linia_actual + [paraula])
        superficie_prova = font.render(linia_prova, True, color)
        if superficie_prova.get_width() <= amplada_maxima:
            linia_actual.append(paraula)
        else:
            linies.append(' '.join(linia_actual))
            linia_actual = [paraula]
    if linia_actual:
        linies.append(' '.join(linia_actual))
    altura_total = len(linies) * font.get_linesize()
    y_inici = posicio_centre[1] - altura_total // 2
    for i, linia in enumerate(linies):
        superficie_text = font.render(linia, True, color)
        rect_text = superficie_text.get_rect(center=(posicio_centre[0], y_inici + i * font.get_linesize()))
        for radi in range(radi_resplendor, 0, -1):
            color_resplendor = (
                min(255, int(color[0] * 0.2)),
                min(255, int(color[1] * 0.2)),
                min(255, int(color[2] * 0.2))
            )
            difuminat = font.render(linia, True, color_resplendor)
            difuminat.set_alpha(50)
            offset = radi
            SURF_JOC.blit(difuminat, (rect_text.x - offset, rect_text.y - offset))
            SURF_JOC.blit(difuminat, (rect_text.x + offset, rect_text.y - offset))
            SURF_JOC.blit(difuminat, (rect_text.x - offset, rect_text.y + offset))
            SURF_JOC.blit(difuminat, (rect_text.x + offset, rect_text.y + offset))
        SURF_JOC.blit(superficie_text, rect_text)

def dibuixar_nivells_energia(n_actual, transicio_obj):
    """Diagrama de nivells d'energia (dreta HUD). n_actual=verd, objectiu=groc, fletxa espectral."""
    # Posicions y per a cada nivell (espai visualment proporcional als gaps d'energia)
    y_n = {1: 440, 2: 308, 3: 226, 4: 172, 5: 128}
    x0, x1 = AMPLADA - 152, AMPLADA - 88  # rang horitzontal ancorat a la vora dreta

    # Fons semitransparent
    py0 = 106
    ph = y_n[1] - py0 + 28
    fons_r = pygame.Surface((x1 - x0 + 112, ph), pygame.SRCALPHA)
    fons_r.fill((*NEO_PANEL, 145))
    SURF_JOC.blit(fons_r, (x0 - 58, py0))
    pygame.draw.rect(SURF_JOC, NEO_BORDE,
                     pygame.Rect(x0 - 58, py0, x1 - x0 + 112, ph), 1, border_radius=5)

    # Títol
    tit = FONT_PETIT.render("E(eV)", True, NEO_GRIS)
    SURF_JOC.blit(tit, ((x0 + x1) // 2 - tit.get_width() // 2, py0 + 4))

    n_hi = transicio_obj[0] if transicio_obj else None   # nivell alt (d'on s'emet el fotó)
    n_lo = transicio_obj[1] if transicio_obj else None   # nivell baix (on arriba l'emissió)

    for n_l in range(1, MAX_N + 1):
        y_l = y_n[n_l]
        ev_l = nivell_energia(n_l)

        if n_l == n_actual:
            col, pes = NEO_VERD, 3
        elif n_l in (n_hi, n_lo):
            col, pes = NEO_WARN, 2
        else:
            col, pes = NEO_BORDE, 1

        pygame.draw.line(SURF_JOC, col, (x0, y_l), (x1, y_l), pes)

        # Etiqueta eV (esquerra, alineada a la dreta)
        ev_s = FONT_PETIT.render(f"{ev_l:.1f}", True, col)
        SURF_JOC.blit(ev_s, (x0 - ev_s.get_width() - 4, y_l - ev_s.get_height() // 2))

        # Etiqueta n (dreta)
        n_s = FONT_PETIT.render(f"n{n_l}", True, col)
        SURF_JOC.blit(n_s, (x1 + 4, y_l - n_s.get_height() // 2))

    # Fletxa de la transició objectiu (color espectral real)
    if n_hi and n_lo and n_hi in y_n and n_lo in y_n:
        y_hi = y_n[n_hi]   # alt (y petit = amunt en pantalla)
        y_lo = y_n[n_lo]   # baix (y gran = avall en pantalla)
        x_a = (x0 + x1) // 2
        col_a = ev_a_color(abs(nivell_energia(n_hi) - nivell_energia(n_lo)))
        pygame.draw.line(SURF_JOC, col_a, (x_a, y_hi), (x_a, y_lo - 8), 2)
        # Punta de fletxa cap a baix (emissió = baixada d'energia)
        pygame.draw.polygon(SURF_JOC, col_a, [
            (x_a, y_lo),
            (x_a - 5, y_lo - 8),
            (x_a + 5, y_lo - 8),
        ])


def dibuixar_barra_color_energia():
    """Barra vertical de colors espectrals (esquerra HUD) indicant energia del fotó per color."""
    x = 25
    y_top = 328
    bar_h = 210
    bar_w = 14

    # Gradient pixel a pixel (de UV/violeta a dalt fins IR/vermell a baix)
    for i in range(bar_h):
        t_interp = i / max(bar_h - 1, 1)
        ev = 13.6 * (1.0 - t_interp) + 0.3 * t_interp
        col = ev_a_color(ev)
        pygame.draw.line(SURF_JOC, col, (x, y_top + i), (x + bar_w - 1, y_top + i))

    # Marc
    pygame.draw.rect(SURF_JOC, NEO_GRIS,
                     pygame.Rect(x - 1, y_top - 1, bar_w + 2, bar_h + 2), 1)

    # Etiquetes amb marques horitzontals
    marquetes = [
        (13.6, "UV"),
        (10.2, "Ly"),
        (1.89, "Ha"),
        (0.3,  "IR"),
    ]
    for ev_m, lbl in marquetes:
        t_interp = (13.6 - ev_m) / (13.6 - 0.3)
        y_m = int(y_top + t_interp * bar_h)
        col_m = ev_a_color(ev_m)
        pygame.draw.line(SURF_JOC, NEO_GRIS, (x - 3, y_m), (x + bar_w + 3, y_m), 1)
        t_lbl = FONT_PETIT.render(lbl, True, col_m)
        SURF_JOC.blit(t_lbl, (x + bar_w + 5, y_m - t_lbl.get_height() // 2))

def dibuixar_compte_enrere(temps_restant, amplada, color_obert=(0, 255, 180), color_tancat=(255, 50, 50)):
    """Dibuixa un cercle neó que es va omplint segons el temps restant."""
    radi = 30
    posicio = (amplada - 100, 50)
    centre = posicio
    color_cercle = color_obert if ULL_OBERT else color_tancat
    durada = DURADA_ULL_OBERT if ULL_OBERT else DURADA_ULL_TANCAT
    for i in range(3, 0, -1):
        alfa = int(20 * i)
        radi_resplendor = radi + i * 4
        resplendor = pygame.Surface((radi_resplendor * 2, radi_resplendor * 2), pygame.SRCALPHA)
        pygame.draw.circle(resplendor, (*color_cercle, alfa), (radi_resplendor, radi_resplendor), radi_resplendor)
        SURF_JOC.blit(resplendor, (centre[0] - radi_resplendor, centre[1] - radi_resplendor))
    pygame.draw.circle(SURF_JOC, color_cercle, centre, radi, 2)
    angle = (temps_restant / durada) * 360
    if angle > 0:
        rect_cercle = pygame.Rect(centre[0] - radi, centre[1] - radi, radi * 2, radi * 2)
        pygame.draw.arc(SURF_JOC, color_cercle, rect_cercle, 0, -math.radians(angle), 3)
    text_temps = FONT.render(f"{temps_restant:.1f}", True, BLANC)
    SURF_JOC.blit(text_temps, (centre[0] - text_temps.get_width() // 2, centre[1] - text_temps.get_height() // 2))

def dibuixar_finestra_ajuda_salts(n_actual):
    """Panell lateral esquerra — transicions disponibles (estil coherent amb panell dret)."""
    energia_actual = nivell_energia(n_actual)
    linies = [(f"n={n_t}: +{abs(nivell_energia(n_t) - energia_actual):.2f} eV",
               ev_a_color(abs(nivell_energia(n_t) - energia_actual)))
              for n_t in range(n_actual + 1, MAX_N + 1)]
    marge = 10
    titol_text = "Transicions:"
    amplada_max = FONT_PETIT.size(titol_text)[0]
    for txt, _ in linies:
        amplada_max = max(amplada_max, FONT_PETIT.size(txt)[0])
    pw = amplada_max + marge * 2
    ph = 18 + len(linies) * 22 + marge
    px, py = 20, 145
    # Fons semitransparent + vora subtil
    fons_p = pygame.Surface((pw, ph), pygame.SRCALPHA)
    fons_p.fill((*NEO_PANEL, 145))
    SURF_JOC.blit(fons_p, (px, py))
    pygame.draw.rect(SURF_JOC, NEO_BORDE, pygame.Rect(px, py, pw, ph), 1, border_radius=5)
    # Títol
    tit = FONT_PETIT.render(titol_text, True, NEO_GRIS)
    SURF_JOC.blit(tit, (px + marge, py + 4))
    # Línies amb color espectral
    for i, (txt, col) in enumerate(linies):
        t_s = FONT_PETIT.render(txt, True, col)
        SURF_JOC.blit(t_s, (px + marge, py + 18 + i * 22))

def dibuixar_gauge_zeeman(delta_angle, mode_pos, mode_neg):
    """Gauge circular que mostra el progrés d'orbita cap a l'efecte Zeeman."""
    radi = 28
    cx, cy = 56, ALTURA - 60
    pygame.draw.circle(SURF_JOC, (15, 15, 40), (cx, cy), radi)
    pygame.draw.circle(SURF_JOC, (60, 60, 120), (cx, cy), radi, 2)
    if mode_pos or mode_neg:
        color_z = (0, 200, 255) if mode_pos else (220, 60, 255)
        overlay_z = pygame.Surface((radi * 2, radi * 2), pygame.SRCALPHA)
        pygame.draw.circle(overlay_z, (*color_z, 55), (radi, radi), radi - 3)
        SURF_JOC.blit(overlay_z, (cx - radi, cy - radi))
        t_z = FONT_PETIT.render("Z", True, color_z)
        SURF_JOC.blit(t_z, (cx - t_z.get_width() // 2, cy - t_z.get_height() // 2))
        t_label = FONT_PETIT.render("+m" if mode_pos else "-m", True, color_z)
        SURF_JOC.blit(t_label, (cx + radi + 6, cy - t_label.get_height() // 2))
    else:
        progres = min(abs(delta_angle) / 720.0, 1.0)
        color_arc = (0, 220, 255) if delta_angle >= 0 else (255, 60, 200)
        if progres > 0:
            brillar = progres >= 0.83 and math.sin(TEMPS_TRANSCORREGUT * 18) > 0
            if not (progres >= 0.83 and not brillar):
                angle_arc = progres * 2 * math.pi
                rect_a = pygame.Rect(cx - radi + 5, cy - radi + 5, (radi - 5) * 2, (radi - 5) * 2)
                pygame.draw.arc(SURF_JOC, color_arc, rect_a, math.pi / 2, math.pi / 2 + angle_arc, 4)
        color_pct = color_arc if progres >= 0.5 else BLANC
        t_pct = FONT_PETIT.render(f"{int(progres * 100)}%", True, color_pct)
        SURF_JOC.blit(t_pct, (cx - t_pct.get_width() // 2, cy - t_pct.get_height() // 2))
        if abs(delta_angle) > 15:
            t_dir = FONT_PETIT.render("+m" if delta_angle >= 0 else "-m", True, color_arc)
            SURF_JOC.blit(t_dir, (cx + radi + 6, cy - t_dir.get_height() // 2))
    t_zeeman = FONT_PETIT.render("Zeeman", True, (90, 90, 160))
    SURF_JOC.blit(t_zeeman, (cx - t_zeeman.get_width() // 2, cy + radi + 4))

def dibuixar_hud_ratxa():
    """Mostra la ratxa de victòries al HUD (sense indicar la dificultat)."""
    # Ratxa: cercles dibuixats (no depèn de la font)
    t_label = FONT_PETIT.render(f"{t('Ratxa')} {RATXA_WINS}:", True, NEO_WARN)
    SURF_JOC.blit(t_label, (AMPLADA - 220, 20))
    cx0 = AMPLADA - 220 + t_label.get_width() + 6
    cy = 20 + t_label.get_height() // 2
    _zone_c = [NEO_VERD, NEO_VERD, NEO_VERD, NEO_WARN, NEO_WARN, NEO_WARN]
    for i in range(6):
        cx = cx0 + i * 14
        if i < min(RATXA_WINS, 6):
            pygame.draw.circle(SURF_JOC, NEO_WARN, (cx, cy), 5)
        else:
            pygame.draw.circle(SURF_JOC, _zone_c[i], (cx, cy), 5, 1)

def desbloquejar_achievement(id_ach):
    """Desbloqueja un achievement si no estava ja desbloquejat. Activa toast."""
    global ACHIEVEMENTS, _toast_ach
    if not ACHIEVEMENTS.get(id_ach, False):
        ACHIEVEMENTS[id_ach] = True
        guardar_achievements_fitxer(ACHIEVEMENTS)
        _toast_ach = {"id": id_ach, "temps": 0.0}

_NOMS_ACH = {
    "primera_ionitzacio": "ach_primera_ionitzacio",
    "zeeman_master":      "ach_zeeman_master",
    "speed_runner":       "ach_speed_runner",
    "ratxa_10":           "ach_ratxa_10",
    "espectroscopista":   "ach_espectroscopista",
    "pacifista":          "ach_pacifista",
}

def dibuixar_toast_achievement():
    """Dibuixa el toast de desbloqueig d'achievement a la cantonada superior dreta."""
    global _toast_ach
    if not _toast_ach:
        return
    _toast_ach["temps"] += FPS_SCALE / 60.0
    t_total = 3.0  # segons total
    temps = _toast_ach["temps"]
    if temps > t_total:
        _toast_ach = None
        return
    # Fade-out als últims 0.8 s
    if temps > t_total - 0.8:
        alfa = int(255 * (t_total - temps) / 0.8)
    else:
        alfa = 255

    nom = t(_NOMS_ACH.get(_toast_ach["id"], _toast_ach["id"]))
    t_star = FONT.render(f"\u2605 ACHIEVEMENT", True, NEO_WARN)
    t_nom  = FONT.render(nom, True, NEO_BLANC)
    w = max(t_star.get_width(), t_nom.get_width()) + 32
    h = 70
    x = AMPLADA - w - 20
    y = 20
    # Fons
    fons_ach = pygame.Surface((w, h), pygame.SRCALPHA)
    fons_ach.fill((*NEO_PANEL, int(alfa * 0.85)))
    pygame.draw.rect(fons_ach, (*NEO_WARN, alfa), fons_ach.get_rect(), 2, border_radius=8)
    SURF_JOC.blit(fons_ach, (x, y))
    t_star.set_alpha(alfa)
    t_nom.set_alpha(alfa)
    SURF_JOC.blit(t_star, (x + 12, y + 8))
    SURF_JOC.blit(t_nom,  (x + 12, y + 38))

class ParticulaFons:
    """Estrella/partícula flotant per al fons del menú."""
    def __init__(self):
        self.x = random.uniform(0, AMPLADA)
        self.y = random.uniform(0, ALTURA)
        self.vx = random.uniform(-0.3, 0.3)
        self.vy = random.uniform(-0.15, 0.15)
        self.radi = random.uniform(0.5, 2.5)
        self.alfa = random.randint(60, 180)
        self.color = random.choice([NEO_VERD, NEO_CYAN, NEO_LILA, NEO_BLANC])

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.x %= AMPLADA
        self.y %= ALTURA

    def draw(self):
        s = pygame.Surface((int(self.radi * 2) + 2, int(self.radi * 2) + 2), pygame.SRCALPHA)
        pygame.draw.circle(s, (*self.color, self.alfa), (int(self.radi) + 1, int(self.radi) + 1), int(self.radi))
        SURF_JOC.blit(s, (int(self.x - self.radi), int(self.y - self.radi)))

# Inicialitzar partícules de fons
PARTICULES_FONS = [ParticulaFons() for _ in range(60)]

def dibuixar_settings(cfg):
    """Dibuixa el menú de configuració i retorna els rects interactius."""
    for p in PARTICULES_FONS:
        p.draw()
    titol_cfg = t("Settings_titol")
    dibuixar_text_neo(titol_cfg, FONT_GRAN, (AMPLADA // 2 - FONT_GRAN.size(titol_cfg)[0] // 2, 60),
                      color=NEO_CYAN, radi_resplendor=5)
    pygame.draw.line(SURF_JOC, NEO_BORDE, (60, 130), (AMPLADA - 60, 130), 1)

    opcions = [
        (t("Pantalla completa"), "fullscreen", "toggle"),
        (t("Volum musica"),       "volum_musica", "slider"),
        (t("Volum efectes"),      "volum_efectes", "slider"),
        (t("Slow Mode (50%)"),    "slow_mode", "toggle"),
    ]
    rects_interactiu = {}
    y = 160
    for etiqueta, clau, tipus in opcions:
        etq = FONT.render(etiqueta, True, NEO_BLANC)
        SURF_JOC.blit(etq, (100, y + 10))

        if tipus == "toggle":
            val = cfg[clau]
            color_tog = NEO_VERD if val else NEO_GRIS
            text_tog = "ON" if val else "OFF"
            r_tog = pygame.Rect(AMPLADA - 180, y, 120, 44)
            fons_tog = pygame.Surface((r_tog.width, r_tog.height), pygame.SRCALPHA)
            fons_tog.fill((*NEO_PANEL, 200))
            SURF_JOC.blit(fons_tog, r_tog.topleft)
            pygame.draw.rect(SURF_JOC, color_tog, r_tog, 2, border_radius=8)
            ts = FONT.render(text_tog, True, color_tog)
            SURF_JOC.blit(ts, (r_tog.centerx - ts.get_width() // 2, r_tog.centery - ts.get_height() // 2))
            rects_interactiu[clau] = r_tog

        elif tipus == "slider":
            val = cfg[clau]
            slider_bg = pygame.Rect(AMPLADA - 300, y + 16, 200, 12)
            pygame.draw.rect(SURF_JOC, NEO_BORDE, slider_bg, border_radius=6)
            w_fill = int(200 * val)
            if w_fill > 0:
                slider_fill = pygame.Rect(slider_bg.x, slider_bg.y, w_fill, 12)
                pygame.draw.rect(SURF_JOC, NEO_CYAN, slider_fill, border_radius=6)
            # Knob
            knob_x = slider_bg.x + w_fill
            pygame.draw.circle(SURF_JOC, NEO_BLANC, (knob_x, slider_bg.centery), 10)
            # Hitbox gran per arrossegar
            r_slider = pygame.Rect(slider_bg.x - 5, y, 210, 44)
            rects_interactiu[clau] = r_slider
            pct_text = FONT_PETIT.render(f"{int(val * 100)}%", True, NEO_GRIS)
            SURF_JOC.blit(pct_text, (slider_bg.right + 10, y + 14))

        y += 70

    # Idioma
    pygame.draw.line(SURF_JOC, NEO_BORDE, (60, y - 10), (AMPLADA - 60, y - 10), 1)
    t_lang = FONT.render(t("Idioma:"), True, NEO_BLANC)
    SURF_JOC.blit(t_lang, (100, y + 10))
    rects_lang = {}
    for idx, (codi, nom) in enumerate([("ca", "CAT"), ("en", "ENG"), ("es", "ESP")]):
        color_l = NEO_VERD if cfg["idioma"] == codi else NEO_GRIS
        r_l = pygame.Rect(AMPLADA - 460 + idx * 130, y, 110, 44)
        fons_l = pygame.Surface((r_l.width, r_l.height), pygame.SRCALPHA)
        fons_l.fill((*NEO_PANEL, 200))
        SURF_JOC.blit(fons_l, r_l.topleft)
        pygame.draw.rect(SURF_JOC, color_l, r_l, 2, border_radius=8)
        tl = FONT.render(nom, True, color_l)
        SURF_JOC.blit(tl, (r_l.centerx - tl.get_width() // 2, r_l.centery - tl.get_height() // 2))
        rects_lang[codi] = r_l

    y += 80
    pygame.draw.line(SURF_JOC, NEO_BORDE, (60, y - 10), (AMPLADA - 60, y - 10), 1)

    # Info F11
    t_f11 = FONT_PETIT.render(t("F11_info"), True, NEO_GRIS)
    SURF_JOC.blit(t_f11, (AMPLADA // 2 - t_f11.get_width() // 2, y + 5))

    b_menu = dibuixar_boto(t("< Enrere"), (AMPLADA // 2, ALTURA - 60), color=NEO_GRIS)
    return rects_interactiu, rects_lang, b_menu

def dibuixar_credits():
    """Dibuixa la pantalla de crèdits."""
    for p in PARTICULES_FONS:
        p.draw()
    _titol_credits = t("Credits")
    dibuixar_text_neo(_titol_credits, FONT_GRAN,
                      (AMPLADA // 2 - FONT_GRAN.size(_titol_credits)[0] // 2, 60),
                      color=NEO_LILA, radi_resplendor=5)
    pygame.draw.line(SURF_JOC, NEO_BORDE, (60, 130), (AMPLADA - 60, 130), 1)
    linies = [
        ("Quantum Blink", NEO_VERD),
        ("", NEO_GRIS),
        ("by Quim Xifre Sole", NEO_CYAN),
        ("linkedin.com/in/quim-xifre-417802195", NEO_GRIS),
        ("", NEO_GRIS),
        ("Desenvolupat amb pygame 2.6 + Python 3.13", NEO_BLANC),
        ("Fisica quantica: hidrogen Bohr, orbitals", NEO_BLANC),
        ("|psi|^2  (funcio d'ona real)", NEO_CYAN),
        ("Paleta visual: seaborn mako", NEO_GRIS),
        ("", NEO_GRIS),
        ("Sons: CC0 / lliures de drets", NEO_GRIS),
        ("Font: Press Start 2P (OFL, Google Fonts)", NEO_GRIS),
        ("", NEO_GRIS),
        ("F11 - Pantalla completa", NEO_WARN),
        ("ESC - Pausa", NEO_WARN),
    ]
    y = 160
    for txt, col in linies:
        if txt == "":
            y += 12
            continue
        s = FONT.render(txt, True, col)
        SURF_JOC.blit(s, (AMPLADA // 2 - s.get_width() // 2, y))
        y += 34
    return dibuixar_boto(t("< Enrere"), (AMPLADA // 2, ALTURA - 60), color=NEO_GRIS)

def dibuixar_ajuda(pagina):
    """Dibuixa la pàgina d'ajuda amb layout visual de 2 columnes."""
    for p in PARTICULES_FONS:
        p.draw()
    titols = [t(f"help_t{i}") for i in range(7)]
    orbitals = [(3,2,1), (4,3,2), None, (5,4,3), (4,2,0), (3,1,1), None]
    continguts = [
        [
            "Ets un electro en un atom d'hidrogen.",
            "",
            "1. Absorbeix fotons per pujar de nivell",
            "2. Espera que l'ull es tanqui",
            "3. Emet un fot amb la transicio",
            "   especificada (Ly a, H b, Pa a...)",
            "4. Esquiva fotons que et ionitzarien!",
            "",
            "La imatge de fons es la funcio d'ona",
            "real de l'electro (|psi|^2).",
        ],
        [
            "Quan l'ULL ESTA OBERT:",
            "  Fletxes  Moure l'electro",
            "  ESC      Pausar el joc",
            "",
            "Quan l'ULL ESTA TANCAT:",
            "  Fletx.  Canviar n (nivell)",
            "  Fletx.  Canviar l (forma)",
            "  ENTER   Emetre el fot",
            "",
            "L'ull s'obre/tanca automaticament.",
            "Compte enrere a la cantonada sup. dreta.",
        ],
        [
            "COLOR del fot = ENERGIA (eV)",
            "",
            "Si energia coincideix amb el salt:",
            "  -> ABSORCIO  (+30 pts)",
            "",
            "Si NO coincideix:",
            "  -> REBOT  (+10 pts)",
            "",
            "Si supera energia d'ionitzacio:",
            "  -> GAME OVER",
            "",
            "Efecte Doppler: moure l'electro",
            "cap al fot modifica l'energia.",
        ],
        [
            "Cada estat quantic te 3 nombres:",
            "",
            "n = nivell principal (1..5)",
            "  -> Energia = -13.6 / n^2 eV",
            "",
            "l = moment angular (0..n-1)",
            "  -> Forma de l'orbital",
            "",
            "m = projeccio (-l..+l)",
            "  -> Orientacio en l'espai",
            "",
            "La imatge canvia amb cada estat!",
        ],
        [
            "La dificultat puja amb la ratxa:",
            "",
            "  FACIL   (0-2 victoires)",
            "    Selecciona n",
            "",
            "  MITJA   (3-5 victoires)",
            "    Selecciona n i l",
            "",
            "  DIFICIL (6+ victoires)",
            "    Selecciona n, l i m",
            "    (Zeeman disponible)",
        ],
        [
            "Nomes disponible en mode DIFICIL.",
            "",
            "Per activar +m:",
            "  Orbita l'atom 2 voltes HORARI",
            "",
            "Per activar -m:",
            "  Orbita 2 voltes ANTIHORARI",
            "",
            "El GAUGE (baix esquerra) mostra",
            "el teu progres d'orbita (0-100%).",
            "",
            "Per desactivar: 2 voltes al reves.",
        ],
        [
            "Per cada transicio correcta:",
            "  FACIL:   250 pts base",
            "  MITJA:   500 pts base",
            "  DIFICIL: 750 pts base",
            "",
            "+ Bonus de velocitat (fins +300)",
            "+ Rebot de fot: +10 pts",
            "+ Absorcio: +30 pts",
            "",
            "Consulta el ranquing al menu.",
            "Top 5 jugadors guardats.",
        ],
    ]

    # --- Titol ---
    dibuixar_text_neo(f"\u25c8  {titols[pagina]}", FONT, (50, 28), color=(0, 255, 180), radi_resplendor=4)
    num_surf = FONT.render(f"[{pagina + 1} / {len(titols)}]", True, (80, 140, 140))
    SURF_JOC.blit(num_surf, (AMPLADA - num_surf.get_width() - 30, 32))
    pygame.draw.line(SURF_JOC, (0, 160, 110), (30, 78), (AMPLADA - 30, 78), 1)

    # --- Text esquerra ---
    y_text = 100
    for linia in continguts[pagina]:
        if linia == "":
            y_text += 10
            continue
        color_l = (160, 255, 160) if linia.startswith("  ") else BLANC
        surf_l = FONT.render(linia, True, color_l)
        SURF_JOC.blit(surf_l, (50, y_text))
        y_text += 36

    # --- Imatge orbital dreta ---
    clau = orbitals[pagina]
    if clau and clau in DENSITATS:
        img = pygame.transform.smoothscale(DENSITATS[clau], (280, 280))
        # Fons fosc per a la caixa orbital
        fons_orbital = pygame.Surface((280, 280))
        fons_orbital.fill((5, 5, 20))
        SURF_JOC.blit(fons_orbital, (610, 90))
        SURF_JOC.blit(img, (610, 90))
        marc = pygame.Rect(608, 88, 284, 284)
        dibuixar_rect_neo(marc, (0, 180, 200), radi_resplendor=6)
        etiq = FONT_PETIT.render(f"n={clau[0]}, l={clau[1]}, m={clau[2]}", True, (0, 210, 190))
        SURF_JOC.blit(etiq, (610 + 140 - etiq.get_width() // 2, 378))
    elif pagina == 5:
        # Demo gauge Zeeman
        cx_d, cy_d = 760, 230
        r_d = 48
        pygame.draw.circle(SURF_JOC, (20, 20, 60), (cx_d, cy_d), r_d)
        pygame.draw.circle(SURF_JOC, (0, 100, 180), (cx_d, cy_d), r_d, 2)
        rect_ad = pygame.Rect(cx_d - r_d + 7, cy_d - r_d + 7, (r_d - 7) * 2, (r_d - 7) * 2)
        pygame.draw.arc(SURF_JOC, (0, 220, 255), rect_ad, math.pi / 2, math.pi / 2 + math.pi * 1.3, 5)
        t_demo = FONT.render("60%", True, BLANC)
        SURF_JOC.blit(t_demo, (cx_d - t_demo.get_width() // 2, cy_d - t_demo.get_height() // 2))
        t_pm = FONT.render("+m", True, (0, 220, 255))
        SURF_JOC.blit(t_pm, (cx_d + r_d + 8, cy_d - 10))
        dibuixar_text_neo("Orbita 2 voltes horari", FONT_PETIT, (620, 310), color=(0, 200, 150), radi_resplendor=2)
        dibuixar_text_neo("per activar +m", FONT_PETIT, (620, 330), color=(0, 200, 150), radi_resplendor=2)

    # --- Dots indicadors ---
    n_pags = len(titols)
    dots_cx = AMPLADA // 2 - n_pags * 14 // 2
    for i in range(n_pags):
        cxd = dots_cx + i * 14
        if i == pagina:
            pygame.draw.circle(SURF_JOC, (0, 255, 180), (cxd, ALTURA - 88), 6)
        else:
            pygame.draw.circle(SURF_JOC, (70, 70, 100), (cxd, ALTURA - 88), 5, 2)

    # --- Botons ---
    b_enrere = dibuixar_boto(t("< Enrere"), (AMPLADA // 2 - 250, ALTURA - 48), color=NEO_CYAN, amplada=160)
    b_endavant = dibuixar_boto(t("Endavant >"), (AMPLADA // 2 + 250, ALTURA - 48), color=NEO_CYAN, amplada=160)
    b_menu = dibuixar_boto(t("Menu"), (AMPLADA // 2, ALTURA - 48), color=NEO_GRIS, amplada=140)
    return b_enrere, b_endavant, b_menu

# --------------------------------------
# Inicialització
# --------------------------------------
# Configuració de la finestra
PANTALLA = pygame.display.set_mode((AMPLADA, ALTURA), pygame.RESIZABLE)
pygame.display.set_caption("Quantum Blink")
# Superfície virtual 1000×800 amb canal alpha: el fons queda transparent i
# l'ull es dibuixa ÚNICAMENT a PANTALLA, sense doble renderitzat ni seam visible.
SURF_JOC = pygame.Surface((AMPLADA, ALTURA), pygame.SRCALPHA)
_es_fullscreen = False  # tracking estat pantalla completa

# Fonts — tres opcions de prioritat:
#   1. fonts/font.ttf       → qualsevol TTF Unicode-capaç (accents OK, sense stripping)
#   2. fonts/PressStart2P.ttf → pixel-art (accents eliminats per compatibilitat)
#   3. Fallback: Courier New del sistema (accents OK)
_fonts_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts")
_font_unicode = os.path.join(_fonts_dir, "font.ttf")
_font_ps2p    = os.path.join(_fonts_dir, "PressStart2P.ttf")
if os.path.exists(_font_unicode):
    FONT       = pygame.font.Font(_font_unicode, 10)
    FONT_GRAN  = pygame.font.Font(_font_unicode, 28)
    FONT_PETIT = pygame.font.Font(_font_unicode, 8)
elif os.path.exists(_font_ps2p):
    FONT       = _FontW(pygame.font.Font(_font_ps2p, 10))
    FONT_GRAN  = _FontW(pygame.font.Font(_font_ps2p, 28))
    FONT_PETIT = _FontW(pygame.font.Font(_font_ps2p, 8))
else:
    FONT       = pygame.font.SysFont("couriernew", 18)
    FONT_GRAN  = pygame.font.SysFont("couriernew", 52)
    FONT_PETIT = pygame.font.SysFont("couriernew", 13)

# Paletes de colors per a l'atom (sense repetició)
LLISTA_MAKO = sns.color_palette("mako", as_cmap=False, n_colors=256)
CMAP_MAKO = mcolors.LinearSegmentedColormap.from_list("mako", LLISTA_MAKO)
LLISTA_VIRIDIS = sns.color_palette("viridis", as_cmap=False, n_colors=256)
CMAP_VIRIDIS = mcolors.LinearSegmentedColormap.from_list("viridis", LLISTA_VIRIDIS)

# Música i sons
pygame.mixer.music.load("sons/menu.mp3")
pygame.mixer.music.play(-1)
pygame.mixer.music.set_volume(0.3)
so_game_over = pygame.mixer.Sound("sons/game_over.mp3")
so_boto = pygame.mixer.Sound("sons/boto.mp3")
so_canvi = pygame.mixer.Sound("sons/canvi.wav")
so_canvi.set_volume(1)
so_rebot = pygame.mixer.Sound("sons/rebot.mp3")
so_rebot.set_volume(0.1)
so_victoria = pygame.mixer.Sound("sons/victoria.mp3")

# Variables globals inicials
boto_iniciar = None
boto_ajuda = None
boto_continuar = None
boto_menu = None
boto_ranquing = None
boto_enrere = None
boto_endavant = None
punts_actuals = 0
puntuacions_flotants = []
nom_jugador = ""
desplegable_obert = False
TEMPS_RONDA = 0
N_SELECCIONAT = 1
L_SELECCIONAT = 0
M_SELECCIONAT = 0
N_OBJECTIU = N_SELECCIONAT
L_OBJECTIU = L_SELECCIONAT
M_OBJECTIU = M_SELECCIONAT
EMISSIO_PREPARADA = False
TRANSICIO = False
ULL_OBERT = True
ALFA_ULL = ALFA_ULL_TANCAT
FRAME_ULL = MAX_FRAMES_ULL - 1
TEMPS_ULL = 0
TEMPS_TANCAMENT_ULL = 0
TEMPS_CICLE_ULL = 0
# Parpelleig natural de l'ull als menús (alfa constant, canvi de frame = pàrpada)
# Fases: obert → tancant_rapid → tancat_breu → obrint_rapid → [doble_espera → tancant2 → ...] → obert
ULL_MENU_FASE = "obert"
ULL_MENU_TEMPS_FASE = 0.0
ULL_MENU_DURADA_OBERT = random.uniform(1.5, 4.5)   # s obert entre parpelleigs
ULL_MENU_DOBLE_PENDENT = False  # si farà doble parpelleig
ULL_MENU_ALFA = 90
ULL_MENU_FRAME = 0
POSICIO_ELECTRO = [AMPLADA // 2, ALTURA // 2]
VELOCITAT_ELECTRO = [0, 0]
ELECTRO_VISIBLE = False
FOTONS = []
TEMPORITZADOR_FOTONS = 0
INICI_FOTONS = 0
ESTAT_JOC = MENU
POSICIO_Y_ENERGIA = ALTURA + 550
RAO_DERROTA = ""
EXPLICACIO_DERROTA = ""
RELLOGE = pygame.time.Clock()
_ull_base = os.path.join(os.path.dirname(os.path.abspath(__file__)), "imatges", "ull")
# Carrega únicament les imatges wide (1920×1080)
IMATGES_ULL = [
    pygame.image.load(os.path.join(_ull_base, f"eye_{_i}_wide.png")).convert()
    for _i in range(MAX_FRAMES_ULL)
]
TRANSICIO_OBJECTIU = None
ENERGIA_OBJECTIU = 0.0
COLOR_OBJECTIU = (255, 255, 255)
TRANSICIO_REPRODUIDA = None
ENERGIA_REPRODUIDA = 0.0
COLOR_REPRODUIT = (255, 255, 255)
executant = True
llista_jugadors = carregar_noms() or ["Visitant"]
llista_ranquing = []
ranking_guardat = False
victoria_inicialitzada = False
CONFIG = carregar_config()
boto_settings = None
boto_credits = None
boto_credits_back = None
# Variables per al slider arrossegat als settings
_slider_actiu = None
_cfg_rects = ({}, {}, None)  # (rects_opcions, rects_lang, boto_enrere)
# Achievements
ACHIEVEMENTS = carregar_achievements()
_toast_ach = None          # Toast actiu: {"id": str, "temps": float} o None
_transicions_fetes = set() # Per achievement "espectroscopista"
_ionitzacions_esquivades = 0  # Per achievement "primera_ionitzacio"
_zeeman_activat_count = 0     # Per achievement "zeeman_master"
_partida_sense_zeeman = True  # Per achievement "pacifista"

# Precomputació de densitats de probabilitat
# Precomputació o càrrega de densitats
DENSITATS = {}
DIRECTORI_DENSITATS = 'densitats'  # Crea aquest directori si no existeix

# Funció auxiliar per generar i guardar (si no existeixen)
def generar_i_guardar_densitats(directori):
    if not os.path.exists(directori):
        os.makedirs(directori)
    
    for n in range(1, MAX_N + 1):
        for l in range(0, n):
            for m in range(0, l + 1):
                try:
                    # Calcula la densitat (com al codi original)
                    densitat_probabilitat = calcular_densitat_probabilitat(n, l, m, FACTOR_A0)
                    
                    # Crea la superfície Pygame
                    superficie = pygame.Surface((RESOLUCIO_GRAELLA, RESOLUCIO_GRAELLA), pygame.SRCALPHA)
                    densitat_max = densitat_probabilitat.max()
                    for i in range(RESOLUCIO_GRAELLA):
                        for j in range(RESOLUCIO_GRAELLA):
                            valor = densitat_probabilitat[j, i]
                            color = obtenir_color_alpha(valor)
                            if valor/densitat_max < 0.05:
                                color = (color[0], color[1], color[2], 0)
                            superficie.set_at((i, j), color)
                    
                    # Guarda com a PNG
                    fitxer = os.path.join(directori, f'densitat_{n}_{l}_{m}.png')
                    pygame.image.save(superficie, fitxer)
                    
                    # Assigna al diccionari
                    DENSITATS[(n, l, m)] = superficie
                    DENSITATS[(n, l, -m)] = superficie
                    
                except Exception as e:
                    print(f"Error calculant (n={n}, l={l}, m={m}): {e}")

# Funció per carregar des de fitxers
def carregar_densitats(directori):
    carregades = 0
    for n in range(1, MAX_N + 1):
        for l in range(0, n):
            for m in range(0, l + 1):
                fitxer = os.path.join(directori, f'densitat_{n}_{l}_{m}.png')
                if os.path.exists(fitxer):
                    try:
                        superficie = pygame.image.load(fitxer).convert_alpha()
                        DENSITATS[(n, l, m)] = superficie
                        DENSITATS[(n, l, -m)] = superficie
                        carregades += 1
                    except pygame.error as e:
                        print(f"Error carregant {fitxer}: {e}")
                else:
                    # Si falta algun, recalcula tot per seguretat
                    return False
    print(f"{carregades} densitats carregades des de fitxers.")
    return True

# Lògica principal: Carrega si existeixen, sinó genera
if not carregar_densitats(DIRECTORI_DENSITATS):
    print("Generant densitats per primera vegada...")
    generar_i_guardar_densitats(DIRECTORI_DENSITATS)
    # Opcional: Recarrega després de generar
    carregar_densitats(DIRECTORI_DENSITATS)
# --------------------------------------
# Bucle principal
# --------------------------------------
while executant:
    # Delta-time: temps real de l'últim frame → física independent del FPS del hardware
    _dt_ms = RELLOGE.tick(FPS)
    _dt = max(1, _dt_ms) / 1000.0          # segons (mínim 1 ms per evitar div/0)
    FPS_SCALE = min(3.0, _dt * 60.0)       # normalitzat a base 60 fps
    TEMPS_TRANSCORREGUT += _dt
    if ESTAT_JOC != PAUSA:
        TEMPS_RONDA += _dt
    zoom = 1 + 0.05 * math.sin(math.pi * TEMPS_TRANSCORREGUT)
    zoom_progres = 1 + (0.05 * math.sin(math.pi * TEMPS_TRANSCORREGUT)) * TEMPS_TRANSCORREGUT / 2
    SURF_JOC.fill((0, 0, 0, 0))  # transparent: l'ull de PANTALLA es veu per sota
    for p in PARTICULES_FONS:
        p.update()
    posicio_ratoli = ratoliVirtual(pygame.mouse.get_pos())

    # Gestionar esdeveniments
    for esdeveniment in pygame.event.get():
        if esdeveniment.type == pygame.QUIT:
            executant = False
        if esdeveniment.type == pygame.MOUSEBUTTONDOWN and esdeveniment.button == 1:
            _clic = ratoliVirtual(esdeveniment.pos)
            if ESTAT_JOC == MENU:
                if rect_fletxa.collidepoint(_clic):
                    desplegable_obert = not desplegable_obert
                elif desplegable_obert:
                    for i, nom in enumerate(llista_jugadors):
                        rect_opcio = pygame.Rect(rect_input.x, rect_input.bottom + i*40, rect_input.width+40, 40)
                        if rect_opcio.collidepoint(_clic):
                            nom_jugador = nom
                            desplegable_obert = False
                            break
                elif boto_iniciar.collidepoint(posicio_ratoli) and nom_jugador != "" and not desplegable_obert:
                    generar_transicio_objectiu()
                    FOTONS.clear()
                    ESTAT_JOC = JUGANT
                    _partida_sense_zeeman = True
                    canviar_musica(ESTAT_JOC, fade_ms=0)
                    so_boto.play()
                elif boto_ajuda.collidepoint(posicio_ratoli) and not desplegable_obert:
                    ESTAT_JOC = AJUDA
                    so_boto.play()
                elif boto_ranquing.collidepoint(posicio_ratoli) and not desplegable_obert:
                    ESTAT_JOC = RANQUING
                    so_boto.play()
                elif boto_settings and boto_settings.collidepoint(posicio_ratoli) and not desplegable_obert:
                    ESTAT_JOC = CONFIGURACIO
                    so_boto.play()
                elif boto_credits and boto_credits.collidepoint(posicio_ratoli) and not desplegable_obert:
                    ESTAT_JOC = CREDITS
                    so_boto.play()
            elif ESTAT_JOC == CONFIGURACIO:
                _rects_op, _rects_lang, _b_back = _cfg_rects
                for clau, r in _rects_op.items():
                    if r.collidepoint(_clic):
                        if clau in ("fullscreen", "slow_mode"):
                            CONFIG[clau] = not CONFIG[clau]
                            if clau == "fullscreen":
                                _es_fullscreen = CONFIG["fullscreen"]
                                if _es_fullscreen:
                                    PANTALLA = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
                                else:
                                    PANTALLA = pygame.display.set_mode((AMPLADA, ALTURA), pygame.RESIZABLE)
                        elif clau in ("volum_musica", "volum_efectes"):
                            _slider_actiu = clau
                        guardar_config(CONFIG)
                        so_boto.play()
                for codi, r in _rects_lang.items():
                    if r.collidepoint(_clic):
                        CONFIG["idioma"] = codi
                        guardar_config(CONFIG)
                        so_boto.play()
                if _b_back and _b_back.collidepoint(_clic):
                    ESTAT_JOC = MENU
                    so_boto.play()
            elif ESTAT_JOC == CREDITS:
                if boto_credits_back and boto_credits_back.collidepoint(_clic):
                    ESTAT_JOC = MENU
                    so_boto.play()
            elif ESTAT_JOC == RANQUING:
                if boto_menu.collidepoint(posicio_ratoli):
                    ESTAT_JOC = MENU
                    desplegable_obert = False
                    so_boto.play()
            elif ESTAT_JOC == PAUSA:
                if boto_continuar.collidepoint(posicio_ratoli):
                    ESTAT_JOC = JUGANT
                    so_boto.play()
                if boto_menu.collidepoint(posicio_ratoli):
                    ESTAT_JOC = MENU
                    desplegable_obert = False
                    canviar_musica(ESTAT_JOC, fade_ms=0)
                    so_boto.play()
            elif ESTAT_JOC == FINAL_JOC:
                if boto_menu.collidepoint(posicio_ratoli):
                    ranking_guardat = False
                    ESTAT_JOC = MENU
                    desplegable_obert = False
                    canviar_musica(ESTAT_JOC, fade_ms=0)
                    so_boto.play()
            elif ESTAT_JOC == VICTORIA:
                if boto_iniciar.collidepoint(posicio_ratoli):
                    victoria_inicialitzada = False
                    ESTAT_JOC = JUGANT
                    generar_transicio_objectiu()
                    canviar_musica(ESTAT_JOC, fade_ms=0)
                    so_boto.play()
            elif ESTAT_JOC == AJUDA:
                if boto_menu.collidepoint(posicio_ratoli):
                    ESTAT_JOC = MENU
                    desplegable_obert = False
                    so_boto.play()
                if boto_endavant.collidepoint(posicio_ratoli):
                    ajuda_pagina = min(6, ajuda_pagina + 1)
                    so_boto.play()
                if boto_enrere.collidepoint(posicio_ratoli):
                    ajuda_pagina = max(0, ajuda_pagina - 1)
                    so_boto.play()
        if esdeveniment.type == pygame.KEYDOWN:
            if ESTAT_JOC == MENU:
                if esdeveniment.key == pygame.K_BACKSPACE:
                    nom_jugador = nom_jugador[:-1]
                elif esdeveniment.key == pygame.K_RETURN:
                    pass
                else:
                    if len(nom_jugador) < 12:
                        nom_jugador += esdeveniment.unicode
            if not ULL_OBERT:
                if esdeveniment.key == pygame.K_LEFT:
                    if N_OBJECTIU > 1 + L_OBJECTIU:
                        N_OBJECTIU -= 1
                elif esdeveniment.key == pygame.K_RIGHT:
                    if N_OBJECTIU < N_SELECCIONAT:
                        N_OBJECTIU += 1
                elif esdeveniment.key == pygame.K_UP and MODE_DIFICULTAT >= 1:
                    if L_OBJECTIU < N_OBJECTIU - 1:  # l <= n-1
                        L_OBJECTIU += 1
                elif esdeveniment.key == pygame.K_DOWN and MODE_DIFICULTAT >= 1:
                    if L_OBJECTIU > 0:  # l >= 0
                        L_OBJECTIU -= 1     
                elif esdeveniment.key == pygame.K_RETURN:
                    EMISSIO_PREPARADA = True
            if ESTAT_JOC == JUGANT and esdeveniment.key == pygame.K_ESCAPE:
                ESTAT_JOC = PAUSA
            if ESTAT_JOC == PAUSA and esdeveniment.key == pygame.K_ESCAPE:
                ESTAT_JOC = PAUSA
                desplegable_obert = False
            if esdeveniment.key == pygame.K_F11:
                _es_fullscreen = not _es_fullscreen
                if _es_fullscreen:
                    PANTALLA = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
                else:
                    PANTALLA = pygame.display.set_mode((AMPLADA, ALTURA), pygame.RESIZABLE)


    # Actualitzar partícules de fons (sempre)
    for p in PARTICULES_FONS:
        p.update()

    # Estat MENU
    if ESTAT_JOC == MENU:
        ajuda_pagina = 0  # pagina actual de l'ajuda
        delta_ANGLE = 0
        POSICIO_ELECTRO = [AMPLADA // 2, ALTURA // 2]
        VELOCITAT_ELECTRO = [0, 0]
        punts_actuals = 0
        N_SELECCIONAT = 1
        L_SELECCIONAT = 0
        M_SELECCIONAT = 0
        N_OBJECTIU = 1
        EMISSIO_PREPARADA = False
        TRANSICIO = False
        ESCALA_ATOM = 1.0
        TEMPS_ULL = 0
        TEMPS_TANCAMENT_ULL = 0
        ULL_OBERT = True
        ELECTRO_VISIBLE = True
        TEMPS_CICLE_ULL = 0
        TRANSICIO_REPRODUIDA = None
        ENERGIA_REPRODUIDA = 0.0
        mode_zeeman_negatiu = False
        mode_zeeman_positiu = False
        COLOR_REPRODUIT = (255, 255, 255)
        # Partícules de fons del menú
        for p in PARTICULES_FONS:
            p.draw()
        TEMPORITZADOR_FOTONS += _dt
        if TEMPORITZADOR_FOTONS > INTERVAL_FOTONS:
            FOTONS.append(Foton())
            TEMPORITZADOR_FOTONS = 0
        for foto in FOTONS[:]:
            foto.actualitzar()
            foto.dibuixar(SURF_JOC)
            x, y = foto.posicio
            if x < -50 or x > AMPLADA + 50 or y < -50 or y > ALTURA + 50:
                FOTONS.remove(foto)
        dibuixar_text_neo("Quantum Blink", FONT_GRAN, (AMPLADA // 2 - FONT_GRAN.size("Quantum Blink")[0] // 2, 100), color=(0, 255, 180), radi_resplendor=6)
        boto_iniciar = dibuixar_boto(t("Iniciar"), (AMPLADA // 2, ALTURA // 2), color=NEO_VERD, amplada=260)
        boto_ajuda = dibuixar_boto(t("Ajuda"), (AMPLADA // 2, ALTURA // 2 + 80), color=NEO_CYAN)
        boto_ranquing = dibuixar_boto(t("Ranquing"), (AMPLADA // 2, ALTURA // 2 + 160), color=NEO_LILA)
        boto_settings = dibuixar_boto(t("Configuracio"), (AMPLADA // 2, ALTURA // 2 + 240), color=NEO_GRIS, amplada=240)
        boto_credits = dibuixar_boto(t("Credits"), (AMPLADA // 2, ALTURA // 2 + 320), color=NEO_GRIS, amplada=180)

        etiqueta = FONT.render(t("Nom del jugador:"), True, NEO_GRIS)
        SURF_JOC.blit(etiqueta, (AMPLADA//2 - etiqueta.get_width()//2, ALTURA//2 - 120))

        rect_input = pygame.Rect(AMPLADA//2 - 150, ALTURA//2 - 90, 240, 42)
        fons_inp = pygame.Surface((rect_input.width, rect_input.height), pygame.SRCALPHA)
        fons_inp.fill((*NEO_PANEL, 220))
        SURF_JOC.blit(fons_inp, rect_input.topleft)
        vora_inp = NEO_VERD if nom_jugador else NEO_BORDE
        pygame.draw.rect(SURF_JOC, vora_inp, rect_input, 2, border_radius=6)

        text_nom = FONT.render(nom_jugador if nom_jugador else "_", True, NEO_VERD)
        SURF_JOC.blit(text_nom, (rect_input.x+10, rect_input.centery - text_nom.get_height()//2))

        rect_fletxa = pygame.Rect(rect_input.right+5, rect_input.y, 40, 42)
        fons_fl = pygame.Surface((rect_fletxa.width, rect_fletxa.height), pygame.SRCALPHA)
        fons_fl.fill((*NEO_PANEL, 200))
        SURF_JOC.blit(fons_fl, rect_fletxa.topleft)
        pygame.draw.rect(SURF_JOC, NEO_BORDE, rect_fletxa, 2, border_radius=6)
        pygame.draw.polygon(SURF_JOC, NEO_BLANC, [
            (rect_fletxa.centerx-8, rect_fletxa.centery-5),
            (rect_fletxa.centerx+8, rect_fletxa.centery-5),
            (rect_fletxa.centerx, rect_fletxa.centery+6)
        ])

        if desplegable_obert:
            for i, nom in enumerate(llista_jugadors):
                rect_opcio = pygame.Rect(rect_input.x, rect_input.bottom + i*40, rect_input.width+40, 40)
                fons_op = pygame.Surface((rect_opcio.width, rect_opcio.height), pygame.SRCALPHA)
                fons_op.fill((*NEO_PANEL, 230))
                SURF_JOC.blit(fons_op, rect_opcio.topleft)
                pygame.draw.rect(SURF_JOC, NEO_BORDE, rect_opcio, 1, border_radius=5)
                text_opcio = FONT.render(nom, True, NEO_CYAN)
                SURF_JOC.blit(text_opcio, (rect_opcio.x+10, rect_opcio.y+7))

    # Estat JUGANT
    elif ESTAT_JOC == JUGANT:
        ANGLE_prev = ANGLE

        ANGLE = 180 + math.degrees(math.atan2((POSICIO_ELECTRO[1] - ALTURA / 2),( POSICIO_ELECTRO[0] - AMPLADA / 2)) if POSICIO_ELECTRO != [AMPLADA // 2, ALTURA // 2] else 0)
        if int(ANGLE_prev) == int(ANGLE):
            delta_ANGLE = 0
        else:
            if abs(ANGLE - ANGLE_prev) < 180:
                delta_ANGLE += ANGLE - ANGLE_prev
        if delta_ANGLE > 360*2:
            if MODE_DIFICULTAT == 2:
                if mode_zeeman_negatiu:
                    mode_zeeman_negatiu = False
                else:
                    mode_zeeman_positiu = True
                    mode_zeeman_negatiu = False
                    _zeeman_activat_count += 1
                    _partida_sense_zeeman = False
                    if _zeeman_activat_count >= 5:
                        desbloquejar_achievement("zeeman_master")
                so_victoria.play()
                delta_ANGLE = 0
        if delta_ANGLE < -360*2:
            if MODE_DIFICULTAT == 2:
                if mode_zeeman_positiu:
                    mode_zeeman_positiu = False
                else:   
                    mode_zeeman_positiu = False
                    mode_zeeman_negatiu = True
                so_victoria.play()
                delta_ANGLE = 0
        clau = (N_SELECCIONAT, L_SELECCIONAT, M_SELECCIONAT)
        superficie_base = DENSITATS[clau]
        if EN_TRANSICIO:
            ESCALA_ATOM += (ESCALA_OBJECTIU - ESCALA_ATOM) * VELOCITAT_ESCALA
            if abs(ESCALA_ATOM - ESCALA_OBJECTIU) < 0.01:
                ESCALA_ATOM = ESCALA_OBJECTIU
                EN_TRANSICIO = False
                TEMPS_TRANSCORREGUT = 0
        else:
            if TEMPS_TRANSCORREGUT < 2:
                ESCALA_ATOM = zoom_progres
            else:
                ESCALA_ATOM = zoom
        relacio_aspecte = superficie_base.get_width() / superficie_base.get_height()
        altura_zoom_base = int(min(AMPLADA / relacio_aspecte, ALTURA) * ESCALA_ATOM*2)
        amplada_zoom_base = int(altura_zoom_base * relacio_aspecte)
        superficie_zoomejada = pygame.transform.scale(superficie_base, (amplada_zoom_base, altura_zoom_base))
        offset_x = (AMPLADA - amplada_zoom_base) // 2
        offset_y = (ALTURA - altura_zoom_base) // 2
        SURF_JOC.blit(superficie_zoomejada, (offset_x, offset_y))

        TEMPS_CICLE_ULL += _dt
        if TEMPS_CICLE_ULL > INTERVAL_CICLE_ULL:
            ULL_OBERT = True
            TEMPS_ULL = 0
            TEMPS_CICLE_ULL = 0
        if ULL_OBERT and TEMPS_ULL > DURADA_ULL_OBERT:
            ULL_OBERT = False
            TEMPS_TANCAMENT_ULL = 0

        TEMPS_ULL += _dt
        if ULL_OBERT:
            ALFA_ULL = ALFA_ULL_OBERT - (ALFA_ULL_OBERT - ALFA_ULL_TANCAT) * math.exp(-VELOCITAT_ESCALA * TEMPS_ULL * 50)
            if FRAME_ULL > 0:
                FRAME_ULL -= 1
        elif TEMPS_TANCAMENT_ULL < 1.5:
            TEMPS_TANCAMENT_ULL += _dt
            if FRAME_ULL < MAX_FRAMES_ULL - 1:
                FRAME_ULL += 1
            ALFA_ULL = ALFA_ULL_TANCAT - (ALFA_ULL_TANCAT - ALFA_ULL_OBERT) * math.exp(-0.05 * TEMPS_TANCAMENT_ULL * 100)

        temps_tancat = 0
        if ULL_OBERT:
            ELECTRO_VISIBLE = True
            tecles = pygame.key.get_pressed()
            if tecles[pygame.K_LEFT]:
                VELOCITAT_ELECTRO[0] -= ACCELERACIO * FPS_SCALE
            if tecles[pygame.K_RIGHT]:
                VELOCITAT_ELECTRO[0] += ACCELERACIO * FPS_SCALE
            if tecles[pygame.K_UP]:
                VELOCITAT_ELECTRO[1] -= ACCELERACIO * FPS_SCALE
            if tecles[pygame.K_DOWN]:
                VELOCITAT_ELECTRO[1] += ACCELERACIO * FPS_SCALE
            VELOCITAT_ELECTRO[0] *= FRICCIO ** FPS_SCALE
            VELOCITAT_ELECTRO[1] *= FRICCIO ** FPS_SCALE
            VELOCITAT_ELECTRO[0] = max(-VELOCITAT_MAXIMA, min(VELOCITAT_ELECTRO[0], VELOCITAT_MAXIMA))
            VELOCITAT_ELECTRO[1] = max(-VELOCITAT_MAXIMA, min(VELOCITAT_ELECTRO[1], VELOCITAT_MAXIMA))
            POSICIO_ELECTRO[0] += VELOCITAT_ELECTRO[0] * FPS_SCALE
            POSICIO_ELECTRO[1] += VELOCITAT_ELECTRO[1] * FPS_SCALE
            if POSICIO_ELECTRO[0] - RADI_ELECTRO < 0:
                POSICIO_ELECTRO[0] = RADI_ELECTRO
                VELOCITAT_ELECTRO[0] *= -0.7
            elif POSICIO_ELECTRO[0] + RADI_ELECTRO > AMPLADA:
                POSICIO_ELECTRO[0] = AMPLADA - RADI_ELECTRO
                VELOCITAT_ELECTRO[0] *= -0.7
            if POSICIO_ELECTRO[1] - RADI_ELECTRO < 0:
                POSICIO_ELECTRO[1] = RADI_ELECTRO
                VELOCITAT_ELECTRO[1] *= -0.7
            elif POSICIO_ELECTRO[1] + RADI_ELECTRO > ALTURA:
                POSICIO_ELECTRO[1] = ALTURA - RADI_ELECTRO
                VELOCITAT_ELECTRO[1] *= -0.7

            velocitat_electro_norma = np.linalg.norm(VELOCITAT_ELECTRO)
            energia_cinetica = 0.05 * velocitat_electro_norma ** 2
            dibuixar_text_neo(f"{energia_cinetica:.1f} eV", FONT, (POSICIO_ELECTRO[0] + 10, POSICIO_ELECTRO[1] - 20), color=COLOR_ELECTRO, radi_resplendor=3)
            for i in range(3, 0, -1):
                alfa = int(20 * i)
                radi = RADI_ELECTRO + i * 4
                resplendor = pygame.Surface((radi * 2, radi * 2), pygame.SRCALPHA)
                pygame.draw.circle(resplendor, (*COLOR_ELECTRO, alfa), (radi, radi), radi)
                SURF_JOC.blit(resplendor, (POSICIO_ELECTRO[0] - radi, POSICIO_ELECTRO[1] - radi))
            pygame.draw.circle(SURF_JOC, COLOR_ELECTRO, POSICIO_ELECTRO, RADI_ELECTRO)
            INICI_FOTONS += _dt
            if INICI_FOTONS > 0.2:
                TEMPORITZADOR_FOTONS += _dt
                if TEMPORITZADOR_FOTONS > INTERVAL_FOTONS and len(FOTONS) < 4:
                    FOTONS.append(Foton())
                    TEMPORITZADOR_FOTONS = 0
                for foto in FOTONS[:]:
                    foto.actualitzar()
                    foto.dibuixar(SURF_JOC)
                    if detectar_colisio(POSICIO_ELECTRO, RADI_ELECTRO, foto.posicio, foto.radi):
                        resultat, n_objectiu, energia_efectiva = comprobar_interaccio_foto(foto.energia, N_SELECCIONAT, VELOCITAT_ELECTRO, foto.velocitat)
                        if resultat == "absorcio":
                            N_SELECCIONAT = n_objectiu
                            if MODE_DIFICULTAT >=  1:
                                if L_SELECCIONAT == 0:
                                    L_SELECCIONAT = L_SELECCIONAT + 1
                                else:
                                    if MODE_DIFICULTAT == 2 and abs(M_SELECCIONAT) == L_SELECCIONAT:
                                        L_SELECCIONAT = L_SELECCIONAT -1
                                    else:   
                                        L_SELECCIONAT = random.choice([L_SELECCIONAT -1, L_SELECCIONAT +1])
                            if mode_zeeman_positiu:
                                if M_SELECCIONAT < L_SELECCIONAT:
                                    M_SELECCIONAT += 1
                            if mode_zeeman_negatiu:
                                if M_SELECCIONAT > -L_SELECCIONAT:
                                    M_SELECCIONAT -= 1
                            EN_TRANSICIO = True
                            ESCALA_ATOM = 0.4
                            ESCALA_OBJECTIU = 1.0
                            FOTONS.remove(foto)
                        elif resultat == "ionitzacio":
                            desbloquejar_achievement("primera_ionitzacio")
                            so_game_over.play()
                            RAO_DERROTA = "l'atom ha estat ionitzat!"
                            EXPLICACIO_DERROTA = f"tenies una energia de {nivell_energia(N_SELECCIONAT):.1f} eV de manera que el foto incident de {foto.energia:.1f} eV (que degut a l'efecte doppler ha sigut de {energia_efectiva:.1f} eV) t'ha ionitzat." if int(10*foto.energia) != int(10*energia_efectiva) else f"tenies una energia de {nivell_energia(N_SELECCIONAT):.1f} eV de manera que el foto incident de {foto.energia:.1f} eV t'ha ionitzat."
                            ESTAT_JOC = FINAL_JOC
                            FOTONS.clear()
                        elif resultat == "rebot":
                            dir_away = foto.posicio - np.array(POSICIO_ELECTRO, dtype=float)
                            norm = np.linalg.norm(dir_away)
                            if norm > 0:
                                foto.posicio = np.array(POSICIO_ELECTRO, dtype=float) + dir_away / norm * 20
                            foto.velocitat *= -1
                        continue
        else:
            POSICIO_ELECTRO = [AMPLADA // 2, ALTURA // 2]
            VELOCITAT_ELECTRO = [0, 0]
            ELECTRO_VISIBLE = False

            for foto in FOTONS[:]:
                foto.actualitzar()
                foto.dibuixar(SURF_JOC)

            temps_tancat += _dt
            if EMISSIO_PREPARADA:
                if mode_zeeman_positiu:
                    if M_OBJECTIU < L_OBJECTIU:
                        M_OBJECTIU = M_SELECCIONAT + 1 
                    else:
                        M_OBJECTIU = M_SELECCIONAT
                elif mode_zeeman_negatiu:
                    if M_OBJECTIU > -L_OBJECTIU:
                        M_OBJECTIU = M_SELECCIONAT - 1
                    else:
                        M_OBJECTIU = M_SELECCIONAT
                else:
                    M_OBJECTIU = M_SELECCIONAT
                if MODE_DIFICULTAT == 0:
                    if N_OBJECTIU < N_SELECCIONAT:
                        TRANSICIO = True
                if MODE_DIFICULTAT == 1:
                    if abs(L_OBJECTIU - L_SELECCIONAT):
                        TRANSICIO = True
                if MODE_DIFICULTAT == 2:
                    if abs(M_OBJECTIU - M_SELECCIONAT) <= 1:
                        TRANSICIO = True
                if TRANSICIO:
                    TRANSICIO_REPRODUIDA = (N_SELECCIONAT, N_OBJECTIU,L_SELECCIONAT,L_OBJECTIU,M_SELECCIONAT,M_OBJECTIU)
                    ENERGIA_REPRODUIDA = abs(nivell_energia(N_OBJECTIU) - nivell_energia(N_SELECCIONAT))
                    COLOR_REPRODUIT = ev_a_color(ENERGIA_REPRODUIDA)

                    delta_e = abs(nivell_energia(N_OBJECTIU) - nivell_energia(N_SELECCIONAT))
                    foto = Foton()
                    foto.posicio = np.array(POSICIO_ELECTRO, dtype=float)
                    angle = np.random.uniform(0, 2*np.pi)
                    velocitat_modul = delta_e * 10 / 15 + 5
                    foto.velocitat = np.array([np.cos(angle), np.sin(angle)]) * velocitat_modul
                    foto.energia = delta_e
                    foto.color = ev_a_color(delta_e)  # color espectral real
                    FOTONS.append(foto)
                    so_canvi.play()

                    if TRANSICIO_OBJECTIU == TRANSICIO_REPRODUIDA:
                        if MODE_DIFICULTAT == 0:
                            punts_win = 250
                        if MODE_DIFICULTAT == 1:
                            punts_win = 500
                        if MODE_DIFICULTAT == 2:
                            punts_win = 750
                        bonus = max(0, 300 - int(TEMPS_RONDA)*5)
                        punts_actuals += punts_win + bonus
                        puntuacions_flotants.append(PuntuacioFlotant(f"+{punts_win + bonus}"))
                        so_victoria.play()
                        RATXA_WINS += 1
                        mode_zeeman_negatiu = False
                        mode_zeeman_positiu = False
                        # Achievements de victòria
                        if TEMPS_RONDA < 5:
                            desbloquejar_achievement("speed_runner")
                        if RATXA_WINS >= 10:
                            desbloquejar_achievement("ratxa_10")
                        if _partida_sense_zeeman:
                            desbloquejar_achievement("pacifista")
                        # Espectroscopista: registra la transició feta
                        if TRANSICIO_OBJECTIU:
                            _n1, _n2 = TRANSICIO_OBJECTIU[0], TRANSICIO_OBJECTIU[1]
                            _transicions_fetes.add((_n1, _n2))
                            if len(_transicions_fetes) >= 10:
                                desbloquejar_achievement("espectroscopista")
                        ESTAT_JOC = VICTORIA
                    else:
                        puntuacions_flotants.append(PuntuacioFlotant(f"+50"))
                        punts_actuals += 50

                    N_SELECCIONAT = N_OBJECTIU
                    L_SELECCIONAT = L_OBJECTIU
                    M_SELECCIONAT = M_OBJECTIU
                    EN_TRANSICIO = True
                    ESCALA_ATOM = 0.4
                    ESCALA_OBJECTIU = 1.0

                    temps_tancat = 0
                    TRANSICIO = False

                EMISSIO_PREPARADA = False
            
            text_transicio_N = FONT.render(f"n: {N_SELECCIONAT} -> {N_OBJECTIU}", True, (255, 200, 50))
            text_transicio_L = FONT.render(f"l: {L_SELECCIONAT} -> {L_OBJECTIU}", True, (255, 200, 50))
            text_transicio_M = FONT.render(f"m: {M_SELECCIONAT} -> {M_OBJECTIU}", True, (255, 200, 50))
            rect_text_N = text_transicio_N.get_rect(center=(AMPLADA // 2+400, ALTURA // 2 -50))
            rect_text_L = text_transicio_L.get_rect(center=(AMPLADA // 2+400, ALTURA // 2 +0))
            rect_text_M = text_transicio_M.get_rect(center=(AMPLADA // 2+400, ALTURA // 2 +50))
            marge = 8
            rect_fons_N = pygame.Rect(rect_text_N.x - marge, rect_text_N.y - marge, rect_text_N.width + marge * 2, rect_text_N.height + marge * 2)
            dibuixar_rect_neo(rect_fons_N, (255, 200, 50), radi_resplendor=8)
            SURF_JOC.blit(text_transicio_N, rect_text_N)
            if MODE_DIFICULTAT >= 1:
                rect_fons_L = pygame.Rect(rect_text_L.x - marge, rect_text_L.y - marge, rect_text_L.width + marge * 2, rect_text_L.height + marge * 2)
                dibuixar_rect_neo(rect_fons_L, (255, 200, 50), radi_resplendor=8)
                SURF_JOC.blit(text_transicio_L, rect_text_L)
                if MODE_DIFICULTAT == 2:
                    rect_fons_M = pygame.Rect(rect_text_M.x - marge, rect_text_M.y - marge, rect_text_M.width + marge * 2, rect_text_M.height + marge * 2)
                    dibuixar_rect_neo(rect_fons_M, (255, 200, 50), radi_resplendor=8)
                    SURF_JOC.blit(text_transicio_M, rect_text_M)
        if mode_zeeman_positiu or mode_zeeman_negatiu:
            # Si és la primera vegada que s'activa, registra el temps
            if not hasattr(pygame, 'temps_inici_zeeman') or pygame.temps_inici_zeeman is None:
                pygame.temps_inici_zeeman = TEMPS_RONDA

            temps_des_de_inici = TEMPS_RONDA - pygame.temps_inici_zeeman

            # Durada del parpelleig inicial (per exemple, 1.5 segons)
            DURADA_ENCESA = 2

            overlay = pygame.Surface((AMPLADA, ALTURA), pygame.SRCALPHA)

            if temps_des_de_inici < DURADA_ENCESA:
                # --- PARPELLEIG MÉS LENT I PESAT ---
                # Freqüència base molt baixa: 2-4 Hz (molt més lent que abans)
                freq_base = math.exp(-temps_des_de_inici) * math.sin(math.pi/2 +7*temps_des_de_inici*(1-math.exp(-3*temps_des_de_inici)))
                if freq_base > 0.15:
                    alpha = 20
                else:
                    alpha = 0
            else:
                # Després de l'encesa: opacitat suau i constant (com llum estable però antiga)
                alpha = 20 + 5 * math.sin(TEMPS_RONDA * 1.5)  # Lleuger tremolor residual

            overlay.fill((0, 50, 150, int(alpha)))
            SURF_JOC.blit(overlay, (0, 0))
        else:
            # Quan el mode s'apaga, reseteja el temps per al proper ús
            pygame.temps_inici_zeeman = None
        for foto in FOTONS[:]:
            x, y = foto.posicio
            if x < -50 or x > AMPLADA + 50 or y < -50 or y > ALTURA + 50:
                FOTONS.remove(foto)

        temps_restant = max(0, DURADA_ULL_OBERT - TEMPS_ULL) if ULL_OBERT else max(0, INTERVAL_CICLE_ULL - TEMPS_ULL)
        dibuixar_compte_enrere(temps_restant, AMPLADA)
        if MODE_DIFICULTAT ==0:
            text = FONT.render(f"n:{N_SELECCIONAT}", True, NEO_LILA)
        if MODE_DIFICULTAT ==1:
            text = FONT.render(f"n:{N_SELECCIONAT} l:{L_SELECCIONAT}", True, NEO_LILA)
        if MODE_DIFICULTAT ==2:
            text = FONT.render(f"n:{N_SELECCIONAT} l:{L_SELECCIONAT} m:{M_SELECCIONAT}", True, NEO_LILA)
        rect = pygame.Rect(AMPLADA // 2 - text.get_width() // 2 - 14, 44, text.get_width() + 28, text.get_height() + 14)
        SURF_JOC.blit(text, (AMPLADA // 2 - text.get_width() // 2, 51))
        dibuixar_rect_neo(rect, NEO_LILA, radi_resplendor=6)
        dibuixar_finestra_ajuda_salts(N_SELECCIONAT)
        dibuixar_salt_objectiu(SURF_JOC, TRANSICIO_OBJECTIU, FONT)
        dibuixar_contador_punts()
        if MODE_DIFICULTAT == 2:
            dibuixar_gauge_zeeman(delta_ANGLE, mode_zeeman_positiu, mode_zeeman_negatiu)
        dibuixar_barra_color_energia()
        dibuixar_nivells_energia(N_SELECCIONAT, TRANSICIO_OBJECTIU)
        for p in puntuacions_flotants[:]:
            p.update()
            p.draw(SURF_JOC)
            if p.vida <= 0:
                puntuacions_flotants.remove(p)

    elif ESTAT_JOC == AJUDA:
        boto_enrere, boto_endavant, boto_menu = dibuixar_ajuda(ajuda_pagina)

    # Estat PAUSA
    elif ESTAT_JOC == PAUSA:
        # Overlay fosc sobre el joc congelat
        _ov = pygame.Surface((AMPLADA, ALTURA), pygame.SRCALPHA)
        _ov.fill((0, 0, 8, 215))
        SURF_JOC.blit(_ov, (0, 0))
        # Targeta centrada
        _cw, _ch = 430, 370
        _cx = AMPLADA // 2 - _cw // 2
        _cy = ALTURA // 2 - _ch // 2 - 10
        # Glow multicapa
        for _gi in range(4, 0, -1):
            _gs = pygame.Surface((_cw + _gi * 10, _ch + _gi * 10), pygame.SRCALPHA)
            pygame.draw.rect(_gs, (*NEO_WARN, 15 * _gi), _gs.get_rect(), 2, border_radius=14)
            SURF_JOC.blit(_gs, (_cx - _gi * 5, _cy - _gi * 5))
        # Fons targeta
        _card = pygame.Surface((_cw, _ch), pygame.SRCALPHA)
        _card.fill((*NEO_PANEL, 235))
        SURF_JOC.blit(_card, (_cx, _cy))
        pygame.draw.rect(SURF_JOC, NEO_WARN, pygame.Rect(_cx, _cy, _cw, _ch), 2, border_radius=10)
        # Títol PAUSA
        _tp = FONT_GRAN.render(t("PAUSA"), True, NEO_WARN)
        SURF_JOC.blit(_tp, (AMPLADA // 2 - _tp.get_width() // 2, _cy + 18))
        # Separador
        pygame.draw.line(SURF_JOC, NEO_BORDE, (_cx + 20, _cy + 80), (_cx + _cw - 20, _cy + 80), 1)
        # Stats
        if MODE_DIFICULTAT == 0:
            _niv = f"n={N_SELECCIONAT}"
        elif MODE_DIFICULTAT == 1:
            _niv = f"n={N_SELECCIONAT} l={L_SELECCIONAT}"
        else:
            _niv = f"n={N_SELECCIONAT} l={L_SELECCIONAT} m={M_SELECCIONAT}"
        _stats = [
            (f"Punts: {punts_actuals}", NEO_VERD),
            (f"Nivell: {_niv}", NEO_LILA),
            (f"Temps: {TEMPS_RONDA:.1f}s", NEO_CYAN),
        ]
        for _si, (_stxt, _scol) in enumerate(_stats):
            _s = FONT.render(_stxt, True, _scol)
            SURF_JOC.blit(_s, (AMPLADA // 2 - _s.get_width() // 2, _cy + 100 + _si * 32))
        # Separador
        pygame.draw.line(SURF_JOC, NEO_BORDE, (_cx + 20, _cy + 215), (_cx + _cw - 20, _cy + 215), 1)
        # Botons dins la targeta
        boto_continuar = dibuixar_boto(t("continuar"), (AMPLADA // 2, _cy + 262), color=NEO_VERD)
        boto_menu = dibuixar_boto(t("menu"), (AMPLADA // 2, _cy + 320), color=NEO_GRIS)

    # Estat FINAL_JOC
    elif ESTAT_JOC == FINAL_JOC:
        for p in PARTICULES_FONS:
            p.draw()
        if nom_jugador.strip() and not ranking_guardat:
            llista_jugadors = guardar_ranking(nom_jugador, punts_actuals) or ["Visitant"]
            ranking_guardat = True
            punts_actuals = 0
            RATXA_WINS = 0
            MODE_DIFICULTAT = 0
            TEMPS_RONDA = 0
        titol = FONT_GRAN.render(t("has perdut"), True, NEO_PERILL)
        rect_titol = titol.get_rect(center=(AMPLADA // 2, ALTURA // 3))
        for i in range(4, 0, -1):
            alfa = int(25 * i)
            sn = pygame.Surface((rect_titol.width + i * 10, rect_titol.height + i * 10), pygame.SRCALPHA)
            pygame.draw.rect(sn, (*NEO_PERILL, alfa), sn.get_rect(), border_radius=10)
            SURF_JOC.blit(sn, (rect_titol.x - i * 5, rect_titol.y - i * 5))
        SURF_JOC.blit(titol, rect_titol)
        text_rao = FONT.render(RAO_DERROTA, True, NEO_BLANC)
        rect_rao = text_rao.get_rect(center=(AMPLADA // 2, ALTURA // 2))
        SURF_JOC.blit(text_rao, rect_rao)
        dibuixar_text_neo_ajustat(EXPLICACIO_DERROTA, FONT, (AMPLADA // 2, ALTURA // 2 + 100), color=NEO_GRIS, radi_resplendor=3, amplada_maxima=900)
        boto_menu = dibuixar_boto(t("menu"), (AMPLADA // 2, ALTURA // 2 + 220), color=NEO_PERILL)

    # Estat VICTORIA
    elif ESTAT_JOC == VICTORIA:
        if not victoria_inicialitzada:
            victoria_inicialitzada = True
            if RATXA_WINS < 3:
                MODE_DIFICULTAT = 0
            elif RATXA_WINS < 6:
                MODE_DIFICULTAT = 1
            else:
                MODE_DIFICULTAT = 2
            FOTONS.clear()
            POSICIO_ELECTRO = [AMPLADA // 2, ALTURA // 2]
            VELOCITAT_ELECTRO = [0, 0]
            N_SELECCIONAT = 1
            L_SELECCIONAT = 0
            M_SELECCIONAT = 0
            N_OBJECTIU = 1
            L_OBJECTIU = 0
            M_OBJECTIU = 0
            EMISSIO_PREPARADA = False
            TRANSICIO = False
            ESCALA_ATOM = 1.0
            TEMPS_ULL = 0
            TEMPS_TANCAMENT_ULL = 0
            ULL_OBERT = True
            ELECTRO_VISIBLE = True
            TEMPS_CICLE_ULL = 0
        for p in PARTICULES_FONS:
            p.draw()
        titol = FONT_GRAN.render(t("Has guanyat!"), True, (0, 255, 180))
        rect_titol = titol.get_rect(center=(AMPLADA // 2, 120))
        for i in range(3, 0, -1):
            alfa = int(30 * i)
            superficie_neo = pygame.Surface((rect_titol.width + i * 10, rect_titol.height + i * 10), pygame.SRCALPHA)
            pygame.draw.rect(superficie_neo, (*(0, 255, 180), alfa), superficie_neo.get_rect(), border_radius=10)
            SURF_JOC.blit(superficie_neo, (rect_titol.x - i * 5, rect_titol.y - i * 5))
        SURF_JOC.blit(titol, rect_titol)

        _v_y = rect_titol.bottom + 30  # Y dinàmic, s'adapta a l'alçada real del títol

        if TRANSICIO_OBJECTIU and TRANSICIO_REPRODUIDA:
            n_inicial_o, n_final_o, l_inicial_o, l_final_o, m_inicial_o, m_final_o = TRANSICIO_OBJECTIU
            noms_o = {1: {2: "Ly a", 3: "Ly b", 4: "Ly g", 5: "Ly d"},
                      2: {3: "H a", 4: "H b", 5: "H g"},
                      3: {4: "Pa a", 5: "Pa b"},
                      4: {5: "Br a"}}
            nom_objectiu = noms_o.get(n_final_o, {}).get(n_inicial_o, "desconegut")
            missatge = FONT.render(t("has reproduit").format(nom_objectiu), True, (255, 100, 255))
            rect_missatge = missatge.get_rect(center=(AMPLADA // 2, _v_y + missatge.get_height() // 2))
            for i in range(2, 0, -1):
                alfa = int(20 * i)
                superficie_neo = pygame.Surface((rect_missatge.width + i * 8, rect_missatge.height + i * 8), pygame.SRCALPHA)
                pygame.draw.rect(superficie_neo, (*(255, 100, 255), alfa), superficie_neo.get_rect(), border_radius=8)
                SURF_JOC.blit(superficie_neo, (rect_missatge.x - i * 4, rect_missatge.y - i * 4))
            SURF_JOC.blit(missatge, rect_missatge)
            _v_y = rect_missatge.bottom + 20

        # --- Ratxa amb zones de color ---
        t_ratxa_v = FONT.render(f"{t('Ratxa:_v')} {RATXA_WINS}", True, NEO_WARN)
        SURF_JOC.blit(t_ratxa_v, (AMPLADA // 2 - t_ratxa_v.get_width() // 2, _v_y))
        # 6 boles: zona verda (0-2 = easy) i zona groga (3-5 = medium)
        # Boles 1-3: easy (verd), Boles 4-6: medium (groc)
        _ndots = 6
        _dot_r = 8
        _dot_gap = 22
        _cx0v = AMPLADA // 2 - (_ndots * _dot_gap) // 2 + _dot_gap // 2
        _cy_v = _v_y + t_ratxa_v.get_height() + 24
        _zone_colors = [NEO_VERD, NEO_VERD, NEO_VERD, NEO_WARN, NEO_WARN, NEO_WARN]
        for i in range(_ndots):
            _cx = _cx0v + i * _dot_gap
            zone_c = _zone_colors[i]
            if i < min(RATXA_WINS, _ndots):
                pygame.draw.circle(SURF_JOC, NEO_WARN, (_cx, _cy_v), _dot_r)
            else:
                dim = tuple(c // 4 for c in zone_c)
                pygame.draw.circle(SURF_JOC, zone_c, (_cx, _cy_v), _dot_r, 2)
                pygame.draw.circle(SURF_JOC, dim, (_cx, _cy_v), _dot_r - 3)
        # Separador de zona
        _sep_x = _cx0v + 2 * _dot_gap + _dot_gap // 2
        pygame.draw.line(SURF_JOC, NEO_BORDE, (_sep_x, _cy_v - _dot_r - 4), (_sep_x, _cy_v + _dot_r + 4), 1)
        # Llegendes de zona (petites, sota)
        _leg_easy = FONT_PETIT.render("easy", True, NEO_VERD)
        _leg_med  = FONT_PETIT.render("med", True, NEO_WARN)
        SURF_JOC.blit(_leg_easy, (_cx0v - _leg_easy.get_width() // 2 + _dot_gap, _cy_v + _dot_r + 6))
        SURF_JOC.blit(_leg_med,  (_cx0v - _leg_med.get_width() // 2 + 4 * _dot_gap, _cy_v + _dot_r + 6))
        # Quantes victòries queden per al pròxim canvi
        if RATXA_WINS < 3:
            _queden = 3 - RATXA_WINS
            _prox_txt = FONT_PETIT.render(f"+{_queden} per medium", True, NEO_WARN)
        elif RATXA_WINS < 6:
            _queden = 6 - RATXA_WINS
            _prox_txt = FONT_PETIT.render(f"+{_queden} per hard", True, NEO_PERILL)
        else:
            _prox_txt = FONT_PETIT.render("hard mode!", True, NEO_PERILL)
        SURF_JOC.blit(_prox_txt, (AMPLADA // 2 - _prox_txt.get_width() // 2, _cy_v + _dot_r + 22))

        boto_iniciar = dibuixar_boto(t("Seguent nivell"), (AMPLADA // 2, _cy_v + _dot_r + 70), color=NEO_VERD, amplada=280)

    # Estat RANQUING
    elif ESTAT_JOC == RANQUING:
        for p in PARTICULES_FONS:
            p.draw()
        titol = FONT_GRAN.render(t("Ranquing_titol"), True, (0, 255, 180))
        rect_titol = titol.get_rect(center=(AMPLADA // 2, 100))
        for i in range(3, 0, -1):
            alfa = int(30 * i)
            superficie_neo = pygame.Surface((rect_titol.width + i * 10, rect_titol.height + i * 10), pygame.SRCALPHA)
            pygame.draw.rect(superficie_neo, (*(0, 255, 180), alfa), superficie_neo.get_rect(), border_radius=10)
            SURF_JOC.blit(superficie_neo, (rect_titol.x - i * 5, rect_titol.y - i * 5))
        SURF_JOC.blit(titol, rect_titol)
        
        llista_ranquing = carregar_ranking()
        y = 180
        colors_posicio = [NEO_WARN, NEO_BLANC, NEO_CYAN, NEO_GRIS, NEO_GRIS]
        for i, jugador in enumerate(llista_ranquing):
            color_pos = colors_posicio[min(i, len(colors_posicio)-1)]
            # Fons fila
            amplada_fila = 700
            fila_rect = pygame.Rect(AMPLADA // 2 - amplada_fila // 2, y - 4, amplada_fila, 38)
            fons_fila = pygame.Surface((fila_rect.width, fila_rect.height), pygame.SRCALPHA)
            fons_fila.fill((*NEO_PANEL, 160))
            SURF_JOC.blit(fons_fila, fila_rect.topleft)
            if i == 0:
                pygame.draw.rect(SURF_JOC, NEO_WARN, fila_rect, 1, border_radius=6)
            text = FONT.render(f"{i+1}. {jugador['nom']} — {jugador['punts']} pts", True, color_pos)
            text_data = FONT_PETIT.render(jugador['data'], True, NEO_GRIS)
            SURF_JOC.blit(text, (AMPLADA // 2 - amplada_fila // 2 + 16, y))
            SURF_JOC.blit(text_data, (AMPLADA // 2 + amplada_fila // 2 - text_data.get_width() - 16, y + 8))
            y += 50
        
        boto_menu = dibuixar_boto(t("Menu"), (AMPLADA // 2, y + 50), color=NEO_VERD)

    # Estat CREDITS
    elif ESTAT_JOC == CREDITS:
        boto_credits_back = dibuixar_credits()

    # Estat CONFIGURACIO
    elif ESTAT_JOC == CONFIGURACIO:
        _cfg_rects = dibuixar_settings(CONFIG)
        # Slider arrossegable amb ratolí premut
        if _slider_actiu and pygame.mouse.get_pressed()[0]:
            _vm = ratoliVirtual(pygame.mouse.get_pos())
            _slider_base_x = AMPLADA - 300
            _val = max(0.0, min(1.0, (_vm[0] - _slider_base_x) / 200))
            CONFIG[_slider_actiu] = round(_val, 2)
            if _slider_actiu == "volum_musica":
                pygame.mixer.music.set_volume(_val)
            elif _slider_actiu == "volum_efectes":
                so_canvi.set_volume(_val)
                so_rebot.set_volume(_val * 0.1)
            guardar_config(CONFIG)
        else:
            _slider_actiu = None

    # Toast d'achievement (visible a tots els estats)
    dibuixar_toast_achievement()

    # Indicador "F11 = sortir fullscreen" (cantonada inferior dreta)
    if _es_fullscreen:
        t_fs = FONT_PETIT.render("F11: sortir fullscreen", True, NEO_GRIS)
        SURF_JOC.blit(t_fs, (AMPLADA - t_fs.get_width() - 8, ALTURA - t_fs.get_height() - 4))

    # Parpelleig natural de l'ull als menús (alfa fix ~90, pàrpada ràpida)
    if ESTAT_JOC not in (JUGANT, PAUSA):
        ULL_MENU_ALFA = 90          # sempre el mateix nivell de visibilitat
        ULL_MENU_TEMPS_FASE += _dt
        _DUR_TANCA = 0.09           # temps de tancar (s)
        _DUR_TANCAT = 0.06          # temps tancat (s)
        _DUR_OBRE = 0.13            # temps d'obrir (s)
        _DUR_DOBLE = 0.12           # pausa entre doble parpelleig (s)
        if ULL_MENU_FASE == "obert":
            ULL_MENU_FRAME = 0
            if ULL_MENU_TEMPS_FASE >= ULL_MENU_DURADA_OBERT:
                ULL_MENU_FASE = "tancant"
                ULL_MENU_TEMPS_FASE = 0.0
                ULL_MENU_DOBLE_PENDENT = random.random() < 0.32
        elif ULL_MENU_FASE == "tancant":
            _mp = min(ULL_MENU_TEMPS_FASE / _DUR_TANCA, 1.0)
            ULL_MENU_FRAME = min(MAX_FRAMES_ULL - 1, int((MAX_FRAMES_ULL - 1) * _mp))
            if ULL_MENU_TEMPS_FASE >= _DUR_TANCA:
                ULL_MENU_FASE = "tancat"
                ULL_MENU_TEMPS_FASE = 0.0
        elif ULL_MENU_FASE == "tancat":
            ULL_MENU_FRAME = MAX_FRAMES_ULL - 1
            if ULL_MENU_TEMPS_FASE >= _DUR_TANCAT:
                ULL_MENU_FASE = "obrint"
                ULL_MENU_TEMPS_FASE = 0.0
        elif ULL_MENU_FASE == "obrint":
            _mp = min(ULL_MENU_TEMPS_FASE / _DUR_OBRE, 1.0)
            ULL_MENU_FRAME = max(0, int((MAX_FRAMES_ULL - 1) * (1.0 - _mp)))
            if ULL_MENU_TEMPS_FASE >= _DUR_OBRE:
                if ULL_MENU_DOBLE_PENDENT:
                    ULL_MENU_FASE = "doble_espera"
                    ULL_MENU_DOBLE_PENDENT = False
                else:
                    ULL_MENU_FASE = "obert"
                    ULL_MENU_DURADA_OBERT = random.uniform(1.0, 4.0)
                ULL_MENU_TEMPS_FASE = 0.0
        elif ULL_MENU_FASE == "doble_espera":
            ULL_MENU_FRAME = 0
            if ULL_MENU_TEMPS_FASE >= _DUR_DOBLE:
                ULL_MENU_FASE = "tancant"
                ULL_MENU_TEMPS_FASE = 0.0

    # Renderitzar a pantalla completa (sense letterbox)
    _rw, _rh = PANTALLA.get_size()
    if ESTAT_JOC in (JUGANT, PAUSA):
        _alfa_fons = int(ALFA_ULL)
        _frame_fons = int(FRAME_ULL)
    else:
        _alfa_fons = ULL_MENU_ALFA
        _frame_fons = ULL_MENU_FRAME
    # Ull: cover scaling (manté aspecte, omple la finestra)
    _img_w, _img_h = IMATGES_ULL[_frame_fons].get_size()
    _cover_s = max(_rw / _img_w, _rh / _img_h)
    _cw, _ch = int(_img_w * _cover_s), int(_img_h * _cover_s)
    _cx, _cy = (_rw - _cw) // 2, (_rh - _ch) // 2
    _ull_bg = pygame.transform.smoothscale(IMATGES_ULL[_frame_fons], (_cw, _ch))
    _ull_bg.set_alpha(_alfa_fons)
    PANTALLA.fill(NEO_FONS)
    PANTALLA.blit(_ull_bg, (_cx, _cy))
    # SURF_JOC s'estira a tota la finestra (sense barres negres)
    PANTALLA.blit(pygame.transform.smoothscale(SURF_JOC, (_rw, _rh)), (0, 0))
    pygame.display.flip()

pygame.quit()
sys.exit()