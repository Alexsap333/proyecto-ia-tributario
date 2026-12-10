# -*- coding: utf-8 -*-
"""
Sistema Experto para Determinar el Régimen Tributario Boliviano.
Uso en cmd:   python agente_tributario.py

Comandos principales:
  diagnosticar              -> entrevista guiada paso a paso con motor de inferencia
  casos                     -> lista los casos por régimen (rts, sti, siete, rg, general)
  rts / sti / siete / rg / general -> filtra casos por régimen
  caso N                    -> muestra el caso número N completo
  glosario [termino]        -> consulta términos tributarios
  ayuda                     -> muestra todos los comandos
  salir                     -> finaliza el programa
"""

import sys
import unicodedata

# ---------------------------------------------------------------------------
# 1. BASE DE CONOCIMIENTO DE CASOS (PARA CONSULTA RÁPIDA Y GLOSARIO)
# ---------------------------------------------------------------------------
KB = [
    {
        "id": "rts_comerciante",
        "c": "rts",
        "t": "RTS - Comerciante minorista",
        "k": ["rts", "comerciante", "minorista", "tienda", "mercado", "ventas", "184000"],
        "a": "## Requisitos\n- Actividad: comercio minorista (tienda, mercado, puesto).\n- Ingresos anuales ≤ Bs 184.000.\n- Precio unitario de venta ≤ Bs 480.\n- No vender electrodomésticos ni productos de alto valor.\n- Capital ≤ Bs 60.000.\n## Obligaciones\n- Inscripción en el RTS del SIN.\n- Pago mensual según categoría.\n- Emitir factura simplificada.\n## Exclusión\n- Si vende electrodomésticos o supera ingresos, pasa a Régimen General."
    },
    {
        "id": "rts_artesano",
        "c": "rts",
        "t": "RTS - Artesano",
        "k": ["rts", "artesano", "artesania", "manufactura", "manual", "184000"],
        "a": "## Requisitos\n- Actividad: artesanía o manufactura manual.\n- Ingresos anuales ≤ Bs 184.000.\n- Precio unitario ≤ Bs 640.\n- Capital ≤ Bs 60.000.\n## Obligaciones\n- Inscripción en el RTS.\n- Pago mensual según categoría.\n- Factura simplificada.\n## Exclusión\n- Si supera ingresos o produce a escala industrial, pasa a Régimen General."
    },
    {
        "id": "rts_vivandero",
        "c": "rts",
        "t": "RTS - Vivandero",
        "k": ["rts", "vivandero", "comida", "puesto", "mercado", "184000"],
        "a": "## Requisitos\n- Actividad: venta de comida y bebidas en puesto fijo.\n- Ingresos anuales ≤ Bs 184.000.\n- Precio unitario ≤ Bs 148.\n- Capital ≤ Bs 60.000.\n## Obligaciones\n- Inscripción en el RTS.\n- Pago mensual según categoría.\n- Factura simplificada."
    },
    {
        "id": "sti_transporte",
        "c": "sti",
        "t": "STI - Transportista urbano/interprovincial",
        "k": ["sti", "transporte", "taxi", "minibus", "camion", "vehiculos", "urbano", "interprovincial"],
        "a": "## Requisitos\n- Actividad: transporte urbano o interprovincial.\n- Hasta 2 vehículos.\n- No realizar transporte interdepartamental, nacional o internacional.\n## Obligaciones\n- Inscripción en el STI.\n- Pago mensual según categoría de vehículo.\n- Factura simplificada.\n## Exclusión\n- Más de 2 vehículos o transporte nacional -> Régimen General."
    },
    {
        "id": "siete_profesional",
        "c": "siete",
        "t": "SIETE-RG - Profesional independiente",
        "k": ["siete", "rg", "profesional", "independiente", "consultor", "medico", "abogado", "250000"],
        "a": "## Requisitos\n- Actividad: profesional independiente o emprendimiento.\n- Ingresos anuales ≤ Bs 250.000.\n- Máximo 2 unidades económicas.\n## Obligaciones\n- Inscripción en el SIETE-RG.\n- Pago mensual simplificado.\n- Facturación electrónica.\n## Exclusión\n- Si supera ingresos o unidades, pasa a Régimen General."
    },
    {
        "id": "siete_servicios",
        "c": "siete",
        "t": "SIETE-RG - Emprendimiento de servicios",
        "k": ["siete", "servicios", "emprendimiento", "250000", "unidades"],
        "a": "## Requisitos\n- Actividad: servicios o manufactura ligera.\n- Ingresos anuales ≤ Bs 250.000.\n- Máximo 2 unidades económicas.\n## Obligaciones\n- Inscripción en el SIETE-RG.\n- Pago mensual simplificado.\n- Facturación electrónica."
    },
    {
        "id": "rg_general",
        "c": "rg",
        "t": "Régimen General (RG)",
        "k": ["rg", "general", "regimen general", "iva", "iue", "it", "grandes contribuyentes"],
        "a": "## Aplica cuando\n- No cumple requisitos de RTS, STI ni SIETE-RG.\n- Ingresos superan los límites de regímenes simplificados.\n- Es una sociedad anónima, SRL o gran empresa.\n## Obligaciones\n- IVA (13%).\n- IUE (25%).\n- IT (3%).\n- Facturación electrónica.\n- Declaraciones juradas mensuales y anuales."
    },
    {
        "id": "rau_agropecuario",
        "c": "general",
        "t": "RAU - Régimen Agropecuario Unificado",
        "k": ["rau", "agropecuario", "agricola", "ganadero", "tierra", "hectareas"],
        "a": "## Requisitos\n- Actividad: agrícola o ganadera.\n- Superficie de terreno según tabla del SIN.\n- No procesar industrialmente la producción.\n## Obligaciones\n- Inscripción en el RAU.\n- Pago anual según superficie.\n## Nota\n- Este sistema experto no cubre RAU; consulte con el SIN."
    }
]

CATEGORIAS = [
    ("rts", "RTS  (Régimen Tributario Simplificado)"),
    ("sti", "STI  (Sistema Tributario Integrado - Transporte)"),
    ("siete", "SIETE-RG  (Régimen para Emprendedores)"),
    ("rg", "RG  (Régimen General)"),
    ("general", "GENERAL  (Otros regímenes y consultas)"),
]
_ORDEN = [c for c, _ in CATEGORIAS]
KB.sort(key=lambda e: _ORDEN.index(e["c"]))
for _i, _e in enumerate(KB, 1):
    _e["n"] = _i

GLOSARIO = {
    "rts": "Régimen Tributario Simplificado: régimen especial para comerciantes minoristas, artesanos y vivanderos con límites de ingresos y capital.",
    "sti": "Sistema Tributario Integrado: régimen especial para transportistas urbanos e interprovinciales con hasta 2 vehículos.",
    "siete-rg": "Régimen para Emprendedores: régimen simplificado para profesionales y emprendimientos con ingresos ≤ Bs 250.000.",
    "rg": "Régimen General: régimen aplicable a contribuyentes que no califican a regímenes especiales; paga IVA, IUE e IT.",
    "rau": "Régimen Agropecuario Unificado: régimen especial para actividades agrícolas y ganaderas.",
    "nit": "Número de Identificación Tributaria: identificación única del contribuyente ante el SIN.",
    "iva": "Impuesto al Valor Agregado: 13% sobre ventas de bienes y servicios.",
    "iue": "Impuesto sobre las Utilidades de las Empresas: 25% sobre utilidades netas.",
    "it": "Impuesto a las Transacciones: 3% sobre transacciones gravadas.",
    "factura": "Documento fiscal que respalda la venta o prestación de servicios.",
    "siat": "Sistema Integrado de Administración Tributaria: plataforma del SIN para declaraciones y pagos.",
    "sin": "Servicio de Impuestos Nacionales: entidad recaudadora de impuestos en Bolivia.",
    "categoria": "Nivel de pago mensual asignado al contribuyente dentro de un régimen simplificado.",
    "unidad economica": "Establecimiento o punto de venta registrado por el contribuyente.",
    "capital": "Monto total de bienes y recursos destinados a la actividad económica."
}

# ---------------------------------------------------------------------------
# 2. BASE DE CONOCIMIENTO DE REGLAS DE PRODUCCIÓN (REGLAS IF-THEN)
# ---------------------------------------------------------------------------
REGLAS = [
    {
        "id": "R01",
        "prioridad": 95,
        "condiciones": [("actividad", "==", "comerciante"), ("ingresos", "<=", 184000), ("vende_electro", "==", "no")],
        "hechos_inferidos": {"regimen": "RTS", "requiere_inscripcion": True},
        "diagnostico": {
            "regimen": "RTS",
            "titulo": "Régimen Tributario Simplificado (RTS) - Comerciante minorista",
            "accion": "Inscribirse en el RTS del SIN, pagar categoría mensual y emitir factura simplificada.",
            "verificacion": "Verificar que el precio unitario no supere Bs 480 y el capital no exceda Bs 60.000."
        }
    },
    {
        "id": "R02",
        "prioridad": 94,
        "condiciones": [("actividad", "==", "artesano"), ("ingresos", "<=", 184000)],
        "hechos_inferidos": {"regimen": "RTS", "requiere_inscripcion": True},
        "diagnostico": {
            "regimen": "RTS",
            "titulo": "Régimen Tributario Simplificado (RTS) - Artesano",
            "accion": "Inscribirse en el RTS, pagar categoría mensual y emitir factura simplificada.",
            "verificacion": "Verificar que el precio unitario no supere Bs 640 y el capital no exceda Bs 60.000."
        }
    },
    {
        "id": "R03",
        "prioridad": 93,
        "condiciones": [("actividad", "==", "vivandero"), ("ingresos", "<=", 184000)],
        "hechos_inferidos": {"regimen": "RTS", "requiere_inscripcion": True},
        "diagnostico": {
            "regimen": "RTS",
            "titulo": "Régimen Tributario Simplificado (RTS) - Vivandero",
            "accion": "Inscribirse en el RTS, pagar categoría mensual y emitir factura simplificada.",
            "verificacion": "Verificar que el precio unitario no supere Bs 148 y el capital no exceda Bs 60.000."
        }
    },
    {
        "id": "R04",
        "prioridad": 92,
        "condiciones": [("actividad", "==", "comerciante"), ("vende_electro", "==", "si")],
        "hechos_inferidos": {"regimen": "RG", "requiere_inscripcion": True},
        "diagnostico": {
            "regimen": "RG",
            "titulo": "Régimen General (RG) - Comerciante de electrodomésticos",
            "accion": "Inscribirse en el Régimen General, declarar IVA, IUE e IT, y emitir factura electrónica.",
            "verificacion": "La venta de electrodomésticos excluye del RTS según normativa del SIN."
        }
    },
    {
        "id": "R05",
        "prioridad": 91,
        "condiciones": [("actividad", "==", "comerciante"), ("ingresos", ">", 184000)],
        "hechos_inferidos": {"regimen": "RG", "requiere_inscripcion": True},
        "diagnostico": {
            "regimen": "RG",
            "titulo": "Régimen General (RG) - Comerciante con ingresos superiores al límite",
            "accion": "Inscribirse en el Régimen General y cumplir obligaciones de IVA, IUE e IT.",
            "verificacion": "Los ingresos superan el límite de Bs 184.000 del RTS."
        }
    },
    {
        "id": "R06",
        "prioridad": 90,
        "condiciones": [("actividad", "==", "transporte"), ("num_vehiculos", ">=", 1), ("num_vehiculos", "<=", 2), ("transporte_nacional", "==", "no")],
        "hechos_inferidos": {"regimen": "STI", "requiere_inscripcion": True},
        "diagnostico": {
            "regimen": "STI",
            "titulo": "Sistema Tributario Integrado (STI) - Transportista",
            "accion": "Inscribirse en el STI, pagar categoría mensual según vehículo y emitir factura simplificada.",
            "verificacion": "Verificar que el transporte sea urbano o interprovincial y no supere 2 vehículos."
        }
    },
    {
        "id": "R07",
        "prioridad": 89,
        "condiciones": [("actividad", "==", "transporte"), ("num_vehiculos", ">", 2)],
        "hechos_inferidos": {"regimen": "RG", "requiere_inscripcion": True},
        "diagnostico": {
            "regimen": "RG",
            "titulo": "Régimen General (RG) - Transportista con más de 2 vehículos",
            "accion": "Inscribirse en el Régimen General y cumplir obligaciones de IVA, IUE e IT.",
            "verificacion": "El STI solo aplica hasta 2 vehículos."
        }
    },
    {
        "id": "R08",
        "prioridad": 88,
        "condiciones": [("actividad", "==", "transporte"), ("transporte_nacional", "==", "si")],
        "hechos_inferidos": {"regimen": "RG", "requiere_inscripcion": True},
        "diagnostico": {
            "regimen": "RG",
            "titulo": "Régimen General (RG) - Transporte nacional o internacional",
            "accion": "Inscribirse en el Régimen General y cumplir obligaciones tributarias.",
            "verificacion": "El STI no cubre transporte interdepartamental, nacional ni internacional."
        }
    },
    {
        "id": "R09",
        "prioridad": 87,
        "condiciones": [("actividad", "==", "profesional"), ("ingresos", "<=", 250000)],
        "hechos_inferidos": {"regimen": "SIETE-RG", "requiere_inscripcion": True},
        "diagnostico": {
            "regimen": "SIETE-RG",
            "titulo": "SIETE-RG - Profesional independiente",
            "accion": "Inscribirse en el SIETE-RG, pagar cuota mensual simplificada y emitir factura electrónica.",
            "verificacion": "Verificar ingresos ≤ Bs 250.000 y máximo 2 unidades económicas."
        }
    },
    {
        "id": "R10",
        "prioridad": 86,
        "condiciones": [("actividad", "==", "servicios"), ("ingresos", "<=", 250000)],
        "hechos_inferidos": {"regimen": "SIETE-RG", "requiere_inscripcion": True},
        "diagnostico": {
            "regimen": "SIETE-RG",
            "titulo": "SIETE-RG - Emprendimiento de servicios",
            "accion": "Inscribirse en el SIETE-RG, pagar cuota mensual y emitir factura electrónica.",
            "verificacion": "Verificar ingresos ≤ Bs 250.000 y máximo 2 unidades económicas."
        }
    },
    {
        "id": "R11",
        "prioridad": 85,
        "condiciones": [("actividad", "==", "profesional"), ("ingresos", ">", 250000)],
        "hechos_inferidos": {"regimen": "RG", "requiere_inscripcion": True},
        "diagnostico": {
            "regimen": "RG",
            "titulo": "Régimen General (RG) - Profesional con ingresos superiores a Bs 250.000",
            "accion": "Inscribirse en el Régimen General y cumplir obligaciones de IVA, IUE e IT.",
            "verificacion": "Los ingresos superan el límite del SIETE-RG."
        }
    },
    {
        "id": "R12",
        "prioridad": 84,
        "condiciones": [("actividad", "==", "servicios"), ("ingresos", ">", 250000)],
        "hechos_inferidos": {"regimen": "RG", "requiere_inscripcion": True},
        "diagnostico": {
            "regimen": "RG",
            "titulo": "Régimen General (RG) - Emprendimiento con ingresos superiores a Bs 250.000",
            "accion": "Inscribirse en el Régimen General y cumplir obligaciones tributarias.",
            "verificacion": "Los ingresos superan el límite del SIETE-RG."
        }
    },
    {
        "id": "R13",
        "prioridad": 83,
        "condiciones": [("actividad", "==", "agropecuario")],
        "hechos_inferidos": {"regimen": "RAU", "requiere_inscripcion": True},
        "diagnostico": {
            "regimen": "RAU",
            "titulo": "Régimen Agropecuario Unificado (RAU)",
            "accion": "Inscribirse en el RAU del SIN y pagar según superficie de terreno.",
            "verificacion": "Este sistema experto no calcula el RAU; consulte con el SIN."
        }
    },
    {
        "id": "R14",
        "prioridad": 82,
        "condiciones": [("actividad", "==", "comerciante"), ("ingresos", "<=", 184000), ("vende_electro", "==", "no"), ("capital", ">", 60000)],
        "hechos_inferidos": {"regimen": "RG", "requiere_inscripcion": True},
        "diagnostico": {
            "regimen": "RG",
            "titulo": "Régimen General (RG) - Comerciante con capital superior a Bs 60.000",
            "accion": "Inscribirse en el Régimen General y cumplir obligaciones tributarias.",
            "verificacion": "El capital supera el límite del RTS (Bs 60.000)."
        }
    },
    {
        "id": "R15",
        "prioridad": 81,
        "condiciones": [("actividad", "==", "artesano"), ("ingresos", "<=", 184000), ("capital", ">", 60000)],
        "hechos_inferidos": {"regimen": "RG", "requiere_inscripcion": True},
        "diagnostico": {
            "regimen": "RG",
            "titulo": "Régimen General (RG) - Artesano con capital superior a Bs 60.000",
            "accion": "Inscribirse en el Régimen General y cumplir obligaciones tributarias.",
            "verificacion": "El capital supera el límite del RTS."
        }
    },
    {
        "id": "R16",
        "prioridad": 80,
        "condiciones": [("actividad", "==", "vivandero"), ("ingresos", "<=", 184000), ("capital", ">", 60000)],
        "hechos_inferidos": {"regimen": "RG", "requiere_inscripcion": True},
        "diagnostico": {
            "regimen": "RG",
            "titulo": "Régimen General (RG) - Vivandero con capital superior a Bs 60.000",
            "accion": "Inscribirse en el Régimen General y cumplir obligaciones tributarias.",
            "verificacion": "El capital supera el límite del RTS."
        }
    },
    {
        "id": "R17",
        "prioridad": 79,
        "condiciones": [("actividad", "==", "comerciante"), ("precio_unitario", ">", 480), ("ingresos", "<=", 184000), ("vende_electro", "==", "no")],
        "hechos_inferidos": {"regimen": "RG", "requiere_inscripcion": True},
        "diagnostico": {
            "regimen": "RG",
            "titulo": "Régimen General (RG) - Comerciante con precio unitario superior a Bs 480",
            "accion": "Inscribirse en el Régimen General y cumplir obligaciones tributarias.",
            "verificacion": "El precio unitario supera el límite del RTS."
        }
    },
    {
        "id": "R18",
        "prioridad": 78,
        "condiciones": [("actividad", "==", "artesano"), ("precio_unitario", ">", 640), ("ingresos", "<=", 184000)],
        "hechos_inferidos": {"regimen": "RG", "requiere_inscripcion": True},
        "diagnostico": {
            "regimen": "RG",
            "titulo": "Régimen General (RG) - Artesano con precio unitario superior a Bs 640",
            "accion": "Inscribirse en el Régimen General y cumplir obligaciones tributarias.",
            "verificacion": "El precio unitario supera el límite del RTS."
        }
    },
    {
        "id": "R19",
        "prioridad": 77,
        "condiciones": [("actividad", "==", "vivandero"), ("precio_unitario", ">", 148), ("ingresos", "<=", 184000)],
        "hechos_inferidos": {"regimen": "RG", "requiere_inscripcion": True},
        "diagnostico": {
            "regimen": "RG",
            "titulo": "Régimen General (RG) - Vivandero con precio unitario superior a Bs 148",
            "accion": "Inscribirse en el Régimen General y cumplir obligaciones tributarias.",
            "verificacion": "El precio unitario supera el límite del RTS."
        }
    },
    {
        "id": "R20",
        "prioridad": 76,
        "condiciones": [("actividad", "==", "profesional"), ("ingresos", "<=", 250000), ("unidades_economicas", ">", 2)],
        "hechos_inferidos": {"regimen": "RG", "requiere_inscripcion": True},
        "diagnostico": {
            "regimen": "RG",
            "titulo": "Régimen General (RG) - Profesional con más de 2 unidades económicas",
            "accion": "Inscribirse en el Régimen General y cumplir obligaciones tributarias.",
            "verificacion": "El SIETE-RG solo permite hasta 2 unidades económicas."
        }
    },
    {
        "id": "R21",
        "prioridad": 75,
        "condiciones": [("actividad", "==", "servicios"), ("ingresos", "<=", 250000), ("unidades_economicas", ">", 2)],
        "hechos_inferidos": {"regimen": "RG", "requiere_inscripcion": True},
        "diagnostico": {
            "regimen": "RG",
            "titulo": "Régimen General (RG) - Emprendimiento con más de 2 unidades económicas",
            "accion": "Inscribirse en el Régimen General y cumplir obligaciones tributarias.",
            "verificacion": "El SIETE-RG solo permite hasta 2 unidades económicas."
        }
    },
    {
        "id": "R22",
        "prioridad": 70,
        "condiciones": [("actividad", "==", "otro")],
        "hechos_inferidos": {"regimen": "RG", "requiere_inscripcion": True},
        "diagnostico": {
            "regimen": "RG",
            "titulo": "Régimen General (RG) - Actividad no clasificada",
            "accion": "Consultar con el SIN para determinar el régimen aplicable.",
            "verificacion": "Realizar consulta presencial en oficinas del SIN."
        }
    }
]


# ---------------------------------------------------------------------------
# 3. MOTOR DE INFERENCIA (ENCADENAMIENTO HACIA ADELANTE + RESOLUCIÓN CONFLICTOS)
# ---------------------------------------------------------------------------
def _evaluar_condicion(hechos, cond):
    var, op, esperado = cond
    if var not in hechos:
        return False
    actual = hechos[var]
    if op == "==":
        return actual == esperado
    if op == "!=":
        return actual != esperado
    if op == "<=":
        try:
            return float(actual) <= float(esperado)
        except (ValueError, TypeError):
            return False
    if op == ">=":
        try:
            return float(actual) >= float(esperado)
        except (ValueError, TypeError):
            return False
    if op == ">":
        try:
            return float(actual) > float(esperado)
        except (ValueError, TypeError):
            return False
    if op == "<":
        try:
            return float(actual) < float(esperado)
        except (ValueError, TypeError):
            return False
    return False


def inferir(hechos_iniciales):
    """
    Encadenamiento hacia adelante con resolución de conflictos por:
    1) Prioridad de la regla (descendente)
    2) Cantidad de condiciones cumplidas (especificidad, descendente)
    3) Orden de definición (id de regla)
    """
    memoria = dict(hechos_iniciales)
    reglas_disparadas = set()
    conclusiones = []
    trace = []
    ciclo = 0

    while True:
        ciclo += 1
        candidatas = []
        for r in REGLAS:
            if r["id"] in reglas_disparadas:
                continue
            if all(_evaluar_condicion(memoria, c) for c in r["condiciones"]):
                candidatas.append(r)

        if not candidatas:
            trace.append(f"Ciclo {ciclo}: no hay más reglas activables. Fin de inferencia.")
            break

        candidatas.sort(key=lambda r: (-r["prioridad"], -len(r["condiciones"]), r["id"]))
        elegida = candidatas[0]
        reglas_disparadas.add(elegida["id"])

        nuevos_hechos = []
        for k, v in elegida.get("hechos_inferidos", {}).items():
            if memoria.get(k) != v:
                memoria[k] = v
                nuevos_hechos.append(f"{k}={v}")

        diag = elegida["diagnostico"]
        conclusiones.append({
            "regla": elegida["id"],
            "prioridad": elegida["prioridad"],
            "regimen": diag["regimen"],
            "titulo": diag["titulo"],
            "accion": diag["accion"],
            "verificacion": diag["verificacion"]
        })

        trace.append(
            f"Ciclo {ciclo} -> Dispara {elegida['id']} (prio={elegida['prioridad']}, "
            f"cond={len(elegida['condiciones'])}, candidatas={len(candidatas)}): "
            f"regimen='{diag['titulo']}'"
            + (f" | nuevos hechos: {', '.join(nuevos_hechos)}" if nuevos_hechos else "")
        )

    return {
        "hechos_finales": memoria,
        "conclusiones": conclusiones,
        "trace": trace
    }


def formatear_resultado_inferencia(resultado):
    lineas = []
    lineas.append("=== RESULTADO DEL MOTOR DE INFERENCIA (FORWARD CHAINING) ===")
    if not resultado["conclusiones"]:
        lineas.append("No se dispararon reglas específicas con los datos ingresados.")
    else:
        for idx, c in enumerate(resultado["conclusiones"], 1):
            lineas.append(f"\n[{idx}] Regla {c['regla']} (Prioridad {c['prioridad']}) | Régimen: {c['regimen']}")
            lineas.append(f"    Diagnóstico : {c['titulo']}")
            lineas.append(f"    Acción      : {c['accion']}")
            lineas.append(f"    Verificación: {c['verificacion']}")

    lineas.append("\n--- RASTRO DE EJECUCIÓN (TRACE) ---")
    for paso in resultado["trace"]:
        lineas.append("  * " + paso)

    lineas.append("\nNota: Esta es una recomendación basada en reglas. Consulte con un contador o con el SIN para oficializar.")
    return "\n".join(lineas)


# ---------------------------------------------------------------------------
# 4. FUNCIONES DE CONSULTA RÁPIDA, GLOSARIO Y CLI GUIADA
# ---------------------------------------------------------------------------
def normalizar(texto):
    texto = unicodedata.normalize("NFD", texto.lower())
    texto = "".join(c for c in texto if unicodedata.category(c) != "Mn")
    return "".join(c if c.isalnum() else " " for c in texto)


def buscar_kb(pregunta):
    n = " " + normalizar(pregunta) + " "
    puntos = []
    for e in KB:
        p = sum(len(k.split()) + 1 for k in e["k"] if normalizar(k).strip() in n)
        if p:
            puntos.append((p, e))
    puntos.sort(key=lambda x: -x[0])
    return [e for _, e in puntos[:2]]


def a_texto(md):
    salida = []
    for linea in md.split("\n"):
        if linea.startswith("## "):
            salida.append("")
            salida.append(linea[3:].upper())
            salida.append("-" * len(linea[3:]))
        else:
            salida.append(linea.replace("**", "").replace("`", ""))
    return "\n".join(salida).strip()


NOMBRE_CAT = {c: n.split("  ")[0] for c, n in CATEGORIAS}


def titulo_caso(e):
    return "=== CASO %d: %s  [%s] ===" % (e["n"], e["t"].upper(), NOMBRE_CAT[e["c"]])


def listar_casos(cat=None):
    lineas = []
    for c, nombre in CATEGORIAS:
        if cat and c != cat:
            continue
        lineas.append("")
        lineas.append(nombre)
        lineas.append("-" * len(nombre))
        for e in KB:
            if e["c"] == c:
                lineas.append("  %2d. %s" % (e["n"], e["t"]))
    lineas.append("")
    lineas.append('Escribe "caso N" para ver uno completo (ej: caso 5) o "diagnosticar" para entrevista guiada.')
    return "\n".join(lineas).strip()


def mostrar_caso(num):
    for e in KB:
        if e["n"] == num:
            return titulo_caso(e) + "\n" + a_texto(e["a"])
    return 'No existe el caso %d. Hay casos del 1 al %d. Escribe "casos" para verlos.' % (num, len(KB))


def glosario(termino=""):
    t = normalizar(termino).strip()
    if not t:
        filas = ["GLOSARIO TÉCNICO (escribe: glosario <termino>)", ""]
        for k in sorted(GLOSARIO):
            filas.append("  - " + k)
        return "\n".join(filas)
    for k, v in GLOSARIO.items():
        if t == k or t in k or k in t:
            return k.upper() + ": " + v
    return 'No tengo "%s" en el glosario. Escribe "glosario" para ver los términos.' % termino.strip()


def _preguntar_opcion(prompt, opciones_dict):
    while True:
        print(prompt)
        for clave, desc in opciones_dict.items():
            print(f"  {clave}) {desc}")
        try:
            resp = input("Selecciona una opción > ").strip().lower()
        except (EOFError, KeyboardInterrupt):
            return None
        if resp in opciones_dict:
            return resp
        print("Entrada no válida. Por favor elige una de las opciones listadas.")


def _preguntar_numero(prompt):
    while True:
        try:
            resp = input(prompt).strip()
            if resp == "":
                return None
            return float(resp)
        except ValueError:
            print("Entrada no válida. Por favor ingresa un número.")
        except (EOFError, KeyboardInterrupt):
            return None


def entrevista_guiada():
    print("\n--- DIAGNÓSTICO GUIADO DE RÉGIMEN TRIBUTARIO ---")
    act_sel = _preguntar_opcion(
        "1. ¿Cuál es su actividad principal?",
        {
            "1": "Comerciante minorista (tienda, mercado)",
            "2": "Artesano / manufactura",
            "3": "Vivandero (puesto de comida)",
            "4": "Transporte (taxi, minibús, camión)",
            "5": "Profesional independiente (consultor, médico, abogado)",
            "6": "Servicios / emprendimiento",
            "7": "Agropecuario (agrícola o ganadero)",
            "8": "Otro"
        }
    )
    if act_sel is None:
        return None

    mapa_actividad = {
        "1": "comerciante",
        "2": "artesano",
        "3": "vivandero",
        "4": "transporte",
        "5": "profesional",
        "6": "servicios",
        "7": "agropecuario",
        "8": "otro"
    }
    hechos = {"actividad": mapa_actividad[act_sel]}

    ingresos = _preguntar_numero("2. ¿Cuánto estima que serán sus ingresos brutos anuales (en Bs)? ")
    if ingresos is None:
        return None
    hechos["ingresos"] = ingresos

    if hechos["actividad"] == "comerciante":
        vende = _preguntar_opcion(
            "3. ¿Vende electrodomésticos o productos de alto valor?",
            {"1": "Sí", "2": "No"}
        )
        if vende is None:
            return None
        hechos["vende_electro"] = {"1": "si", "2": "no"}[vende]
        precio = _preguntar_numero("4. ¿Cuál es el precio unitario promedio de sus productos (en Bs)? ")
        if precio is None:
            return None
        hechos["precio_unitario"] = precio
        capital = _preguntar_numero("5. ¿Cuál es su capital estimado (en Bs)? ")
        if capital is None:
            return None
        hechos["capital"] = capital

    if hechos["actividad"] == "artesano":
        precio = _preguntar_numero("3. ¿Cuál es el precio unitario promedio de sus productos (en Bs)? ")
        if precio is None:
            return None
        hechos["precio_unitario"] = precio
        capital = _preguntar_numero("4. ¿Cuál es su capital estimado (en Bs)? ")
        if capital is None:
            return None
        hechos["capital"] = capital

    if hechos["actividad"] == "vivandero":
        precio = _preguntar_numero("3. ¿Cuál es el precio unitario promedio de sus productos (en Bs)? ")
        if precio is None:
            return None
        hechos["precio_unitario"] = precio
        capital = _preguntar_numero("4. ¿Cuál es su capital estimado (en Bs)? ")
        if capital is None:
            return None
        hechos["capital"] = capital

    if hechos["actividad"] == "transporte":
        num_veh = _preguntar_numero("3. ¿Cuántos vehículos posee para su actividad? ")
        if num_veh is None:
            return None
        hechos["num_vehiculos"] = int(num_veh)
        nac = _preguntar_opcion(
            "4. ¿Su transporte es interdepartamental, nacional o internacional?",
            {"1": "Sí", "2": "No"}
        )
        if nac is None:
            return None
        hechos["transporte_nacional"] = {"1": "si", "2": "no"}[nac]

    if hechos["actividad"] in ("profesional", "servicios"):
        unidades = _preguntar_numero("3. ¿Cuántas unidades económicas (establecimientos) posee? ")
        if unidades is None:
            return None
        hechos["unidades_economicas"] = int(unidades)

    return inferir(hechos)


def responder_base(pregunta):
    entradas = buscar_kb(pregunta)
    if not entradas:
        return (
            "No encontré coincidencia directa en la base de casos.\n"
            'Escribe "diagnosticar" para responder preguntas guiadas paso a paso, '
            'o "casos" para ver los %d casos disponibles.' % len(KB)
        )
    partes = [titulo_caso(e) + "\n" + a_texto(e["a"]) for e in entradas]
    return "\n\n".join(partes)


AYUDA = (
    "COMANDOS DISPONIBLES\n"
    "  diagnosticar                           -> entrevista guiada con motor de inferencia (%d reglas IF-THEN)\n" % len(REGLAS)
    + "  casos                                  -> lista los %d casos por régimen\n" % len(KB)
    + "  rts / sti / siete / rg / general       -> filtra casos por régimen\n"
    + "  caso N                                 -> muestra el caso número N completo\n"
    + "  glosario [termino]                     -> consulta términos tributarios\n"
    + "  ayuda                                  -> muestra esta ayuda\n"
    + "  salir                                  -> termina el programa\n"
    "También puedes escribir un término (ej: \"rts\", \"sti\", \"iva\")."
)


def _es_numero(texto):
    return texto.isascii() and texto.isdigit() and len(texto) <= 6


def comando(pregunta):
    p = normalizar(pregunta).split()
    if not p:
        return None
    if p[0] in ("ayuda", "menu", "help"):
        return AYUDA
    if p == ["casos"] or p == ["lista"]:
        return listar_casos()
    cats = {
        "rts": "rts", "sti": "sti", "siete": "siete", "rg": "rg", "general": "general"
    }
    if len(p) == 1 and p[0] in cats:
        return listar_casos(cats[p[0]])
    if len(p) == 2 and p[0] == "caso" and _es_numero(p[1]):
        return mostrar_caso(int(p[1]))
    if len(p) == 1 and _es_numero(p[0]):
        return mostrar_caso(int(p[0]))
    if p[0] == "glosario":
        return glosario(" ".join(p[1:]))
    return None


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

    print("=" * 64)
    print(" SISTEMA EXPERTO DE RÉGIMENES TRIBUTARIOS — BOLIVIA")
    print(f" Base de reglas: {len(REGLAS)} reglas IF-THEN | Casos: {len(KB)} | Glosario: {len(GLOSARIO)} términos")
    print(' Escribe "diagnosticar" para diagnóstico guiado o "ayuda" para ver comandos.')
    print("=" * 64)

    while True:
        try:
            pregunta = input("\nTu consulta > ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nHasta luego.")
            break

        if not pregunta:
            print("Por favor ingresa una consulta o comando (escribe 'ayuda' para ver opciones).")
            continue

        norm = normalizar(pregunta).strip()
        if norm in ("salir", "exit", "chau", "adios"):
            print("Hasta luego.")
            break

        if norm in ("diagnosticar", "diagnostico", "guiado", "entrevista"):
            res = entrevista_guiada()
            if res is not None:
                print("\n" + formatear_resultado_inferencia(res))
            continue

        extra = comando(pregunta)
        if extra:
            print("\n" + extra)
            continue

        print("\n" + responder_base(pregunta))


if __name__ == "__main__":
    main()
