import pandas as pd
from openpyxl.utils import get_column_letter, column_index_from_string


def excel_row_to_df_row(excel_row):
    return excel_row - 1

def excel_col_to_df_col(excel_col):
    return column_index_from_string(excel_col) - 1

def df_row_to_excel_row(df_row):
    return df_row + 1

def df_col_to_excel_col(df_col):
    return get_column_letter(df_col + 1)

def granularity_conversion(df,excel_path):

    # Cleaning and Concating Column Headers to the DF
    df = df.dropna(how="all").dropna(axis=1, how="all")
    df = pd.concat([pd.DataFrame([df.columns],columns=df.columns),df],ignore_index=True)
    df.columns = range(df.shape[1])

    # Calculating Number of Years and expanding the Rows and Columns of the DF acc to required dimensions
    num_years = df.shape[1]
    start_col = "B"
    max_col = 12 * (num_years - 1)
    df = df.reindex(columns=range(max_col + 1))
    df = df.reindex(range(7))
    df.index  = ["Year", "Incident Patients","","%MoM Growth","","Month","Overall Treated Patients"]
    df = df.astype(object)

    # For Loop to convert Annual Series to Monthly Timeline Granularity
    for i in range(0,num_years):

        col = get_column_letter(column_index_from_string(start_col) + i)
        df_col = 12*i

        df.loc["Month",df_col] = rf'`TEXT(EDATE(DATE({col}1,1,1),SEQUENCE(1,12,0,1)),"mmm-yy")'


    # For loop to Calculate Month-on-Month Growth
    for i in range(0,num_years):

        next_col = get_column_letter(column_index_from_string(start_col) + i + 1)
        curr_col = get_column_letter(column_index_from_string(start_col) + i)
        excel_row = df.index.get_loc("Incident Patients")+1

        if i==num_years-1:
            df.loc["%MoM Growth",i] = 0
        
        else:
            df.loc["%MoM Growth",i] = rf'`(({next_col}{excel_row}/{curr_col}{excel_row})^(1/12)-1)'


    
    # For loop to Calculate Overall Patients on Monthly Granularity
    for i in range(0,12*num_years):

        year_index = i//12

        incident_patients_excel_row = df.index.get_loc("Incident Patients")+1
        mom_excel_row = df.index.get_loc("%MoM Growth")+1
        month_excel_row = df.index.get_loc("Month")+1
        col = get_column_letter(column_index_from_string(start_col)+year_index)
        monthly_excel_column = get_column_letter(column_index_from_string(start_col)+i)

        df.loc["Overall Treated Patients",i] = rf'`IFERROR((${col}${incident_patients_excel_row}*(1-((1+${col}${mom_excel_row})))/(1-(1+${col}${mom_excel_row})^12))*(1+${col}${mom_excel_row})^(MONTH({monthly_excel_column}{month_excel_row})-1),{col}{incident_patients_excel_row}/12)'
        

    print("DF Checkpoint")
    
    
    return df


def main():

    excel_path = r"FilesRepo\granularityConversion.xlsx"

    df = pd.read_excel(excel_path,sheet_name="Python-Based")

    df = granularity_conversion(df,excel_path)
    
    
    with pd.ExcelWriter(
    excel_path,
    engine="openpyxl",
    mode="a",
    if_sheet_exists="overlay"
    ) as writer:

        df.to_excel(
        writer,
        sheet_name="Python-Based",
        startrow=0,
        startcol=0,
        index=True,
        header=False
    )  

    print("Checkpoint")




main()