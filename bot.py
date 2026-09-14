import discord
from discord.ext import commands
from discord.ui import Button, View, Modal, TextInput

from dotenv import load_dotenv

import os
import io
import json
import qrcode


# =========================================================
# CONFIGURATION
# =========================================================

load_dotenv()

TOKEN = os.getenv("DISCORD_TOKEN")


# =========================================================
# ID DES SALONS
# =========================================================

QR_CHANNEL_ID = 1548088786263736436

WALLET_CHANNEL_ID = 1548088785999241284

NOTIF_CHANNEL_ID = 1548859837759225926


# =========================================================
# FICHIER WALLETS
# =========================================================

WALLETS_FILE = "wallets.json"


# =========================================================
# BOT
# =========================================================

intents = discord.Intents.all()

bot = commands.Bot(
    command_prefix="!",
    intents=intents
)


# =========================================================
# =========================================================
#                    SYSTÈME QR CODE
# =========================================================
# =========================================================


COULEURS = [
    ("Rouge", (255, 0, 0)),
    ("Rose", (255, 0, 255)),
    ("Cyan", (0, 220, 255)),
    ("Vert", (0, 255, 0)),
    ("Jaune", (255, 255, 0)),
    ("Orange", (255, 140, 0)),
    ("Violet", (140, 0, 255)),
    ("Bleu", (0, 100, 255)),
    ("Rose clair", (255, 50, 100)),
    ("Vert clair", (100, 255, 200))
]


# =========================================================
# GÉNÉRER UN QR CODE
# =========================================================

def generer_qr(url, couleur, fond):

    qr = qrcode.QRCode(
        version=None,
        error_correction=qrcode.constants.ERROR_CORRECT_H,
        box_size=15,
        border=4
    )

    qr.add_data(url)

    qr.make(
        fit=True
    )

    image = qr.make_image(
        fill_color=couleur,
        back_color=fond
    ).convert("RGB")

    image = image.resize(
        (1000, 1000)
    )

    return image


# =========================================================
# GÉNÉRER UN QR AVEC DÉGRADÉ
# =========================================================

def generer_qr_degrade(
    url,
    couleur1,
    couleur2
):

    qr = qrcode.QRCode(
        version=None,
        error_correction=qrcode.constants.ERROR_CORRECT_H,
        box_size=15,
        border=4
    )

    qr.add_data(url)

    qr.make(
        fit=True
    )

    image = qr.make_image(
        fill_color="black",
        back_color="white"
    ).convert("RGB")

    largeur, hauteur = image.size

    resultat = image.copy()

    pixels_qr = image.load()
    pixels_resultat = resultat.load()

    for y in range(hauteur):

        ratio = y / max(
            hauteur - 1,
            1
        )

        r = int(
            couleur1[0] * (1 - ratio)
            + couleur2[0] * ratio
        )

        g = int(
            couleur1[1] * (1 - ratio)
            + couleur2[1] * ratio
        )

        b = int(
            couleur1[2] * (1 - ratio)
            + couleur2[2] * ratio
        )

        for x in range(largeur):

            qr_r, qr_g, qr_b = pixels_qr[x, y]

            if (
                qr_r < 100
                and qr_g < 100
                and qr_b < 100
            ):

                pixels_resultat[x, y] = (
                    r,
                    g,
                    b
                )

            else:

                pixels_resultat[x, y] = (
                    255,
                    255,
                    255
                )

    resultat = resultat.resize(
        (1000, 1000)
    )

    return resultat


# =========================================================
# IMAGE → FICHIER DISCORD
# =========================================================

def image_to_file(
    image,
    filename
):

    buffer = io.BytesIO()

    image.save(
        buffer,
        format="PNG"
    )

    buffer.seek(0)

    return discord.File(
        buffer,
        filename=filename
    )


# =========================================================
# BOUTON REJETER
# =========================================================

class RejectButton(Button):

    def __init__(self):

        super().__init__(
            label="Rejeter",
            style=discord.ButtonStyle.secondary,
            emoji="✖️"
        )

    async def callback(
        self,
        interaction: discord.Interaction
    ):

        try:

            await interaction.message.delete()

        except Exception as e:

            print(
                "Erreur suppression :",
                e
            )


# =========================================================
# VIEW REJETER
# =========================================================

class LotRejectView(View):

    def __init__(self):

        super().__init__(
            timeout=None
        )

        self.add_item(
            RejectButton()
        )


# =========================================================
# ENVOYER UN LOT DE QR
# =========================================================

async def envoyer_lot(
    interaction,
    images,
    titres,
    nom_lot,
    description
):

    fichiers = []

    for image, nom_fichier in images:

        fichier = image_to_file(
            image,
            nom_fichier
        )

        fichiers.append(
            fichier
        )

    embed = discord.Embed(
        title=nom_lot,
        description=description,
        color=discord.Color.blurple()
    )

    await interaction.followup.send(
        embed=embed,
        files=fichiers,
        view=LotRejectView(),
        ephemeral=True
    )


# =========================================================
# MODAL QR
# =========================================================

class QRModal(Modal):

    def __init__(self):

        super().__init__(
            title="Générateur de QR Codes"
        )

        self.lien = TextInput(
            label="Lien TikTok",
            placeholder="https://www.tiktok.com/@...",
            required=True,
            max_length=500
        )

        self.add_item(
            self.lien
        )

    async def on_submit(
        self,
        interaction: discord.Interaction
    ):

        url = self.lien.value.strip()

        if not (
            url.startswith("http://")
            or url.startswith("https://")
        ):

            await interaction.response.send_message(
                "❌ Le lien doit commencer par "
                "`http://` ou `https://`.",
                ephemeral=True
            )

            return

        await interaction.response.send_message(
            "⏳ Génération de tes QR codes...",
            ephemeral=True
        )

        try:

            # =================================================
            # LOT 1 — FOND BLANC
            # =================================================

            images_blanc = []

            for nom, couleur in COULEURS:

                image = generer_qr(
                    url,
                    couleur,
                    "white"
                )

                images_blanc.append(
                    (
                        image,
                        f"QR_Fond_Blanc_{nom}.png"
                    )
                )

            await envoyer_lot(
                interaction,
                images_blanc,
                None,
                "⚪ QR CODES — FOND BLANC",
                (
                    "Voici les **10 QR codes avec fond blanc**.\n\n"
                    "Chaque QR est un fichier séparé."
                )
            )


            # =================================================
            # LOT 2 — FOND NOIR
            # =================================================

            images_noir = []

            for nom, couleur in COULEURS:

                image = generer_qr(
                    url,
                    couleur,
                    "black"
                )

                images_noir.append(
                    (
                        image,
                        f"QR_Fond_Noir_{nom}.png"
                    )
                )

            await envoyer_lot(
                interaction,
                images_noir,
                None,
                "⚫ QR CODES — FOND NOIR",
                (
                    "Voici les **10 QR codes avec fond noir**.\n\n"
                    "Chaque QR est un fichier séparé."
                )
            )


            # =================================================
            # LOT 3 — DÉGRADÉS
            # =================================================

            configurations = [

                (
                    "Rouge_Jaune",
                    "Rouge → Jaune",
                    (255, 0, 0),
                    (255, 255, 0)
                ),

                (
                    "Rose_Cyan",
                    "Rose → Cyan",
                    (255, 0, 255),
                    (0, 255, 255)
                ),

                (
                    "Vert_Bleu",
                    "Vert → Bleu",
                    (0, 255, 0),
                    (0, 100, 255)
                ),

                (
                    "Orange_Rose",
                    "Orange → Rose",
                    (255, 140, 0),
                    (255, 0, 255)
                ),

                (
                    "Violet_Cyan",
                    "Violet → Cyan",
                    (140, 0, 255),
                    (0, 255, 255)
                )

            ]

            images_degrades = []

            for (
                nom_fichier,
                nom_affichage,
                couleur1,
                couleur2
            ) in configurations:

                image = generer_qr_degrade(
                    url,
                    couleur1,
                    couleur2
                )

                images_degrades.append(
                    (
                        image,
                        f"QR_Degrade_{nom_fichier}.png"
                    )
                )

            await envoyer_lot(
                interaction,
                images_degrades,
                None,
                "🌈 QR CODES — DÉGRADÉS",
                (
                    "Voici les **5 QR codes avec dégradé**.\n\n"
                    "Chaque QR est un fichier séparé."
                )
            )


            # =================================================
            # FIN QR
            # =================================================

            await interaction.followup.send(
                "✅ **Terminé !**\n\n"
                "**3 lots de QR codes** ont été générés.\n\n"
                "⚪ 10 QR fond blanc\n"
                "⚫ 10 QR fond noir\n"
                "🌈 5 QR dégradés\n\n"
                "Chaque QR reste téléchargeable séparément.",
                ephemeral=True
            )

        except Exception as e:

            print(
                "================================"
            )

            print(
                "ERREUR QR :",
                e
            )

            print(
                "================================"
            )

            try:

                await interaction.followup.send(
                    "❌ Une erreur est survenue "
                    "pendant la génération des QR codes.",
                    ephemeral=True
                )

            except:

                pass


# =========================================================
# BOUTON GÉNÉRER QR
# =========================================================

class QRButton(Button):

    def __init__(self):

        super().__init__(
            label="Générer un QR code",
            style=discord.ButtonStyle.primary,
            emoji="🔲",
            custom_id="generer_qr"
        )

    async def callback(
        self,
        interaction: discord.Interaction
    ):

        await interaction.response.send_modal(
            QRModal()
        )


# =========================================================
# PANNEAU QR
# =========================================================

class QRView(View):

    def __init__(self):

        super().__init__(
            timeout=None
        )

        self.add_item(
            QRButton()
        )


# =========================================================
# =========================================================
#                 SYSTÈME ADRESSE CRYPTO
# =========================================================
# =========================================================


# =========================================================
# CHARGER LES WALLETS
# =========================================================

def charger_wallets():

    if not os.path.exists(
        WALLETS_FILE
    ):

        return {}

    try:

        with open(
            WALLETS_FILE,
            "r",
            encoding="utf-8"
        ) as f:

            return json.load(f)

    except Exception as e:

        print(
            "Erreur lecture wallets.json :",
            e
        )

        return {}


# =========================================================
# SAUVEGARDER LES WALLETS
# =========================================================

def sauvegarder_wallets(
    wallets
):

    with open(
        WALLETS_FILE,
        "w",
        encoding="utf-8"
    ) as f:

        json.dump(
            wallets,
            f,
            ensure_ascii=False,
            indent=4
        )


# =========================================================
# VALIDATION SOLANA
# =========================================================

BASE58_ALPHABET = (
    "123456789ABCDEFGHJKLMNPQRSTUVWXYZ"
    "abcdefghijkmnopqrstuvwxyz"
)


def base58_decode(
    value
):

    number = 0

    for char in value:

        if char not in BASE58_ALPHABET:

            raise ValueError(
                "Caractère Base58 invalide"
            )

        number = (
            number * 58
            + BASE58_ALPHABET.index(char)
        )

    raw = b""

    if number > 0:

        raw = number.to_bytes(
            (number.bit_length() + 7) // 8,
            "big"
        )

    leading_zeros = 0

    for char in value:

        if char == "1":

            leading_zeros += 1

        else:

            break

    return (
        b"\x00" * leading_zeros
        + raw
    )


def adresse_solana_valide(
    adresse
):

    adresse = adresse.strip()

    if not 32 <= len(adresse) <= 44:

        return False

    try:

        decoded = base58_decode(
            adresse
        )

        return len(decoded) == 32

    except:

        return False


# =========================================================
# MODAL WALLET
# =========================================================

class WalletModal(Modal):

    def __init__(
        self,
        redefinir=False
    ):

        super().__init__(
            title=(
                "💰 Redéfinir ma wallet"
                if redefinir
                else "💰 Définir ma wallet"
            )
        )

        self.redefinir = redefinir

        self.wallet = TextInput(
            label="Adresse Solana",
            placeholder="Colle ton adresse Solana ici...",
            required=True,
            max_length=100,
            style=discord.TextStyle.short
        )

        self.add_item(
            self.wallet
        )


    async def on_submit(
        self,
        interaction: discord.Interaction
    ):

        nouvelle_wallet = (
            self.wallet.value.strip()
        )


        # =====================================================
        # VALIDATION
        # =====================================================

        if not adresse_solana_valide(
            nouvelle_wallet
        ):

            await interaction.response.send_message(
                "❌ **Adresse Solana invalide.**\n\n"
                "Vérifie que tu as bien copié une adresse "
                "Solana complète.",
                ephemeral=True
            )

            return


        # =====================================================
        # CHARGEMENT
        # =====================================================

        wallets = charger_wallets()

        user_id = str(
            interaction.user.id
        )


        # =====================================================
        # ENREGISTREMENT
        # =====================================================

        wallets[user_id] = {

            "username": str(
                interaction.user
            ),

            "display_name": (
                interaction.user.display_name
            ),

            "wallet": nouvelle_wallet
        }

        sauvegarder_wallets(
            wallets
        )


        # =====================================================
        # SALON NOTIF-ADRESSE
        # =====================================================

        notif_channel = bot.get_channel(
            NOTIF_CHANNEL_ID
        )

        if notif_channel:

            # -------------------------------------------------
            # PREMIÈRE DÉFINITION
            # -------------------------------------------------

            if not self.redefinir:

                titre = "💰 Wallet enregistrée"

                couleur = discord.Color.green()

            # -------------------------------------------------
            # REDÉFINITION
            # -------------------------------------------------

            else:

                titre = "💰 Wallet redéfinie"

                couleur = discord.Color.orange()


            embed = discord.Embed(
                title=titre,
                color=couleur
            )

            embed.add_field(
                name="👤 Membre",
                value=interaction.user.mention,
                inline=False
            )

            embed.add_field(
                name="💳 Adresse",
                value=f"`{nouvelle_wallet}`",
                inline=False
            )

            try:

                await notif_channel.send(
                    embed=embed
                )

            except Exception as e:

                print(
                    "Erreur notification wallet :",
                    e
                )

        else:

            print(
                "Salon notif-adresse introuvable :",
                NOTIF_CHANNEL_ID
            )


        # =====================================================
        # PAS DE MESSAGE DE CONFIRMATION
        # =====================================================

        await interaction.response.defer(
            ephemeral=True
        )


# =========================================================
# BOUTON DÉFINIR MA WALLET
# =========================================================

class DefineWalletButton(Button):

    def __init__(self):

        super().__init__(
            label="Définir ma wallet",
            style=discord.ButtonStyle.primary,
            emoji="💰",
            custom_id="wallet_define"
        )


    async def callback(
        self,
        interaction: discord.Interaction
    ):

        await interaction.response.send_modal(
            WalletModal(
                redefinir=False
            )
        )


# =========================================================
# BOUTON AFFICHER MA WALLET
# =========================================================

class ShowWalletButton(Button):

    def __init__(self):

        super().__init__(
            label="Afficher ma wallet",
            style=discord.ButtonStyle.secondary,
            emoji="👁️",
            custom_id="wallet_show"
        )


    async def callback(
        self,
        interaction: discord.Interaction
    ):

        wallets = charger_wallets()

        user_id = str(
            interaction.user.id
        )

        data = wallets.get(
            user_id
        )


        # =====================================================
        # PAS DE WALLET
        # =====================================================

        if not data:

            await interaction.response.send_message(
                "❌ **Tu n'as aucune wallet enregistrée.**\n\n"
                "Clique sur **💰 Définir ma wallet** "
                "pour commencer.",
                ephemeral=True
            )

            return


        # =====================================================
        # AFFICHAGE WALLET
        # =====================================================

        embed = discord.Embed(
            title="💰 Ma wallet",
            description=(
                "Voici l'adresse crypto actuellement "
                "enregistrée."
            ),
            color=discord.Color.orange()
        )

        embed.add_field(
            name="🌐 Réseau",
            value="Solana",
            inline=True
        )

        embed.add_field(
            name="💳 Adresse",
            value=f"`{data['wallet']}`",
            inline=False
        )

        embed.add_field(
            name="🔐 Confidentialité",
            value=(
                "Cette information est visible uniquement "
                "par toi."
            ),
            inline=False
        )

        embed.set_footer(
            text="Neptune Threads • Paiements"
        )


        await interaction.response.send_message(
            embed=embed,
            view=RedefineWalletView(),
            ephemeral=True
        )


# =========================================================
# BOUTON REDÉFINIR MA WALLET
# =========================================================

class RedefineWalletButton(Button):

    def __init__(self):

        super().__init__(
            label="Redéfinir ma wallet",
            style=discord.ButtonStyle.primary,
            emoji="🔄",
            custom_id="wallet_redefine"
        )


    async def callback(
        self,
        interaction: discord.Interaction
    ):

        await interaction.response.send_modal(
            WalletModal(
                redefinir=True
            )
        )


# =========================================================
# VIEW REDÉFINIR
# =========================================================

class RedefineWalletView(View):

    def __init__(self):

        super().__init__(
            timeout=None
        )

        self.add_item(
            RedefineWalletButton()
        )


# =========================================================
# VIEW PRINCIPALE WALLET
# =========================================================

class WalletView(View):

    def __init__(self):

        super().__init__(
            timeout=None
        )

        self.add_item(
            DefineWalletButton()
        )

        self.add_item(
            ShowWalletButton()
        )


# =========================================================
# COMMANDE !SETUPWALLET
# =========================================================

@bot.command()
@commands.has_permissions(
    administrator=True
)
async def setupwallet(
    ctx
):

    if ctx.channel.id != WALLET_CHANNEL_ID:

        await ctx.send(
            "❌ Utilise cette commande dans "
            "le salon #adresse-crypto."
        )

        return


    embed = discord.Embed(
        title="💰 Adresse Crypto",
        description=(
            "Bienvenue dans votre espace de gestion "
            "des paiements.\n\n"

            "Vous devez enregistrer une adresse "
            "**Solana** afin de recevoir vos paiements.\n\n"

            "**💰 Définir ma wallet**\n"
            "Enregistre ton adresse Solana.\n\n"

            "**👁️ Afficher ma wallet**\n"
            "Consulte l'adresse actuellement enregistrée.\n\n"

            "Si tu souhaites modifier ton adresse, "
            "utilise **🔄 Redéfinir ma wallet**.\n\n"

            "⚠️ **Attention**\n"
            "Vérifie toujours ton adresse avant de "
            "l'enregistrer."
        ),
        color=discord.Color.orange()
    )

    embed.set_footer(
        text="Neptune Threads • Paiements"
    )

    await ctx.send(
        embed=embed,
        view=WalletView()
    )


# =========================================================
# ERREUR SETUP WALLET
# =========================================================

@setupwallet.error
async def setupwallet_error(
    ctx,
    error
):

    if isinstance(
        error,
        commands.MissingPermissions
    ):

        await ctx.send(
            "❌ Tu dois être administrateur "
            "pour utiliser cette commande."
        )


# =========================================================
# COMMANDE !SETUPQR
# =========================================================

@bot.command()
@commands.has_permissions(
    administrator=True
)
async def setupqr(
    ctx
):

    if ctx.channel.id != QR_CHANNEL_ID:

        await ctx.send(
            "❌ Utilise cette commande dans "
            "le salon #qr-codes."
        )

        return


    embed = discord.Embed(
        title="🔵 Générateur de QR Codes",
        description=(
            "Cliquez sur le bouton ci-dessous "
            "pour générer vos QR codes personnalisés.\n\n"

            "⚪ **10 QR avec fond blanc**\n"
            "⚫ **10 QR avec fond noir**\n"
            "🌈 **5 QR avec dégradés**\n\n"

            "Chaque QR reste un fichier indépendant."
        ),
        color=discord.Color.blurple()
    )

    await ctx.send(
        embed=embed,
        view=QRView()
    )


# =========================================================
# ERREUR SETUP QR
# =========================================================

@setupqr.error
async def setupqr_error(
    ctx,
    error
):

    if isinstance(
        error,
        commands.MissingPermissions
    ):

        await ctx.send(
            "❌ Tu dois être administrateur "
            "pour utiliser cette commande."
        )


# =========================================================
# BOT READY
# =========================================================

@bot.event
async def on_ready():

    print(
        "================================"
    )

    print(
        "Bot allumé"
    )

    print(
        f"Connecté en tant que : {bot.user}"
    )

    print(
        "================================"
    )


    # =====================================================
    # VUES QR
    # =====================================================

    bot.add_view(
        QRView()
    )


    # =====================================================
    # VUES WALLET
    # =====================================================

    bot.add_view(
        WalletView()
    )

    bot.add_view(
        RedefineWalletView()
    )


# =========================================================
# MESSAGE
# =========================================================

@bot.event
async def on_message(
    message
):

    if message.author.bot:

        return

    contenu = message.content.lower()


    # =====================================================
    # TEST BONJOUR
    # =====================================================

    if contenu == "bonjour":

        try:

            await message.author.send(
                "Comment tu vas ?"
            )

        except:

            pass


    # =====================================================
    # TEST BIENVENUE
    # =====================================================

    if contenu == "bienvenue":

        welcome_channel = bot.get_channel(
            1536167673451257947
        )

        if welcome_channel:

            await welcome_channel.send(
                "Bienvenue 👋"
            )


    # =====================================================
    # COMMANDES
    # =====================================================

    await bot.process_commands(
        message
    )


# =========================================================
# LANCEMENT
# =========================================================

if not TOKEN:

    print(
        "❌ DISCORD_TOKEN est introuvable "
        "dans le fichier .env"
    )

else:

    print(
        "Lancement du bot..."
    )

    bot.run(
        TOKEN
    )
