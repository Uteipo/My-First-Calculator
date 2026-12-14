import customtkinter as ctk

ctk.set_appearance_mode('dark')

BG = '#0b0d13'
PANEL = '#12151e'
PANEL_BORDER = '#1f2432'
DIGIT = '#1b1f2b'
DIGIT_HOVER = '#272c3b'
DIGIT_TEXT = '#eef0f8'
OP = '#4f46e5'
OP_HOVER = '#6366f1'
EQ = '#f59e0b'
EQ_HOVER = '#fbbf24'
EQ_TEXT = '#221503'
DANGER = '#2a161c'
DANGER_HOVER = '#3a1d24'
DANGER_TEXT = '#ff6b6b'
MUTED = '#8b90a3'

window = ctk.CTk()
window.title('Калькулятор')
window.geometry('340x560')
window.resizable(False, False)
window.configure(fg_color=BG)

display_var = ctk.StringVar(value='0')
expr_var = ctk.StringVar(value='')
just_calculated = False
display_fonts = {}
key_buttons = {}

panel = ctk.CTkFrame(window, fg_color=PANEL, corner_radius=18, border_width=1, border_color=PANEL_BORDER)
panel.pack(fill='x', padx=16, pady=(16, 10))

expr_label = ctk.CTkLabel(panel, textvariable=expr_var, anchor='e', font=ctk.CTkFont(family='Segoe UI', size=13), text_color=MUTED)
expr_label.pack(fill='x', padx=16, pady=(12, 0))

result_label = ctk.CTkLabel(panel, textvariable=display_var, anchor='e', font=ctk.CTkFont(family='Segoe UI', size=40, weight='bold'), text_color=DIGIT_TEXT)
result_label.pack(fill='x', padx=16, pady=(2, 14))

keypad = ctk.CTkFrame(window, fg_color='transparent')
keypad.pack(fill='both', expand=True, padx=12, pady=(4, 6))
keypad.grid_columnconfigure((0, 1, 2, 3), weight=1, uniform='col')
keypad.grid_rowconfigure((0, 1, 2, 3, 4), weight=1, uniform='row')

def get_last_number(text):
    for op in '+-*/':
        text = text.replace(op, ' ')
    parts = text.split()
    return parts[-1] if parts else ''

def set_display(text):
    display_var.set(text)
    n = len(text)
    size = 40 if n <= 10 else 32 if n <= 16 else 26 if n <= 22 else 20
    if size not in display_fonts:
        display_fonts[size] = ctk.CTkFont(family='Segoe UI', size=size, weight='bold')
    result_label.configure(font=display_fonts[size], text_color=DANGER_TEXT if text == 'Ошибка' else DIGIT_TEXT)

def press(ch):
    global just_calculated
    current = display_var.get()
    if current == 'Ошибка':
        current = '0'
        expr_var.set('')
    if just_calculated:
        just_calculated = False
        expr_var.set('')
        if ch not in '+-*/':
            current = '0'
    if len(current) >= 26:
        return
    if ch in '+-*/':
        if current == '0' and ch == '-':
            set_display('-')
            return
        if current in ('', '-'):
            return
        if current[-1] in '+-*/':
            current = current[:-1]
        set_display(current + ch)
        return
    last = get_last_number(current)
    if ch == '.':
        if '.' in last:
            return
        if last == '':
            ch = '0.'
    elif ch.isdigit() and last == '0':
        current = current[:-1]
    set_display(current + ch)

def calculate():
    global just_calculated
    expr = display_var.get().rstrip('+-*/')
    if expr in ('', '-', 'Ошибка'):
        return
    try:
        result = eval(expr)
        if isinstance(result, float):
            result = round(result, 10)
            if result.is_integer():
                result = int(result)
        expr_var.set(expr + ' =')
        set_display(str(result))
        just_calculated = True
        result_label.configure(text_color=EQ)
        window.after(200, lambda: set_display(display_var.get()))
    except Exception:
        expr_var.set('')
        set_display('Ошибка')

def clear_display():
    global just_calculated
    just_calculated = False
    expr_var.set('')
    set_display('0')

def backspace():
    global just_calculated
    just_calculated = False
    expr_var.set('')
    text = display_var.get()
    if text == 'Ошибка':
        clear_display()
        return
    text = text[:-1]
    set_display(text if text not in ('', '-') else '0')

def activate(symbol):
    if symbol in key_buttons:
        btn, base, hover = key_buttons[symbol]
        btn.configure(fg_color=hover)
        window.after(120, lambda b=btn, c=base: b.configure(fg_color=c))
    if symbol == 'C':
        clear_display()
    elif symbol == '←':
        backspace()
    elif symbol == '=':
        calculate()
    else:
        press(symbol)

buttons = [
    [('C', 'clear'), ('←', 'util'), ('.', 'digit'), ('/', 'op')],
    [('7', 'digit'), ('8', 'digit'), ('9', 'digit'), ('*', 'op')],
    [('4', 'digit'), ('5', 'digit'), ('6', 'digit'), ('-', 'op')],
    [('1', 'digit'), ('2', 'digit'), ('3', 'digit'), ('+', 'op')],
    [('0', 'digit-wide'), ('=', 'eq-wide')]
]

styles = {
    'digit': (DIGIT, DIGIT_HOVER, DIGIT_TEXT, 22),
    'op': (OP, OP_HOVER, '#ffffff', 24),
    'eq': (EQ, EQ_HOVER, EQ_TEXT, 24),
    'clear': (DANGER, DANGER_HOVER, DANGER_TEXT, 18),
    'util': (DIGIT, DIGIT_HOVER, '#aab0c5', 20)
}

label_map = {'*': '×', '/': '÷', '-': '−'}

for row, line in enumerate(buttons):
    col = 0
    for symbol, kind in line:
        base_kind = kind.split('-')[0]
        span = 2 if kind.endswith('wide') else 1
        fg, hover, text_color, size = styles[base_kind]
        btn = ctk.CTkButton(keypad, text=label_map.get(symbol, symbol), fg_color=fg, hover_color=hover, text_color=text_color, corner_radius=16, font=ctk.CTkFont(family='Segoe UI', size=size, weight='bold'), command=lambda s=symbol: activate(s))
        btn.grid(row=row, column=col, columnspan=span, sticky='nsew', padx=5, pady=5)
        key_buttons[symbol] = (btn, fg, hover)
        col += span

hint = ctk.CTkLabel(window, text='Enter — посчитать   ·   Esc — сброс   ·   Backspace — стереть', font=ctk.CTkFont(family='Segoe UI', size=11), text_color='#6b7186')
hint.pack(pady=(0, 10))

def key_press(event):
    if event.keysym == 'BackSpace':
        activate('←')
    elif event.keysym in ('Return', 'KP_Enter'):
        activate('=')
    elif event.keysym == 'Escape':
        activate('C')
    elif event.char == '=':
        activate('=')
    elif event.char and event.char in 'cC':
        activate('C')
    elif event.char and event.char in '0123456789+-*/.':
        activate(event.char)
    elif event.char == ',':
        activate('.')

window.bind('<Key>', key_press)
set_display('0')
window.mainloop()
