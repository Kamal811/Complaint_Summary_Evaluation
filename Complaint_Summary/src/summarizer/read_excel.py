import pandas as pd
from typing import List


def read_complaints_from_excel(path: str, column: str = "complaint") -> List[str]:
    """Read complaints from an Excel file.

    Args:
        path: Path to the Excel file.
        column: Column name that contains complaint text. Default: "complaint".

    Returns:
        A list of complaint strings (empty rows are dropped).

    Where to change for more inputs:
    - If your Excel uses a different column name, pass `column=...` when calling this function.
    - If you want to support multiple columns (e.g., `title` + `body`), update callers to concatenate
      columns or add a helper here to merge them.
    """
    df = pd.read_excel(path, engine="openpyxl")
    if column not in df.columns:
        # Helpful error message for users: points to where to edit if column name differs
        raise KeyError(f"Expected column '{column}' in Excel file. Change the column or update the call to read_complaints_from_excel()")
    texts = df[column].dropna().astype(str).tolist()
    return texts
