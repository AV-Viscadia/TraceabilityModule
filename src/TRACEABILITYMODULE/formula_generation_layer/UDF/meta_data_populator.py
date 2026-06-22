import pandas as pd
class MetaDataPopulation:

    def populate_metadata(assumption_ace_df,output_df,timeline_list):

        output_df = pd.concat([output_df, assumption_ace_df.loc[:,"Assumption Helper":"Source"]],ignore_index=True)
        return output_df


    def timeline_header_row(assumption_ace_df,timeline_list,output_df):

        
        header_row = pd.DataFrame([output_df.columns], columns=output_df.columns)
        output_df = pd.concat([header_row, output_df], ignore_index=True)

        cols = output_df.loc[:, "Value1":].columns[:len(timeline_list)]

        output_df.loc[0, cols] = timeline_list

        return output_df