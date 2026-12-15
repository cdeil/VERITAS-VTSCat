# /// script
# requires-python = "==3.15.*"
# dependencies = ["astropy==8.0.3"]
# ///
"""Check that Astropy can read the catalogue files. Run from the repository root."""

import argparse
from pathlib import Path

from astropy.io import fits
from astropy.table import Table


def check_fits(path):
    quoted = []
    with fits.open(path, memmap=False) as hdus:
        hdus.verify("exception")
        for index, hdu in enumerate(hdus):
            # Read image pixels and force any deferred table column conversions.
            data = hdu.data
            if isinstance(data, fits.FITS_rec):
                for name in data.names:
                    data.field(name)
            # WCS can fall back to a scale of one for a quoted increment.
            for key, value in hdu.header.items():
                if key.startswith("CDELT") and isinstance(value, str):
                    quoted.append(f"HDU {index} {key}={value!r}")
    if quoted:
        raise ValueError("Expected numeric pixel scales, got " + ", ".join(quoted))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("format", choices=["ecsv", "fits"])
    kind = parser.parse_args().format
    paths = sorted(
        path
        for path in Path().rglob(f"*.{kind}")
        if not any(part.startswith(".") for part in path.parts)
    )
    if not paths:
        parser.error(f"No .{kind} files found")

    failed = 0
    for path in paths:
        try:
            if kind == "ecsv":
                Table.read(path, format="ascii.ecsv")
            else:
                check_fits(path)
        except Exception as error:
            print(f"{path}: {error}")
            failed += 1
    print(f"Checked {len(paths)} {kind.upper()} files, {failed} failed.")
    if failed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
