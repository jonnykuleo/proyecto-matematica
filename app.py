from flask import Flask, render_template, request
import string
import random
import math




app = Flask(__name__, static_folder='static')

# --- LÓGICA DE TIEMPO DE HACKEO ---
def estimar_tiempo_crackeo(password):
    # 1. Calcular el tamaño del "pool" de caracteres usados
    pool_size = 0
    if any(c.islower() for c in password): pool_size += 26
    if any(c.isupper() for c in password): pool_size += 26
    if any(c.isdigit() for c in password): pool_size += 10
    if any(c in string.punctuation for c in password): pool_size += 32
    
    if pool_size == 0: pool_size = 1 # Evitar errores con vacíos
    
    # 2. Combinaciones posibles = pool ^ longitud
    # Usamos logs para evitar números gigantes que rompan Python
    longitud = len(password)
    try:
        combinaciones = pool_size ** longitud
    except OverflowError:
        combinaciones = float('inf')

    # 3. Velocidad de ataque (Supongamos una PC Hacker potente: 10 mil millones/seg)
    velocidad_ataque = 10_000_000_000 
    segundos = combinaciones / velocidad_ataque

    # 4. Convertir a humano
    if segundos < 1: return "Instantáneo"
    if segundos < 60: return f"{int(segundos)} segundos"
    if segundos < 3600: return f"{int(segundos/60)} minutos"
    if segundos < 86400: return f"{int(segundos/3600)} horas"
    if segundos < 31536000: return f"{int(segundos/86400)} días"
    if segundos < 31536000 * 100: return f"{int(segundos/31536000)} años"
    if segundos < 31536000 * 1000000: return f"{int(segundos/31536000)} siglos"
    return "Eternidades (Imposible)"

# --- LÓGICA DE ANÁLISIS BÁSICO ---
def analizar_seguridad(password):
    longitud = len(password)
    mayusculas = sum(1 for c in password if c.isupper())
    minusculas = sum(1 for c in password if c.islower())
    numeros = sum(1 for c in password if c.isdigit())
    simbolos = sum(1 for c in password if c in string.punctuation)
    
    score = 0
    if longitud >= 8: score += 15
    if longitud >= 12: score += 15
    if longitud >= 16: score += 10
    if mayusculas: score += 15
    if minusculas: score += 15
    if numeros: score += 15
    if simbolos: score += 15
    
    tips = []
    if longitud < 12: tips.append(f"Aumenta la longitud (faltan {12-longitud} caracteres).")
    if not mayusculas: tips.append("Añade letras MAYÚSCULAS.")
    if not minusculas: tips.append("Añade letras minúsculas.")
    if not numeros: tips.append("Añade números.")
    if not simbolos: tips.append("Añade símbolos especiales (!, @, #, $).")

    nivel = "Débil"
    clase_color = "danger"
    if score > 50: 
        nivel = "Media"
        clase_color = "warning"
    if score > 80: 
        nivel = "Fuerte"
        clase_color = "success"
    if score == 100:
        nivel = "¡Impenetrable!"

    # Calculamos el tiempo aquí
    tiempo_estimado = estimar_tiempo_crackeo(password)

    return {
        "score": min(score, 100),
        "tips": tips,
        "nivel": nivel,
        "clase_color": clase_color,
        "tiempo": tiempo_estimado # Enviamos el tiempo al HTML
    }

# --- LÓGICA AVANZADA ---
def generar_opciones_avanzadas(password):
    opciones = {}
    if any(c.isalpha() for c in password):
        leet = password.replace('a', '@').replace('e', '3').replace('i', '1').replace('o', '0').replace('s', '$')
        leet = leet[0].upper() + leet[1:]
        if not any(c in string.punctuation for c in leet): leet += "!"
        if leet.lower() != password.lower(): opciones["Fácil de Recordar"] = leet

    if len(password) >= 4:
         medio = len(password) // 2
         insercion = password[:medio] + "X#9" + password[medio:]
         opciones["Versión Reforzada"] = insercion

    chars = string.ascii_letters + string.digits + "!@#$%^&*"
    nueva = ''.join(random.choice(chars) for i in range(18))
    opciones["Máxima Seguridad"] = nueva

    return dict(list(opciones.items())[:3])

# --- RUTAS ---
@app.route('/', methods=['GET', 'POST'])
def index():
    resultado = None
    avanzadas = None
    password_ingresada = ""
    error = None 
    
    if request.method == 'POST':
        password_ingresada = request.form.get('password', '')
        
        if len(password_ingresada) > 50:
            error = "¡Oye tranquilo viejo! ✋ La contraseña es muy larga (máx 50 caracteres)."
            password_ingresada = password_ingresada[:50]
        elif not password_ingresada.strip():
             pass 
        else:
            resultado = analizar_seguridad(password_ingresada)
            if resultado['score'] < 100:
                avanzadas = generar_opciones_avanzadas(password_ingresada)
            
    return render_template('index.html', resultado=resultado, 
                           avanzadas=avanzadas, password=password_ingresada, 
                           error=error)

if __name__ == '__main__':
    app.run(debug=True)
    
