import pandas as pd
from openpyxl.utils import get_column_letter, column_index_from_string

class ACEFORMULAS:

    @staticmethod
    def ace_formulas(assumption_ace_df,output_df):
        
        print("Wait")

        df_start_col = 'Value1'
        excel_start_col = 'O'
        start_idx = output_df.columns.get_loc("Value1")
        last_row = output_df.shape[0] - 1
        length = output_df.shape[1] - start_idx
        excel_row = assumption_ace_df['Row Index'][0] + 2

        for i in range(length):
            
            excel_col = get_column_letter(column_index_from_string(excel_start_col) + i)
            output_df.iat[last_row,start_idx+i] = rf'`ACE!{excel_col}{excel_row}'
        
        return output_df



