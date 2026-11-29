from google.oauth2 import service_account
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
import pandas as pd
import os
import json
import config

sheets_list = config.SHEETS_LIST

pullLst = []
print(sheets_list)
with open(sheets_list, 'r') as f:
    pullLst = json.load(f)

# Press the green button in the gutter to run the script.
if __name__ == '__main__':
    scopes = ['https://www.googleapis.com/auth/cloud-platform', 'https://www.googleapis.com/auth/spreadsheets.readonly']
    
    cred_info = config.load_google_dis()
    credentials = service_account.Credentials.from_service_account_info(info=cred_info, scopes=scopes)

    service = build('sheets', 'v4', credentials=credentials)
    # Call the Sheets API
    for p in pullLst["sheets"]:
        try:
				
            print(p)
            SAMPLE_SPREADSHEET_ID = p["sheetId"]

            dest = p["dest"]

            print ("working on %s" % dest)
            sheet = service.spreadsheets()

            if "sheet" in p.keys():
              SAMPLE_RANGE_NAME = p["sheet"]            
              result = sheet.values().get(spreadsheetId=SAMPLE_SPREADSHEET_ID,
                                      range=SAMPLE_RANGE_NAME).execute()
              values = result.get('values', [])
              if values:
                  max_col = len(values[0])
                  #all rows need to be the same length, Google Sheets API doesn't return cells without values
                  corrected_values1 = [x + [''] * (max_col - len(x))for x in values]
                  corrected_values = [x[0:max_col] for x in corrected_values1]
                  #liquid works better with lower case letters and no spaces in the fieldnames
                  header_row = [x.lower().replace(' ','-').replace('/','-') for x in corrected_values[0]]
                  df = pd.DataFrame(corrected_values[1:], columns=header_row).fillna('')
                  df.to_json(dest, orient="records")
            elif "data" in p.keys() and "meta" in p.keys():
              SAMPLE_RANGE_NAME = p["data"]

              sheet = service.spreadsheets()
              result = sheet.values().get(spreadsheetId=SAMPLE_SPREADSHEET_ID,
                                    range=SAMPLE_RANGE_NAME).execute()
              values = result.get('values', [])
              data = None
              if values:
                  max_col = len(values[0])
                  corrected_values1 = [x + [''] * (max_col - len(x))for x in values]
                  corrected_values = [x[0:max_col] for x in corrected_values1]

                  #all rows need to be the same length, Google Sheets API doesn't return cells without values
                  #liquid works better with lower case letters and no spaces in the fieldnames
                  header_row = [x.lower().replace(' ','-').replace('/','-') for x in corrected_values[0]]
                  df = pd.DataFrame(corrected_values[1:], columns=header_row).fillna('')
                  data={"data":df.to_dict(orient="records")}

              SAMPLE_RANGE_NAME = p["meta"]

              print ("working on %s" %SAMPLE_RANGE_NAME)
              sheet = service.spreadsheets()
              result = sheet.values().get(spreadsheetId=SAMPLE_SPREADSHEET_ID,
                                    range=SAMPLE_RANGE_NAME).execute()

              values = result.get('values', [])
              metadata={} 
              if values:
                  max_col = len(values[0])
                  #all rows need to be the same length, Google Sheets API doesn't return cells without values
                  corrected_values = [x + [''] * (max_col - len(x))for x in values]
                  for key,value in corrected_values:
                      metadata[key]=value	
                  data["metadata"]=metadata
                  
              with open(dest, 'w', encoding='utf-8') as f:
                  json.dump(data, f, ensure_ascii=False, indent=4)    
        except HttpError as err:
            print(err)
        except Exception as e:
            print(e)



