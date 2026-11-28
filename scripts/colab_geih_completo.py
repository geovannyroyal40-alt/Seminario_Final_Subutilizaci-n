# =============================================================================
# GEIH 2022–2025 · Subutilización de la fuerza de trabajo, Nariño y Colombia
# SCRIPT ÚNICO PARA GOOGLE COLAB — corrida completa + auditoría
#
# Qué hace, en orden:
#   1. Lee los microdatos GEIH crudos de Base_seminario (2022–2025, 12 meses por año)
#      e integra módulos con cruces 1:1 verificados (módulos por nombre o por columnas).
#   2. Construye las variables de la Tabla 2 del artículo.
#   3. AUDITORÍA: reproduce las cifras publicadas (Tablas 3 y 4, secciones 4.1,
#      4.2, 4.4, Figura 3b) y la validación contra el DANE.
#   4. PENDIENTES: Oaxaca-Blinder (Tabla 7), LU4 del resto del país y el índice
#      de disimilitud de toda la población subutilizada.
#   5. Guarda todo en Base_seminario/resultados_claude/ (CSV + resultados.zip).
#
# Uso: pegar TODO en una celda de Colab y ejecutar. La carpeta se ubica sola
# (Mi unidad, accesos directos o descarga por ID); no hay que mover ni renombrar nada.
# Tiempo estimado: 10–20 min sin bootstrap + ~30–60 min con B = 50.
# No usa datos simulados ni imputaciones.
# =============================================================================
import os, sys, io, re, glob, json, time, zipfile, unicodedata, shutil
import numpy as np
import pandas as pd

EN_COLAB = "google.colab" in sys.modules or os.path.exists("/content")
if EN_COLAB:
    from google.colab import drive
    drive.mount("/content/drive", force_remount=False)

# ----------------------------- CONFIGURACIÓN ---------------------------------
RUTA_BASE = "/content/drive/MyDrive/Informalidad/Base_seminario"   # Mi unidad > Informalidad > Base_seminario
FOLDER_ID = "1I5WU38C4LrokIy3UmOsytZOzlcEpc1C1"    # respaldo: ID de la carpeta en Google Drive
ANIOS = [int(a) for a in os.environ.get("GEIH_ANIOS", "2022,2023,2024,2025").split(",")]
MESES_2025 = range(1, 13)          # 12 meses: la Tabla 3 del artículo y el dato anual DANE (8,9 %) son anuales
B_BOOTSTRAP = int(os.environ.get("GEIH_B", 50))   # réplicas bootstrap por hogares (0 = sin errores estándar)
# -----------------------------------------------------------------------------


def _es_base(ruta):
    """Una carpeta es Base_seminario si contiene las subcarpetas de los años."""
    return os.path.isdir(ruta) and all(os.path.isdir(os.path.join(ruta, str(a))) for a in ANIOS)


def ubicar_en_drive_montado():
    if os.environ.get("GEIH_BASE"):
        return os.environ["GEIH_BASE"]
    if _es_base(RUTA_BASE):
        return RUTA_BASE
    raiz = "/content/drive"
    patrones = [
        f"{raiz}/MyDrive/Base_seminario",
        f"{raiz}/MyDrive/*/Base_seminario",
        f"{raiz}/MyDrive/*/*/Base_seminario",
        f"{raiz}/MyDrive/*/*/*/Base_seminario",
        f"{raiz}/.shortcut-targets-by-id/{FOLDER_ID}",
        f"{raiz}/.shortcut-targets-by-id/{FOLDER_ID}/Base_seminario",
        f"{raiz}/.shortcut-targets-by-id/*/Base_seminario",
        f"{raiz}/.shortcut-targets-by-id/*/*/Base_seminario",
        f"{raiz}/Shareddrives/*/Base_seminario",
        f"{raiz}/Shareddrives/*/*/Base_seminario",
    ]
    for pat in patrones:
        for c in sorted(glob.glob(pat)):
            if _es_base(c):
                return c
    return None


def descargar_por_api(destino="/content/Base_seminario"):
    """Copia la carpeta desde Drive por su ID (sirve aunque esté 'Compartida conmigo').
    Solo descarga los años de ANIOS; no modifica nada en Drive."""
    from google.colab import auth
    auth.authenticate_user()
    from googleapiclient.discovery import build
    from googleapiclient.http import MediaIoBaseDownload
    svc = build("drive", "v3", cache_discovery=False)

    def listar(fid):
        items, tok = [], None
        while True:
            r = svc.files().list(q=f"'{fid}' in parents and trashed=false", pageToken=tok, pageSize=1000,
                                 fields="nextPageToken, files(id,name,mimeType,size)",
                                 supportsAllDrives=True, includeItemsFromAllDrives=True).execute()
            items += r.get("files", [])
            tok = r.get("nextPageToken")
            if not tok:
                return items

    def bajar(fid, carpeta):
        os.makedirs(carpeta, exist_ok=True)
        for it in listar(fid):
            ruta = os.path.join(carpeta, it["name"])
            if it["mimeType"] == "application/vnd.google-apps.folder":
                bajar(it["id"], ruta)
            elif it["mimeType"].startswith("application/vnd.google-apps"):
                continue
            elif not (os.path.exists(ruta) and str(os.path.getsize(ruta)) == it.get("size")):
                req = svc.files().get_media(fileId=it["id"], supportsAllDrives=True)
                with open(ruta, "wb") as fh:
                    dl = MediaIoBaseDownload(fh, req, chunksize=64 * 1024 * 1024)
                    hecho = False
                    while not hecho:
                        _, hecho = dl.next_chunk()
                print(f"  descargado {os.path.relpath(ruta, destino)}", flush=True)

    raiz = listar(FOLDER_ID)
    for it in raiz:
        if it["name"].strip() in {str(a) for a in ANIOS}:
            print(f"Descargando {it['name']} ...", flush=True)
            bajar(it["id"], os.path.join(destino, it["name"].strip()))
    return destino, svc


SVC = None
BASE_DRIVE = ubicar_en_drive_montado()
if BASE_DRIVE:
    print("Carpeta encontrada en Drive:", BASE_DRIVE)
    SALIDA = os.path.join(BASE_DRIVE, "resultados_claude")
else:
    print("Base_seminario no aparece en el Drive montado; se descarga por ID con la API de Drive.")
    BASE_DRIVE, SVC = descargar_por_api()
    SALIDA = "/content/drive/MyDrive/resultados_claude" if os.path.isdir("/content/drive/MyDrive") else "/content/resultados_claude"
assert _es_base(BASE_DRIVE), f"La carpeta {BASE_DRIVE} no tiene las subcarpetas {ANIOS}."
os.makedirs(SALIDA, exist_ok=True)
R = SALIDA + "/"

# ============================ PIPELINE ============================

KEYS = ["DIRECTORIO", "SECUENCIA_P", "ORDEN", "HOGAR"]
MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto",
         "septiembre", "octubre", "noviembre", "diciembre"]
BITACORA = []


def log(**kw):
    BITACORA.append(kw)


def norm(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    return re.sub(r"\s+", " ", s)


def modulo_de(nombre):
    n = norm(os.path.basename(nombre)).replace("_", " ")
    if not n.endswith(".csv"):
        return None
    for pref in ("cabecera - ", "resto - ", "area - "):
        if n.startswith(pref):
            n = n[len(pref):]
    if "no ocupados" in n: return "NO"
    if "desocupados" in n: return "DS"
    if "inactivos" in n: return "IN"
    if "caracteristicas generales" in n or n.startswith("caracteristicas"): return "CG"
    if "fuerza de trabajo" in n or n.startswith("fuerza trabajo"): return "FT"
    if "ocupados" in n: return "OC"
    return None


def leer_csv(raw: bytes, cols):
    """Lee un CSV GEIH detectando separador y codificación; solo columnas útiles."""
    head = raw[:4000]
    sep = ";" if head.count(b";") > head.count(b",") else ","
    enc = "latin-1"   # solo se usan columnas numéricas y encabezados ASCII
    h = pd.read_csv(io.BytesIO(raw), sep=sep, nrows=0, encoding=enc).columns
    mapa = {c: c.strip().upper() for c in h}
    usar = [c for c in h if mapa[c] in cols]
    df = pd.read_csv(io.BytesIO(raw), sep=sep, usecols=usar, encoding=enc, low_memory=False,
                     decimal="," if sep == ";" else ".")
    df.columns = [mapa[c] for c in df.columns]
    for c in df.columns:
        if df[c].dtype == object:
            df[c] = pd.to_numeric(df[c].astype(str).str.replace(",", ".").str.strip(), errors="coerce")
    return df


COLS = {
    "CG": set(KEYS + ["CLASE", "DPTO", "MES", "FEX_C18", "FEX_C_2011", "FEX_C18_2", "FEX_C", "P6040", "P3271", "P6020",
                      "P3042", "P6210"]),
    "FT": set(KEYS + ["P6280", "P6300", "P6351", "FT", "PET"]),
    "OC": set(KEYS + ["OCI", "P6800", "P7045", "P7090", "P7120", "P6430", "P6920", "RAMA2D_R4"]),
    "NO": set(KEYS + ["DSI"]),
    "DS": set(KEYS + ["DSI"]),
    "IN": set(KEYS + ["INI"]),
}


def unir(mods: dict, anio: int, mes: int, etiqueta: str):
    """Integra módulos a nivel de persona con cruces m:1 verificados."""
    cg = mods["CG"]
    n0 = len(cg)
    if cg.duplicated(KEYS).any():
        raise ValueError(f"{etiqueta}: llaves duplicadas en características generales")
    df = cg
    for m in ("FT", "OC", "NO", "DS", "IN"):
        if m not in mods:
            continue
        x = mods[m].drop(columns=[c for c in mods[m].columns if c in df.columns and c not in KEYS])
        if x.duplicated(KEYS).any():
            raise ValueError(f"{etiqueta}: llaves duplicadas en módulo {m}")
        df = df.merge(x, on=KEYS, how="left", validate="1:1", indicator=f"_m_{m}")
        huerf = (x.merge(cg[KEYS], on=KEYS, how="left", indicator=True)["_merge"] == "left_only").sum()
        log(anio=anio, mes=mes, etiqueta=etiqueta, modulo=m, registros=len(x), sin_pareja_en_CG=int(huerf))
        df = df.drop(columns=f"_m_{m}")
    assert len(df) == n0, "el cruce multiplicó registros"
    df["ANIO"], df["MES_N"] = anio, mes
    return df


def cargar_2021(carpeta_anio):
    out = []
    for d in sorted(glob.glob(os.path.join(carpeta_anio, "*"))):
        if not os.path.isdir(d):
            continue
        mes = int(os.path.basename(d)[:2])
        for zona in ("Cabecera", "Resto"):
            mods = {}
            for f in glob.glob(os.path.join(d, f"{zona}_*.csv")):
                m = os.path.basename(f).split("_")[1].split(".")[0]
                with open(f, "rb") as fh:
                    mods[m] = leer_csv(fh.read(), COLS[m])
            if "CG" not in mods:
                log(anio=2021, mes=mes, etiqueta=zona, faltante="CG")
                continue
            out.append(unir(mods, 2021, mes, f"2021-{mes:02d}-{zona}"))
    return out


FIRMAS = {   # columnas que identifican cada módulo sin depender del nombre del archivo
    "NO": lambda c: "DSI" in c and "OCI" not in c,
    "OC": lambda c: "OCI" in c and "P6800" in c,
    "FT": lambda c: "P6280" in c and "P6300" in c and "OCI" not in c and "DSI" not in c,
    "CG": lambda c: "P6040" in c and ("P3271" in c or "P6020" in c) and "OCI" not in c and "P6280" not in c,
}


def encabezado(raw_inicio: bytes):
    linea = raw_inicio.split(b"\n", 1)[0].decode("latin-1")
    sep = ";" if linea.count(";") > linea.count(",") else ","
    return {c.strip().strip('"').upper() for c in linea.split(sep)}


def asignar_por_columnas(mods, candidatos, etiqueta):
    for m in ("CG", "FT", "OC", "NO"):
        if m in mods:
            continue
        for nombre, leer in candidatos:
            if FIRMAS[m](encabezado(leer()[:20000])):
                mods[m] = leer_csv(leer(), COLS[m])
                log(etiqueta=etiqueta, modulo=m, asignado_por_columnas=nombre)
                print(f"  {etiqueta}: módulo {m} identificado por columnas en '{nombre}'", flush=True)
                break


def recorrer_zip(zf, mods, candidatos=None, etiqueta=""):
    raiz = candidatos is None
    candidatos = [] if raiz else candidatos
    for info in zf.infolist():
        if info.filename.lower().endswith(".zip"):
            recorrer_zip(zipfile.ZipFile(io.BytesIO(zf.read(info))), mods, candidatos, etiqueta)
            continue
        if not info.filename.lower().endswith(".csv"):
            continue
        m = modulo_de(info.filename)
        if m in ("CG", "FT", "OC", "NO") and m not in mods:
            mods[m] = leer_csv(zf.read(info), COLS[m])
        else:
            candidatos.append((info.filename, (lambda z=zf, i=info: z.read(i))))
    if raiz:
        asignar_por_columnas(mods, candidatos, etiqueta)


def mes_de(nombre):
    n = norm(os.path.basename(nombre))
    m = re.match(r"(\d{4})_(\d{2})_", n) or re.match(r"(\d{2})_", n)
    if m:
        return int(m.groups()[-1])
    for i, x in enumerate(MESES):
        if x in n or n.startswith(x[:3]):
            return i + 1
    return None


def recorrer_carpeta(carpeta, mods, etiqueta=""):
    candidatos = []
    for f in sorted(glob.glob(os.path.join(carpeta, "**", "*"), recursive=True)):
        if not os.path.isfile(f):
            continue
        if f.lower().endswith(".zip"):
            recorrer_zip(zipfile.ZipFile(f), mods, candidatos, etiqueta)
            continue
        if not f.lower().endswith(".csv"):
            continue
        m = modulo_de(f)
        if m in ("CG", "FT", "OC", "NO") and m not in mods:
            with open(f, "rb") as fh:
                mods[m] = leer_csv(fh.read(), COLS[m])
        else:
            candidatos.append((f, (lambda ruta=f: open(ruta, "rb").read())))
    asignar_por_columnas(mods, candidatos, etiqueta)


def cargar_marco2018(carpeta_anio, anio, meses_validos):
    porm = {}
    for f in sorted(glob.glob(os.path.join(carpeta_anio, "*"))):
        mes = mes_de(f)
        if mes is None or mes not in meses_validos:
            continue
        mods = porm.setdefault(mes, {})
        if os.path.isdir(f):
            recorrer_carpeta(f, mods, f"{anio}-{mes:02d}")
        elif f.lower().endswith(".zip"):
            recorrer_zip(zipfile.ZipFile(f), mods, None, f"{anio}-{mes:02d}")
        log(anio=anio, mes=mes, fuente=os.path.basename(f), modulos=sorted(mods))
    out = []
    for mes, mods in sorted(porm.items()):
        falt = {"CG", "FT", "OC", "NO"} - set(mods)
        if falt:
            log(anio=anio, mes=mes, faltante=sorted(falt))
            print(f"  AVISO {anio}-{mes:02d}: faltan módulos {sorted(falt)}", flush=True)
            if "CG" in falt:
                continue
        out.append(unir(mods, anio, mes, f"{anio}-{mes:02d}"))
    return out


# -----------------------------------------------------------------------------
# Variables (Tabla 2 del artículo)
# -----------------------------------------------------------------------------
def rama14(r):
    r = pd.to_numeric(r, errors="coerce")
    bins = [(1, 3, "01 Agro"), (5, 9, "02 Minas"), (10, 33, "03 Industria"), (35, 39, "04 Electricidad y agua"),
            (41, 43, "05 Construcción"), (45, 47, "06 Comercio"), (49, 53, "07 Transporte"),
            (55, 56, "08 Alojamiento y comida"), (58, 63, "09 Información y comunicaciones"),
            (64, 66, "10 Financieras"), (68, 68, "11 Inmobiliarias"),
            (69, 82, "12 Profesionales y administrativas"), (84, 88, "13 Adm. pública, educación y salud"),
            (90, 99, "14 Artes y otros servicios")]
    out = pd.Series(np.nan, index=r.index, dtype=object)
    for a, b, lab in bins:
        out[(r >= a) & (r <= b)] = lab
    return out


def construir_variables(df: pd.DataFrame) -> pd.DataFrame:
    anio = int(df["ANIO"].iloc[0])
    fex = "FEX_C18" if anio >= 2022 else "FEX_C_2011"
    if fex not in df.columns:
        alt = [c for c in df.columns if c.startswith("FEX_C")]
        if not alt:
            raise ValueError(f"{anio}: no se encontró factor de expansión")
        log(anio=anio, aviso=f"factor {fex} no encontrado; se usa {alt[0]}")
        fex = alt[0]
    d = pd.DataFrame({k: df[k] for k in KEYS + ["ANIO", "MES_N"]})
    d["DPTO"] = pd.to_numeric(df["DPTO"], errors="coerce")
    d["CLASE"] = pd.to_numeric(df["CLASE"], errors="coerce")
    d["FEX"] = pd.to_numeric(df[fex], errors="coerce")
    edad = pd.to_numeric(df["P6040"], errors="coerce")
    d["EDAD"] = edad
    d["PET"] = (edad >= 15).astype(int)
    g = lambda c: pd.to_numeric(df[c], errors="coerce") if c in df.columns else pd.Series(np.nan, index=df.index)
    d["OCI"] = (g("OCI") == 1).astype(int)
    d["DSI"] = (g("DSI") == 1).astype(int)
    d["FT"] = ((d["OCI"] == 1) | (d["DSI"] == 1)).astype(int)
    horas = g("P6800").fillna(0) + g("P7045").fillna(0)
    d["HORAS"] = horas.where(d["OCI"] == 1)
    d["SIH"] = ((d["OCI"] == 1) & (g("P7090") == 1) & (g("P7120") == 1) & (horas < 48)).astype(int)
    fuera = (d["PET"] == 1) & (d["FT"] == 0)
    estricta = fuera & (g("P6280") == 1) & (g("P6351") == 2)
    d["FTP_E"] = estricta.astype(int)
    d["FTP_A"] = (estricta | (fuera & (g("P6300") == 1))).astype(int)
    # Sociodemográficas
    sexo = g("P3271") if anio >= 2022 else g("P6020")
    d["SEXO"] = sexo.map({1: "Hombre", 2: "Mujer"})
    d["EDAD_GRUPO"] = pd.cut(edad, [14, 24, 34, 44, 54, 64, 200],
                             labels=["15-24", "25-34", "35-44", "45-54", "55-64", "65+"]).astype(object)
    if anio >= 2022:
        e = g("P3042")
        esc = pd.Series(np.select([e.isin([1, 2]), e == 3, e == 4, e.isin([5, 6, 7]), e.between(8, 13)],
                                  ["1 Ninguno/preescolar", "2 Primaria", "3 Secundaria", "4 Media", "5 Superior"],
                                  default=None), index=df.index)
    else:
        e = g("P6210")
        esc = pd.Series(np.select([e.isin([1, 2]), e == 3, e == 4, e == 5, e == 6],
                                  ["1 Ninguno/preescolar", "2 Primaria", "3 Secundaria", "4 Media", "5 Superior"],
                                  default=None), index=df.index)
    d["ESCOLARIDAD"] = esc.replace({None: np.nan})
    d["ZONA"] = d["CLASE"].map({1: "Cabecera", 2: "Rural"})
    # Estructura laboral (solo ocupados)
    oc = d["OCI"] == 1
    d["RAMA"] = rama14(g("RAMA2D_R4")).where(oc)
    pos = g("P6430").replace({7: 6})           # 8 categorías: se agrupan los trabajadores sin remuneración
    d["POSICION"] = pos.where(oc).map(lambda v: f"P{int(v)}" if pd.notna(v) else np.nan)
    p6920 = g("P6920")
    inf = pd.Series(np.nan, index=df.index, dtype=object)
    inf[oc & (p6920 == 2)] = "No cotiza"
    inf[oc & p6920.isin([1, 3])] = "Cotiza"
    d["INFORMAL"] = inf
    return d


def procesar(raw_dir, base_dir, anios, meses_2025=range(1, 10)):
    os.makedirs(base_dir, exist_ok=True)
    for anio in anios:
        carpeta = os.path.join(raw_dir, str(anio))
        if anio == 2021:
            partes = cargar_2021(carpeta)
        else:
            validos = set(meses_2025) if anio == 2025 else set(range(1, 13))
            partes = cargar_marco2018(carpeta, anio, validos)
        if not partes:
            log(anio=anio, faltante="sin datos")
            continue
        df = pd.concat([construir_variables(p) for p in partes], ignore_index=True)
        n_antes = len(df)
        df = df.dropna(subset=["DIRECTORIO", "SECUENCIA_P", "ORDEN"])
        df = df[df["FEX"] > 0]
        meses = sorted(df["MES_N"].unique())
        df["FEX_ANUAL"] = df["FEX"] / len(meses)
        log(anio=anio, meses_procesados=[int(m) for m in meses], n_meses=len(meses),
            registros=int(len(df)), descartados_llave_o_fex=int(n_antes - len(df)))
        df.to_pickle(os.path.join(base_dir, f"{anio}.pkl"))
        print(f"{anio}: {len(meses)} meses, {len(df):,} personas")
    with open(os.path.join(base_dir, "bitacora.json"), "w") as fh:
        json.dump(BITACORA, fh, ensure_ascii=False, indent=1, default=str)




def cargar_base():
    partes = []
    for anio in ANIOS:
        carpeta = os.path.join(BASE_DRIVE, str(anio))
        validos = set(MESES_2025) if anio == 2025 else set(range(1, 13))
        t0 = time.time()
        meses = cargar_marco2018(carpeta, anio, validos)
        if not meses:
            raise RuntimeError(f"{anio}: no se pudo leer ningún mes en {carpeta}")
        df = pd.concat([construir_variables(p) for p in meses], ignore_index=True)
        n_antes = len(df)
        df = df.dropna(subset=["DIRECTORIO", "SECUENCIA_P", "ORDEN"])
        df = df[df["FEX"] > 0]
        ms = sorted(df["MES_N"].unique())
        df["FEX_ANUAL"] = df["FEX"] / len(ms)
        log(anio=anio, meses_procesados=[int(m) for m in ms], n_meses=len(ms), registros=int(len(df)),
            descartados_llave_o_fex=int(n_antes - len(df)))
        print(f"{anio}: {len(ms)} meses, {len(df):,} personas ({time.time()-t0:.0f}s)", flush=True)
        partes.append(df)
    d = pd.concat(partes, ignore_index=True)
    with open(R + "bitacora.json", "w") as fh:
        json.dump(BITACORA, fh, ensure_ascii=False, indent=1, default=str)
    return d

# ============================ INDICADORES ============================





def niveles(d, ftp="FTP_A"):
    w = d["FEX_ANUAL"]
    pet = d["PET"] == 1
    s = lambda m: float(w[pet & m].sum())
    D, OC = s(d["DSI"] == 1), s(d["OCI"] == 1)
    SIH, FTP = s(d["SIH"] == 1), s(d[ftp] == 1)
    PET = float(w[pet].sum())
    FT = D + OC
    sub = pet & ((d["DSI"] == 1) | (d["SIH"] == 1) | (d[ftp] == 1))
    return dict(PET=PET, OC=OC, D=D, SIH=SIH, FTP=FTP, FT=FT,
                TGP=100 * FT / PET, TO=100 * OC / PET, LU1=100 * D / FT, LU2=100 * (D + SIH) / FT,
                LU3=100 * (D + FTP) / (FT + FTP), LU4=100 * (D + SIH + FTP) / (FT + FTP),
                Latencia=100 * (SIH + FTP) / (D + SIH + FTP), n_muestral=int(sub.sum()),
                n_FTP=int((pet & (d[ftp] == 1)).sum()),
                sub_total=D + SIH + FTP)


def territorios(d):
    return {"Nariño": d[d["DPTO"] == 52], "Colombia": d, "Resto del país": d[d["DPTO"] != 52]}


def tabla3(d):
    filas = []
    for anio, da in d.groupby("ANIO"):
        for ter, dt in territorios(da).items():
            a, e = niveles(dt, "FTP_A"), niveles(dt, "FTP_E")
            filas.append({"Territorio": ter, "Año": anio, **{k: a[k] for k in
                          ["TGP", "TO", "LU1", "LU2", "LU3", "LU4", "Latencia", "n_muestral", "PET", "sub_total"]},
                          "LU4_estricta": e["LU4"], "Latencia_estricta": e["Latencia"], "n_FTP_estricta": e["n_FTP"],
                          "pct_D": 100 * a["D"] / a["sub_total"], "pct_SIH": 100 * a["SIH"] / a["sub_total"],
                          "pct_FTP": 100 * a["FTP"] / a["sub_total"]})
    return pd.DataFrame(filas)


def tabla_zona_sexo(d):
    d = d[d["ANIO"] >= 2022]
    filas = []
    for dim, col in (("Zona", "ZONA"), ("Sexo", "SEXO")):
        for cat, dc in d.groupby(col):
            for ter in ("Nariño", "Colombia"):
                vals = [niveles(territorios(da)[ter]) for _, da in dc.groupby("ANIO")]
                filas.append({"Dim": dim, "Categoría": cat, "Territorio": ter,
                              **{k: np.mean([v[k] for v in vals]) for k in ["TGP", "TO", "LU1", "LU4", "Latencia"]}})
    return pd.DataFrame(filas)


def disimilitud(pob_n, pob_c, var):
    a = pob_n.groupby(var)["FEX_ANUAL"].sum(); a = a / a.sum()
    b = pob_c.groupby(var)["FEX_ANUAL"].sum(); b = b / b.sum()
    cats = a.index.union(b.index)
    D = 0.5 * np.abs(a.reindex(cats, fill_value=0) - b.reindex(cats, fill_value=0)).sum()
    n_min = int(pob_n.groupby(var).size().reindex(cats, fill_value=0).min())
    return D, n_min


def tabla_disimilitud(d):
    pet = d[d["PET"] == 1]
    pobs = {
        "Ocupados": pet[pet["OCI"] == 1],
        "Subocupados por horas": pet[pet["SIH"] == 1],
        "Subutilizados (total)": pet[(pet["DSI"] == 1) | (pet["SIH"] == 1) | (pet["FTP_A"] == 1)],
    }
    filas = []
    for pob, dp in pobs.items():
        vars_ = ["SEXO", "EDAD_GRUPO", "ESCOLARIDAD"]
        if pob != "Subutilizados (total)":
            vars_ += ["RAMA", "POSICION", "INFORMAL"]
        for periodo, dpp in [(str(a), x) for a, x in dp.groupby("ANIO")] + [("agregado", dp)]:
            for v in vars_:
                x = dpp.dropna(subset=[v])
                D, nmin = disimilitud(x[x["DPTO"] == 52], x, v)
                filas.append({"Población": pob, "Periodo": periodo, "Variable": v, "D": D,
                              "celda_min_Narino": nmin, "confiable": nmin >= 30})
    return pd.DataFrame(filas)

# ============================ OAXACA-BLINDER ============================
CAT_A = ["SEXO", "EDAD_GRUPO", "ESCOLARIDAD", "ZONA", "ANIO"]
CAT_B = CAT_A + ["RAMA", "POSICION", "INFORMAL"]



def muestra_modelo(df: pd.DataFrame, modelo: str):
    df = df[df["ANIO"].between(2022, 2025)]          # OB: sin 2021 (ruptura de marco)
    if modelo == "A":
        d = df[(df["FT"] == 1) | (df["FTP"] == 1)].copy()
        d["Y"] = ((d["DSI"] == 1) | (d["SIH"] == 1) | (d["FTP"] == 1)).astype(int)
        cats = CAT_A
    else:
        d = df[df["OCI"] == 1].copy()
        d["Y"] = (d["SIH"] == 1).astype(int)
        cats = CAT_B
    return d.dropna(subset=cats + ["Y"]), cats


def diseno(d: pd.DataFrame, cats):
    """Dummies con categoría base; devuelve X (con constante) y bloques por variable."""
    cols, bloques = [np.ones(len(d))], {}
    nombres = ["const"]
    for c in cats:
        dm = pd.get_dummies(d[c].astype(str), prefix=c, drop_first=True, dtype=float)
        bloques[c] = list(range(len(nombres), len(nombres) + dm.shape[1]))
        nombres += list(dm.columns)
        cols.append(dm.values)
    X = np.column_stack([cols[0]] + cols[1:])
    return X, nombres, bloques


# -----------------------------------------------------------------------------
# Estimadores ponderados
# -----------------------------------------------------------------------------
def logit_w(X, y, w, iters=50, tol=1e-10):
    b = np.zeros(X.shape[1])
    w = w / w.mean()
    for _ in range(iters):
        p = 1 / (1 + np.exp(-X @ b))
        W = w * p * (1 - p)
        H = X.T @ (X * W[:, None]) + 1e-10 * np.eye(X.shape[1])
        step = np.linalg.solve(H, X.T @ (w * (y - p)))
        b += step
        if np.max(np.abs(step)) < tol:
            break
    return b


def mco_w(X, y, w):
    Xw = X * w[:, None]
    return np.linalg.solve(X.T @ Xw + 1e-10 * np.eye(X.shape[1]), Xw.T @ y)


def normalizar(b, bloques):
    """Normalización de Yun (2005): coeficientes de cada variable categórica
    expresados como desviaciones respecto de su media (incluida la base = 0)."""
    b = b.copy()
    for idx in bloques.values():
        k = len(idx) + 1
        m = b[idx].sum() / k
        b[idx] -= m
        b[0] += m
    return b


def expandir(X, bloques):
    """Agrega la columna de la categoría base para trabajar con coeficientes
    normalizados (la base recibe -suma de las demás tras normalizar)."""
    partes, nb = [X[:, [0]]], {}
    pos = 1
    for v, idx in bloques.items():
        base = 1 - X[:, idx].sum(axis=1, keepdims=True)
        partes += [base, X[:, idx]]
        nb[v] = list(range(pos, pos + len(idx) + 1))
        pos += len(idx) + 1
    return np.hstack(partes), nb


def coef_expandidos(bn, bloques):
    out = [bn[0]]
    for idx in bloques.values():
        out += [-bn[idx].sum()] + list(bn[idx])
    return np.array(out)


# -----------------------------------------------------------------------------
# Descomposición
# -----------------------------------------------------------------------------
def descomponer(d, cats, lineal=False):
    X, nombres, bloques = diseno(d, cats)
    y, w, g = d["Y"].values.astype(float), d["FEX_ANUAL"].values.astype(float), d["G"].values
    N, R = g == 1, g == 0
    est = mco_w if lineal else logit_w
    F = (lambda z: z) if lineal else (lambda z: 1 / (1 + np.exp(-z)))
    wm = lambda v, m: np.average(v[m], weights=w[m])

    bN = est(X[N], y[N], w[N])
    bR = est(X[R], y[R], w[R])
    Xg = np.column_stack([X, g])                      # conjunta con indicador de grupo
    bP = est(Xg, y, w)[:-1]                           # β*: se descarta el coeficiente de grupo

    # Normalización (Yun, 2005) y matrices expandidas
    bN_, bR_, bP_ = (coef_expandidos(normalizar(b, bloques), bloques) for b in (bN, bR, bP))
    Xe, be = expandir(X, bloques)

    yN, yR = wm(y, N), wm(y, R)
    E = wm(F(Xe @ bP_), N) - wm(F(Xe @ bP_), R)
    U = (wm(F(Xe @ bN_), N) - wm(F(Xe @ bP_), N)) + (wm(F(Xe @ bP_), R) - wm(F(Xe @ bR_), R))
    total_pred = wm(F(Xe @ bN_), N) - wm(F(Xe @ bR_), R)

    # Ponderaciones de Yun (2004) para el detalle del componente explicado
    xN, xR = np.average(Xe[N], axis=0, weights=w[N]), np.average(Xe[R], axis=0, weights=w[R])
    contrib = (xN - xR) * bP_
    peso = contrib / contrib.sum() if contrib.sum() != 0 else contrib * np.nan
    det_E = {v: E * peso[idx].sum() for v, idx in be.items()}

    return {
        "media_N": yN, "media_R": yR, "diferencia": yN - yR,
        "diferencia_predicha": total_pred,
        "explicado": E, "no_explicado": U,
        "residuo_aproximacion": (yN - yR) - (E + U),
        **{f"explicado_{v}": val for v, val in det_E.items()},
    }


def bootstrap(d, cats, B, lineal, seed=2026):
    """Remuestreo de hogares con reemplazo dentro de cada grupo (Nariño / resto)."""
    rng = np.random.default_rng(seed)
    d = d.reset_index(drop=True)
    bloques = []
    for _, idx in d.groupby("G").indices.items():
        codigos, _ = pd.factorize(d["HOGAR_ID"].values[idx])
        orden = np.argsort(codigos, kind="stable")
        filas_ord = idx[orden]
        tam = np.bincount(codigos)
        ini = np.concatenate([[0], np.cumsum(tam)[:-1]])
        bloques.append((filas_ord, tam, ini))
    filas = []
    for _ in range(B):
        sel = []
        for filas_ord, tam, ini in bloques:
            h = rng.integers(0, len(tam), len(tam))
            n = tam[h]
            pos = np.repeat(ini[h] - np.concatenate([[0], np.cumsum(n)[:-1]]), n) + np.arange(n.sum())
            sel.append(filas_ord[pos])
        filas.append(descomponer(d.iloc[np.concatenate(sel)], cats, lineal))
    return pd.DataFrame(filas).std(ddof=1)

# ============================ TABLA 3 DEL ARTÍCULO BASE ============================
# Cifras transcritas de la Tabla 3 del Documento Base (verificadas contra la página renderizada)
T3 = {
 ("Nariño",2021):(69.92,64.17,8.22,18.00,16.50,25.40,70.57,"4.658"),
 ("Nariño",2022):(74.84,70.24,6.14,19.63,12.85,25.37,77.51,"6.045"),
 ("Nariño",2023):(76.43,71.05,7.05,19.40,13.17,24.70,73.34,"6.208"),
 ("Nariño",2024):(75.70,70.78,6.50,21.56,13.00,27.02,77.63,"6.360"),
 ("Nariño",2025):(74.09,69.62,6.03,18.34,11.89,23.43,75.87,"5.880"),
 ("Colombia",2021):(64.78,55.86,13.76,20.82,21.37,27.81,54.88,"104.859"),
 ("Colombia",2022):(63.63,56.50,11.21,17.30,16.84,22.54,53.42,"103.467"),
 ("Colombia",2023):(64.14,57.62,10.16,15.97,15.87,21.31,55.37,"94.216"),
 ("Colombia",2024):(63.91,57.42,10.16,15.86,15.32,20.69,53.72,"89.328"),
 ("Colombia",2025):(64.30,58.58,8.89,14.41,13.94,19.15,56.14,"81.589"),
}

# ============================ AUDITORÍA ============================
CHECKS = []


def chk(nombre, obtenido, esperado, tol, fuente):
    ok = abs(obtenido - esperado) <= tol
    CHECKS.append(dict(verificacion=nombre, obtenido=round(float(obtenido), 4), esperado=esperado,
                       tolerancia=tol, diferencia=round(float(obtenido - esperado), 4), ok=bool(ok), fuente=fuente))
    return ok


d = cargar_base()
t3 = tabla3(d)
t3.to_csv(R + "tabla3_reproducida.csv", index=False)

# --- 1. Tabla 3 del artículo base (tolerancia de redondeo: 0,01 pp) ---------
cols = ["TGP", "TO", "LU1", "LU2", "LU3", "LU4", "Latencia"]
for _, r in t3[t3["Territorio"] != "Resto del país"].iterrows():
    b = T3[(r["Territorio"], int(r["Año"]))]
    for i, c in enumerate(cols):
        chk(f"Tabla 3 {r['Territorio']} {r['Año']} {c}", r[c], b[i], 0.01, "Artículo base, Tabla 3")
    chk(f"Tabla 3 {r['Territorio']} {r['Año']} n muestral", r["n_muestral"], int(b[7].replace(".", "")), 0,
        "Artículo base, Tabla 3")

# --- 2. Validación externa DANE (sección 4.1 del base, tolerancia 0,3 pp) ----
dane = {("Nariño", 2022): 6.2, ("Nariño", 2023): 6.9, ("Nariño", 2024): 6.5,
        ("Colombia", 2022): 11.2, ("Colombia", 2023): 10.2, ("Colombia", 2024): 10.2, ("Colombia", 2025): 8.9}
for (ter, a), v in dane.items():
    r = t3[(t3["Territorio"] == ter) & (t3["Año"] == a)].iloc[0]
    chk(f"DANE TD {ter} {a}", r["LU1"], v, 0.3, "DANE (2025), citado en sección 4.1 del base")
r = t3[(t3["Territorio"] == "Nariño") & (t3["Año"] == 2024)].iloc[0]
chk("DANE TGP Nariño 2024", r["TGP"], 75.9, 0.3, "DANE (2025)")
chk("DANE TO Nariño 2024", r["TO"], 71.0, 0.3, "DANE (2025)")

# --- 3. PET y subutilizados (secciones 3.5 y 4.2) ---------------------------
n22 = t3[(t3["Territorio"] == "Nariño") & (t3["Año"] == 2022)].iloc[0]
n25 = t3[(t3["Territorio"] == "Nariño") & (t3["Año"] == 2025)].iloc[0]
chk("PET Nariño 2022", n22["PET"], 1279266, 1, "Base, sección 3.5")
chk("PET Nariño 2025", n25["PET"], 1306384, 1, "Base, sección 4.2")
chk("Subutilizados Nariño 2025", n25["sub_total"], 241864, 1, "Base, sección 4.2")

# --- 4. Sensibilidad (sección 4.4) ------------------------------------------
c25 = t3[(t3["Territorio"] == "Colombia") & (t3["Año"] == 2025)].iloc[0]
chk("LU4 estricta Nariño 2025", n25["LU4_estricta"], 18.5, 0.05, "Base, sección 4.4")
chk("LU4 estricta Colombia 2025", c25["LU4_estricta"], 14.6, 0.05, "Base, sección 4.4")
chk("Latencia estricta Nariño 2025", n25["Latencia_estricta"], 67, 0.5, "Base, sección 4.4")
chk("Latencia estricta Colombia 2025", c25["Latencia_estricta"], 39, 0.5, "Base, sección 4.4")
nn = t3[t3["Territorio"] == "Nariño"]["n_FTP_estricta"]
CHECKS.append(dict(verificacion="Casos cota estricta Nariño en [46, 89]", obtenido=f"{nn.min()}–{nn.max()}",
                   esperado="46–89", ok=bool(nn.min() >= 46 and nn.max() <= 89), fuente="Base, sección 4.4"))

# --- 5. Jerarquía de indicadores --------------------------------------------
for _, r in t3.iterrows():
    ok = r["LU1"] <= r["LU2"] <= r["LU4"] and r["LU1"] <= r["LU3"] <= r["LU4"]
    CHECKS.append(dict(verificacion=f"Jerarquía LU {r['Territorio']} {r['Año']}", ok=bool(ok), fuente="OIT (2013)"))

# --- 6. Zona y sexo (Tabla 4 del base, promedio 2022–2025, tol. 0,05) --------
zs = tabla_zona_sexo(d)
zs.to_csv(R + "tabla4_zona_sexo_reproducida.csv", index=False)
T4 = {("Zona", "Cabecera", "Nariño"): (71.5, 63.9, 10.6, 27.7, 64.4), ("Zona", "Cabecera", "Colombia"): (65.0, 58.0, 10.8, 20.7, 50.9),
      ("Zona", "Rural", "Nariño"): (78.4, 75.8, 3.3, 23.2, 86.6), ("Zona", "Rural", "Colombia"): (60.4, 56.0, 7.4, 21.8, 68.7),
      ("Sexo", "Hombre", "Nariño"): (85.3, 81.8, 4.2, 18.3, 77.7), ("Sexo", "Hombre", "Colombia"): (76.6, 70.4, 8.1, 15.5, 49.4),
      ("Sexo", "Mujer", "Nariño"): (66.0, 60.0, 9.1, 32.5, 75.1), ("Sexo", "Mujer", "Colombia"): (52.4, 45.7, 12.8, 27.7, 58.3)}
for _, r in zs.iterrows():
    b = T4[(r["Dim"], r["Categoría"], r["Territorio"])]
    for i, c in enumerate(["TGP", "TO", "LU1", "LU4", "Latencia"]):
        chk(f"Tabla 4 {r['Categoría']} {r['Territorio']} {c}", r[c], b[i], 0.05, "Artículo base, Tabla 4")

# --- 7. Disimilitud ---------------------------------------------------------
dis = tabla_disimilitud(d)
dis.to_csv(R + "disimilitud_todas.csv", index=False)
agg = dis[dis["Periodo"] == "agregado"].set_index(["Población", "Variable"])["D"]
FIG3B = {("Ocupados", "SEXO"): .03, ("Ocupados", "EDAD_GRUPO"): .06, ("Ocupados", "ESCOLARIDAD"): .21,
         ("Ocupados", "RAMA"): .28, ("Ocupados", "INFORMAL"): .26, ("Ocupados", "POSICION"): .23,
         ("Subocupados por horas", "SEXO"): .01, ("Subocupados por horas", "EDAD_GRUPO"): .02,
         ("Subocupados por horas", "ESCOLARIDAD"): .15, ("Subocupados por horas", "RAMA"): .29,
         ("Subocupados por horas", "INFORMAL"): .05, ("Subocupados por horas", "POSICION"): .08}
for k, v in FIG3B.items():
    chk(f"D {k[0]} {k[1]} (2022–2025 vs. base 2021–2025)", agg[k], v, 0.03,
        "Base, Figura 3b (periodo 2021–2025; aquí 2022–2025)")

# --- Resumen de auditoría -----------------------------------------------------
print("\n=== AUDITORÍA ===", flush=True)
cd = pd.DataFrame(CHECKS)
cd.to_csv(R + "auditoria_verificaciones.csv", index=False)
print(f"Verificaciones: {len(cd)} | superadas: {cd.ok.sum()} | fallidas: {(~cd.ok).sum()}")
print(cd[~cd.ok].to_string(index=False))

# --- PENDIENTES ---------------------------------------------------------------
lu4 = t3[["Territorio", "Año", "LU4", "LU4_estricta", "Latencia", "LU1"]]
lu4.to_csv(R + "lu4_narino_resto_total.csv", index=False)
print(lu4.pivot_table(index="Año", columns="Territorio", values="LU4").round(2))
sub = dis[dis["Población"] == "Subutilizados (total)"]
print(sub.pivot_table(index="Variable", columns="Periodo", values="D").round(3))
print(sub[["Periodo", "Variable", "celda_min_Narino", "confiable"]].to_string(index=False))


# =============================================================================
# FRENO DE AUDITORÍA: Oaxaca-Blinder solo corre si la base reproduce el artículo
# =============================================================================
criticas = cd[cd["verificacion"].str.startswith(("Tabla 3", "DANE"))]
if not criticas["ok"].all() and os.environ.get("GEIH_FORZAR", "0") != "1":
    with zipfile.ZipFile(R + "resultados.zip", "w", zipfile.ZIP_DEFLATED) as z:
        for f in glob.glob(R + "*"):
            if not f.endswith("resultados.zip"):
                z.write(f, os.path.basename(f))
    raise SystemExit(f"AUDITORÍA FALLIDA en {int((~criticas['ok']).sum())} verificaciones críticas. "
                     "No se corre Oaxaca-Blinder. Envíe resultados.zip.")
print("Auditoría crítica superada: se corre Oaxaca-Blinder.", flush=True)

# =============================================================================
# OAXACA-BLINDER (Tabla 7) — Nariño vs. resto del país, 2022–2025
# =============================================================================
print("\n=== Oaxaca-Blinder ===", flush=True)
dob = d[d["PET"] == 1].copy()
dob["FTP"] = dob["FTP_A"]
dob["G"] = (dob["DPTO"] == 52).astype(int)
dob["HOGAR_ID"] = (dob["DIRECTORIO"].astype(str) + "_" + dob["SECUENCIA_P"].astype(str) + "_"
                   + dob["ANIO"].astype(str) + "_" + dob["MES_N"].astype(str))
puntos, filas = {}, []
for modelo in ("A", "B"):
    dm, cats = muestra_modelo(dob, modelo)
    print(f"Modelo {modelo}: n={len(dm):,} | Nariño={(dm.G==1).sum():,} | resto={(dm.G==0).sum():,}", flush=True)
    for lineal in (False, True):
        esp = "MLP" if lineal else "logit"
        r = descomponer(dm, cats, lineal)
        puntos[(modelo, esp)] = (dm, cats, lineal, r)
        for k, v in r.items():
            filas.append({"modelo": modelo, "especificacion": esp, "componente": k, "valor": v})
pd.DataFrame(filas).to_csv(R + "tabla7_oaxaca_blinder_puntual.csv", index=False)
print(pd.DataFrame(filas).pivot_table(index="componente", columns=["modelo", "especificacion"], values="valor").round(4).to_string(), flush=True)

if B_BOOTSTRAP > 0:
    print(f"\nBootstrap por hogares, B = {B_BOOTSTRAP} (puede tardar)...", flush=True)
    for (modelo, esp), (dm, cats, lineal, r) in puntos.items():
        t0 = time.time()
        ee = bootstrap(dm, cats, B_BOOTSTRAP, lineal)
        for f in filas:
            if f["modelo"] == modelo and f["especificacion"] == esp:
                f["ee_bootstrap"] = ee.get(f["componente"], np.nan)
        print(f"  {modelo}-{esp}: {time.time()-t0:.0f}s", flush=True)
        pd.DataFrame(filas).to_csv(R + "tabla7_oaxaca_blinder.csv", index=False)

# Tamaños muestrales por grupo y versión de librerías
with open(R + "entorno.json", "w") as fh:
    json.dump({"python": sys.version, "pandas": pd.__version__, "numpy": np.__version__,
               "B_bootstrap": B_BOOTSTRAP, "anios": ANIOS, "meses_2025": list(MESES_2025)}, fh, indent=1)

with zipfile.ZipFile(R + "resultados.zip", "w", zipfile.ZIP_DEFLATED) as z:
    for f in glob.glob(R + "*"):
        if not f.endswith("resultados.zip"):
            z.write(f, os.path.basename(f))
print("\nLISTO. Resultados en", SALIDA)

# Copia de resultados.zip dentro de Base_seminario (para que pueda revisarse desde ahí)
if SVC is not None:
    try:
        from googleapiclient.http import MediaFileUpload
        SVC.files().create(body={"name": "resultados_claude.zip", "parents": [FOLDER_ID]},
                           media_body=MediaFileUpload(R + "resultados.zip", mimetype="application/zip"),
                           supportsAllDrives=True, fields="id").execute()
        print("resultados_claude.zip subido a Base_seminario.")
    except Exception as e:
        print("No se pudo subir a Base_seminario (permisos):", e)
if EN_COLAB:
    try:
        from google.colab import files
        files.download(R + "resultados.zip")
    except Exception as e:
        print("Descargue manualmente:", R + "resultados.zip", e)
