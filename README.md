# Sistema Experto Basado en Reglas de Producción para la Determinación del Régimen Tributario Boliviano

**Asignatura:** Inteligencia Artificial (SIS-325)  
**Carrera:** Ingeniería de Sistemas  
**Universidad:** Universidad Tecnológica Boliviana (UTB)  
**Semestre:** Sexto Semestre — Gestión 2/2026  
**Docente:** Ing. Daniel Aurelio Choque Chura  
**Autor:** Alex Samuel Arias Guzman  
**Repositorio:** https://github.com/Alexsap333/proyecto-ia-tributario

---

## Descripción

Este proyecto implementa un **Sistema Experto basado en reglas de producción (IF-THEN)** en Python puro, con **interfaz de línea de comandos (CLI)**, para asistir a contribuyentes bolivianos en la **determinación de su régimen tributario** ante el Servicio de Impuestos Nacionales (SIN).

El sistema cubre los siguientes regímenes:

| Régimen | Descripción |
|---------|-------------|
| **RTS** | Régimen Tributario Simplificado (comerciantes, artesanos, vivanderos) |
| **STI** | Sistema Tributario Integrado (transportistas urbanos/interprovinciales) |
| **SIETE-RG** | Régimen para Emprendedores (profesionales y servicios) |
| **RG** | Régimen General (contribuyentes que no califican a regímenes especiales) |
| **RAU** | Régimen Agropecuario Unificado (informativo) |

El motor de inferencia utiliza **encadenamiento hacia adelante (forward chaining)** con resolución de conflictos por **prioridad, especificidad y orden lexicográfico**, e incluye un **rastro de ejecución (trace)** auditable.

---

##  Características principales

-  **22 reglas de producción IF-THEN** con prioridades y hechos inferidos.
-  **Forward chaining** con resolución de conflictos jerárquica.
-  **CLI robusta** con entrevista guiada dinámica y comandos directos.
-  **Base de casos técnicos** (8 casos) organizados por régimen.
-  **Glosario tributario** con 15 términos clave.
-  **Trazabilidad completa** (trace) de cada inferencia.
-  **Manejo de errores** en entradas del usuario (sin excepciones no controladas).
-  **Sin dependencias externas**: solo Python 3.8+ estándar.

---

## Requisitos

- **Python 3.8 o superior**
- No requiere librerías externas (solo módulos estándar: `sys`, `unicodedata`).

---

## Instalación y Ejecución

```bash
# 1. Clonar el repositorio
git clone https://github.com/Alexsap333/proyecto-ia-tributario.git
cd proyecto-ia-tributario

# 2. Ejecutar el programa
python agente_tributario.py
# (En Windows, si python falla, usar: py agente_tributario.py)
