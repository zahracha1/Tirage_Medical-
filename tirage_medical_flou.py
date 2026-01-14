import tkinter as tk
from tkinter import ttk, messagebox
import numpy as np
import skfuzzy as fuzz
from skfuzzy import control as ctrl
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

# Variables d'entrée
temperature = ctrl.Antecedent(np.arange(34, 42.1, 0.1), 'temperature')
heart_rate = ctrl.Antecedent(np.arange(40, 181, 1), 'heart_rate')
blood_pressure = ctrl.Antecedent(np.arange(70, 201, 1), 'blood_pressure')
oxygen = ctrl.Antecedent(np.arange(70, 101, 1), 'oxygen')
pain = ctrl.Antecedent(np.arange(0, 11, 1), 'pain')
age = ctrl.Antecedent(np.arange(0, 101, 1), 'age')
consciousness = ctrl.Antecedent(np.arange(0, 11, 1), 'consciousness')

# Variable de sortie
severity = ctrl.Consequent(np.arange(0, 101, 1), 'severity')

# Fonctions d'appartenance
temperature['normal'] = fuzz.trapmf(temperature.universe, [34, 34, 36.5, 37.5])
temperature['fever'] = fuzz.trapmf(temperature.universe, [36.5, 37.5, 38.5, 39.5])
temperature['high'] = fuzz.trapmf(temperature.universe, [38.5, 39.5, 42, 42])

heart_rate['low'] = fuzz.trapmf(heart_rate.universe, [40, 40, 55, 70])
heart_rate['normal'] = fuzz.trapmf(heart_rate.universe, [60, 75, 90, 110])
heart_rate['high'] = fuzz.trapmf(heart_rate.universe, [100, 120, 180, 180])

blood_pressure['low'] = fuzz.trapmf(blood_pressure.universe, [70, 70, 90, 100])
blood_pressure['normal'] = fuzz.trapmf(blood_pressure.universe, [90, 110, 130, 150])
blood_pressure['high'] = fuzz.trapmf(blood_pressure.universe, [140, 160, 200, 200])

oxygen['low'] = fuzz.trapmf(oxygen.universe, [70, 70, 85, 90])
oxygen['normal'] = fuzz.trapmf(oxygen.universe, [88, 92, 100, 100])

pain['low'] = fuzz.trapmf(pain.universe, [0, 0, 2, 4])
pain['medium'] = fuzz.trimf(pain.universe, [3, 5, 7])
pain['high'] = fuzz.trapmf(pain.universe, [6, 8, 10, 10])

age['young'] = fuzz.trapmf(age.universe, [0, 0, 18, 30])
age['adult'] = fuzz.trapmf(age.universe, [25, 35, 55, 65])
age['old'] = fuzz.trapmf(age.universe, [60, 70, 100, 100])

consciousness['low'] = fuzz.trapmf(consciousness.universe, [0, 0, 3, 5])
consciousness['normal'] = fuzz.trapmf(consciousness.universe, [4, 6, 10, 10])

severity['low'] = fuzz.trapmf(severity.universe, [0, 0, 20, 40])
severity['medium'] = fuzz.trapmf(severity.universe, [30, 45, 55, 70])
severity['high'] = fuzz.trapmf(severity.universe, [60, 75, 85, 95])
severity['critical'] = fuzz.trapmf(severity.universe, [85, 95, 100, 100])

# 2. BASE DE RÈGLES

rules = [
    ctrl.Rule(temperature['high'] & oxygen['low'], severity['critical']),
    ctrl.Rule(consciousness['low'], severity['critical']),
    ctrl.Rule(blood_pressure['low'] & heart_rate['high'], severity['critical']),
    ctrl.Rule(age['old'] & oxygen['low'], severity['critical']),
    ctrl.Rule(temperature['high'] & pain['high'], severity['critical']),

    ctrl.Rule(pain['high'] & heart_rate['high'], severity['high']),
    ctrl.Rule(blood_pressure['low'] & age['old'], severity['high']),
    ctrl.Rule(temperature['fever'] & oxygen['low'], severity['high']),
    ctrl.Rule(age['old'] & temperature['fever'], severity['high']),
    ctrl.Rule(heart_rate['high'] & blood_pressure['high'], severity['high']),

    ctrl.Rule(temperature['fever'] & pain['medium'], severity['medium']),
    ctrl.Rule(heart_rate['low'], severity['medium']),
    ctrl.Rule(blood_pressure['high'], severity['medium']),
    ctrl.Rule(age['adult'] & pain['medium'], severity['medium']),
    ctrl.Rule(oxygen['normal'] & pain['medium'], severity['medium']),

    ctrl.Rule(temperature['normal'] & oxygen['normal'], severity['low']),
    ctrl.Rule(pain['low'] & heart_rate['normal'], severity['low']),
    ctrl.Rule(age['young'] & pain['low'], severity['low']),
    ctrl.Rule(blood_pressure['normal'], severity['low']),
    ctrl.Rule(consciousness['normal'] & oxygen['normal'], severity['low'])
]

triage_system = ctrl.ControlSystem(rules)
triage = ctrl.ControlSystemSimulation(triage_system)

# 3. INTERFACE TKINTER 

def calculer():
    try:
        validation_data = [
            ("Température", temp_var, 34, 42),
            ("Fréquence cardiaque", hr_var, 40, 180),
            ("Pression artérielle", bp_var, 70, 200),
            ("Saturation O₂", ox_var, 70, 100),
            ("Douleur", pain_var, 0, 10),
            ("Âge", age_var, 0, 100),
            ("Conscience", cons_var, 0, 10)
        ]
        
        for name, var, min_val, max_val in validation_data:
            val = var.get()
            if not (min_val <= val <= max_val):
                messagebox.showwarning("Valeur hors limites", 
                    f"{name} doit être entre {min_val} et {max_val}")
                return

        # Calcul
        triage.input['temperature'] = temp_var.get()
        triage.input['heart_rate'] = hr_var.get()
        triage.input['blood_pressure'] = bp_var.get()
        triage.input['oxygen'] = ox_var.get()
        triage.input['pain'] = pain_var.get()
        triage.input['age'] = age_var.get()
        triage.input['consciousness'] = cons_var.get()

        triage.compute()
        result = round(triage.output['severity'], 2)

        # Détermination du niveau et couleur
        if result < 25:
            niveau = "FAIBLE"
            color = "#4CAF50"  # Vert
        elif result < 50:
            niveau = "MODÉRÉE"
            color = "#FFC107"  # Orange
        elif result < 75:
            niveau = "ÉLEVÉE"
            color = "#FF9800"  # Orange foncé
        else:
            niveau = "CRITIQUE"
            color = "#F44336"  # Rouge

        # Affichage du résultat
        result_label.config(
            text=f"SCORE DE GRAVITÉ\n{result:.1f} / 100",
            foreground=color,  
            font=("Arial", 20, "bold")
        )
        
        level_label.config(
            text=f"NIVEAU : {niveau}",
            foreground=color,  
            font=("Arial", 14, "bold")
        )
        
        # Mise à jour de la barre de progression
        progress_bar['value'] = result
        
        # Configuration du style de la barre
        style.configure(f"Severity.Horizontal.TProgressbar", 
                       troughcolor='#f0f0f0',
                       background=color,
                       bordercolor='#ccc',
                       lightcolor=color,
                       darkcolor=color)

        # Affichage du graphique
        severity.view(sim=triage)
        plt.title(f"Gravité: {result:.1f} - Niveau: {niveau}")
        plt.tight_layout()
        plt.show()

    except Exception as e:
        messagebox.showerror("Erreur", str(e))

def reset_form():
    """Réinitialiser tous les champs"""
    temp_var.set(36.5)
    hr_var.set(75)
    bp_var.set(120)
    ox_var.set(98)
    pain_var.set(0)
    age_var.set(30)
    cons_var.set(10)
    
    result_label.config(text="", foreground="black")
    level_label.config(text="", foreground="black")
    progress_bar['value'] = 0

# Fenêtre principale
root = tk.Tk()
root.title("Système de Triage Médical - Analyse Floue")
root.geometry("750x700")
root.configure(bg='#f5f5f5')

# Style
style = ttk.Style()
style.theme_use('clam')

# Configuration des styles
style.configure('Title.TLabel', font=('Arial', 16, 'bold'), background='#f5f5f5')
style.configure('Header.TLabel', font=('Arial', 11, 'bold'), background='#f5f5f5')
style.configure('Input.TEntry', padding=5)

# Création du style pour la barre de progression AVANT son utilisation
style.configure("Severity.Horizontal.TProgressbar", 
               troughcolor='#f0f0f0',
               background='#4CAF50',
               bordercolor='#ccc',
               lightcolor='#4CAF50',
               darkcolor='#4CAF50')

# Cadre principal
main_frame = ttk.Frame(root, padding="20")
main_frame.pack(fill=tk.BOTH, expand=True)

# Titre
title_label = ttk.Label(main_frame, text="📋 SYSTÈME DE TRIAGE MÉDICAL", 
                        style='Title.TLabel')
title_label.pack(pady=(0, 20))

# Cadre pour les paramètres d'entrée
input_frame = ttk.LabelFrame(main_frame, text="PARAMÈTRES DU PATIENT", padding="15")
input_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 20))

# Variables Tkinter avec valeurs par défaut
temp_var = tk.DoubleVar(value=36.5)
hr_var = tk.DoubleVar(value=75)
bp_var = tk.DoubleVar(value=120)
ox_var = tk.DoubleVar(value=98)
pain_var = tk.DoubleVar(value=0)
age_var = tk.DoubleVar(value=30)
cons_var = tk.DoubleVar(value=10)

# Configuration des champs avec descriptions
fields = [
    ("🌡 Température (°C)", temp_var, "34.0 - 42.0", "°C"),
    ("❤️ Fréquence cardiaque (bpm)", hr_var, "40 - 180", "bpm"),
    ("💓 Pression artérielle (mmHg)", bp_var, "70 - 200", "mmHg"),
    ("🫁 Saturation O₂ (%)", ox_var, "70 - 100", "%"),
    ("😣 Douleur (échelle 0-10)", pain_var, "0 - 10", ""),
    ("👤 Âge", age_var, "0 - 100", "ans"),
    ("🧠 Niveau de conscience (0-10)", cons_var, "0 - 10", ""),
]

# Création des champs
for i, (label, var, range_text, unit) in enumerate(fields):
    row_frame = ttk.Frame(input_frame)
    row_frame.grid(row=i, column=0, columnspan=3, sticky="ew", pady=5)
    
    ttk.Label(row_frame, text=label, width=30, anchor="w").pack(side=tk.LEFT, padx=(0, 10))
    
    entry = ttk.Entry(row_frame, textvariable=var, width=10)
    entry.pack(side=tk.LEFT)
    
    ttk.Label(row_frame, text=unit, width=5).pack(side=tk.LEFT, padx=(5, 10))
    
    ttk.Label(row_frame, text=f"Plage: {range_text}", foreground="gray").pack(side=tk.LEFT)

# Cadre pour les boutons
button_frame = ttk.Frame(main_frame)
button_frame.pack(pady=10)

ttk.Button(button_frame, text="📊 CALCULER LA GRAVITÉ", 
           command=calculer, width=25).pack(side=tk.LEFT, padx=5)

ttk.Button(button_frame, text="🔄 RÉINITIALISER", 
           command=reset_form, width=20).pack(side=tk.LEFT, padx=5)

# Cadre pour les résultats
result_frame = ttk.LabelFrame(main_frame, text="RÉSULTAT DU TRIAGE", padding="20")
result_frame.pack(fill=tk.BOTH, expand=True, pady=(10, 0))
# Barre de progression
progress_bar = ttk.Progressbar(result_frame, 
                               orient="horizontal", 
                               length=400, 
                               mode="determinate",
                               maximum=100,
                               style="Severity.Horizontal.TProgressbar")
progress_bar.pack(pady=(0, 20))

# Labels pour les résultats - utilisation de tk.Label au lieu de ttk.Label
result_label = tk.Label(result_frame, text="", 
                       font=("Arial", 20, "bold"),
                       bg='#f5f5f5')
result_label.pack()

level_label = tk.Label(result_frame, text="", 
                      font=("Arial", 14, "bold"),
                      bg='#f5f5f5')
level_label.pack(pady=(5, 0))

# Légende
legend_frame = ttk.Frame(result_frame)
legend_frame.pack(pady=20)

legend_items = [
    ("Faible (0-25)", "#4CAF50"),
    ("Modérée (25-50)", "#FFC107"),
    ("Élevée (50-75)", "#FF9800"),
    ("Critique (75-100)", "#F44336")
]

for text, color in legend_items:
    frame = ttk.Frame(legend_frame)
    frame.pack(side=tk.LEFT, padx=10)
    
    canvas = tk.Canvas(frame, width=20, height=20, bg=color, highlightthickness=0)
    canvas.pack(side=tk.LEFT, padx=(0, 5))
    
    ttk.Label(frame, text=text).pack(side=tk.LEFT)

# Information sur les plages normales
info_frame = ttk.Frame(main_frame)
info_frame.pack(fill=tk.X, pady=(15, 0))

info_text = """📌 Plages de référence normales:
• Température: 36.5-37.5°C  • Fréquence cardiaque: 60-100 bpm  • Pression artérielle: 90-120/60-80 mmHg
• Saturation O₂: 95-100%  • Douleur: 0-3 (échelle 0-10)  • Conscience: 8-10 (échelle 0-10)"""
ttk.Label(info_frame, text=info_text, foreground="gray", 
          font=("Arial", 9), wraplength=700, justify=tk.LEFT,
          background='#f5f5f5').pack()

root.mainloop()

