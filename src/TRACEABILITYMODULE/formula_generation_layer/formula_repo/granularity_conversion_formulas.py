class ExcelFormulas:

    def granularity_conversion(assumption_ace_df,output_df):
        
        print("Wait")

        start_idx = output_df.columns.get_loc("Value1")
        num_years = output_df.shape[1] - start_idx