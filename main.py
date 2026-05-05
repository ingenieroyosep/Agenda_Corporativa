import json
import os
from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.screenmanager import ScreenManager, Screen, FadeTransition
from kivy.uix.filechooser import FileChooserIconView
from kivy.core.window import Window
from datetime import datetime

Window.clearcolor = (1, 1, 1, 1)

class PantallaEntrada(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        layout = BoxLayout(orientation='vertical', padding=40)
        layout.add_widget(Label(text="AGENDA CORPORATIVA", font_size='35sp', bold=True, color=(0, 0, 0, 1), size_hint_y=0.4))
        inf = BoxLayout(size_hint_y=0.2, spacing=20)
        correo = Label(text="ingenieroyosep@gmail.com", font_size='14sp', color=(0.2, 0.2, 0.2, 1))
        btn_e = Button(text="ENTRAR", size_hint_x=None, width=120, bold=True, background_color=(0.1, 0.5, 0.9, 1))
        btn_e.bind(on_press=lambda x: setattr(self.manager, 'current', 'principal'))
        inf.add_widget(correo); inf.add_widget(btn_e)
        layout.add_widget(Label(size_hint_y=0.4)); layout.add_widget(inf); self.add_widget(layout)

class PantallaPrincipal(Screen):
    def on_pre_enter(self): self.actualizar_calendario()
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.mes, self.anio = datetime.now().month, datetime.now().year
        self.layout_total = BoxLayout(orientation='vertical', padding=15)
        sup = BoxLayout(size_hint_y=None, height=50)
        btn_atras = Button(text="ATRÁS", size_hint_x=None, width=100, background_color=(0.2, 0.2, 0.2, 1), color=(1,1,1,1))
        btn_atras.bind(on_press=lambda x: setattr(self.manager, 'current', 'entrada'))
        sup.add_widget(btn_atras); sup.add_widget(Label())
        self.layout_total.add_widget(sup)
        nav = BoxLayout(size_hint_y=None, height=60, spacing=20)
        btn_ant = Button(text="<", size_hint_x=None, width=60, bold=True, font_size='25sp')
        btn_ant.bind(on_press=self.mes_anterior)
        self.lbl_fecha = Label(text="", bold=True, color=(0,0,0,1), font_size='26sp')
        btn_sig = Button(text=">", size_hint_x=None, width=60, bold=True, font_size='25sp')
        btn_sig.bind(on_press=self.mes_siguiente)
        nav.add_widget(btn_ant); nav.add_widget(self.lbl_fecha); nav.add_widget(btn_sig)
        self.layout_total.add_widget(nav)
        self.grid = GridLayout(cols=7, spacing=5, padding=[0, 10])
        self.layout_total.add_widget(self.grid)
        self.add_widget(self.layout_total)

    def actualizar_calendario(self):
        self.grid.clear_widgets()
        nombres = ["Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio", "Julio", "Agosto", "Septiembre", "Octubre", "Noviembre", "Diciembre"]
        self.lbl_fecha.text = f"{nombres[self.mes-1]} {self.anio}"
        datos = App.get_running_app().obtener_todos_los_datos()
        for i in range(1, 32):
            fecha_key = f"{i}-{self.mes}-{self.anio}"
            bg = (0, 0.7, 0.3, 1) if fecha_key in datos else (0.8, 0.8, 0.8, 1)
            btn = Button(text=str(i), font_size='14sp', bold=True, background_normal='', background_color=bg, color=(0,0,0,1))
            btn.bind(on_press=self.ir_a_dia); self.grid.add_widget(btn)

    def ir_a_dia(self, instance):
        App.get_running_app().fecha_seleccionada = f"{instance.text}-{self.mes}-{self.anio}"
        self.manager.current = 'editor'
    def mes_anterior(self, _):
        if self.mes == 1: self.mes = 12; self.anio -= 1
        else: self.mes -= 1
        self.actualizar_calendario()
    def mes_siguiente(self, _):
        if self.mes == 12: self.mes = 1; self.anio += 1
        else: self.mes += 1
        self.actualizar_calendario()

class PantallaEditor(Screen):
    def on_pre_enter(self):
        app = App.get_running_app()
        self.lbl_dia.text = f"REPORTE: {app.fecha_seleccionada}"
        self.texto_input.text = app.cargar_datos(app.fecha_seleccionada).get('texto', '')
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        l = BoxLayout(orientation='vertical', padding=15, spacing=10)
        enc = BoxLayout(size_hint_y=None, height=50)
        btn_atras = Button(text="ATRÁS", size_hint_x=None, width=100, on_press=lambda x: setattr(self.manager, 'current', 'principal'))
        self.lbl_dia = Label(text="", color=(0,0,0,1), bold=True)
        enc.add_widget(btn_atras); enc.add_widget(self.lbl_dia); l.add_widget(enc)
        self.texto_input = TextInput(hint_text="Escriba el reporte...", font_size='18sp')
        l.add_widget(self.texto_input)
        btns = BoxLayout(size_hint_y=None, height=60, spacing=10)
        btn_f = Button(text="FOTOS", background_color=(0.1, 0.5, 0.9, 1), bold=True, on_press=lambda x: setattr(self.manager, 'current', 'galeria'))
        btn_g = Button(text="GUARDAR TODO", background_color=(0, 0.6, 0.2, 1), bold=True, on_press=self.guardar)
        btns.add_widget(btn_f); btns.add_widget(btn_g); l.add_widget(btns); self.add_widget(l)
    def guardar(self, _):
        App.get_running_app().guardar_datos(App.get_running_app().fecha_seleccionada, self.texto_input.text)
        self.manager.current = 'principal'

class PantallaGaleria(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        l = BoxLayout(orientation='vertical', padding=10, spacing=10)
        nav = BoxLayout(size_hint_y=None, height=50)
        btn_v = Button(text="ATRÁS", size_hint_x=None, width=100, on_press=lambda x: setattr(self.manager, 'current', 'editor'))
        nav.add_widget(btn_v); nav.add_widget(Label(text="FOTOS", color=(0,0,0,1), bold=True))
        l.add_widget(nav)
        # ESTO REGRESA A LOS 10 CUADROS COMO LOS TENÍAS
        grid = GridLayout(cols=2, spacing=10)
        for i in range(10): grid.add_widget(Button(text="+", font_size='30sp', on_press=lambda x: setattr(self.manager, 'current', 'selector')))
        l.add_widget(grid)
        btn_s = Button(text="GUARDAR FOTOS", size_hint_y=None, height=60, background_color=(0, 0.6, 0.2, 1), bold=True, on_press=lambda x: setattr(self.manager, 'current', 'editor'))
        l.add_widget(btn_s); self.add_widget(l)

class SelectorFotos(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        l = BoxLayout(orientation='vertical')
        btn_v = Button(text="ATRÁS", size_hint_y=None, height=50, on_press=lambda x: setattr(self.manager, 'current', 'galeria'))
        self.chooser = FileChooserIconView(path=os.path.expanduser("~"), filters=['*.jpg', '*.png'])
        # Botón para confirmar la selección
        btn_sel = Button(text="SELECCIONAR FOTO", size_hint_y=None, height=60, background_color=(0, 0.6, 0.2, 1))
        btn_sel.bind(on_press=self.confirmar_seleccion)
        l.add_widget(btn_v); l.add_widget(self.chooser); l.add_widget(btn_sel); self.add_widget(l)
    
    def confirmar_seleccion(self, _):
        if self.chooser.selection:
            # Aquí podrías guardar la ruta en el JSON si quisieras
            self.manager.current = 'galeria'

class AgendaCorpApp(App):
    fecha_seleccionada = ""
    archivo_db = "memoria_agenda_corp.json"
    def build(self):
        sm = ScreenManager(transition=FadeTransition())
        sm.add_widget(PantallaEntrada(name='entrada'))
        sm.add_widget(PantallaPrincipal(name='principal'))
        sm.add_widget(PantallaEditor(name='editor'))
        sm.add_widget(PantallaGaleria(name='galeria'))
        sm.add_widget(SelectorFotos(name='selector'))
        return sm
    def obtener_todos_los_datos(self):
        if not os.path.exists(self.archivo_db): return {}
        try:
            with open(self.archivo_db, 'r') as f: return json.load(f)
        except: return {}
    def guardar_datos(self, fecha, texto):
        data = self.obtener_todos_los_datos(); data[fecha] = {'texto': texto}
        with open(self.archivo_db, 'w') as f: json.dump(data, f)
    def cargar_datos(self, fecha): return self.obtener_todos_los_datos().get(fecha, {})

if __name__ == "__main__":
    AgendaCorpApp().run()
