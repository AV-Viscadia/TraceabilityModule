import pandas as pd
import numpy as np

class SegmentCreator:
        
    @staticmethod
    def assumptionCatalogueDataManipulation(context,df):
        
        df.columns=df.iloc[1]
        df = df.iloc[1:,:]

        df_cleaned = df.drop(labels=['Drop1','Drop2','Drop3'], axis=1).reset_index(names='Row Index')
        df_cleaned.insert(0, 'Row Index', df_cleaned.pop('Row Index'))

        expanded_columns_list_2 = df_cleaned['Flow | Region | Indication'].str.split('|', expand=True)

        expanded_columns_list_2 = expanded_columns_list_2.apply(lambda x: x.str.strip())


        new_column_names_list_2 = ["Flow","Region","Indication"]

        expanded_columns_list_2.columns = new_column_names_list_2

        
        df_cleaned = pd.concat([df_cleaned.loc[:,:"Assumption"], expanded_columns_list_2, df_cleaned.loc[:,"Line of Therapy":]], axis=1)

        #Drop the original comma-delimited column if needed
        # df_cleaned.drop('Flow | Region | Indication', axis=1, inplace=True)

        # print(df_cleaned)
        
        
        # Split the comma-delimited column into separate columns
        expanded_columns_list_1 = df_cleaned['Helper'].str.split('|', expand=True)

        # Hard coded Renaming the new columns to make them QC Friendly instead of Helper1, Helper2 and Helper3 etc. etc.
        # Indexes                 1                2                   3                      4                5         6            7               8               9               10
        new_column_names_list_1 = ['Input Type','Assumption Helper','inputGranularity','calculationGranularity','Operation','Operand','Sub-Assumption','flow',"Output Name","Assumption Application"]

        expanded_columns_list_1.columns = new_column_names_list_1

        # Concatenate the expanded columns with the original DataFrame
        df_cleaned = pd.concat([expanded_columns_list_1, df_cleaned], axis=1)

        #Drop the original comma-delimited column if needed
        df_cleaned.drop('Helper', axis=1, inplace=True)

        ### Till Here DF Cleaned was created i.e. a main input sheet was ready which is given to the code. Now moving ahead
        df_inputSheetACE = df_cleaned[df_cleaned['Input Type']=="ACE Sheet Inputs"].reset_index(drop = True).drop(labels=['Input Type'],axis=1).dropna(axis=0, how='all')
        
        df_timelines = df_cleaned[df_cleaned['Input Type'] == "Helper"].reset_index(drop = True).drop(labels=['Input Type'], axis=1).dropna(axis=0, how='all')
        df_timelines = df_timelines.iloc[1:-1, :].loc[:, "Value1":]
        df_timelines = df_timelines.dropna(axis=1, how='all')
            # df_timelines.to_excel(r'C:\Users\Admin\Desktop\CloudDeploymentWorkstream\formulagenmodule\timelinedf.xlsx', index=False)

        df_cleaned=df_cleaned.drop(labels=['Rows','Columns'], axis=1).reset_index(drop = True)
            
        df_inputSheetACE = df_inputSheetACE.dropna(axis=1, how='all')

        context.header_row_df = df_inputSheetACE.copy()

        df_input_ModelSpecs = df_cleaned[df_cleaned['Input Type']=="model specification"].reset_index(drop = True).drop(labels=['Input Type'],axis=1).dropna(axis=0, how='all')
        df_output_specs = df_cleaned[df_cleaned['Input Type']=="Output Specifications"].iloc[:10,:10]
        df_output_specs = df_cleaned[df_cleaned['Input Type']=="Output Specifications"].reset_index(drop = True).drop(labels=['Input Type'],axis=1).dropna(axis=0, how='all').dropna(axis=1, how='all')

        context.header_row_df = df_inputSheetACE
        df_output_specs.columns=context.header_row_df.iloc[:,:df_output_specs.shape[1]].columns
        
        df_inputSheetACE=df_inputSheetACE.dropna(axis=1, how='all')
        df_input_ModelSpecs=df_input_ModelSpecs.dropna(axis=1, how='all')
        df_output_specs=df_output_specs.dropna(axis=1, how='all')


        return df_inputSheetACE, df_input_ModelSpecs, df_output_specs, df_timelines
    
    @staticmethod
    def input_dict_convertor_2D(df, twoColumnArray):
        '''
        Takes a dataframe and 
        '''
    
        nd_dict = dict()
        x = df.columns

        def build_nd_dict(df,group,group_columns,x):
            df.columns = range(df.shape[1])
            # Group new_df based on the specified columns
            grouped = group.groupby(df.columns[group_columns[0]], sort=False)
            if len(group_columns) == 1:
                local_dict=dict()
                for key, group in grouped:
                    group.columns = x
                    group.dropna(axis=1, inplace=True, how="all")
                    group.reset_index(drop=True, inplace=True)
                    local_dict[key] = group
                return local_dict
            else:
                for key, group in grouped:
                    nd_dict[key]=build_nd_dict(df,group,twoColumnArray[1:],x)
        build_nd_dict(df,df,twoColumnArray,x)
        return nd_dict,x



    @staticmethod
    def input_dict_convertor_1D(new_df):
        # Update the column names of new_df to be a sequential range
        x = new_df.columns
    
        new_df.columns = range(new_df.shape[1])
        # Group new_df based on the values in the first column
        grouped = new_df.groupby(new_df.columns[0], sort=False)
        
        # Initialize an empty dictionary to store the grouped dataframes
        df_input_dict = dict()
        
        # Iterate over each group and store it in the dictionary
        for key, group in grouped:
            df_input_dict[key] = group
            df_input_dict[key].columns = x
            # Drop any columns with NaN values
            df_input_dict[key].dropna(axis=1, inplace=True,how="all")
            
            # Reset the index of the dataframe
            df_input_dict[key].reset_index(drop=True, inplace=True)
    
        return df_input_dict
    
    @staticmethod
    def create_row_dict_from_df(df_timelines, keys_list):
        return {key: [val for val in df_timelines.iloc[idx].tolist() if pd.notna(val)]
        for idx, key in enumerate(keys_list)}
        

    @staticmethod
    def forecastModuleDictionaryCreator(context, df_inputSheetACE:pd.DataFrame, df_input_ModelSpecs:pd.DataFrame, df_output_specs:pd.DataFrame, df_timelines:pd.DataFrame):

        context.header_row_df = df_inputSheetACE.copy()
        context.df_input_ACE, context.column_names = SegmentCreator.input_dict_convertor_2D(df_inputSheetACE,[6,0])
        context.df_input_ModelSpecs = SegmentCreator.input_dict_convertor_1D(df_input_ModelSpecs)
        context.df_output_specs = SegmentCreator.input_dict_convertor_1D(df_output_specs)


        context.source_timeline_dict = SegmentCreator.create_row_dict_from_df(df_timelines, context.df_input_ACE['Primary Model Flow'].keys())
        
        context.all_flow_assumption_output_df = pd.DataFrame(columns=context.column_names)

        # Collect all rows in a list before concatenating them
        rows = []
        idx=0
        for flow in context.df_input_ACE.keys():
            for assumption_name,assumption_df in context.df_input_ACE[flow].items():
                idx += 1
                # Extract the assumption value from the row (assuming it's a single column DataFrame)
                # assumption =  row['Assumption']
                # if(assumption[""] == "Yes"):
                # Create an output row with the appropriate number of elements
                assumption_application = assumption_df['Assumption Application'][0]#[0]
                operation = assumption_df['Operation'][0]
                if((assumption_application == "Tx Mapping") or (operation == "Output Override") or (operation == "Input Override")):
                    # assumption = 'Market Share'
                    pass
                else:
                    if(assumption_application == "Progression Rate"):
                        assumption = 'Discontinuing Patients'
                    else:    
                        assumption = assumption_df['Output Name'][0]
                    output_row = [
                        "Rollup Output", idx, flow, assumption, "Yes", "Yes", "Yes", "Yes", "Yes", "Yes", "Yes", "Sum",
                        context.df_input_ModelSpecs['granularity']['Line of Therapy'][0], "Sum"
                    ]
                    
                    # Dynamically match columns to the length of output_row
                    matching_columns = context.column_names[:len(output_row)]
                    
                    # Append the row to the list
                    rows.append(pd.Series(output_row, index=matching_columns))

        # Concatenate all rows into a DataFrame
        all_flow_assumption_output_df = pd.concat(rows, axis=1).T

        # Assign the DataFrame to the global variable
        context.df_output_specs = all_flow_assumption_output_df

    @staticmethod
    def header_matrix(context):
        
        # global header_row_df 
        # global matix
        df_input_ModelSpecs = context.df_input_ModelSpecs
        # make the first row as header of model struture -  iloced because the structure of model specs will always be the same
        df_input_ModelSpecs["model structure data"].columns = df_input_ModelSpecs["model structure data"].iloc[0]
        # drop the column which was used to make header
        df_input_ModelSpecs["model structure data"] = df_input_ModelSpecs["model structure data"].iloc[1:, :].reset_index(drop=True)
        # make the first row as header of model struture -  iloced because the structure of model specs will always be the same
        df_input_ModelSpecs["product data"].columns = df_input_ModelSpecs["product data"].iloc[0]
        # drop the column which was used to make header
        df_input_ModelSpecs["product data"] = df_input_ModelSpecs["product data"].iloc[1:, :].reset_index(drop=True)
        # global header_row_df 
        # df_input_ModelSpecs["model structure data"]

        region = pd.DataFrame(df_input_ModelSpecs["model structure data"].loc[:, "Region"].reset_index(drop=True))
        region.columns = range(region.shape[1])
        
        indication = pd.DataFrame(df_input_ModelSpecs["model structure data"].loc[:, "Indication"].reset_index(drop=True))
        indication.columns = range(indication.shape[1])
        
        lot = pd.DataFrame(df_input_ModelSpecs["model structure data"].loc[:, "Line of Therapy"].reset_index(drop=True))
        lot.columns = range(lot.shape[1])
        # print(lot)
        
        

        segmentName = pd.DataFrame(df_input_ModelSpecs['model structure data'].loc[:, "Patient Segment"].reset_index(drop=True))
        segmentName.columns = range(segmentName.shape[1])
        

        subSegmentName = pd.DataFrame(df_input_ModelSpecs['model structure data'].loc[:, "Patient Sub-Segment 1"].reset_index(drop=True))
        subSegmentName.columns = range(subSegmentName.shape[1])
        # subSegmentName
        # print(subSegmentName)

        product_matrix = pd.DataFrame(df_input_ModelSpecs['product data'].loc[:, "Product"].reset_index(drop=True))
        product_matrix.columns = range(subSegmentName.shape[1])
        # product_matrix


        sku_matrix = pd.DataFrame(df_input_ModelSpecs['product data'].loc[:, "Product":].reset_index(drop=True))
        sku_matrix.columns = range(sku_matrix.shape[1])
        sku_matrix=pd.concat([sku_matrix[0].repeat(sku_matrix.iloc[:,1:].shape[1]).reset_index(drop="TRUE"),pd.Series(np.array(sku_matrix.iloc[:,1:]).flatten())], axis=1)
    # sku_matrix=pd.DataFrame(sku_matrix).dropna(axis=0,how="any")
        sku_matrix.columns=range(sku_matrix.shape[1])
    # sku_matrix
        matrix=pd.DataFrame(region)
        matrix=matrix.merge(indication,how="cross")
        matrix.columns=range(matrix.shape[1])    
        matrix=matrix.merge(lot,how="cross")
        matrix.columns=range(matrix.shape[1])    
        matrix=matrix.merge(segmentName,how="cross")
        matrix.columns=range(matrix.shape[1])        
        matrix=matrix.merge(subSegmentName,how="cross")
        matrix.columns=range(matrix.shape[1])    
        matrix=matrix.merge(product_matrix,how="cross")
    # matrix=matrix.dropna(axis=0,how="all")
        matrix.columns = context.header_row_df.columns[context.header_row_df.columns.get_loc("Region"):context.header_row_df.columns.get_loc("Region")+len(matrix.columns)]
        matrix=matrix.merge(sku_matrix,how="left",left_on="Product",right_on=0)
        matrix.drop(columns=[0], inplace=True)
        matrix.dropna(axis=0,how="any", inplace=True)

        matrix.columns = context.header_row_df.columns[context.header_row_df.columns.get_loc("Region"):context.header_row_df.columns.get_loc("Region")+len(matrix.columns)]

        matrix=matrix.reset_index(drop=True)  
        context.matrix=matrix
    # print("this vlaue",lot.dropna())
        return lot.dropna().shape[0],lot.dropna(),subSegmentName.dropna()