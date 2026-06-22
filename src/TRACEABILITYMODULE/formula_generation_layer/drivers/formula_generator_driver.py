import pandas as pd
from ..formula_repo.ace_formulas import ACEFORMULAS
from ..UDF.meta_data_populator import MetaDataPopulation
from ..formula_repo.granularity_conversion_formulas import ExcelFormulas

class FormulaGenerator:

    def formula_driver(context):
        
        output_df = pd.DataFrame(columns = context.header_row_df.columns)
        lot = context.lot
        for i, line in enumerate(context.lot):
            
            line = lot[i]

            for _, (key,value) in enumerate(context.df_input_ACE['Primary Model Flow'].items()):

                # STEP 0:- CREATE OUTPUT HEADER CELL (Eg:- 1L | Incident Patients)
                
                output_df = MetaDataPopulation.timeline_header_row(context.df_input_ACE['Primary Model Flow'][key],context.source_timeline_dict[key],output_df)
                
                # STEP 1:- META DATA POPULATION
                output_df = MetaDataPopulation.populate_metadata(context.df_input_ACE['Primary Model Flow'][key],output_df,context.source_timeline_dict[key])


                # STEP 3:- POPULATE DATA DIRECTLY FROM THE ACE SHEET
                output_df = ACEFORMULAS.ace_formulas(context.df_input_ACE['Primary Model Flow'][key],output_df)

                # STEP 4:- ADD NAN ROW
                output_df.loc[len(output_df)] = pd.NA
                # STEP 5:- POPULATE THE GRANULARITY CONVERTED BLOCK
                # output_df = ExcelFormulas.granularity_conversion(context.df_input_ACE['Primary Model Flow'][key],output_df)
                # STEP 6:- POPULATE THE RESULATANT BLOCK


                context.output_df = output_df
                print("Wait")
                break

        
        
        return context







