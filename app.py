import streamlit as st
import pandas as pd
from datetime import datetime
import os

# -------------------------
# FICHIERS
# -------------------------
USERS_FILE = "users.csv"
STOCK_FILE = "stock.csv"
VENTES_FILE = "ventes.csv"

# -------------------------
# INIT
# -------------------------
def init_files():
    if not os.path.exists(USERS_FILE):
        pd.DataFrame(columns=["email","password"]).to_csv(USERS_FILE, index=False)
    if not os.path.exists(STOCK_FILE):
        pd.DataFrame(columns=["produit","quantite","prix","utilisateur"]).to_csv(STOCK_FILE, index=False)
    if not os.path.exists(VENTES_FILE):
        pd.DataFrame(columns=["produit","prix_total","date","utilisateur"]).to_csv(VENTES_FILE, index=False)

init_files()

# -------------------------
# USERS
# -------------------------
def charger_users():
    return pd.read_csv(USERS_FILE)

def ajouter_user(email, password):
    df = charger_users()
    new = pd.DataFrame([{"email": email, "password": password}])
    df = pd.concat([df, new], ignore_index=True)
    df.to_csv(USERS_FILE, index=False)

# -------------------------
# STOCK
# -------------------------
def charger_stock():
    return pd.read_csv(STOCK_FILE)

def enregistrer_stock(df):
    df.to_csv(STOCK_FILE, index=False)

def ajouter_stock(produit, quantite, prix, utilisateur):
    df = charger_stock()
    new = pd.DataFrame([{
        "produit": produit,
        "quantite": quantite,
        "prix": prix,
        "utilisateur": utilisateur
    }])
    df = pd.concat([df, new], ignore_index=True)
    enregistrer_stock(df)

# -------------------------
# VENTE
# -------------------------
def charger_ventes():
    return pd.read_csv(VENTES_FILE)

def ajouter_vente(produit, prix, utilisateur):
    df = charger_ventes()
    new = pd.DataFrame([{
        "produit": produit,
        "prix_total": prix,
        "date": datetime.now(),
        "utilisateur": utilisateur
    }])
    df = pd.concat([df, new], ignore_index=True)
    df.to_csv(VENTES_FILE, index=False)

# -------------------------
# SESSION
# -------------------------
if "login" not in st.session_state:
    st.session_state.login = False

# -------------------------
# LOGIN
# -------------------------
if not st.session_state.login:
    st.title("🔐 MonMagasin")

    choix = st.selectbox("Choisir", ["Se connecter", "Créer un compte"])
    email = st.text_input("Email")
    password = st.text_input("Mot de passe", type="password")

    if choix == "Créer un compte":
        if st.button("Créer"):
            ajouter_user(email, password)
            st.success("Compte créé")

    if choix == "Se connecter":
        if st.button("Connexion"):
            df = charger_users()
            user = df[(df["email"] == email) & (df["password"] == password)]
            if not user.empty:
                st.session_state.login = True
                st.session_state.email = email
                st.rerun()
            else:
                st.error("Erreur identifiants")

    st.stop()

# -------------------------
# APP
# -------------------------
st.title("📦 MonMagasin")

menu = ["Stock", "Vente", "Bilan"]
choix = st.sidebar.selectbox("Menu", menu)

# -------------------------
# STOCK
# -------------------------
if choix == "Stock":
    st.subheader("Ajouter produit")

    produit = st.text_input("Nom produit")
    quantite = st.number_input("Quantité", min_value=0)
    prix = st.number_input("Prix", min_value=0)

    if st.button("Ajouter"):
        ajouter_stock(produit, quantite, prix, st.session_state.email)
        st.success("Produit ajouté")

    st.subheader("Stock")
    df = charger_stock()
    df_user = df[df["utilisateur"] == st.session_state.email]
    st.dataframe(df_user)

# -------------------------
# VENTE
# -------------------------
elif choix == "Vente":
    st.subheader("Vente rapide")

    df = charger_stock()
    df_user = df[df["utilisateur"] == st.session_state.email]

    if df_user.empty:
        st.warning("Aucun produit")
    else:
        for i, row in df_user.iterrows():
            col1, col2 = st.columns([3,1])

            with col1:
                st.write(f"{row['produit']} (Stock: {row['quantite']})")

            with col2:
                if st.button("Vendre", key=i):
                    if row["quantite"] > 0:
                        ajouter_vente(row["produit"], row["prix"], st.session_state.email)
                        df.loc[i, "quantite"] -= 1
                        enregistrer_stock(df)
                        st.success("Vente faite")
                        st.rerun()
                    else:
                        st.error("Stock vide")

# -------------------------
# BILAN
# -------------------------
elif choix == "Bilan":
    st.subheader("Bilan du jour")

    df = charger_ventes()
    df_user = df[df["utilisateur"] == st.session_state.email]

    total = df_user["prix_total"].sum()
    st.write(f"💰 Total théorique: {total}")

    argent = st.number_input("Argent réel")

    if st.button("Comparer"):
        ecart = argent - total
        st.write(f"Écart: {ecart}")

        if ecart == 0:
            st.success("OK")
        else:
            st.error("Problème détecté")