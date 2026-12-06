"""Prop 65 label helpers shared by Notebook 01 (D1) and Notebook 03 (D2).

Both datasets are labeled by the same rule, so the training and test labels
mean exactly the same thing:

    FlagProp65 = 1  if the reported CAS number matches a CAS number on the Prop 65 list
    FlagProp65 = 0  otherwise ("no match")

Note: 109 Prop 65 listings have no CAS number (e.g. titanium dioxide, crystalline
silica, retinol/retinyl esters, cocamide DEA). Chemicals reported under those
listings can never match and are labeled 0. See Notebook 01 for the discussion.
"""
import pandas as pd

P65_LIST_PATH = '../data/raw/Prvi-Dataset-Cosmetic Safety and Hazardous Chemicals/p65chemicalslist (1).xlsx'


def load_prop65(path=P65_LIST_PATH):
    """Return the Prop 65 list as a DataFrame (the real header is on Excel row 12)."""
    return pd.read_excel(path, header=11)


def prop65_cas_set(p65):
    """Normalised set of every CAS number on the list (cells may hold several, separated by ',' or ';')."""
    cas_col = [c for c in p65.columns if 'cas' in c.lower()][0]
    cas = set()
    for cell in p65[cas_col].astype(str).str.strip().str.lower():
        for part in cell.replace(',', ';').split(';'):
            part = part.strip()
            if part and part not in ('nan', '---'):
                cas.add(part)
    return cas


def match_prop65(cas_numbers, cas_set):
    """1 if the CAS number is on the Prop 65 list, else 0."""
    return cas_numbers.astype(str).str.strip().str.lower().isin(cas_set).astype(int)


def is_trade_secret(df):
    """Rows whose chemical identity was withheld: no CAS number, or the placeholder
    name 'Trade Secret' (reported with CAS '0'). Their Prop 65 status is unknown."""
    no_cas = df['CasNumber'].isna() | (df['CasNumber'].astype(str).str.strip() == '0')
    named = df['ChemicalName'].astype(str).str.strip().str.lower() == 'trade secret'
    return no_cas | named
