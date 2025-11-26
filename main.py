import discord
from discord.ext import commands
from discord import app_commands
import json
import os

# =====================================
#      CARGAR CONFIG DESDE JSON
# =====================================
with open("config.json", "r", encoding="utf-8") as f:
    cfg = json.load(f)

TOKEN = cfg["TOKEN"]
ROL_VERIFICADO_ID = cfg["ROL_VERIFICADO"]
CANAL_LOGS_ID = cfg["CANAL_LOGS_VERIFICACION"]

# =====================================
#    ARCHIVO DONDE SE GUARDAN DATOS
# =====================================
RUTA_VERIFICADOS = "verificados.json"

def cargar_verificados():
    if not os.path.exists(RUTA_VERIFICADOS):
        return {}
    with open(RUTA_VERIFICADOS, "r", encoding="utf-8") as f:
        return json.load(f)

def guardar_verificados(data):
    with open(RUTA_VERIFICADOS, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4, ensure_ascii=False)

# =====================================
#            CONFIG BOT
# =====================================
intents = discord.Intents.all()
bot = commands.Bot(command_prefix="!", intents=intents)
tree = bot.tree


# =====================================
#        COMANDO /verificar
# =====================================
@tree.command(
    name="verificar",
    description="Verificación completa para ingresar al servidor."
)
@app_commands.describe(
    roblox_user="Tu usuario de Roblox",
    nombre_apellido="Tu nombre y apellido",
    como_conociste="¿Cómo conociste el servidor?",
    confirm_respect="¿Aceptas seguir las normas? (Sí/No)",
    foto="Sube una foto obligatoria"
)
async def verificar(
    interaction: discord.Interaction,
    roblox_user: str,
    nombre_apellido: str,
    como_conociste: str,
    confirm_respect: str,
    foto: discord.Attachment
):

    # Foto obligatoria
    if foto is None:
        return await interaction.response.send_message(
            "❌ Debes subir una **foto obligatoria**.",
            ephemeral=True
        )

    # Confirmación obligatoria
    if confirm_respect.lower() not in ["si", "sí", "yes", "y"]:
        return await interaction.response.send_message(
            "❌ Debes aceptar las normas usando **Sí**.",
            ephemeral=True
        )

    verificados = cargar_verificados()
    user_id = str(interaction.user.id)

    # Ya está verificado
    if user_id in verificados:
        return await interaction.response.send_message(
            "❌ Ya estás verificado.",
            ephemeral=True
        )

    # Guardar datos
    verificados[user_id] = {
        "roblox_user": roblox_user,
        "nombre_apellido": nombre_apellido,
        "como_conociste": como_conociste,
        "confirm_respect": confirm_respect,
        "foto": foto.url
    }

    guardar_verificados(verificados)

    # Dar rol automáticamente
    rol = interaction.guild.get_role(ROL_VERIFICADO_ID)
    await interaction.user.add_roles(rol)

    # Crear embed bonito
    embed = discord.Embed(
        title="🟢 VERIFICACIÓN COMPLETADA",
        description="Gracias por verificarte. Ya tienes acceso.",
        color=discord.Color.green()
    )
    embed.add_field(name="👤 Nombre completo", value=nombre_apellido, inline=False)
    embed.add_field(name="🎮 Usuario Roblox", value=roblox_user, inline=False)
    embed.add_field(name="❓ Como conoció el servidor", value=como_conociste, inline=False)
    embed.add_field(name="📘 Acepta las normas", value=confirm_respect, inline=True)
    embed.set_thumbnail(url=foto.url)
    embed.set_footer(text=f"Usuario verificado: {interaction.user}")

    await interaction.response.send_message(embed=embed)

    # Enviar logs
    canal_logs = interaction.guild.get_channel(CANAL_LOGS_ID)
    if canal_logs:
        embed_logs = discord.Embed(
            title="📩 Nuevo usuario verificado",
            color=discord.Color.blue()
        )
        embed_logs.add_field(name="Usuario", value=interaction.user.mention, inline=False)
        embed_logs.add_field(name="Roblox", value=roblox_user, inline=False)
        embed_logs.add_field(name="Nombre", value=nombre_apellido, inline=False)
        embed_logs.add_field(name="Conoció por", value=como_conociste, inline=False)
        embed_logs.set_thumbnail(url=foto.url)

        await canal_logs.send(embed=embed_logs)


# =====================================
#     BOT READY
# =====================================
@bot.event
async def on_ready():
    await tree.sync()
    print(f"🟢 Bot conectado como {bot.user}")

# ============================
#  LEE TOKEN DESDE config.json
# ============================
if not os.path.exists("config.json"):
    raise FileNotFoundError("❌ No existe config.json")

with open("config.json", "r", encoding="utf-8") as f:
    cfg = json.load(f)

TOKEN = cfg.get("TOKEN")
if TOKEN in ("", None):
    raise RuntimeError("❌ No has puesto tu TOKEN en config.json")



RUTA_DNI = "dnis.json"

# --------------------------------------------
# FUNCIONES JSON PARA GUARDAR / CARGAR DNIs
# --------------------------------------------
def cargar_dnis():
    if not os.path.exists(RUTA_DNI):
        return {}
    try:
        with open(RUTA_DNI, "r", encoding="utf-8") as f:
            return json.load(f)
    except:
        return {}

def guardar_dnis(data):
    with open(RUTA_DNI, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4, ensure_ascii=False)


# ============================
#       COMANDO /crear_dni
# ============================
@tree.command(name="crear_dni", description="Crea un DNI completo con tus datos.")
@app_commands.describe(
    nombre="Tu nombre",
    apellido="Tu apellido",
    edad="Edad actual",
    fecha_nacimiento="Fecha de nacimiento (DD/MM/AAAA)",
    sexo="Sexo",
    tipo_sangre="Tu tipo de sangre (Ej: O+, A-, B+...)",
    nacionalidad="Nacionalidad actual"
)
async def crear_dni(
    interaction: discord.Interaction,
    nombre: str,
    apellido: str,
    edad: int,
    fecha_nacimiento: str,
    sexo: str,
    tipo_sangre: str,
    nacionalidad: str
):

    dnis = cargar_dnis()
    user_id = str(interaction.user.id)

    if user_id in dnis:
        return await interaction.response.send_message(
            "❌ Ya tienes un DNI creado. Usa **/ver_dni**.",
            ephemeral=True
        )

    dnis[user_id] = {
        "nombre": nombre,
        "apellido": apellido,
        "edad": edad,
        "fecha_nacimiento": fecha_nacimiento,
        "sexo": sexo,
        "tipo_sangre": tipo_sangre,
        "nacionalidad": nacionalidad
    }

    guardar_dnis(dnis)

    await interaction.response.send_message(
        f"🆔 **DNI creado exitosamente para {interaction.user.mention}!**",
        ephemeral=True
    )


# ============================
#       COMANDO /ver_dni (ESTILO INE)
# ============================
@tree.command(name="ver_dni", description="Muestra tu DNI completo estilo INE.")
async def ver_dni(interaction: discord.Interaction):
    dnis = cargar_dnis()
    user_id = str(interaction.user.id)

    if user_id not in dnis:
        return await interaction.response.send_message(
            "❌ No tienes un DNI creado. Usa /crear_dni.",
            ephemeral=True
        )

    data = dnis[user_id]

    embed = discord.Embed(
        title="🪪 TARJETA DE IDENTIFICACIÓN INE",
        description="**Instituto Nacional de Identificación Ciudadana**",
        color=discord.Color.dark_magenta()
    )

    embed.add_field(name="👤 Nombre", value=data["nombre"], inline=True)
    embed.add_field(name="🧍 Apellido", value=data["apellido"], inline=True)
    embed.add_field(name="🎂 Edad", value=str(data["edad"]), inline=True)

    embed.add_field(name="📅 Fecha de nacimiento", value=data["fecha_nacimiento"], inline=False)
    embed.add_field(name="⚧ Sexo", value=data["sexo"], inline=True)
    embed.add_field(name="🩸 Tipo de sangre", value=data["tipo_sangre"], inline=True)
    embed.add_field(name="🌎 Nacionalidad", value=data["nacionalidad"], inline=True)

    embed.set_thumbnail(url="https://cdn-icons-png.flaticon.com/512/3135/3135715.png")
    embed.set_footer(text=f"DNI de {interaction.user.display_name} • Sistema INE RP")

    await interaction.response.send_message(embed=embed)


# ============================
#       COMANDO /borrar_dni
# ============================
@tree.command(name="borrar_dni", description="Borra tu DNI por completo.")
async def borrar_dni(interaction: discord.Interaction):
    dnis = cargar_dnis()
    user_id = str(interaction.user.id)

    if user_id not in dnis:
        return await interaction.response.send_message(
            "❌ No tienes un DNI para borrar.",
            ephemeral=True
        )

    del dnis[user_id]
    guardar_dnis(dnis)

    await interaction.response.send_message(
        "🗑️ **Tu DNI ha sido eliminado.**",
        ephemeral=True
    )


# ======================================
#  CONFIGURACIÓN — SOLO STAFF AUTORIZADO
# ======================================
ROL_STAFF_ID = 1429893121847853218

# ============================
# ARCHIVO DE SANCIONES
# ============================
RUTA_SANCIONES = "sanciones.json"

def cargar_sanciones():
    if not os.path.exists(RUTA_SANCIONES):
        return {}
    with open(RUTA_SANCIONES, "r", encoding="utf-8") as f:
        return json.load(f)

def guardar_sanciones(data):
    with open(RUTA_SANCIONES, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4, ensure_ascii=False)


# ============================
#     /sancion
# ============================
@tree.command(name="sancion", description="Aplicar una sanción a un usuario. (SOLO STAFF)")
@app_commands.describe(
    usuario="Usuario a sancionar",
    motivo="Motivo de la sanción"
)
async def sancion(interaction: discord.Interaction, usuario: discord.Member, motivo: str):

    # Verificar rol staff
    if ROL_STAFF_ID not in [r.id for r in interaction.user.roles]:
        return await interaction.response.send_message("❌ No tienes permisos.", ephemeral=True)

    sanciones = cargar_sanciones()
    user_id = str(usuario.id)

    sanciones.setdefault(user_id, []).append(motivo)
    guardar_sanciones(sanciones)

    embed = discord.Embed(
        title="🚫 SANCIÓN APLICADA",
        description=(
            f"👤 **Usuario:** {usuario.mention}\n"
            f"🛑 **Staff:** {interaction.user.mention}\n"
            f"📝 **Motivo:** {motivo}"
        ),
        color=discord.Color.red()
    )
    embed.set_thumbnail(url=usuario.display_avatar.url)

    await interaction.response.send_message(embed=embed)

# ============================
#   /quitar_sancion
# ============================
@tree.command(name="quitar_sancion", description="Quita la última sanción. (SOLO STAFF)")
async def quitar_sancion(interaction: discord.Interaction, usuario: discord.Member):

    if ROL_STAFF_ID not in [r.id for r in interaction.user.roles]:
        return await interaction.response.send_message("❌ No tienes permisos.", ephemeral=True)

    sanciones = cargar_sanciones()
    uid = str(usuario.id)

    if uid not in sanciones or len(sanciones[uid]) == 0:
        return await interaction.response.send_message("❌ No tiene sanciones.", ephemeral=True)

    sanciones[uid].pop()
    guardar_sanciones(sanciones)

    embed = discord.Embed(
        title="♻️ SANCIÓN REMOVIDA",
        description=f"Se eliminó la última sanción de {usuario.mention}",
        color=discord.Color.green()
    )
    embed.set_thumbnail(url=usuario.display_avatar.url)
    await interaction.response.send_message(embed=embed)


# ============================
# ARCHIVO DE ADVERTENCIAS
# ============================
RUTA_ADVERTENCIAS = "advertencias.json"

def cargar_advertencias():
    if not os.path.exists(RUTA_ADVERTENCIAS):
        return {}
    with open(RUTA_ADVERTENCIAS, "r", encoding="utf-8") as f:
        return json.load(f)

def guardar_advertencias(data):
    with open(RUTA_ADVERTENCIAS, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4, ensure_ascii=False)

# ============================
#     /advertencia
# ============================
@tree.command(name="advertencia", description="Aplicar advertencia. (SOLO STAFF)")
async def advertencia(interaction: discord.Interaction, usuario: discord.Member, motivo: str):

    if ROL_STAFF_ID not in [r.id for r in interaction.user.roles]:
        return await interaction.response.send_message("❌ No tienes permisos.", ephemeral=True)

    advertencias = cargar_advertencias()
    uid = str(usuario.id)

    advertencias.setdefault(uid, []).append(motivo)
    guardar_advertencias(advertencias)

    embed = discord.Embed(
        title="⚠️ ADVERTENCIA APLICADA",
        description=(
            f"👤 **Usuario:** {usuario.mention}\n"
            f"🟡 **Staff:** {interaction.user.mention}\n"
            f"📝 **Motivo:** {motivo}"
        ),
        color=discord.Color.gold()
    )
    embed.set_thumbnail(url=usuario.display_avatar.url)
    await interaction.response.send_message(embed=embed)

# ============================
#   /quitar_advertencia
# ============================
@tree.command(name="quitar_advertencia", description="Quita la última advertencia. (SOLO STAFF)")
async def quitar_advertencia(interaction: discord.Interaction, usuario: discord.Member):

    if ROL_STAFF_ID not in [r.id for r in interaction.user.roles]:
        return await interaction.response.send_message("❌ No tienes permisos.", ephemeral=True)

    advertencias = cargar_advertencias()
    uid = str(usuario.id)

    if uid not in advertencias or len(advertencias[uid]) == 0:
        return await interaction.response.send_message("❌ No tiene advertencias.", ephemeral=True)

    advertencias[uid].pop()
    guardar_advertencias(advertencias)

    embed = discord.Embed(
        title="♻️ ADVERTENCIA REMOVIDA",
        description=f"Se eliminó la advertencia más reciente de {usuario.mention}",
        color=discord.Color.green()
    )
    embed.set_thumbnail(url=usuario.display_avatar.url)
    await interaction.response.send_message(embed=embed)


# ============================
#        /ban_usuario
# ============================
@tree.command(name="ban_usuario", description="Banear un usuario con motivo. (SOLO STAFF)")
@app_commands.describe(
    usuario="Usuario a banear",
    motivo="Motivo del ban",
    prueba="Imagen opcional (prueba)"
)
async def ban_usuario(interaction: discord.Interaction, usuario: discord.Member, motivo: str, prueba: discord.Attachment = None):

    if ROL_STAFF_ID not in [r.id for r in interaction.user.roles]:
        return await interaction.response.send_message("❌ No tienes permisos.", ephemeral=True)

    embed = discord.Embed(
        title="🔨 USUARIO BANEADO",
        description=(
            f"👤 **Usuario:** {usuario.mention}\n"
            f"🧑‍⚖️ **Staff:** {interaction.user.mention}\n"
            f"📝 **Motivo:** {motivo}"
        ),
        color=discord.Color.red()
    )

    if prueba:
        embed.set_image(url=prueba.url)

    try:
        await usuario.ban(reason=motivo)
        await interaction.response.send_message(embed=embed)
    except Exception as e:
        await interaction.response.send_message(f"❌ Error al banear: `{e}`", ephemeral=True)

# ========================================= 
#       COMANDO / CALIFICAR STAFF
# =========================================

ROL_STAFF = 1392683913754710076  # tu rol autorizado

@tree.command(name="calificar_staff", description="Calificar a un usuario (solo staff autorizado).")
@app_commands.describe(
    usuario="Usuario a calificar",
    nota="Calificación numérica",
    motivo="Motivo o descripción de la calificación"
)
async def calificar(interaction: discord.Interaction, usuario: discord.Member, nota: int, motivo: str):

    # Verificar rol autorizado
    if ROL_STAFF not in [r.id for r in interaction.user.roles]:
        return await interaction.response.send_message(
            "❌ No tienes permiso para usar este comando.",
            ephemeral=True
        )

    embed = discord.Embed(
        title="⭐ CALIFICACIÓN REGISTRADA",
        description=(
            f"👤 **Usuario:** {usuario.mention}\n"
            f"🏅 **Calificado por:** {interaction.user.mention}\n"
            f"📊 **Calificación:** {nota}/10\n"
            f"📝 **Motivo:** {motivo}"
        ),
        color=discord.Color.blue()
    )

    embed.set_thumbnail(url=usuario.display_avatar.url)

    await interaction.response.send_message(embed=embed)

# ============================
# CONFIG
# ============================
ROL_STAFF = 1429893121847853218   # Rol que puede usar comandos de staff
votacion_activa = {
    "mensaje_id": None,
    "meta": None,
    "canal_id": None,
    "votos": 0
}

# ============================
# /votaciones
# ============================
@tree.command(name="votaciones", description="Inicia votaciones para abrir el servidor (solo staff).")
async def votaciones(interaction: discord.Interaction, meta: int):

    if ROL_STAFF not in [r.id for r in interaction.user.roles]:
        return await interaction.response.send_message("❌ No tienes permisos.", ephemeral=True)

    embed = discord.Embed(
        title="🗳️ VOTACIONES – APERTURA DEL SERVIDOR",
        description=(
            f"📢 ¡Las votaciones para abrir el servidor han iniciado!\n\n"
            f"🎯 **Meta de votos:** {meta}\n"
            f"🧮 **Votos actuales:** 0/ {meta}\n\n"
            f"Da tu voto con las reacciones: ✅ = sí, ❌ = no\n"
        ),
        color=discord.Color.yellow()
    )

    mensaje = await interaction.response.send_message(embed=embed)
    msg = await interaction.original_response()

    # Reacciones automáticas
    await msg.add_reaction("✅")
    await msg.add_reaction("❌")
    await msg.add_reaction("🕜")

    # Guardar estado
    votacion_activa["mensaje_id"] = msg.id
    votacion_activa["meta"] = meta
    votacion_activa["canal_id"] = msg.channel.id
    votacion_activa["votos"] = 0


# ============================
# /cerrar_votaciones
# ============================
@tree.command(name="cerrar_votaciones", description="Cierra la votación (solo staff).")
async def cerrar_votaciones(interaction: discord.Interaction):

    if ROL_STAFF not in [r.id for r in interaction.user.roles]:
        return await interaction.response.send_message("❌ No tienes permisos.", ephemeral=True)

    votacion_activa["mensaje_id"] = None
    votacion_activa["meta"] = None
    votacion_activa["canal_id"] = None
    votacion_activa["votos"] = 0

    await interaction.response.send_message("🛑 **Las votaciones han sido cerradas.**")


# ============================
# /abrir_servidor
# ============================
@tree.command(name="abrir_servidor", description="Abre el servidor (solo staff).")
async def abrir_servidor(interaction: discord.Interaction):

    if ROL_STAFF not in [r.id for r in interaction.user.roles]:
        return await interaction.response.send_message("❌ No tienes permisos.", ephemeral=True)

    embed = discord.Embed(
        title="🟢 SERVIDOR ABIERTO",
        description=(
            "📢 **¡El servidor ha sido abierto oficialmente!**\n\n"
            "🎮 Entra a rolear y disfruta del mejor RP.\n"
            "👮 Moderación disponible con **!mod**\n"
            "🔑 Código del servidor: **COLOMBIArp**\n"
            "📞 ping @everyone\n"
        ),
        color=discord.Color.green()
    )

    embed.set_image(url="https://cdn.discordapp.com/icons/1392174567514050783/59959c0a7fc7370dc3d34cfb34804db6.png?size=2048")


    await interaction.response.send_message(embed=embed)


# ============================
# /cerrar_servidor
# ============================
@tree.command(name="cerrar_servidor", description="Cierra el servidor (solo staff).")
async def cerrar_servidor(interaction: discord.Interaction):

    if ROL_STAFF not in [r.id for r in interaction.user.roles]:
        return await interaction.response.send_message("❌ No tienes permisos.", ephemeral=True)

    embed = discord.Embed(
        title="🔴 SERVIDOR CERRADO",
        description=(
            "🚫 **El servidor ha sido cerrado por el staff.**\n\n"
            "⚠️ Mantente atento a futuros anuncios de reapertura."
            f"🧒  {interaction.user}\n"
            "📞 ping @everyone\n"
        ),
        color=discord.Color.red()
    )



    await interaction.response.send_message(embed=embed)

# ============================
#        /entorno
# ============================

@tree.command(name="entorno", description="Genera un entorno RP estilo colombiano.")
@app_commands.describe(
    lugar="Lugar donde ocurre el entorno (ej: 'Carrera 15 con Calle 80')",
    accion="Acción principal (ej: 'Choque', 'Disparos', 'Incendio')",
    descripcion="Descripción detallada del entorno",
    imagen="Evidencia opcional del entorno"
)
async def entorno(
    interaction: discord.Interaction,
    lugar: str,
    accion: str,
    descripcion: str,
    imagen: discord.Attachment = None
):

    embed = discord.Embed(
        title="🌎 ENTORNO – COLOMBIA RP",
        color=discord.Color.orange()
    )

    embed.add_field(name="📍 Lugar", value=f"> {lugar}", inline=False)
    embed.add_field(name="🔥 Acción", value=f"> {accion}", inline=False)
    embed.add_field(name="📝 Descripción", value=f"> {descripcion}", inline=False)
    embed.add_field(
        name="👤 Reportado por",
        value=interaction.user.mention,
        inline=False
    )

    if imagen:
        embed.set_image(url=imagen.url)

    embed.set_thumbnail(url=interaction.user.display_avatar.url)
    embed.set_footer(text="Sistema de Entornos – Colombia RP")

    await interaction.response.send_message(embed=embed)

# ==========================================
#          /registro_vehicular
# ==========================================

@tree.command(
    name="registro_vehicular",
    description="Registra un vehículo en el sistema de tránsito (Colombia RP)."
)
@app_commands.describe(
    propietario="Nombre del propietario del vehículo",
    modelo="Modelo del vehículo",
    placa="Placa del vehículo (ej: ABC-123)",
    soat="¿Tiene SOAT vigente? (Sí/No)",
    foto_vehiculo="Foto del vehículo",
    foto_propietario="Foto del propietario"
)
async def registro_vehicular(
    interaction: discord.Interaction,
    propietario: str,
    modelo: str,
    placa: str,
    soat: str,
    foto_vehiculo: discord.Attachment,
    foto_propietario: discord.Attachment
):

    embed = discord.Embed(
        title="🚗 REGISTRO VEHICULAR – COLOMBIA RP",
        description="Información oficial del vehículo registrado.",
        color=discord.Color.blue()
    )

    embed.add_field(name="👤 Propietario", value=f"> {propietario}", inline=False)
    embed.add_field(name="🚘 Modelo del Vehículo", value=f"> {modelo}", inline=False)
    embed.add_field(name="🔡 Placa", value=f"> {placa}", inline=False)
    embed.add_field(name="📝 SOAT Vigente", value=f"> {soat}", inline=False)

    embed.add_field(
        name="📤 Fotos Registradas",
        value="Vehículo y propietario adjuntos abajo.",
        inline=False
    )

    embed.set_image(url=foto_vehiculo.url)
    embed.set_thumbnail(url=foto_propietario.url)

    embed.set_footer(text="Sistema Nacional de Tránsito – Colombia RP")

    await interaction.response.send_message(embed=embed)


#==============================
#      ALERTA
#==============================

@bot.event
async def on_ready():
    print(f"Bot conectado como {bot.user}")
    await tree.sync()
    print("Slash commands sincronizados.")


@tree.command(name="alerta", description="Activa un nivel de alerta táctico.")
@app_commands.describe(nivel="Selecciona el nivel de alerta")
@app_commands.choices(nivel=[
    app_commands.Choice(name="Roja", value="roja"),
    app_commands.Choice(name="Verde", value="verde"),
    app_commands.Choice(name="Naranja", value="naranja"),
    app_commands.Choice(name="Negra", value="negra"),
])
async def alerta(interaction: discord.Interaction, nivel: app_commands.Choice[str]):

    if nivel.value == "roja":
        mensaje = (
            "🚨🔴 **ALERTA ROJA — NIVEL MÁXIMO**\n"
            "⚠️ *Situación crítica confirmada.*\n"
            "🔥 **Respuesta inmediata autorizada.**\n"
            "⚠️**La criminalidad está fuera de control. Las bandas o grupos delictivos dominan varias zonas, y el caos se apodera de la ciudad.**\n"
            "⚠️**Las autoridades están sobrepasadas y es posible que el gobierno declare estado de emergencia.**\n"
            "📞 **ping @everyone**\n"
        )

    elif nivel.value == "verde":
        mensaje = (
            "🟢✅ **ALERTA VERDE — ZONA CONTROLADA**\n"
            "📍 Área segura.\n"
            "🛡️ Patrullaje preventivo en curso."
        )

    elif nivel.value == "naranja":
        mensaje = (
            "🟠⚠️ **ALERTA NARANJA — RIESGO ELEVADO**\n"
            "🔎 *Actividad sospechosa detectada.*\n"
            "⏳**Equipos en alistamiento táctico.**" 
            "🚨**🔸Se recomienda mantener la calma y seguir las indicaciones de las autoridades.**\n"
            "🚨**🔸Evite transitar por áreas peligrosas o restringidas.**\n"
            "🚨**🔸Mantenga la comunicación abierta con familiares y vecinos.**\n"
            "🚨**🔸Esté atento a próximos comunicados oficiales**\n"
            "📞 **ping  @everyone**\n"
        )

    elif nivel.value == "negra":
        mensaje = (
            "⚫🚨 **ALERTA NEGRA — AMENAZA EXTREMA**\n"
            "🔥 Aislamiento total.\n"
            "💀 **Evacuación inmediata recomendada.**"
        )

    await interaction.response.send_message(mensaje)

## ============================
#        /HORA BOT
# ============================

import os
import datetime
import asyncio
import discord

CANAL_ID = 1428916407373922394
hora_apagado = None


@bot.event
async def on_message(message):
    global hora_apagado

    if message.author.bot:
        return

    content = message.content.lower().strip()

    if content.startswith("/hora_de_bot_apagado"):

        partes = content.split(" ")

        if len(partes) != 2:
            await message.channel.send(
                "❌ Formato incorrecto.\nUso: `/hora_de_bot_apagado HH:MM`"
            )
            return

        hora = partes[1]

        try:
            datetime.datetime.strptime(hora, "%H:%M")
        except ValueError:
            await message.channel.send("❌ Usa una hora válida en formato **HH:MM**.")
            return

        hora_apagado = hora

        embed = discord.Embed(
            title="📢 ANUNCIO OFICIAL",
            description=f"El bot se apagará a las **{hora_apagado}**.\n⚠️ Prepárense.",
            color=0xff0000
        )
        await message.channel.send(embed=embed)

    await bot.process_commands(message)


# ===== SISTEMA DE APAGADO ===== #
async def apagar_bot_tarea():
    await bot.wait_until_ready()
    global hora_apagado

    canal = bot.get_channel(CANAL_ID)

    while True:
        if hora_apagado:
            ahora = datetime.datetime.now().strftime("%H:%M")

            if ahora == hora_apagado:
                embed = discord.Embed(
                    title="🔌 BOT APAGÁNDOSE",
                    description=f"Apagado automático a las **{hora_apagado}**.",
                    color=0x000000,
                )
                if canal:
                    await canal.send(embed=embed)

                await asyncio.sleep(1)
                os._exit(0)

        await asyncio.sleep(15)


# ===== REGISTRO OFICIAL DE TAREA BACKGROUND ===== #
@bot.event
async def setup_hook():
    bot.loop.create_task(apagar_bot_tarea())


## ============================
#        /arrestar
# ============================

ROL_STAFF_ID = 1429937356659495105     # Rol autorizado
ROL_ARRESTADO_ID = 1432549400068100206  # 🔥 Rol que se asignará automáticamente al arrestado


@tree.command(name="arrestar", description="Arresto estilo Policía Nacional de Colombia (RP).")
@app_commands.describe(
    usuario="Usuario detenido",
    oficial="Oficial que realiza el arresto",
    motivo="Motivo del arresto",
    placa="Número de placa del oficial",
    foto="Evidencia opcional (foto)"
)
async def arrestar(
    interaction: discord.Interaction,
    usuario: discord.Member,
    oficial: str,
    motivo: str,
    placa: str,
    foto: discord.Attachment = None
):

    # ============================
    # Verificar rol STAFF
    # ============================
    if ROL_STAFF_ID not in [r.id for r in interaction.user.roles]:
        return await interaction.response.send_message(
            "❌ No tienes permisos para usar este comando.",
            ephemeral=True
        )

    # ============================
    # Asignar rol permanente
    # ============================
    rol_arrestado = interaction.guild.get_role(ROL_ARRESTADO_ID)
    if rol_arrestado:
        await usuario.add_roles(rol_arrestado, reason=f"Arrestado por {interaction.user}")

    # ============================
    # Crear embed
    # ============================
    embed = discord.Embed(
        title="🚔 POLICÍA NACIONAL DE COLOMBIA — ARRESTO",
        color=discord.Color.blue()
    )

    embed.add_field(name="👮 Oficial", value=oficial, inline=True)
    embed.add_field(name="🔢 Placa", value=placa, inline=True)
    embed.add_field(name="🧑‍🦲 Detenido", value=usuario.mention, inline=False)
    embed.add_field(name="📄 Motivo del arresto", value=f"> {motivo}", inline=False)
    embed.add_field(name="🔒 Situación", value="El detenido será puesto a disposición de la autoridad competente.", inline=False)

    if foto:
        embed.set_image(url=foto.url)

    embed.set_thumbnail(url=usuario.display_avatar.url)
    embed.set_footer(text=f"Arresto realizado por {interaction.user}")

    await interaction.response.send_message(embed=embed)


# ============================
#         /multar
# ============================

ROL_STAFF_ID = 1429937356659495105


@tree.command(name="multar", description="Aplica una multa estilo RP Colombia.")
@app_commands.describe(
    usuario="Persona multada",
    oficial="Nombre del oficial",
    placa="Número de placa del oficial",
    razon="Motivo de la multa",
    monto="Valor de la multa (COP)"
)
async def multar(
    interaction: discord.Interaction,
    usuario: discord.Member,
    oficial: str,
    placa: str,
    razon: str,
    monto: int
):

    embed = discord.Embed(
        title="💸 MULTA — POLICÍA NACIONAL DE COLOMBIA",
        color=discord.Color.orange()
    )

    embed.add_field(name="👮 Oficial", value=oficial, inline=True)
    embed.add_field(name="🔢 Placa", value=placa, inline=True)
    embed.add_field(name="🧑‍🦲 Persona multada", value=usuario.mention, inline=False)
    embed.add_field(name="📄 Motivo", value=f"> {razon}", inline=False)
    embed.add_field(name="💰 Valor de la multa", value=f"**${monto:,} COP**", inline=False)

    embed.set_thumbnail(url=usuario.display_avatar.url)
    embed.set_footer(text=f"Multa aplicada por {interaction.user}")

    await interaction.response.send_message(embed=embed)




# ============================
#         /ayuda
# ============================
@tree.command(name="ayuda", description="Muestra todos los comandos disponibles del bot.")
async def ayuda(interaction: discord.Interaction):

    embed = discord.Embed(
        title="📘 MENÚ DE AYUDA — COMANDOS DISPONIBLES",
        description="Aquí tienes la lista completa de comandos organizados por categoría.",
        color=discord.Color.blue()
    )

    # --------------------------
    # CATEGORÍA: VERIFICACIÓN
    # --------------------------
    embed.add_field(
        name="🟢 Verificación",
        value=(
            "**/verificar** — Verificación completa para ingresar.\n"
            "**/crear_dni** — Crea tu DNI estilo RP.\n"
            "**/ver_dni** — Muestra tu DNI.\n"
            "**/borrar_dni** — Borra tu DNI.\n"
        ),
        inline=False
    )

    # --------------------------
    # CATEGORÍA: STAFF
    # --------------------------
    embed.add_field(
        name="🛑 Moderación (Solo Staff)",
        value=(
            "**/sancion** — Aplicar sanción a un usuario.\n"
            "**/quitar_sancion** — Quitar la última sanción.\n"
            "**/advertencia** — Aplicar advertencia.\n"
            "**/quitar_advertencia** — Eliminar advertencia.\n"
        ),
        inline=False
    )

    # --------------------------
    # CATEGORÍA: SERVIDOR
    # --------------------------
    embed.add_field(
        name="🟦 Sistema del Servidor",
        value=(
            "**/votaciones** — Inicia votación para abrir servidor.\n"
            "**/cerrar_votaciones** — Cierra la votación.\n"
            "**/abrir_servidor** — Abre el servidor (staff).\n"
            "**/cerrar_servidor** — Cierra el servidor (staff).\n"
        ),
        inline=False
    )

    # --------------------------
    # CATEGORÍA: POLICÍA / RP
    # --------------------------
    embed.add_field(
        name="🚔 Policía / RP",
        value=(
            "**/arrestar** — Arresto estilo Colombia RP.\n"
            "**/multar** — Multa a un usuario.\n"
        ),
        inline=False
    )

    embed.set_footer(text="Si necesitas agregar más comandos, dímelo y lo actualizo.")

    await interaction.response.send_message(embed=embed, ephemeral=True)


# ============================
#   CUANDO EL BOT ENCIENDE
# ============================
@bot.event
async def on_ready():
    await tree.sync()
    print(f"🟢 BOT CONECTADO COMO: {bot.user}")

 
    
# ============================
#       INICIO DEL BOT
# ============================
bot.run("MTQ0MTUwNzA1MDEzOTE2MDgyMQ.GH_0YJ.yRtM9_iByWsgbjJGiQ-AOBb4KiFYIYD52_vXds")

