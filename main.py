import ast, math, operator
from kivy.app import App
from kivy.metrics import dp
from kivy.core.window import Window
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.graphics import Color, RoundedRectangle

Window.clearcolor = (0.05, 0.07, 0.12, 1)
OPS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
       ast.Div: operator.truediv, ast.Pow: operator.pow, ast.Mod: operator.mod,
       ast.USub: operator.neg}
FUNCS = {"sqrt": math.sqrt, "sin": lambda x: math.sin(math.radians(x)),
         "cos": lambda x: math.cos(math.radians(x)),
         "tan": lambda x: math.tan(math.radians(x)),
         "log": math.log10, "ln": math.log}

def safe_calc(source):
    tree = ast.parse(source, mode="eval")
    def visit(n):
        if isinstance(n, ast.Expression): return visit(n.body)
        if isinstance(n, ast.Constant) and type(n.value) in (int, float): return n.value
        if isinstance(n, ast.BinOp) and type(n.op) in OPS:
            return OPS[type(n.op)](visit(n.left), visit(n.right))
        if isinstance(n, ast.UnaryOp) and type(n.op) in OPS:
            return OPS[type(n.op)](visit(n.operand))
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Name):
            f = FUNCS.get(n.func.id)
            if f and len(n.args) == 1 and not n.keywords: return f(visit(n.args[0]))
        raise ValueError("Invalid expression")
    value = visit(tree)
    if not math.isfinite(value): raise ValueError("Invalid result")
    return value

class Calculator(BoxLayout):
    def __init__(self, **kw):
        super().__init__(orientation="vertical", padding=dp(12), spacing=dp(9), **kw)
        self.expr = ""
        title = Label(text="[b]MILAD PRO[/b]\n[color=9AAAC2]ماشین‌حساب علمی[/color]",
                      markup=True, font_size="20sp", size_hint_y=.12)
        self.add_widget(title)
        panel = BoxLayout(orientation="vertical", padding=dp(12), size_hint_y=.22)
        with panel.canvas.before:
            Color(.10, .14, .21, 1)
            self.bg = RoundedRectangle(pos=panel.pos, size=panel.size, radius=[dp(18)])
        panel.bind(pos=self.sync_bg, size=self.sync_bg)
        self.screen = Label(text="0", font_size="29sp", halign="right", valign="middle")
        self.screen.bind(size=lambda o, v: setattr(o, "text_size", v))
        self.answer = Label(text="نتیجه: 0", font_size="18sp",
                            color=(.25, .85, .68, 1), halign="right")
        self.answer.bind(size=lambda o, v: setattr(o, "text_size", v))
        panel.add_widget(self.screen); panel.add_widget(self.answer)
        self.add_widget(panel)
        grid = GridLayout(cols=4, spacing=dp(7), size_hint_y=.62)
        rows = [["sin","cos","tan","DEL"],["√","log","ln","C"],
                ["(",")","%","÷"],["7","8","9","×"],
                ["4","5","6","−"],["1","2","3","+"],["00","0",".","="]]
        for row in rows:
            for key in row:
                color = (.15,.20,.29,1)
                if key in ["+","−","×","÷","%"]: color = (.92,.43,.16,1)
                if key == "=": color = (.10,.62,.47,1)
                if key == "C": color = (.72,.20,.25,1)
                if key in ["sin","cos","tan","√","log","ln"]: color = (.20,.29,.42,1)
                b = Button(text=key, font_size="18sp", bold=True,
                           background_normal="", background_down="", background_color=color)
                b.bind(on_release=lambda obj, k=key: self.press(k))
                grid.add_widget(b)
        self.add_widget(grid)
        self.add_widget(Label(text="Built with Python + Kivy", font_size="12sp",
                              color=(.55,.62,.72,1), size_hint_y=.04))

    def sync_bg(self, w, v):
        self.bg.pos = w.pos; self.bg.size = w.size

    def press(self, k):
        if k == "C":
            self.expr = ""; self.answer.text = "نتیجه: 0"
        elif k == "DEL": self.expr = self.expr[:-1]
        elif k == "=":
            try:
                s = self.expr.replace("×","*").replace("÷","/").replace("−","-")
                value = safe_calc(s)
                self.expr = f"{value:.10g}"
                self.answer.text = "نتیجه: " + self.expr
            except Exception: self.answer.text = "نتیجه: خطا"
        elif k == "%": self.expr += "/100"
        elif k == "√": self.expr += "sqrt("
        elif k in FUNCS: self.expr += k + "("
        else: self.expr += k
        self.screen.text = self.expr or "0"

class MiladApp(App):
    title = "Milad Pro Calculator"
    def build(self): return Calculator()

if __name__ == "__main__":
    MiladApp().run()
