import pandas as pd
import numpy as np
from src.utils import get_data_path

class DataLoader:
    def __init__(self):
        pass

    def load_users(self):
        """Loads info_user.csv and converts timestamps."""
        print("Loading info_user.csv...")
        path = get_data_path('info_user.csv')
        df = pd.read_csv(path)
        
        # Convert register_time
        # Handling potential 0 or invalid values if any, though dataset implies validity
        df['register_time'] = pd.to_datetime(df['register_time'], unit='s')
        return df

    def load_answers(self):
        """Loads info_answer.csv and converts timestamps."""
        print("Loading info_answer.csv...")
        path = get_data_path('info_answer.csv')
        df = pd.read_csv(path)
        
        # Convert create_time
        df['create_time'] = pd.to_datetime(df['create_time'], unit='s')
        return df

    def load_impressions(self, sample_n=None):
        """
        Loads inter_impression.csv.
        
        Args:
            sample_n (int, optional): If provided, load a random sample of n rows.
                                      Note: Since CSV doesn't support random access easily without 
                                      reading all, efficiently sampling large CSVs usually requires 
                                      iterative reading. For simplicity here, we read all then sample 
                                      if memory allows, or use nrows for head sampling.
                                      Given the file size (~2.6GB), we can likely read all.
        """
        print("Loading inter_impression.csv...")
        path = get_data_path('inter_impression.csv')
        
        # Optimize dtypes for memory efficiency
        dtype_spec = {
            'user_id': 'int32',
            'answer_id': 'int32',
            'impression_time': 'int64',
            'click_time': 'int64'
        }
        
        df = pd.read_csv(path, dtype=dtype_spec)
        
        if sample_n and sample_n < len(df):
            print(f"Sampling {sample_n} rows...")
            df = df.sample(n=sample_n, random_state=42)
            
        print("Converting timestamps...")
        df['impression_time'] = pd.to_datetime(df['impression_time'], unit='s')
        
        # Handle click_time: 0 means non-click. Convert 0 to NaN, then to datetime
        df['click_time'] = df['click_time'].replace(0, np.nan)
        df['click_time'] = pd.to_datetime(df['click_time'], unit='s')
        
        return df

    def load_questions(self):
        """Loads info_question.csv and converts timestamps."""
        print("Loading info_question.csv...")
        path = get_data_path('info_question.csv')
        df = pd.read_csv(path)
        
        # Convert create_time
        df['create_time'] = pd.to_datetime(df['create_time'], unit='s')
        return df
