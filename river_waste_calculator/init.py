from dotenv import load_dotenv
import os, sys
import yaml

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
        
        # Load environment variables
        load_dotenv()
    except ImportError:
        is_streamlit = False

    # Case 1: Streamlit Cloud
    if hasattr(st, "secrets") and os.environ.get("ENV") == "production":
        for key, value in st.secrets.items():
            if isinstance(value, dict):
                # flatten nested secrets
                for sub_key, sub_value in value.items():
                    os.environ[sub_key.upper()] = str(sub_value)
            else:
                os.environ[key.upper()] = str(value)

    # Case 2: Local development
    else:
        try:

            project = os.environ.get('PROJECT')

            with open('config/conn.yaml', 'r') as file:
                config = yaml.safe_load(file)[project]

            # Getting GoogleAPI Service Account
            sa_cred = get_absolute_path(config['service_account'].get('file_name'))
            gsheet = SheetsAPI(credentials_json = sa_cred, scopes=config['scopes'])

        except ImportError:
            pass
    
    return gsheet