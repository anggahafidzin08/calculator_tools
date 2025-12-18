import os, sys
import json

# Add parent directory into sys.path
parent_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.append(parent_dir)

from modules.google_api import SheetsAPI

def get_absolute_path(relative_path: str) -> str:
    return os.path.join(parent_dir, relative_path)

def get_gsheet_instance():
    """
    Load environment variables for:
    - Local development (.env)
    - Streamlit Community Cloud (st.secrets)
    """
    try:
        import streamlit as st
        is_streamlit = True
        
    except ImportError:
        is_streamlit = False

    # Case 1: Streamlit Cloud
    if hasattr(st, "secrets") and st.secrets['env'].lower() == "production":
        try:
            gsheet = SheetsAPI(credentials_json=st.secrets["sa_creds"], scopes=[st.secrets["scopes"]])
        except Exception as e:
            print(f"Error creating SheetsAPI instance: {e}")

    # Case 2: Local development
    else:
        try:
            # Getting GoogleAPI Service Account
            with open(get_absolute_path(st.secrets["service_account_file"]), 'r') as sa_file:
                sa_cred = json.load(sa_file)
            gsheet = SheetsAPI(credentials_json = sa_cred, scopes=[st.secrets["scopes"]])

        except ImportError:
            pass
    
    return gsheet