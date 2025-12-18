import gspread
from oauth2client.service_account import ServiceAccountCredentials

class SheetsAPI:
    def __init__(self, credentials_json: str, scopes: list):
        self.credentials_json = credentials_json
        self.scopes = scopes
        self.service = self.authenticate()

    def authenticate(self):
        # Authentication logic here
        credentials = ServiceAccountCredentials.from_json_keyfile_name(
            self.credentials_json
            , self.scopes
        )
        client = gspread.authorize(credentials)

        return client

    def read_all_data(self, spreadsheet_id: str, sheet_name: str):
        # Logic to read data from Google Sheets
        dataframe = self.service.open_by_key(spreadsheet_id).worksheet(sheet_name).get_all_records()
        return dataframe

    def read_range_data(self, spreadsheet_id: str, sheet_name: str, range_name: str):
        # Logic to read data from Google Sheets
        dataframe = self.service.open_by_key(spreadsheet_id).worksheet(sheet_name).get(range_name)
        return dataframe

    def write_data(self, spreadsheet_id: str, range_name: str, values: list):
        # Logic to write data to Google Sheets
        pass