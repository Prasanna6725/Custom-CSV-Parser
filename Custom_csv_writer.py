"""
Custom CSV Writer
-----------------
A pure-Python CSV writer implementation that safely serializes rows into
valid CSV format according to RFC-style quoting rules.

Features:
- Writes lists of fields into CSV lines.
- Automatically quotes fields when they contain commas, quotes, or newlines.
- Escapes internal quotes by doubling them (" -> "").
- Efficient row construction using join().

Usage:
    with open("out.csv", "w", encoding="utf-8") as f:
        writer = CustomCsvWriter(f)
        writer.writerow(["a", "b,c", 'he said "hi"'])
"""

from typing import Iterable, List, TextIO


class CustomCsvWriter:
    """
    Serialize Python data into CSV format.

    Parameters
    ----------
    f : TextIO
        File object opened for writing.
    delimiter : str, optional
        The character used to separate fields. Default is ','.
    quotechar : str, optional
        Character used for quoting. Default is '"' .
    newline : str, optional
        Newline to append after each row. Default '\\n'.
    """

    def __init__(
        self, f: TextIO, delimiter: str = ",", quotechar: str = '"', newline: str = "\n"
    ):
        self.f = f
        self.delimiter = delimiter
        self.quotechar = quotechar
        self.newline = newline

    def _needs_quotes(self, field: str) -> bool:
        """Return True if the field must be wrapped in quotes."""
        return (
            self.delimiter in field
            or self.quotechar in field
            or "\n" in field
            or "\r" in field
        )

    def _escape_and_quote(self, field: str) -> str:
        """Escape internal quotes and wrap field in quote characters."""
        if self.quotechar in field:
            field = field.replace(self.quotechar, self.quotechar * 2)
        return f"{self.quotechar}{field}{self.quotechar}"

    def writerow(self, row: List[str]) -> None:
        """Write a single row to the CSV file."""
        out_fields: List[str] = []
        for field in row:
            field = "" if field is None else str(field)
            if self._needs_quotes(field):
                field = self._escape_and_quote(field)
            out_fields.append(field)

        line = self.delimiter.join(out_fields) + self.newline
        self.f.write(line)

    def writerows(self, rows: Iterable[List[str]]) -> None:
        """Write multiple rows to the CSV file."""
        for row in rows:
            self.writerow(row)
