
import requests
import streamlit as st

BASE_URL = "http://127.0.0.1:8000"


def get_headers():
    token = st.session_state.get("token")
    return {"Authorization": f"Bearer {token}"}


def register_organization(name, email, admin_name, admin_email, password):
    return requests.post(
        f"{BASE_URL}/organizations/register",
        json={
            "name": name,
            "email": email,
            "admin_name": admin_name,
            "admin_email": admin_email,
            "password": password
        },
        timeout=30
    )


def login_user(email, password):
    return requests.post(
        f"{BASE_URL}/auth/login",
        json={"email": email, "password": password},
        timeout=30
    )


def register_member(name, email, password):
    return requests.post(
        f"{BASE_URL}/auth/members",
        headers=get_headers(),
        json={
            "name": name,
            "email": email,
            "password": password
        },
        timeout=30
    )


def get_profile():
    return requests.get(
        f"{BASE_URL}/auth/me",
        headers=get_headers(),
        timeout=30
    )


def upload_pdf(file):
    return requests.post(
        f"{BASE_URL}/documents/upload",
        headers=get_headers(),
        files={
            "file": (
                file.name,
                file.getvalue(),
                "application/pdf"
            )
        },
        timeout=120
    )


def get_documents():
    return requests.get(
        f"{BASE_URL}/documents/",
        headers=get_headers(),
        timeout=30
    )


def delete_document(filename):
    return requests.delete(
        f"{BASE_URL}/documents/{filename}",
        headers=get_headers(),
        timeout=30
    )


def send_question(question):
    return requests.post(
        f"{BASE_URL}/chat/",
        headers=get_headers(),
        json={"question": question},
        timeout=120
    )


def get_chat_history():
    return requests.get(
        f"{BASE_URL}/chat/history",
        headers=get_headers(),
        timeout=30
    )


# New: get companies for the public chatbot
def get_public_organizations():
    return requests.get(
        f"{BASE_URL}/organizations/public",
        timeout=30
    )


# New: ask questions without customer login
def send_public_question(organization_id, question):
    return requests.post(
        f"{BASE_URL}/chat/public",
        json={
            "organization_id": organization_id,
            "question": question
        },
        timeout=180
    )
