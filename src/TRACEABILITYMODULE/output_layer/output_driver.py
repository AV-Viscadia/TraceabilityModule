import pandas as pd
class OutputDriver:

    def output_layer_driver(context):

        ace_df = context.ace_df
        output_df = context.output_df

        print("Writing Output File")
        with pd.ExcelWriter(
            "output.xlsx",
            engine="openpyxl",
            mode="a",
            if_sheet_exists="replace"
        ) as writer:
            ace_df.to_excel(writer, sheet_name="ACE", index=False)
            output_df.to_excel(writer, sheet_name="Output", index=False)
        print("Success!")