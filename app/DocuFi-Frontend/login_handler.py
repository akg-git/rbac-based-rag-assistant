## ------------ ##
### LOGIN PAGE ###
## ------------ ##

import requests
from requests.auth import HTTPBasicAuth
from requests.exceptions import ConnectionError, Timeout, RequestException
import streamlit as st
from roles import fetch_roles
from ui_theme import get_role_badge_html

API_URL = st.secrets.get("BACKEND_URL", "http://localhost:8000")

# Build the absolute path to the image
PRIMARY_LOGO_PATH = "app/assets/images/docufi_primary_1024.png"


def _get_demo_credentials() -> dict[str, tuple[str, str]]:
    """Load demo credentials from Streamlit secrets when DEMO_MODE is enabled."""
    try:
        if not st.secrets.get("DEMO_MODE", False):
            return {}
        raw_creds = st.secrets.get("DEMO_CREDENTIALS", {})
        parsed: dict[str, tuple[str, str]] = {}
        for role_label, pair in raw_creds.items():
            if isinstance(pair, (list, tuple)) and len(pair) == 2:
                parsed[str(role_label)] = (str(pair[0]), str(pair[1]))
        return parsed
    except Exception:
        return {}


def _fill_demo_credentials(username: str, password: str) -> None:
    """Populate login form fields with selected demo credentials."""
    st.session_state["user_name"] = username
    st.session_state["pass_word"] = password
    st.session_state["login_error"] = None
    st.session_state["demo_accounts_popover"] = False

def login_page():
    """
    Renders an enterprise-grade centered login screen for RAG Assistant.
    """
    # Centered container layout using columns
    _, col_center, _ = st.columns([1, 1.8, 1])

    with col_center:
        
        with st.container(horizontal_alignment="center"):
            st.image(PRIMARY_LOGO_PATH, width=120)

        st.markdown(
            """
            <div style="display: flex; align-items: center; gap: 10px; margin-bottom: 1rem;">
                <div>
                    <h1 style="margin: 0; font-size: 1.75rem; font-weight: 700; width: max-content;">
                        DocuFi - Natural Language to Enterprise Insights
                    </h1>
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

        with st.container(border=True):
            st.markdown("#### Sign In to Your Account")
            st.caption("Managed by your Organization Admin (C-Level). Self-registration is disabled.")

            # Display persistent error message if it exists
            if "login_error" in st.session_state and st.session_state.login_error:
                st.error(st.session_state.login_error)

            username = st.text_input(
                "Username",
                placeholder="Enter your username",
                key="user_name"
            ).strip()

            password = st.text_input(
                "Password",
                type="password",
                placeholder="Enter your password",
                key="pass_word"
            ).strip()

            st.write("")
            login_clicked = st.button(" Sign In ", key="login_btn", use_container_width=True)

            if login_clicked:
                if not username or not password:
                    st.session_state.login_error = "⚠️ Please enter both username and password."
                    st.rerun()

                st.session_state.login_error = None

                try:
                    with st.spinner("Authenticating with enterprise server..."):
                        res = requests.get(
                            f"{API_URL}/login",
                            auth=HTTPBasicAuth(username, password),
                            timeout=10
                        )

                    if res.status_code == 200:
                        data = res.json()
                        st.session_state.auth = (username, password)
                        st.session_state.username = username
                        st.session_state.password = password
                        st.session_state.role = data.get("role", "General")
                        
                        # Pre-fetch roles for C-Level admins
                        st.session_state.roles = fetch_roles(API_URL, st.session_state.auth)
                        st.session_state.page = "main"

                        return {
                            "success": True,
                            "username": username,
                            "password": password,
                            "role": data.get("role", "General"),
                            "page": "main"
                        }

                    elif res.status_code == 401:
                        st.session_state.login_error = "❌ Invalid Username or Password. Please check your credentials."
                        st.rerun()

                    else:
                        try:
                            error_detail = res.json().get("detail", "Login failed")
                            st.session_state.login_error = f"❌ Login failed: {error_detail}"
                        except Exception:
                            st.session_state.login_error = f"❌ Login failed with status code {res.status_code}"
                        st.rerun()

                except (ConnectionError, Timeout):
                    st.session_state.login_error = (
                        "❌ Cannot connect to backend server. ❌ Connection failed. Ensure the FastAPI backend is running."
                    )
                    st.rerun()

                except RequestException as e:
                    st.session_state.login_error = f"❌ Network error: {str(e)}"
                    st.rerun()

                except Exception as e:
                    st.session_state.login_error = f"❌ An unexpected error occurred: {str(e)}"
                    st.rerun()

            demo_creds = _get_demo_credentials()
            if demo_creds:
                with st.popover(
                    "🔑 Demo Sandbox Accounts",
                    key="demo_accounts_popover",
                    on_change="rerun",
                    width="stretch",
                ):
                    st.caption("Select an admin-provisioned demo credentials and test RBAC boundaries 😊")
                    for role_label, (demo_user, demo_pass) in demo_creds.items():
                        col_info, col_btn = st.columns([3.5, 1])
                        with col_info:
                            st.markdown(
                                f'{get_role_badge_html(role_label)} &nbsp; `{demo_user}` / `{demo_pass}`',
                                unsafe_allow_html=True,
                            )
                        with col_btn:
                            st.button(
                                "Use",
                                key=f"demo_fill_{role_label}",
                                use_container_width=True,
                                on_click=_fill_demo_credentials,
                                args=(demo_user, demo_pass),
                            )

        # Security & RBAC informational footer
        st.markdown(
            """
            <div style="text-align: center; margin-top: 1.5rem; font-size: 0.78rem; color: #64748b;">
                🔒 Secured by Role-Based Access Control (RBAC) & End-to-End Audit Logging
            </div>
            """,
            unsafe_allow_html=True
        )

    return None