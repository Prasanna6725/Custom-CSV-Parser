"""
Custom CSV Reader
-----------------
A streaming CSV reader implemented from scratch in pure Python.

Features:
- Iterates through rows one at a time without loading the full file into memory.
- Correctly handles fields enclosed in double quotes.
- Supports escaped quotes inside quoted fields ("").
- Supports commas and newlines inside quoted fields.
- Normalizes CRLF, CR, and LF newlines.
- Follows a simple state-machine design to track quoted vs unquoted states.

Usage:
    with open("file.csv", "r", encoding="utf-8") as f:
        reader = CustomCsvReader(f)
        for row in reader:
            print(row)
"""

from typing import Iterator, List, TextIO


class CustomCsvReader:
    """
    A streaming CSV parser that yields one row at a time as a list of strings.

    Parameters
    ----------
    f : TextIO
        File object opened in text mode.
    delimiter : str, optional
        The character used to separate fields. Default is ','.
    quotechar : str, optional
        The character used for quoting fields. Default is '"' .
    bufsize : int, optional
        Number of characters to read per buffer refill. Default is 65536.

    Notes
    -----
    - The parser uses a state machine to correctly process complex CSV structures.
    - Escaped quotes inside quoted fields ("") are converted to a single '"'.
    """

    def __init__(
        self,
        f: TextIO,
        delimiter: str = ",",
        quotechar: str = '"',
        bufsize: int = 65536,
    ):
        self.f = f
        self.delimiter = delimiter
        self.quotechar = quotechar
        self.bufsize = bufsize
        self._buf = ""
        self._pos = 0
        self._eof = False

    def __iter__(self) -> Iterator[List[str]]:
        """Return self as an iterator."""
        return self

    def __next__(self) -> List[str]:
        """Parse and return the next row from the CSV file."""
        if self._eof and self._pos >= len(self._buf):
            raise StopIteration

        f = self.f
        delimiter = self.delimiter
        quotechar = self.quotechar
        bufsize = self.bufsize

        # Local buffer and position (we will write them back before returning)
        buf = self._buf
        pos = self._pos

        row: List[str] = []
        field_chars: List[str] = []
        in_quotes = False
        field_started = False

        def _refill() -> bool:
            nonlocal buf, pos
            tail = buf[pos:] if pos < len(buf) else ""
            chunk = f.read(bufsize)
            if chunk == "":
                buf = tail
                pos = 0
                return False
            buf = tail + chunk
            pos = 0
            return True

        def _get_char() -> str:
            # this function updates `pos`, so declare nonlocal pos
            nonlocal pos
            if pos >= len(buf):
                if not _refill():
                    return ""
            ch = buf[pos]
            pos += 1
            return ch

        def _peek_char() -> str:
            # peek does not assign to buf or pos
            if pos >= len(buf):
                if not _refill():
                    return ""
            return buf[pos]

        while True:
            ch = _get_char()

            if ch == "":
                # EOF reached
                self._eof = True
                if not field_chars and not row and not field_started:
                    self._buf = buf
                    self._pos = pos
                    raise StopIteration
                row.append("".join(field_chars))
                self._buf = buf
                self._pos = pos
                return row

            # Normalize CR or CRLF to '\n'
            if ch == "\r":
                nxt = _peek_char()
                if nxt == "\n":
                    _get_char()  # consume '\n'
                ch = "\n"

            if in_quotes:
                if ch == quotechar:
                    nxt = _peek_char()
                    if nxt == quotechar:
                        _get_char()  # consume escaped quote
                        field_chars.append(quotechar)
                    else:
                        # closing quote
                        in_quotes = False
                else:
                    # everything inside quotes is literal (including newline)
                    field_chars.append(ch)
            else:
                if ch == quotechar and not field_started:
                    # start of quoted field
                    in_quotes = True
                    field_started = True
                elif ch == delimiter:
                    # end of field
                    row.append("".join(field_chars))
                    field_chars = []
                    field_started = False
                    in_quotes = False
                elif ch == "\n":
                    # end of row
                    row.append("".join(field_chars))
                    self._buf = buf
                    self._pos = pos
                    return row
                else:
                    field_chars.append(ch)
                    field_started = True
