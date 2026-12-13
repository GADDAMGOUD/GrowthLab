import pandas as pd

ab = pd.read_parquet('data/processed/ab_cleaned.parquet')
customer = pd.read_parquet('data/processed/customer_cleaned.parquet')

for name, df in [('A/B Testing', ab), ('Customer', customer)]:
    print(f'\n{name} Dataset')
    print('Shape:', df.shape)
    print('Duplicates:', df.duplicated().sum())
    print('\nMissing Values:')
    print(df.isnull().sum())
    print('\nData Types:')
    print(df.dtypes)