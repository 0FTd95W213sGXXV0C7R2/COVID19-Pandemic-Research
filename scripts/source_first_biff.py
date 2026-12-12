"""Inspect BIFF8 physical blank and formula records without interpreting formulas."""
from struct import unpack_from

from xlrd.compdoc import CompDoc


def records(stream, offset):
    while offset + 4 <= len(stream):
        opcode, length = unpack_from("<HH", stream, offset)
        offset += 4
        if offset + length > len(stream):
            raise ValueError("truncated BIFF record")
        payload = stream[offset:offset + length]
        offset += length
        if opcode == 0x000A:
            return
        yield opcode, payload
    raise ValueError("no BIFF end-of-stream record")


def physical_cells(source):
    document = CompDoc(source)
    stream = document.get_named_stream("Workbook")
    if stream is None:
        raise ValueError("BIFF8 Workbook stream unavailable")
    locations = [unpack_from("<I", value)[0] for code, value in records(stream, 0)
                 if code == 0x0085 and value[5] == 0]
    result = []
    for offset in locations:
        cells = {}
        for code, value in records(stream, offset):
            if code in (0x0006, 0x0201):
                row, column = unpack_from("<HH", value)
                cells[row + 1, column + 1] = ("FORMULA" if code == 0x0006 else "EXPLICIT_BLANK", value)
            elif code == 0x00BE:
                row, first = unpack_from("<HH", value)
                last = unpack_from("<H", value, len(value) - 2)[0]
                if last < first or len(value) != 6 + 2 * (last - first + 1):
                    raise ValueError("invalid MULBLANK span")
                for column in range(first, last + 1):
                    cells[row + 1, column + 1] = ("EXPLICIT_BLANK", value)
        result.append(cells)
    return result


def formula_expressions(source):
    """Return BIFF token-derived expressions, preserving unsupported-formula failures."""
    import xlrd
    from xlrd.formula import FMLA_TYPE_CELL, decompile_formula

    book = xlrd.open_workbook(file_contents=source)
    physical = physical_cells(source)
    if len(physical) != book.nsheets:
        raise ValueError("BIFF worksheet index differs from workbook parser")
    expressions = {}
    for sheet, cells in zip(book.sheet_names(), physical):
        for (row, column), (kind, record) in cells.items():
            if kind != "FORMULA":
                continue
            if len(record) < 22:
                raise ValueError("truncated BIFF formula")
            length = unpack_from("<H", record, 20)[0]
            if not length or len(record) < 22 + length:
                raise ValueError("invalid BIFF token length")
            expression = decompile_formula(book, record[22:22 + length], length, FMLA_TYPE_CELL,
                                           browx=row - 1, bcolx=column - 1)
            if not expression:
                raise ValueError("formula expression unavailable")
            expressions[sheet, row, column] = expression
    return expressions
