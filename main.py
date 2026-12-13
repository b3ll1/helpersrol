import json
import os
import random

from kivy.app import App
from kivy.core.clipboard import Clipboard
from kivy.core.text import LabelBase
from kivy.core.window import Window
from kivy.graphics import Color, Line, Rectangle, RoundedRectangle
from kivy.metrics import dp, sp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.gridlayout import GridLayout
from kivy.uix.label import Label
from kivy.uix.popup import Popup
from kivy.uix.scrollview import ScrollView
from kivy.uix.spinner import Spinner
from kivy.uix.textinput import TextInput
from kivy.utils import escape_markup, get_color_from_hex as hexc

HERE = os.path.dirname(os.path.abspath(__file__))

# Fuente con los símbolos decorativos (✦ ⚔ ❖ ╔═╗ ♥ ♣ ♦ ❝❞). Reemplaza a Roboto.
LabelBase.register(
    name="Roboto",
    fn_regular=os.path.join(HERE, "DejaVuSans.ttf"),
    fn_bold=os.path.join(HERE, "DejaVuSans-Bold.ttf"),
)

# ----------------------------------------------------------------- tema
BG = hexc("#111018")
PANEL = hexc("#17151f")
CARD = hexc("#1e1b26")
FIELD = hexc("#211e28")
TEXT = hexc("#eee8e8")
MUTED = hexc("#c9bdc4")
GOLD = hexc("#d9b978")
GOLD_LIGHT = hexc("#f2d8b1")
CRIMSON = hexc("#382331")
CRIMSON_HOT = hexc("#673447")
CRIMSON_DOWN = hexc("#51283a")
BORDER = hexc("#51404a")
BORDER_FOCUS = hexc("#a65c72")
WARN = hexc("#e0a040")
TAB_OFF = hexc("#25212c")

Window.clearcolor = BG
Window.softinput_mode = "below_target"

DATA_NAME = "rose_valley_data.json"

DEFAULT_DATA = {
    "character": {
        "name": "Nuevo Personaje",
        "race": "Humano",
        "location": "Imperio de Ordu",
        "base_stats": {"f_fis": 10, "d_fis": 10, "f_esp": 10, "d_esp": 10, "e_esp": 20, "vel": 20},
        "buff_skill": {"f_fis": 0, "d_fis": 0, "f_esp": 0, "d_esp": 0, "e_esp": 0, "vel": 0},
        "debuff": {"f_fis": 0, "d_fis": 0, "f_esp": 0, "d_esp": 0, "e_esp": 0, "vel": 0},
        "td_total": 3,
        "cd_total": 5,
        "td_left": 0,
        "cd_left": 0,
    },
    "valkreim": {"spins": 3, "effect_turns": 0, "interaction_turns": 0, "last_roll": "Sin tiradas aún"},
    "notes": (
        "=== NOTAS DE CAMPAÑA / ESCENA ===\n"
        "- Ubicación actual:\n"
        "- Objetivos / Pistas:\n"
        "- Inventario / Proyectos / Invenciones:\n"
    ),
}

VALKREIM_ROLLS = [
    ("♥ Corazón Rojo", "Debuff / Riesgo", "Quita al azar una habilidad al personaje o personajes del usuario."),
    ("♣ Trébol Rojo", "Debuff / Bloqueo", "Bloquea todo buffo al personaje del usuario."),
    ("♦ Diamante Rojo", "Buff", "Gana +30 en Velocidad."),
    ("♥ Corazón Negro", "Buff / Sustento", "Gana regeneración (limitada a los parámetros del personaje)."),
    ("♣ Trébol Negro", "Buff Mayor", "Recibe +50 en todas sus capacidades físicas."),
    ("♦ Diamante Negro", "Debuff Sensorial", "Estado alterado donde todos los sentidos se modifican (arriba/abajo, izq/der, percepción alterada)."),
    ("♥ Corazón Blanco", "Debuff", "Disminuye -30 de Velocidad al personaje."),
    ("♦ Diamante Blanco", "Debuff", "Disminuye -30 en resistencia física."),
    ("♣ Trébol Blanco", "Debuff", "Disminuye -30 en su ataque espiritual."),
]

RULES_TEXT = """=== LIMITANTES CLAVE (ROSE VALLEY) ===
• CD y TD: El enfriamiento (CD) siempre debe ser mayor que el tiempo de uso (TD).
• Unidades: Fuerza/Defensa física y espiritual en kg/T (1 pt = 300 kg; 100 pts = 30 T). Velocidad: base 0 pts = 20 m/s, +3,3 m/s por punto (100 pts = 330 m/s). Energía espiritual: 1 pt = 500.000 unidades (100 pts = 50 M).
• Temperatura inicial: entre -40 °C y 300 °C. Electricidad inicial: 300 V.
• Stun: máximo 1 turno.
• Regeneración: 4 CD heridas graves | 6-7 CD extremidades (salvo excepciones de raza).
• Absorción: máximo 30% - 40% del ataque/energía.
• Alcance: 50 m distancia | 30 m energéticas/espirituales comunes | 45 m percepción.
• Buffs: tope BP (por personaje) = +50 | tope BH (por habilidad/beneficio) = +25.
• Debuffs: límite de -25 en Limitantes (< 3 turnos) | -20 en Glosario (< 3 turnos).
• Multifunción: máximo 2 funciones extra por habilidad.
• Adaptación: máximo 20%.
• Tamaños: de 5 cm a 70 m.
• Invocaciones / Clones: hasta 50 si son más débiles y de poder dividido; 1 si iguala al portador.
• Toda habilidad exige debilidad clara y explotable, más punto de origen.

=== HABILIDADES PROHIBIDAS ===
• Cifras infinitas/cercanas al infinito, multiplicadores, omnipotencia, omnisciencia o dimensiones infinitas.
• Manipulación del tiempo (retroceder, detener, acelerar, predecir) y vida/muerte absolutas en bruto.
• Conceptos cuánticos o físicos hipotéticos/imposibles y elementos astronómicos de gran escala.
• Invulnerabilidad, invisibilidad, inmunidad total, inmortalidad o resurrección.
• Control del alma ajena, robar habilidades/espíritu, controlar cuerpo/ataques ajenos, counters específicos o ataques inevitables.
"""

STAT_KEYS = [
    ("f_fis", "Fuerza Física"),
    ("d_fis", "Defensa Física"),
    ("f_esp", "Fuerza Espiritual"),
    ("d_esp", "Defensa Espiritual"),
    ("e_esp", "Energía Espiritual"),
    ("vel", "Velocidad"),
]

# Caracteres del texto final que la fuente del teléfono no dibuja: solo se
# sustituyen en la vista previa; al copiar se usa el texto original.
DISPLAY_MAP = str.maketrans({"『": "⟦", "』": "⟧", "【": "⟦", "】": "⟧", "⌖": "◈"})


def to_int(text, default=0):
    try:
        return int(str(text).strip())
    except Exception:
        return default


def format_weight(pts, zero_kg=150):
    if pts <= 0:
        return f"{zero_kg} kg"
    kg = pts * 300
    if kg >= 1000:
        return f"{kg / 1000:g} T ({kg:,} kg)"
    return f"{kg:,} kg"


def format_speed(pts):
    return f"{20.0 + pts * 3.3:.1f} m/s"


def format_spiritual_energy(pts):
    if pts <= 0:
        return "0 unidades"
    units = pts * 500_000
    return f"{units / 1_000_000:g} M ({units:,} unidades)"


def suit_color(title):
    if "Rojo" in title:
        return "e0485a"
    if "Negro" in title:
        return "9a93a3"
    if "Blanco" in title:
        return "fff4f4"
    return "f2d8b1"


# --------------------------------------------------------------- widgets
class WrapLabel(Label):
    """Label con ajuste de línea y alto automático."""

    def __init__(self, **kw):
        kw.setdefault("halign", "left")
        kw.setdefault("valign", "top")
        kw.setdefault("font_size", sp(15))
        kw.setdefault("size_hint_y", None)
        kw.setdefault("color", TEXT)
        super().__init__(**kw)
        self.bind(width=lambda *_: setattr(self, "text_size", (self.width, None)))
        self.bind(texture_size=lambda *_: setattr(self, "height", self.texture_size[1] + dp(6)))


def heading(text, **kw):
    kw.setdefault("color", GOLD)
    kw.setdefault("bold", True)
    kw.setdefault("font_size", sp(14))
    return WrapLabel(text=text, **kw)


class StyledButton(Button):
    def __init__(self, **kw):
        kw.setdefault("background_normal", "")
        kw.setdefault("background_down", "")
        kw.setdefault("background_color", CRIMSON)
        kw.setdefault("color", hexc("#fff4f4"))
        kw.setdefault("font_size", sp(14))
        super().__init__(**kw)
        self.bind(state=self._on_state)
        with self.canvas.after:
            self._bc = Color(*BORDER)
            self._bl = Line(rectangle=(self.x, self.y, self.width, self.height), width=1)
        self.bind(pos=self._upd, size=self._upd)

    def _upd(self, *_):
        self._bl.rectangle = (self.x, self.y, self.width, self.height)

    def _on_state(self, *_):
        self.background_color = CRIMSON_DOWN if self.state == "down" else CRIMSON


class ThemedOption(StyledButton):
    def __init__(self, **kw):
        kw.setdefault("size_hint_y", None)
        kw.setdefault("height", dp(44))
        kw.setdefault("background_color", TAB_OFF)
        super().__init__(**kw)


def small_button(text, cb):
    b = StyledButton(text=text, size_hint_y=None, height=dp(46))
    b.bind(on_release=lambda *_: cb())
    return b


class StyledInput(TextInput):
    def __init__(self, **kw):
        kw.setdefault("background_normal", "")
        kw.setdefault("background_active", "")
        kw.setdefault("background_color", FIELD)
        kw.setdefault("foreground_color", hexc("#f0e9ed"))
        kw.setdefault("cursor_color", GOLD_LIGHT)
        kw.setdefault("selection_color", (0.4, 0.2, 0.28, 0.6))
        kw.setdefault("hint_text_color", (0.6, 0.55, 0.6, 1))
        kw.setdefault("font_size", sp(16))
        kw.setdefault("padding", [dp(10), dp(10), dp(10), dp(10)])
        super().__init__(**kw)
        with self.canvas.after:
            self._bc = Color(*BORDER)
            self._bl = Line(rectangle=(self.x, self.y, self.width, self.height), width=1)
        self.bind(pos=self._upd, size=self._upd, focus=self._upd)

    def _upd(self, *_):
        self._bc.rgba = BORDER_FOCUS if self.focus else BORDER
        self._bl.rectangle = (self.x, self.y, self.width, self.height)


def text_input(text="", height=dp(110), multiline=True, **kw):
    kw.setdefault("padding", [dp(10), dp(10), dp(10), dp(10)] if multiline else [dp(10), dp(11), dp(10), dp(8)])
    return StyledInput(text=text, multiline=multiline, size_hint_y=None, height=height, **kw)


class Card(BoxLayout):
    """Panel con fondo y borde sutil."""

    def __init__(self, **kw):
        kw.setdefault("orientation", "vertical")
        kw.setdefault("size_hint_y", None)
        kw.setdefault("padding", dp(10))
        kw.setdefault("spacing", dp(6))
        super().__init__(**kw)
        with self.canvas.before:
            Color(*CARD)
            self._bg = RoundedRectangle(pos=self.pos, size=self.size, radius=[dp(6)])
            Color(*BORDER)
            self._ln = Line(rounded_rectangle=(self.x, self.y, self.width, self.height, dp(6)), width=1)
        self.bind(pos=self._upd, size=self._upd)

    def _upd(self, *_):
        self._bg.pos, self._bg.size = self.pos, self.size
        self._ln.rounded_rectangle = (self.x, self.y, self.width, self.height, dp(6))


def auto_height_card(**kw):
    c = Card(**kw)
    c.bind(minimum_height=c.setter("height"))
    return c


def scroll_page():
    sv = ScrollView(do_scroll_x=False, bar_color=BORDER_FOCUS, bar_inactive_color=BORDER)
    box = BoxLayout(orientation="vertical", spacing=dp(10), padding=dp(10), size_hint_y=None)
    box.bind(minimum_height=box.setter("height"))
    sv.add_widget(box)
    return sv, box


class TabBar(BoxLayout):
    """Barra de pestañas propia (tema oscuro) que cambia el contenido de `holder`."""

    def __init__(self, holder, pages, **kw):
        super().__init__(size_hint_y=None, height=dp(46), spacing=dp(2), **kw)
        self.holder = holder
        self.pages = pages
        self.buttons = []
        with self.canvas.before:
            Color(*BG)
            self._bg = Rectangle(pos=self.pos, size=self.size)
        self.bind(pos=self._upd, size=self._upd)
        for i, (name, _page) in enumerate(pages):
            b = StyledButton(text=name, bold=True, font_size=sp(13), background_color=TAB_OFF)
            b.unbind(state=b._on_state)  # el color lo controla la barra
            b.bind(on_release=lambda _b, i=i: self.select(i))
            self.add_widget(b)
            self.buttons.append(b)
        self.select(0)

    def _upd(self, *_):
        self._bg.pos, self._bg.size = self.pos, self.size

    def select(self, idx):
        self.holder.clear_widgets()
        self.holder.add_widget(self.pages[idx][1])
        for i, b in enumerate(self.buttons):
            on = i == idx
            b.background_color = CRIMSON_HOT if on else TAB_OFF
            b.color = hexc("#fff4f4") if on else MUTED


# ------------------------------------------------------------------- app
class RoseApp(App):
    title = "Rose Valley Helper"

    # ------------------------------------------------------------ datos
    def data_path(self):
        return os.path.join(self.user_data_dir, DATA_NAME)

    def load_data(self):
        base = json.loads(json.dumps(DEFAULT_DATA))
        try:
            with open(self.data_path(), "r", encoding="utf-8") as f:
                loaded = json.load(f)
            base["character"].update(loaded.get("character", {}))
            base["valkreim"].update(loaded.get("valkreim", {}))
            if "notes" in loaded:
                base["notes"] = loaded["notes"]
        except Exception:
            pass
        return base

    def save_data(self, show=False):
        try:
            self.sync_ui_to_data()
            os.makedirs(self.user_data_dir, exist_ok=True)
            with open(self.data_path(), "w", encoding="utf-8") as f:
                json.dump(self.data, f, ensure_ascii=False, indent=2)
            if show:
                self.msg("Guardado", "Ficha, turnos y notas guardados.")
        except Exception as e:
            if show:
                self.msg("Error al guardar", str(e))

    def on_pause(self):
        self.save_data()
        return True

    def on_stop(self):
        self.save_data()

    def msg(self, title, text):
        content = BoxLayout(orientation="vertical", padding=dp(12), spacing=dp(12))
        lab = Label(text=text, font_size=sp(15), halign="center", valign="middle", color=TEXT)
        lab.bind(size=lambda *_: setattr(lab, "text_size", lab.size))
        content.add_widget(lab)
        btn = StyledButton(text="OK", size_hint_y=None, height=dp(44))
        content.add_widget(btn)
        pop = Popup(
            title=title,
            content=content,
            size_hint=(0.88, 0.4),
            background="",
            background_color=PANEL,
            title_color=GOLD,
            separator_color=BORDER_FOCUS,
            title_size=sp(16),
        )
        btn.bind(on_release=pop.dismiss)
        pop.open()

    # --------------------------------------------------------------- UI
    def build(self):
        self._ready = False
        self.data = self.load_data()

        root = BoxLayout(orientation="vertical")

        top = BoxLayout(size_hint_y=None, height=dp(54), padding=(dp(12), dp(6)), spacing=dp(8))
        with top.canvas.before:
            Color(*PANEL)
            top_bg = Rectangle(pos=top.pos, size=top.size)
            Color(*CRIMSON_HOT)
            top_ln = Rectangle(pos=top.pos, size=(top.width, dp(2)))
        def _upd_top(*_):
            top_bg.pos, top_bg.size = top.pos, top.size
            top_ln.pos, top_ln.size = top.pos, (top.width, dp(2))
        top.bind(pos=_upd_top, size=_upd_top)

        ttl = Label(
            text="✦  ROSE VALLEY // ELYRIA",
            font_size=sp(15),
            bold=True,
            color=GOLD,
            halign="left",
            valign="middle",
        )
        ttl.bind(size=lambda *_: setattr(ttl, "text_size", ttl.size))
        top.add_widget(ttl)
        save_btn = StyledButton(text="Guardar", size_hint_x=None, width=dp(96))
        save_btn.bind(on_release=lambda *_: self.save_data(show=True))
        top.add_widget(save_btn)
        root.add_widget(top)

        holder = BoxLayout()
        pages = [
            ("✦ Rol", self.build_post_tab()),
            ("⚔ Stats", self.build_stats_tab()),
            ("✧ Valkreim", self.build_valkreim_tab()),
            ("❖ Diario", self.build_rules_tab()),
        ]
        self.tab_bar = TabBar(holder, pages)
        root.add_widget(self.tab_bar)
        root.add_widget(holder)

        self.load_character_into_ui()
        self.refresh_valkreim()
        self.name_in.bind(text=lambda *_: self.compose_post())
        self.loc_in.bind(text=lambda *_: self.compose_post())
        self.compose_post()
        self._ready = True
        self.recalc_stats()
        return root

    # ----------------------------------------------------- pestaña texto
    def build_post_tab(self):
        sv, box = scroll_page()
        box.add_widget(heading("ESTILO DE SALIDA"))
        self.style_spin = Spinner(
            text="Estético / Foro",
            values=("Rol Battle / Épico", "Estético / Foro", "Limpio / Narrativo", "Táctico / Combate"),
            size_hint_y=None,
            height=dp(46),
            background_normal="",
            background_down="",
            background_color=CRIMSON,
            color=hexc("#fff4f4"),
            font_size=sp(15),
            option_cls=ThemedOption,
        )
        self.style_spin.bind(text=lambda *_: self.compose_post())
        box.add_widget(self.style_spin)

        box.add_widget(heading("SITUACIÓN  (entorno, clima, atmósfera)"))
        self.sit_box = text_input("La niebla fría cubre el pasillo y el viento golpea los cristales del palacio.")
        box.add_widget(self.sit_box)

        box.add_widget(heading("ACCIÓN  (movimientos, gestos, habilidades)"))
        self.act_box = text_input("Avanza con pasos ligeros, apoya el codo en la baranda y observa en silencio.")
        box.add_widget(self.act_box)

        box.add_widget(heading("DIÁLOGO / PENSAMIENTO  (opcional)"))
        self.dlg_box = text_input("— ¿Sigues despierto, majestad?", height=dp(90))
        box.add_widget(self.dlg_box)

        for t in (self.sit_box, self.act_box, self.dlg_box):
            t.bind(text=lambda *_: self.compose_post())

        row = BoxLayout(size_hint_y=None, height=dp(46), spacing=dp(8))
        row.add_widget(small_button("Copiar resultado", self.copy_post))
        row.add_widget(small_button("Limpiar campos", self.clear_post_fields))
        box.add_widget(row)

        box.add_widget(heading("VISTA PREVIA", color=GOLD_LIGHT))
        self.preview_box = text_input("", height=dp(260), readonly=True)
        box.add_widget(self.preview_box)
        return sv

    def compose_post(self):
        sit = self.sit_box.text.strip()
        act = self.act_box.text.strip()
        dlg = self.dlg_box.text.strip()
        style = self.style_spin.text
        parts = []
        if style == "Rol Battle / Épico":
            name = self.name_in.text.strip() or "Personaje"
            location = self.loc_in.text.strip()
            header = f"╔═══════ ⚔ {name.upper()} ⚔ ═══════╗"
            if location:
                header += f"\n⌖ {location}"
            parts.append(header)
            if sit:
                parts.append(f"『 ESCENA 』\n{sit}")
            if act:
                parts.append(f"✦ ACCIÓN\n{act}")
            if dlg:
                parts.append(f"❝ {dlg} ❞")
            parts.append("╚═════════════════════════╝")
        elif style == "Estético / Foro":
            if sit:
                parts.append(f"°• {sit} •°")
            if act:
                parts.append(f"▸ {act}")
            if dlg:
                parts.append(dlg)
        elif style == "Limpio / Narrativo":
            if sit:
                parts.append(f"[Escena] {sit}")
            if act:
                parts.append(act)
            if dlg:
                parts.append(dlg)
        else:
            if sit:
                parts.append(f"【SITUACIÓN】\n{sit}")
            if act:
                parts.append(f"【ACCIÓN】\n{act}")
            if dlg:
                parts.append(f"【DIÁLOGO】\n{dlg}")
        self.final_text = "\n\n".join(parts)
        self.preview_box.text = self.final_text.translate(DISPLAY_MAP)
        self.preview_box.cursor = (0, 0)
        self.preview_box.scroll_y = 0

    def copy_post(self):
        Clipboard.copy(self.final_text.strip())
        self.msg("Copiado", "Texto final copiado al portapapeles.")

    def clear_post_fields(self):
        self.sit_box.text = ""
        self.act_box.text = ""
        self.dlg_box.text = ""

    # ----------------------------------------------------- pestaña stats
    def build_stats_tab(self):
        sv, box = scroll_page()

        info = auto_height_card()
        info.add_widget(heading("FICHA ACTIVA"))
        self.name_in = text_input("", height=dp(46), multiline=False, hint_text="Nombre")
        self.race_in = text_input("", height=dp(46), multiline=False, hint_text="Raza")
        self.loc_in = text_input("", height=dp(46), multiline=False, hint_text="Ubicación")
        for w in (self.name_in, self.race_in, self.loc_in):
            info.add_widget(w)
        box.add_widget(info)

        box.add_widget(heading("PUNTOS:  Base  |  +BH (máx +25)  |  -Debuff (máx -25)"))
        self.stat_inputs = {}
        self.stat_results = {}
        for key, label in STAT_KEYS:
            card = auto_height_card(spacing=dp(4))
            card.add_widget(heading(label, color=GOLD_LIGHT, font_size=sp(15)))
            row = BoxLayout(size_hint_y=None, height=dp(46), spacing=dp(6))
            ins = []
            for hint in ("Base", "+BH", "-Deb"):
                ti = text_input("0", height=dp(46), multiline=False, input_filter="int", hint_text=hint)
                ti.bind(text=lambda *_: self.recalc_stats())
                row.add_widget(ti)
                ins.append(ti)
            card.add_widget(row)
            res = WrapLabel(text="", font_size=sp(13), color=MUTED)
            card.add_widget(res)
            box.add_widget(card)
            self.stat_inputs[key] = ins
            self.stat_results[key] = res

        self.limit_label = WrapLabel(text="", color=WARN, bold=True, font_size=sp(13))
        box.add_widget(self.limit_label)

        cd = auto_height_card()
        cd.add_widget(heading("CONTADOR DE HABILIDAD  (TD / CD)"))
        row = BoxLayout(size_hint_y=None, height=dp(46), spacing=dp(6))
        row.add_widget(WrapLabel(text="TD:", size_hint_x=None, width=dp(38), color=GOLD, bold=True))
        self.td_in = text_input("3", height=dp(46), multiline=False, input_filter="int")
        row.add_widget(self.td_in)
        row.add_widget(WrapLabel(text="CD:", size_hint_x=None, width=dp(38), color=GOLD, bold=True))
        self.cd_in = text_input("5", height=dp(46), multiline=False, input_filter="int")
        row.add_widget(self.cd_in)
        cd.add_widget(row)

        row2 = BoxLayout(size_hint_y=None, height=dp(46), spacing=dp(6))
        row2.add_widget(small_button("Activar", self.activate_skill))
        row2.add_widget(small_button("Pasar turno", self.pass_turn))
        row2.add_widget(small_button("Reset", self.reset_turns))
        cd.add_widget(row2)

        self.turn_label = WrapLabel(text="Lista para usar", bold=True, color=GOLD_LIGHT)
        cd.add_widget(self.turn_label)
        box.add_widget(cd)
        self.td_left = 0
        self.cd_left = 0
        return sv

    def load_character_into_ui(self):
        ch = self.data["character"]
        self.name_in.text = str(ch.get("name", ""))
        self.race_in.text = str(ch.get("race", ""))
        self.loc_in.text = str(ch.get("location", ""))
        for key, _ in STAT_KEYS:
            b, h, d = self.stat_inputs[key]
            b.text = str(ch["base_stats"].get(key, 0))
            h.text = str(ch["buff_skill"].get(key, 0))
            d.text = str(ch["debuff"].get(key, 0))
        self.td_in.text = str(ch.get("td_total", 3))
        self.cd_in.text = str(ch.get("cd_total", 5))
        self.td_left = to_int(ch.get("td_left", 0))
        self.cd_left = to_int(ch.get("cd_left", 0))
        self.notes_in.text = self.data.get("notes", "")
        self.update_turn_label()

    def sync_ui_to_data(self):
        ch = self.data["character"]
        ch["name"] = self.name_in.text.strip()
        ch["race"] = self.race_in.text.strip()
        ch["location"] = self.loc_in.text.strip()
        for key, _ in STAT_KEYS:
            b, h, d = self.stat_inputs[key]
            ch["base_stats"][key] = to_int(b.text)
            ch["buff_skill"][key] = to_int(h.text)
            ch["debuff"][key] = to_int(d.text)
        ch["td_total"] = max(1, to_int(self.td_in.text, 1))
        ch["cd_total"] = max(1, to_int(self.cd_in.text, 1))
        ch["td_left"] = self.td_left
        ch["cd_left"] = self.cd_left
        self.data["notes"] = self.notes_in.text.strip()

    def recalc_stats(self):
        if not getattr(self, "_ready", False):
            return
        warnings = []
        total_bh = 0
        for key, label in STAT_KEYS:
            b_in, h_in, d_in = self.stat_inputs[key]
            b, h, d = to_int(b_in.text), to_int(h_in.text), to_int(d_in.text)
            total_bh += h
            if h > 25:
                warnings.append(f"{label}: +BH ({h}) supera +25")
            if d > 25:
                warnings.append(f"{label}: -Debuff ({d}) supera -25")
            pts = max(0, b + h - d)
            if key in ("f_fis", "d_fis"):
                eq = format_weight(pts, 150)
            elif key in ("f_esp", "d_esp"):
                eq = format_weight(pts, 0)
            elif key == "e_esp":
                eq = format_spiritual_energy(pts)
            else:
                eq = format_speed(pts)
            self.stat_results[key].text = f"Total: {pts} pts  =  {eq}"
        if total_bh > 50:
            warnings.append(f"Suma de buffs ({total_bh}) supera el tope BP de +50")
        self.limit_label.text = "\n".join(warnings) if warnings else "Dentro de los límites estándar de BP/BH/Debuff."

    def activate_skill(self):
        td = max(1, to_int(self.td_in.text, 1))
        cd = max(1, to_int(self.cd_in.text, 1))
        if cd <= td:
            self.msg("Regla CD / TD", "Recuerda: el CD debe ser mayor que el TD.")
        self.td_left = td
        self.cd_left = 0
        self.update_turn_label()

    def pass_turn(self):
        cd_total = max(1, to_int(self.cd_in.text, 1))
        if self.td_left > 1:
            self.td_left -= 1
        elif self.td_left == 1:
            self.td_left = 0
            self.cd_left = cd_total
        elif self.cd_left > 0:
            self.cd_left -= 1
        self.update_turn_label()

    def reset_turns(self):
        self.td_left = 0
        self.cd_left = 0
        self.update_turn_label()

    def update_turn_label(self):
        if self.td_left > 0:
            self.turn_label.text = f"Activa (TD restante: {self.td_left} turnos)"
        elif self.cd_left > 0:
            self.turn_label.text = f"Enfriamiento (CD restante: {self.cd_left} turnos)"
        else:
            self.turn_label.text = "Lista para usar"

    # --------------------------------------------------- pestaña valkreim
    def build_valkreim_tab(self):
        sv, box = scroll_page()

        main = auto_height_card()
        main.add_widget(heading("«El Bebese» — Ruleta de Valkreim  (3 turnos)", font_size=sp(15)))
        self.roll_title = WrapLabel(text="Sin tiradas aún", bold=True, font_size=sp(20), markup=True)
        self.roll_desc = WrapLabel(text="Pulsa 'Tirar ruleta' para obtener un resultado.")
        self.vk_status = WrapLabel(text="", bold=True, color=GOLD_LIGHT, font_size=sp(13))
        main.add_widget(self.roll_title)
        main.add_widget(self.roll_desc)
        main.add_widget(self.vk_status)
        box.add_widget(main)

        grid = GridLayout(cols=2, spacing=dp(6), size_hint_y=None, height=dp(98))
        grid.add_widget(small_button("Tirar ruleta (-1 spin)", self.spin_valkreim))
        grid.add_widget(small_button("Avanzar 1 turno", self.tick_valkreim))
        grid.add_widget(small_button("Turno interacción", self.add_interaction))
        grid.add_widget(small_button("Recargar 3 spins", self.reset_spins))
        box.add_widget(grid)

        table = auto_height_card()
        table.add_widget(heading("TABLA DE RESULTADOS"))
        for s, k, e in VALKREIM_ROLLS:
            line = (
                f"[color={suit_color(s)}][b]{escape_markup(s)}[/b][/color]  "
                f"[color=d9b978]({escape_markup(k)})[/color]\n{escape_markup(e)}"
            )
            table.add_widget(WrapLabel(text=line, markup=True, font_size=sp(14)))
        box.add_widget(table)
        return sv

    def spin_valkreim(self):
        vk = self.data["valkreim"]
        if vk["spins"] <= 0:
            self.msg("Sin spins", "No tienes spins. Interactúa 5 turnos o recarga al reentrar.")
            return
        vk["spins"] -= 1
        sym, kind, eff = random.choice(VALKREIM_ROLLS)
        vk["last_roll"] = f"{sym} [{kind}] — {eff}"
        vk["effect_turns"] = 3
        self.refresh_valkreim()

    def tick_valkreim(self):
        vk = self.data["valkreim"]
        if vk["effect_turns"] > 0:
            vk["effect_turns"] -= 1
        self.refresh_valkreim()

    def add_interaction(self):
        vk = self.data["valkreim"]
        vk["interaction_turns"] += 1
        if vk["interaction_turns"] >= 5:
            vk["interaction_turns"] = 0
            vk["spins"] += 1
        self.refresh_valkreim()

    def reset_spins(self):
        self.data["valkreim"]["spins"] = 3
        self.data["valkreim"]["effect_turns"] = 0
        self.refresh_valkreim()

    def refresh_valkreim(self):
        vk = self.data["valkreim"]
        raw = vk.get("last_roll", "Sin tiradas aún")
        if " — " in raw:
            title, desc = raw.split(" — ", 1)
        else:
            title, desc = raw, "Listo para tirar."
        self.roll_title.text = f"[color={suit_color(title)}]{escape_markup(title)}[/color]"
        self.roll_desc.text = desc
        self.vk_status.text = (
            f"Spins: {vk['spins']}   |   Efecto: {vk['effect_turns']} turnos   |   Interacción: {vk['interaction_turns']}/5"
        )

    # ------------------------------------------------------ pestaña reglas
    def build_rules_tab(self):
        sv, box = scroll_page()
        rules = auto_height_card()
        rules.add_widget(heading("LÍMITES Y PROHIBICIONES"))
        rules.add_widget(WrapLabel(text=RULES_TEXT, font_size=sp(14)))
        box.add_widget(rules)

        notes = auto_height_card()
        notes.add_widget(heading("BLOC DE NOTAS Y FICHAS  (se guarda al salir o con Guardar)"))
        self.notes_in = text_input("", height=dp(320))
        notes.add_widget(self.notes_in)
        box.add_widget(notes)
        return sv


if __name__ == "__main__":
    RoseApp().run()
